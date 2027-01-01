"""LODESTAR's local web server — the standard library's ``http.server``, nothing else (ADR-0539).

LODESTAR is the One-Pager Timeline and the One-Pager Compare as a program of their own, shared as
ONE file that needs nothing but Python. So it cannot use Polaris²'s FastAPI stack: this module
is the whole server, and it is a thin adapter — every route calls the SAME action
(:mod:`schedule_forensics.web.onepager_actions`) and renders the SAME page body Polaris² does.

Security is Polaris²'s policy, imported rather than copied (:mod:`schedule_forensics.web.security`),
plus what a standard-library server needs on top — each item measured by ADR-0539's red team:

* **HTTP/1.0 framing, and every refusal closes the connection.** On HTTP/1.1 keep-alive a
  refused request whose body was never read left that body on the socket, where it was parsed as
  the NEXT request — past the Host and CSRF gates. A ``Transfer-Encoding`` (chunked) body is
  refused outright: this server never de-chunks.
* **Size before bytes.** A POST's ``Content-Length`` is checked against the cap BEFORE anything
  is read (``rfile.read(n)`` allocates ``n`` up front), then the body is read in chunks, against
  a deadline for the WHOLE body — and read and parsed BEFORE the state lock is taken, so a client
  that stalls or trickles its body holds up no other request — save one kind: a list-slot upload
  LARGER than 20 MB plus framing (a schedule may be 64 MB) takes the one-schedule-at-a-time gate
  BEFORE its body is read, so while a client trickles such a body, every other upload that size
  or a schedule is refused by name, for as long as the body may take — up to about
  :data:`BODY_DEADLINE_S` + :data:`TIMEOUT_S` (90 s as shipped), not the larger of the two: the
  deadline is checked as each chunk lands, so a read already waiting when it passes waits out
  the socket's :data:`TIMEOUT_S` first. Measured with the deadline at 1 s and the timeout at
  2 s (2026-12-04): a client that trickled to the deadline held the gate 1.00 s and was answered
  408; one that trickled 0.9 s and then fell silent held it 2.81 s, until its read timed out; a
  second such body meanwhile was refused at once, and the gate was free after each. Each
  route's cap is fixed by its route before a byte is read — the list routes the schedule cap,
  the risk register and a restore 20 MB — plus the multipart framing, so a file just over the
  file cap reaches the route and is refused by name on its page; a body past even that is
  refused unread, with the page's frame (the credit and the marking), never a bare document
  (ADR-0539's review, UILD-4). A path that ends ``/upload`` and is no upload route is refused
  before its body is read.
* **A multipart upload is pre-scanned** — a few parts, each with short headers, none that is
  itself split into parts (``multipart/*`` or ``message/*``, as the email parser reads the part's
  own headers) — or it is refused before the email parser sees it: its cost grows faster than
  the body on exactly those shapes. The boundary is ONE plain RFC 2046 parameter, and the parser
  is handed that boundary in a header rebuilt from it, never the client's header, which it would
  read its own way (review SLA-1: a duplicated, quoted or commented boundary split differently).
* **Host is exactly this server** — ``127.0.0.1:<port>`` or ``localhost:<port>`` — a stricter
  form of the SEC-3 DNS-rebinding allowlist; **SEC-2's cross-site gate** on every POST.
* **Static files come from a fixed allowlist loaded at start**, never from a path joined onto a
  request (a filesystem package would serve ``../`` from a joined path).
* **Nothing about a request is logged** — not its path, not its file name (the CUI log rule):
  ``log_message`` / ``log_error`` / ``handle_error`` are silenced, and an unexpected error is a
  generic 500 page. With no console at all (``pythonw``) the server still answers.
* **CSP, nosniff, no-referrer and frame-deny on every response**, including every refusal — the
  standard library's own error pages too (an unknown method, a malformed request line, one
  refused before its version was read: the handler's default version is HTTP/1.0, not the
  standard library's HTTP/0.9, which writes no status line and no header) — and
  ``Cache-Control: no-store`` on every page and export.
* **The cross-site gate is exact.** Without ``Sec-Fetch-Site`` an ``Origin`` must be THIS server
  (``127.0.0.1:<port>`` / ``localhost:<port>``), not any loopback port.
* **A GET from another origin is answered only as a link to a page** (R-L1 (4)): a GET or HEAD
  whose ``Sec-Fetch-Site`` is ``cross-site`` or ``same-site`` is answered only when it is a
  top-level navigation to a document (``Sec-Fetch-Mode: navigate``, ``Sec-Fetch-Dest: document``)
  of a path in :data:`PAGE_PATHS`; every other one — the state, an export, a static file — is
  refused as a cross-site POST is. Such a page cannot READ an answer, but an answer that renders
  the session TAKES the one-shot sentence a refusal left for the analyst. A GET or HEAD with NO
  ``Sec-Fetch-Site`` is refused too when it carries an ``Origin`` that is not this server's own
  (the POST door's rule, :func:`_same_origin`): a browser's WebSocket handshake carries ``Origin``
  and no fetch metadata (Chromium 158, measured: E-07-F1), so a page of another origin was
  answered — and took the sentence — that way. And a request asking to ``Upgrade`` the connection
  (``Upgrade``, or ``Connection: upgrade``) is refused whoever sends it: LODESTAR speaks no
  WebSocket, and no page of its own sends one (measured in Chromium: 0 of 96 requests). Two
  limits, named: a request with no fetch metadata and NO ``Origin`` is answered as before — a
  program on this machine sends that, and so does a browser that sends no fetch metadata for
  another site's image or link (LS-V1-X1, measured: answered, and the sentence taken); and a link
  from another site to a page opens it, and that page shows the sentence in its own window.
* **A studio call that names a field twice is refused** — the form door keeps the first of a
  repeated field, so the JSON door may not keep the last (one rule for both doors).
* **No socket is made here** — the listening socket is the standard server's own — so the Law-1
  transport census (``tests/ai/test_txlog_law1.py``) sees no new network site; only its options
  before the bind are this module's (:func:`_bind_options`: no ``SO_REUSEADDR`` on Windows).
"""

