"""A restored file may RAISE the session's marking, never LOWER it; a marking the reader cannot read
— ABSENT included — is CUI, applied and SAID; through EVERY door (LODESTAR 2.5, stage E's fix round,
lane S, fixer 2: LS-V2-F1 / R-103, the operator's ruling R-105, LS-V2-T2 / T3 / T4).

LS-V2-F1 (LAW 1, PRODUCT, measured by the second verifier through the program on Python 3.10 to
3.13): a CUI export whose JSON record carries NO ``marking`` key — the PowerPoint's record, the
PDF's — restored into an UNCLASSIFIED session: the CUI list landed, the marking stayed
Unclassified and the sentence named none. R-103: an absent marking is the plainest marking the
reader cannot read, and no writer of any released LODESTAR omits the key (48 archives read), so it
is CUI — applied and said, as R-98 rules for a present one that is neither word.

R-105 (the operator, 2026-12-10, "Do whatever you recommend" to "NEVER"): a restore may raise the
session's marking, NEVER lower it. A file saved as Unclassified, restored into a CUI session, leaves
the session CUI and the restore's sentence says so — on the scripted route's toast and on the
landed page's banner with scripting off. Only the analyst's own switch lowers the marking.

The doors: the Excel workbook's settings sheet; the PowerPoint's record (custom XML); a PowerPoint
that LOST its record (the Title's alt text); the PDF's embedded record — each restored through the
Timeline's and Compare's restore route, by the plain form and by the scripted fetch, for a Timeline
and a Compare record. LS-V2-T2 (M3): a padded or re-cased ``unclassified`` is not the word — it is
a marking the reader cannot read, so CUI. LS-V2-T3 / T4 (M5, M6): the workbook's marking ROW removed
and the record-less deck's marking key removed are absent markings — CUI.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re
import socketserver
import threading
import zipfile
import zlib
from collections.abc import Callable, Iterator
from dataclasses import dataclass

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState

TODAY = dt.date(2026, 9, 1)
SAID_CUI = "and marking CUI applied to both pages."
SAID_UNCLASSIFIED = "and marking Unclassified applied to both pages."
#: R-105's default words (the operator's to change at close-out).
KEPT_CUI = (
    "This file was saved as Unclassified. The session stays marked CUI; use the marking switch if "
    "this session should be Unclassified."
)
#: A value standing for "the key / row removed".
ABSENT = object()


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState

    @property
    def port(self) -> int:
        return int(self.server.server_port)


def _serve() -> tuple[LodestarServer, LodestarState, threading.Thread]:
    st = LodestarState()
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    return srv, st, thread


def _stop(srv: LodestarServer, thread: threading.Thread) -> None:
    socketserver.BaseServer.shutdown(srv)
    srv.server_close()
    thread.join(timeout=10)


@pytest.fixture
def live() -> Iterator[Live]:
    srv, st, thread = _serve()
    try:
        yield Live(srv, st)
    finally:
        _stop(srv, thread)


def _mark(port: int, marking: str) -> None:
    assert form(port, "/marking", {"marking": marking, "next": "/onepager"}).status == 303


#: ``(record page, marking) -> {format: the program's own export}`` — made once, by the program.
Exports = dict[tuple[str, str], dict[str, bytes]]


@pytest.fixture(scope="module")
def exports() -> Iterator[Exports]:
    srv, _st, thread = _serve()
    port = int(srv.server_port)
    try:
        assert upload(port, "/onepager/upload", ROWS, "the list.xlsx").status == 303
        for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
            got = upload(port, "/onepager-compare/upload", rows, f"{slot}.xlsx", slot=slot)
            assert got.status == 303
        made: Exports = {}
        for marking in ("cui", "unclassified"):
            _mark(port, marking)
            for page, stem in (("timeline", "onepager"), ("compare", "onepager-compare")):
                made[(page, marking)] = {
                    fmt: request(port, "GET", f"/export/{fmt}/{stem}").body
                    for fmt in ("xlsx", "pptx", "pdf")
                }
        yield made
    finally:
        _stop(srv, thread)


# ── the four doors, each with its marking rewritten (or removed) ──────────────────────────────


def _zip_edit(
    data: bytes, edits: dict[str, Callable[[bytes], bytes]], drop: tuple[str, ...] = ()
) -> bytes:
    out = io.BytesIO()
    hits = 0
    with zipfile.ZipFile(io.BytesIO(data)) as zin, zipfile.ZipFile(out, "w") as zout:
        for member in zin.namelist():
            if member in drop:
                continue
            body = zin.read(member)
            if member in edits:
                body = edits[member](body)
                hits += 1
            zout.writestr(member, body)
    assert hits == len(edits)  # every member the test means to change was there
    return out.getvalue()


def _record_with(text: str, value: object) -> str:
    rec = json.loads(text)
    assert rec["lodestar"]["marking"] in ("cui", "unclassified")  # the writer's own word
    if value is ABSENT:
        del rec["lodestar"]["marking"]
    else:
        rec["lodestar"]["marking"] = value
    return json.dumps(rec)


def _xlsx(data: bytes, value: object) -> bytes:
    """The settings sheet's marking row removed (ABSENT) or its value cell replaced."""

    def edit(body: bytes) -> bytes:
        text = body.decode("utf-8")
        row = re.search(
            r'<row r="(\d+)"><c r="A\d+" s="0" t="inlineStr"><is><t>marking</t></is></c>.*?</row>',
            text,
        )
        assert row is not None
        n = row.group(1)
        head = f'<row r="{n}"><c r="A{n}" s="0" t="inlineStr"><is><t>marking</t></is></c>'
        if value is ABSENT:
            new = ""
        else:
            cell = html.escape(str(value), quote=True)
            new = (
                f'{head}<c r="B{n}" s="0" t="inlineStr"><is>'
                f'<t xml:space="preserve">{cell}</t></is></c></row>'
            )
        return (text[: row.start()] + new + text[row.end() :]).encode("utf-8")

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        (sheet,) = [n for n in z.namelist() if b"<t>marking</t>" in z.read(n)]
    return _zip_edit(data, {sheet: edit})


