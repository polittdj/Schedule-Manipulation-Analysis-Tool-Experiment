"""Local-only FastAPI web app — the dark, NASA-themed forensic dashboard (M13, §6.A).

Runs entirely on the local machine (binds 127.0.0.1 only): upload up to twenty schedules,
see each one's DCMA audit, Acumen §A/§C metrics, cited risk/opportunity/concern findings
and AI narrative, compare two versions (manipulation trends + Net Finish Impact), manage the
local AI model + classification (with the persistent CUI banner), browse the in-tool metric
dictionary, and wipe the session. No schedule content is ever logged (paths/counts only —
CUI), and the AI never leaves the box (`ai.route_backend` fail-closed). Interactive
Power-BI-style visuals are layered on at M14; M13 is the shell + server-rendered views.
"""

from __future__ import annotations

import contextlib
import os
import threading
import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from schedule_forensics.ai.config_store import load_ai_config
from schedule_forensics.ai.ollama_process import OllamaLauncher
from schedule_forensics.engine.cache import get_default_cache
from schedule_forensics.logging_redaction import configure_logging
from schedule_forensics.net_guard import assert_local_only, is_loopback_host
from schedule_forensics.web.chrome import _ASSET_VERSION, _cui_marking
from schedule_forensics.web.lodestar_shell import marking_info
from schedule_forensics.web.offload import shutdown_offload
from schedule_forensics.web.routekit import logger, route_kit
from schedule_forensics.web.routes_ai import register_ai
from schedule_forensics.web.routes_changes import register_changes
from schedule_forensics.web.routes_margin import register_margin
from schedule_forensics.web.routes_onepager import register_onepager
from schedule_forensics.web.routes_quality import register_quality
from schedule_forensics.web.routes_schedule import register_schedule
from schedule_forensics.web.routes_session import register_session
from schedule_forensics.web.routes_sra import register_sra
from schedule_forensics.web.routes_trends import register_trends
from schedule_forensics.web.security import (
    _SECURITY_HEADERS,
    _UNSAFE_METHODS,
    _csrf_safe,
    _host_allowed,
)
from schedule_forensics.web.state import SessionState

#: Locally-vendored static assets (CSS/JS) — served from /static; no CDN, no external fetch.
_STATIC_DIR = Path(__file__).parent / "static"


#: How often ``static/heartbeat.js`` beats, in seconds. Mirrored here because
#: :data:`CLOSE_GRACE` is only correct RELATIVE to it, and the JS is vendored with no build
#: step that could share the number. ``tests/web/test_browser_close_stops_promptly.py`` reads
#: the literal back out of the JS, so the two cannot drift apart silently.
HEARTBEAT_INTERVAL = 3.0

#: How long an armed close-fuse burns before the tool stops (ADR-0482).
#:
#: It MUST exceed :data:`HEARTBEAT_INTERVAL`. The fuse is cancelled by the next heartbeat, and
#: in this 35-route server-rendered app every link click unloads the page and arms it — so a
#: fuse shorter than the gap between beats would stop the tool on an ordinary click. Two
#: seconds of margin over the 3 s beat is enough for the new page to load and beat, and short
#: enough that a real close frees the local model's VRAM effectively at once instead of after
#: the 600 s idle grace.
CLOSE_GRACE = 5.0

