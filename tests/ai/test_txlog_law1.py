"""WP7 (ADR-0469) — the AI transaction log under Law 1, by execution.

``ai/txlog.py`` is the durable record of every off-machine AI transmission (ADR-0402). Its
docstring makes three promises — what LEAVES the process is recorded before it leaves, what is
LOGGED can never make the log itself CUI, and what is RETAINED outlives the session — and the
existing module (``tests/ai/test_gateway.py``) pins the first with an injected opener. This
module tries to REFUTE each promise with the parts that module never reached:

* **What is logged.** The ``*.done`` failure record used to carry ``probe_error_text(exc)``,
  whose fallback is ``str(exc)`` — and ``http.client.BadStatusLine`` carries the RESPONSE's
  first line verbatim. Measured end-to-end through the real ``urllib`` opener against a loopback
  server answering a malformed status line: the reply's bytes landed in the audit log. The record
  now carries :func:`txlog.error_summary` — an HTTP status, one of three fixed transport reasons,
  or the exception's class name; never ``str(exc)``. The key set of every record and the bounded
  error vocabulary are pinned so a future field cannot smuggle content in.
* **What leaves.** The settings page never probes an unacknowledged gateway; the operator-initiated
  catalog probe carries no body and is recorded like every other request; and every transport
  primitive in the runtime lives in a pinned module, pinned primitive by primitive (a new module
  that can reach a socket or spawn a process goes red by name). Since ADR-0547 that census reads
  NAMES, not spellings — ``tests/ast_reach.py`` resolves imports, aliases (``import subprocess as
  sp``, ``from subprocess import run as r``, ``sp = subprocess``), ``getattr`` and
  ``importlib.import_module``, and the walk follows re-exports and private machinery across
  modules. The grep it replaced saw seven modules; the names show twelve on the same tree (five
  local-only features no token ever matched). What no static walk sees is said in ADR-0547:
  ``ctypes``, ``exec`` of a string, C extensions, and third-party code past the declared runtime.
* **What is retained.** The record survives both the on-disk cache ``clear()`` (every quit,
  ADR-0335) and ``POST /session/wipe``, with the DEFAULT paths resolved under a scratch HOME —
  the assurance in the docstring, measured. A completion record that cannot be written never
  turns a delivered answer into an error (best-effort, as promised).
"""

from __future__ import annotations

import ast
import http.client
import importlib
import json
import re
import socketserver
import sys
import threading
import tomllib
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import schedule_forensics
import schedule_forensics.ai.gateway as gateway_module
import schedule_forensics.engine.cache as cache_module
import schedule_forensics.web.app as app_module
from ast_reach import DYNAMIC, DYNAMIC_IMPORT, Names, module_path, reaches
from schedule_forensics.ai import txlog
from schedule_forensics.ai.gateway import GatewayBackend
from schedule_forensics.engine.cache import ScheduleCache, default_cache_dir
from schedule_forensics.web import routes_ai
from schedule_forensics.web.app import SessionState, create_app

ENDPOINT = "https://proxy.fast.luna.nasa.gov"
#: A string that must never appear in the audit log — it stands in for prompt/response content.
SENTINEL = "SCHEDULE-CONTENT-SENTINEL-7f3a"
SRC = Path(schedule_forensics.__file__).resolve().parent

#: The whole vocabulary a record may carry (the ``txlog.record`` signature, by name). Re-baselined
#: 2026-09-24 (R-13, ADR-0528, operator ruling): ten keys -> twelve, adding ``v`` (the format
#: version) and ``run`` (a random per-process id — no names, no paths).
RECORD_KEYS = frozenset(
    {
        "v",
        "run",
        "ts",
        "kind",
        "endpoint",
        "model",
        "classification",
        "prompt_sha256",
        "prompt_bytes",
        "response_bytes",
        "ok",
        "error",
    }
)
#: The bounded shapes a ``*.done`` failure reason may take — never free text.
ERROR_SHAPE = re.compile(
    r"^(server returned HTTP \d{3}"
    r"|connection refused — the model server isn't listening on this address"
    r"|timed out — the server didn't respond \(wrong port, or still starting\?\)"
    r"|host could not be resolved"
    r"|[A-Za-z_][A-Za-z0-9_]*)$"
)


def _canned(url: str, data: bytes | None, timeout: float, headers: dict[str, str]) -> str:
    if url.endswith("/v1/models"):
        return json.dumps({"data": [{"id": "m1"}]})
    return json.dumps({"choices": [{"message": {"content": "ANSWER"}}]})


def _records(path: Path) -> list[dict[str, object]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln]


# ── what is logged ─────────────────────────────────────────────────────────────────────────


class _MalformedStatusLine(socketserver.BaseRequestHandler):
    """A loopback HTTP peer whose reply's FIRST LINE is not a status line — ``http.client``
    raises ``BadStatusLine(line)`` with that line as the exception's text."""

    def handle(self) -> None:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.request.recv(65536)
            if not chunk:
                break
            buf += chunk
        head, _, body = buf.partition(b"\r\n\r\n")
        m = re.search(rb"content-length:\s*(\d+)", head, re.I)
        want = int(m.group(1)) if m else 0
        while len(body) < want:
            chunk = self.request.recv(65536)
            if not chunk:
                break
            body += chunk
        self.request.sendall(f"{SENTINEL} echoed by a misbehaving gateway\r\n\r\n".encode())


