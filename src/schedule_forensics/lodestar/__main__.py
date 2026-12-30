"""Start LODESTAR: serve the two One-Pager pages on this computer only and open the browser.

``python LODESTAR.pyz`` (or a double-click) lands here through the archive's own ``__main__``
(:mod:`schedule_forensics.lodestar._pyz_main`). The console window it runs in IS its lifetime:
close the window, press Ctrl+C, or press Quit on the page, and LODESTAR stops — everything it
held was in memory and is gone — unless a folder is named on the way out.

The one thing it ever puts on disk is a native ``.mpp`` being converted, in a private folder
(:mod:`schedule_forensics.lodestar.mpp_bridge`). So stopping is also this module's work: a
termination signal (SIGTERM; SIGHUP when the terminal closes; Ctrl+Break on Windows) ends
LODESTAR the way Ctrl+C does, and on every way out a conversion still running is stopped — its
converter killed with every process it started, its folder removed — BEFORE the server closes;
a folder that could not be removed is NAMED, with what to do, before "LODESTAR stopped." (Quit
names it on the stopped page as well). Once this module's clean-up has begun — at the first
signal of any kind, or once Quit has stopped the server — every further signal is muted until it
has finished, so a second Ctrl+C cannot leave the schedule's copy half-removed. Quit itself
first ends every conversion on its own request thread, BEFORE it sends the stopped page, and a
Ctrl+C that lands in THAT is not muted: it ends LODESTAR the Ctrl+C way at once — the clean-up
here still ends every conversion and removes, or names, every folder, and the exit is clean
(measured) — but the stopped page is then never sent. A LODESTAR killed outright (SIGKILL, a
closed Windows console) runs no code at all and names nothing: the folder it leaves is swept at
the next start, and at the next conversion, once it is older than any conversion can live.
"""

from __future__ import annotations

import argparse
import os
import signal
import subprocess  # nosec B404 — the desktop's own opener, by a FULL path, fixed argv, no shell
import sys
import webbrowser
from collections.abc import Callable
from typing import Any

from schedule_forensics.lodestar import mpp_bridge, shortcut
from schedule_forensics.lodestar.server import serve
from schedule_forensics.web.lodestar_shell import AUTHOR, CONTACT, NAME, TAGLINE, VERSION

#: Tried first so the browser's saved view (a per-address preference) survives a restart; any
#: free port the system picks when it is taken.
PREFERRED_PORT = 47810


def banner(url: str) -> str:
    return (
        f"{NAME} {VERSION} — {TAGLINE}\n"
        f"Created by {AUTHOR} · questions or issues: {CONTACT}\n"
        f"Running at {url} (this computer only — nothing you load leaves it; no AI).\n"
        "Leave this window open while you work. Close it, press Ctrl+C, or press Quit on the "
        "page to stop."
    )


def _say(text: str) -> None:
    """Print to the console LODESTAR runs in — never failing on one that cannot show "—", "·" or
    "…" (a redirected Windows code page: "…" becomes "...", as the converter's lines do, never
    "?"), and never failing with no console at all (``pythonw``)."""
    out = sys.stdout
    if out is None:
        return
    try:
        print(text, file=out, flush=True)
    except UnicodeEncodeError:
        ascii_text = text.replace("—", "-").replace("·", "-").replace("…", "...")
        print(ascii_text.encode("ascii", "replace").decode("ascii"), file=out, flush=True)


def _full_path_env() -> dict[str, str]:
    """This environment with ``PATH`` holding only its FULL folders (the bridge's rule): what the
    opener is started with, so that a script opener (``xdg-open`` is one) looks nothing up through
    a relative or empty entry either — the working folder only where ``PATH`` names it by its full
    path (LS-V2-X1)."""
    env = dict(os.environ)
    path = env.get("PATH")
    if path is not None:
        env["PATH"] = os.pathsep.join(f for f in path.split(os.pathsep) if mpp_bridge._full(f))
    return env


def open_browser(url: str) -> bool:
    """Open ``url`` in the desktop's browser; ``False`` when no opener passed the rule or the one
    asked failed. On Windows ``os.startfile`` is called HERE — what the standard library's own
    Windows way does — and its failure is ``False``: ``webbrowser.open`` would then fall back to
    ``firefox`` and the others by a BARE name, which Windows looks for in the working folder first
    (LS-V1-N1, R-98; simulated only, UNVERIFIED on Windows). macOS (``osascript``) keeps the
    standard library's own way. Elsewhere the standard library is NOT asked: it runs
    ``xdg-settings`` and every browser it knows by a BARE name, so a ``./xdg-open`` planted in the
    working folder RAN (E-08-F1) — ``xdg-open`` is found by the bridge's ``PATH`` rule and started
    by its full path."""
    if sys.platform == "win32":
        try:
            os.startfile(url)  # nosec B606 — the desktop's own handler for this URL, no shell
        except OSError:
            return False
        return True
    if sys.platform == "darwin":
        return webbrowser.open(url)
    opener = mpp_bridge._program_on_path("xdg-open")
    if opener is None:
        return False
    try:
        subprocess.Popen(  # nosec B603 — a full path, its own argv, no shell
            [opener, url],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            env=_full_path_env(),
            creationflags=mpp_bridge._NO_WINDOW,  # 0 here (POSIX); the windowless census's rule
        )
    except OSError:
        return False
    return True


