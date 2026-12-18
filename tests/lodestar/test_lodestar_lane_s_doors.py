"""LODESTAR's doors against a page of another origin that sends NO fetch metadata, and the address
the real server listens on (LODESTAR 2.5, stage E's fix round, lane S: E-07-F1, E-07-T1).

E-07-F1 (LAW 1, confirmed by two verifiers): a browser's WebSocket handshake carries ``Origin`` and
``Upgrade`` but no ``Sec-Fetch-*`` (Chromium 158, measured), and ``_may_get`` let every GET with no
``Sec-Fetch-Site`` through — so a page of another origin was answered 200 for the state, a page and
an export, and its answer TOOK the one-shot sentence a refusal had left for the analyst. The rule
now: with no ``Sec-Fetch-Site`` an ``Origin`` must be this server's own (the POST door's rule), and
a request asking to ``Upgrade`` the connection is refused whoever sends it (LODESTAR speaks no
WebSocket; no page of its own sends one — 0 of 96 requests of a real Chromium session, measured
by the builder). Each case is checked by its OUTCOME: the sentence still waits for the analyst.
The controls — a program with no headers, a link from another page, the page's own requests, an
address-bar navigation — are still answered, the last two in a real Chromium.

E-07-T1 (a LAW 1 guard with no teeth): nothing pinned the listening address — the server bound to
``0.0.0.0`` and 385 tests passed. The real server's own bound socket is read here.
"""

from __future__ import annotations

import datetime as dt
import http.server
import json
import socket
import socketserver
import threading
import time
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any

import pytest
from lodestar_probe import Reply, form, request

from schedule_forensics.lodestar.server import LodestarServer, LodestarState, serve
from web.browser_chrome import chrome_kwargs

TODAY = dt.date(2026, 9, 1)
#: The one-shot sentence a refused date window leaves on the Compare page (the server tests' own).
_ONE_SHOT = "Date window not applied"


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState

    @property
    def port(self) -> int:
        return int(self.server.server_port)


@pytest.fixture
def live() -> Iterator[Live]:
    state = LodestarState(onepager_today=TODAY)
    srv = serve(0, state)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield Live(srv, state)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _leave_the_sentence(live: Live) -> None:
    window = {"start": "2027-05-01", "end": "2027-01-01", "action": "apply"}
    assert form(live.port, "/onepager-compare/window", window).status == 303
    assert (live.state.onepager_compare_msg or "").startswith(_ONE_SHOT)


def _refused_as_cross_site(reply: Reply) -> bool:
    return (
        reply.status == 403
        and json.loads(reply.body) == {"error": "cross-site request refused"}
        and "content-disposition" not in reply.headers
    )


#: The handshake a browser sends for ``new WebSocket(...)`` — no ``Sec-Fetch-*`` at all.
_HANDSHAKE = [
    ("Connection", "Upgrade"),
    ("Upgrade", "websocket"),
    ("Sec-WebSocket-Version", "13"),
    ("Sec-WebSocket-Key", "AAAAAAAAAAAAAAAAAAAAAA=="),
]
_FOREIGN = "http://localhost:5000"

#: ``id -> (headers, path)``: requests with NO ``Sec-Fetch-Site`` that must be refused.
_REFUSED = {
    "foreign-handshake-state": ([("Origin", _FOREIGN), *_HANDSHAKE], "/api/state?page=compare"),
    "foreign-handshake-page": ([("Origin", _FOREIGN), *_HANDSHAKE], "/onepager-compare"),
    "foreign-handshake-export": ([("Origin", _FOREIGN), *_HANDSHAKE], "/export/pdf/onepager"),
    "foreign-handshake-static": ([("Origin", _FOREIGN), *_HANDSHAKE], "/static/lodestar_studio.js"),
    "foreign-origin-no-upgrade": ([("Origin", _FOREIGN)], "/api/state?page=compare"),
    "another-loopback-port": ([("Origin", "http://127.0.0.1:1")], "/api/state?page=compare"),
    "origin-null": ([("Origin", "null")], "/onepager-compare"),
    "own-origin-upgrade": ([("Origin", "OWN"), *_HANDSHAKE], "/api/state?page=compare"),
    "no-origin-upgrade": (_HANDSHAKE, "/api/state?page=compare"),
    "connection-upgrade-only": ([("Connection", "keep-alive, Upgrade")], "/onepager-compare"),
}


@pytest.mark.parametrize("case", list(_REFUSED))
def test_a_get_with_no_fetch_metadata_from_another_origin_or_asking_to_upgrade_is_refused(
    live: Live, case: str
) -> None:
    """LAW 1 (E-07-F1): refused as a cross-site request is (403, nothing served), BEFORE the
    session is read — so the analyst's next page still shows the one-shot sentence. HEAD alike."""
    _leave_the_sentence(live)
    raw, path = _REFUSED[case]
    own = f"http://127.0.0.1:{live.port}"
    headers = [(k, own if v == "OWN" else v) for k, v in raw]
    for method in ("GET", "HEAD"):
        got = request(live.port, method, path, headers=headers)
        assert got.status == 403, (case, method, got.status, got.body[:120])
        if method == "GET":
            assert _refused_as_cross_site(got), (case, got.body[:120])
            assert _ONE_SHOT not in got.text
        assert (live.state.onepager_compare_msg or "").startswith(_ONE_SHOT), (case, method)
    assert _ONE_SHOT in request(live.port, "GET", "/onepager-compare").text