@pytest.fixture
def malformed_gateway() -> Iterator[str]:
    socketserver.TCPServer.allow_reuse_address = True
    server = socketserver.TCPServer(("127.0.0.1", 0), _MalformedStatusLine)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()


def test_a_malformed_gateway_reply_never_reaches_the_done_record(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, malformed_gateway: str
) -> None:
    """End to end through the REAL urllib opener: the loopback peer stands in for the approved
    host (the allowlist predicate is the only patched name), and its malformed reply carries the
    sentinel. The ``generate.done`` record must say the exception's class, not the reply."""
    monkeypatch.setattr(gateway_module, "is_approved_gateway_endpoint", lambda ep: True)
    log = tmp_path / "tx.jsonl"
    be = GatewayBackend(malformed_gateway, model="m", classification="CLASSIFIED", log_path=log)
    with pytest.raises(http.client.BadStatusLine):
        be.generate("prompt")
    sent, done = _records(log)
    assert sent["kind"] == "generate.sent" and done["kind"] == "generate.done"
    assert done["ok"] is False
    assert SENTINEL not in log.read_text(encoding="utf-8")
    assert done["error"] == "BadStatusLine"


def test_every_record_carries_only_the_declared_keys_and_a_bounded_error(tmp_path: Path) -> None:
    """Both outcomes of every request kind, through the injectable opener: the key set is the
    declared one and a failure reason is one of the bounded shapes — an opener that fails with
    content in its message (``RuntimeError("gateway said: …")``) must not reach the file."""

    class _Flaky:
        def __init__(self) -> None:
            self.fail = False

        def __call__(self, url: str, data: bytes | None, timeout: float, headers: object) -> str:
            if self.fail:
                raise RuntimeError(f"gateway said: {SENTINEL}")
            return _canned(url, data, timeout, {})

    log = tmp_path / "tx.jsonl"
    opener = _Flaky()
    be = GatewayBackend(
        ENDPOINT, model="m", classification="CLASSIFIED", opener=opener, log_path=log
    )
    assert be.is_available() is True
    assert be.list_models() == ("m1",)
    assert be.generate(SENTINEL) == "ANSWER"
    opener.fail = True
    assert be.is_available() is False
    with pytest.raises(RuntimeError):
        be.generate(SENTINEL)
    records = _records(log)
    assert [r["kind"] for r in records] == [
        "probe.sent",
        "probe.done",
        "models.sent",
        "models.done",
        "generate.sent",
        "generate.done",
        "probe.sent",
        "probe.done",
        "generate.sent",
        "generate.done",
    ]
    for rec in records:
        assert set(rec) <= RECORD_KEYS, rec
        if "error" in rec:
            assert ERROR_SHAPE.match(str(rec["error"])), rec["error"]
    assert SENTINEL not in log.read_text(encoding="utf-8")
    failed = [r for r in records if r.get("ok") is False]
    assert [r["error"] for r in failed] == ["RuntimeError", "RuntimeError"]


def test_error_summary_keeps_the_three_transport_reasons_and_the_http_status() -> None:
    """The bounded summary still tells the operator WHAT failed — the reasons the settings
    diagnostics use — while an unknown exception contributes only its class name."""
    import urllib.error

    assert txlog.error_summary(ConnectionRefusedError("[Errno 111] Connection refused")).startswith(
        "connection refused"
    )
    assert txlog.error_summary(TimeoutError("timed out")).startswith("timed out")
    assert txlog.error_summary(urllib.error.URLError("[Errno -2] Name or service not known")) == (
        "host could not be resolved"
    )
    http_err = urllib.error.HTTPError("https://x", 401, "Unauthorized", {}, None)  # type: ignore[arg-type]
    assert txlog.error_summary(http_err) == "server returned HTTP 401"
    assert txlog.error_summary(http.client.BadStatusLine(SENTINEL)) == "BadStatusLine"
    assert txlog.error_summary(RuntimeError(SENTINEL)) == "RuntimeError"


# ── what leaves ────────────────────────────────────────────────────────────────────────────


def test_settings_never_probes_an_unacknowledged_gateway_and_the_catalog_probe_carries_no_content(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, bytes | None]] = []

    def spy(url: str, data: bytes | None, timeout: float, headers: dict[str, str]) -> str:
        calls.append((url, data))
        return _canned(url, data, timeout, headers)

    monkeypatch.setattr(gateway_module, "_urllib_gateway_opener", spy)
    state = SessionState()
    client = TestClient(create_app(state))
    # the endpoint chosen, the acknowledgment NOT given
    client.post(
        "/settings",
        data={
            "classification": "CLASSIFIED",
            "backend": "gateway",
            "model": "m1",
            "gateway_endpoint": ENDPOINT,
        },
    )
    assert state.ai_config.gateway_endpoint == ENDPOINT
    assert state.ai_config.gateway_approved is False
    assert client.get("/settings").status_code == 200
    assert calls == [] and not txlog.default_log_path().exists()
    # the catalog probe the settings dropdown fires is operator-initiated, body-less, recorded
    resp = client.get("/api/ai/models", params={"kind": "gateway", "endpoint": ENDPOINT})
    assert resp.status_code == 200 and resp.json()["reachable"] is True
    assert calls and all(data is None for _url, data in calls)
    records = _records(txlog.default_log_path())
    assert [r["kind"] for r in records] == [
        "probe.sent",
        "probe.done",
        "models.sent",
        "models.done",
    ]
    assert all("prompt_sha256" not in r and "prompt_bytes" not in r for r in records)


