"""The workbook's printed header and footer follow the session's marking (LAW 1; R-77 (2), R-92).

The operator, asked whether the Excel workbook's print header and footer should follow the
session's marking instead of saying CUI in an UNCLASSIFIED session, answered yes. The seam the
lead ruled: ``render_xlsx(tableset, *, marking=None)``. ``None`` writes TODAY'S bytes (ADR-0113's
``CONTROLLED UNCLASSIFIED INFORMATION (CUI)`` on every sheet), so every CUI workbook and every
internal caller is unchanged and a caller that forgets the argument OVER-marks. A call site hands
in the session's UNCLASSIFIED sentence — the one the slide's strips carry in that session
(``htmlkit.UNCLASSIFIED_MARKING``) — only when the session is UNCLASSIFIED: LODESTAR's ``_get``
(the ⤓ EXCEL loop and the risks template) and POLARIS²'s ``_export_response``.

Every oracle here is typed by hand: the two sentences, Excel's header codes (``&C`` centres;
a literal ampersand is written ``&&``), and the sha256 of a workbook the untouched checkout
(2c32671f) wrote for :data:`_TS` — produced by the code BEFORE this change, not by it.

The last two tests pin the shipped sentences this change made true (the tour's marking step, the
two READMEs: lane X's fixer 1, R-97 X1): reverting any of them to "the Excel exports always keep
the CUI marking" went unnoticed by every test until lane X's second verifier (T-X1, R-108).
"""

from __future__ import annotations

import dataclasses
import gzip
import hashlib
import http.client
import io
import re
import threading
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import urlencode

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.ai.backend import Classification
from schedule_forensics.lodestar.server import LodestarServer, LodestarState, serve
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import htmlkit
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web.app import create_app
from schedule_forensics.web.lodestar_shell import MARCO
from schedule_forensics.web.lodestar_studio import studio_config
from schedule_forensics.web.state import SessionState

#: ADR-0113's words — what every workbook says today, and what a CUI session's still says.
ADR0113 = "CONTROLLED UNCLASSIFIED INFORMATION (CUI)"
#: The UNCLASSIFIED sentence the slide's strips carry (typed here, independent of the code).
UNC = "Unclassified • no CUI controls asserted"
_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

#: Three sheets (the marking must reach the second and third, not only the first), and every
#: one of the five XML marks in the title, a sheet name and the cells.
_TS = TableSet(
    'Secret <Program> & "Alpha" \'s',
    (
        Table("First & <sheet>", ("Name", "Days"), (('Pour "slab" & <cure>', 3), ("it's", 1.5))),
        Table("Second", ("A",), (("x",),)),
        Table("Third", ("B",), ()),
    ),
)
#: sha256 of ``render_xlsx(_TS)`` as the UNTOUCHED checkout (2c32671f) wrote it.
_TODAY_SHA = "9503e16babfc68aeb4d79dcd8199f1612cade5133b550b53a52adff111a0c38c"


def _sheets(data: bytes) -> dict[str, tuple[str, str]]:
    """Each worksheet's (oddHeader, oddFooter) text, read back through an XML PARSER — a
    marking that broke the XML would raise here, not pass as text."""
    out: dict[str, tuple[str, str]] = {}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in sorted(z.namelist()):
            if not re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name):
                continue
            root = ET.fromstring(z.read(name))
            hf = root.find(f"{_NS}headerFooter")
            assert hf is not None, name
            # every page prints the same two: no "differentFirst" page that would print none
            assert hf.attrib == {} and len(hf) == 2, name
            head = hf.findtext(f"{_NS}oddHeader")
            foot = hf.findtext(f"{_NS}oddFooter")
            assert head is not None and foot is not None, name
            out[name] = (head, foot)
    return out


def _members(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: z.read(n) for n in z.namelist()}


# ── the writer ───────────────────────────────────────────────────────────────────────────────


def test_the_sentence_is_the_one_the_slide_strips_carry() -> None:
    """One source of the words: the call sites hand in ``htmlkit``'s sentence, which is the
    UNCLASSIFIED strip's — and the CUI strip's sentence is NOT ADR-0113's (why None keeps it)."""
    assert htmlkit.UNCLASSIFIED_MARKING == UNC
    assert htmlkit.CUI_MARKING != ADR0113


def test_no_marking_writes_todays_bytes() -> None:
    """``marking`` omitted or None: the workbook the untouched checkout wrote, byte for byte,
    with ADR-0113's words on every sheet's header and footer."""
    data = render_xlsx(_TS)
    assert hashlib.sha256(data).hexdigest() == _TODAY_SHA
    assert render_xlsx(_TS, marking=None) == data
    sheets = _sheets(data)
    assert len(sheets) == 3
    assert set(sheets.values()) == {("&C" + ADR0113, "&C" + ADR0113)}