#: How long uvicorn may drain in-flight connections after a stop is requested, in seconds.
#:
#: **Setting this at all is the fix for OR-13** (ADR-0483). ``uvicorn.Config`` defaults
#: ``timeout_graceful_shutdown`` to ``None``, and ``None`` is passed straight to
#: ``asyncio.wait_for``, where it means *wait forever*. A connection whose peer has stopped
#: draining its socket — a browser that went away with response bytes still queued to it —
#: then never leaves ``server_state.connections``, so ``Server.shutdown`` blocks for good:
#: the listening socket is closed, the process never exits, and the port stays unbindable.
#: Measured: the tool decided to stop and was still alive, holding its port, at the deadline.
#: That is the operator's "I close the browser and then I cannot open the program again".
#:
#: The bound is set by the LAUNCHER, not by taste: ``launcher._HANDOVER_TIMEOUT`` (20 s) is how
#: long a replacement launch waits for a stood-down predecessor to release the port before it
#: gives up — invisibly, under ``pythonw``, where stderr goes to nul. The whole stop must fit
#: inside that with room to spare: :data:`CLOSE_GRACE` (5 s) + the watchdog poll (2 s) + this
#: drain = ~12 s measured, leaving ~8 s of margin. Do not raise it without re-checking that sum.
#:
#: It does not shorten any legitimate response. A drain only starts once a stop has been
#: REQUESTED, which means the operator hit Quit, a replacement launch stood this one down, or
#: the browser has been gone for :data:`CLOSE_GRACE` (or the 600 s idle grace) — in every one
#: of those the peer is either absent or has asked to leave. Note the guard that looks like it
#: covers this, ``active_requests > 0``, does NOT: Starlette's middleware decrements on dispatch
#: return, which happens BEFORE the response body finishes streaming, so a stop can be requested
#: with megabytes still queued (measured). The browser's own heartbeat is what protects a live
#: download, not the in-flight counter.
#:
#: ``int``, not ``float``: that is uvicorn 0.52.4's annotation for the field.
SHUTDOWN_DRAIN_TIMEOUT = 5