#: ``id -> (headers, path, status)``: what must still be ANSWERED.
_ANSWERED = {
    # a program on this machine (no headers at all): the named limit, as before
    "a-program": ([], "/api/state?page=compare", 200),
    # an old browser's own page: its Origin is this server's
    "own-origin-no-metadata": ([("Origin", "OWN")], "/api/state?page=compare", 200),
    # a link from another page (fetch metadata present): a PAGE still opens
    "a-link": (
        [
            ("Sec-Fetch-Site", "cross-site"),
            ("Sec-Fetch-Mode", "navigate"),
            ("Sec-Fetch-Dest", "document"),
            ("Origin", _FOREIGN),
        ],
        "/onepager",
        200,
    ),
    # every navigation a browser makes carries this header — it is NOT an Upgrade
    "upgrade-insecure-requests": (
        [("Sec-Fetch-Site", "none"), ("Upgrade-Insecure-Requests", "1")],
        "/onepager-compare",
        200,
    ),
    # the page's own fetch: same-origin metadata AND its own Origin
    "own-fetch": (
        [("Sec-Fetch-Site", "same-origin"), ("Origin", "OWN")],
        "/api/state?page=compare",
        200,
    ),
}


@pytest.mark.parametrize("case", list(_ANSWERED))
def test_the_analysts_own_requests_and_a_link_are_still_answered(live: Live, case: str) -> None:
    raw, path, status = _ANSWERED[case]
    own = f"http://127.0.0.1:{live.port}"
    headers = [(k, own if v == "OWN" else v) for k, v in raw]
    assert request(live.port, "GET", path, headers=headers).status == status, case


# ── E-07-T1: the address the real server listens on ──────────────────────────────────────────


@pytest.mark.parametrize("port", [0, "busy"])
def test_the_real_server_listens_on_the_loopback_address_only(port: object) -> None:
    """LAW 1: the bound socket's OWN address is 127.0.0.1, IPv4 — read from the socket, not from
    what was asked; on a free port and on the program's fall-back (the preferred port taken)."""
    holder = None
    asked = 0
    if port == "busy":
        holder = socket.socket()
        holder.bind(("127.0.0.1", 0))
        holder.listen()
        asked = holder.getsockname()[1]
    srv = None
    try:
        try:
            srv = serve(asked)
        except OSError:
            srv = serve(0)  # what ``__main__.main`` does when the preferred port is taken
        host, bound_port = srv.socket.getsockname()[:2]
        assert srv.socket.family == socket.AF_INET
        assert host == "127.0.0.1", host
        assert bound_port == srv.server_port
    finally:
        if srv is not None:
            srv.server_close()
        if holder is not None:
            holder.close()


# ── in a real Chromium ─────────────────────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def browser() -> Iterator[Any]:
    pytest.importorskip("playwright", reason="playwright not installed (runtime stays stdlib-only)")
    from playwright.sync_api import sync_playwright

    pw = sync_playwright().start()
    b = pw.chromium.launch(**chrome_kwargs())
    yield b
    b.close()
    pw.stop()


class _ForeignPage(http.server.BaseHTTPRequestHandler):
    """A page of ANOTHER origin (another port of this machine) — its one page opens a WebSocket
    to LODESTAR and writes how it ended into ``document.title``."""

    target = ""

    def log_message(self, format: str, *args: object) -> None:  # quiet
        return

    def do_GET(self) -> None:
        body = (
            "<!doctype html><title>start</title><script>"
            f"const ws = new WebSocket('ws://127.0.0.1:{self.target}/api/state?page=compare');"
            "ws.onopen = () => { document.title = 'open'; };"
            "ws.onerror = () => { document.title = 'error'; };"
            "ws.onclose = () => { if (document.title !== 'error') document.title = 'closed'; };"
            "</script>"
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def test_in_chromium_a_foreign_pages_websocket_takes_nothing_and_the_analysts_page_works(
    live: Live, browser: Any
) -> None:
    """E-07-F1 in the browser that showed it: a page of another origin opens a WebSocket to the
    state route — the sentence still waits; then the analyst's own address-bar navigation opens
    the page (200, the sentence shown) and that page's own ``fetch`` of the state is answered."""
    _leave_the_sentence(live)
    handler = type("Foreign", (_ForeignPage,), {"target": str(live.port)})
    foreign = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=foreign.serve_forever, daemon=True)
    thread.start()
    ctx = browser.new_context()
    try:
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{foreign.server_port}/")
        deadline = time.monotonic() + 10
        while page.title() == "start" and time.monotonic() < deadline:
            page.wait_for_timeout(100)
        assert page.title() == "error", page.title()  # refused: no socket opened
        assert (live.state.onepager_compare_msg or "").startswith(_ONE_SHOT)
        # the analyst types the address: answered, and the page shows the sentence
        got = page.goto(f"http://127.0.0.1:{live.port}/onepager-compare")
        assert got is not None and got.status == 200
        assert _ONE_SHOT in page.content()
        assert live.state.onepager_compare_msg is None  # the analyst's page took it
        # the page's own same-origin request is answered
        status = page.evaluate("fetch('/api/state?page=compare').then((r) => r.status)")
        assert status == 200
    finally:
        ctx.close()
        foreign.shutdown()
        foreign.server_close()
        thread.join(timeout=10)