from __future__ import annotations

import datetime as dt
import http.server
import os
import socket
import socketserver
import threading
import time
from importlib.resources import files
from typing import Any
from urllib.parse import parse_qs, urlsplit

from schedule_forensics.lodestar import mpp_bridge
from schedule_forensics.web.lodestar_desk import (
    _CAPS,
    _UPLOAD_KINDS,
    UPLOAD_BODY_CAP,
    Desk,
    LodestarState,
    _html,
    _redirect,
    _Refused,
    _Reply,
    _same_origin,
    check_json_type,
    json_fields,
    may_get,
    parse_upload,
)
from schedule_forensics.web.lodestar_launch import lodestar_launch_html
from schedule_forensics.web.lodestar_shell import NAME, stopped_page
from schedule_forensics.web.lodestar_studio import PAGES
from schedule_forensics.web.onepager_common import data_date_basis, timeline_doc
from schedule_forensics.web.security import _SECURITY_HEADERS, _csrf_safe

#: Every other POST is a small form (a title, two dates, a link's two keys).
MAX_FORM_BYTES = 64 * 1024
#: A connection that sends nothing for this long is dropped...
TIMEOUT_S = 30
#: ...and a request body that has not arrived IN FULL by then is refused (a trickle of one byte
#: every few seconds would otherwise hold its thread for as long as it liked).
BODY_DEADLINE_S = 60


