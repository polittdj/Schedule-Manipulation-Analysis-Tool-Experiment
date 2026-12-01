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

Rows left off a slide are read back the same two ways: poppler reads them off the PDF's page
after the slide, LibreOffice off the deck's notes page.

Poppler and LibreOffice are instruments this module cannot do without: when one is absent the
test SKIPS and names it (the convention of ``test_pdf_export.py`` and
``test_pptx_libreoffice_interop.py``). Each check has a mutation twin that breaks the exporter
in memory and watches the same measurement name the break.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from reports import page_space_painters as painters
from reports import page_space_population as pop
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


# ── the PDF, read by poppler ──────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("subject", list(SUBJECTS))
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_the_pdf_as_poppler_reads_it_keeps_the_page(
    tmp_path: Path, kind: str, subject: str
) -> None:
    exe = painters.tool("pdftotext")
    index = _subject(kind, subject)
    _st, lay, expect = _built(kind, index)
    path = tmp_path / "slide.pdf"
    path.write_bytes(_export(kind, index, "pdf"))
    words = painters.pdf_words(exe, path)
    painted, furniture = _read(lay, words, painters.HELVETICA)
    assert len(painted.placed) == len(oracle.text_boxes(lay)) >= 20
    assert _report(painted, furniture, lay, expect) == []
    # the words were found WHERE the layout puts them — on its baselines, at its sizes (the
    # title and the subtitle at the exports' own scale) — not merely somewhere on the page
    assert painters.misplaced(painted, lay, drop=painters.PDF_DROP, em=0.004) == []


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
    tmp_path: Path, kind: str, subject: str
) -> None:
    index = _subject(kind, subject)
    _st, lay, expect = _built(kind, index)
    words = _deck_words(tmp_path, _export(kind, index, "pptx"))
    painted, furniture = _read(lay, words, painters.CARLITO)
    assert len(painted.placed) == len(oracle.text_boxes(lay)) >= 20
    assert painted.problems == []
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
    assert _report(level, floor, lay, expect) == []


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
#: letters under the bar itself: the product's own template pair ("Uncrewed Lander Campaign",
#: rows 67 pt apart) and a Timeline list of eight (rows 57 pt apart).
UNDER = {"compare": 0, "timeline": 31}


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


@pytest.mark.parametrize("what", ["pdf", "pptx"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_a_label_on_rows_of_its_own_is_rendered_just_under_its_shape(
    tmp_path: Path, kind: str, what: str
) -> None:
    """ADR-0545, the lead's finding of 2026-12-01: both exporters read the layout's ``label_y``
    (neither was changed) — the label's letters begin 6 to 10 pt under the bar's foot: the 3-pt
    gap, the width of a 14-pt label's halo (2.94), and the 1 to 2 pt between the top of the em
    box and the top of a capital (LibreOffice sets Carlito 0.7 pt lower still). One row pitch
    under, as the layout had it, they began 45 pt and more under it (the twin below)."""
    _st, lay, _expect = _built(kind, UNDER[kind])
    air = _air_as_rendered(tmp_path, kind, what, lay, _export(kind, UNDER[kind], what))
    assert 5.5 <= air <= 10.5, air


@pytest.mark.parametrize("what", ["pdf", "pptx"])
@pytest.mark.parametrize("kind", ["compare", "timeline"])
def test_mutation_a_label_left_a_row_pitch_under_is_named_by_the_pixels(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, kind: str, what: str
) -> None:
    """MUTATION: the layout as it was — the label one row PITCH under its shape. The same
    measurement of the same export finds most of a row of empty page between them."""
    from schedule_forensics.reports import onepager as op
    from schedule_forensics.reports import onepager_compare as oc

    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    monkeypatch.setattr(oc, "label_drop", lambda row_h, _ink, _pt: row_h)
    case = _case(kind, UNDER[kind])
    st = pop.session(case)
    layout = (
        page_compare.onepager_compare_layout if kind == "compare" else page_timeline.onepager_layout
    )
    lay = layout(st, case.today)
    got = _EXPORTS[(kind, what)](st, case.today, MARKING, GENERATOR)
    air = _air_as_rendered(tmp_path, kind, what, lay, bytes(got.content))
    assert air > 35 and air == pytest.approx(lay.row_h - lay.bar_h / 2 - 5.0, abs=2.5), air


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


def _long_footer_report(tmp_path: Path) -> list[str]:
    _st, lay, expect = _built("compare", _subject("compare", "operator"))
    data = pp.render_onepager_compare_pptx(lay, marking=MARKING, source=_LONG_SOURCE)
    painted, furniture = _read(lay, _deck_words(tmp_path, data), painters.CARLITO)
    level, floor = painters.lifted(painted, furniture, painters.CARLITO_DROP)
    return _report(level, floor, lay, expect)


def test_a_long_source_line_is_rendered_beside_the_read_me(tmp_path: Path) -> None:
    assert _long_footer_report(tmp_path) == []


def test_mutation_a_source_line_in_its_old_box_is_found_on_the_read_me(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MUTATION: the footer as it was — the whole source line at 5.5 pt in a fixed box. The
    render puts it across the read-me: the two lines' words interleave on one row of the page,
    so no clean read-me line and no clean source line is left to find — named."""
    monkeypatch.setattr(pp, "fit_footer", lambda source, read_me, width: ([source], 5.5, 500.0))
    said = _long_footer_report(tmp_path)
    assert any("read-me line(s)" in line or "unaccounted words" in line for line in said), said


# ── rows left off, read back by both instruments ──────────────────────────────────────────────


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_poppler_reads_the_rows_left_off_on_the_page_after_the_slide(
    tmp_path: Path, kind: str
) -> None:
    exe = painters.tool("pdftotext")
    index = LEFT_OFF[kind]
    _st, lay, _expect = _built(kind, index)
    assert len(lay.left_off) >= 5
    path = tmp_path / "slide.pdf"
    path.write_bytes(_export(kind, index, "pdf"))
    first = " ".join(w.text for w in painters.pdf_words(exe, path, 1))
    second = painters.pdf_words(exe, path, 2)
    text = " ".join(w.text for w in sorted(second, key=lambda w: (round(w.y0, 1), w.x0)))
    for n, row in enumerate(lay.left_off, start=1):
        assert f"{n}. {' '.join(row.split())}" in text, row
    assert "Rows left off the slide" in text and text.count(MARKING) == 2
    assert f"{len(lay.left_off)} rows left off" in first  # ... and the slide's subtitle counts them
    assert all(w.x0 >= 0 and w.x1 <= 960 and w.y0 >= 0 and w.y1 <= 540 for w in second)


@pytest.mark.parametrize("kind", ["timeline", "compare"])
def test_libreoffice_reads_the_rows_left_off_in_the_decks_notes(tmp_path: Path, kind: str) -> None:
    import subprocess

    soffice = painters.tool("soffice")
    index = LEFT_OFF[kind]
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
    assert len(pages) == 1
    notes = pages[0].find("p:notes", ns)
    assert notes is not None
    text_p = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}p"
    said = ["".join(el.itertext()) for el in notes.iter(text_p)]
    assert [s for s in said if s] == pp.left_off_text(lay) and said[1:] != []
    assert [s for s in said if s][1:] == list(lay.left_off)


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