# ── what leaves: the transport census (ADR-0469; names resolved, not spellings, since ADR-0547) ──


def _names(spaced: str) -> frozenset[str]:
    return frozenset(spaced.split())


#: Every callable or class that OPENS A CONNECTION, CREATES OR BINDS A SOCKET, RESOLVES A NAME
#: OVER THE NETWORK, or STARTS A PROCESS, by the module that defines it: the std-lib's, and those
#: of the three runtime-closure packages that carry one (``uvicorn``, the server POLARIS binds;
#: ``anyio`` and ``click``, which arrive with it — see :data:`REVIEWED_RUNTIME_DEPENDENCIES`).
#: Constants, exceptions and annotations are NOT primitives — ``subprocess.DEVNULL``,
#: ``socket.timeout``, ``http.client.HTTPException``, ``urllib.request.pathname2url`` and
#: ``-> socket.socket`` reach nothing — so a module that only names one is not a site.
TRANSPORT_PRIMITIVES: dict[str, frozenset[str]] = {
    # ── start a process ──
    "subprocess": _names("Popen call check_call check_output getoutput getstatusoutput run"),
    "os": _names(
        "execl execle execlp execlpe execv execve execvp execvpe fork forkpty popen posix_spawn "
        "posix_spawnp spawnl spawnle spawnlp spawnlpe spawnv spawnve spawnvp spawnvpe startfile "
        "system"
    ),
    "pty": _names("fork spawn"),
    "webbrowser": _names("get open open_new open_new_tab"),
    "multiprocessing": _names("Manager Pool Process get_context"),
    "multiprocessing.pool": _names("Pool"),
    "concurrent.futures": _names("ProcessPoolExecutor"),
    "concurrent.futures.process": _names("ProcessPoolExecutor"),
    "asyncio": _names(
        "create_subprocess_exec create_subprocess_shell open_connection open_unix_connection "
        "start_server start_unix_server"
    ),
    # ── reach a socket: clients, servers, name resolution ──
    "socket": _names(
        "create_connection create_server fromfd fromshare getaddrinfo getfqdn gethostbyaddr "
        "gethostbyname gethostbyname_ex getnameinfo socket socketpair"
    ),
    "socketserver": _names(
        "ForkingMixIn ForkingTCPServer ForkingUDPServer ForkingUnixDatagramServer "
        "ForkingUnixStreamServer TCPServer ThreadingTCPServer ThreadingUDPServer "
        "ThreadingUnixDatagramServer ThreadingUnixStreamServer UDPServer UnixDatagramServer "
        "UnixStreamServer"
    ),
    "http.client": _names("HTTPConnection HTTPSConnection"),
    "http.server": _names("HTTPServer ThreadingHTTPServer test"),
    "urllib.request": _names(
        "FancyURLopener OpenerDirector Request URLopener build_opener install_opener urlopen "
        "urlretrieve"
    ),
    "ftplib": _names("FTP FTP_TLS"),
    "smtplib": _names("LMTP SMTP SMTP_SSL"),
    "poplib": _names("POP3 POP3_SSL"),
    "imaplib": _names("IMAP4 IMAP4_SSL IMAP4_stream"),
    "nntplib": _names("NNTP NNTP_SSL"),
    "telnetlib": _names("Telnet"),
    "xmlrpc.client": _names("ServerProxy"),
    "xmlrpc.server": _names("DocXMLRPCServer MultiPathXMLRPCServer SimpleXMLRPCServer"),
    "wsgiref.simple_server": _names("WSGIServer make_server"),
    "ssl": _names("get_server_certificate"),
    "logging.handlers": _names(
        "DatagramHandler HTTPHandler SMTPHandler SocketHandler SysLogHandler"
    ),
    "multiprocessing.connection": _names("Client Listener"),
    # ── the runtime closure (third-party) ──
    "uvicorn": _names("Server main run"),
    "anyio": _names(
        "connect_tcp connect_unix create_connected_udp_socket create_tcp_listener "
        "create_udp_socket create_unix_listener open_process run_process"
    ),
    "click": _names("edit launch"),
}
#: The table's names THIS interpreter may lack, and why. Every other name must exist here — a
#: misspelled primitive is a silent hole, so the table is checked against the interpreter (measured
#: 2026-12-02 on CPython 3.10-3.14, Linux, ADR-0547).
NOT_EVERYWHERE = {
    "os.startfile": "Windows only",
    "socket.fromshare": "Windows only",
    "socketserver.ForkingUnixDatagramServer": "added in Python 3.12",
    "socketserver.ForkingUnixStreamServer": "added in Python 3.12",
    "nntplib": "removed in Python 3.13",
    "telnetlib": "removed in Python 3.13",
    "urllib.request.FancyURLopener": "removed in Python 3.14",
    "urllib.request.URLopener": "removed in Python 3.14",
}
#: The runtime dependencies declared in ``pyproject.toml`` that the table's third-party rows were
#: written against (ADR-0547; their closure, measured: annotated-doc, annotated-types, anyio, click,
#: h11, idna, markupsafe, opentelemetry-api, pydantic-core, starlette, typing-extensions,
#: typing-inspection — ADR-0563's `fastapi<0.142` ceiling has since taken opentelemetry-api out).
#: A new one may bring a socket or a spawner the table does not name.
REVIEWED_RUNTIME_DEPENDENCIES = frozenset(
    {"fastapi", "jinja2", "pydantic", "python-multipart", "uvicorn"}
)

