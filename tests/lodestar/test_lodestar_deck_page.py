"""A DECK goes ROUND LODESTAR's studio over real HTTP (LODESTAR 2.5, stage Pe — PLAN-R G6).

What the studio's state holds of a deck is pinned function-level elsewhere
(``test_lodestar_deck_studio.py``: ``pages``, K, the union, LAW 1 of the pages); the exports'
pages are pinned at the actions (``tests/reports/test_onepager_deck_exports.py``). This module
takes ONE deck round the program the way an operator's browser does, every step a request to a
live ``LodestarServer`` on a free port, its clock fixed:

* the list uploaded by ``/onepager/upload`` (``/onepager-compare/upload`` per slot; the population's
  own workbook — ``pop.workbook``), a schedule dropped the same way and its fields chosen by the
  card's own form; ``GET /api/state`` answers K pages holding the items typed below;
* each export route — PowerPoint, PDF, Excel — answers the deck: K slides, K PDF pages (no logic
  link, so no annex: equality, not "at least");
* ``/marking`` switched to UNCLASSIFIED: every slide and every PDF page of the next exports says
  so in both strips — and switched back to CUI, they say that (the program's route reads its
  session's marking on every export: the CUI sentence is never a constant there; the other
  program's routes and LODESTAR's pages are judged the same way in ``tests/reports/
  test_onepager_deck_render.py`` and the browser module);
* ``/onepager/clear`` (Timeline; the Compare case posts ``/onepager-compare/clear``), then EACH
  export (made before the switch) dropped on ``/…/restore/upload`` (the page's own prefix): the
  state's ``pages`` come back equal to what they were, K included; and ``/undo`` takes the
  restore back off (no slide).

NUMBERS — the lead's model checks this: K and the items on each page, typed with their provenance
(the builder's probes at H6 ``2668bf89``). LAW 1 — the lead's model checks this: the strips of
every slide and page after the marking switch.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import sys
import threading
import zipfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import form, multipart, request

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reports"))
import test_lodestar_studio_schedule_controls as cc
import test_onepager_deck_exports as dx
import test_onepager_painters_render as pr

from reports import page_space_population as pop
from reports import percent_look as look
from reports.test_onepager_progress_exports import _blocks, _rgb_of
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import pptx as pptx_writer
from schedule_forensics.web.htmlkit import CUI_MARKING, UNCLASSIFIED_MARKING

#: The clock the server runs on (any fixed day; each case carries its own data date).
CLOCK = dt.date(2027, 9, 1)
FORBIDDEN = frozenset({*range(8797, 8814), 47931})
#: The decks, TYPED (NUMBERS): ``(page, K, items on each page)``. The two lists: printed by the
#: builder's probe ``p1`` at H6 (the population's own cases, the same deck on both programs).
#: D2e's PRIOR schedule ALONE on the Timeline (``test_onepager_painters_render.pair_xml``,
#: swimlane Text1, include Flag1, no extra field, its data date D2e's clock 2026-09-01): printed
#: by this module's builder at H6 (probe ``p6``: K 3, continued [[], [0], [0]], 6.0 pt) — NOT
#: D2e's number (D2e typed the PAIR — A178 ATK-Pe AMEND 13).
CASES = {
    "timeline": ("timeline", 2, [36, 33]),
    # lead note: was [35, 30, 32]: LODESTAR 2.9 orders by finish and packs its rows anew, so the
    # pages are cut at other rows; the same 97 rows, each once
    "compare": ("compare", 3, [36, 32, 29]),
    "schedule": ("timeline", 3, [41, 41, 39]),
}
IDENTS = {"timeline": "timeline-006-many-lanes", "compare": "compare-068-many-lanes+long-lanes"}
_PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}


@contextmanager
def _served(state: LodestarState) -> Iterator[int]:
    """A live LODESTAR on a free port the operator's programs do not hold — re-bound until it is
    (an assertion on a port-0 bind would be a random red)."""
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


def _upload(port: int, path: str, name: str, data: bytes, **fields: str) -> None:
    body, ctype = multipart(fields, name, data)
    got = request(port, "POST", path, body=body, headers=[("Content-Type", ctype)])
    assert got.status == 303, (path, name, got.status, got.text[:200])


def _pressed(port: int, path: str, fields: dict[str, str]) -> None:
    got = form(port, path, fields)
    assert got.status == 303, (path, got.status, got.text[:200])


def _load(port: int, which: str) -> dt.date:
    """Load ``which`` through the upload routes (and a schedule's card form); its data date."""
    if which == "schedule":
        _upload(port, "/onepager/upload", pr.PAIR_FILES[0], pr.pair_xml(slipped=False))
        _pressed(port, "/onepager/mapping", {"lane": cc.LANE, "include": cc.FLAG})
        return pr.PAIR_CLOCK
    case = next(
        c for c in (*pop.timeline_cases(), *pop.compare_cases()) if c.ident == IDENTS[which]
    )
    if case.kind == "timeline":
        _upload(port, "/onepager/upload", case.files[0], pop.workbook(case.rows))
    else:
        _upload(
            port, "/onepager-compare/upload", case.files[0], pop.workbook(case.prior), slot="prior"
        )
        _upload(
            port, "/onepager-compare/upload", case.files[1], pop.workbook(case.rows), slot="current"
        )
    return case.today


def _state(port: int, page: str) -> dict[str, Any]:
    got = request(port, "GET", f"/api/state?page={page}")
    assert got.status == 200, got.status
    return dict(json.loads(got.body))


def _strips_pptx(data: bytes) -> list[list[str]]:
    """Each slide's two marking strips' texts."""
    out = []
    for slide in dx._slides(data):
        named = {n: t for n, _d, t in dx._shapes(slide)}
        out.append([named.get("CUI marking (top)", ""), named.get("CUI marking (bottom)", "")])
    return out


def _strips_pdf(data: bytes) -> list[list[str]]:
    """Each PDF page's marking strips' texts."""
    return [
        [t for n, t in blocks if n.startswith("CUI marking (")] for blocks in dx._pdf_pages(data)
    ]


@pytest.mark.parametrize("which", list(CASES))
def test_a_deck_goes_round_the_studio_over_http(which: str) -> None:
    """Upload → state (K pages, the items typed) → the three exports (K slides, K PDF pages, a
    workbook) → the marking switched (every strip of the next exports says Unclassified) →
    clear → each export restored by its route (``pages`` as before, K included) → undo (no
    slide). Every step over HTTP."""
    page, k, per_page = CASES[which]
    path = _PATH[page]
    stem = path.lstrip("/")
    with _served(LodestarState()) as port:
        today = _load(port, which)
        _pressed(port, f"{path}/today", {"today": today.isoformat()})
        before = _state(port, page)
        pages = before["pages"]
        assert pages is not None and len(pages) == k, (which, None if pages is None else len(pages))
        assert [len(one["items"]) for one in pages] == per_page, which
        assert before["layout"] == pages[0] and len(before["continued"]) == k
        assert not any(one.get("links") for one in pages), "a link would add the PDF's annex"
        exports: dict[str, bytes] = {}
        for fmt in ("pptx", "pdf", "xlsx"):
            got = request(port, "GET", f"/export/{fmt}/{stem}")
            assert got.status == 200, (fmt, got.status, got.text[:200])
            exports[fmt] = got.body
        assert _strips_pptx(exports["pptx"]) == [[CUI_MARKING] * 2] * k
        assert _strips_pdf(exports["pdf"]) == [[CUI_MARKING] * 2] * k  # K pages: no annex
        with zipfile.ZipFile(io.BytesIO(exports["xlsx"])) as z:
            assert any(re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n) for n in z.namelist())
        # the marking, switched by the header's own form (UNCLASSIFIED, then back to CUI)
        _pressed(port, "/marking", {"marking": "unclassified", "next": path})
        marked = {
            fmt: request(port, "GET", f"/export/{fmt}/{stem}").body for fmt in ("pptx", "pdf")
        }
        assert _strips_pptx(marked["pptx"]) == [[UNCLASSIFIED_MARKING] * 2] * k
        assert _strips_pdf(marked["pdf"]) == [[UNCLASSIFIED_MARKING] * 2] * k
        # and back: the same form switched to CUI is CUI on every strip again (LAW 1: a route
        # that kept the last marking it was told, or wrote one sentence always, goes red here
        # or above)
        _pressed(port, "/marking", {"marking": "cui", "next": path})
        back_to_cui = {
            fmt: request(port, "GET", f"/export/{fmt}/{stem}").body for fmt in ("pptx", "pdf")
        }
        assert _strips_pptx(back_to_cui["pptx"]) == [[CUI_MARKING] * 2] * k
        assert _strips_pdf(back_to_cui["pdf"]) == [[CUI_MARKING] * 2] * k
        # cleared, then each export dropped back on the page's restore route
        _pressed(port, f"{path}/clear", {})
        assert _state(port, page)["layout"] is None
        for fmt, data in exports.items():
            _upload(port, f"{path}/restore/upload", f"deck.{fmt}", data)
            back = _state(port, page)
            assert back["pages"] is not None and len(back["pages"]) == k, (which, fmt)
            assert back["pages"] == pages, (which, fmt, "the restored deck is not the deck")
            _pressed(port, "/undo", {"next": path})
            assert _state(port, page)["layout"] is None, (which, fmt, "undo left the restore")