def test_an_unclassified_marking_reaches_every_sheet_and_nothing_else_moves() -> None:
    """Every sheet's header AND footer carry the sentence; every other member of the workbook,
    and every byte of a sheet outside its ``headerFooter``, is today's."""
    old = _members(render_xlsx(_TS))
    new_data = render_xlsx(_TS, marking=UNC)
    new = _members(new_data)
    sheets = _sheets(new_data)
    assert list(sheets) == [f"xl/worksheets/sheet{i}.xml" for i in (1, 2, 3)]
    assert set(sheets.values()) == {("&C" + UNC, "&C" + UNC)}
    assert set(new) == set(old)
    hf = re.compile(rb"<headerFooter>.*?</headerFooter>")
    for name, body in new.items():
        if name.startswith("xl/worksheets/"):
            assert body != old[name], name
            assert hf.sub(b"", body) == hf.sub(b"", old[name]), name
        else:
            assert body == old[name], name


def test_the_marking_is_escaped_for_xml_and_for_excels_header_codes() -> None:
    """The header is a new sink of a string: the five XML marks are escaped (the parser reads
    them back), and an ampersand is doubled so Excel prints it instead of reading a code
    (``&P`` would print the page number, ``&B`` toggle bold)."""
    hostile = 'A & B <x> "q" \'s &P &B'
    sheets = _sheets(render_xlsx(_TS, marking=hostile))
    want = '&CA && B <x> "q" \'s &&P &&B'
    assert set(sheets.values()) == {(want, want)}


@pytest.mark.parametrize("marking", [None, UNC])
def test_a_title_sheet_name_or_cell_reaches_no_header(marking: str | None) -> None:
    """LAW 1: the header and footer carry the marking and nothing of the schedule — not the
    title, a sheet name, or a cell, each of which holds all five marks."""
    words = ADR0113 if marking is None else UNC
    for head, foot in _sheets(render_xlsx(_TS, marking=marking)).values():
        assert head == foot == "&C" + words
        for leak in ("Secret", "Program", "Alpha", "First", "sheet", "Pour", "slab", "cure"):
            assert leak not in head


# ── LODESTAR: the real routes, the marking flipped by its own POST /marking ──────────────────


@pytest.fixture
def lodestar() -> Iterator[tuple[LodestarServer, LodestarState]]:
    state = LodestarState()
    srv = serve(0, state)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield srv, state
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=10)


def _http(port: int, method: str, path: str, body: bytes | None = None) -> tuple[int, bytes]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        headers = {"Sec-Fetch-Site": "same-origin"}
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        conn.request(method, path, body=body, headers=headers)
        resp = conn.getresponse()
        return resp.status, resp.read()
    finally:
        conn.close()


_LS_EXPORTS = (
    "/export/xlsx/onepager",
    "/export/xlsx/onepager-compare",
    "/export/xlsx/onepager-template",
    "/export/xlsx/risks-template",
)


def _list_book() -> bytes:
    head = ("Swimlane", "Task", "Start", "Finish")
    rows = (("Lane & <A>", "Pour 'slab'", "03/02/2026", "03/20/2026"),)
    return render_xlsx(TableSet("list", (Table("Sheet1", head, rows),)))


def test_lodestar_every_workbook_export_follows_the_session_marking(
    lodestar: tuple[LodestarServer, LodestarState],
) -> None:
    """The list, the comparison, the template and the risk-register template — every sheet —
    say ADR-0113's words in a CUI session, the UNCLASSIFIED sentence once the operator marks the
    session Unclassified, and the CUI bytes again, byte for byte, once it is marked CUI again."""
    srv, st = lodestar
    port = int(srv.server_port)
    book = _list_book()
    act.load_list(st, "list.xlsx", book, max_bytes=1 << 20)
    act.load_compare(st, "prior", "prior.xlsx", book, max_bytes=1 << 20)
    act.load_compare(st, "current", "current.xlsx", book, max_bytes=1 << 20)
    seen: dict[str, dict[str, bytes]] = {}
    for word in ("cui", "unclassified", "cui"):
        status, _ = _http(port, "POST", "/marking", urlencode({"marking": word}).encode())
        assert status == 303 and st.unclassified is (word == "unclassified")
        words = UNC if word == "unclassified" else ADR0113
        for path in _LS_EXPORTS:
            status, data = _http(port, "GET", path)
            assert status == 200, path
            sheets = _sheets(data)
            assert sheets and set(sheets.values()) == {("&C" + words, "&C" + words)}, path
            if word == "cui" and path in seen.get("cui", {}):
                assert data == seen["cui"][path], path  # the CUI bytes never moved
            seen.setdefault(word, {})[path] = data
    sheet_counts = {p: len(_sheets(d)) for p, d in seen["cui"].items()}
    assert sheet_counts["/export/xlsx/onepager-compare"] > 1  # a second sheet is checked


