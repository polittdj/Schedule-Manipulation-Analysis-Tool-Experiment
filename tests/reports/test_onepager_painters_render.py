"""The two EXPORTS as an independent renderer shows them, judged by the page-space oracle.

ADR-0545's fourth ask — nothing flows off the page, nothing overlaps — measured on the files
the operator hands on, not on the layout that produced them:

* **the PDF**, read by poppler (``pdftotext -bbox``): every word's box on the slide's page;
* **the PowerPoint**, rendered by LibreOffice Impress to a PDF and read by poppler the same
  way — LibreOffice sets the deck's Calibri in Carlito, its metric twin, so the widths are the
  face's own (a run that substituted any other face is not judged: it says so and skips).

For each export of four subjects (the operator's six-row template pair, a long-swimlane-names
pair, a dense pair, a slide with a wrapped label — as a Compare pair and as a Timeline list),
exported the way the program exports them: every text of the oracle's model is FOUND among the
words (so a line an exporter dropped, or drew a row away, is named); every other word on the
page is the exporter's own furniture — the two marking strips, the source line, the read-me —
and nothing else; and the oracle judges the measured boxes, furniture included: no fault.

Rows the ONE slide of 2.4 left off are read back the same two ways on the deck that replaces it
(LODESTAR 2.5, ruling 28 — nothing is left off for space on any export; A177's R-26): poppler and
LibreOffice each read K pages, none a left-off page or note, and each such row on a later page.

Poppler and LibreOffice are instruments this module cannot do without: when one is absent the
test SKIPS and names it (the convention of ``test_pdf_export.py`` and
``test_pptx_libreoffice_interop.py``). Each check has a mutation twin that breaks the exporter
in memory and watches the same measurement name the break.

THE SCHEDULE PAIR (LODESTAR 2.5, stage D2e — A178's R-46): ONE pair of schedules that needs
three slides, built through LODESTAR's own forms (:func:`pair_served`, :func:`pair`), is judged
per SLIDE against the page of the deck the export actions lay out — its driving-slack runs, its
labels with their extra fields, its finished parts and their marks:

* with NO instrument (these run everywhere): the pair is what this module says (K, each page's
  counts, the totals by hand); the PowerPoint's shape names and the PDF's block names, per
  slide; the record restored from each export draws every slide as it was; LAW 1 on the bytes
  (a column nobody chose, a target that is not drawn); Polaris² takes no schedule, so its two
  painters are not judged;
* LOCAL-ONLY (LibreOffice and poppler — CI's ``test`` and ``floor`` jobs install neither, so
  these two SKIP there by name): the deck as LibreOffice renders it, and the PDF as poppler
  reads it, each slide through the page-space oracle.

The studio's own two painters of that pair — the screen and the print — are judged in
``tests/lodestar/test_lodestar_progress_page.py``, which imports the pair from here. This module
holds no browser.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import html
import json
import re
import socketserver
import subprocess
import sys
import threading
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from reports import deck_oracle as deck_judge
from reports import deck_population as dpop
from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import pdf as pdf_mod
from schedule_forensics.reports import pptx as pp
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web import onepager_compare as page_compare

# the pair is built through LODESTAR's forms with the studio-controls file's own form reader
# (tests/lodestar): this module is collected from tests/reports, so that folder is put on the path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lodestar"))
import test_lodestar_studio_schedule_controls as cc
import test_onepager_deck_exports as dx

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.app import SessionState, create_app

MARKING = "Controlled Unclassified Information"
GENERATOR = "LODESTAR 2.2.0"
SUBJECTS = {"operator": (0, 0), "long-lanes": (2, 2), "dense": (5, 5), "wrapped": (51, 33)}
LEFT_OFF = {"timeline": 6, "compare": 68}
_EXPORTS: dict[tuple[str, str], Callable[..., Any]] = {
    ("timeline", "pdf"): actions.onepager_pdf,
    ("timeline", "pptx"): actions.onepager_pptx,
    ("compare", "pdf"): actions.compare_pdf,
    ("compare", "pptx"): actions.compare_pptx,
}


def _case(kind: str, index: int) -> pop.Case:
    return (pop.compare_cases() if kind == "compare" else pop.timeline_cases())[index]


@cache
def _built(kind: str, index: int) -> tuple[Any, Any, oracle.Expect]:
    """``(session, layout, expectation)`` of one population case — the layout the export
    action itself lays out for that session."""
    case = _case(kind, index)
    st = pop.session(case)
    layout = (
        page_compare.onepager_compare_layout if kind == "compare" else page_timeline.onepager_layout
    )
    lay = layout(st, case.today)
    assert lay is not None, case.ident
    return st, lay, pop.expect(case, st)


def _export(kind: str, index: int, what: str) -> bytes:
    st, _lay, _expect = _built(kind, index)
    got = _EXPORTS[(kind, what)](st, _case(kind, index).today, MARKING, GENERATOR)
    assert not isinstance(got, str), got
    return bytes(got.content)


def _subject(kind: str, name: str) -> int:
    return SUBJECTS[name][0 if kind == "compare" else 1]


def _read(
    lay: Any, words: list[painters.Word], face: painters.Face
) -> tuple[painters.Painted, list[oracle.Box]]:
    painted, rest = painters.pdf_scene(lay, words, face)
    return painted, painters.furniture_lines(rest, face)


def _furniture_problems(furniture: list[oracle.Box], lay: Any) -> list[str]:
    """What is wrong with the words no model text claimed: they must be the two marking
    strips, the source line (one line or two) and the read-me — and nothing else."""
    texts = [b.text for b in furniture]
    problems = []
    if texts.count(MARKING) != 2:
        problems.append(f"the marking is on the page {texts.count(MARKING)} time(s), not 2")
    rest = [t for t in texts if t != MARKING]
    read_me = [t for t in rest if t.startswith(("Timeline: months", "Solid = current"))]
    if len(read_me) != 1:
        problems.append(f"{len(read_me)} read-me line(s): {read_me}")
    source = " ".join(t for t in rest if t not in read_me)
    if not source.startswith(("Source: ", "Prior: ")) or not source.endswith(f"by {GENERATOR}"):
        problems.append(f"unaccounted words on the page: {source!r}")
    for b in furniture:
        if b.y0 < -0.05 or b.y1 > float(lay.h) + 0.05:
            problems.append(f"furniture off the page: {b.text!r}")
    return problems


def _report(
    painted: painters.Painted, furniture: list[oracle.Box], lay: Any, expect: Any
) -> list[str]:
    judged = oracle.judge(painted.scene, expect=expect, furniture=furniture)[0]
    return [*painted.problems, *_furniture_problems(furniture, lay), *(str(f) for f in judged)]


# ── the deck the exports write (LODESTAR 2.5, A177's R-26) ────────────────────────────────────


def _deck(kind: str, index: int) -> Any:
    """The deck the export action lays out for :func:`_built`'s session: the six export actions
    write EVERY page of it (ruling 28 — nothing is left off for space on any export)."""
    st, _lay, _expect = _built(kind, index)
    seam = page_compare.onepager_compare_deck if kind == "compare" else page_timeline.onepager_deck
    deck = seam(st, _case(kind, index).today)
    assert deck is not None
    return deck


def _pages_judged(kind: str, index: int) -> list[tuple[Any, oracle.Expect]]:
    """``(page, its Expect)`` per page of the deck. ONE page is the old slide (asserted), judged as
    before with the whole list's Expect; on K >= 2 each page's Expect is the deck oracle's
    (``deck_oracle._page_expect``: the CASE's rows drawn on that page, each continued swimlane
    spelled as the page draws it)."""
    st, lay, expect = _built(kind, index)
    deck = _deck(kind, index)
    as_json = oc.compare_layout_json if kind == "compare" else op.layout_json
    if len(deck.pages) == 1:
        assert as_json(deck.pages[0]) == as_json(lay)
        return [(lay, expect)]
    case = _case(kind, index)
    whole = (oc.compare_deck_json if kind == "compare" else op.deck_json)(deck)
    dc = dpop.DeckCase(case.ident, kind, "population", case=case)
    judged = deck_judge._Deck(json.loads(json.dumps(whole)), dpop.deck_expect(dc, st, lay))
    return [(page, deck_judge._page_expect(judged, k)) for k, page in enumerate(deck.pages)]


def _poppler_pages(exe: str, path: Path) -> int:
    """How many pages poppler reads in ``path`` (``pdftotext`` ends each with a form feed)."""
    done = subprocess.run([exe, str(path), "-"], capture_output=True, check=True, timeout=120)
    return done.stdout.count(b"\f")


def _labels_read(page: Any, painted: painters.Painted) -> Counter[str]:
    """The names of the items of ``page`` whose label the instrument READ (a line of it found
    where the page's model sets it), each once."""
    owners = {(b.role, b.n): b.owner for b in oracle.scene(page).texts}
    found = {owners[key] for key in painted.placed if key[0] == "label"}
    return Counter(p.name for i, p in enumerate(page.items) if f"item:{i}" in found)


# ── the PDF, read by poppler ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_pdf_as_poppler_reads_it_keeps_the_page(
    tmp_path: Path, kind: str, subject: str
) -> None:
    """Each page of the PDF as poppler reads it keeps the page. RE-PINNED by A177's R-26 (ruling
    28 — nothing is left off for space on any export): the export is the DECK, one page per
    slide, so poppler reads K pages (printed), each judged against ITS page of the deck, and
    every item of the list is read ONCE across them — the dense lists are K >= 2 now."""
    exe = painters.tool("pdftotext")
    index = _subject(kind, subject)
    _st, _lay, expect = _built(kind, index)
    path = tmp_path / "slide.pdf"
    path.write_bytes(_export(kind, index, "pdf"))
    judged = _pages_judged(kind, index)
    print(kind, subject, "K", len(judged), "poppler pages", _poppler_pages(exe, path))
    assert _poppler_pages(exe, path) == len(judged)
    read: Counter[str] = Counter()
    for k, (page, page_expect) in enumerate(judged, start=1):
        words = painters.pdf_words(exe, path, k)
        painted, furniture = _read(page, words, painters.HELVETICA)
        assert len(painted.placed) == len(oracle.text_boxes(page)) >= 20, k
        assert _report(painted, furniture, page, page_expect) == [], k
        # the words were found WHERE the layout puts them — on its baselines, at its sizes (the
        # title and the subtitle at the exports' own scale) — not merely somewhere on the page
        assert painters.misplaced(painted, page, drop=painters.PDF_DROP, em=0.004) == [], k
        read += _labels_read(page, painted)
    assert read == Counter(name for _lane, name in expect.items)


