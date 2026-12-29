"""Invariant P1 (ADR-0545, D6): nothing flows off the page, nothing overlaps — on EVERY slide.

The operator's fourth ask of 2026-11-30. A seeded population of 324 Timeline lists and 324
Compare pairs (``page_space_population.py`` — the product's own six-row template pair, long and
one-word swimlane names, all-capitals, dense lists, many swimlanes, edge clusters, full-span
bars, renames, long file names) goes through the real intake and the page's own layout, and
every slide is judged by the INDEPENDENT oracle (``page_space_oracle.py``), which reads only the
fields a layout emits and sizes every string from the committed advance tables.

RED ON PURPOSE when it was written (2026-11-30, on main's tree at f9b2a466): 314 of the 324
Timeline slides and 321 of the 324 Compare slides carried a fault — the counts per class are in
the stage's handover note and in ADR-0545. Nothing here is marked xfail: the layout stage turns
it green, class by class, and each class is its own test so the progress has names.

A check that has never failed has proven nothing, and ten of the fault classes are (correctly)
absent from the pristine population — so the second half of this module builds ONE slide by
hand that the oracle passes, breaks it one way at a time, and requires each break to be named:
an off-slide box, two crossing labels, an ellipsised swimlane line, a band below the legend, and
every other class the oracle knows.
"""

from __future__ import annotations

import ast
import copy
import dataclasses
import gzip
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from reports import page_space_oracle as oracle
from reports import page_space_population as pop
from reports.page_space_oracle import Expect, Fault, advisories, by_kind, faults, segmentation
from reports.test_onepager_schedule_tables import LEFT_OUT, OWNER, UNSELECTED
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import layout_json
from schedule_forensics.reports.onepager_compare import compare_layout_json

SLIDES = ("timeline", "compare")
_N = {"timeline": pop.N_TIMELINE, "compare": pop.N_COMPARE}

# ── the population itself ─────────────────────────────────────────────────────────────────────


def test_the_population_is_the_one_the_contract_asks_for() -> None:
    timeline, compare = pop.timeline_cases(), pop.compare_cases()
    assert len(timeline) >= 300 and len(compare) >= 300
    assert len({c.ident for c in (*timeline, *compare)}) == len(timeline) + len(compare)
    # the operator's own six rows, three swimlanes — as a list and as the example pair
    lanes = ["Flight Manifests", "Dallas", "Crew Life"]
    for cases in (timeline, compare):
        template = [c for c in cases if "template" in c.traits]
        assert len(template) >= 10, "one template case per profile round, at varied data dates"
        assert all(len(c.rows) == 6 for c in template)
        assert all(list(dict.fromkeys(r[1] for r in c.rows)) == lanes for c in template)
        assert len({c.today for c in template}) >= 10
    assert all(len(c.prior) == 6 for c in compare if "template" in c.traits)
    # the named hard cases are really in it
    assert len(pop.LANE_90) == 90 and [len(w) for w in pop.WORD_40] == [40, 40]
    assert all(" " not in w for w in pop.WORD_40)
    for cases in (timeline, compare):
        names = {r[1] for c in cases for r in c.rows}
        assert pop.LANE_90 in names and set(pop.WORD_40) <= names
        assert sum(1 for n in names if n.isupper() and len(n) > 12) >= 100  # all-capitals
        assert sum(1 for n in names if len(n) >= 60) >= 100
        assert sum(1 for n in names if " " not in n and len(n) >= 18) >= 30  # one long word
        assert max(len(c.rows) for c in cases) >= 150 and min(len(c.rows) for c in cases) <= 3
        assert max(len({r[1] for r in c.rows}) for c in cases) >= 40  # past 40 swimlanes
        assert sum(1 for c in cases if len(c.files[-1]) >= 60) >= 40  # long file names
        assert max(len(r[2]) for c in cases for r in c.rows) >= 100  # long task names
        edge = [c for c in cases if "edge" in c.traits]
        full = [c for c in cases if "full-span" in c.traits]
        assert len(edge) >= 40 and len(full) >= 40
        for c in full[:10]:
            t0, t1 = min(r[3] for r in c.rows), max(r[4] for r in c.rows)
            assert any(r[3] == t0 and r[4] == t1 for r in c.rows), c.ident
        assert sum(1 for c in cases if c.risks) >= 20 and sum(1 for c in cases if c.links) >= 20
    renamed = moved = reordered = 0
    for c in compare:
        prior = {r[0]: r for r in c.prior}
        renamed += sum(1 for r in c.rows if r[0] in prior and prior[r[0]][2] != r[2])
        moved += sum(1 for r in c.rows if r[0] in prior and prior[r[0]][1] != r[1])
        shared = [r[0] for r in c.prior if r[0] in {x[0] for x in c.rows}]
        reordered += shared != [r[0] for r in c.rows if r[0] in prior]
    assert renamed >= 1000 and moved >= 300 and reordered >= 100, (renamed, moved, reordered)


def test_the_population_is_a_pure_function_of_its_seed() -> None:
    pop.timeline_cases.cache_clear()
    pop.compare_cases.cache_clear()
    first = (pop.timeline_cases(), pop.compare_cases())
    pop.timeline_cases.cache_clear()
    pop.compare_cases.cache_clear()
    assert (pop.timeline_cases(), pop.compare_cases()) == first
    # two pinned cases: a change to the generator moves every verdict below, so it is deliberate
    assert first[0][1].ident == "timeline-001-typical+long-files"
    assert first[0][1].rows[0][:2] == ("106", "Integration Guidance the Subsystem")
    assert first[0][1].rows[0][2] == "Static Mechanism the Communications PDR"
    assert first[1][2].ident == "compare-002-long-lanes+full-span+renames"
    assert first[1][2].rows[0][1] == pop.LANE_90


# ── P1: the whole population, judged ──────────────────────────────────────────────────────────


@pytest.fixture(scope="module")
def found() -> dict[str, list[tuple[str, Fault]]]:
    """Every fault of every slide of the population: ``{slide: [(case, fault), ...]}``."""
    out: dict[str, list[tuple[str, Fault]]] = {}
    for slide, cases in zip(SLIDES, (pop.timeline_cases(), pop.compare_cases()), strict=True):
        hits = []
        for case in cases:
            layout, expect = pop.build(case)
            hits += [(case.ident, f) for f in faults(layout, expect=expect)]
        out[slide] = hits
    return out


def _report(hits: list[tuple[str, Fault]], total: int) -> str:
    slides = sorted({ident for ident, _f in hits})
    kinds = by_kind(f for _i, f in hits)
    lines = [f"{len(hits)} fault(s) on {len(slides)} of {total} slides: {kinds}"]
    seen: Counter[str] = Counter()
    for ident, fault in hits:
        seen[fault.kind] += 1
        if seen[fault.kind] <= 3:
            lines.append(f"  {ident}: {fault}")
    return "\n".join(lines)


@pytest.mark.parametrize("kind", oracle.FAULT_KINDS)
@pytest.mark.parametrize("slide", SLIDES)
def test_no_slide_of_the_population_has_this_fault(
    found: dict[str, list[tuple[str, Fault]]], slide: str, kind: str
) -> None:
    hits = [(ident, f) for ident, f in found[slide] if f.kind == kind]
    assert not hits, _report(hits, _N[slide])


