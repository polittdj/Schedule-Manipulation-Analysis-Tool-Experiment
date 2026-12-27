"""Where lanes S and X of LODESTAR 2.5 meet (LAW 1; the lead's ruling R-108: J1 and X2).

**J1 — a CUI list left by a failed restore is never exported under an "Unclassified" header.**
Lane X made every workbook's printed header and footer follow the session's marking (R-77 (2),
R-92). Before it, every workbook said ADR-0113's CUI words whatever the session — so when the
restore bug E-14-F1 (lane S) left a CUI export's lists on an UNCLASSIFIED session (the record's
data date was judged AFTER its lists were written and BEFORE its marking was applied; HTTP 500),
the workbook's over-marking masked it. With lane X alone that same workbook says "Unclassified"
over the CUI list (lane X's second verifier measured it on the timeline and the Compare workbook:
R-97 N1, LX-V2 J1). Lane S's fix judges everything that can refuse BEFORE the session is touched,
so nothing of the refused file reaches any workbook. R-97 made the order a rule ("lane X is never
carried in before lane S"); nothing held it. These tests hold it through the REAL routes: a CUI
export whose ``today`` cell was typed over in a spreadsheet (2/7/2025 becomes its serial NUMBER),
dropped on an UNCLASSIFIED session holding another list (and, the control, on a CUI one), then
every list workbook the server exports is read. Seen RED on lane X's tree alone, green on the join.

**X2 — the marking toast names every carrier the switch reaches.** The toast said "the page bars
and every PowerPoint now carry it" — true before lane X but incomplete after it, beside the
corrected switch title and tour. Its words now name the PDF and the Excel exports too, and the
test below MEASURES each carrier it names after each switch (the bars of both pages and the launch
screen, both PowerPoints, both PDFs, all four workbooks), so the toast cannot claim a carrier that
does not follow. No test pinned the toast's words before (grep: none).

Every oracle is typed here: the four marking sentences, the PDF's WinAnsi spelling of the bullet
(octal ``\\225``), Excel's serial of 2025-02-07, and a list whose task names appear nowhere else.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import socketserver
import threading
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections.abc import Iterator
from dataclasses import dataclass
from html.parser import HTMLParser

import pytest
from lodestar_probe import HEAD, PRIOR_ROWS, ROWS, Reply, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web.lodestar_history import capture

TODAY = dt.date(2026, 9, 1)
#: The slide strips' and the pages' two sentences (htmlkit's, typed here).
CUI = "Controlled Unclassified Information • CUI"
UNC = "Unclassified • no CUI controls asserted"
#: What a CUI session's workbook prints on every sheet (ADR-0113's words, unchanged by lane X).
ADR0113 = "CONTROLLED UNCLASSIFIED INFORMATION (CUI)"
#: The four workbooks the server exports — the two that carry a list, and the two templates.
LIST_BOOKS = ("/export/xlsx/onepager", "/export/xlsx/onepager-compare")
TEMPLATE_BOOKS = ("/export/xlsx/onepager-template", "/export/xlsx/risks-template")
DECKS = ("/export/pptx/onepager", "/export/pptx/onepager-compare")
PDFS = ("/export/pdf/onepager", "/export/pdf/onepager-compare")
PAGES = ("/onepager", "/onepager-compare", "/launch")
#: The record's refusal, in the house words (lane S: ``session_payload.DATA_DATE_REFUSED``).
REFUSED_DATE = "the record's data date is not a date written yyyy-mm-dd"
#: The CUI list: a word in its task names that no other list of this module holds, so a workbook
#: that carries any of it is seen to carry the CUI list.
SECRET = "Kestrel"
CUI_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Alpha", f"{SECRET} engine test", "1/15/2027", "2/15/2027", ""),
    ("Beta", f"{SECRET} shipment", "3/1/2027", "3/1/2027", ""),
)
#: 2/7/2025 typed into the record's General ``today`` cell: Excel keeps its serial, a NUMBER cell.
TYPED_SERIAL = (dt.date(2025, 2, 7) - dt.date(1899, 12, 30)).days
_XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState

    @property
    def port(self) -> int:
        return int(self.server.server_port)


def _serve() -> tuple[Live, threading.Thread]:
    st = LodestarState()
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    return Live(srv, st), thread


@pytest.fixture
def two() -> Iterator[tuple[Live, Live]]:
    """Two LODESTAR sessions: one that EXPORTS the CUI file, one that RECEIVES it."""
    a, ta = _serve()
    b, tb = _serve()
    try:
        yield a, b
    finally:
        for live, thread in ((a, ta), (b, tb)):
            socketserver.BaseServer.shutdown(live.server)
            live.server.server_close()
            thread.join(timeout=10)


@pytest.fixture
def live() -> Iterator[Live]:
    one, thread = _serve()
    try:
        yield one
    finally:
        socketserver.BaseServer.shutdown(one.server)
        one.server.server_close()
        thread.join(timeout=10)


def _mark(live: Live, word: str) -> None:
    assert form(live.port, "/marking", {"marking": word, "next": "/onepager"}).status == 303
    assert live.state.unclassified is (word == "unclassified")


def _load(live: Live, page: str, current: tuple[tuple[object, ...], ...], name: str) -> None:
    if page == "timeline":
        assert upload(live.port, "/onepager/upload", current, name).status == 303
    else:
        for slot, rows in (("prior", PRIOR_ROWS), ("current", current)):
            assert (
                upload(live.port, "/onepager-compare/upload", rows, name, slot=slot).status == 303
            )


def _cui_export(live: Live, page: str, *, typed: bool) -> bytes:
    """The CUI list's workbook, exported from a CUI session with a data date — its record's
    ``today`` cell then typed over (``typed``) the way a spreadsheet leaves it."""
    _load(live, page, CUI_ROWS, "cui list.xlsx")
    _mark(live, "cui")
    assert form(live.port, "/onepager/today", {"today": "2027-03-01", "action": "apply"}).status
    stem = "onepager" if page == "timeline" else "onepager-compare"
    exported = request(live.port, "GET", f"/export/xlsx/{stem}")
    assert exported.status == 200
    if not typed:
        return exported.body
    was = b'<c r="B7" s="0" t="inlineStr"><is><t>2027-03-01</t></is></c>'
    now = f'<c r="B7" s="0"><v>{TYPED_SERIAL}</v></c>'.encode()
    out = io.BytesIO()
    hits = 0
    with zipfile.ZipFile(io.BytesIO(exported.body)) as zin, zipfile.ZipFile(out, "w") as zout:
        for member in zin.namelist():
            data = zin.read(member)
            if b"<t>today</t>" in data:
                hits += data.count(was)
                data = data.replace(was, now)
            zout.writestr(member, data)
    assert hits == 1  # exactly the one cell changed
    return out.getvalue()


def _drop(live: Live, page: str, data: bytes, *, fetch: bool) -> Reply:
    body, ctype = multipart({}, "typed.xlsx", data)
    headers = [("Content-Type", ctype)]
    if fetch:
        headers.append(("Accept", "application/json"))
    path = "/onepager/restore/upload" if page == "timeline" else "/onepager-compare/restore/upload"
    return request(live.port, "POST", path, body=body, headers=headers)


def _book(data: bytes) -> tuple[set[str], str]:
    """A workbook's printed marking — every sheet's header AND footer, as a set — and the text of
    every cell of every sheet, read through an XML parser."""
    marks: set[str] = set()
    cells: list[str] = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            if not re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name):
                continue
            root = ET.fromstring(z.read(name))
            hf = root.find(f"{_XML}headerFooter")
            assert hf is not None, name
            for part in ("oddHeader", "oddFooter"):
                marks.add((hf.findtext(f"{_XML}{part}") or "").removeprefix("&C"))
            cells.extend(t.text or "" for t in root.iter(f"{_XML}t"))
    return marks, "\n".join(cells)


def _whole(live: Live) -> tuple[object, ...]:
    st = live.state
    return capture(st), [s.label for s in st.history.past], [s.label for s in st.history.future]


# ── J1 ───────────────────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("fetch", [False, True], ids=["form-route", "fetch-route"])
@pytest.mark.parametrize("page", ["timeline", "compare"])
@pytest.mark.parametrize("session", ["unclassified", "cui"])
def test_a_cui_list_left_by_a_failed_restore_is_never_exported_under_an_unclassified_header(
    two: tuple[Live, Live], session: str, page: str, fetch: bool
) -> None:
    """LAW 1 (R-108 J1, R-97 N1): a CUI export whose data date was typed over, dropped on a
    session marked ``session`` that holds OTHER lists; then every list workbook is exported. A
    workbook that carries any of the CUI list prints ADR-0113's words on every sheet — never
    "Unclassified". With lane S the file is refused before the session is touched, so no
    workbook carries it at all, and the session's own lists keep their own, true marking.

    RED on lane X's tree alone (the session took the CUI list, kept "Unclassified", answered
    500): the first assertion below, by its message."""
    exporter, receiver = two
    data = _cui_export(exporter, page, typed=True)
    _load(receiver, "timeline", PRIOR_ROWS, "kept list.xlsx")
    _load(receiver, "compare", ROWS, "kept list.xlsx")
    _mark(receiver, session)
    before = _whole(receiver)
    got = _drop(receiver, page, data, fetch=fetch)
    own = UNC if session == "unclassified" else ADR0113
    for route in LIST_BOOKS:
        book = request(receiver.port, "GET", route)
        assert book.status == 200, (route, book.body[:200])
        marks, cells = _book(book.body)
        if SECRET in cells:
            assert marks == {ADR0113}, (
                f"{route}: the CUI list a failed restore left on the session is exported under "
                f"{sorted(marks)}"
            )
        # the session's own lists, under the session's own marking — the reader above can see
        # "Unclassified": it is what an UNCLASSIFIED session's kept list honestly prints
        assert marks == {own}, (route, marks)
        assert SECRET not in cells, f"{route}: the refused file's list reached the workbook"
    # the refusal itself: by name, no 500, the session unchanged to the byte
    said = f"Nothing restored from typed.xlsx: {REFUSED_DATE}."
    if fetch:
        assert got.status == 200, got.body[:200]
        assert json.loads(got.body)["toast"]["text"] == said
    else:
        assert got.status == 303, got.body[:200]
        msg = (
            receiver.state.onepager_msg
            if page == "timeline"
            else receiver.state.onepager_compare_msg
        )
        assert msg == said
    assert _whole(receiver) == before
    assert receiver.state.unclassified is (session == "unclassified")


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_same_record_untyped_restores_and_its_workbook_says_cui(
    two: tuple[Live, Live], page: str
) -> None:
    """The control that gives J1 its teeth: the SAME CUI export with its date untouched, dropped
    on an UNCLASSIFIED session, restores — the file RAISES the session to CUI (R-105) — and the
    workbook that now carries the CUI list (the reader above SEES it: :data:`SECRET` in its
    cells) prints ADR-0113's words on every sheet."""
    exporter, receiver = two
    data = _cui_export(exporter, page, typed=False)
    _load(receiver, "timeline", PRIOR_ROWS, "kept list.xlsx")
    _load(receiver, "compare", ROWS, "kept list.xlsx")
    _mark(receiver, "unclassified")
    got = _drop(receiver, page, data, fetch=False)
    assert got.status == 303 and receiver.state.unclassified is False
    route = LIST_BOOKS[0] if page == "timeline" else LIST_BOOKS[1]
    marks, cells = _book(request(receiver.port, "GET", route).body)
    assert SECRET in cells
    assert marks == {ADR0113}