def test_mutation_a_pdf_title_set_as_one_run_is_named_by_what_poppler_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the header as the PDF painted it — the whole title as ONE run at 16 pt in a
    760-pt box, the subtitle as one at 7.5 — on the dense pair, whose title the layout sets on
    two lines: poppler finds no second line, and names it."""
    exe = painters.tool("pdftotext")

    def old(lay: Any, right: float) -> list[tuple[str, list[str], float, float, float, float]]:
        return [
            ("Title", [lay.title], 16.0, lay.title_y - 15, 760.0, 18.0),
            ("Subtitle", [lay.subtitle], 7.5, lay.sub_y - 8, 900.0, 10.0),
        ]

    monkeypatch.setattr(pdf_mod, "header_blocks", old)
    index = _subject("compare", "dense")
    _st, lay, _expect = _built("compare", index)
    path = tmp_path / "slide.pdf"
    path.write_bytes(_export("compare", index, "pdf"))
    painted, _furniture = _read(lay, painters.pdf_words(exe, path), painters.HELVETICA)
    assert len(lay.title_lines) == 2
    # every word of the title is on the page — on ONE line, at 16 pt: both of the layout's
    # lines are named by where they are not
    named = painters.misplaced(painted, lay, drop=painters.PDF_DROP, em=0.004)
    assert [line.split(" ")[0] for line in named if line.startswith("title:")] == [
        "title:0",
        "title:1",
    ], named


# ── the PowerPoint, rendered by LibreOffice and read by poppler ───────────────────────────────

#: How far from its place LibreOffice sets a bar's DATE RUN when it renders the deck — the
#: tolerance this module judges a run's place to on that render (the oracle's ``DATE_TOL``,
#: 0.1 pt, everywhere else: the PDF export sets every run within 0.002 pt of the layout's x,
#: and the deck's own cell ends — or begins — exactly there, ``test_onepager_painters``).
#: MEASURED for LODESTAR 2.4 (stage D1b) on LibreOffice 24.2: a run anchored at its START (left-
#: aligned in its cell) lands -0.04 to +0.01 pt from its x; one anchored at its END (right-
#: aligned) ends -0.14 to +0.26 pt short of it — on every sixth slide of the seeded population
#: (108 slides, 2,961 such runs: 9.6 % beyond 0.1 pt, the worst 0.261 at a 3.6-pt label). The
#: 2.2 labels right-aligned in the same renders drift up to 0.74 pt. Where PowerPoint itself
#: sets a right-aligned run is UNVERIFIED here. 0.3 pt still leaves a logic link's 4.2-pt head
#: 0.5 pt clear of a date beside the bar.
LO_DATE_TOL = 0.3


def _deck_words(tmp_path: Path, data: bytes) -> list[painters.Word]:
    """The deck as LibreOffice renders it, as poppler's words — or a SKIP naming the missing
    instrument, or the face LibreOffice set the deck's Calibri in when it is not its twin."""
    soffice, exe = painters.tool("soffice"), painters.tool("pdftotext")
    deck = tmp_path / "slide.pptx"
    deck.write_bytes(data)
    rendered = painters.libreoffice_pdf(soffice, deck, tmp_path / "lo")
    fonts = painters.pdf_fonts(rendered)
    if not fonts or any("Carlito" not in name for name, _a, _d in fonts):
        pytest.skip(
            "LibreOffice set the deck in "
            f"{sorted({name.split('+')[-1] for name, _a, _d in fonts})}, not in Carlito (the "
            "metric twin of the deck's Calibri): its widths are another face's"
        )
    for _name, ascent, descent in fonts:  # the numbers poppler boxes this face with
        assert (ascent, descent) == (painters.CARLITO.ascent, painters.CARLITO.descent)
    return painters.pdf_words(exe, rendered)


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_deck_as_libreoffice_renders_it_keeps_the_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, subject: str
) -> None:
    """Each slide of the deck as LibreOffice renders it keeps the page. RE-PINNED by A177's R-26
    (ruling 28): the deck is K slides, so the render is K pages (printed), each judged against
    ITS page of the deck, and every item of the list is read ONCE across them."""
    index = _subject(kind, subject)
    _st, _lay, expect = _built(kind, index)
    first = _deck_words(tmp_path, _export(kind, index, "pptx"))
    rendered = tmp_path / "lo" / "slide.pdf"  # where ``_deck_words`` had LibreOffice write it
    exe = painters.tool("pdftotext")
    judged = _pages_judged(kind, index)
    print(kind, subject, "K", len(judged), "LibreOffice pages", _poppler_pages(exe, rendered))
    assert _poppler_pages(exe, rendered) == len(judged)
    read: Counter[str] = Counter()
    # ``DATE_TOL`` is LibreOffice's drift (LO_DATE_TOL, LODESTAR 2.4) for the judgement below
    monkeypatch.setattr(oracle, "DATE_TOL", LO_DATE_TOL)
    for k, (lay, page_expect) in enumerate(judged, start=1):
        words = first if k == 1 else painters.pdf_words(exe, rendered, k)
        painted, furniture = _read(lay, words, painters.CARLITO)
        assert len(painted.placed) == len(oracle.text_boxes(lay)) >= 20, k
        assert painted.problems == [], k
        read += _labels_read(lay, painted)
        _the_render_keeps_the_page(painted, furniture, lay, page_expect)
    assert read == Counter(name for _lane, name in expect.items)