def _pptx(data: bytes, value: object) -> bytes:
    """The record the PowerPoint carries (its custom XML part), its marking replaced."""

    def edit(body: bytes) -> bytes:
        text = body.decode("utf-8")
        found = re.search(r"(<lodestar[^>]*>)(.*)(</lodestar>)", text, re.S)
        assert found is not None
        rec = _record_with(html.unescape(found.group(2)), value)
        return (
            text[: found.start(2)] + html.escape(rec, quote=False) + text[found.end(2) :]
        ).encode()

    return _zip_edit(data, {"customXml/item1.xml": edit})


def _deck(data: bytes, value: object) -> bytes:
    """A PowerPoint that LOST its record — the custom XML part gone — whose Title's alt-text
    settings carry the marking replaced (or removed)."""

    def edit(body: bytes) -> bytes:
        text = body.decode("utf-8")
        found = re.search(r'descr="LODESTAR slide: ([^"]*)"', text)
        assert found is not None
        settings = json.loads(html.unescape(found.group(1)))
        assert settings["marking"] in ("cui", "unclassified")
        if value is ABSENT:
            del settings["marking"]
        else:
            settings["marking"] = value
        alt = html.escape(json.dumps(settings), quote=True)
        return (text[: found.start(1)] + alt + text[found.end(1) :]).encode()

    gone = ("customXml/item1.xml", "customXml/itemProps1.xml", "customXml/_rels/item1.xml.rels")
    return _zip_edit(data, {"ppt/slides/slide1.xml": edit}, drop=gone)


def _pdf(data: bytes, value: object) -> bytes:
    """The record the PDF embeds, its marking replaced — written back as a plain stream."""
    found = re.search(rb"/Type\s*/EmbeddedFile\b", data)
    assert found is not None
    obj = data.rfind(b"obj", 0, found.start())
    head = re.compile(rb"\bstream(?:\r\n|\n|\r)").search(data, found.start())
    assert head is not None
    end = data.find(b"endstream", head.end())
    raw = data[head.end() : end]
    flate = b"FlateDecode" in data[obj + 3 : head.start()]
    body = zlib.decompress(raw) if flate else raw.rstrip(b"\r\n")
    new = _record_with(body.decode("utf-8"), value).encode("utf-8")
    framed = b"\n<< /Type /EmbeddedFile /Length %d >>\nstream\n" % len(new)
    return data[: obj + 3] + framed + new + b"\n" + data[end:]


#: ``door -> (the export's format, the rewrite)``.
DOORS: dict[str, tuple[str, Callable[[bytes, object], bytes]]] = {
    "xlsx": ("xlsx", _xlsx),
    "pptx-record": ("pptx", _pptx),
    "pptx-without-record": ("pptx", _deck),
    "pdf": ("pdf", _pdf),
}
ROUTES = {
    "timeline-route": "/onepager/restore/upload",
    "compare-route": "/onepager-compare/restore/upload",
}


def _restore(live: Live, route: str, name: str, data: bytes, *, session: str, fetch: bool) -> str:
    """Restore ``data`` into a session marked ``session`` holding another list; the sentence the
    analyst is shown (the toast with scripting, the landed page's banner without)."""
    assert upload(live.port, "/onepager/upload", PRIOR_ROWS, "kept list.xlsx").status == 303
    _mark(live.port, session)
    assert live.state.unclassified is (session == "unclassified")
    for page in ("/onepager", "/onepager-compare"):  # nothing waiting on either page
        request(live.port, "GET", page)
    body, ctype = multipart({}, name, data)
    headers = [("Content-Type", ctype)]
    if fetch:
        headers.append(("Accept", "application/json"))
    got = request(live.port, "POST", route, body=body, headers=headers)
    if fetch:
        assert got.status == 200, got.body[:300]
        toast = json.loads(got.body)["toast"]
        assert toast["status"] == "pass", toast
        return str(toast["text"])
    assert got.status == 303, got.body[:300]
    landed = got.headers.get("location")
    st = live.state
    said = st.onepager_compare_msg if landed == "/onepager-compare" else st.onepager_msg
    assert said and not (
        st.onepager_compare_is_error if landed == "/onepager-compare" else st.onepager_is_error
    ), said
    return str(said)


