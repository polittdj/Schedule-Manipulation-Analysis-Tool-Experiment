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
"""

from __future__ import annotations

import datetime as dt
import json
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest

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