#: EXACTLY what each runtime module that reaches a transport primitive reaches — a new module, or
#: a new primitive in a pinned one, goes red by name. ADR-0469 pinned six modules and ADR-0541 a
#: seventh; ADR-0547 resolved NAMES instead of grepping spellings and found five more on ``main``
#: all along, each a reviewed, local-only feature its own ADR describes, none visible to a grep.
TRANSPORT_SITES: dict[str, frozenset[str]] = {
    # the one RECORDED remote path (ADR-0402): an allowlisted https gateway; the request is built
    # here and opened through ollama's no-redirect, no-proxy opener — logged before it leaves
    "ai/gateway.py": frozenset(
        {"schedule_forensics.ai.ollama._NO_REDIRECT_OPENER", "urllib.request.Request"}
    ),
    # the loopback Ollama client: the shared no-redirect, no-proxy opener and its requests
    "ai/ollama.py": frozenset({"urllib.request.Request", "urllib.request.build_opener"}),
    # starts and stops the local `ollama serve` (fixed argv) and probes its loopback port
    "ai/ollama_process.py": frozenset(
        {
            "socket.create_connection",
            "subprocess.Popen",
            "subprocess.run",
            "urllib.request.Request",
            "urllib.request.build_opener",
        }
    ),
    # ADR-0547 (on main all along): the loopback OpenAI-compatible client, loopback-validated at
    # construction; its default opener is ollama's private `_urllib_header_opener`, so it reaches
    # the socket through ollama's machinery and no spelling in its own text shows it
    "ai/openai_compat.py": frozenset({"schedule_forensics.ai.ollama._urllib_header_opener"}),
    # the loopback launcher handshake (single-instance probe, shutdown POST on 127.0.0.1) and the
    # browser it opens on the local page — Windows' own opener there, which hands the loopback
    # address to the desktop (ADR-0561), as Marco's does
    "launcher.py": frozenset(
        {
            "os.startfile",
            "socket.socket",
            "urllib.request.Request",
            "urllib.request.build_opener",
            "webbrowser.open",
        }
    ),
    # telemetry from local binaries (nvidia-smi / vm_stat / powershell), fixed argv
    "web/system.py": frozenset({"subprocess.run"}),
    # ADR-0547 (on main all along): `serve()` binds the uvicorn server POLARIS runs on, and
    # refuses a non-loopback host before it binds (Law 1)
    "web/app.py": frozenset({"uvicorn.Server"}),
    # ADR-0547 (on main all along): a one-worker process pool for the CPU-bound analysis offload —
    # the app's own code in a local child process, data over local pipes, no network
    "web/offload.py": frozenset({"concurrent.futures.ProcessPoolExecutor"}),
    # the vendored MPXJ converter (a local Java), fixed argv, no shell
    "importers/mpp_mpxj.py": frozenset({"subprocess.Popen", "subprocess.run"}),
    # ADR-0541: LODESTAR's first-run Desktop shortcut runs the desktop's own tools (PowerShell's
    # WScript.Shell, gio) with a fixed argv — a path and an icon, never schedule content, no
    # network
    "lodestar/shortcut.py": frozenset({"subprocess.run"}),
    # ADR-0547 (on main all along, ADR-0539): LODESTAR's std-lib HTTP server, bound to 127.0.0.1
    # only (its `server_bind` skips HTTPServer's host-name lookup)
    "lodestar/server.py": frozenset({"http.server.ThreadingHTTPServer", "socketserver.TCPServer"}),
    # ADR-0547 (on main all along, ADR-0539): opens the browser at http://127.0.0.1:<port>/launch
    # — on Windows / macOS through `webbrowser.open`; elsewhere (LODESTAR 2.5, stage E lane S,
    # E-08-F1: the standard library ran `./xdg-open` from the working folder) the desktop's own
    # `xdg-open`, found by the bridge's PATH rule and started by its FULL path with that URL alone;
    # and on Windows `os.startfile(url)` called by LODESTAR itself — the standard library's own
    # Windows way, without `webbrowser`'s fallback to bare-name browsers when it fails (LS-V1-N1,
    # ruled R-98) — so macOS alone still goes through `webbrowser.open`
    "lodestar/__main__.py": frozenset({"webbrowser.open", "subprocess.Popen", "os.startfile"}),
    # LODESTAR 2.5 (#738): the std-lib bridge to the vendored MPXJ converter starts a LOCAL Java,
    # nothing else — `java -version` and one conversion per file, each a fixed argv with no shell,
    # standard input closed and a hard timeout. This is the one place LODESTAR puts a schedule on
    # disk: in a private temporary directory (the JVM's own temp folder is pointed there too) that
    # is removed on every path LODESTAR runs code on — success, a refusal, a timeout, Ctrl+C,
    # SIGTERM; a hard kill (SIGKILL, a closed Windows console) leaves it until the next start or
    # conversion sweeps it (G17). No socket, nothing logged
    "lodestar/mpp_bridge.py": frozenset({"subprocess.Popen", "subprocess.run"}),
}


def is_primitive(path: str) -> bool:
    """Whether a resolved dotted path IS a transport primitive: a table entry; a star import of a
    transport module (it binds every primitive in it); ``getattr(<transport module>, <computed>)``;
    or an import whose module name is computed (no static walk can say it is not ``subprocess``)."""
    if path == DYNAMIC_IMPORT:
        return True
    module, _, name = path.rpartition(".")
    if name in ("*", DYNAMIC):
        return module in TRANSPORT_PRIMITIVES
    return name in TRANSPORT_PRIMITIVES.get(module, frozenset())