#: The ONLY static files LODESTAR serves (ADR-0543, LODESTAR 2.0 — none of Polaris²'s but ONE:
#: ``printguard.js``, ADR-0566's print guard, shared so both programs keep one rule): the view
#: switch (pre-paint), the A1 design tokens and the studio's styles, the slide's painter, the
#: studio's controller, the launch page's script and styles, the vendored fonts and their licence,
#: and the icon. Loaded once, at start, from the package (inside the .pyz or on disk alike); a name
#: is looked up EXACTLY — never joined onto a path — and anything else under /static/ is a 404.
STATIC_ASSETS: dict[str, str] = {
    "printguard.js": "text/javascript; charset=utf-8",
    "lodestar_view.js": "text/javascript; charset=utf-8",
    "lodestar_slide.js": "text/javascript; charset=utf-8",
    "lodestar_studio.js": "text/javascript; charset=utf-8",
    "lodestar_launch.js": "text/javascript; charset=utf-8",
    "lodestar_tokens.css": "text/css; charset=utf-8",
    "lodestar_studio.css": "text/css; charset=utf-8",
    "lodestar_launch.css": "text/css; charset=utf-8",
    "lodestar.ico": "image/x-icon",
    "fonts/LICENSE-fonts.txt": "text/plain; charset=utf-8",
    "fonts/space-grotesk-latin-500-normal.woff2": "font/woff2",
    "fonts/space-grotesk-latin-600-normal.woff2": "font/woff2",
    "fonts/space-grotesk-latin-700-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-400-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-500-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-600-normal.woff2": "font/woff2",
    "fonts/ibm-plex-sans-latin-700-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-400-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-500-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-600-normal.woff2": "font/woff2",
    "fonts/ibm-plex-mono-latin-700-normal.woff2": "font/woff2",
}


#: The PAGES a page of another origin may still open with a link (R-L1 (4); attack SK8L-01) — the
#: root's redirect, the launch screen and the two studios — and nothing else: a navigation to the
#: state, an export or a static file from another origin is refused (``_Handler._gate``).
PAGE_PATHS: frozenset[str] = frozenset({"/", "/launch", *(route for route, *_ in PAGES.values())})


def _bind_options(os_name: str) -> tuple[tuple[int, int, int], ...]:
    """The ``(level, option, value)`` set on the listening socket BEFORE it is bound — the ONE
    place (R-L1 (6)). On POSIX, ``SO_REUSEADDR`` 1 (what ``http.server`` always set: a port left
    in TIME_WAIT can be bound again at once). On Windows, NOT ``SO_REUSEADDR`` — there it lets a
    SECOND socket bind the very port a live LODESTAR listens on, another account's too — and
    ``SO_EXCLUSIVEADDRUSE`` 1 (Microsoft Learn, "Using SO_REUSEADDR and SO_EXCLUSIVEADDRUSE": "All
    server applications must set SO_EXCLUSIVEADDRUSE"). Its one cost — a port so held is not
    bound again at once after close — is harmless: ``__main__`` falls back to a free port. The
    constant exists only on Windows' Python; elsewhere a stand-in marks its place (only a test asks
    for the Windows set there, and it is never applied to a socket)."""
    if os_name == "nt":
        exclusive = getattr(socket, "SO_EXCLUSIVEADDRUSE", ~socket.SO_REUSEADDR)
        return ((socket.SOL_SOCKET, exclusive, 1),)
    return ((socket.SOL_SOCKET, socket.SO_REUSEADDR, 1),)


def load_assets() -> dict[str, tuple[bytes, str]]:
    """Every allowlisted static file's bytes and type — read once, from the package."""
    static = files("schedule_forensics.web").joinpath("static")
    out: dict[str, tuple[bytes, str]] = {}
    for name, ct in STATIC_ASSETS.items():
        node = static
        for part in name.split("/"):  # a sub-path one segment at a time: any Traversable takes it
            node = node.joinpath(part)
        out[name] = (node.read_bytes(), ct)
    return out


def _safe_header(value: str) -> str:
    """A header value that can be sent: no CR or LF (no header injection) and Latin-1 only."""
    if "\r" in value or "\n" in value:
        raise ValueError("header value carries a line break")
    value.encode("latin-1")
    return value