#: The three sheets a schedule with split tasks adds to a workbook (LODESTAR 2.9), typed here.
_NEW_SHEETS = {"Work pieces (restore)", "Summaries (restore)", "Work not read (restore)"}
_HARD = Path(__file__).resolve().parents[1] / "fixtures" / "golden" / "fuse_hardfile"


def _by_name(data: bytes) -> dict[str, tuple[str, str]]:
    """Every sheet the WORKBOOK lists, by the name on its tab: its header and footer."""
    rel = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        book = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    where = {r.get("Id"): f"xl/{r.get('Target')}" for r in rels}
    marks = _sheets(data)
    named = {s.get("name", ""): marks[where[s.get(rel)]] for s in book.iter(f"{_NS}sheet")}
    assert len(named) == len(marks), "a sheet no tab names"
    return named


def _load_schedule(st: LodestarState, name: str, page: str, **slot: str) -> None:
    """A committed schedule dropped on ``page``, every active task drawn."""
    data = gzip.decompress((_HARD / f"{name}.mspdi.xml.gz").read_bytes())
    held = (sr.read_mspdi(data, f"{name}.xml"), ls.digest(data))
    for verb, more, kw in (
        ("upload", {"kind": "list"}, {"upload": (f"{name}.xml", b""), "schedule": held}),
        ("mapping", {"lane": "std:Critical", "include": "std:Active"}, {}),
    ):
        params = {"page": page, **slot, **more}
        got = la.perform(st, st.history, verb, params, max_bytes=20 << 20, **kw)
        assert got.label or verb == "mapping", got.toast  # CURRENT takes PRIOR's fields unasked


@pytest.mark.parametrize("page", ["onepager", "onepager-compare"])
def test_the_sheets_that_say_where_work_stopped_are_marked_as_every_other_sheet(
    lodestar: tuple[LodestarServer, LodestarState], page: str
) -> None:
    """LAW 1. Hard_File_updated2 has split tasks, summaries over drawn tasks and one task whose work
    cannot be read (Unique ID 210), so its workbook holds all three sheets new in LODESTAR 2.9: on
    the Timeline, and on Compare, where it is the PRIOR. Every sheet, by the name on its tab, prints
    the session's marking at the top and the bottom, in both markings. Red with the three written
    without a header and footer, which no test on Excel lists can see."""
    srv, st = lodestar
    if page == "onepager":
        _load_schedule(st, "Hard_File_updated2", "timeline")
    else:
        _load_schedule(st, "Hard_File_updated2", "compare", slot="prior")
        _load_schedule(st, "Hard_File_updated", "compare", slot="current")
    port = int(srv.server_port)
    for word, words in (("cui", ADR0113), ("unclassified", UNC)):
        status, _ = _http(port, "POST", "/marking", urlencode({"marking": word}).encode())
        assert status == 303
        status, data = _http(port, "GET", f"/export/xlsx/{page}")
        assert status == 200
        named = _by_name(data)
        assert set(named) >= _NEW_SHEETS, sorted(named)
        assert {n: m for n, m in named.items() if m != ("&C" + words, "&C" + words)} == {}


# ── POLARIS²: the real routes through _export_response ───────────────────────────────────────


def _polaris(unclassified: bool) -> TestClient:
    st = SessionState()
    if unclassified:
        # the session field the page's own marking reads (chrome._cui_marking), set as the
        # deck-render tests set it — POST /settings would also write the settings file to disk
        st.ai_config = dataclasses.replace(st.ai_config, classification=Classification.UNCLASSIFIED)
    client = TestClient(create_app(st))
    book = _list_book()
    assert client.post(
        "/onepager/upload", files={"file": ("list.xlsx", book)}, follow_redirects=False
    ).status_code in (200, 303)
    for slot in ("prior", "current"):
        client.post(
            "/onepager-compare/upload",
            data={"slot": slot},
            files={"file": (f"{slot}.xlsx", book)},
            follow_redirects=False,
        )
    return client


_POL_EXPORTS = (
    "/export/xlsx/onepager",
    "/export/xlsx/onepager-compare",
    "/export/xlsx/onepager-template",
    "/export/xlsx/risks-template",
)