def _top_level(body: list[ast.stmt]) -> Iterator[tuple[str, ast.stmt, bool]]:
    """``(name, statement, is_door)`` for every module-level binding — through module-level
    ``if`` / ``try`` / ``with`` blocks, never into a function or class. A PUBLIC function or class
    is a door (``is_door``); every other binding — a private ``def``/``class``, ANY assignment —
    is machinery."""
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield node.name, node, not node.name.startswith("_")
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                if isinstance(target, ast.Name):
                    yield target.id, node, False
        elif isinstance(node, (ast.If, ast.Try, ast.With, ast.For, ast.While)):
            nested = [*node.body, *node.orelse]
            if isinstance(node, ast.Try):
                nested += [*node.finalbody, *(s for h in node.handlers for s in h.body)]
            yield from _top_level(nested)


def transport_sites(src: Path = SRC) -> dict[str, set[str]]:
    """``{module relative to src: the transport primitives it reaches}`` for every runtime module
    that reaches one — whatever the spelling (:mod:`ast_reach` resolves imports, aliases,
    ``getattr``, ``import_module``), through another runtime module's RE-EXPORT (an import or an
    alias there is the thing it names), or through another runtime module's CARRIER: a module-level
    binding that is not a public door — a private ``def``/``class``, or any assignment — whose
    definition reaches a primitive or another carrier (to a fixpoint). A module that calls a
    pinned module's PUBLIC function or class is not a site: that door is where the pinned module's
    policy runs. A module that reaches past it — ``ollama._urllib_header_opener``,
    ``launcher._LOOPBACK_OPENER`` — is."""
    modules: dict[str, tuple[str, ast.Module, Names]] = {}
    for file in sorted(src.rglob("*.py")):
        rel = file.relative_to(src).as_posix()
        tree = ast.parse(file.read_text(encoding="utf-8"))
        dotted, is_package = module_path(rel, src.name)
        names = Names(tree, dotted, is_package, guarded=True)
        for name, _node, _door in _top_level(tree.body):
            names.bound.setdefault(name, f"{dotted}.{name}")  # a module's own names, by path
        modules[dotted] = (rel, tree, names)

    def follow(path: str) -> str:
        """Through re-exports: ``schedule_forensics.x.name.rest`` -> what ``name`` is bound to
        in module ``x`` (an import or alias there), until nothing changes."""
        for _ in range(16):
            parts = path.split(".")
            cut = next((i for i in range(len(parts), 0, -1) if ".".join(parts[:i]) in modules), 0)
            if not cut or cut == len(parts):
                return path
            bound = modules[".".join(parts[:cut])][2].bound.get(parts[cut])
            renamed = ".".join([bound, *parts[cut + 1 :]]) if bound else path
            if renamed == path:
                return path
            path = renamed
        return path

    carriers: set[str] = set()

    def reach(tree: ast.Module, names: Names) -> set[str]:
        return {
            target
            for target in (follow(path) for path, _line in reaches(tree, names))
            if is_primitive(target) or target in carriers
        }

    grew = True
    while grew:  # a carrier can make another carrier; stop when none is added
        grew = False
        for dotted, (_rel, tree, names) in modules.items():
            for name, node, is_door in _top_level(tree.body):
                key = f"{dotted}.{name}"
                if is_door or key in carriers:
                    continue
                if reach(ast.Module(body=[node], type_ignores=[]), names) - {key}:
                    carriers.add(key)
                    grew = True
    found: dict[str, set[str]] = {}
    for dotted, (rel, tree, names) in modules.items():
        own = {t for t in reach(tree, names) if not t.startswith(f"{dotted}.")}
        if own:
            found[rel] = own
    return found


def _census_problem(found: dict[str, set[str]], pinned: dict[str, frozenset[str]]) -> str | None:
    """``None`` when the census IS the pin; else every module and primitive that moved, by name."""
    if found == pinned:
        return None
    lines = [
        f"NEW transport site {m}: {sorted(found[m])}" for m in sorted(set(found) - set(pinned))
    ]
    lines += [f"pinned site {m} reaches nothing now" for m in sorted(set(pinned) - set(found))]
    for m in sorted(set(found) & set(pinned)):
        if found[m] != pinned[m]:
            gained, lost = sorted(found[m] - pinned[m]), sorted(pinned[m] - found[m])
            lines.append(f"{m}: reaches {gained} it is not pinned for; no longer reaches {lost}")
    return "a Law-1 event (ADR-0547) — review, then re-pin on purpose:\n  " + "\n  ".join(lines)


def test_every_transport_primitive_lives_in_a_pinned_module() -> None:
    """A census, not a grep of memory: every runtime module that can reach a socket or spawn a
    process — whatever the spelling, and through another module's re-export or private machinery —
    is derived from the tree, and the result must equal :data:`TRANSPORT_SITES` exactly, module by
    module and primitive by primitive. A new module, or a new primitive in a pinned one, is a Law-1
    event and goes red by name."""
    problem = _census_problem(transport_sites(), TRANSPORT_SITES)
    assert problem is None, problem