def create_app(
    state: SessionState | None = None,
    *,
    auto_shutdown: bool = False,
    idle_grace: float = 600.0,
    ollama: OllamaLauncher | None = None,
) -> FastAPI:
    """Build the FastAPI app. ``state`` lets a test/launcher inject a fresh session.

    ``auto_shutdown`` (set by the desktop launcher) makes :func:`serve` run a watchdog that
    stops the server once the browser stops sending heartbeats for ``idle_grace`` seconds —
    so closing the window turns the whole tool off. ``request_shutdown`` is wired by
    :func:`serve`; the in-page "Quit" control and the watchdog both call it.

    ``idle_grace`` defaults to **600s (10 minutes)** of no heartbeat before the tool times out
    (ADR-0120). The page beats every 3s, but browsers throttle timers in a backgrounded/minimized
    tab — so a short grace would shut a still-open tool down when it was merely in the background.
    Ten minutes also lets the operator navigate away briefly (or let the laptop sleep) and come
    back to the same session. The in-page **Quit** control still stops it immediately.

    ``ollama`` (passed by the desktop launcher) is the Ollama process manager. It is started
    **lazily** — only when the operator turns the Ollama backend on in AI Settings — and stopped
    on tool close, so the tool never spins Ollama up for a session that never uses the AI (ADR-0122).
    """
    # Law 1, at every construction path (desktop launcher, `run()`, tests, embedding):
    # activate the CUI-redacting JSON log handler on the `schedule_forensics` namespace
    # (idempotent), then fail closed if a forbidden egress-capable dependency or cloud SDK
    # reached the runtime — the app refuses to build rather than serve with a leak path.
    configure_logging()
    assert_local_only()
    app = FastAPI(title="POLARIS²", docs_url=None, redoc_url=None, lifespan=_cui_lifespan)
    # ADR-0404: the desktop-launch path (no injected state) comes up with the PERSISTED AI
    # settings — armed once, armed on every launch. An explicitly injected state (tests,
    # embedders) is never touched, and loading is fail-soft + boundary-sanitized.
    app.state.session = state if state is not None else SessionState(ai_config=load_ai_config())
    app.state.auto_shutdown = auto_shutdown
    app.state.idle_grace = idle_grace
    app.state.ollama = ollama  # lazy-started on AI enable, stopped on close (None in tests)
    if ollama is not None:
        # ADR-0315: let routed Ollama backends mark REAL use (a successful generate) on the
        # manager, so shutdown can free GPU memory even when Settings was never opened. The
        # getattr guard keeps managers/fakes without record_use working unchanged.
        hook = getattr(ollama, "record_use", None)
        if callable(hook):
            app.state.session.ai_use_hook = hook
    app.state.last_beat = time.monotonic()
    app.state.browser_seen = False  # armed once the first heartbeat arrives
    app.state.shutting_down = False
    # When the browser told us a page is going away (ADR-0482): the monotonic instant of that
    # signal, or None when no close is pending. A heartbeat CLEARS it — that is how an ordinary
    # navigation (which unloads a page like any close) cancels the fuse it just armed.
    app.state.closing_at = None
    app.state.request_shutdown = None  # set by serve() to flip the server's should_exit
    app.state.active_requests = 0  # in-flight work holds the auto-shutdown watchdog
    kit = route_kit(app)
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _EXPORT_MEDIA = kit.export_media
    _export_response = kit.export_response
    _bad_format = kit.bad_format
    app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

    @app.middleware("http")
    async def _liveness(request: Request, call_next: Callable) -> Response:  # type: ignore[type-arg]
        # A long import (several real .mpp files spawning Java) once starved the heartbeat
        # and the watchdog killed the server MID-LOAD. Any request in flight is proof the
        # operator is here: count it (the watchdog waits) and refresh the beat on completion.
        app.state.active_requests += 1
        try:
            response: Response
            # ADR-0264 SEC-3: a non-loopback Host is a DNS-rebinding read attempt — refuse
            # before ANY route logic runs (the rejection still carries the security headers).
            if not _host_allowed(request.headers.get("host", "")):
                response = JSONResponse({"error": "invalid host header"}, status_code=400)
            # ADR-0264 SEC-2 (corrected ADR-0268): a cross-site state-mutating request is the
            # CSRF signature — refuse it. Sec-Fetch-Site is the primary discriminator (Origin
            # is nulled by no-referrer on same-origin form navigations); Origin is the
            # fallback for pre-Fetch-Metadata clients.
            elif request.method in _UNSAFE_METHODS and not _csrf_safe(
                request.headers.get("sec-fetch-site"), request.headers.get("origin")
            ):
                response = JSONResponse({"error": "cross-site request refused"}, status_code=403)
            else:
                response = await call_next(request)
            for key, value in _SECURITY_HEADERS.items():
                response.headers.setdefault(key, value)  # CSP/nosniff on every response (Law 1)
            if request.url.path.startswith("/static/"):
                # Always revalidate vendored assets (cheap 304s stay). StaticFiles sends no
                # Cache-Control, so browsers heuristically cache JS/CSS — after an upgrade a
                # deployed install (fixed port = same cache origin) could keep executing the
                # OLD asset for days. Belt to the ?v= cache-busting braces in _bust_static.
                response.headers.setdefault("Cache-Control", "no-cache")
            return response
        finally:
            app.state.active_requests -= 1
            # ADR-0334: a LAUNCHER probing the port is not the operator being present. Refreshing
            # the beat for /api/whoami would push a predecessor's shutdown clock forward by the
            # full idle_grace at the exact moment it is being replaced — so the one endpoint whose
            # caller is another process, not a browser, is exempt. Every other path still counts.
            if request.url.path != "/api/whoami":
                app.state.last_beat = time.monotonic()

    @app.post("/api/closing")
    def api_closing() -> dict[str, bool]:
        """A page is unloading (``pagehide``) — arm the close fuse (ADR-0482).

        This is NOT "stop". Every one of this app's server-rendered routes unloads the page on
        a click, so this fires constantly during ordinary use; the next page's first heartbeat
        clears it. Only a fuse that burns past :data:`CLOSE_GRACE` with no beat means the
        browser really went away.
        """
        app.state.closing_at = time.monotonic()
        return {"closing": True}

    @app.post("/api/heartbeat")
    def heartbeat() -> JSONResponse:
        app.state.last_beat = time.monotonic()
        app.state.browser_seen = True
        app.state.closing_at = None  # a live page cancels any pending close (ADR-0482)
        # the marking a page that was left open compares its own with (ADR-0612, static/marking.js)
        unclassified = _cui_marking(session())[0] == "unclassified"
        return JSONResponse({"ok": True, "marking": marking_info(unclassified)})

    @app.get("/api/whoami")
    def whoami() -> JSONResponse:
        """Identify this server process to a LAUNCHER probing the port (ADR-0334).

        Deliberately side-effect-free, which is the whole reason it is not ``/api/heartbeat``:
        a probe must not refresh ``last_beat`` or set ``browser_seen`` on the instance it is
        about to ask to stand down — doing so would extend the life of the very process being
        replaced, and could arm a watchdog that had never seen a browser at all.

        Carries no schedule content (Law 1) — just enough for the launcher to tell "an older
        copy of ME" from "some unrelated program squatting on 8321", which is the difference
        between a clean handover and failing visibly.
        """
        return JSONResponse(
            {
                "app": "schedule-forensics",
                "pid": os.getpid(),
                "version": _ASSET_VERSION,
                "launch_token": app.state.session.launch_token,
            },
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/api/system")
    def system_snapshot() -> JSONResponse:
        """Live LOCAL machine telemetry for the HUD dock (sysmon.js) — CPU/RAM/disk/GPU/temps.

        Local reads only (/proc, /sys, shutil, optional psutil, optional nvidia-smi) — nothing
        network-facing, so Law 1 is untouched; fields a platform can't provide are null."""
        from schedule_forensics.web import system as _system  # local: optional-psutil module

        return JSONResponse(_system.snapshot(), headers={"Cache-Control": "no-store"})

    @app.post("/api/shutdown")
    def shutdown() -> JSONResponse:
        shutdown_offload()  # tear down the SRA worker process, if one was started
        _trigger_shutdown(app)
        return JSONResponse({"stopping": True})

    @app.get("/healthz")
    def healthz(request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok", "loaded": len(session().schedules)})

    register_trends(app, kit)
    register_onepager(app, kit)
    register_quality(app, kit)
    register_changes(app, kit)
    register_schedule(app, kit)
    register_margin(app, kit)
    register_sra(app, kit)
    register_ai(app, kit)
    register_session(app, kit)
    return app


# NASA Schedule Management Handbook citations — verified against the committed reference PDF
# (00_REFERENCE_INTAKE/references/schedule-management-handbook-20240315-update.zip); the section
# numbers and the 50%-consumed corrective threshold are quoted from that document, not invented.
# CITATION CORRECTED (ADR-0254, verified against the PDF): the sentence "The corrective action
# threshold is set where the margin is 50% consumed" lives in §7.3.3.2.3 "Sufficiency of Margin"
# (printed p.324 / PDF p.325), NOT §7.3.3.1.6 as ADR-0230 recorded — and it is EXAMPLE-framed
# there ("In this example case, the P/p has chosen..."). §7.3.3.1.6's own Thresholds paragraph is
# deliberately non-numeric ("corrective action is required when significant margin is consumed");
# the handbook's general rule is that thresholds are program-set in the SMP.
_HB_CONSUME_SEC = "&sect;7.3.3.2.3 Sufficiency of Margin (the handbook's example threshold)"


@contextlib.asynccontextmanager
async def _cui_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Clear the on-disk CUI cache as the ASGI app is torn down (ADR-0335).

    This is the hook that covers **SIGTERM**, and it is the only one that does. Measured, with a
    real server in a subprocess: uvicorn does handle SIGTERM gracefully, but ``capture_signals``
    restores the original handler and then re-raises the signal it captured, so the process dies
    of the default SIGTERM disposition *before* ``serve()`` returns — ``launcher.main``'s
    ``finally`` and the ``atexit`` backstop both never run (exit ``-15``, no hooks). SIGINT
    escapes that fate only because ``serve()`` deliberately suppresses ``KeyboardInterrupt``.

    | exit | lifespan | `finally` | `atexit` |
    | --- | --- | --- | --- |
    | Quit / `POST /api/shutdown` / watchdog / SIGINT | ✓ | ✓ | ✓ |
    | **SIGTERM** (logout, `kill`, system shutdown) | **✓** | ✗ | ✗ |
    | SIGKILL / `TerminateProcess` (Task Manager) | ✗ | ✗ | ✗ — see below |

    The SIGKILL row is the one no in-process hook can ever cover, and since ADR-0336 it is handled
    from the other end: the run marker a write leaves in the cache is still there at the next
    launch, which reads it as proof the previous run never reached a clear and empties the cache
    before doing anything else. :meth:`ScheduleCache.prune` remains the belt for what that does not
    reach — a cache written by a build older than the marker.

    Without this, an operator on macOS or Linux who simply logs out or shuts the machine down —
    a normal way to finish for the day — left the whole parsed-schedule cache on disk. Nothing
    is awaited before the clear: on a double Ctrl+C uvicorn sets ``force_exit`` and skips the
    ASGI shutdown event, and this body then runs only via task cancellation.
    """
    try:
        yield
    finally:
        cache = get_default_cache()
        cache.seal()  # the app is going away; nothing may write to disk from here on
        cache.clear()


def _trigger_shutdown(app: FastAPI) -> None:
    """Request a graceful server stop, once (idempotent). No-op if no server is wired.

    ADR-0335: a stop is also when the on-disk CUI cache (parsed schedule content + derived
    metrics) leaves the disk. Every graceful exit funnels through here — the in-page Quit
    control, ``POST /api/shutdown`` (including the stand-down a new launcher sends its
    predecessor, ADR-0334), and the browser-gone watchdog — so this is the one place that covers
    them all. ``launcher.main`` clears again in its ``finally`` and registers an ``atexit``
    backstop; this site is what covers ``web.app.run()``/``serve()`` used without the launcher.

    Order matters, and all three steps are deliberate:

    1. **Seal first.** uvicorn keeps serving until in-flight requests drain, so an import that
       started before Quit finishes *after* this clear and writes the schedule it just parsed
       back to disk (measured). ADR-0263's ``wipe_gen`` does not cover a shutdown — only
       ``/session/wipe`` bumps it. Sealing is instantaneous and closes that window for good.
    2. **Then request the stop**, so the listening socket starts closing immediately: a
       predecessor being stood down has only ``launcher._HANDOVER_TIMEOUT`` seconds to release
       the port before the replacement launch refuses to start.
    3. **Then clear**, off the critical path.
    """
    if app.state.shutting_down:
        return
    app.state.shutting_down = True
    cache = get_default_cache()
    cache.seal()
    callback = app.state.request_shutdown
    if callback is not None:
        callback()
    cache.clear()


def _is_idle(browser_seen: bool, idle_seconds: float, grace: float) -> bool:
    """True once a browser has connected and then gone quiet for longer than ``grace``."""
    return browser_seen and idle_seconds > grace


def _shutdown_due(
    *,
    browser_seen: bool,
    idle_seconds: float,
    grace: float,
    closing_seconds: float | None,
    close_grace: float,
) -> bool:
    """Whether the browser is gone, by EITHER of two independent routes (ADR-0482).

    1. **The long idle rule, unchanged.** No heartbeat for ``grace`` seconds (600 s). This is
       the walked-away case and it is deliberately generous: an operator reading a long report
       without clicking must never be shut down under them.
    2. **The close fuse.** The page told us it was unloading ``closing_seconds`` ago and no
       heartbeat has arrived since (a beat sets ``closing_at`` back to ``None``, so a live page
       is represented here by ``closing_seconds is None``). Because every navigation in this
       server-rendered app unloads a page, route 2 is only meaningful once the fuse has burned
       past ``close_grace`` — long enough for the next page to load and beat.

    ``browser_seen`` gates both: a server no browser has ever reached does not stop itself,
    whatever arrives on the wire.
    """
    if not browser_seen:
        return False
    if _is_idle(browser_seen, idle_seconds, grace):
        return True
    return closing_seconds is not None and closing_seconds > close_grace


def _watchdog(app: FastAPI, *, poll: float = 2.0) -> None:
    """Stop the server when the browser is gone (closing the window = tool off).

    Two routes, see :func:`_shutdown_due`: the 600 s no-heartbeat idle rule, and the short
    close fuse a ``pagehide`` beacon arms (ADR-0482) — which is what makes a deliberate close
    stop the tool in seconds instead of ten minutes.

    In-flight requests hold it off: a long import/trace is the opposite of an absent
    operator, even when the beat goes quiet because the work itself is consuming the
    server (the mid-load self-shutdown the operator hit)."""
    grace = app.state.idle_grace
    while not app.state.shutting_down:
        time.sleep(poll)
        if app.state.active_requests > 0:
            continue
        now = time.monotonic()
        closing_at = app.state.closing_at
        closing_seconds = None if closing_at is None else now - closing_at
        if _shutdown_due(
            browser_seen=app.state.browser_seen,
            idle_seconds=now - app.state.last_beat,
            grace=grace,
            closing_seconds=closing_seconds,
            close_grace=CLOSE_GRACE,
        ):
            if closing_seconds is not None:
                logger.info("the browser reported it was closing — shutting the tool down")
            else:
                logger.info("no browser heartbeat for %.0fs — shutting the tool down", grace)
            _trigger_shutdown(app)
            return


def serve(
    app: FastAPI,
    host: str = "127.0.0.1",
    port: int = 8765,
    *,
    server_factory: Callable[[uvicorn.Config], uvicorn.Server] = uvicorn.Server,
    log_level: str = "warning",
) -> None:
    """Serve ``app`` on a loopback address (refuses a non-local host — Law 1).

    Wires graceful shutdown: the in-page Quit control, ``POST /api/shutdown``, and (when the
    app was built with ``auto_shutdown``) the browser-gone watchdog all flip the server's
    ``should_exit``, so the process ends cleanly with nothing left running.
    """
    if not is_loopback_host(host):
        raise ValueError(f"refusing to bind a non-loopback host {host!r} (CUI: local-only).")
    server = server_factory(
        uvicorn.Config(
            app,
            host=host,
            port=port,
            log_level=log_level,
            # OR-13 / ADR-0483: without this uvicorn drains FOREVER and the tool that just
            # decided to stop never exits. See SHUTDOWN_DRAIN_TIMEOUT for why 5 and not more.
            timeout_graceful_shutdown=SHUTDOWN_DRAIN_TIMEOUT,
        )
    )
    app.state.request_shutdown = lambda: setattr(server, "should_exit", True)
    if app.state.auto_shutdown:
        threading.Thread(target=_watchdog, args=(app,), daemon=True).start()
    # Ctrl+C in the terminal: uvicorn has already caught SIGINT and run its graceful shutdown, but
    # Python 3.13's asyncio.run then RE-RAISES KeyboardInterrupt, which would dump a stack trace on a
    # perfectly clean stop and read as a crash. Swallow it so a deliberate stop looks like a stop.
    # The in-page Quit control and the browser-gone watchdog flip should_exit and return from run()
    # normally — they never raise here.
    with contextlib.suppress(KeyboardInterrupt):
        server.run()


def run(
    host: str = "127.0.0.1", port: int = 8765, *, auto_shutdown: bool = False
) -> None:  # pragma: no cover - server entrypoint (covered via serve() unit tests)
    """Serve the app on loopback. ``auto_shutdown`` enables the browser-gone watchdog."""
    serve(create_app(auto_shutdown=auto_shutdown), host=host, port=port)