# ── X2 ───────────────────────────────────────────────────────────────────────────────────────────

#: The toast's words (the operator's to change at close-out; R-108). WAS, before the join:
#: "Marked {word} — the page bars and every PowerPoint now carry it." — true, but silent on the
#: PDF and on the Excel exports lane X made follow the switch.
TOAST = "Marked {word} — the page bars and every PowerPoint, PDF and Excel export now carry it."


class _Bars(HTMLParser):
    """The text of every marking bar (``cui-banner``) of a page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.texts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth:
            self.depth += 1
        elif "cui-banner" in (dict(attrs).get("class") or "").split():
            self.depth = 1
            self.texts.append("")

    def handle_endtag(self, tag: str) -> None:
        if self.depth:
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.texts[-1] += data


def _deck_strips(data: bytes) -> list[str]:
    """Every slide's drawn text, joined."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return [
            "".join(re.findall(r"<a:t>([^<]*)</a:t>", z.read(n).decode("utf-8")))
            for n in sorted(z.namelist())
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
        ]


def _pdf_streams(data: bytes) -> list[bytes]:
    """Every stream of the PDF, inflated where it is deflated."""
    out = []
    for found in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            out.append(zlib.decompress(found.group(1)))
        except zlib.error:
            out.append(found.group(1))
    return out


