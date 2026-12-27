"""The record doors of a LODESTAR answer a record nested past any record, or a string that never
ends, in ONE way — in this process (R12-V2 N-4, R-189 / WP-3's R-6).

``test_lodestar_py310.py`` holds these witnesses against the BUILT archive on Python 3.10 and on
the running interpreter — and nowhere else: its module needs a 3.10 on the machine (CI's
``lodestar-py310`` job; locally it skips), and the archive is a rebuilt copy of ``src/``, so a
break in ``session_payload`` / ``pptx_read`` / ``pdf_read`` / the server's body reader showed
only there, a job later. Each door it drives is driven here too, against the tree's own server:

* **W10 / W11** — a Timeline export whose record is 1,100 levels deep is refused by name; a deck
  whose item alt text is 3,000 levels deep restores its other items (never an HTTP 500), with the
  record gone (3 items) and kept (4);
* **W12** — a studio call's body 3,000 deep is "not JSON" (HTTP 400);
* **W14** — a PDF attachment 1,100 and 3,000 deep is no record: the file carries none;
* **W15a** — a 200 KB / 60 KB string that never ends is answered at the record, the call and the
  PDF within the request's 20 s timeout (a quadratic scan holds the one lock past any answer).

The sentences are TYPED from DESIGN-R-v2 §5 and the restore's own words (default words, the
operator's to change), as ``test_lodestar_py310._DEEP_ANSWERS`` types them; the helpers that build
the decks are that module's (imported, not copied).
"""

from __future__ import annotations

import datetime as dt
import json
import socketserver
import threading
from collections.abc import Iterator
from typing import Any

import pytest
import schedule_page as sp
from lodestar_probe import ROWS, multipart, request, twin_xlsx
from test_lodestar_py310 import _nested, _pdf_attaching, _with_alt_text, _with_record_text

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports.pptx_read import read_pptx

TODAY = dt.date(2026, 9, 1)
_SAME = [("Sec-Fetch-Site", "same-origin")]
#: A PDF attachment that is no record is passed over: the file then carries none.
_NO_RECORD = "200 That file carries no slide record"
_NOT_JSON = '400 {"error": "the request body is not JSON"}'


@pytest.fixture(scope="module")
def door() -> Iterator[Any]:
    """A live server holding one Timeline list, and its real Timeline export (the deck every
    case below is made from)."""
    state = LodestarState()
    srv = LodestarServer(0, state, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    port = int(srv.server_port)
    try:
        body, ctype = multipart({}, "list.xlsx", twin_xlsx(ROWS, omit_blank=True))
        loaded = request(
            port,
            "POST",
            "/onepager/upload",
            body=body,
            headers=[("Content-Type", ctype), *_SAME],
        )
        assert loaded.status == 303
        deck = request(port, "GET", "/export/pptx/onepager", timeout=60).body
        assert json.loads(read_pptx(deck).payload or b"{}")["lodestar"]["page"] == "timeline"

        def restore(name: str, data: bytes) -> str:
            sent, kind = multipart({}, name, data)
            reply = request(
                port,
                "POST",
                "/onepager/restore/upload",
                body=sent,
                headers=[("Content-Type", kind), ("Accept", "application/json"), *_SAME],
                timeout=20,
            )
            if reply.status == 200:
                return f"200 {json.loads(reply.body)['toast']['text']}"
            return f"{reply.status} {reply.text[:120]}"

        def call(payload: bytes) -> str:
            reply = request(
                port,
                "POST",
                "/api/title",
                body=payload,
                headers=[("Content-Type", "application/json"), *_SAME],
                timeout=20,
            )
            return f"{reply.status} {reply.text[:120]}"

        yield {"deck": deck, "restore": restore, "call": call}
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def test_w10_a_record_nested_past_the_bound_is_refused_by_name(door: Any) -> None:
    record = json.loads(read_pptx(door["deck"]).payload or b"{}")
    text = json.dumps(record)
    deep = text[:-2] + ', "deep": ' + _nested(1100) + "}}"
    got = door["restore"]("deep.pptx", _with_record_text(door["deck"], deep))
    assert got == (
        "200 Nothing restored from deep.pptx: the record is nested deeper than any LODESTAR record."
    )


@pytest.mark.parametrize("kept", [False, True], ids=["record gone", "record kept"])
def test_w11_an_alt_text_nested_past_the_bound_is_skipped_never_a_500(
    door: Any, kept: bool
) -> None:
    """The deep item is not a record: the other items restore — three of four from the alt texts
    when the record is gone, four from the record kept."""
    deck = door["deck"] if kept else sp.without_record(door["deck"])
    got = door["restore"]("alt.pptx", _with_alt_text(deck, b'"deep": ' + _nested(3000).encode()))
    assert got.startswith("200 Restored the Timeline slide from list.xlsx: "), got
    assert ("4 item(s)" if kept else "3 item(s)") in got, got


def test_w12_a_studio_call_nested_past_the_bound_is_not_json(door: Any) -> None:
    assert door["call"](('{"page": "timeline", "title": ' + _nested(3000) + "}").encode()) == (
        _NOT_JSON
    )


@pytest.mark.parametrize("depth", [1100, 3000])
def test_w14_a_pdf_attachment_nested_past_the_bound_is_no_record(door: Any, depth: int) -> None:
    pdf = _pdf_attaching(('{"lodestar": ' + _nested(depth) + "}").encode())
    assert door["restore"]("deep.pdf", pdf).startswith(_NO_RECORD)


def test_w15a_a_string_that_never_ends_is_answered_at_every_door(door: Any) -> None:
    """Each door answers (its request carries a 20 s timeout: a quadratic scan holds the one lock
    past any answer and the request raises)."""
    endless = '{"lodestar": {"x": "' + '\\"' * 100_000
    assert door["restore"]("q.pptx", _with_record_text(door["deck"], endless)) == (
        "200 Nothing restored from q.pptx: the record is not JSON."
    )
    assert door["call"](('{"title": "' + '\\"' * 30_000).encode()) == _NOT_JSON
    assert door["restore"]("q.pdf", _pdf_attaching(endless.encode())).startswith(_NO_RECORD)