def _the_render_keeps_the_page(
    painted: painters.Painted, furniture: list[oracle.Box], lay: Any, expect: oracle.Expect
) -> None:
    """One page of the LibreOffice render, judged as this module always judged its one slide."""
    # every line is where the deck's box put it: LibreOffice sets Carlito a constant 0.048 em
    # under the layout's rule in ANY box (``painters.CARLITO_DROP`` — measured), and every
    # title, subtitle, swimlane-name, label, tag, caption and legend line is that far under
    # the layout's baseline, to a hundredth of an em — so a line that is elsewhere is named
    assert painters.misplaced(painted, lay, drop=painters.CARLITO_DROP) == []
    # ... and with that constant taken out, the deck AS RENDERED keeps the page: the widths
    # are the face's own, the positions the deck's own. (With it left in, LibreOffice's own
    # render has em-box contacts of up to 0.3 pt where the layout leaves a tenth of a point —
    # the data-date caption over a legend symbol, a 4-pt label over the next row's connector;
    # whether PowerPoint has them hangs on where IT sets Calibri: UNVERIFIED, said in ADR-0545.)
    level, floor = painters.lifted(painted, furniture, painters.CARLITO_DROP)
    # ... a date run's place held to LibreOffice's own measured drift (LO_DATE_TOL, LODESTAR 2.4:
    # set by the caller)
    assert _report(level, floor, lay, expect) == []