#: A scratch transport module the twins below write beside each case: machinery (a private opener
#: object, a private function using it, a re-exported primitive) and one public door.
_SCAFFOLD = (
    "import urllib.request\n"
    "from subprocess import run\n"
    "_OPENER = urllib.request.build_opener()\n"
    "def _open(url):\n"
    "    return _OPENER.open(url)\n"
    "def fetch(url):\n"
    "    return _open(url)\n"
)
_SCAFFOLD_REACHES = {"urllib.request.build_opener", "subprocess.run"}
#: Every spelling that reaches a primitive, and what the census must name. Red first (2026-12-02,
#: ADR-0547): the grep census this replaced named none of these but the last two.
REACHING = {
    "an alias": ("import subprocess as sp\nsp.run(['x'])\n", {"subprocess.run"}),
    "a from-import": ("from subprocess import Popen\nPopen(['x'])\n", {"subprocess.Popen"}),
    "a renamed from-import": ("from subprocess import run as r\nr(['x'])\n", {"subprocess.run"}),
    "os.system": ("import os\nos.system('x')\n", {"os.system"}),
    "os.popen": ("import os\nos.popen('x')\n", {"os.popen"}),
    "os.execv": ("import os\nos.execv('/bin/x', ['x'])\n", {"os.execv"}),
    "os.spawnv": ("import os\nos.spawnv(os.P_WAIT, '/bin/x', ['x'])\n", {"os.spawnv"}),
    "os.posix_spawn": ("import os\nos.posix_spawn('/bin/x', ['x'], {})\n", {"os.posix_spawn"}),
    "os.startfile": ("import os\nos.startfile('x')\n", {"os.startfile"}),
    "a from-import of os.system": ("from os import system\nsystem('x')\n", {"os.system"}),
    "pty.spawn": ("import pty\npty.spawn('x')\n", {"pty.spawn"}),
    "a name lookup": ("import socket\nsocket.getaddrinfo('h', 80)\n", {"socket.getaddrinfo"}),
    "a renamed socket client": (
        "from socket import create_connection as cc\ncc(('h', 80))\n",
        {"socket.create_connection"},
    ),
    "urllib.request as u": (
        "import urllib.request as u\nu.urlopen('http://h')\n",
        {"urllib.request.urlopen"},
    ),
    "from urllib import request": (
        "from urllib import request\nrequest.urlopen('http://h')\n",
        {"urllib.request.urlopen"},
    ),
    "ftplib": ("import ftplib\nftplib.FTP('h')\n", {"ftplib.FTP"}),
    "smtplib": ("import smtplib\nsmtplib.SMTP('h')\n", {"smtplib.SMTP"}),
    "getattr by literal": (
        "import subprocess\ngetattr(subprocess, 'run')(['x'])\n",
        {"subprocess.run"},
    ),
    "getattr with a default": (
        "import subprocess\ngetattr(subprocess, 'run', None)\n",
        {"subprocess.run"},
    ),
    "getattr by a computed name": (
        "import subprocess\nname = 'run'\ngetattr(subprocess, name)(['x'])\n",
        {"subprocess.<dynamic>"},
    ),
    "import_module by literal": (
        "import importlib\nimportlib.import_module('subprocess').run(['x'])\n",
        {"subprocess.run"},
    ),
    "__import__": ("__import__('subprocess').run(['x'])\n", {"subprocess.run"}),
    "a computed import": (
        "import importlib\nn = 'sub' + 'process'\nimportlib.import_module(n)\n",
        {"<dynamic import>"},
    ),
    "an assignment alias": (
        "import subprocess\nsp = subprocess\nsp.run(['x'])\n",
        {"subprocess.run"},
    ),
    "a reference, not a call": ("import subprocess\nRUNNER = subprocess.run\n", {"subprocess.run"}),
    "a star import": ("from subprocess import *\n", {"subprocess.*"}),
    "webbrowser": ("import webbrowser\nwebbrowser.open('http://h')\n", {"webbrowser.open"}),
    "a std-lib server": (
        "import http.server\nhttp.server.HTTPServer(('0.0.0.0', 80), None)\n",
        {"http.server.HTTPServer"},
    ),
    "a server subclass": (
        "import socketserver\nclass S(socketserver.ThreadingTCPServer):\n    pass\n",
        {"socketserver.ThreadingTCPServer"},
    ),
    "a process pool": (
        "from concurrent.futures import ProcessPoolExecutor\nProcessPoolExecutor()\n",
        {"concurrent.futures.ProcessPoolExecutor"},
    ),
    "uvicorn": ("import uvicorn\nuvicorn.run(None, host='0.0.0.0')\n", {"uvicorn.run"}),
    "an asyncio subprocess": (
        "import asyncio\nasyncio.create_subprocess_exec('x')\n",
        {"asyncio.create_subprocess_exec"},
    ),
    "a logging handler that sends": (
        "import logging.handlers\nlogging.handlers.HTTPHandler('h', '/')\n",
        {"logging.handlers.HTTPHandler"},
    ),
    "another module's private function": (
        "from schedule_forensics.transport import _open\n_open('http://h')\n",
        {"schedule_forensics.transport._open"},
    ),
    "another module's private object": (
        "from schedule_forensics.transport import _OPENER\n_OPENER.open('http://h')\n",
        {"schedule_forensics.transport._OPENER"},
    ),
    "a private object through the module": (
        "import schedule_forensics.transport as t\nt._OPENER.open('http://h')\n",
        {"schedule_forensics.transport._OPENER"},
    ),
    "a relative import of a private function": (
        "from .transport import _open\n_open('http://h')\n",
        {"schedule_forensics.transport._open"},
    ),
    "a re-exported primitive": (
        "from schedule_forensics.transport import run\nrun(['x'])\n",
        {"subprocess.run"},
    ),
    "a re-export through the module": (
        "import schedule_forensics.transport as t\nt.run(['x'])\n",
        {"subprocess.run"},
    ),
    # the two the grep census did see (its token had no module prefix)
    "an aliased http.client": (
        "import http.client as hc\nhc.HTTPSConnection('h')\n",
        {"http.client.HTTPSConnection"},
    ),
    "a from-import of http.client": (
        "from http.client import HTTPConnection\nHTTPConnection('h')\n",
        {"http.client.HTTPConnection"},
    ),
}
#: Modules that touch a transport module and reach NOTHING — the census must name none of them,
#: or a guard that fires on constants gets switched off.
NOT_REACHING = {
    "a constant": "import subprocess\nx = subprocess.DEVNULL\n",
    "an exception": "import socket\ntry:\n    pass\nexcept socket.timeout:\n    pass\n",
    "an http.client exception": (
        "import http.client\ntry:\n    pass\nexcept http.client.HTTPException:\n    pass\n"
    ),
    "a path helper": "import urllib.request\nurllib.request.pathname2url('/x')\n",
    "an annotation": "import socket\ndef f(s: socket.socket) -> socket.socket:\n    return s\n",
    "urllib.parse": "from urllib.parse import quote\nquote('x')\n",
    "freeze_support": "import multiprocessing\nmultiprocessing.freeze_support()\n",
    "os.path": "import os\nos.path.join('a', 'b')\nos.environ.get('X')\n",
    "getattr of an os constant": "import os\ngetattr(os, 'O_BINARY', 0)\n",
    "another module's public door": (
        "from schedule_forensics.transport import fetch\nfetch('http://127.0.0.1')\n"
    ),
}


