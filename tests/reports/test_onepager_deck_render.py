"""ONE deck exported by BOTH programs' routes (LODESTAR 2.5, stage Pe — PLAN-R G6; no browser).

The same session is served to Polaris² (``create_app(st)`` behind a ``TestClient``) and to
LODESTAR (a live ``LodestarServer`` on a free port), both on ONE frozen clock — Polaris²'s by
``web.routes_onepager._onepager_dates`` (every One-Pager route reads its dates through it; its
``date.today()`` is the only clock there), LODESTAR's by the server's own third argument (A178
ATK-Pe AMEND 8). HOW A TEST LOADS THE LIST differs, test by test: A1 uploads it to LODESTAR the way
a browser uploads it (``_load_by_http``: the multipart POSTs of the upload routes); A2 loads it by
the upload's own ACTION (``act.load_list`` / ``act.load_compare`` — a BROWSER writes a ``"`` in a
file name as ``%22``, so a browser's upload is never handed all five marks; the action is, and so
is a hand-written multipart post, E-06-F2) into each program's state; A3
sets the state's attributes from the population's session (``setattr``). Then:

* **The two programs export the same deck** (AMEND 7: both routes call the same export actions, so
  the cross-program equality is a test of the ROUTES — the dates and marking each hands in): the
  page's deck (Polaris²'s ``#opPages`` blob, LODESTAR's ``/api/state`` ``pages``) is equal as
  canonical JSON (types kept: ``7.0`` is not ``7``), and every member of the PowerPoint and the
  workbook is equal once Polaris²'s name is written as LODESTAR's — the record's ``LODESTAR slide:``
  / ``LODESTAR item:`` prefixes and the workbook's ``LODESTAR`` sheet are the format's own names, in
  BOTH programs' files (printed by the builder's probe ``p1c``).
* **LAW 1 on every exported page**, in a CUI session AND an UNCLASSIFIED one on BOTH programs
  (each program's own derivation of its marking, equal to the ONE sentence of the session's
  classification): every slide of both programs' PowerPoint and every page of LODESTAR's PDF
  (the links annex included — a link joins slide 1 to the last) carries both marking strips —
  the program's own marking — and ONE source line, the program's, typed here; the swimlane
  named with the five marks is its own shape (``Lane name: <the marks>``) holding them whole,
  the task's label holds its name whole, and the FILE named with the marks is whole in the
  source line, all as text; a
  sentinel in an UNSELECTED column (an Excel list selects no column: ``Owner`` is read by no
  door) is in no member, stream or cell, in any spelling — and the same search FINDS it when it
  is a task's name (the twin: the search can see it). Polaris² has no PDF route (A177 R-22).
* **F-2 on the exports** (FIXED since stage G3 — these are REGRESSION guards, A178 R-58 (7)):
  each swimlane's ``Lane edge`` is filled with its legend chip's hue on every slide of the
  PowerPoint and every page of the PDF, on decks whose later slides hold lanes of index >= 10
  AND put a lane where its place on the slide is not its colour (a hue taken from the place, the
  builder's mutant MA3, is caught only there: ``timeline-006``'s page 2 starts at lane 20, where
  place and colour agree on every lane — the attack's premise, refuted by the builder's probe
  ``p3``).

NUMBERS — the lead's model checks this: K and the items per page of each case, typed below with
their provenance (the builder's probe ``p1`` at H6 ``2668bf89``); the annex page count.
LAW 1 — the lead's model checks this: the strips, the ONE source line, the marks as text and the
sentinel nowhere, on every slide and every PDF page of both routes.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import html
import io
import json
import re
import threading
import zipfile
import zlib
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
import test_onepager_deck_exports as dx
from fastapi.testclient import TestClient

from lodestar.lodestar_probe import multipart, request
from reports import page_space_population as pop
from schedule_forensics.ai.backend import Classification
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web import app as web_app
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web import routes_onepager
from schedule_forensics.web.chrome import _cui_marking
from schedule_forensics.web.htmlkit import UNCLASSIFIED_MARKING
from schedule_forensics.web.lodestar_shell import marking as lodestar_marking
from schedule_forensics.web.state import SessionState
from web.onepager_twin import twin_xlsx

#: The ONE clock both programs run on (any fixed day; the cases carry their own data dates).
CLOCK = dt.date(2027, 9, 1)
#: Ports a test never holds (the operator's running programs).
FORBIDDEN = frozenset({*range(8797, 8814), 47931})
#: The decks, typed (NUMBERS): K and the items on each page — printed by the builder's probe
#: ``p1`` at H6, the same on both programs (as canonical JSON), on this clock.
DECKS = {
    "timeline-006-many-lanes": (2, [36, 33]),
    # lead note: was [35, 30, 32]: LODESTAR 2.9 orders by finish and packs its rows anew, so the
    # pages are cut at other rows; the same 97 rows, each once
    "compare-068-many-lanes+long-lanes": (3, [36, 32, 29]),
}
#: The five marks in a TASK and its SWIMLANE, and in a FILE's name (no slash: the server keeps a
#: name's last path segment). The control spells each mark as a letter.
MARKS = 'Area & "Team" <b>\'s'
FILE_MARKS = 'Area & "Team" <b>\'s.xlsx'
HEAD7 = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete", "Owner")


# ── serving ───────────────────────────────────────────────────────────────────────────────────


def _case(ident: str) -> pop.Case:
    return next(c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == ident)


@contextmanager
def _lodestar(state: LodestarState) -> Iterator[int]:
    """A live LODESTAR on a free port that is not one the operator's programs hold — RE-BOUND
    until it is (AMEND 16: an assertion on a port-0 bind would be a random red)."""
    held: list[LodestarServer] = []
    srv = LodestarServer(0, state, CLOCK)
    while srv.server_port in FORBIDDEN:  # pragma: no cover - the kernel's pick, rarely there
        held.append(srv)
        srv = LodestarServer(0, state, CLOCK)
    for other in held:  # pragma: no cover
        other.server_close()
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield srv.server_port
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join(timeout=10)


@pytest.fixture
def frozen(monkeypatch: pytest.MonkeyPatch) -> None:
    """Polaris²'s One-Pager routes on :data:`CLOCK` (the data date stays the session's)."""
    monkeypatch.setattr(
        routes_onepager, "_onepager_dates", lambda st: (st.onepager_today or CLOCK, CLOCK)
    )


def _upload(port: int, path: str, name: str, data: bytes, **fields: str) -> None:
    body, ctype = multipart(fields, name, data)
    got = request(port, "POST", path, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (path, name, got.status)


def _load_by_http(port: int, case: pop.Case) -> None:
    """``case``'s workbook(s) uploaded to LODESTAR as a browser does (``pop.workbook``: the
    product's template columns — ``twin_xlsx(case.rows)`` lays out no deck, AMEND 3)."""
    if case.kind == "timeline":
        _upload(port, "/onepager/upload", case.files[0], pop.workbook(case.rows))
    else:
        _upload(
            port, "/onepager-compare/upload", case.files[0], pop.workbook(case.prior), slot="prior"
        )
        _upload(
            port, "/onepager-compare/upload", case.files[1], pop.workbook(case.rows), slot="current"
        )
    assert not case.risks and not case.links, case.ident  # the cases below carry neither