class LodestarServer(http.server.ThreadingHTTPServer):
    """The standard threading server, bound to 127.0.0.1 only, with the host-name lookup
    ``HTTPServer.server_bind`` performs (``getfqdn``) skipped, its socket's options before the
    bind :func:`_bind_options`'s (never ``SO_REUSEADDR`` on Windows), and every error kept off
    the console."""

    daemon_threads = True
    #: ``socketserver`` would set ``SO_REUSEADDR`` itself; :meth:`server_bind` sets the options
    allow_reuse_address = False

    def __init__(self, port: int, state: LodestarState, today: dt.date | None = None) -> None:
        #: what answers for the session (ADR-0611); this server is the wire in front of it
        self.desk = Desk(state, today=today)
        self.assets = load_assets()
        super().__init__(("127.0.0.1", port), _Handler)

    def server_bind(self) -> None:
        # the OS name is read at bind time (a test reads the Windows set on any platform)
        for level, option, value in _bind_options(os.name):
            self.socket.setsockopt(level, option, value)
        socketserver.TCPServer.server_bind(self)  # the bind itself, as the standard server does
        host, port = self.server_address[:2]
        self.server_name = str(host)
        self.server_port = int(port)

    def handle_error(self, request: object, client_address: object) -> None:
        """Say nothing: a traceback could carry a file name or a task name (the CUI log rule)."""

    @property
    def state(self) -> LodestarState:
        """The session the desk answers for."""
        return self.desk.state

    @state.setter
    def state(self, state: LodestarState) -> None:
        self.desk.state = state

    @property
    def origin_hosts(self) -> frozenset[str]:
        return frozenset({f"127.0.0.1:{self.server_port}", f"localhost:{self.server_port}"})