def _scratch_census(tmp_path: Path, case: str) -> dict[str, set[str]]:
    src = tmp_path / "schedule_forensics"
    src.mkdir()
    (src / "__init__.py").write_text("", encoding="utf-8")
    (src / "transport.py").write_text(_SCAFFOLD, encoding="utf-8")
    (src / "zz_new.py").write_text(case, encoding="utf-8")
    return transport_sites(src)


@pytest.mark.parametrize("spelling", sorted(REACHING), ids=lambda s: s.replace(" ", "-"))
def test_mutation_a_new_module_reaching_a_primitive_is_named_however_it_is_spelled(
    spelling: str, tmp_path: Path
) -> None:
    """MUTATION: a new runtime module reaching a primitive in one spelling — the census names it,
    by module and by primitive, beside the scaffold's own (re-exports and carriers included)."""
    code, expected = REACHING[spelling]
    found = _scratch_census(tmp_path, code)
    assert found == {"transport.py": _SCAFFOLD_REACHES, "zz_new.py": expected}, found
    problem = _census_problem(found, {"transport.py": frozenset(_SCAFFOLD_REACHES)})
    assert problem is not None and "NEW transport site zz_new.py" in problem, problem


@pytest.mark.parametrize("touch", sorted(NOT_REACHING), ids=lambda s: s.replace(" ", "-"))
def test_a_module_that_only_touches_a_constant_exception_or_door_is_not_a_site(
    touch: str, tmp_path: Path
) -> None:
    """The true-positive twin's other side: constants, exceptions, annotations, ``urllib.parse``,
    ``freeze_support`` and a pinned module's PUBLIC door reach nothing — the census names none."""
    found = _scratch_census(tmp_path, NOT_REACHING[touch])
    assert found == {"transport.py": _SCAFFOLD_REACHES}, found


def test_mutation_a_pinned_module_gaining_a_primitive_is_named() -> None:
    """MUTATION: the gateway — the one recorded remote path — starts reaching a raw socket. The
    module is pinned, so a set-level census would stay green; the census is per primitive."""
    found = {m: set(p) for m, p in TRANSPORT_SITES.items()}
    found["ai/gateway.py"].add("socket.create_connection")
    problem = _census_problem(found, TRANSPORT_SITES)
    assert problem is not None and "ai/gateway.py: reaches ['socket.create_connection']" in problem


def test_every_name_in_the_primitive_table_exists() -> None:
    """A misspelled primitive (``check_ouput``) would never match anything — a silent hole. Every
    module and name in the table must exist on THIS interpreter, but the ones
    :data:`NOT_EVERYWHERE` declares (and those must be absent here for the reason given, or the
    exemption is stale)."""
    missing: list[str] = []
    for module_name, attrs in sorted(TRANSPORT_PRIMITIVES.items()):
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            missing.append(module_name)
            continue
        missing += [f"{module_name}.{a}" for a in sorted(attrs) if not hasattr(module, a)]
    undeclared = [m for m in missing if m not in NOT_EVERYWHERE]
    assert undeclared == [], f"primitives that do not exist (a typo is a silent hole): {undeclared}"
    for name, why in NOT_EVERYWHERE.items():
        if why == "Windows only":
            assert (name in missing) == (sys.platform != "win32"), name
        elif why.startswith("added in Python 3."):
            assert (name in missing) == (sys.version_info < _version(why)), name
        else:
            assert (name in missing) == (sys.version_info >= _version(why)), name