# ── the finished part of every page of a progress deck (E-13-T1, E-15-T1) — LAW 2 ────────────
#
# What the deck's other tests hold of "done" is read on page 1 (or on a deck of ONE swimlane,
# where a lane's place and its colour are the same number). The two witnesses below take a deck
# whose pages 2..K are shaded, round the program's own door (upload, form, ``GET /export/...``):
# E-13-T1 — every page of the PowerPoint and of the PDF holds its done PARTS and its done MARKS
# (the PDF's pages 2..K lost their marks and 500+ tests passed); E-15-T1 — each part's tone and
# each mark's ink follow the swimlane's COLOUR, never the swimlane's place on the page (a place
# taken for a colour painted 196 of 280 parts and marks of a K = 4 deck in the wrong tone).

_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
#: 24 swimlanes of 5 tasks, every task 40 % done to a Stop of its own: 120 parts and 120 marks,
#: on 3 slides of 8 swimlanes (typed by construction; the first page's swimlane at place 0 has
#: colour 0, the second's has colour 8, so a swimlane's place and its colour differ from page 2).
LANES, PER_LANE = 24, 5
LANE_DECK = (3, 120)  # (K, finished parts == marks)


def _lanes_xml() -> bytes:
    """``LANES`` swimlanes of ``PER_LANE`` overlapping 40 %-done tasks, as ``pr.pair_xml`` writes
    one swimlane of them (its dates, its Stop, its extended-attribute definitions)."""
    tasks = [cc._task(0, cc.TITLE, (cc.MON[0], "2026-03-30T17:00:00"), "Program")]
    uid = 0
    for lane in range(LANES):
        for _ in range(PER_LANE):
            uid += 1
            first = uid % 10
            task = cc._task(
                uid,
                f"Task {uid:03d}",
                (
                    f"2026-03-{pr._WORKDAYS[first]:02d}T08:00:00",
                    f"2026-03-{pr._WORKDAYS[first + 5]:02d}T17:00:00",
                ),
                f"Lane {lane:02d}",
            )
            stop = f"<Stop>2026-03-{pr._WORKDAYS[first + 2]:02d}T17:00:00</Stop>"
            task = task.replace("</Finish>", f"</Finish>{stop}", 1)
            tasks.append(task.replace("<PercentComplete>50", "<PercentComplete>40", 1))
    defs = [
        (cc.TEXT1, "Text1", "Swimlane"),
        (cc.TEXT2, "Text2", "Phase"),
        (cc.TEXT3, "Text3", "Area"),
        (cc.TEXT4, "Text4", "Owner"),
        (cc.FLAG1, "Flag1", "One Pager"),
        (cc.FLAG2, "Flag2", "Wider"),
    ]
    head = "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
        f"<Alias>{alias}</Alias></ExtendedAttribute>"
        for fid, raw, alias in defs
    )
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {cc.NS}><Name>{cc.TITLE}</Name>'
        f"<StartDate>{cc.MON[0]}</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{head}</ExtendedAttributes><Calendars>{cc._CALENDAR}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