def test_mutation_a_deck_run_half_a_point_from_its_place_is_named_by_the_render(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: every date run's cell in the deck half a point to the right of where the layout
    put it. LibreOffice's render, judged with its own drift allowed for (:data:`LO_DATE_TOL`),
    still names each run that moved off its place — a start date nearer its bar than 5 pt, an
    inside finish date nearer its bar's end than 2."""
    real = pp.date_run_blocks
    monkeypatch.setattr(
        pp,
        "date_run_blocks",
        lambda lay, p: [(w, t, a, x + 0.5, *rest) for w, t, a, x, *rest in real(lay, p)],
    )
    monkeypatch.setattr(oracle, "DATE_TOL", LO_DATE_TOL)
    index = _subject("compare", "operator")
    _st, lay, expect = _built("compare", index)
    words = _deck_words(tmp_path, _export("compare", index, "pptx"))
    painted, furniture = _read(lay, words, painters.CARLITO)
    level, floor = painters.lifted(painted, furniture, painters.CARLITO_DROP)
    said = [f for f in _report(level, floor, lay, expect) if f.startswith("date_run")]
    runs = [(p.start_label, p.start_anchor) for p in lay.items if p.start_label]
    runs += [(p.finish_label, p.finish_anchor) for p in lay.items if p.finish_label]
    # an END-anchored run (the start date beside, a finish date inside) moved toward its bar's
    # edge: each is named; a START-anchored one moved away from it by 0.5 pt: also named
    assert len(said) == len(runs) == 4, said
    assert {f.split(" ")[0] for f in said} == {"date_run_not_beside_bar", "date_run_outside_bar"}


def test_mutation_a_deck_label_on_its_shapes_row_is_named_by_the_render(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the deck's label as it was placed — one run of ``label`` on the item's own
    row — on the slide whose layout WRAPS a label: the render has no second line, by name."""

    def old(lay: Any, p: Any) -> Any:
        return [p.label], "l", p.label_x, p.y - lay.row_h / 2, p.label_w, lay.row_h

    monkeypatch.setattr(pp, "label_block", old)
    index = _subject("timeline", "wrapped")
    _st, lay, _expect = _built("timeline", index)
    wrapped = next(p for p in lay.items if len(p.lines) == 2)
    words = _deck_words(tmp_path, _export("timeline", index, "pptx"))
    painted, _furniture = _read(lay, words, painters.CARLITO)
    # the one long run lies over the other labels of its row: neither of the wrapped label's
    # two lines is found as the layout cut them — both are named
    for line in wrapped.lines:
        assert f"in the model, not found in the PDF: label:{_nth(lay, wrapped, line)} {line!r}" in (
            painted.problems
        ), painted.problems


# ── a label on rows of its own, as the pixels show it ─────────────────────────────────────────

#: A roomy slide of each kind with a ONE-line label on rows of its own under a BAR, its first
#: letters under the bar itself — under each setting of the switch (``onepager.DATE_RUNS``).
#: ``switch-off`` (the dates in the label, 2.2's slide): the product's own template pair
#: ("Uncrewed Lander Campaign", rows 67 pt apart) and a Timeline list of eight (rows 57 pt
#: apart). ``dates-at-the-bar`` (LODESTAR 2.4): neither sets such a label any more — the name
#: alone fits beside its bar — so the ONE Timeline slide of the seeded population that still
#: does (timeline-111, rows 67 pt apart, its two dates beside the bar), and, as no Compare slide
#: of it does (compare-191's label begins 434 pt LEFT of its bar), a pair made for it by hand
#: (:data:`UNDER_PAIR`). MOVED 2026-12-02 by name: ``{"compare": 0, "timeline": 31}``.
UNDER: dict[tuple[str, str], int | str] = {
    ("compare", "dates-at-the-bar"): "hand",
    ("timeline", "dates-at-the-bar"): 111,
    ("compare", "switch-off"): 0,
    ("timeline", "switch-off"): 31,
}
SWITCH = ["dates-at-the-bar", "switch-off"]
#: The hand-made Compare witness: one list loaded as both the prior and the current one (every
#: row unchanged — no ghost, no connector), six rows in three swimlanes, so the rows stand 80.5
#: pt apart at the 14-pt cap. Its first row's NAME — 310.3 pt at 14 pt — fits neither beside its
#: bar and dates (183.7 pt of chart left of them, 185.0 right), nor inside the 225.3-pt bar: it is
#: set on rows of its own, beginning under the bar's left end; its two dates stand beside the
#: bar. The data date (4/19/27) stands left of that bar, clear of the strip the pixels are read
#: down. (Measured on the layout as built, 2026-12-02.)
UNDER_NAME = "Integrated propulsion qualification test campaign"
UNDER_PAIR = (
    ("101", "Propulsion", UNDER_NAME, (2027, 5, 3), (2027, 8, 27)),
    ("102", "Propulsion", "Hot fire", (2027, 10, 4), (2027, 11, 12)),
    ("201", "Avionics", "Bench build", (2027, 1, 11), (2027, 3, 19)),
    ("202", "Avionics", "SIL", (2027, 9, 6), (2027, 9, 6)),
    ("301", "Structures", "Tank weld", (2027, 2, 1), (2027, 4, 2)),
    ("302", "Structures", "Proof", (2027, 11, 22), (2027, 12, 17)),
)
UNDER_PAIR_TODAY = dt.date(2027, 4, 19)


def _under(kind: str, switch: str, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, dt.date, Any]:
    """``(session, data date, layout)`` of the witness of ``kind`` under ``switch`` — a FRESH
    session laid out with the switch set first (a session caches its slide with no regard to
    the switch)."""
    monkeypatch.setattr(op, "DATE_RUNS", switch == "dates-at-the-bar")
    witness = UNDER[(kind, switch)]
    if witness == "hand":
        from schedule_forensics.web.state import SessionState

        st = SessionState()
        book = pop.workbook(
            [
                (uid, lane, name, dt.date(*a), dt.date(*b), "")
                for uid, lane, name, a, b in UNDER_PAIR
            ]
        )
        actions.load_compare(st, "prior", "prior.xlsx", book, max_bytes=pop.MB)
        actions.load_compare(st, "current", "current.xlsx", book, max_bytes=pop.MB)
        today = UNDER_PAIR_TODAY
    else:
        case = _case(kind, int(witness))
        st, today = pop.session(case), case.today
    layout = (
        page_compare.onepager_compare_layout if kind == "compare" else page_timeline.onepager_layout
    )
    return st, today, layout(st, today)


def _air_as_rendered(tmp_path: Path, kind: str, what: str, lay: Any, data: bytes) -> float:
    """The empty page between the foot of the bar and the first ink of the label set on rows
    of its own under it, read off the PIXELS poppler renders (the deck through LibreOffice
    first) — no model of the text, none of the shape. The bar's foot is asserted to be where
    the layout draws it, so that what is measured is this item's."""
    exe = painters.tool("pdftoppm")
    path = tmp_path / f"slide.{what}"
    path.write_bytes(data)
    if what == "pptx":
        path = painters.libreoffice_pdf(painters.tool("soffice"), path, tmp_path / "lo")
    (p,) = (q for q in lay.items if q.lines and not q.milestone)
    assert len(p.lines) == 1 and lay.row_h > 55 and lay.label_pt == 14.0
    strip = max(p.x0, p.label_x) + 1, min(p.x1, p.label_x + p.label_w) - 1
    assert strip[1] - strip[0] > 60, "the label's first letters stand under its own bar"
    pixels = painters.pdf_pixels(exe, path)
    foot, ink = painters.pixels_under(pixels, 144, *strip, p.y, p.y + lay.row_h + lay.label_pt)
    assert foot == pytest.approx(p.y + lay.bar_h / 2, abs=1.0), "the bar, where the layout has it"
    assert ink is not None, "no ink under the bar down to a row pitch below it"
    return ink - foot


@pytest.mark.parametrize("switch", SWITCH)
@pytest.mark.parametrize("what", ["pdf", "pptx"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_label_on_rows_of_its_own_is_rendered_just_under_its_shape(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, what: str, switch: str
) -> None:
    """ADR-0545, the lead's finding of 2026-12-01: both exporters read the layout's ``label_y``
    (neither was changed) — the label's letters begin 6 to 10 pt under the bar's foot: the 3-pt
    gap, the width of a 14-pt label's halo (2.94), and the 1 to 2 pt between the top of the em
    box and the top of a capital (LibreOffice sets Carlito 0.7 pt lower still). One row pitch
    under, as the layout had it, they began 45 pt and more under it (the twin below)."""
    st, today, lay = _under(kind, switch, monkeypatch)
    got = _EXPORTS[(kind, what)](st, today, MARKING, GENERATOR)
    assert not isinstance(got, str), got
    air = _air_as_rendered(tmp_path, kind, what, lay, bytes(got.content))
    assert 5.5 <= air <= 10.5, air


@pytest.mark.parametrize("switch", SWITCH)
@pytest.mark.parametrize("what", ["pdf", "pptx"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_mutation_a_label_left_a_row_pitch_under_is_named_by_the_pixels(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, what: str, switch: str
) -> None:
    """MUTATION: the layout as it was — the label one row PITCH under its shape. The same
    measurement of the same export finds most of a row of empty page between them."""
    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    monkeypatch.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
    st, today, lay = _under(kind, switch, monkeypatch)
    got = _EXPORTS[(kind, what)](st, today, MARKING, GENERATOR)
    assert not isinstance(got, str), got
    air = _air_as_rendered(tmp_path, kind, what, lay, bytes(got.content))
    assert air > 35 and air == pytest.approx(lay.row_h - lay.bar_h / 2 - 5.0, abs=2.5), air


@pytest.mark.parametrize("switch", SWITCH)
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_witnesses_of_a_label_on_rows_of_its_own_are_what_this_module_says(
    monkeypatch: pytest.MonkeyPatch, kind: str, switch: str
) -> None:
    """Each witness sets exactly ONE one-line label on rows of its own under a bar, on a roomy
    slide at the 14-pt cap, beginning under the bar itself; with the dates at the bar its two
    dates stand BESIDE the bar (none inside it, across the strip the pixels are read down)."""
    _st, _today, lay = _under(kind, switch, monkeypatch)
    (p,) = (q for q in lay.items if q.lines and not q.milestone)
    assert len(p.lines) == 1 and lay.row_h > 55 and lay.label_pt == 14.0
    assert p.x0 <= p.label_x < p.x1 - 60
    if switch == "dates-at-the-bar":
        assert p.start_label and p.finish_label and not (p.start_inside or p.finish_inside)
        assert p.label == p.lines[0] == p.name  # the name alone: its dates are runs
    else:
        assert not p.start_label and p.label.endswith(")")  # 2.2's one label, dates and all


def _nth(lay: Any, item: Any, line: str) -> int:
    """The ordinal of one line of ``item``'s label among the slide's label texts."""
    n = 0
    for p in lay.items:
        for text in list(p.lines) or [p.label]:
            if p is item and text == line:
                return n
            n += 1
    raise AssertionError(line)


#: A source line naming two files of 112 characters each — what the population's long file
#: names make of the Compare export's footer: far past the row at 5.5 pt, in any face.
_LONG_SOURCE = (
    "Prior: " + "Integrated_Avionics_and_Flight_Software_Verification_" * 2 + "prior.xlsx"
    " \u00b7 Current: "
    + "Integrated_Avionics_and_Flight_Software_Verification_" * 2
    + "current.xlsx \u00b7 87 rows \u00b7 moves in calendar days \u00b7 generated 2026-11-30 by "
    + GENERATOR
)


def _long_footer_report(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[str]:
    _st, lay, expect = _built("compare", _subject("compare", "operator"))
    data = pp.render_onepager_compare_pptx(lay, marking=MARKING, source=_LONG_SOURCE)
    painted, furniture = _read(lay, _deck_words(tmp_path, data), painters.CARLITO)
    level, floor = painters.lifted(painted, furniture, painters.CARLITO_DROP)
    monkeypatch.setattr(oracle, "DATE_TOL", LO_DATE_TOL)  # LibreOffice's own drift (LODESTAR 2.4)
    return _report(level, floor, lay, expect)


def test_a_long_source_line_is_rendered_beside_the_read_me(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert _long_footer_report(tmp_path, monkeypatch) == []


def test_mutation_a_source_line_in_its_old_box_is_found_on_the_read_me(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the footer as it was — the whole source line at 5.5 pt in a fixed box. The
    render puts it across the read-me: the two lines' words interleave on one row of the page,
    so no clean read-me line and no clean source line is left to find — named."""
    monkeypatch.setattr(pp, "fit_footer", lambda source, read_me, width: ([source], 5.5, 500.0))
    said = _long_footer_report(tmp_path, monkeypatch)
    assert any("read-me line(s)" in line or "unaccounted words" in line for line in said), said


# ── rows left off, read back by both instruments ──────────────────────────────────────────────
# RE-PINNED by A177's R-26 (ruling 28 — nothing is left off for space on any export): the lists
# whose ONE slide left rows off (:data:`LEFT_OFF`, the old seam's ``left_off``) export a DECK —
# no "Rows left off the slide" page, no left-off notes, and every row the old slide left off is
# read on the page of the deck that draws it, by its label, through the same two instruments —
# some of them on a LATER page. (R-26's "each on a later page" FELL on compare-068: the old slide
# left off three REMOVED rows the deck draws on page 1 — it cuts in order, the old slide dropped
# removed rows first.)


def _left_by_the_old_slide(kind: str, index: int) -> Counter[str]:
    """The names of the rows the OLD one-slide layout left off: the case's rows less the ones it
    drew (counted, so two namesakes stay two) — as many as its own ``left_off`` lines."""
    _st, lay, expect = _built(kind, index)
    gone = Counter(name for _lane, name in expect.items) - Counter(p.name for p in lay.items)
    assert len(lay.left_off) >= 5 and sum(gone.values()) == len(lay.left_off), (gone, lay.left_off)
    return gone


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_poppler_reads_the_rows_left_off_on_the_page_after_the_slide(
    tmp_path: Path, kind: str
) -> None:
    exe = painters.tool("pdftotext")
    index = LEFT_OFF[kind]
    gone = _left_by_the_old_slide(kind, index)
    path = tmp_path / "slide.pdf"
    path.write_bytes(_export(kind, index, "pdf"))
    judged = _pages_judged(kind, index)
    print(kind, "K", len(judged), "poppler pages", _poppler_pages(exe, path), "gone", len(gone))
    assert _poppler_pages(exe, path) == len(judged) >= 2
    read: Counter[str] = Counter()
    later: Counter[str] = Counter()
    for k, (page, _expect) in enumerate(judged, start=1):
        words = painters.pdf_words(exe, path, k)
        text = " ".join(w.text for w in words)
        assert "Rows left off the slide" not in text and "left off" not in text, k
        assert text.count(MARKING) == 2, k
        assert all(w.x0 >= 0 and w.x1 <= 960 and w.y0 >= 0 and w.y1 <= 540 for w in words), k
        labels = _labels_read(page, _read(page, words, painters.HELVETICA)[0])
        read += labels
        later += labels if k >= 2 else Counter()
    assert gone - read == Counter(), gone - read
    print(kind, "rows the old slide left off, read on a later page:", sum((gone & later).values()))
    assert gone & later, "no row the old slide left off is on a later page"


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_libreoffice_reads_the_rows_left_off_in_the_decks_notes(tmp_path: Path, kind: str) -> None:
    soffice = painters.tool("soffice")
    index = LEFT_OFF[kind]
    gone = _left_by_the_old_slide(kind, index)
    _st, lay, _expect = _built(kind, index)
    deck = tmp_path / "slide.pptx"
    deck.write_bytes(_export(kind, index, "pptx"))
    out = tmp_path / "lo"
    out.mkdir()
    subprocess.run(
        [
            soffice,
            f"-env:UserInstallation=file://{out / '_lo_profile'}",
            "--headless",
            "--norestore",
            "--convert-to",
            "fodp",
            "--outdir",
            str(out),
            str(deck),
        ],
        capture_output=True,
        timeout=300,
        check=False,
    )
    flat = out / "slide.fodp"
    if not flat.exists():
        pytest.skip("this LibreOffice does not load a .pptx (no Impress import filter)")
    ns = {
        "p": "urn:oasis:names:tc:opendocument:xmlns:presentation:1.0",
        "d": "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0",
        "o": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    }
    pages = ET.parse(flat).getroot().findall(".//o:body//d:page", ns)
    k = len(_deck(kind, index).pages)
    print(kind, "K", k, "LibreOffice pages", len(pages), "gone", len(gone))
    assert len(pages) == k >= 2
    text_p = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}p"
    shown: list[Counter[str]] = []
    for n, page in enumerate(pages, start=1):
        notes = page.find("p:notes", ns)
        said = [] if notes is None else ["".join(el.itertext()) for el in notes.iter(text_p)]
        assert not any("left off" in s for s in said) and not set(said) & set(lay.left_off), n
        if notes is not None:
            page.remove(notes)
        # each paragraph LibreOffice shows on the slide, whole (a label's line is one paragraph)
        lines = Counter(" ".join("".join(el.itertext()).split()) for el in page.iter(text_p))
        assert not any("left off" in line for line in lines), n
        shown.append(lines)
    # every row the old slide left off: each line of its label a WHOLE paragraph of the page
    # of the deck that draws it (never a word inside another row's label)
    where = [
        (k, p) for k, pg in enumerate(_deck(kind, index).pages) for p in pg.items if p.name in gone
    ]
    assert Counter(p.name for _k, p in where) >= gone  # a namesake the old slide drew: its too
    for k, p in where:
        for line in p.lines or [p.label]:
            assert shown[k][" ".join(line.split())] >= 1, (k + 1, p.name, line)
    later = sorted(p.name for k, p in where if k >= 1)
    print(kind, "rows the old slide left off, on a later page:", len(later))
    assert later, "no row the old slide left off is on a later page"


def test_the_subjects_of_this_module_are_what_it_says() -> None:
    _st, lay, _e = _built("compare", _subject("compare", "dense"))
    assert len(lay.title_lines) == 2 and len(lay.items) >= 80
    _st, lay, _e = _built("compare", _subject("compare", "long-lanes"))
    assert lay.lane_col_x1 > 108 and max(len(ln.lines) for ln in lay.lanes) >= 3
    for kind in ("compare", "timeline"):
        _st, lay, _e = _built(kind, _subject(kind, "wrapped"))
        assert max(len(p.lines) for p in lay.items) == 2
        _st, lay, _e = _built(kind, _subject(kind, "operator"))
        assert len(lay.items) in (6, 7) and replace(lay, items=[]).title == lay.title


# ── THE SCHEDULE PAIR: three slides, every painter, per slide (LODESTAR 2.5, stage D2e) ───────
# A pair of schedules built through LODESTAR's own forms — the session an operator's clicks make:
# 120 tasks in ONE swimlane and a target task (Unique ID 999, "Ship") that every one of them
# drives, Finish-to-Start. March 2026's working days are the bars' dates; task i starts on
# working day ``i % 10`` and runs five more. The builder (``cc._task``) writes an actual start
# and 50 % complete on EVERY task, the project's summary and the target included, and no Stop.
# On that: every 7th task is set to 40 % and stopped at the end of its third working day (a Stop
# is stored); every 11th that is not also a 7th is set complete (100 %); every other task — 94 of
# them — and the target keep the builder's 50 % with NO Stop. CURRENT slips every 3rd task a
# working day. Phase and Area are shown beside each task; Owner is NOT (it holds the sentinel in
# every task). The target is set, driving slack and its change are shown.
#
# BY HAND, from that description alone (never from the layout):
# * stopped (40 % and a Stop): the multiples of 7 in 1..120 are 7 x 1 .. 7 x 17 = 119, so 17
#   tasks — each has a finished part that ends inside its bar (stopped after 3 of 6 or 7 working
#   days): a span AND its mark;
# * complete: the multiples of 11 in 1..120 are 11 x 1 .. 11 x 10 = 110, ten, less 77 (= 7 x 11,
#   stopped): 9 tasks — the whole bar is the finished part: a span and NO mark;
# * in progress with NO Stop: the other 120 - 17 - 9 = 94 tasks and the target, at 50 % — the
#   file stores no Stop, so nothing says where "done" ends and NOTHING is drawn (LAW 2: no span, no
#   mark, never percent x length); they count 0 in the totals below. The summary is at 50 % too:
#   no summary is ever shaded, and it is not drawn;
# * so 17 + 9 = 26 finished parts and 17 marks, on the deck's slides taken together;
# * a driving-slack run on every drawn task of a pair whose target is set: 120 tasks, and the
#   target itself when it is drawn — 121; 120 when the target is not flagged (it is not drawn).
PAIR_TASKS = 120
PAIR_TARGET, PAIR_TARGET_NAME = 999, "Ship"
PAIR_FILES = ("March.xml", "April.xml")
PAIR_CLOCK = dt.date(2026, 9, 1)
#: The value of the column nobody selects (Text4, "Owner") on EVERY task of the pair (LAW 1).
PAIR_SENTINEL = "S1<b>&\"'"
PAIR_SPANS, PAIR_MARKS = 17 + 9, 17
PAIR_RUNS = {True: PAIR_TASKS + 1, False: PAIR_TASKS}
#: THE DECK'S ANSWER at 7c0fed12 — RECORDED, not worked by hand (NUMBERS, stage E): the pair needs
#: three slides, and each holds ``(items, driving-slack runs, finished parts, marks)``. With the
#: target not flagged the last slide draws one item fewer (the target's own row).
PAIR_PAGES = {
    True: [(41, 41, 8, 5), (41, 41, 9, 6), (39, 39, 9, 6)],
    False: [(41, 41, 8, 5), (41, 41, 9, 6), (38, 38, 9, 6)],
}
#: What LODESTAR's export routes hand their renderer for this pair (typed here; the tests hold
#: the routes to it): the marking of a session that is not marked unclassified, the program's
#: name, and the source line — the day is the server's clock.
PAIR_MARKING = "Controlled Unclassified Information • CUI"
PAIR_PRODUCT = "LODESTAR"
PAIR_SOURCE = {
    True: (
        "Prior: March.xml · Current: April.xml · 121 rows · moves in calendar days · "
        "generated 2026-09-01 by LODESTAR"
    ),
    False: (
        "Prior: March.xml · Current: April.xml · 120 rows · moves in calendar days · "
        "generated 2026-09-01 by LODESTAR"
    ),
}
#: March 2026's working days (the 2nd is a Monday; the 7th, 8th, 14th, 15th, 21st and 22nd are
#: the weekends in between).
_WORKDAYS = (2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27)
_PAIR_SITES = ("render_onepager_compare_deck_pptx", "render_onepager_compare_deck_pdf")


def pair_xml(*, slipped: bool, flagged: bool = True) -> bytes:
    """One schedule of the pair as MS Project XML (``slipped``: CURRENT; ``flagged``: whether
    the target task carries the include flag, so whether it is drawn)."""
    tasks = [cc._task(0, cc.TITLE, (cc.MON[0], "2026-03-30T17:00:00"), "Program")]
    for i in range(1, PAIR_TASKS + 1):
        first = i % 10
        last = first + 5 + (1 if slipped and i % 3 == 0 else 0)
        task = cc._task(
            i,
            f"Task {i:03d}",
            (
                f"2026-03-{_WORKDAYS[first]:02d}T08:00:00",
                f"2026-03-{_WORKDAYS[last]:02d}T17:00:00",
            ),
            "Engineering",
        )
        if i % 7 == 0:
            stop = f"<Stop>2026-03-{_WORKDAYS[first + 2]:02d}T17:00:00</Stop>"
            task = task.replace("</Finish>", f"</Finish>{stop}", 1)
            task = task.replace("<PercentComplete>50", "<PercentComplete>40", 1)
        elif i % 11 == 0:
            task = task.replace("<PercentComplete>50", "<PercentComplete>100", 1)
        tasks.append(task)
    tasks.append(
        cc._task(
            PAIR_TARGET,
            PAIR_TARGET_NAME,
            ("2026-03-30T08:00:00", "2026-03-30T17:00:00"),
            "Engineering",
            *[cc._link(i) for i in range(1, PAIR_TASKS + 1)],
            flagged=flagged,
        )
    )
    # the column nobody selects holds the sentinel on every task (escaped: this is XML)
    owner = cc._ext(cc.TEXT4, html.escape(PAIR_SENTINEL, quote=False))
    body = "".join(tasks)
    assert body.count(cc._ext(cc.TEXT4, "Kept")) == len(tasks)
    body = body.replace(cc._ext(cc.TEXT4, "Kept"), owner)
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
        f"<Tasks>{body}</Tasks></Project>"
    ).encode()


@contextlib.contextmanager
def pair_served(
    *, flagged: bool = True, files: tuple[str, str] = PAIR_FILES, clock: dt.date = PAIR_CLOCK
) -> Iterator[cc.Live]:
    """LODESTAR serving THE PAIR, loaded and set up through its own plain forms, exactly as a
    browser with scripting off would: the two files dropped on PRIOR and CURRENT, each card's
    fields chosen, Phase and Area added to CURRENT, the target typed, the two driving-slack
    switches turned on. A module-level function with no fixture behind it: another test module
    (the studio's page file; stage Pe) imports it and serves the pair to a browser."""
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, clock)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        live = cc.Live(srv, st, thread)
        cc._drop(live, files[0], pair_xml(slipped=False, flagged=flagged), "prior")
        cc._drop(live, files[1], pair_xml(slipped=True, flagged=flagged), "current")
        cc._choose(live, "prior")
        cc._choose(live, "current")
        for key in (cc.PHASE, cc.AREA):
            live.press("/onepager-compare/mapping", {"slot": "current", "add": key})
        live.press("/onepager-compare/target", {"target": str(PAIR_TARGET)})
        live.press("/onepager-compare/slack", {"show": "on"})
        live.press("/onepager-compare/slack", {"change": "on"})
        yield live
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def page_facts(page: dict[str, Any]) -> tuple[int, int, int, int]:
    """``(items, driving-slack runs, finished parts, marks)`` of ONE page's layout JSON, read off
    its items alone: a run is an item's ``slack`` words, a finished part an item that has a
    ``progress_x``, and its mark is drawn when that point lies before the bar's end."""
    items = page["items"]
    spans = [it for it in items if it.get("progress_x") is not None]
    marks = [it for it in spans if it["progress_x"] < it["x1"]]
    return len(items), sum(1 for it in items if it.get("slack")), len(spans), len(marks)


@dataclass(frozen=True)
class Pair:
    """THE PAIR as the program hands it on: the deck the export actions' own seam lays out, its
    pages as JSON, the two exports AS THE SERVER'S ROUTES WRITE THEM, what those routes handed
    their renderers (``(call site, source, marking, product)``), and the slack state."""

    flagged: bool
    deck: Any
    pages: tuple[dict[str, Any], ...]
    pptx: bytes
    pdf: bytes
    handed: tuple[tuple[str, str, str, str], ...]
    slack: tuple[int | None, bool, bool]


@cache
def pair(flagged: bool = True) -> Pair:
    """THE PAIR, served once per variant and exported through LODESTAR's own routes (each
    renderer is wrapped where the export action looks it up, still called, and put back)."""
    seen: list[tuple[str, str, str, str]] = []
    real = {site: getattr(actions, site) for site in _PAIR_SITES}

    def spy(site: str) -> Any:
        def render(*args: Any, **kwargs: Any) -> bytes:
            seen.append((site, kwargs["source"], kwargs["marking"], kwargs["product"]))
            return bytes(real[site](*args, **kwargs))

        return render

    with pair_served(flagged=flagged) as live:
        for site in _PAIR_SITES:
            setattr(actions, site, spy(site))
        try:
            exports = [cc._export(live, fmt, "onepager-compare") for fmt in ("pptx", "pdf")]
        finally:
            for site in _PAIR_SITES:
                setattr(actions, site, real[site])
        deck = page_compare.onepager_compare_deck(live.state, PAIR_CLOCK, PAIR_CLOCK)
        assert deck is not None
        slack = cc._slack(live)
    pages = tuple(json.loads(json.dumps(oc.compare_layout_json(p))) for p in deck.pages)
    return Pair(flagged, deck, pages, exports[0], exports[1], tuple(seen), slack)


_VARIANTS = pytest.mark.parametrize("flagged", [True, False], ids=["target-drawn", "target-not"])


@_VARIANTS
def test_the_pair_is_what_this_module_says(flagged: bool) -> None:
    """THE PAIR's own facts, before any painter is judged against it. K is 3 and the three
    slides hold the RECORDED counts (the deck's answer at 7c0fed12: a deck that split 40 / 41 /
    40, or needed four slides, is red here); the totals are the ones worked BY HAND above —
    26 finished parts, 17 marks, 121 driving-slack runs (120 with the target not drawn); every
    task is on exactly ONE slide; the routes hand their renderers the typed marking, name and
    source line; and the runs say what the switches ask for (the change, and the target)."""
    got = pair(flagged)
    facts = [page_facts(p) for p in got.pages]
    print("flagged", flagged, "K", len(got.pages), "per page", facts, "slack", got.slack)
    assert facts == PAIR_PAGES[flagged]
    items, runs, spans, marks = (sum(f[i] for f in facts) for i in range(4))
    assert (spans, marks) == (PAIR_SPANS, PAIR_MARKS) == (26, 17)
    assert runs == items == PAIR_RUNS[flagged] == (121 if flagged else 120)
    names = Counter(it["name"] for p in got.pages for it in p["items"])
    wanted = Counter(f"Task {i:03d}" for i in range(1, PAIR_TASKS + 1))
    if flagged:
        wanted[PAIR_TARGET_NAME] += 1
    assert names == wanted  # each once: on ONE slide, and nothing else drawn
    assert got.slack == (PAIR_TARGET, True, True)
    assert got.handed == tuple(
        (site, PAIR_SOURCE[flagged], PAIR_MARKING, PAIR_PRODUCT) for site in _PAIR_SITES
    )
    # the runs are the switches' own words: the value, PRIOR's and the change — and the target's
    said = [it["slack"] for p in got.pages for it in p["items"]]
    assert all(
        re.fullmatch(r"DS \d+\.\d\d d \((was \d+\.\d\d d, [+\u2212]\d+\.\d\d d|target)\)", s)
        for s in said
    )
    assert sum(s.endswith("(target)") for s in said) == (1 if flagged else 0)
    # no label carries a chosen field (LODESTAR 2.7, build 2, item 10: added fields go to the
    # Excel export only). LEAD NOTE (anti-weakening, ADR-0564): this asserted each label carried
    # `` · Phase (Text2) Phase <uid> · Area (Text3) North`` after its name (2.5 / 2.6); INVERTED
    # by item 10 — the deck's K and every per-slide count above did not move (measured on the
    # 2.7 tree: the slack run, not the fields, sets this pair's size)
    for p in got.pages:
        for it in p["items"]:
            shown = it["label"] + " ".join(it.get("lines") or ())
            assert "Phase (Text2)" not in shown and "Area (Text3)" not in shown, it
            if it["name"] != PAIR_TARGET_NAME:
                assert f"Phase {int(it['name'][5:])}" not in shown, it
    # the slack key says which task the runs are measured to: its name only when it is drawn
    keys = [e["label"] for p in got.pages for e in p["legend"] if e["kind"] == "slack"]
    assert len(keys) == 3 and len(set(keys)) == 1, keys
    assert (PAIR_TARGET_NAME in keys[0]) == flagged and ("Unique ID 999" in keys[0]) != flagged


# ── with no instrument: the exports' own names, per slide ─────────────────────────────────────


def _pptx_named(data: bytes) -> list[tuple[int, int, int]]:
    """Per slide of the PowerPoint: ``(driving-slack runs, finished parts, marks)`` read from
    the SHAPES — a label's text that holds a run, the shapes named ``Done part: …`` and
    ``Done mark: …`` (a complete item's CHECK is ``Done: …``: another name, not counted)."""
    out = []
    for slide in dx._slides(data):
        shapes = dx._shapes(slide)
        runs = sum(1 for name, _d, text in shapes if name.startswith("Label: ") and " DS " in text)
        spans = sum(1 for name, _d, _t in shapes if name.startswith("Done part: "))
        marks = sum(1 for name, _d, _t in shapes if name.startswith("Done mark: "))
        out.append((runs, spans, marks))
    return out


def _pdf_named(data: bytes) -> list[tuple[int, int, int]]:
    """Per page of the PDF, the same three counts from its named blocks (``% Label: …`` whose
    text holds a run, ``% Done part: …``, ``% Done mark: …``)."""
    out = []
    for blocks in dx._pdf_pages(data):
        runs = sum(1 for name, text in blocks if name.startswith("Label: ") and " DS " in text)
        spans = sum(1 for name, _t in blocks if name.startswith("Done part: "))
        marks = sum(1 for name, _t in blocks if name.startswith("Done mark: "))
        out.append((runs, spans, marks))
    return out


@_VARIANTS
def test_each_exported_slide_of_the_pair_names_its_runs_finished_parts_and_marks(
    flagged: bool,
) -> None:
    """The PowerPoint and the PDF the server's routes write, with no renderer in between: slide
    k carries page k's driving-slack runs, finished parts and marks, by the shapes' (the
    blocks') own names — so an exporter that drops the marks of the later slides is seen on
    every machine, with or without LibreOffice and poppler."""
    got = pair(flagged)
    want = [facts[1:] for facts in PAIR_PAGES[flagged]]
    assert [page_facts(p)[1:] for p in got.pages] == want
    wrong = [
        f"{leg}, slide {k}: (runs, finished parts, marks) {named} is not {page}"
        for leg, read in (("pptx", _pptx_named(got.pptx)), ("pdf", _pdf_named(got.pdf)))
        for k, (named, page) in enumerate(zip(read, want, strict=True), start=1)
        if named != page
    ]
    assert wrong == []


# ── with no instrument: the record restored from each export (the fifth painter) ──────────────


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
@_VARIANTS
def test_the_restored_pair_draws_each_slide_as_it_was(flagged: bool, kind: str) -> None:
    """The record the export carries, put back by the one restore door: the restored session
    lays out the SAME three slides — each page's JSON equal to the live page's, so its runs,
    finished parts and marks with it (counted here against the recorded pages, not only against
    each other) — and holds the same target and switches."""
    got = pair(flagged)
    back = LodestarState()
    restored = actions.restore_export(
        back,
        "compare",
        f"deck.{kind}",
        got.pptx if kind == "pptx" else got.pdf,
        max_bytes=dx.CAP,
        schedule_sentences=ls.schedule_sentences,
    )
    assert not isinstance(restored, str), restored
    assert "Rebuilt from the deck's shapes" not in restored.message, restored.message
    deck = page_compare.onepager_compare_deck(back, PAIR_CLOCK, PAIR_CLOCK)
    assert deck is not None
    again = [json.loads(json.dumps(oc.compare_layout_json(p))) for p in deck.pages]
    print(kind, "flagged", flagged, "restored per page", [page_facts(p) for p in again])
    assert [page_facts(p) for p in again] == PAIR_PAGES[flagged]
    assert [p == live for p, live in zip(again, got.pages, strict=True)] == [True, True, True]
    states = {
        (d.slack.target, d.slack.show_slack, d.slack.show_change)
        for d in (back.onepager_prior, back.onepager_current)
        if d is not None and d.slack is not None
    }
    assert states == {(PAIR_TARGET, True, True)}


# ── with no instrument: LAW 1 on what the pair's exports carry ────────────────────────────────


def _sentinel_forms() -> tuple[str, ...]:
    """The sentinel as any writer could have written it: raw, escaped for XML text, escaped for
    an attribute — and its first five characters either way (a cut value is a leak too)."""
    return (
        PAIR_SENTINEL,
        html.escape(PAIR_SENTINEL, quote=False),
        html.escape(PAIR_SENTINEL),
        PAIR_SENTINEL[:5],
        html.escape(PAIR_SENTINEL[:5]),
    )


@pytest.mark.parametrize("kind", ["pptx", "pdf"])
def test_law_1_the_pairs_exports_carry_no_unselected_value_and_no_undrawn_targets_name(
    kind: str,
) -> None:
    """LAW 1 on the bytes of each export (every zip member and PDF stream inflated; UTF-8,
    UTF-16 and hex): the value of the column NOBODY selected — on every task of the pair — is in
    none of them, in any form; and with the target NOT flagged its name is in none either. The
    search has teeth: a SELECTED column's value is found in both exports, and so is the target's
    name once the target is drawn."""
    drawn, undrawn = pair(True), pair(False)
    for got in (drawn, undrawn):
        data = got.pptx if kind == "pptx" else got.pdf
        assert cc._leaks(data, *_sentinel_forms()) == [], got.flagged
        # the witness: a chosen field's value (Phase, of task 17) IS in the export
        assert cc._leaks(data, "Phase 17") == ["Phase 17"], got.flagged
    name = PAIR_TARGET_NAME
    assert cc._leaks(undrawn.pptx if kind == "pptx" else undrawn.pdf, name) == []
    assert cc._leaks(drawn.pptx if kind == "pptx" else drawn.pdf, name) == [name]  # the witness


# ── with no instrument: Polaris² takes no schedule, so its two painters are not judged ────────


def test_polaris_takes_no_schedule_so_its_painters_are_not_judged() -> None:
    """The five painters of a schedule are LODESTAR's screen and print, the two exports and the
    record restore — NOT Polaris²'s two pages (A177's R-22): Polaris² has no door a schedule can
    come in by. Its TWO upload routes are given the pair's MS Project XML three times (the list,
    PRIOR, CURRENT), as a browser's form posts it: each answers 303, the page then says the file
    is no workbook, and nothing is loaded. Were one of them to take a schedule, Polaris²'s
    painters would have to draw the finished parts and the driving-slack runs — and be judged."""
    st = SessionState()
    client = TestClient(create_app(st))
    data = pair_xml(slipped=False)
    posts = (
        ("/onepager/upload", {}, "/onepager"),
        ("/onepager-compare/upload", {"slot": "prior"}, "/onepager-compare"),
        ("/onepager-compare/upload", {"slot": "current"}, "/onepager-compare"),
    )
    for route, fields, page in posts:
        got = client.post(
            route,
            data=fields,
            files={"file": (PAIR_FILES[0], data, "text/xml")},
            follow_redirects=False,
        )
        assert got.status_code == 303 and got.headers["location"] == page, (route, fields)
        said = client.get(page).text
        assert "not a valid .xlsx file (bad zip)" in said, (route, fields)
        assert "Task 001" not in said, (route, fields)
    assert (st.onepager, st.onepager_prior, st.onepager_current) == (None, None, None)


# ── LOCAL-ONLY: each slide of the pair as LibreOffice renders it and as poppler reads it ──────
# These two need LibreOffice and poppler. CI's ``test`` and ``floor`` jobs install neither (the
# ``browser`` job installs LibreOffice only for the interop file), so there they SKIP by the
# missing instrument's name; on a machine that has both they run. What they add to the checks
# above is the renderer's own word: every text of each slide WHERE the page puts it.


def _pair_furniture_problems(
    furniture: list[oracle.Box], lay: Any, marking: str, source: str
) -> list[str]:
    """What is wrong with the words no model text claimed on one page of the pair — judged with
    the marking and the source line the ROUTE wrote (``_furniture_problems`` holds this module's
    own constants, which are not the server's): the marking twice, ONE read-me line, and the
    rest EXACTLY the source line (on one line or two) — nothing else, and nothing off the page."""
    texts = [b.text for b in furniture]
    problems = []
    if texts.count(marking) != 2:
        problems.append(f"the marking is on the page {texts.count(marking)} time(s), not 2")
    rest = [t for t in texts if t != marking]
    read_me = [t for t in rest if t.startswith("Solid = current")]
    if len(read_me) != 1:
        problems.append(f"{len(read_me)} read-me line(s): {read_me}")
    said = " ".join(t for t in rest if t not in read_me)
    if said != source:
        problems.append(f"not the source line alone: {said!r}")
    for b in furniture:
        if b.y0 < -0.05 or b.y1 > float(lay.h) + 0.05:
            problems.append(f"furniture off the page: {b.text!r}")
    return problems


def _pair_page_problems(
    got: Pair, k: int, words: list[painters.Word], face: painters.Face, *, lift: float | None
) -> list[str]:
    """What one page of a render of THE PAIR gets wrong against page ``k`` of the deck: a text
    the instrument did not find, or found away from its place; furniture that is not the
    route's; a page-space fault; a label not read; a driving-slack run too many or too few."""
    page = got.deck.pages[k - 1]
    painted, furniture = _read(page, words, face)
    problems = list(painted.problems)
    if len(painted.placed) != len(oracle.text_boxes(page)):
        problems.append(f"{len(painted.placed)} of {len(oracle.text_boxes(page))} texts found")
    if lift is None:
        problems += painters.misplaced(painted, page, drop=painters.PDF_DROP, em=0.004)
        level, floor = painted, furniture
    else:
        problems += painters.misplaced(painted, page, drop=lift)
        level, floor = painters.lifted(painted, furniture, lift)
    source = PAIR_SOURCE[got.flagged]
    problems += _pair_furniture_problems(floor, page, PAIR_MARKING, source)
    problems += [str(f) for f in oracle.judge(level.scene, furniture=floor)[0]]
    read = _labels_read(page, painted)
    if read != Counter(p.name for p in page.items):
        problems.append(f"labels read: {sum(read.values())} of {len(page.items)}")
    # a run is "DS <days> d …": the page's runs, and ONE more "DS" — the slack key's own symbol
    runs = sum(1 for w in words if w.text == "DS")
    if runs != PAIR_PAGES[got.flagged][k - 1][1] + 1:
        problems.append(f"{runs} 'DS' words, not {PAIR_PAGES[got.flagged][k - 1][1]} runs + 1")
    return problems


@_VARIANTS
def test_the_pdf_as_poppler_reads_it_agrees_with_each_slide_of_the_pair(
    tmp_path: Path, flagged: bool
) -> None:
    """LOCAL-ONLY (poppler). The PDF the server's route writes, page by page as poppler reads
    it: three pages; on each, every text of that slide where the page puts it, the route's own
    marking and source line and nothing else beside them, no page-space fault, every label
    read, and the slide's driving-slack runs — each named by its page."""
    exe = painters.tool("pdftotext")
    got = pair(flagged)
    path = tmp_path / "pair.pdf"
    path.write_bytes(got.pdf)
    assert _poppler_pages(exe, path) == len(got.deck.pages) == 3
    wrong = [
        f"pdf, page {k}: {problem}"
        for k in (1, 2, 3)
        for problem in _pair_page_problems(
            got, k, painters.pdf_words(exe, path, k), painters.HELVETICA, lift=None
        )
    ]
    assert wrong == []


@_VARIANTS
def test_the_deck_as_libreoffice_renders_it_agrees_with_each_slide_of_the_pair(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, flagged: bool
) -> None:
    """LOCAL-ONLY (LibreOffice and poppler). The PowerPoint the server's route writes, rendered
    by LibreOffice: three slides, each judged as the PDF's pages are (a date run's place held to
    LibreOffice's own measured drift, as everywhere in this module) — each named by its slide."""
    got = pair(flagged)
    first = _deck_words(tmp_path, got.pptx)
    rendered = tmp_path / "lo" / "slide.pdf"
    exe = painters.tool("pdftotext")
    assert _poppler_pages(exe, rendered) == len(got.deck.pages) == 3
    monkeypatch.setattr(oracle, "DATE_TOL", LO_DATE_TOL)
    wrong = [
        f"libreoffice, slide {k}: {problem}"
        for k in (1, 2, 3)
        for problem in _pair_page_problems(
            got,
            k,
            first if k == 1 else painters.pdf_words(exe, rendered, k),
            painters.CARLITO,
            lift=painters.CARLITO_DROP,
        )
    ]
    assert wrong == []


def test_mutation_a_page_of_the_pair_judged_as_another_slide_or_without_its_key_is_named(
    tmp_path: Path,
) -> None:
    """MUTATION (LOCAL-ONLY, poppler): the per-slide judge of the two tests above has teeth.
    Page 2 of the PDF read as slide 1 is named (its texts are another slide's); so is slide 1
    with the slack key's own "DS" taken off the page, and with a second one set beside it —
    the instrument claims exactly ONE in the key's cell (``page_space_painters.pdf_scene``)."""
    exe = painters.tool("pdftotext")
    got = pair(True)
    path = tmp_path / "pair.pdf"
    path.write_bytes(got.pdf)
    words = painters.pdf_words(exe, path, 1)
    assert _pair_page_problems(got, 1, words, painters.HELVETICA, lift=None) == []  # the control
    other = _pair_page_problems(
        got, 1, painters.pdf_words(exe, path, 2), painters.HELVETICA, lift=None
    )
    assert any(p.startswith("in the model, not found in the PDF: label:") for p in other), other
    (key,) = [e for e in got.deck.pages[0].legend if e.kind == "slack"]
    glyph = [w for w in words if w.text == "DS" and key.x - 1 <= w.x0 and w.x1 <= key.x + 11]
    assert len(glyph) == 1, glyph
    bare = _pair_page_problems(
        got, 1, [w for w in words if w is not glyph[0]], painters.HELVETICA, lift=None
    )
    assert "the driving-slack key's cell holds 0 'DS', not 1" in bare, bare
    twice = _pair_page_problems(got, 1, [*words, glyph[0]], painters.HELVETICA, lift=None)
    assert "the driving-slack key's cell holds 2 'DS', not 1" in twice, twice