def _version(why: str) -> tuple[int, int]:
    major, minor = why.rsplit(" ", 1)[-1].split(".")
    return int(major), int(minor)


def _declared_runtime(pyproject: str) -> set[str]:
    """The canonical names of ``[project].dependencies`` (PEP 503: lower case, runs of ``-_.``
    as one ``-``)."""
    reqs = tomllib.loads(pyproject)["project"]["dependencies"]
    return {re.sub(r"[-_.]+", "-", re.match(r"[A-Za-z0-9._-]+", r)[0]).lower() for r in reqs}  # type: ignore[index]


def test_the_table_was_written_against_the_declared_runtime_dependencies() -> None:
    """The third-party rows cover the runtime as declared when ADR-0547 wrote them. A new runtime
    dependency may carry a socket or a spawner of its own: this goes red until its entry points
    are reviewed into :data:`TRANSPORT_PRIMITIVES` and it is added here — on purpose."""
    declared = _declared_runtime((SRC.parents[1] / "pyproject.toml").read_text(encoding="utf-8"))
    assert declared == REVIEWED_RUNTIME_DEPENDENCIES, sorted(
        declared ^ REVIEWED_RUNTIME_DEPENDENCIES
    )


def test_mutation_a_new_runtime_dependency_reddens_the_table_check() -> None:
    """MUTATION: ``pyproject.toml`` with one more runtime dependency — the comparison names it."""
    text = (SRC.parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    anchor = '  "uvicorn>=0.29,<1",\n'
    assert anchor in text, "the mutation's anchor moved"
    declared = _declared_runtime(text.replace(anchor, anchor + '  "Hypercorn>=0.17",\n', 1))
    assert declared ^ REVIEWED_RUNTIME_DEPENDENCIES == {"hypercorn"}


# ── what is retained ───────────────────────────────────────────────────────────────────────


def test_the_record_survives_the_cache_clear_and_the_session_wipe(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """DEFAULT paths under a scratch HOME (the env overrides the suite sets are removed): a probe
    record written to ``~/.local/state`` survives ``ScheduleCache.clear()`` — the quit path — and
    ``POST /session/wipe``, which empties ``~/.cache``."""
    monkeypatch.setenv("HOME", str(tmp_path))
    for var in ("SF_CACHE_DIR", "SF_AI_LOG_DIR", "SF_SETTINGS_DIR"):
        monkeypatch.delenv(var, raising=False)
    cache_module._DEFAULT_CACHE = None
    log = txlog.default_log_path()
    assert tmp_path in log.parents  # control: the default resolves under the scratch HOME
    cache_dir = default_cache_dir()
    assert tmp_path in cache_dir.parents and log.parent != cache_dir
    be = GatewayBackend(ENDPOINT, model="m", classification="CLASSIFIED", opener=_canned)
    assert be.is_available() is True
    assert [r["kind"] for r in _records(log)] == ["probe.sent", "probe.done"]
    cache = ScheduleCache()  # the default db path, under the scratch HOME
    assert cache.db_path.parent == cache_dir
    cache.clear()
    assert log.exists() and len(_records(log)) == 2
    state = SessionState()
    client = TestClient(create_app(state))
    asked: list[ScheduleCache] = []
    monkeypatch.setattr(app_module, "get_default_cache", lambda: asked.append(cache) or cache)
    assert client.post("/session/wipe", follow_redirects=False).status_code == 303
    assert asked, "the wipe never took the cache this test hands it (ADR-0599)"
    assert log.exists() and len(_records(log)) == 2


def test_a_done_record_that_cannot_be_written_never_turns_a_delivered_answer_into_an_error(
    tmp_path: Path,
) -> None:
    log = tmp_path / "tx.jsonl"

    def opener(url: str, data: bytes | None, timeout: float, headers: dict[str, str]) -> str:
        assert log.exists()  # the sent record is on disk at transmit time
        log.unlink()
        log.mkdir()  # the completion write now fails (a directory where the file was)
        return _canned(url, data, timeout, headers)

    be = GatewayBackend(
        ENDPOINT, model="m", classification="CLASSIFIED", opener=opener, log_path=log
    )
    assert be.generate("p") == "ANSWER"


def test_the_armed_settings_page_states_the_retention_rule(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """What is retained must be SAID where the egress is disclosed: the ON notice names the
    log's path and that nothing in the tool purges it (the operator rotates it, or keeps it)."""
    import schedule_forensics.ai.factory as factory
    import schedule_forensics.web.settings as settings_module

    fake = GatewayBackend(
        ENDPOINT,
        model="m1",
        classification="CLASSIFIED",
        opener=_canned,
        log_path=tmp_path / "tx.jsonl",
    )
    monkeypatch.setattr(settings_module, "_gateway_or_none", lambda cfg: fake)
    monkeypatch.setattr(routes_ai, "_gateway_or_none", lambda cfg: fake)
    monkeypatch.setattr(factory, "gateway_or_none", lambda cfg: fake)
    state = SessionState()
    client = TestClient(create_app(state))
    client.post(
        "/settings",
        data={
            "classification": "CLASSIFIED",
            "backend": "gateway",
            "model": "m1",
            "gateway_endpoint": ENDPOINT,
            "gateway_approved": "1",
        },
    )
    page = client.get("/settings").text
    assert "Approved-gateway AI is ON" in page
    assert "ai-transactions.jsonl" in page
    assert "retained until you delete it" in page and "nothing in the tool purges it" in page