def _progress_deck(which: str) -> tuple[dict[str, Any], bytes, bytes]:
    """The layout state's JSON, the PowerPoint and the PDF of a progress deck, every step a
    request to a live LODESTAR: ``schedule`` is the Timeline deck of ``CASES`` (K = 3, one
    swimlane, 17 stopped tasks and 9 complete ones: ``pr.PAIR_SPANS`` parts, ``pr.PAIR_MARKS``
    marks); ``lanes-timeline`` / ``lanes-compare`` take :func:`_lanes_xml` (the Compare deck takes
    it as PRIOR and as CURRENT)."""
    page = "compare" if which == "lanes-compare" else "timeline"
    path = _PATH[page]
    with _served(LodestarState()) as port:
        if which == "schedule":
            today = _load(port, "schedule")
        else:
            today = dt.date(2026, 9, 1)
            if page == "timeline":
                _upload(port, "/onepager/upload", "Lanes.xml", _lanes_xml())
                _pressed(port, "/onepager/mapping", {"lane": cc.LANE, "include": cc.FLAG})
            else:
                for slot, name in (("prior", "March.xml"), ("current", "April.xml")):
                    _upload(port, "/onepager-compare/upload", name, _lanes_xml(), slot=slot)
                    fields = {"slot": slot, "lane": cc.LANE, "include": cc.FLAG}
                    _pressed(port, "/onepager-compare/mapping", fields)
        _pressed(port, f"{path}/today", {"today": today.isoformat()})
        state = _state(port, page)
        stem = path.lstrip("/")
        pptx = request(port, "GET", f"/export/pptx/{stem}").body
        pdf = request(port, "GET", f"/export/pdf/{stem}").body
    return state, pptx, pdf


