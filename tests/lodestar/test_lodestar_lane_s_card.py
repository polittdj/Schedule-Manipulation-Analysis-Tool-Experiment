"""The Timeline's file card escapes the list's file NAME (LODESTAR 2.5, stage E's fix round, lane S:
E-06-F1, TEETH on a LAW 1 escape).

E-06's verifier removed ``_e(doc.source)`` from the card (``web/lodestar_studio.py``): 92 + 164
tests passed, and the page then made elements out of a file's name. Here a name holding all five
marks HTML gives meaning to (``<`` ``>`` ``&`` ``"`` ``'``) goes through the REAL upload route — a
hand-written multipart part, as a browser writes one (its ``"`` escaped inside the quoted
``filename``) — and the elements the card's name makes are counted: none, and its text is the name.
"""

from __future__ import annotations

import datetime as dt
import socketserver
import threading
from collections.abc import Iterator
from html.parser import HTMLParser

import pytest
from lodestar_probe import ROWS, request

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 1)
#: All five marks, and nothing a path or a control-character rule strips.
NAME = "Q1 <b>bold<b> & 'single' \"double\" <img src=x onerror=alert(1)>.xlsx"
_BOUNDARY = "----lane-s-card-boundary"


@pytest.fixture
def port() -> Iterator[int]:
    srv = LodestarServer(0, LodestarState(), TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield int(srv.server_port)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _upload_named(port: int, name: str) -> int:
    quoted = name.replace("\\", "\\\\").replace('"', '\\"')
    body = (
        f'--{_BOUNDARY}\r\nContent-Disposition: form-data; name="file"; filename="{quoted}"\r\n'
        "Content-Type: application/octet-stream\r\n\r\n".encode()
        + twin_xlsx(ROWS, omit_blank=True)
        + f"\r\n--{_BOUNDARY}--\r\n".encode()
    )
    ctype = f"multipart/form-data; boundary={_BOUNDARY}"
    got = request(port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)])
    return got.status


class _Card(HTMLParser):
    """The card's name element (``ls-file-name``): its text, and every element made inside it."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.found = 0
        self.text = ""
        self.inside: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth:
            self.inside.append(tag)
            if tag not in ("img", "br", "input", "meta", "link"):  # void elements never close
                self.depth += 1
        elif ("class", "ls-file-name") in attrs:
            self.depth, self.found = 1, self.found + 1

    def handle_endtag(self, tag: str) -> None:
        if self.depth:
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.text += data


def test_a_file_name_holding_the_five_marks_makes_no_element_on_the_card(port: int) -> None:
    """LAW 1 (E-06-F1): the name arrives whole (all five marks) and the card shows it as TEXT —
    the one name element, nothing made inside it."""
    assert _upload_named(port, NAME) == 303
    page = request(port, "GET", "/onepager").text
    card = _Card()
    card.feed(page)
    assert card.found == 1, card.found
    assert card.inside == [], card.inside
    assert card.text == NAME, card.text