@pytest.mark.parametrize("slide", SLIDES)
def test_every_slide_of_the_population_keeps_the_page(
    found: dict[str, list[tuple[str, Fault]]], slide: str
) -> None:
    """The invariant in one line: ZERO faults, of any class, on any slide."""
    assert not found[slide], _report(found[slide], _N[slide])


def test_every_fault_the_oracle_can_raise_is_a_class_this_module_asserts(
    found: dict[str, list[tuple[str, Fault]]],
) -> None:
    raised = {f.kind for hits in found.values() for _i, f in hits}
    assert raised <= set(oracle.FAULT_KINDS), raised - set(oracle.FAULT_KINDS)
    assert not set(oracle.FAULT_KINDS) & set(oracle.ADVISORY_KINDS)


def test_the_oracle_shares_no_code_with_the_layout_it_judges() -> None:
    """Independence, structurally: the oracle imports the advance tables and nothing else of the
    product — no layout, no painter, no width model of theirs."""
    tree = ast.parse(Path(oracle.__file__).read_text(encoding="utf-8"))
    product = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith(
            "schedule_forensics"
        ):
            product |= {f"{node.module}.{alias.name}" for alias in node.names}
        elif isinstance(node, ast.Import):
            product |= {a.name for a in node.names if a.name.startswith("schedule_forensics")}
    assert product == {"schedule_forensics.reports.onepager_metrics"}
    # LODESTAR 2.10: the one module of rules it imports is held to the same (its own test is
    # ``test_timescale_oracle.test_the_second_calendar_shares_no_code_with_the_rows_it_judges``)
    helpers = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "reports"
        for alias in node.names
    }
    assert helpers == {"timescale_oracle"}


def test_the_oracle_reads_a_layout_and_its_json_alike() -> None:
    """The browser receives ``asdict(layout)``; the verdict must not depend on the carrier."""
    for case in (pop.timeline_cases()[0], pop.compare_cases()[0], pop.compare_cases()[5]):
        layout, expect = pop.build(case)
        as_json = dataclasses.asdict(layout)
        assert faults(as_json, expect=expect) == faults(layout, expect=expect), case.ident
        assert advisories(as_json) == advisories(layout), case.ident


# ── one slide built by hand, and every way to break it ────────────────────────────────────────


def _item(**over: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "name": "",
        "lane": 0,
        "row": 0,
        "milestone": False,
        "x0": None,
        "x1": None,
        "ghost_milestone": None,
        "ghost_x0": None,
        "ghost_x1": None,
        "arrow_x0": None,
        "arrow_x1": None,
        "arrow_y": 0.0,
        "y": 0.0,
        "label": "",
        "delta": "",
        "badge": "",
        "label_x": 0.0,
        "label_anchor": "start",
        "label_w": 400.0,
        "badge_x": 0.0,
        "badge_w": 0.0,
        "inside": False,
        "done": False,
        "done_x": None,
        "done_r": 5.5,
        "ms": 0.0,
        "ghost_ms": 0.0,
        "kind": "item",
        "prob": "",
        "impact": "",
    }
    return {**base, **over}