def _finished(item: dict[str, Any]) -> tuple[bool, bool]:
    """``(has a done part, has a done mark)`` — the layout's own words for what is drawn: a part
    wherever the layout carries ``progress_x``, a mark where that point is short of the end."""
    part = item.get("progress_x") is not None
    return part, part and item["progress_x"] < item["x1"]


def _names_per_page(fmt: str, data: bytes, prefix: str) -> list[list[str]]:
    """The names of the shapes starting ``prefix`` on each slide (PowerPoint) or page (PDF)."""
    if fmt == "pptx":
        return [
            [n for n, _d, _t in dx._shapes(s) if n.startswith(prefix)] for s in dx._slides(data)
        ]
    return [[n for n, _t in blocks if n.startswith(prefix)] for blocks in dx._pdf_pages(data)]


@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
@pytest.mark.parametrize("which", ["schedule", "lanes-timeline", "lanes-compare"])
def test_every_page_of_a_progress_deck_holds_its_done_parts_and_marks(which: str, fmt: str) -> None:
    """E-13-T1: on EVERY slide and page of the deck — the first, and 2..K — the shapes named
    ``Done part: <task>`` are those of the items the layout shades, and ``Done mark: <task>``
    those whose done point is short of the bar's end, each name once, less those where a letter
    would stand on the mark (``percent_look.left_out``). The totals are typed:
    the ``schedule`` deck's 26 parts and 17 marks (``i % 7`` stopped, ``i % 11`` complete, to
    task 120: worked by hand in ``test_onepager_painters_render``), the lanes' 120 and 120."""
    state, pptx, pdf = _progress_deck(which)
    pages = state["pages"]
    assert pages is not None
    want_parts = [
        [f"Done part: {it['name']}" for it in p["items"] if _finished(it)[0]] for p in pages
    ]
    want_marks = [
        [f"Done mark: {it['name']}" for it in p["items"] if _finished(it)[1]] for p in pages
    ]
    if which == "schedule":
        assert (len(pages), sum(map(len, want_parts)), sum(map(len, want_marks))) == (
            3,
            pr.PAIR_SPANS,
            pr.PAIR_MARKS,
        )
    else:
        assert (len(pages), sum(map(len, want_parts)), sum(map(len, want_marks))) == (
            LANE_DECK[0],
            LANE_DECK[1],
            LANE_DECK[1],
        )
    assert all(want_parts[n] and want_marks[n] for n in range(len(pages))), "a page nothing shades"
    data = pptx if fmt == "pptx" else pdf
    got_parts = _names_per_page(fmt, data, "Done part: ")
    got_marks = _names_per_page(fmt, data, "Done mark: ")
    assert len(got_parts) == len(got_marks) == len(pages), (fmt, len(got_parts), len(pages))
    # lead note: WAS every such mark; one that a letter would stand on is left out (R-A196-10)
    left_out = [[f"Done mark: {name}" for name in page] for page in look.left_out(data, fmt)]
    for n in range(len(pages)):
        assert sorted(got_parts[n]) == sorted(want_parts[n]), (which, fmt, f"page {n + 1}", "parts")
        marks = sorted([*got_marks[n], *left_out[n]])
        assert marks == sorted(want_marks[n]), (which, fmt, f"page {n + 1}", "marks")
    assert sum(map(len, got_marks)) == MARKS_DRAWN[which][fmt], (which, fmt)