class _Handler(http.server.BaseHTTPRequestHandler):
    """One request. HTTP/1.0 on purpose (see the module docstring) — never raise it."""

    protocol_version = "HTTP/1.0"
    #: What a request line refused BEFORE its version is read is answered as (a malformed line,
    #: ``HTTP/2.0``, an HTTP/0.9 ``GET /x``): the standard library's ``HTTP/0.9`` writes neither a
    #: status line nor a header — so no CSP, nosniff or frame-deny (review SLA-3).
    default_request_version = "HTTP/1.0"
    timeout = TIMEOUT_S
    server: LodestarServer
    server_version = NAME
    sys_version = ""
    #: the header names this response has sent so far, and whether it is Quit's
    _sent: set[str]
    _quit: bool = False

    # ── silence: nothing about a request reaches a console or a log ──
    def log_message(self, format: str, *args: object) -> None:
        return

    def log_error(self, format: str, *args: object) -> None:
        return

    # ── the security headers on EVERY response — the standard library's own error pages too
    # (an unknown method, a malformed request line, a too-long URI): whatever sends the headers,
    # what it did not send itself is added before the headers end ──
    def send_response(self, code: int, message: str | None = None) -> None:
        self._sent = set()
        super().send_response(code, message)

    def send_header(self, keyword: str, value: str) -> None:
        sent: set[str] = getattr(self, "_sent", set())
        sent.add(keyword.lower())
        super().send_header(keyword, value)

    def end_headers(self) -> None:
        sent: set[str] = getattr(self, "_sent", set())
        for key, value in {**_SECURITY_HEADERS, "Cache-Control": "no-store"}.items():
            if key.lower() not in sent:
                super().send_header(key, value)
        super().end_headers()

    def do_GET(self) -> None:
        self._dispatch("GET")

    def do_HEAD(self) -> None:
        self._dispatch("HEAD")

    def do_POST(self) -> None:
        self._dispatch("POST")

    def do_PUT(self) -> None:
        self._dispatch("PUT")

    def do_DELETE(self) -> None:
        self._dispatch("DELETE")

    def do_PATCH(self) -> None:
        self._dispatch("PATCH")

    def do_OPTIONS(self) -> None:
        self._dispatch("OPTIONS")

    # ── the one dispatcher: gates in a fixed order, then the route, then the reply ──
    def _dispatch(self, method: str) -> None:
        self._quit = False
        try:
            self._gate(method)
            reply = self._route(method)
        except _Refused as refused:
            self.close_connection = True
            path = urlsplit(self.path).path
            reply = self.server.desk.refusal(refused, path, wants_json=self._wants_json())
        except Exception:
            self.close_connection = True
            reply = _Reply(500, b"Marco hit an unexpected error.", "text/plain; charset=utf-8")
        self._send(reply, head_only=method == "HEAD")
        if self._quit:
            # only now, with the "stopped" page written and flushed, does the server stop
            self.close_connection = True
            threading.Thread(target=self.server.shutdown, daemon=True).start()

    def _gate(self, method: str) -> None:
        host = self.headers.get("Host", "").strip().lower()
        if host not in self.server.origin_hosts:
            raise _Refused(400, "invalid host header")
        if method not in ("GET", "HEAD", "POST"):
            raise _Refused(405, "method not allowed")
        if "Transfer-Encoding" in self.headers:
            raise _Refused(400, "chunked request bodies are not accepted")
        if method == "POST":
            fetch_site, origin = self.headers.get("Sec-Fetch-Site"), self.headers.get("Origin")
            if not (
                _csrf_safe(fetch_site, origin)
                and _same_origin(fetch_site, origin, self.server.origin_hosts)
            ):
                raise _Refused(403, "cross-site request refused")
        elif not may_get(self.headers.get, self.path, self.server.origin_hosts, PAGE_PATHS):
            raise _Refused(403, "cross-site request refused")

    def _body(self, cap: int) -> bytes:
        raw = self.headers.get("Content-Length")
        if raw is None or not raw.strip().isdecimal():
            raise _Refused(411, "a POST needs a Content-Length")
        size = int(raw)
        if size > cap:
            limit = f"{cap // (1024 * 1024)} MB" if cap >= 1024 * 1024 else f"{cap // 1024} KB"
            raise _Refused(413, f"request too large (over {limit})")
        chunks: list[bytes] = []
        left = size
        deadline = time.monotonic() + BODY_DEADLINE_S
        while left > 0:
            chunk = self.rfile.read1(min(left, 65536))
            if not chunk:
                raise _Refused(400, "the request body ended early")
            if time.monotonic() > deadline:
                raise _Refused(408, "the request body took too long to arrive")
            chunks.append(chunk)
            left -= len(chunk)
        return b"".join(chunks)

    def _form(self) -> dict[str, str]:
        body = self._body(MAX_FORM_BYTES).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(body, keep_blank_values=True).items()}

    def _upload(self) -> tuple[dict[str, str], str | None, bytes]:
        """``(fields, file name, file bytes)`` of a multipart form
        (:func:`~schedule_forensics.web.lodestar_desk.parse_upload`) under its ROUTE's body cap
        (G31)."""
        ctype = self.headers.get("Content-Type", "")
        if not ctype.lower().startswith("multipart/form-data"):
            raise _Refused(400, "an upload must be multipart/form-data")
        kind = _UPLOAD_KINDS.get(urlsplit(self.path).path, "")
        return parse_upload(ctype, self._body(_CAPS.get(kind, UPLOAD_BODY_CAP)))

    def _route(self, method: str) -> _Reply:
        path = urlsplit(self.path).path
        st = self.server.state
        if method == "POST":
            if path.endswith("/upload"):
                return self._upload_route(path)
            # the body is read and parsed BEFORE the lock: a slow client holds up only itself
            if path.startswith("/api/"):
                fields = self._json_body(preview=path == "/api/preview")
                return self.server.desk.call(path, fields)
            form = self._form()
            if path == "/quit":
                with st.lock:
                    return self._stop()
            return self.server.desk.form(path, form)
        if method in ("GET", "HEAD"):
            if path == "/" or path == "":
                return _redirect("/onepager")
            if path.startswith("/static/") or path == "/favicon.ico":
                # /favicon.ico is LODESTAR's own icon (ADR-0541), not Polaris²'s; a static name is
                # looked up EXACTLY in the allowlist — never joined onto a filesystem path
                name = "lodestar.ico" if path == "/favicon.ico" else path[len("/static/") :]
                asset = self.server.assets.get(name)
                if asset is None:
                    return _Reply(404, b"not found", "text/plain; charset=utf-8")
                return _Reply(200, asset[0], asset[1], (("Cache-Control", "no-cache"),))
            with st.lock:
                return self._get(path)
        raise _Refused(405, "method not allowed")

    def _upload_route(self, path: str) -> _Reply:
        """An upload: the desk refuses what it can before the body is read and takes the gate of a
        large one; the body is read here; the desk does the rest. The gate is given back on every
        path (:class:`~schedule_forensics.web.lodestar_desk.Upload`)."""
        raw = self.headers.get("Content-Length", "")
        declared = int(raw) if raw.strip().isdecimal() else 0
        upload = self.server.desk.begin_upload(path, self.headers.get("Content-Type", ""), declared)
        try:
            fields, name, data = self._upload()
            return upload.land(fields, name, data, wants_json=self._wants_json())
        finally:
            upload.close()

    def _json_body(self, *, preview: bool) -> dict[str, Any]:
        """A studio API call's body (:func:`~schedule_forensics.web.lodestar_desk.json_fields`),
        its type asked before it is read, under the form cap."""
        check_json_type(self.headers.get("Content-Type", ""))
        return json_fields(self._body(MAX_FORM_BYTES), preview=preview)

    def _get(self, path: str) -> _Reply:
        """A page, the state or an export: the desk's — but the launch screen, which is Marco's."""
        desk = self.server.desk
        st = desk.state
        if path == "/launch":
            today = desk.dates()[0]
            # the boot screen the program opens on (ADR-0541) — outside the frame
            chosen = st.onepager_today is not None
            pages = tuple(
                (name, d, data_date_basis(st, page, d))
                for name, page, held in (
                    ("Timeline", "timeline", timeline_doc(st) is not None),
                    ("Compare", "compare", st.onepager_current is not None),
                )
                if held
                for d in (desk.dates(page)[0],)
            )
            return _html(
                lodestar_launch_html(
                    st, unclassified=st.unclassified, today=today, chosen=chosen, pages=pages
                )
            )
        return desk.get(path, urlsplit(self.path).query)

    def _wants_json(self) -> bool:
        return "application/json" in self.headers.get("Accept", "")

    def _stop(self) -> _Reply:
        """Quit: the server stops once this page is written (``_dispatch``)."""
        self._quit = True
        # every conversion is ended and its folder removed FIRST, so that the page says what
        # is still on disk — a copy of a schedule is never left unmentioned (G33, G47)
        left = mpp_bridge.stop()
        said = tuple(mpp_bridge.left_behind(folder) for folder in left)
        return _html(stopped_page(unclassified=self.server.state.unclassified, left_behind=said))

    def _send(self, reply: _Reply, *, head_only: bool) -> None:
        try:
            self.send_response(reply.status)
            self.send_header("Content-Type", reply.content_type)
            self.send_header("Content-Length", str(len(reply.body)))
            headers = dict(reply.headers)
            headers.setdefault("Cache-Control", "no-store")
            for key, value in {**_SECURITY_HEADERS, **headers}.items():
                self.send_header(key, _safe_header(value))
            if self.close_connection:
                self.send_header("Connection", "close")
            self.end_headers()
            if not head_only:
                self.wfile.write(reply.body)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True


def serve(port: int = 0, state: LodestarState | None = None) -> LodestarServer:
    """A LODESTAR server bound to 127.0.0.1 (``port`` 0: any free port the system picks)."""
    return LodestarServer(port, state or LodestarState())