@pytest.mark.parametrize("unclassified", [False, True])
def test_polaris_workbook_exports_follow_the_session_marking(unclassified: bool) -> None:
    """POLARIS²'s ``_export_response``: every sheet of the list, the comparison and the template
    carries the session's marking — ADR-0113's words when CLASSIFIED (the default), the
    UNCLASSIFIED sentence when the operator asserted UNCLASSIFIED."""
    client = _polaris(unclassified)
    words = UNC if unclassified else ADR0113
    for path in _POL_EXPORTS:
        got = client.get(path)
        assert got.status_code == 200, path
        sheets = _sheets(got.content)
        assert sheets and set(sheets.values()) == {("&C" + words, "&C" + words)}, path


def test_polaris_cui_workbook_is_the_unmarked_writers_bytes() -> None:
    """A CLASSIFIED session's template is ``render_xlsx``'s no-marking bytes, byte for byte —
    the CUI workbook does not move."""
    from schedule_forensics.web.onepager import onepager_template

    got = _polaris(False).get("/export/xlsx/onepager-template")
    assert got.content == render_xlsx(onepager_template())


# --- the shipped sentences about the workbook's marking (R-97 X1; lane X's verifier 2, T-X1) ---

ROOT = Path(__file__).resolve().parents[2]
#: What is TRUE since this lane, typed here (measured by lane X's verifiers: the page, every
#: PowerPoint and PDF and every Excel download follow the switch; POLARIS²'s Word exports say CUI
#: in both markings). Each sentence is compared after its markdown bold and line breaks are
#: flattened, so re-wrapping a paragraph moves no pin; changing its WORDS does.
_TRUE = {
    "the tour": (
        "The pages, every PowerPoint and PDF, and the Excel files' printed header and footer "
        "carry the CUI marking until you switch it.",
    ),
    "lodestar/README.md": (
        "The pages, every PowerPoint and PDF, and the Excel downloads' printed header and footer "
        "carry the CUI marking by default — switch it with the button at the top when your list "
        "is not CUI, and all of them follow.",
    ),
    "README.md": (
        "The Word exports carry a CONTROLLED UNCLASSIFIED INFORMATION (CUI) header and footer in "
        "every session.",
        "The Excel exports' printed header and footer follow the session's marking: CONTROLLED "
        "UNCLASSIFIED INFORMATION (CUI) in the default CLASSIFIED session, the page's own "
        "Unclassified line once the session is marked UNCLASSIFIED in AI Settings.",
    ),
}
#: The claim this lane made false: an Excel export that ALWAYS keeps CUI, or a FIXED CUI header.
_FALSE = re.compile(r"\bExcel\b[^.;]*\b(?:always keeps?|fixed CUI)\b", re.I)


def _flat(text: str) -> str:
    return " ".join(text.replace("**", "").split())


def _shipped_copy() -> dict[str, str]:
    """The tour's marking step as LODESTAR serves it (``studio_config``) and the two READMEs."""
    steps = [t["body"] for t in studio_config(MARCO)["tour"] if t["target"] == "marking"]
    assert len(steps) == 1, steps
    return {
        "the tour": steps[0],
        "lodestar/README.md": (ROOT / "marco" / "README.md").read_text(encoding="utf-8"),
        "README.md": (ROOT / "README.md").read_text(encoding="utf-8"),
    }


def test_the_shipped_sentences_say_the_workbook_follows_the_marking() -> None:
    """The corrected tour and README sentences are there, word for word, and no sentence of them
    says the Excel exports always keep the CUI marking — reverting either goes red."""
    copy = {where: _flat(text) for where, text in _shipped_copy().items()}
    missing = [(w, t) for w, ts in _TRUE.items() for t in ts if _flat(t) not in copy[w]]
    assert missing == [], missing
    false = [(w, m.group(0)) for w, text in copy.items() for m in _FALSE.finditer(text)]
    assert false == [], false


def test_mutation_the_old_sentences_are_named() -> None:
    """MUTATION: the sentences as they stood before this lane — each caught by ``_FALSE``."""
    old = (
        "The pages and every PowerPoint carry the CUI marking until you switch it; the Excel "
        "exports always keep it.",
        "The Excel downloads always keep the CUI marking.",
        "the Excel exports keep the shared writer's fixed CUI print header",
    )
    assert [bool(_FALSE.search(o)) for o in old] == [True, True, True]
    assert not _FALSE.search(_flat(" ".join(t for ts in _TRUE.values() for t in ts)))