def _parser() -> argparse.ArgumentParser:
    # ASCII only: argparse writes --help straight to the console, and a console that cannot show
    # an em dash (an ASCII or cp437 one) would crash the help with a UnicodeEncodeError
    parser = argparse.ArgumentParser(
        prog="Marco",
        description=f"{NAME} {VERSION} - {TAGLINE}. Created by {AUTHOR} ({CONTACT}).",
    )
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser tab")
    parser.add_argument(
        "--shortcut",
        action="store_true",
        help="write the Desktop shortcut again (it is written once, on the first run)",
    )
    parser.add_argument("--no-shortcut", action="store_true", help="never write a Desktop shortcut")
    parser.add_argument("--port", type=int, default=PREFERRED_PORT, help="the port to try first")
    parser.add_argument("--version", action="version", version=f"{NAME} {VERSION}")
    return parser


#: The signals that end LODESTAR the way Ctrl+C does: SIGINT (Ctrl+C itself), SIGTERM (a
#: supervisor, ``kill``), SIGHUP (POSIX: the terminal it runs in was closed), SIGBREAK (Windows:
#: Ctrl+Break). A name this platform lacks is skipped.
_STOP_SIGNALS = ("SIGINT", "SIGTERM", "SIGHUP", "SIGBREAK")


class _CleanUp:
    """Whether LODESTAR's clean-up has begun. A plain flag, not a ``threading.Event``: it is read
    and set in the main thread only — one side of it in a signal's handler, which runs between
    two steps of whatever the main thread was doing, and ``Event.set()`` holds a lock that is not
    re-entrant: a handler that set it while ``main()`` was inside its own ``set()`` would wait for
    that lock for ever."""

    begun = False


def _stop_on_signals(clean_up: _CleanUp | None = None) -> Callable[[], None]:
    """Make each of :data:`_STOP_SIGNALS` raise ``KeyboardInterrupt`` in the main thread — the one
    way out that runs ``main()``'s clean-up — instead of killing LODESTAR where it stands, which
    left a converter running and the schedule's private folder on disk (measured, LODESTAR 2.5).
    A signal already ignored stays ignored (``nohup``; a shell's background job ignores SIGINT),
    and one already handled by someone else stays handled; SIGINT at Python's own default is
    taken. Only the FIRST signal, of any kind, raises: it marks ``clean_up`` as begun — as
    ``main()`` does once Quit has stopped the server — and from then on every signal is a no-op, so
    a second Ctrl+C, or a SIGTERM after one, cannot cut the clean-up short and leave the
    schedule's copy half-removed (measured, the stage-A re-check). The hook mutes them itself:
    SIG_IGN would print "Signal N ignored due to race condition" when two arrive together
    (measured). Returns what puts every signal back."""
    state = _CleanUp() if clean_up is None else clean_up
    taken: dict[int, Any] = {}

    def stop(_signum: int, _frame: object) -> None:
        if state.begun:  # the clean-up is under way: nothing may cut it short
            return
        state.begun = True
        raise KeyboardInterrupt

    for name in _STOP_SIGNALS:
        number = getattr(signal, name, None)
        if number is None:
            continue
        try:
            current = signal.getsignal(number)
            if current is signal.SIG_DFL or current is signal.default_int_handler:
                taken[number] = signal.signal(number, stop)
        except (OSError, ValueError):  # not the main thread, or not a signal this platform takes
            continue

    def restore() -> None:
        for number, before in taken.items():
            try:
                signal.signal(number, before)
            except (OSError, ValueError):
                continue

    return restore


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(sys.argv[1:] if argv is None else argv)
    # the operator's decision of 2026-12-30 (ADR-0561): before anything is started or looked up by
    # name, PATH is cleaned of every folder that is read from the working folder
    mpp_bridge.clean_own_path()
    # a native .mpp's private folder that a LODESTAR killed outright left behind (no code of it
    # ran): swept now, once it is older than any conversion can live
    mpp_bridge.sweep()
    try:
        server = serve(args.port)
    except (OSError, OverflowError):
        server = serve(0)
    url = f"http://127.0.0.1:{server.server_port}/onepager"
    _say(banner(url))
    # which .mpp converter a conversion would run — or why none (lane CONV, R-139 D4 (c))
    _say(mpp_bridge.converter_at_start())
    # the Desktop shortcut, on the first run (ADR-0541): a sentence either way, never a stop
    made = shortcut.ensure(force=args.shortcut, skip=args.no_shortcut)
    if made.note:
        _say(made.note)
    if not args.no_browser:
        # the browser opens on the LAUNCH page (ADR-0541), the studio's front door; the banner
        # names the Timeline page, the address that stays useful once the browser is open
        launch = f"http://127.0.0.1:{server.server_port}/launch"
        if not open_browser(launch):
            _say(f"No browser was opened: open {launch} in your browser.")
    clean_up = _CleanUp()
    restore = _stop_on_signals(clean_up)
    left: list[str] = []
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        # Quit gets here with no signal: from here on, none may cut the clean-up short either
        clean_up.begun = True
        # A conversion still running is ended here — its converter killed, its folder removed:
        # the request threads are daemons that server_close() does not wait for (measured), so a
        # conversion left to its thread would outlive LODESTAR, folder and converter both. It
        # goes BEFORE server_close(), so that a server that did wait for its threads would not
        # sit out a conversion's 180 s first. What it could not remove is kept to be NAMED.
        left = mpp_bridge.stop()
        server.server_close()
        restore()
    # every way out names a copy of a schedule still on disk — never "stopped" over it alone
    for folder in left:
        _say(mpp_bridge.left_behind(folder))
    _say(f"{NAME} stopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