_EVERY_DOOR = pytest.mark.parametrize("door", list(DOORS))
_EVERY_ROUTE = pytest.mark.parametrize("route", list(ROUTES))
_BOTH_MODES = pytest.mark.parametrize("fetch", [False, True], ids=["no-script", "scripted"])
_BOTH_RECORDS = pytest.mark.parametrize("record", ["timeline", "compare"])


@_BOTH_RECORDS
@_BOTH_MODES
@_EVERY_ROUTE
@_EVERY_DOOR
def test_a_record_with_no_marking_at_all_is_cui_applied_and_said(
    live: Live, exports: Exports, door: str, route: str, fetch: bool, record: str
) -> None:
    """LS-V2-F1 / R-103 (LAW 1): a CUI export whose marking is GONE (the JSON key, the workbook's
    row, the deck's alt-text key), restored into an UNCLASSIFIED session: CUI afterwards, said."""
    fmt, rewrite = DOORS[door]
    data = rewrite(exports[(record, "cui")][fmt], ABSENT)
    said = _restore(live, ROUTES[route], f"x.{fmt}", data, session="unclassified", fetch=fetch)
    assert live.state.unclassified is False
    assert SAID_CUI in said, said


@_BOTH_RECORDS
@_BOTH_MODES
@_EVERY_ROUTE
@_EVERY_DOOR
def test_a_file_saved_as_unclassified_never_lowers_a_cui_session_and_says_so(
    live: Live, exports: Exports, door: str, route: str, fetch: bool, record: str
) -> None:
    """R-105 (LAW 1, the operator's ruling): an UNCLASSIFIED export, untouched, restored into a
    CUI session: the session STAYS CUI, the slide is restored, and the sentence says why the
    marking did not follow the file — never that it was applied."""
    fmt, _rewrite = DOORS[door]
    data = exports[(record, "unclassified")][fmt]
    if door == "pptx-without-record":
        data = _deck(data, "unclassified")
    said = _restore(live, ROUTES[route], f"u.{fmt}", data, session="cui", fetch=fetch)
    assert live.state.unclassified is False
    assert KEPT_CUI in said, said
    assert "marking Unclassified" not in said and "marking CUI applied" not in said, said


@_BOTH_RECORDS
@_EVERY_DOOR
def test_a_cui_file_still_raises_an_unclassified_session(
    live: Live, exports: Exports, door: str, record: str
) -> None:
    """The other direction stays as built: a CUI export raises an UNCLASSIFIED session to CUI and
    says so (R-105: "A CUI record … still raises an Unclassified session")."""
    fmt, _rewrite = DOORS[door]
    data = exports[(record, "cui")][fmt]
    if door == "pptx-without-record":
        data = _deck(data, "cui")
    said = _restore(
        live, ROUTES["timeline-route"], f"c.{fmt}", data, session="unclassified", fetch=False
    )
    assert live.state.unclassified is False
    assert SAID_CUI in said and KEPT_CUI not in said, said


@_BOTH_RECORDS
@_EVERY_DOOR
def test_an_unclassified_file_into_an_unclassified_session_stays_unclassified(
    live: Live, exports: Exports, door: str, record: str
) -> None:
    """The control: Unclassified into Unclassified — nothing to raise, nothing lowered, said."""
    fmt, _rewrite = DOORS[door]
    data = exports[(record, "unclassified")][fmt]
    if door == "pptx-without-record":
        data = _deck(data, "unclassified")
    said = _restore(
        live, ROUTES["timeline-route"], f"u.{fmt}", data, session="unclassified", fetch=False
    )
    assert live.state.unclassified is True
    assert SAID_UNCLASSIFIED in said and KEPT_CUI not in said, said


#: LS-V2-T2 (M3): ``unclassified`` padded or re-cased is NOT the word: unreadable, so CUI.
_NOT_THE_WORD = {
    "trailing-space": "unclassified ",
    "leading-space": " unclassified",
    "upper-case": "UNCLASSIFIED",
    "capitalised": "Unclassified",
    "trailing-newline": "unclassified\n",
}


@pytest.mark.parametrize("value", list(_NOT_THE_WORD))
@_EVERY_DOOR
def test_a_padded_or_recased_unclassified_is_not_the_word_and_reads_as_cui(
    live: Live, exports: Exports, door: str, value: str
) -> None:
    """LS-V2-T2 (LAW 1): a CUI export whose marking reads ``unclassified`` with a space, a newline
    or another case, restored into an UNCLASSIFIED session: CUI afterwards, said — only the exact
    word the writer writes is Unclassified (R-98, R-110)."""
    fmt, rewrite = DOORS[door]
    data = rewrite(exports[("timeline", "cui")][fmt], _NOT_THE_WORD[value])
    said = _restore(
        live, ROUTES["timeline-route"], f"p.{fmt}", data, session="unclassified", fetch=False
    )
    assert live.state.unclassified is False
    assert SAID_CUI in said, said