#: The end marks each deck draws, counted in its files; a letter would stand on the others.
MARKS_DRAWN = {
    "schedule": {"pptx": 9, "pdf": 9},
    "lanes-timeline": {"pptx": 60, "pdf": 60},
    "lanes-compare": {"pptx": 60, "pdf": 60},
}


def _fills(fmt: str, data: bytes) -> dict[str, str]:
    """``name -> fill`` (``RRGGBB``) of every ``Activity:`` bar, ``Done part:`` and ``Done mark:``
    of the whole deck (task names are one deck's, so a name is on one page)."""
    out: dict[str, str] = {}
    if fmt == "pptx":
        for slide in dx._slides(data):
            for sp in slide.iter(dx._P + "sp"):
                nv = sp.find(f"{dx._P}nvSpPr/{dx._P}cNvPr")
                fill = sp.find(f"{dx._P}spPr/{_A}solidFill/{_A}srgbClr")
                name = (nv.get("name") or "") if nv is not None else ""
                if fill is not None and name.startswith(
                    ("Activity: ", "Done part: ", "Done mark: ")
                ):
                    out[name] = (fill.get("val") or "").upper()
    else:
        for name, ops in _blocks(data):
            if name.startswith(("Activity: ", "Done part: ", "Done mark: ")):
                out[name] = _rgb_of(ops)
    return out


@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
@pytest.mark.parametrize("which", ["lanes-timeline", "lanes-compare"])
def test_every_bar_is_its_swimlanes_colour_and_finished_in_one_look_on_every_page(
    which: str, fmt: str
) -> None:
    """E-15-T1: a bar's fill follows the COLOUR of the swimlane it is drawn in on every page, never
    the swimlane's place on that page; and its finished part and its mark are the same two colours
    whatever that is (LODESTAR 2.10, R-A196-1).
    From page 2 of this deck a swimlane's place and its colour differ in all 80 shaded bars
    (read off the layout first, so the test cannot pass on a deck that does not tell them
    apart). lead note: RENAMED, WAS ``test_the_finished_part_follows_its_swimlanes_colour...``,
    whose witness was the tone and the mark's ink, each its hue's own; the bar's fill is the
    witness now, judged by the colour the page's own state gives its swimlane."""
    state, pptx, pdf = _progress_deck(which)
    pages = state["pages"]
    assert pages is not None and len(pages) == LANE_DECK[0]
    late = [
        it["name"]
        for p in pages[1:]
        for it in p["items"]
        if _finished(it)[1] and p["lanes"][it["lane"]]["color"] % 10 != it["lane"] % 10
    ]
    assert len(late) == 2 * 8 * PER_LANE, len(late)  # every shaded bar of pages 2 and 3
    fills = _fills(fmt, pptx if fmt == "pptx" else pdf)
    drawn: set[str] = set()
    marked = 0
    for n, p in enumerate(pages):
        for it in p["items"]:
            if not _finished(it)[1]:
                continue
            bar = fills[f"Activity: {it['name']}"]
            # lead note: WAS that every one of them has its mark (R-A196-10: not under a letter)
            seen = (fills[f"Done part: {it['name']}"], fills.get(f"Done mark: {it['name']}"))
            hue = p["lanes"][it["lane"]]["color"] % 10
            where = (which, fmt, f"page {n + 1}", it["name"], f"bar {bar}")
            assert bar == pptx_writer.LANE_PALETTE[hue], where
            assert seen in {("1A1A1A", "FFFFFF"), ("1A1A1A", None)}, (*where, seen)
            drawn.add(bar)
            marked += seen[1] is not None
    assert len(drawn) == 10  # every colour of the palette is drawn
    assert marked == MARKS_DRAWN[which][fmt]