def _pdf_shown(sentence: str) -> bytes:
    """``sentence`` as the PDF shows it: a WinAnsi literal string (the bullet is octal 225)."""
    return b"(" + sentence.replace("•", "\\225").encode("ascii") + b") Tj"


@pytest.mark.parametrize("fetch", [True, False], ids=["fetch-route", "form-route"])
def test_the_marking_toast_names_every_carrier_and_each_one_follows_the_switch(
    live: Live, fetch: bool
) -> None:
    """X2 (R-108): the switch's toast says the page bars, every PowerPoint, PDF and Excel export
    carry the marking — and after each switch EACH of them is read and carries it (both pages'
    and the launch screen's bars; both decks' strips; both PDFs' strips; every sheet's header
    and footer of all four workbooks), the other marking nowhere."""
    _load(live, "timeline", ROWS, "a.xlsx")
    _load(live, "compare", ROWS, "a.xlsx")
    assert form(live.port, "/onepager/today", {"today": "2027-03-01", "action": "apply"}).status
    for word in ("unclassified", "cui", "unclassified"):
        if fetch:
            got = request(
                live.port,
                "POST",
                "/api/marking",
                body=json.dumps({"page": "timeline", "marking": word}).encode(),
                headers=[("Content-Type", "application/json")],
            )
            assert got.status == 200, got.body[:200]
            toast = json.loads(got.body)["toast"]
            told = "Unclassified" if word == "unclassified" else "CUI"
            assert toast["text"] == TOAST.format(word=told), toast
        else:
            _mark(live, word)
        assert live.state.unclassified is (word == "unclassified")
        want, other = (UNC, CUI) if word == "unclassified" else (CUI, UNC)
        for path in PAGES:
            bars = _Bars()
            bars.feed(request(live.port, "GET", path).text)
            assert [t.strip() for t in bars.texts] == [want, want], (path, bars.texts)
        for path in DECKS:
            got = request(live.port, "GET", path)
            assert got.status == 200, path
            strips = _deck_strips(got.body)
            assert strips and all(s.count(want) == 2 and other not in s for s in strips), path
        for path in PDFS:
            got = request(live.port, "GET", path)
            assert got.status == 200, path
            shown = b"".join(_pdf_streams(got.body))
            assert shown.count(_pdf_shown(want)) >= 2 and _pdf_shown(other) not in shown, path
        sheet_mark = UNC if word == "unclassified" else ADR0113
        for path in LIST_BOOKS + TEMPLATE_BOOKS:
            got = request(live.port, "GET", path)
            assert got.status == 200, path
            assert _book(got.body)[0] == {sheet_mark}, path