def _page_deck(served: str, p: str) -> Any:
    """The deck as Polaris²'s page was SERVED it: its ``#opPages`` / ``#opcPages`` blob."""
    found = re.search(rf"<script[^>]*\bid={p}Pages\b[^>]*>(.*?)</script>", served, re.S)
    assert found is not None, p
    return json.loads(html.unescape(found.group(1)))["pages"]


def _members(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        return {n: z.read(n) for n in z.namelist()}


def _as_lodestar(data: bytes) -> bytes:
    """Polaris²'s bytes with its program's name written as LODESTAR's, in both its spellings
    (UTF-8 text, and the ``\\u00b2`` of a JSON record)."""
    return data.replace("POLARIS²".encode(), b"Marco").replace(b"POLARIS\\u00b2", b"Marco")


# ── the two programs export the same deck ────────────────────────────────────────────────────


@pytest.mark.parametrize("ident", list(DECKS), ids=["timeline", "compare"])
def test_both_programs_export_the_same_deck_but_for_the_programs_name(
    frozen: None, ident: str
) -> None:
    """ONE session, both programs, one clock: the page's deck equal as canonical JSON (types
    kept); the PowerPoint and the workbook the same members, each EQUAL once Polaris²'s name is
    written as LODESTAR's (the map is not vacuous: Polaris²'s files carry its name, and their bytes
    differ raw); K slides, the items on each page as typed (:data:`DECKS`).

    A CUI session only, by ruling R-66 (A179): in an UNCLASSIFIED session the two programs' files
    are NOT equal today — the record's ``marking`` is written by ``reports/session_payload.py``
    from ``st.unclassified``, which Polaris²'s session does not have, so Polaris² records ``cui``
    beside its correct UNCLASSIFIED strips (pre-existing since #732; over-marking, the safe
    direction; recorded for the operator as a POLARIS fix). The strips themselves are held in both
    sessions by A2. When that fix lands, this test gains its UNCLASSIFIED twin."""
    case = _case(ident)
    k, per_page = DECKS[ident]
    st = pop.session(case)
    st.onepager_today = case.today
    p, path, stem = (
        ("op", "/onepager", "onepager")
        if case.kind == "timeline"
        else ("opc", "/onepager-compare", "onepager-compare")
    )
    polaris = TestClient(web_app.create_app(st))
    pol_pages = _page_deck(polaris.get(path).text, p)
    with _lodestar(LodestarState(onepager_today=case.today)) as port:
        _load_by_http(port, case)
        page = "timeline" if case.kind == "timeline" else "compare"
        lod_pages = json.loads(request(port, "GET", f"/api/state?page={page}").body)["pages"]
        lod = {fmt: request(port, "GET", f"/export/{fmt}/{stem}") for fmt in ("pptx", "xlsx")}
    assert [len(one["items"]) for one in pol_pages] == per_page, ident
    assert json.dumps(pol_pages, sort_keys=True) == json.dumps(lod_pages, sort_keys=True), ident
    for fmt in ("pptx", "xlsx"):
        got = polaris.get(f"/export/{fmt}/{stem}")
        assert got.status_code == 200 and lod[fmt].status == 200, (fmt, got.status_code)
        mine, theirs = _members(got.content), _members(lod[fmt].body)
        assert sorted(mine) == sorted(theirs), (fmt, sorted(set(mine) ^ set(theirs)))
        assert any("POLARIS²".encode() in b or b"POLARIS\\u00b2" in b for b in mine.values()), fmt
        assert any(mine[n] != theirs[n] for n in mine), (fmt, "no member names its program")
        differ = [n for n in sorted(mine) if _as_lodestar(mine[n]) != theirs[n]]
        assert differ == [], (fmt, differ)
        if fmt == "pptx":
            assert len(dx._slides(got.content)) == k, ident


# ── LAW 1 on every exported page ─────────────────────────────────────────────────────────────


def _rows(n: int, task: str) -> tuple[tuple[object, ...], ...]:
    """``n`` overlapping activities in one swimlane (130 need three slides at 5.0 pt) with a
    sentinel in the UNSELECTED column G (``Owner``) on every row; the LAST row is a task named
    ``task`` in a swimlane of its own named with the marks."""
    start = dt.date(2027, 1, 4)
    out: list[tuple[object, ...]] = [HEAD7]
    for i in range(n):
        first = start + dt.timedelta(days=i % 3)
        last = first + dt.timedelta(days=60)
        out.append(
            (
                "Flight",
                1000 + i,
                f"Row {i:03d}",
                f"{first:%m/%d/%Y}",
                f"{last:%m/%d/%Y}",
                "",
                pop.SENTINEL,
            )
        )
    end = out[-1]
    out[-1] = (MARKS, end[1], task, *end[3:])
    return tuple(out)


def _loaded(state: Any, kind: str, task: str) -> Any:
    """``state`` after the list was loaded by the upload's own ACTION under the marked file name
    (a BROWSER writes a ``"`` in a file's name as ``%22``, so its upload is never handed all five
    marks; the action is — AMEND 12 — and so is a hand-written multipart post, E-06-F2), and ONE
    logic link drawn from the first row of slide 1 to the last row of the last slide (a link
    across slides: the PDF's links annex — AMEND 11)."""
    book = twin_xlsx(_rows(130, task), omit_blank=True)
    state.onepager_today = dt.date(2027, 2, 1)
    if kind == "timeline":
        act.load_list(state, FILE_MARKS, book, max_bytes=pop.MB)
        assert state.onepager is not None and not state.onepager_is_error, state.onepager_msg
        deck = page_timeline.onepager_deck(state, state.onepager_today, CLOCK)
        page = "onepager"
    else:
        for slot in ("prior", "current"):
            act.load_compare(state, slot, f"{slot} {FILE_MARKS}", book, max_bytes=pop.MB)
        assert not state.onepager_compare_is_error, state.onepager_compare_msg
        deck = page_compare.onepager_compare_deck(state, state.onepager_today, CLOCK)
        page = "compare"
    assert deck is not None
    first = next(it.key for it in deck.pages[0].items if it.key)
    last = [it.key for it in deck.pages[-1].items if it.key][-1]
    act.edit_links(state, page, "add", first, last, "FS")
    links = state.onepager_links if kind == "timeline" else state.onepager_compare_links
    assert len(links) == 1, links
    return state


#: The source line each program writes, TYPED (Ps's ``timeline_source`` / ``compare_source``
#: words): the file names whole, the count, the clock's day, the program.
LINES = {
    "timeline": f"Source: {FILE_MARKS} · 130 items · generated 2027-09-01 by ",
    "compare": (
        f"Prior: prior {FILE_MARKS} · Current: current {FILE_MARKS} · 130 rows · moves in"
        " calendar days · generated 2027-09-01 by "
    ),
}
#: Every spelling a sentinel could take in a member, a stream or a cell.
SPELLINGS = {
    pop.SENTINEL,
    pop.ESCAPED_SENTINEL,
    html.escape(pop.SENTINEL),
    html.escape(pop.SENTINEL, quote=False),
    json.dumps(pop.SENTINEL)[1:-1],
    json.dumps(pop.SENTINEL)[1:-1].replace("<", "\\u003c"),
    "S1&lt;b&gt;&amp;\"'",
    # a PowerPoint ALT TEXT record: the sentinel inside a JSON string, the JSON inside an XML
    # attribute (the quote's backslash kept) — both spellings of the apostrophe
    html.escape(json.dumps(pop.SENTINEL)[1:-1], quote=False).replace('"', "&quot;"),
    html.escape(json.dumps(pop.SENTINEL)[1:-1]),
}


#: A drawn text run of a slide that holds the sentinel (the twin blanks it to leave the alt text).
_DRAWN_RUN = re.compile(rb"<a:t>[^<]*S1&lt;b[^<]*</a:t>")


def _pdf_texts(data: bytes) -> list[bytes]:
    """The PDF's raw bytes and every stream of it, inflated where it is deflated."""
    out = [data]
    for found in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            out.append(zlib.decompress(found.group(1)))
        except zlib.error:
            out.append(found.group(1))
    return out


def _found(blobs: list[bytes]) -> list[str]:
    return [s for s in SPELLINGS for b in blobs if s.encode() in b]


def _exports(kind: str, task: str, unclassified: bool = False) -> dict[str, Any]:
    """Every export of both programs for the marked list (the clock frozen by the caller's
    :func:`frozen`): ``{program: {fmt: bytes}}`` plus each program's marking text and K.
    ``unclassified`` runs BOTH programs' sessions UNCLASSIFIED (Polaris²'s
    ``ai_config.classification``, LODESTAR's ``LodestarState.unclassified``); the default session
    of each is CUI."""
    stem = "onepager" if kind == "timeline" else "onepager-compare"
    pol_state = SessionState()
    if unclassified:
        pol_state.ai_config = dataclasses.replace(
            pol_state.ai_config, classification=Classification.UNCLASSIFIED
        )
    pol_state = _loaded(pol_state, kind, task)
    polaris = TestClient(web_app.create_app(pol_state))
    out: dict[str, Any] = {
        "POLARIS²": {fmt: polaris.get(f"/export/{fmt}/{stem}") for fmt in ("pptx", "xlsx")}
    }
    out["POLARIS²"] = {f: r.content for f, r in out["POLARIS²"].items()}
    lod_state = _loaded(LodestarState(unclassified=unclassified), kind, task)
    with _lodestar(lod_state) as port:
        out["Marco"] = {
            fmt: request(port, "GET", f"/export/{fmt}/{stem}").body
            for fmt in ("pptx", "pdf", "xlsx")
        }
    out["marking"] = {
        "POLARIS²": _cui_marking(pol_state)[1],
        "Marco": lodestar_marking(lod_state.unclassified)[1],
    }
    seam = page_timeline.onepager_deck if kind == "timeline" else page_compare.onepager_compare_deck
    deck = seam(lod_state, lod_state.onepager_today, CLOCK)
    assert deck is not None
    out["k"] = len(deck.pages)
    return out


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_every_exported_page_of_both_programs_is_marked_and_says_its_route_source(
    frozen: None, kind: str, unclassified: bool
) -> None:
    """LAW 1, in a CUI session AND an UNCLASSIFIED one on BOTH programs (a route that wrote the CUI
    sentence whatever the session asserts would pass a CUI-only run: the verifier's mutant O3 and
    its LODESTAR twin). Every slide of BOTH programs' PowerPoint and every page of LODESTAR's PDF —
    its K slides and the links annex (one link across slides: 2 notes, ONE annex page) — carries the
    program's marking in both strips (each program's own derivation, ``_cui_marking`` /
    ``lodestar_shell.marking``, equal to the ONE sentence of the session's classification) and ONE
    source line, the program's, typed (:data:`LINES`). On the last slide (and the last slide's PDF
    page — the annex follows it) the SWIMLANE named with the five marks is the shape named ``Lane
    name: <the marks>`` and holds them whole — its own shape, so a task named with the same marks
    cannot stand for it (the verifier's mutant O4) — and the task's label holds the task's name
    whole; the sentinel of the unselected column is in no member of either program's files, in no
    stream of the PDF, in any spelling. NUMBERS: K 3 (130 rows at 5.0 pt), PDF pages K + 1."""
    task = f"{MARKS} task"
    got = _exports(kind, task, unclassified)
    k = got["k"]
    assert k == 3, k
    cui = "Controlled Unclassified Information • CUI"
    typed = UNCLASSIFIED_MARKING if unclassified else cui
    assert cui != UNCLASSIFIED_MARKING  # the two sessions are told apart by their sentence
    for program in ("POLARIS²", "Marco"):
        marking = got["marking"][program]
        assert marking == typed, (program, marking)
        line = LINES[kind] + program
        slides = dx._slides(got[program]["pptx"])
        assert len(slides) == k, (program, len(slides))
        for n, slide in enumerate(slides):
            shapes = dx._shapes(slide)
            named = {name: text for name, _d, text in shapes}
            for strip in ("CUI marking (top)", "CUI marking (bottom)"):
                assert named.get(strip) == marking, (program, n, strip, named.get(strip))
            sources = [text for name, _d, text in shapes if name == "Source"]
            assert sources == [line], (program, n, sources)
        last = " ".join(text for _n, _d, text in dx._shapes(slides[-1]))
        assert task in last and MARKS in last, (program, "the marks are not written whole")
        lastnamed = {name: text for name, _d, text in dx._shapes(slides[-1])}
        assert lastnamed.get("Lane name: " + MARKS) == MARKS, (program, "the swimlane", lastnamed)
        assert lastnamed.get("Label: " + task) == task, (program, "the task's label")
        everything = [
            *_members(got[program]["pptx"]).values(),
            *_members(got[program]["xlsx"]).values(),
        ]
        assert _found(everything) == [], (program, _found(everything))
    pages = dx._pdf_pages(got["Marco"]["pdf"])
    assert len(pages) == k + 1, len(pages)  # K slides + ONE links-annex page
    for n, blocks in enumerate(pages):
        strips = [t for name, t in blocks if name.startswith("CUI marking (")]
        sources = [t for name, t in blocks if name == "Source"]
        assert strips == [got["marking"]["Marco"]] * 2, (n, strips)
        assert sources == [LINES[kind] + "Marco"], (n, sources)
    lastpage = dict(pages[k - 1])  # the last SLIDE's page (the annex follows it)
    assert lastpage.get("Lane name: " + MARKS) == MARKS, ("pdf", "the swimlane", lastpage)
    assert lastpage.get("Label: " + task) == task, ("pdf", "the task's label")
    assert _found(_pdf_texts(got["Marco"]["pdf"])) == []


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_the_sentinel_search_finds_it_where_it_is_drawn(frozen: None, kind: str) -> None:
    """The TWIN of the sentinel's search: the same list with the sentinel as the LAST task's
    NAME (drawn on the last slide) — the same search finds it in each program's PowerPoint, in
    LODESTAR's PDF streams and in each workbook. A search that cannot find what is there proves
    nothing by finding nothing."""
    got = _exports(kind, pop.SENTINEL)
    for program in ("POLARIS²", "Marco"):
        for fmt in ("pptx", "xlsx"):
            assert _found(list(_members(got[program][fmt]).values())), (program, fmt)
        # the PowerPoint's ALT TEXT records (JSON in an attribute: ``S1&lt;b&gt;&amp;\&quot;'``)
        # are a spelling of their own: with every DRAWN ``<a:t>`` run holding the sentinel
        # blanked, the alt text alone still carries it, and the search must find it THERE
        # (D2 of the first verify: a search blind to alt text passes a record that leaks)
        undrawn = [
            _DRAWN_RUN.sub(b"<a:t>x</a:t>", member)
            for member in _members(got[program]["pptx"]).values()
        ]
        assert any(b"S1&lt;b" in member for member in undrawn), (program, "no alt-text sentinel")
        assert _found(undrawn), (program, "the search is blind to the alt-text spelling")
    assert _found(_pdf_texts(got["Marco"]["pdf"]))


# ── F-2 on the exports ───────────────────────────────────────────────────────────────────────

_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
#: The F-2 decks: lanes of index >= 10 on every slide, and later slides where a lane's PLACE is
#: not its colour (printed by the builder's probes ``p3`` / ``p4`` at H6).
F2 = (
    "timeline-006-many-lanes",
    "timeline-024-many-lanes",
    "compare-014-many-lanes+long-lanes+risks+renames",
)


def _pptx_fills(slide: Any) -> list[tuple[str, str | None]]:
    out = []
    for sp in slide.iter(_P + "sp"):
        nv = sp.find(f"{_P}nvSpPr/{_P}cNvPr")
        fill = sp.find(f"{_P}spPr/{_A}solidFill/{_A}srgbClr")
        out.append(
            ("" if nv is None else str(nv.get("name")), None if fill is None else fill.get("val"))
        )
    return out


def _pdf_fills(data: bytes) -> list[list[tuple[str, str | None]]]:
    """Each PDF page's named blocks with the FIRST fill colour (``r g b rg``) each sets."""
    objs = dx._pdf_objects(data)
    tree = re.search(rb"/Type /Pages /Kids \[([^\]]*)\]", objs[2])
    assert tree is not None
    pages = []
    for kid in (int(k) for k in re.findall(rb"(\d+) 0 R", tree.group(1))):
        content = re.search(rb"/Contents (\d+) 0 R", objs[kid])
        assert content is not None
        body = objs[int(content.group(1))]
        start = body.index(b"stream\n") + len(b"stream\n")
        length = re.search(rb"/Length (\d+)", body)
        assert length is not None
        text = zlib.decompress(body[start : start + int(length.group(1))]).decode("latin-1")
        blocks: list[list[Any]] = []
        for row in text.split("\n"):
            if row.startswith("% "):
                blocks.append([row[2:].encode("latin-1").decode("utf-8"), None])
            elif (
                blocks
                and blocks[-1][1] is None
                and (fill := re.search(r"[\d.]+ [\d.]+ [\d.]+ rg", row))
            ):
                blocks[-1][1] = fill.group(0)
        pages.append([(str(name), fill) for name, fill in blocks])
    return pages


def _edges_and_chips(shapes: list[tuple[str, str | None]]) -> tuple[dict[str, Any], dict[str, Any]]:
    """Each swimlane's ``Lane edge`` fill (the edge is painted right after its ``Lane label:``)
    and each ``Legend: <name>`` chip's fill."""
    edges: dict[str, Any] = {}
    lane = None
    for name, fill in shapes:
        if name.startswith("Lane label: "):
            lane = name[len("Lane label: ") :]
        elif name == "Lane edge":
            assert lane is not None and lane not in edges, ("an edge with no lane", lane)
            edges[lane] = fill
    chips = {name[len("Legend: ") :]: fill for name, fill in shapes if name.startswith("Legend: ")}
    return edges, chips


@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
def test_f2_each_swimlanes_edge_and_chip_share_a_hue_on_every_exported_slide(fmt: str) -> None:
    """F-2, a REGRESSION guard (fixed since G3). On every slide (page) of each deck as LODESTAR's
    route exports it: every swimlane drawn has ONE edge and ONE chip, filled alike. The decks are
    witnesses that can fail: each slide holds a lane of index >= 10 (where a hue taken from the
    index mod 6 differs), and some later slide puts a lane where its PLACE on the slide is not
    its colour (where a hue taken from the place differs) — asserted here, not assumed."""
    later_place_differs = 0
    for ident in F2:
        case = _case(ident)
        seam = (
            page_timeline.onepager_deck
            if case.kind == "timeline"
            else page_compare.onepager_compare_deck
        )
        st = pop.session(case)
        st.onepager_today = case.today
        deck = seam(st, case.today, CLOCK)
        assert deck is not None and len(deck.pages) >= 2, ident
        stem = "onepager" if case.kind == "timeline" else "onepager-compare"
        lod = LodestarState(onepager_today=case.today)
        for name in (
            "onepager",
            "onepager_title",
            "onepager_links",
            "onepager_prior",
            "onepager_current",
            "onepager_compare_title",
            "onepager_compare_links",
            "onepager_risks",
        ):
            setattr(lod, name, getattr(st, name))
        with _lodestar(lod) as port:
            data = request(port, "GET", f"/export/{fmt}/{stem}").body
        shapes = [_pptx_fills(s) for s in dx._slides(data)] if fmt == "pptx" else _pdf_fills(data)
        assert len(shapes) >= len(deck.pages), (ident, len(shapes))
        for k, page in enumerate(deck.pages):
            lanes = [ln.name for ln in page.lanes]
            assert max(ln.index for ln in page.lanes) >= 10, (ident, k)
            if k:
                later_place_differs += sum(
                    1 for at, ln in enumerate(page.lanes) if at % 10 != ln.color % 10
                )
            edges, chips = _edges_and_chips(shapes[k])
            assert sorted(edges) == sorted(lanes), (ident, k, "edges")
            assert set(lanes) <= set(chips), (ident, k, "chips")
            differ = [n for n in lanes if edges[n] != chips[n] or edges[n] is None]
            assert differ == [], (ident, fmt, k + 1, differ)
    assert later_place_differs > 0


# ── E-15-T1: the finished part's colour is the swimlane's, on every exported slide ───────────

#: What a finished part and its mark are filled with in EVERY swimlane, TYPED (LODESTAR 2.10,
#: R-A196-1). lead note: WAS a tone and an ink by swimlane colour (``LANE_TONE``, ``MARK_INK``). The
#: colour that can still come from the wrong place is the BAR's own, so the bars are read here now.
ONE_LOOK = {"Done part: ": "1A1A1A", "Done mark: ": "FFFFFF"}


def _hex(fill: str) -> str:
    """``"0.118 0.235 0.392 rg"`` as ``RRGGBB``."""
    return "".join(f"{round(float(v) * 255):02X}" for v in fill.split()[:3])


@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_bar_takes_its_swimlanes_colour_never_its_place_and_is_finished_in_one_look(
    fmt: str, page: str
) -> None:
    """E-15-T1: every shaded ``Activity: <task>`` on every exported slide / page is filled with its
    swimlane's colour, its ``Done part`` and its ``Done mark`` with the one look — where the
    swimlane's colour is its place in the DOCUMENT's list of swimlanes (``Lane A`` .. ``Lane E``
    = 0 .. 4, typed: each task's name starts with its lane's letter), NOT its place on the slide:
    slide 2 starts mid-list (``Lane B (continued)`` is its first swimlane, colour 1, place 0).
    The deck is the witness that can fail — asserted, not assumed: a later slide puts a swimlane
    where its place is not its colour. Both exporters' two sites each (Timeline, Compare).

    Red under the mutant that takes the colour from the place (``lay.lanes[p.lane].color`` ->
    ``p.lane``, at the four sites): 196 of 280 spans and marks on slides 2-4 of a K = 4 deck were
    wrong, black label ink over 1E3C64 (1.89:1) among them, and 506 tests passed it."""
    st = dx._five_lanes(page)
    today = dt.date(2026, 9, 1)
    deck = dx._deck(st, page, today)
    assert len(deck.pages) >= 3
    assert sum(1 for pg in deck.pages[1:] for at, ln in enumerate(pg.lanes) if at != ln.color) >= 4
    data = dx._export(st, page, fmt, today)
    if fmt == "pptx":
        slides = [_pptx_fills(sl) for sl in dx._slides(data)]
        painted = [[(n, f or "") for n, f in sl] for sl in slides]
    else:
        painted = [[(n, _hex(f) if f else "") for n, f in pg] for pg in _pdf_fills(data)]
    assert len(painted) == len(deck.pages)
    bars = spans = marks = 0
    for at, shapes in enumerate(painted):
        for name, fill in shapes:
            prefix, _colon, task = name.partition(": ")
            if prefix not in ("Activity", "Done part", "Done mark"):
                continue
            lane = dx.FIVE_LANES.index(task[0])
            want = ONE_LOOK.get(f"{prefix}: ", pp.LANE_PALETTE[lane])
            assert fill == want, (fmt, page, f"slide {at + 1}", name, fill, want)
            bars += prefix == "Activity"
            spans += prefix == "Done part"
            marks += prefix == "Done mark"
    assert (spans, marks) == (len(dx.SHADED), len(dx.SHADED))  # one span and one mark each
    assert bars >= len(dx.SHADED)