def clean() -> dict[str, Any]:
    """A Compare slide laid out by hand, in the JSON the browser receives: two swimlanes, a bar
    with its label to the right, a milestone, a slipped bar with its ghost, connector, delta and
    check, a removed milestone with its tag — and nothing touching anything."""
    return {
        "w": 960.0,
        "h": 540.0,
        "title": "Program review",
        "subtitle": "Prior a.xlsx \u2192 current b.xlsx \u00b7 prepared 2026-11-30",
        "title_y": 24.0,
        "sub_y": 35.0,
        "x0": 112.0,
        "x1": 821.0,
        "year_y0": 48.0,
        "year_y1": 60.0,
        "mon_y1": 72.0,
        "lanes_y0": 75.0,
        "lanes_y1": 495.0,
        "lane_col_x0": 14.0,
        "lane_col_x1": 108.0,
        "summary_x0": 826.0,
        "summary_x1": 944.0,
        "row_h": 60.0,
        "bar_h": 24.0,
        "ms": 20.0,
        "label_pt": 10.0,
        "month_pt": 6.5,
        "arrow_head": 1.8,
        "lanes": [
            {
                "name": "Flight Manifests",
                "lines": ["Flight", "Manifests"],
                "name_pt": 10.0,
                "index": 0,
                "y0": 75.0,
                "y1": 280.0,
            },
            {
                "name": "Crew Life",
                "lines": ["Crew Life"],
                "name_pt": 10.0,
                "index": 1,
                "y0": 282.0,
                "y1": 495.0,
            },
        ],
        "items": [
            _item(
                name="Boots 1",
                x0=200.0,
                x1=400.0,
                y=130.0,
                label="Boots 1 (6/1/27 \u2013 6/27/27)",
                label_x=404.0,
            ),
            _item(
                name="CDR",
                milestone=True,
                x0=600.0,
                x1=600.0,
                y=220.0,
                ms=20.0,
                label="CDR (9/25/27)",
                label_x=614.0,
            ),
            _item(
                name="MET Testing",
                lane=1,
                x0=200.0,
                x1=380.0,
                ghost_milestone=False,
                ghost_x0=200.0,
                ghost_x1=300.0,
                arrow_x0=300.0,
                arrow_x1=380.0,
                arrow_y=312.0,
                y=330.0,
                label="MET Testing (12/1/26 \u2013 4/30/27)",
                label_x=398.0,
                done=True,
                done_x=389.0,
            ),
            _item(
                name="Crew Readiness Review",
                lane=1,
                row=1,
                milestone=None,
                ghost_milestone=True,
                ghost_x0=300.0,
                ghost_ms=20.0,
                y=430.0,
                label="Crew Readiness Review (2/1/27)",
                label_x=314.0,
                badge="REMOVED",
                badge_x=470.0,
                badge_w=50.0,
            ),
        ],
        "summaries": [
            {"lane": 0, "x0": 826.0, "x1": 944.0, "y0": 75.0, "y1": 280.0, "pt": 6.0}
            | {"lines": ["unchanged 2 \u00b7 no slip"]},
            {"lane": 1, "x0": 826.0, "x1": 944.0, "y0": 282.0, "y1": 495.0, "pt": 6.0}
            | {"lines": ["slipped 1 \u00b7 removed 1", "MET Testing: finish +30 cal d"]},
        ],
        "months": [
            {"x": 112.0, "label": "Jan", "label_x": 140.0},
            {"x": 170.0, "label": "Feb", "label_x": 198.0},
        ],
        "years": [{"x0": 112.0, "x1": 821.0, "label": "2027", "shade": 0}],
        "today_iso": "2026-11-30",
        "today_x": 700.0,
        "today_label": "DATA DATE 11/30/26",
        "today_label_x": 703.0,
        "today_label_y": 500.5,
        "today_label_anchor": "start",
        "legend": [
            {"kind": "activity", "label": "Current (solid)", "x": 108.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Flight Manifests", "x": 190.0, "y": 513.0, "w": 80.0},
            {"kind": "lane", "label": "Crew Life", "x": 272.0, "y": 513.0, "w": 60.0},
        ],
        "legend_y0": 504.0,
        "legend_pt": 6.5,
        "links": [],
    }


EXPECT = Expect(
    lanes=("Flight Manifests", "Crew Life"),
    items=(
        ("Flight Manifests", "Boots 1"),
        ("Flight Manifests", "CDR"),
        ("Crew Life", "MET Testing"),
        ("Crew Life", "Crew Readiness Review"),
    ),
    title="Program review",
)


def kinds(layout: dict[str, Any], **kw: Any) -> set[str]:
    return {f.kind for f in faults(layout, **kw)}


def test_the_hand_built_slide_is_clean_so_every_break_below_is_the_break() -> None:
    assert faults(clean(), expect=EXPECT) == []
    assert advisories(clean()) == []
    # and it is not clean by being empty: 8 shapes of the items, 3 legend symbols, 21 texts —
    # and (RE-DERIVED 2026-12-01, ADR-0545, V2's F3 / F5: the oracle now models them) the
    # data-date marker's triangle and the legend's rule
    sc = oracle.scene(clean())
    assert Counter(g.kind for g in sc.glyphs) == {
        "bar": 2,
        "diamond": 1,
        "ghost": 2,
        "connector": 2,
        "check": 1,
        "legend": 3,
        "marker": 1,
        "rule": 1,
    }
    assert Counter(t.role for t in sc.texts) == {
        "title": 1,
        "subtitle": 1,
        "year": 1,
        "month": 2,
        "summary-head": 1,
        "lane-name": 3,
        "summary": 3,
        "label": 4,
        "badge": 1,
        "caption": 1,
        "legend": 3,
    }


def test_a_text_box_is_its_advance_wide_and_one_em_tall_about_its_baseline() -> None:
    """The INK box, not a browser's 1.25 to 1.45 em line box: 0.8 em above the baseline, 0.2
    below — which is why the two lines of "Flight Manifests", pitched 1.2 em, do not collide."""
    boxes = {(t.role, t.n): t for t in oracle.text_boxes(clean())}
    label = boxes[("label", 1)]  # "CDR (9/25/27)" at 10 pt, centred on y = 220
    assert (label.y0, label.y1) == pytest.approx((220 + 3.5 - 8.0, 220 + 3.5 + 2.0))
    # C 621 D 671 R 640, space 236, ( 335, 9 600, / 383, 2 600, 5 600, / 383, 2 600, 7 600, ) 335
    assert label.x1 - label.x0 == pytest.approx(6604 * 0.010)
    first, second = boxes[("lane-name", 0)], boxes[("lane-name", 1)]
    assert second.y0 - first.y1 == pytest.approx(0.2 * 10.0)  # pitch 1.2 em, box 1 em
    assert second.y1 - first.y0 == pytest.approx(2.2 * 10.0)
    # a label and its delta are ONE run: the name's face, then the mono face
    slipped = clean()
    slipped["items"][2]["delta"] = "+30 cal d"
    wide = {(t.role, t.n): t for t in oracle.text_boxes(slipped)}[("label", 2)]
    plain = boxes[("label", 2)]
    assert (wide.x1 - wide.x0) - (plain.x1 - plain.x0) == pytest.approx(10 * 6.0)


def test_mutation_an_off_slide_box_is_named() -> None:
    lay = clean()
    lay["title"] = "Program review " * 12  # 180 characters at 15 pt
    assert kinds(lay) == {"off_slide"}
    lay = clean()
    lay["items"][1]["label_x"] = 900.0  # a label that starts 60 pt from the slide's right edge
    assert "off_slide" in kinds(lay)
    lay = clean()
    lay["legend"][2]["y"] = 541.0
    assert kinds(lay) == {"off_slide", "shape_off_slide"}  # the entry's text, and its symbol


def test_mutation_two_crossing_labels_are_named() -> None:
    lay = clean()
    lay["items"][1].update(y=131.0, x0=500.0, x1=500.0, label_x=514.0)  # onto Boots 1's label
    found = faults(lay)
    # RE-DERIVED (ADR-0545, review of 2026-12-01): the diamond that lands ON Boots 1's label is
    # also nearer that label than Boots 1's own bar — the rule added that day names it too
    assert {f.kind for f in found} == {"text_on_text", "label_on_glyph", "label_not_by_own_shape"}
    (cross,) = [f for f in found if f.kind == "text_on_text"]
    assert "Boots 1" in cross.detail and "CDR (9/25/27)" in cross.detail
    # a label on its own tag is text on text too
    lay = clean()
    lay["items"][3]["badge_x"] = 440.0
    assert kinds(lay) == {"text_on_text"}
    # and abutting is not crossing: the second label may start where the first ends
    lay = clean()
    end = next(t for t in oracle.text_boxes(lay) if t.role == "label" and t.n == 0).x1
    lay["items"][1].update(y=130.0, x0=None, x1=None, label_x=end)
    assert "text_on_text" not in kinds(lay)


def test_mutation_an_ellipsised_swimlane_line_is_named() -> None:
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight", "Manif\u2026"]
    assert kinds(lay) == {"lane_name_cut", "ellipsis"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight"]  # a dropped line, no mark at all
    assert kinds(lay) == {"lane_name_cut"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight", "Mani-", "fests"]  # a hyphen nobody typed
    assert kinds(lay) == {"lane_name_cut"}
    lay = clean()
    lay["lanes"][0]["lines"] = ["Manifests", "Flight"]  # every word, out of order
    assert kinds(lay) == {"lane_name_cut"}


def test_mutation_a_band_below_the_legend_is_named() -> None:
    lay = clean()
    lay["lanes"][1]["y1"] = 512.0
    assert kinds(lay) == {"band_below_legend"}
    lay = clean()
    lay["summaries"][1]["y1"] = 512.0
    assert kinds(lay) == {"band_below_legend"}


def test_mutation_a_label_on_a_foreign_shape_is_named_and_its_own_bar_is_not() -> None:
    lay = clean()
    lay["items"][1].update(y=130.0, x0=None, x1=None, label_x=250.0)  # on Boots 1's bar
    assert kinds(lay) == {"label_on_glyph"}
    # a label INSIDE its own bar is the design, not an overlap
    lay = clean()
    lay["items"][0].update(label="Boots 1 (6/27/27)", label_x=204.0, inside=True)
    assert faults(lay) == [] and advisories(lay) == []
    # ... unless it is wider than the bar: reported, and a fault as soon as it reaches a neighbour
    lay["items"][0]["label"] = "Boots 1, the long form of its name (6/1/27 \u2013 6/27/27)"
    assert faults(lay) == [] and by_kind(advisories(lay)) == {"inside_overflow": 1}
    # an outside label on its own ghost is reported, never silently accepted
    lay = clean()
    lay["items"][2]["label_x"] = 250.0
    assert "label_on_own_glyph" in by_kind(advisories(lay))


def test_a_diamonds_empty_corner_is_not_its_ink_and_its_tip_is() -> None:
    lay = clean()
    # CDR's diamond: centre (600, 220), half-diagonal 10. A label ending 3 pt inside the box's
    # corner, 7.5 pt above the centre line, is 0.5 pt clear of the rhombus ...
    lay["items"][0].update(y=205.0, x0=None, x1=None, label_x=593.0, label_anchor="end")
    assert faults(lay) == []
    # ... and one that reaches the vertical through the tip is on it
    lay["items"][0]["label_x"] = 601.0
    assert kinds(lay) == {"label_on_glyph"}


def test_mutation_a_shape_off_the_slide_or_out_of_its_band_is_named() -> None:
    lay = clean()
    lay["items"][0]["x1"] = 985.0
    assert "shape_off_slide" in kinds(lay)
    lay = clean()
    lay["items"][1]["y"] = 276.0  # the diamond's lower half is in the next swimlane's band
    assert kinds(lay) == {"shape_outside_band"}


def test_mutation_a_swimlane_line_past_its_cell_or_a_block_past_its_band_is_named() -> None:
    lay = clean()
    lay["lanes"][0].update(
        name="Flight Manifests Integration", lines=["Flight Manifests", "Integration"]
    )
    lay["legend"][1]["label"] = "Flight Manifests Integration"
    lay["legend"][1]["w"], lay["legend"][2]["x"] = 110.0, 302.0
    assert faults(lay) == []  # 16 characters at 10 pt: 74.1 pt in an 86-pt cell
    lay["lanes"][0]["name_pt"] = 12.0  # the same line at 12 pt is 88.9 pt
    assert kinds(lay) == {"lane_line_outside_gutter"}
    lay = clean()
    lay["lanes"][0].update(y0=75.0, y1=96.0)  # two 10-pt lines need 22 pt
    lay["items"][0]["y"], lay["items"][1]["y"] = 85.0, 85.0
    lay["summaries"][0]["y1"] = 96.0
    assert "lane_block_outside_band" in kinds(lay)


def test_mutation_a_word_broken_although_it_fits_is_named_and_a_word_too_long_may_break() -> None:
    lay = clean()
    lay["lanes"][0]["lines"] = ["Flight Mani", "fests"]
    assert kinds(lay) == {"lane_name_broken_word"}
    assert segmentation("Flight Manifests", ["Flight Mani", "fests"]) == (True, ["Manifests"])
    assert segmentation("Flight  Manifests", ["Flight", "Manifests"]) == (True, [])
    assert segmentation("Flight Manifests", ["Flight", "Manifest"])[0] is False
    assert segmentation("Flight Manifests", ["Flight", "", "Manifests"])[0] is False
    # a single word no line can hold MUST break, and no mark is added (D5, rule 5)
    word = "Electrohydrodynamicmagnetoplasmatronics"
    lay = clean()
    lay["lanes"][0].update(name=word, lines=[word[:13], word[13:26], word[26:]])
    lay["legend"][1]["label"] = word
    lay["legend"][1]["w"], lay["legend"][2]["x"] = 150.0, 342.0
    assert faults(lay) == []
    lay["lanes"][0]["lines"] = [word[:13], word[13:26], word[26:] + "\u2026"]
    assert {"lane_name_cut", "ellipsis"} <= kinds(lay)


def test_mutation_overlapping_bands_and_a_legend_above_its_rule_are_named() -> None:
    lay = clean()
    lay["lanes"][1]["y0"] = 270.0
    assert kinds(lay) == {"bands_overlap"}
    lay = clean()
    lay["legend"][2]["y"] = 508.0  # its text box now starts above the rule at 504
    assert kinds(lay) == {"legend_above_rule"}


def test_mutation_a_cut_legend_chip_label_or_summary_line_is_named() -> None:
    lay = clean()
    lay["legend"][1]["label"] = "Flight Manif"
    assert kinds(lay) == {"legend_lane_cut"}
    lay = clean()
    lay["items"][3]["label"] = "Crew Readiness (2/1/27)"
    assert kinds(lay) == {"label_cut"}
    lay = clean()
    lay["summaries"][1]["lines"][1] = "worst slip: MET Tes\u2026"
    assert kinds(lay) == {"ellipsis"}
    lay = clean()
    lay["items"][0]["label"] = "Boots 1... (6/27/27)"
    assert kinds(lay) == {"ellipsis"}
    # an ellipsis the OPERATOR typed is their data, not a cut
    lay = clean()
    lay["items"][0].update(name="Boots 1\u2026", label="Boots 1\u2026 (6/27/27)")
    assert faults(lay) == []


def test_mutation_a_wrapped_label_must_spell_its_label() -> None:
    lay = clean()
    # RE-DERIVED (ADR-0545, review of 2026-12-01): the wrapped label used to be set BESIDE its
    # ghost (from x 314, about the row's centre line) — where no layout puts one, and where the
    # rule added that day names it. It now stands where a layout sets it: under its shape.
    lay["items"][3].update(
        lines=["Crew Readiness", "Review (2/1/27)"], badge="", label_x=290.0, label_y=452.0
    )
    assert faults(lay) == []
    boxes = [t for t in oracle.text_boxes(lay) if t.owner == "item:3"]
    assert [t.text for t in boxes] == ["Crew Readiness", "Review (2/1/27)"]
    assert boxes[1].y0 - boxes[0].y0 == pytest.approx(12.0)  # 1.2 em at 10 pt
    lay["items"][3]["lines"] = ["Crew Readiness", "(2/1/27)"]
    assert kinds(lay) == {"label_cut"}


#: Where a hand-built label on a row of its own is centred under the CDR's row (y 220).
#: RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding): these slides set it at y 250 — 13.5 pt
#: of empty slide under the row's ink, itself the fault ``label_far_under_shape`` now names. At
#: 242 its ink begins at 237.5, 5.5 pt under the tallest shape a row of this slide holds (the
#: 24-pt bars: 220 + 12 = 232) — within the 4 pt of air and the 10-pt label's 2.1-pt halo.
OWN_ROW_Y = 242.0


def _slipped_cdr(lay: dict[str, Any], ghost_x: float, **label: Any) -> dict[str, Any]:
    """``clean()`` with its CDR slipped: the solid diamond stays at x 600, its ghost stands at
    ``ghost_x`` and the move's connector runs between them, 15 pt above the row's centre."""
    lay["items"][1].update(
        ghost_milestone=True,
        ghost_x0=ghost_x,
        ghost_x1=ghost_x,
        ghost_ms=20.0,
        arrow_x0=ghost_x,
        arrow_x1=600.0,
        arrow_y=205.0,
        **label,
    )
    return lay


def test_mutation_a_label_beside_its_prior_ghost_is_named() -> None:
    """Review of 2026-12-01 (the operator's six rows, "Boots 2"): every box apart, and the label
    — which states the CURRENT date — standing 3 pt from the ghost, the solid diamond beyond it."""
    lay = _slipped_cdr(clean(), 540.0)  # the label still right of the solid diamond: its own
    assert faults(lay) == [] and advisories(lay) == []
    lay = _slipped_cdr(clean(), 540.0, label_x=527.0, label_anchor="end")  # left of the ghost
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:1"
    assert "3.0 pt from its own PRIOR ghost" in found.detail and "CDR (9/25/27)" in found.detail
    assert "63.0 pt from its own shape" in found.detail
    # BETWEEN the two, beside the solid diamond, is the label's own side again
    lay = _slipped_cdr(clean(), 400.0, label_x=587.0, label_anchor="end")
    assert faults(lay) == [] and advisories(lay) == []
    # ... and equally near both is not "nearer the ghost": the solid shape is drawn over it
    lay = _slipped_cdr(clean(), 600.0)
    assert faults(lay) == []
    # a row with NO current shape has only its ghost: clean()'s REMOVED milestone stands by it
    removed = clean()["items"][3]
    assert removed["x0"] is None and removed["ghost_x0"] == 300.0 and removed["label_x"] == 314.0
    # a pulled-in bar: the ghost's tail runs on past the solid bar, and the check and the label
    # stand after the tail. The check is part of the label's run — it does not make the ghost's
    # side the label's own
    lay = clean()
    end = lay["items"][2]["x1"]
    lay["items"][2].update(ghost_x1=end + 40.0, arrow_x0=end + 40.0, arrow_x1=end)
    lay["items"][2].update(done_x=end + 49.0, label_x=end + 58.0)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:2"
    assert "3.5 pt from its own PRIOR ghost" in found.detail
    assert "43.5 pt from its own shape" in found.detail
    lay["items"][2].update(done=False, done_x=None, label_x=end + 43.0)  # and without a check
    (found,) = faults(lay)
    assert "3.0 pt from its own PRIOR ghost" in found.detail and "43.0 pt from its" in found.detail


def test_mutation_a_label_nearer_another_items_shape_than_its_own_is_named() -> None:
    lay = clean()
    end = next(t for t in oracle.text_boxes(lay) if (t.role, t.n) == ("label", 0)).x1
    # the CDR's diamond 2 pt after Boots 1's label, which stands 4 pt after Boots 1's own bar
    lay["items"][1].update(y=130.0, x0=end + 12.0, x1=end + 12.0, label_x=end + 26.0)
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:0"
    assert "2.0 pt from the diamond of item:1" in found.detail
    assert "4.0 pt from its own shape" in found.detail
    lay["items"][1].update(x0=end + 14.5, x1=end + 14.5)  # 4.5 pt: its own bar is the nearer
    assert faults(lay) == []
    # the label and its tag are one run: the tag between the text and the shape is not a gap
    lay = clean()
    box = {(t.role, t.n): t for t in oracle.text_boxes(lay)}[("label", 3)]
    lay["items"][3].update(label_anchor="end", label_x=287.0, badge_x=235.0)  # text, tag, ghost
    assert faults(lay) == []
    assert box.x1 - box.x0 > 100  # (the text alone would stand 54 pt from its ghost)


def test_mutation_a_label_on_rows_of_its_own_under_its_ghost_is_named() -> None:
    """Review of 2026-12-01 ("Short one"): the label on a row of its own, set under the PRIOR
    ghost — 540 pt from the solid diamond it names."""
    own = {"lines": ["CDR (9/25/27)"], "label_y": OWN_ROW_Y}
    lay = _slipped_cdr(clean(), 400.0, label_x=590.0, **own)  # under the solid diamond
    assert faults(lay) == [] and advisories(lay) == []
    lay = _slipped_cdr(clean(), 400.0, label_x=390.0, **own)  # under the ghost
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and found.where == "item:1"
    assert "it stands under its PRIOR ghost" in found.detail and "134.0 pt from its" in found.detail
    lay = _slipped_cdr(clean(), 400.0, label_x=470.0, **own)  # under neither
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and "PRIOR ghost" not in found.detail
    # a label wider than the two are apart stands under both: under its own shape is enough
    wide = "CDR, the critical design review of the whole vehicle (9/25/27)"
    lay = _slipped_cdr(clean(), 400.0, label_x=380.0, label_y=OWN_ROW_Y, lines=[wide], label=wide)
    assert faults(lay) == []
    # START-anchored and set in a wider face by the PDF: held to the chart's right edge it ends
    # short of that edge in this face. "Under" is judged to where the WIDEST face ends it.
    caps = "CDR CRITICAL DESIGN REVIEW OF THE WHOLE VEHICLE (9/25/27)"
    plex = oracle.om.text_width(caps, 10.0, oracle.om.SANS_400)
    helv = oracle.om.text_width(caps, 10.0, oracle.om.HELVETICA)
    assert helv - plex > 5.0, "an all-capitals label is wider in Helvetica"
    start = 590.0 - (plex + helv) / 2  # Plex ends short of the diamond's tip, Helvetica past it
    lay = _slipped_cdr(clean(), 300.0, label_x=start, label_y=OWN_ROW_Y, lines=[caps], label=caps)
    lay["items"][1]["name"] = "CDR"
    assert faults(lay) == []
    lay["items"][1]["label_x"] = start - (helv - plex)  # short of it in every face
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]


def test_mutation_under_a_date_window_the_connectors_end_stands_for_the_shape() -> None:
    """A row whose current side lies beyond a date window's edge is drawn as its ghost and a
    connector to that edge. The label states where the item now IS: by the connector's end."""

    def out_of_window(**label: Any) -> dict[str, Any]:
        lay = _slipped_cdr(clean(), 540.0, **label)  # the ghost at 540, the connector to x 821
        lay["items"][1].update(x0=None, x1=None, milestone=None, arrow_x1=821.0)
        return lay

    lay = out_of_window(label_x=818.0, label_anchor="end")  # ends 3 pt short of the edge
    assert faults(lay) == [] and advisories(lay) == []
    lay = out_of_window(label_x=527.0, label_anchor="end")  # left of the ghost it left
    (found,) = faults(lay)
    assert found.kind == "label_not_by_own_shape" and "its own PRIOR ghost" in found.detail
    lay = out_of_window(label_x=553.0)  # right of the ghost, 200 pt from the edge
    assert [f.kind for f in faults(lay)] == ["label_not_by_own_shape"]
    # on a row of its own: under the connector's last em, not under the ghost
    own = {"lines": ["CDR (9/25/27)"], "label_y": OWN_ROW_Y}
    assert faults(out_of_window(label_x=754.0, **own)) == []  # its box ends 820, 1 pt inside
    (found,) = faults(out_of_window(label_x=530.0, **own))
    assert "from its connector end" in found.detail and "under its PRIOR ghost" in found.detail
    # a REMOVED row has no connector: its ghost IS its shape (clean()'s fourth item, unchanged)
    lay = out_of_window(label_x=818.0, label_anchor="end")
    assert lay["items"][3]["arrow_x0"] is None and lay["items"][3]["x0"] is None


def test_mutation_a_shape_at_the_height_of_anothers_label_row_is_named() -> None:
    """Review of 2026-12-01: a label's own rows hold no shape of another item — a label 80 pt
    from a foreign diamond on ITS row intersects nothing and still reads as that diamond's."""
    own = {"lines": ["CDR (9/25/27)"], "label_x": 590.0, "label_y": OWN_ROW_Y}
    lay = clean()
    lay["items"][1].update(**own)
    assert faults(lay) == []
    lay["items"][0].update(y=250.0)  # Boots 1's bar now stands on the CDR label's row, x 200..400
    (found,) = faults(lay)
    assert found.kind == "label_row_shared" and found.where == "item:1"
    assert "at the height of the bar of item:0" in found.detail
    lay["items"][0].update(y=236.0)  # half on that row: its lower edge is inside the line's box
    assert [f.kind for f in faults(lay)] == ["label_row_shared"]
    # RE-DERIVED 2026-12-01 with OWN_ROW_Y (the bar at y 232 ended 244, under a line at 245.5)
    lay["items"][0].update(y=225.0)  # the bar ends 237, the line's ink starts 237.5
    assert faults(lay) == []
    # a second line has its row too; the shape's OWN row may hold other items' shapes
    lay = clean()
    lay["items"][1].update(lines=["CDR", "(9/25/27)"], label_x=590.0, label_y=240.0)
    assert faults(lay) == []
    lay["items"][0].update(y=252.0)  # at the SECOND line's height (ink 247.5..257.5)
    assert [f.kind for f in faults(lay)] == ["label_row_shared"]
    lay = clean()
    lay["items"][1].update(**own)
    lay["items"][0].update(y=220.0)  # beside the CDR's diamond, on the SHAPE's row: allowed
    assert faults(lay) == []


def test_mutation_a_label_on_rows_of_its_own_far_under_its_shape_is_named() -> None:
    """Lead's finding of 2026-12-01: the rows fill the slide, so a label set one row PITCH under
    its shape stood 70 pt under its diamond on a list of six rows (138.8 pt in the population) —
    every box apart, under the right shape, and nobody's. It BEGINS just under its shape's row."""
    own = {"lines": ["CDR (9/25/27)"], "label_x": 590.0}
    lay = clean()
    # the row's ink is the tallest shape a row of the SLIDE holds — its 24-pt bars — not the
    # label's own 20-pt diamond: a label line clears every shape of the row above it
    assert oracle.scene(lay).row_ink == 12.0 and lay["items"][1]["ms"] == 20.0
    lay["items"][1].update(**own, label_y=OWN_ROW_Y)  # ink from 237.5: 5.5 pt under y 232
    assert faults(lay) == [] and advisories(lay) == []
    # one row pitch under its diamond (this slide's rows are 60 pt apart): where each one stood
    lay["items"][1].update(label_y=220.0 + lay["row_h"])
    (found,) = faults(lay)
    assert found.kind == "label_far_under_shape" and found.where == "item:1"
    assert "'CDR (9/25/27)'" in found.detail
    assert "begins 43.5 pt under the ink of its shape's row (which ends y 232.0)" in found.detail
    assert "at most 6.1 pt of empty slide" in found.detail
    # the bound: 4 pt of air and the label's own halo (0.21 em of a 10-pt label), to the tenth
    lay["items"][1].update(label_y=232.0 + 6.1 + 4.5)
    assert faults(lay) == []
    lay["items"][1].update(label_y=232.0 + 6.2 + 4.5)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a WRAPPED label is held by its first line; the lines after it follow at their pitch
    lay["items"][1].update(lines=["CDR", "(9/25/27)"], label_y=OWN_ROW_Y)
    assert faults(lay) == []
    lay["items"][1].update(label_y=260.0)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a shape DRAWN taller than the slide's sizes is the row's ink too: under a 34-pt diamond
    # the same label may begin 5 pt lower, and no further
    lay = clean()
    lay["items"][1].update(**{**own, "label_x": 583.0}, ms=34.0, label_y=OWN_ROW_Y + 5.0)
    assert oracle.scene(lay).row_ink == 17.0
    assert faults(lay) == []
    lay["items"][1].update(label_y=OWN_ROW_Y + 6.0)
    assert [f.kind for f in faults(lay)] == ["label_far_under_shape"]
    # a REMOVED row has only its ghost, and the rule is the same under it (its tag stays on the
    # shape's row): clean()'s fourth item, on a row of its own
    lay = clean()
    gone = lay["items"][3]
    gone.update(lines=[gone["label"]], label_x=290.0, label_y=430.0 + 22.0, badge_x=314.0)
    assert faults(lay) == []
    gone.update(label_y=430.0 + 40.0)
    (found,) = faults(lay)
    assert found.kind == "label_far_under_shape" and found.where == "item:3"
    # ... and a label BESIDE its shape is not this rule's business, wherever it stands
    assert not oracle.scene(clean()).wrapped


def test_mutation_a_summary_line_past_its_box_is_named() -> None:
    lay = clean()
    lay["summaries"][1]["lines"][1] = "MET Testing: finish +30 cal d (3/31/27 to 4/30/27)"
    assert kinds(lay) == {"summary_outside_box", "off_slide"}  # 50 x 3.6 = 180 pt from x 828.5
    lay = clean()
    lay["summaries"][0].update(y0=75.0, y1=79.0)
    assert kinds(lay) == {"summary_outside_box"}


def test_mutation_the_data_date_line_on_a_label_is_named_unless_a_gap_is_declared() -> None:
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 520.0, 523.0  # through two labels, 10 pt each
    found = faults(lay)
    assert [f.kind for f in found] == ["today_line_on_label", "today_line_on_label"]
    assert "MET Testing" in found[1].detail and "Boots 1" in found[0].detail
    lay["today_gaps"] = [(125.0, 136.0), (325.0, 336.0)]  # the two labels' boxes, to the tenth
    assert faults(lay) == []
    lay["today_gaps"] = [{"y0": 126.4, "y1": 134.6}, (325.0, 336.0)]
    assert faults(lay) == []  # a tenth of an em short at each end still covers the ink
    lay["today_gaps"] = [(125.0, 136.0), (331.0, 336.0)]  # the second covers half its label
    assert [f.detail for f in faults(lay)] == [found[1].detail]
    # a tag is part of its row's text
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 490.0, 493.0
    assert kinds(lay) == {"today_line_on_label"}


def test_mutation_the_data_date_line_on_a_month_label_follows_the_flag(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lay = clean()
    lay["today_x"], lay["today_label_x"] = 198.0, 201.0  # through "Feb"
    assert kinds(lay) == {"today_line_on_text"}
    lay["today_gaps"] = [(63.0, 70.0)]
    assert faults(lay) == []
    del lay["today_gaps"]
    monkeypatch.setattr(oracle, "TODAY_LINE_ON_HEADER_IS_FAULT", False)
    assert faults(lay) == [] and by_kind(advisories(lay)) == {"today_line_on_header": 1}


def test_mutation_a_row_neither_drawn_nor_named_is_missing() -> None:
    lay = clean()
    del lay["items"][1]  # the CDR is not on the slide
    assert kinds(lay, expect=EXPECT) == {"item_missing"}
    assert faults(lay) == []  # ... which only the operator's list can tell
    lay["left_off"] = ["Flight Manifests \u00b7 CDR (row 3)"]
    assert faults(lay, expect=EXPECT) == []
    lay["left_off"] = [{"name": "CDR", "lane": "Flight Manifests"}]
    assert faults(lay, expect=EXPECT) == []
    # drawn in ANOTHER swimlane is not drawn
    lay = clean()
    lay["items"][1].update(lane=1, y=380.0)
    assert "item_missing" in kinds(lay, expect=EXPECT)


def test_mutation_a_band_or_title_that_is_not_the_operators_is_named() -> None:
    lay = clean()
    lay["lanes"][1].update(name="Crew", lines=["Crew"])  # whole per its own fields; not theirs
    lay["legend"][2]["label"] = "Crew"
    assert faults(lay) == []
    assert kinds(lay, expect=EXPECT) == {"item_missing"}  # its rows are in no swimlane they named
    lay = clean()
    lay["lanes"][1].update(name="CREW LIFE", lines=["CREW LIFE"])
    lay["legend"][2]["label"] = "CREW LIFE"
    assert kinds(lay, expect=EXPECT) == {"lane_not_operators"}
    spelled = dataclasses.replace(EXPECT, lanes=("Flight Manifests", "CREW LIFE", "Crew Life"))
    assert faults(lay, expect=spelled) == []  # a spelling the list carries is the operator's
    lay = clean()
    lay["title"] = "Program rev"
    assert kinds(lay, expect=EXPECT) == {"title_cut"}
    # a title that wraps is whole — and its second line needs the room the subtitle had
    lay.update(title="Program review", title_lines=["Program", "review"], title_pt=9.0)
    assert kinds(lay, expect=EXPECT) == {"text_on_text"}
    lay["sub_y"] = 44.0
    assert faults(lay, expect=EXPECT) == []
    assert [t.pt for t in oracle.text_boxes(lay) if t.role == "title"] == [9.0, 9.0]


def test_logic_links_are_counted_and_reported_never_failed() -> None:
    """Flag F5: shafts, heads and type tags stay exempt (the operator's ruling of 2026-10-01)
    until that ruling is confirmed against the new ask — so the oracle REPORTS them."""
    lay = clean()
    lay["links"] = [
        {
            "pred": "a",
            "succ": "b",
            "kind": "SS",
            "shaft": [[400.0, 130.0], [450.0, 130.0], [450.0, 330.0]],  # along Boots 1's label
            "head": [[452.0, 330.0], [447.8, 327.9], [447.8, 332.1]],  # on MET Testing's label
            "tag": "SS",
            "tag_x": 452.0,
            "tag_y": 133.0,  # on Boots 1's label
            "tag_anchor": "start",
            "tag_pt": 5.0,
        }
    ]
    assert faults(lay) == []
    assert by_kind(advisories(lay)) == {
        "link_shaft_on_text": 2,
        "link_head_on_text": 1,
        "link_tag_on_text": 1,
    }
    lay["links"][0].update(tag_x=250.0, tag_y=131.0)  # the tag on Boots 1's bar
    assert "link_tag_on_glyph" in by_kind(advisories(lay)) and faults(lay) == []
    lay["today_x"], lay["today_label_x"] = 252.0, 255.0  # the data-date line through that tag
    assert "today_line_on_link_tag" in by_kind(advisories(lay)) and faults(lay) == []
    lay["links"][0].update(tag_x=958.0)
    assert "link_tag_off_slide" in by_kind(advisories(lay)) and faults(lay) == []


def test_the_layouts_own_reserves_are_compared_with_the_ink_and_reported() -> None:
    lay = clean()
    lay["items"][0]["label_w"] = 60.0  # the label is 133.6 pt in IBM Plex Sans 400
    assert faults(lay) == []  # a short reserve is not itself an overlap ...
    assert by_kind(advisories(lay)) == {"reserve_short": 1}  # ... but a painter will squeeze it


def test_measured_boxes_replace_the_models_widths_one_text_at_a_time() -> None:
    """The browser hook: ``measured[(role, n)] = (x0, x1)`` — a later stage feeds what Chromium
    painted, and the same rules judge it."""
    lay = clean()
    box = next(t for t in oracle.text_boxes(lay) if (t.role, t.n) == ("label", 3))
    assert faults(lay, measured={("label", 3): (box.x0, box.x1)}) == []
    assert kinds(lay, measured={("label", 3): (box.x0, 480.0)}) == {"text_on_text"}  # onto its tag
    assert kinds(lay, measured={("title", 0): (14.0, 1228.3)}) == {"off_slide"}
    # furniture a painter adds (a deck's source line) is held to the same page
    line = oracle.Box("furniture", 0, "Source: a.xlsx", 14.0, 507.0, 300.0, 514.0, "deck", 5.5, "")
    assert kinds(lay, furniture=[line]) == {"text_on_text", "label_on_glyph"}
    assert faults(copy.deepcopy(clean())) == []  # and none of the above left a mark on the slide


# ── LODESTAR 2.5 (D2b): SCHEDULES through the old seam — the finished part, the slack run ─────
#
# ``page_space_population.schedule_cases()`` is DATA (the bytes of hand-built MSPDI files, and
# the committed SSI pair): each case goes through the product's own reader and the OLD seam
# (``build_layout`` / ``build_compare_layout``), and the oracle judges it with its six progress
# kinds (``PROGRESS_FAULT_KINDS``). Every done part a case expects is worked BY HAND in the
# population (A176's L-15 / L-15a), never read from the code under test.


def _schedule(ident: str) -> tuple[Any, Expect, pop.ScheduleCase]:
    (case,) = [c for c in pop.schedule_cases() if c.ident == ident]
    layout, expect = pop.build_schedule(case)
    return layout, expect, case


def _xml_tasks(data: bytes) -> dict[str, ET.Element]:
    """A hand-built file's tasks by Unique ID, read with the standard library (not the product)."""
    root = ET.fromstring(data)
    ns = root.tag.split("}")[0] + "}"
    return {str(t.findtext(f"{ns}UID")): t for t in root.iter(f"{ns}Task")}


def _strings(obj: Any) -> Iterator[str]:
    """Every string a layout's JSON holds, anywhere in it (``deck_oracle._strings``'s shape): a
    sentinel holding ``"`` and ``'`` is never found in ``json.dumps`` or ``repr`` text, where both
    are escaped — only in the strings themselves."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for value in obj.values():
            yield from _strings(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            yield from _strings(value)


@pytest.mark.parametrize("ident", [c.ident for c in pop.schedule_cases()])
def test_every_schedule_case_is_clean(ident: str) -> None:
    """Every schedule case — Timeline and Compare, windowed or not, shaded, slack runs, extras,
    the committed SSI pair — keeps the page and passes every progress kind; the oracle's verdict
    on the layout's JSON is the same."""
    assert len(pop.schedule_cases()) >= 28
    layout, expect, _case = _schedule(ident)
    assert faults(layout, expect=expect) == []
    assert faults(dataclasses.asdict(layout)) == faults(layout)


@pytest.mark.parametrize("ident", [c.ident for c in pop.schedule_cases()])
def test_every_schedule_case_carries_its_hand_worked_done_parts(ident: str) -> None:
    """Each case's ``parts`` (worked by hand in the population, L-15) is EXACTLY the drawn items'
    ``done_part`` by Unique ID — every drawn item named, its ``None`` too; only the two SSI cases
    leave them unchecked (D2a owns those witnesses). A shaded item states its file's percent,
    clamped to 100 — read here from the file with the standard library."""
    assert len(pop.schedule_cases()) >= 28
    layout, _expect, case = _schedule(ident)
    if not case.parts:
        assert case.current == pop.SSI, f"{ident}: only the SSI cases go unchecked"
        return
    assert {p.uid: p.done_part for p in layout.items} == dict(case.parts)
    tasks = _xml_tasks(case.current)
    for p in layout.items:
        if p.progress_x is not None:
            percent = float(tasks[p.uid].findtext(f"{{{_MSP}}}PercentComplete") or "nan")
            assert p.progress == min(100.0, percent), (ident, p.uid)


_MSP = "http://schemas.microsoft.com/project"


def test_the_ssi_cases_name_every_drawn_summary_the_file_marks() -> None:
    """The two SSI cases' ``summaries`` are exactly the drawn Unique IDs the FILE marks Summary —
    read from the committed file's own ``<Summary>1</Summary>`` with the standard library — so
    ``summary_shaded`` sees every real summary on the slide (17 in progress, 3 at 0 %)."""
    ssi = [c for c in pop.schedule_cases() if c.current == pop.SSI]
    assert len(ssi) == 2
    rel = "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz"
    fixtures = Path(__file__).resolve().parents[1] / "fixtures"
    marked = {
        uid
        for uid, t in _xml_tasks(gzip.decompress((fixtures / rel).read_bytes())).items()
        if (t.findtext(f"{{{_MSP}}}Summary") or "0") == "1"
    }
    for case in ssi:
        layout, _expect, _case = _schedule(case.ident)
        drawn = {p.uid for p in layout.items} & marked
        assert drawn == {uid for uid, _part in case.summaries} and len(drawn) == 20, case.ident


def test_no_schedule_case_carries_an_unselected_value_or_a_left_out_name() -> None:
    """LAW 1: an UNSELECTED field's value (every hand-built task's Owner), the name of a task the
    analyst left out (unflagged — the slack target of one case) and the sentinel ``S1<b>&"'``
    (one task's unselected Owner, ESCAPED in the file and read back whole) are in NO string of
    any case's ``layout_json`` / ``compare_layout_json``."""
    assert len(pop.schedule_cases()) >= 28
    carriers = [c for c in pop.schedule_cases() if pop.ESCAPED_SENTINEL.encode() in c.current]
    assert len(carriers) == 1  # the sentinel is really in one file ...
    read = sr.read_mspdi(carriers[0].current, "plan.xml")
    held = [t for t in read.tasks if sr.display(read, t, OWNER) == pop.SENTINEL]
    assert len(held) == 1  # ... and the reader reads it back whole, in the unselected Owner
    assert any(LEFT_OUT.encode() in c.current for c in pop.schedule_cases())
    for case in pop.schedule_cases():
        layout, _expect, _case = _schedule(case.ident)
        data = layout_json(layout) if case.kind == "timeline" else compare_layout_json(layout)
        words = (UNSELECTED, LEFT_OUT, pop.SENTINEL)
        found = [(word, s) for s in _strings(data) for word in words if word in s]
        assert not found, (case.ident, found)


# ── A177's R-6: a bar with NO date runs — its old label, and (since 2.7) nothing after it ───────
#
# S8's two 2-day bars are floored to 3 pt, so neither has room for its dates at its ends: each
# keeps the old label ``Name (start - finish)``. LODESTAR 2.5 and 2.6 put the selected fields'
# run after that WHOLE label; since 2.7 (build 2, item 10 — the operator: added fields go to the
# Excel export only) the label is the old label ALONE. The 2.6 run is the oracle's own
# (``pop.extras_expectation``, from the case's hand-written ``values``); every label below is
# written out by hand.
#
# LEAD NOTE (anti-weakening, ADR-0564): these 14 ids were "the old label then EXACTLY its extras
# run" (R-6). The rule is re-aimed, not dropped: the oracle's R-6 machinery is unchanged and is
# now handed NO run, so a label must be the old label exactly; the clean test proves the 2.6
# expectation (the run) is REFUSED on a 2.7 layout, and the twins keep every class — the 2.6
# label (old label + its run, red by name on 2.7) replaces "the old label without its run" (now
# the right answer), and the extras before the dates, the dates twice, another item's run and an
# unselected value are each still named.

DASH = chr(0x2013)
S8_LABEL = f"Activity 1 (3/2/26 {DASH} 3/4/26)"
S8_RUN = " · Stage (Text3) S1 · Phase (Text2) P1"
S8_TWINS: dict[str, str] = {
    "extras-before-the-dates": (
        f"Activity 1 · Stage (Text3) S1 · Phase (Text2) P1 (3/2/26 {DASH} 3/4/26)"
    ),
    "the-dates-twice": f"Activity 1 (3/2/26 {DASH} 3/4/26) (3/2/26 {DASH} 3/4/26)",
    "another-items-extras-run": (
        f"Activity 1 (3/2/26 {DASH} 3/4/26) · Stage (Text3) S3-x · Phase (Text2) P3-x"
    ),
    "an-unselected-value-after-the-dates": f"{S8_LABEL} · Owner (Text4) {UNSELECTED}",
    # the 2.5 / 2.6 label: the old label WITH its selected fields' run (item 10 took it off)
    "the-old-label-with-its-extras-run": f"{S8_LABEL}{S8_RUN}",
}


@pytest.mark.parametrize(
    "ident", ["s8-extras-no-date-runs-timeline", "s8-extras-no-date-runs-compare"]
)
def test_a_bar_with_no_date_runs_is_its_old_label_and_nothing_after_it(ident: str) -> None:
    """The case as drawn is clean, its first bar's label exactly the hand-written old label; with
    the 2.6 expectation of extras (each short bar's run after its label) both short bars are
    named — the run the oracle wants is not on the 2.7 slide."""
    layout, expect, case = _schedule(ident)
    data = layout_json(layout) if ident.endswith("timeline") else compare_layout_json(layout)
    assert data["items"][0]["label"] == S8_LABEL and not data["items"][0].get("lines")
    # lead note: page order is Activity 1, 3, 2 since LODESTAR 2.9 (Activity 2 finishes last)
    assert [it["name"] for it in data["items"]] == ["Activity 1", "Activity 3", "Activity 2"]
    assert [bool(it.get("start_label")) for it in data["items"]] == [False, False, True]
    assert expect.extras == () and faults(data, expect=expect) == []
    old = dataclasses.replace(expect, extras=pop.extras_expectation(case, layout))
    assert len(old.extras) == 3
    assert {(f.kind, f.where) for f in faults(data, expect=old)} == {
        ("dates_not_once", "item:0"),
        ("dates_not_once", "item:1"),
    }


@pytest.mark.parametrize("twin", sorted(S8_TWINS))
@pytest.mark.parametrize(
    "ident", ["s8-extras-no-date-runs-timeline", "s8-extras-no-date-runs-compare"]
)
def test_mutation_a_no_run_label_not_its_old_label_alone_is_dates_not_once(
    ident: str, twin: str
) -> None:
    """R-6's twins, re-aimed by item 10: the extras BEFORE the dates, the dates TWICE, ANOTHER
    item's extras run, an UNSELECTED field's value after the dates — and the 2.6 label, the old
    label WITH its selected fields' run — each ``dates_not_once`` on that item, by name."""
    layout, expect, _case = _schedule(ident)
    data = layout_json(layout) if ident.endswith("timeline") else compare_layout_json(layout)
    data["items"][0]["label"] = S8_TWINS[twin]
    found = [f for f in faults(data, expect=expect) if f.kind == "dates_not_once"]
    print(ident, twin, [str(f) for f in found])
    assert [f.where for f in found] == ["item:0"], found
    assert repr(S8_TWINS[twin]) in found[0].detail
