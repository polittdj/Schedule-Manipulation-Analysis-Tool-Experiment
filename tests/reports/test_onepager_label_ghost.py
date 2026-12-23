"""Whose label is it — a label never stands beside or under the PRIOR ghost (ADR-0545).

Review of 2026-12-01, two findings the page-space population passed with ZERO faults, because no
box touched another:

* F1 — the operator's own six rows: "Boots 2 (5/15/28)" set END-anchored 3 pt left of the ghost
  diamond (where the item WAS, 3/28/28), its solid diamond 55 pt further on. The label states
  the current date beside the shape standing at the prior one;
* F2 — "Short one (11/1/27)" on a row of its own, set under its GHOST and on the row where
  another item's ghost, diamond and connector stood: it read as that item's label, 540 pt from
  the diamond it names.

The lead's rulings, which this module pins rule by rule (the independent oracle's two classes,
``label_not_by_own_shape`` and ``label_row_shared``, hold the whole seeded population to them in
``test_onepager_page_space.py``):

1. a side of the row is the label's only when the row ENDS there with the CURRENT shape;
2. else BETWEEN the ghost and the current shape, beside the shape, when the gap holds the label
   clear of the ghost and the move's connector clears it;
3. else (inside its bar, or) rows of its own UNDER THE CURRENT SHAPE;
4. a row that holds a label of that kind holds no shape.

Every list is built here in code (synthetic: the reviewer's three probes are the product's own
template rows moved, and five invented rows). RED FIRST: this module was run against the tree
the stage started from (7f0b82c3) and its handover note records how each test failed there;
the load-bearing rules have MUTATION twins at the end (in memory — the tree is never edited).
"""

from __future__ import annotations

import datetime as dt
import math
from typing import Any

import pytest

from reports import page_space_population as pop
from reports.page_space_oracle import advisories, by_kind, faults
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc

D = dt.date

# ── the reviewer's three probes ───────────────────────────────────────────────────────────────

#: The product's six template rows as a PRIOR list: id, swimlane, name, start, finish, complete.
OP6: tuple[pop.Row, ...] = (
    ("101", "Flight Manifests", "Boots 1", D(2027, 6, 27), D(2027, 6, 27), ""),
    ("102", "Flight Manifests", "Boots 2", D(2028, 3, 28), D(2028, 3, 28), ""),
    ("103", "Dallas", "Uncrewed Lander Campaign", D(2027, 4, 20), D(2027, 6, 20), ""),
    ("104", "Dallas", "CDR", D(2027, 9, 25), D(2027, 9, 25), ""),
    ("105", "Crew Life", "MET Testing", D(2026, 12, 1), D(2027, 4, 30), "Complete"),
    ("106", "Crew Life", "MET On-Dock", D(2026, 10, 15), D(2026, 10, 15), "Complete"),
)
LONG_LANES = {
    "Flight Manifests": (
        "Guidance Navigation and Control Subsystem Qualification and Acceptance Test Campaign Ph"
    ),
    "Dallas": "Thermomechanicalmicrogravitycalibrations",
    "Crew Life": (
        "INTEGRATED CRYOGENIC PROPELLANT MANAGEMENT AND TRANSFER DEMONSTRATION FOR LUNAR SURFACE"
    ),
}
_N60 = "Propulsion Module Flight Unit Acceptance Vibration And Thermal Vacuum"
GHOSTCROSS_PRIOR: tuple[pop.Row, ...] = (
    ("1", "Alpha", f"{_N60} A", D(2027, 1, 5), D(2027, 3, 1), ""),
    ("2", "Alpha", f"{_N60} B", D(2027, 3, 1), D(2027, 6, 1), ""),
    ("3", "Beta", f"{_N60} C", D(2027, 6, 1), D(2027, 6, 1), ""),
    ("4", "Beta", f"{_N60} D", D(2027, 12, 20), D(2027, 12, 20), ""),
    ("5", "Beta", "Short one", D(2027, 2, 1), D(2027, 2, 1), ""),
    ("6", "Gamma", f"{_N60} E", D(2027, 2, 1), D(2027, 11, 1), ""),
)
GHOSTCROSS_CURRENT: tuple[pop.Row, ...] = (
    ("1", "Alpha", f"{_N60} A", D(2027, 1, 5), D(2027, 12, 20), ""),
    ("2", "Alpha", f"{_N60} B", D(2027, 1, 5), D(2027, 12, 20), ""),
    ("3", "Beta", f"{_N60} C", D(2027, 12, 20), D(2027, 12, 20), ""),
    ("4", "Beta", f"{_N60} D", D(2027, 1, 5), D(2027, 1, 5), ""),
    ("5", "Beta", "Short one", D(2027, 11, 1), D(2027, 11, 1), ""),
    ("6", "Gamma", f"{_N60} E", D(2027, 3, 1), D(2027, 12, 20), ""),
)


def _op6_current(prior: tuple[pop.Row, ...]) -> tuple[pop.Row, ...]:
    """The current list: the CDR renamed and slipped, MET Testing 30 days late, Boots 2 seven
    weeks late — and the sheet in reverse order."""
    rows = [list(r) for r in prior]
    rows[3][2], rows[3][3], rows[3][4] = "Critical Design Review", D(2027, 11, 10), D(2027, 11, 10)
    rows[4][4] = D(2027, 5, 30)
    rows[1][3] = rows[1][4] = D(2028, 5, 15)
    return tuple((r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows[::-1])


def _relane(rows: tuple[pop.Row, ...], names: dict[str, str]) -> tuple[pop.Row, ...]:
    return tuple((r[0], names[r[1]], *r[2:]) for r in rows)


def _slide(
    ident: str, today: dt.date, prior: tuple[pop.Row, ...], rows: tuple[pop.Row, ...]
) -> Any:
    """The Compare slide of a pair, through the real intake and the page's own layout."""
    files = ("prior.xlsx", "current.xlsx")
    lay, expect = pop.build(pop.Case(ident, "compare", (), today, files, rows, prior))
    assert faults(lay, expect=expect) == [], ident
    return lay


def _op6() -> Any:
    return _slide("review-op6", D(2027, 5, 15), OP6, _op6_current(OP6))


def _op6long() -> Any:
    prior = _relane(OP6, LONG_LANES)
    return _slide("review-op6long", D(2027, 5, 15), prior, _op6_current(prior))


def _ghostcross() -> Any:
    return _slide("review-ghostcross", D(2027, 6, 28), GHOSTCROSS_PRIOR, GHOSTCROSS_CURRENT)


def _named(lay: Any, name: str) -> Any:
    return next(p for p in lay.items if p.name.startswith(name) or p.name.endswith(name))


def _box(p: Any) -> tuple[float, float]:
    """The label's x-extent as the layout reserved it."""
    x0 = p.label_x - p.label_w if p.label_anchor == "end" else p.label_x
    return x0, x0 + p.label_w


def _tips(x: float, size: float) -> tuple[float, float]:
    return x - size / 2, x + size / 2


def test_review_f1_boots_2_stands_under_its_own_diamond_not_left_of_its_ghost() -> None:
    lay = _op6()
    p = _named(lay, "Boots 2")
    ghost, now = _tips(p.ghost_x0, p.ghost_ms), _tips(p.x0, p.ms)
    assert ghost[1] < now[0], "the ghost stands left of the solid diamond, the two apart"
    # no room right of the solid diamond, and the row's left end is the GHOST's: not the label's
    assert now[1] + op.LABEL_GAP + p.label_w > lay.x1 + 1
    # the gap between the two is too small for it: rows of its own, held to the chart's edge —
    # under the solid diamond (it was END-anchored at 729.9, 3 pt left of the ghost's tip)
    assert now[0] - ghost[1] < p.label_w
    assert p.lines == ["Boots 2 (5/15/28)"] and p.label_anchor == "start"
    # RE-DERIVED 2026-12-01 (ADR-0545, the lead's finding on this very slide): it stood one row
    # PITCH under its diamond (p.y + lay.row_h — 67 pt here, the rows fill the slide); now just
    # under the ink of its row: half the slide's 27.2-pt bar, the 3-pt label gap, the 14-pt
    # label's halo (0.21 em) and the rise of its text (0.45 em)
    assert p.label_y == pytest.approx(p.y + lay.bar_h / 2 + op.LABEL_GAP + 0.66 * lay.label_pt)
    # lead note: was ``> 60`` (67 pt): one task a row since LODESTAR 2.9, so the rows are lower. It
    # only says that a pitch is far more than the 25.84 pt under the ink
    assert p.label_y - p.y == pytest.approx(25.84) and lay.row_h > 55
    x0, x1 = _box(p)
    assert x1 == pytest.approx(lay.x1 - 1) and x0 < now[0] < x1
    # nothing else of the slide moved off its shape: the slipped CDR still reads to the RIGHT of
    # its solid diamond (the row ends there with the current shape)
    cdr = _named(lay, "Critical Design Review")
    assert cdr.ghost_x0 < cdr.x0 and not cdr.lines and cdr.label_anchor == "start"
    assert cdr.label_x == pytest.approx(cdr.x0 + cdr.ms / 2 + op.LABEL_GAP)


def test_review_f1_the_cdr_leaves_its_ghosts_side_when_the_name_column_is_wide() -> None:
    lay = _op6long()
    assert lay.x0 > 150, "the long swimlane names widen the name column"
    for name, label in (
        ("Critical Design Review", "Critical Design Review (11/10/27)"),
        ("Boots 2", "Boots 2 (5/15/28)"),
    ):
        p = _named(lay, name)
        now = _tips(p.x0, p.ms)
        assert p.lines == [label] and p.label_anchor == "start", name
        x0, x1 = _box(p)
        assert x0 <= now[0] + 1e-6 and x1 > now[0], name  # under the solid diamond
    cdr = _named(lay, "Critical Design Review")
    assert cdr.label_x == pytest.approx(cdr.x0 - cdr.ms / 2)  # it starts where the diamond does


def test_review_f2_short_one_stands_beside_its_own_diamond_on_its_own_row(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lay = _ghostcross()
    p = _named(lay, "Short one")
    ghost, now = _tips(p.ghost_x0, p.ghost_ms), _tips(p.x0, p.ms)
    # BETWEEN its ghost (February) and its diamond (November), 3 pt left of the diamond — it was
    # on a row of its own under the ghost, on the row of item C's ghost, diamond and connector
    assert not p.lines and p.label_y == pytest.approx(p.y) and p.label_anchor == "end"
    assert p.label_x == pytest.approx(now[0] - op.LABEL_GAP)
    x0, _x1 = _box(p)
    assert x0 - ghost[1] >= max(op.GHOST_CLEAR, lay.label_pt)
    # the connector above it clears the label and its halo
    assert p.arrow_x0 < x0 and p.arrow_x1 > p.label_x
    assert p.y - p.arrow_y - oc.MOVE_W / 2 >= (op.TEXT_UP + op.LABEL_HALO) * lay.label_pt
    assert by_kind(a for a in advisories(lay) if "connector" in a.detail) == {}
    # item D was pulled in to the chart's LEFT edge: its label reads right of its solid diamond,
    # in the gap, the ghost far to the right
    d = _named(lay, " D")
    assert d.ghost_x0 > d.x0 and not d.lines and d.label_anchor == "start"
    # (its diamond is drawn narrower at the chart's edge than the slide's size it is packed at)
    assert d.ms < lay.ms and d.label_x == pytest.approx(d.x0 + lay.ms / 2 + op.LABEL_GAP)
    assert d.ghost_x0 - d.ghost_ms / 2 - _box(d)[1] >= max(op.GHOST_CLEAR, lay.label_pt)
    # item E's bar moved right, its ghost starts 54 pt left of it: the label on rows of its own
    # is held to the chart's edge UNDER THE BAR (it started at the ghost's left end)
    e = _named(lay, " E")
    assert e.ghost_x0 < e.x0 - 50 and e.lines and _box(e)[0] > e.ghost_x0 + 30
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the pin was "its right
    # end is the chart's edge" (``_box(e)[1] == lay.x1 - 1``): the ONE-string label, 605.75 pt
    # wide from a bar that begins at 226.61, overran the chart (821) and was held back to it.
    # The two dates are now runs INSIDE the bar's two ends, the label is the 70-character name
    # alone — 472.78 pt — and it fits from the bar's own left end (226.61 + 472.78 = 699.39):
    # it begins UNDER THE BAR, exactly at its left end, and is not held by the chart at all.
    assert _box(e)[0] == pytest.approx(e.x0) and _box(e)[1] < lay.x1 - 1
    assert (e.start_inside, e.finish_inside) == (True, True)
    assert (e.start_label, e.finish_label) == ("3/1/27", "12/20/27")
    with monkeypatch.context() as off:  # the switch off: 2.2's label, held to the chart's edge
        off.setattr(op, "DATE_RUNS", False)
        was = _named(_ghostcross(), " E")
    assert was.lines and _box(was)[0] > was.ghost_x0 + 30
    assert _box(was)[1] == pytest.approx(lay.x1 - 1)


def _label_rows(lay: Any) -> dict[tuple[int, int], list[str]]:
    """``{(swimlane, row): [names]}`` — the rows that hold a label on rows of its own."""
    out: dict[tuple[int, int], list[str]] = {}
    for p in lay.items:
        if p.lines:
            span = op.rows_below(len(p.lines), lay.label_pt, lay.row_h)
            for j in range(1, span + 1):
                out.setdefault((p.lane, p.row + j), []).append(p.name)
    return out


#: A population slide named ``<slide>@2.2`` is laid out with ``reports.onepager.DATE_RUNS`` OFF
#: (LODESTAR 2.4, D1): the witnesses these tests named for 2.2's one-string labels, kept as the
#: witnesses of the switch-off layout. A bare name is the slide with the dates at the bar.
AS_2_2 = "@2.2"


@pytest.mark.parametrize(
    "slide",
    [
        "ghostcross",
        "timeline-267",
        "compare-001",
        "compare-013",
        "timeline-031@2.2",
        "timeline-267@2.2",
        "timeline-223@2.2",
        "compare-008@2.2",
    ],
)
def test_review_f2_a_row_that_holds_a_label_holds_no_shape(
    monkeypatch: pytest.MonkeyPatch, slide: str
) -> None:
    """The two Timeline slides and the first Compare slide of the seeded population on which a
    label shared its row with another item's shape, and the reviewer's probe.

    WITNESSES MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): a bar's label is
    its name alone now, and timeline-031 and timeline-081 set no label on rows of their own any
    more, and nothing wants the row of compare-008's one. With the dates at the bar the
    witnesses are the slides on which the OLD first-fit still packs a shape onto a label's row
    (the mutation below names it there): timeline-267 — the one Timeline slide of the 324 —
    compare-001 and compare-013. The three slides as they were pinned are kept on the
    switch-off layout (``@2.2``). Lead note (LODESTAR 2.9): timeline-081@2.2 sets no such label
    any more; timeline-267@2.2 (five of them) and timeline-223@2.2 (a wrapped one) do."""
    slide, _, as_2_2 = slide.partition("@")
    monkeypatch.setattr(op, "DATE_RUNS", not as_2_2)
    if slide == "ghostcross":
        lay = _ghostcross()
    else:
        kind, index = slide.split("-")
        cases = pop.timeline_cases() if kind == "timeline" else pop.compare_cases()
        lay, expect = pop.build(cases[int(index)])
        assert faults(lay, expect=expect) == []
    rows = _label_rows(lay)
    assert rows, "the slide carries a label on rows of its own"
    shapes = {(p.lane, p.row) for p in lay.items}
    assert not shapes & set(rows), sorted(shapes & set(rows))


# ── a date window: the current side beyond its edge ───────────────────────────────────────────

WIN = (D(2027, 1, 1), D(2027, 6, 30))
_LONG = "A long name that fits neither side nor the gap of its row at all"


def _windowed() -> Any:
    """Three milestones the current list moved OUT of the window — two later, one earlier — and
    one that stayed: each of the three is drawn as its ghost and a connector to the edge."""

    def pair(name: str, was: dt.date, now: dt.date, row: int) -> tuple[Any, Any]:
        return op.OnePagerItem("A", name, was, was, row), op.OnePagerItem("A", name, now, now, row)

    rows = [
        pair("Slips out", D(2027, 5, 1), D(2027, 9, 1), 2),
        pair("Pulled out", D(2027, 2, 1), D(2026, 11, 1), 3),
        pair("Stays", D(2027, 3, 1), D(2027, 3, 1), 4),
        pair(_LONG, D(2027, 6, 1), D(2027, 10, 1), 5),
    ]
    doc = oc.compare_onepager_docs(
        op.OnePagerDoc("p.xlsx", "S", tuple(a for a, _b in rows), (), ()),
        op.OnePagerDoc("c.xlsx", "S", tuple(b for _a, b in rows), (), ()),
    )
    view, omitted = oc.window_compare(doc, WIN)
    assert not omitted
    return oc.build_compare_layout(view, D(2027, 3, 15), "T", window=WIN)


def test_a_row_whose_current_side_is_beyond_the_window_is_labelled_at_its_connectors_end() -> None:
    """The label states the CURRENT date of an item that is no longer inside the window: it goes
    where the connector leaves the slide, not beside the ghost it left (the windowed form of
    review F1 — on S1's windowed population, 214 such rows, 174 labels stood beside the ghost)."""
    lay = _windowed()
    assert faults(lay) == [] and by_kind(advisories(lay)) == {}
    out = _named(lay, "Slips out")
    assert out.x0 is None and out.ghost_x0 is not None and out.arrow_x1 == pytest.approx(lay.x1)
    # between its ghost and the edge the connector runs to, ending 3 pt short of that edge
    assert (out.label, out.label_anchor) == ("Slips out (9/1/27)", "end") and not out.lines
    assert out.label_x == pytest.approx(lay.x1 - op.LABEL_GAP)
    assert _box(out)[0] - (out.ghost_x0 + out.ghost_ms / 2) >= max(op.GHOST_CLEAR, lay.label_pt)
    # no room between the ghost and the LEFT edge: a row of its own, from that edge
    back = _named(lay, "Pulled out")
    assert back.x0 is None and back.arrow_x1 == pytest.approx(lay.x0)
    assert back.lines == ["Pulled out (11/1/26)"] and back.label_x == pytest.approx(lay.x0 + 1)
    # too long for the gap: a row of its own that ENDS at the edge the connector runs to
    long = _named(lay, _LONG)
    assert long.lines and _box(long)[1] == pytest.approx(lay.x1 - 1)
    assert _box(long)[0] < long.ghost_x0, "it is wider than ghost-to-edge: under both"


# ── place_label, rule by rule ─────────────────────────────────────────────────────────────────

CHART = (100.0, 800.0)
PT = 10.0


def _w(label: str) -> float:
    return op.label_width(label, PT)


def test_a_row_of_one_shape_is_placed_as_it_always_was() -> None:
    """``own`` not given (the Timeline; a NEW or REMOVED row): right, then left."""
    label = "Gate review (3/1/27)"
    right = op.place_label(label, 290.0, 310.0, None, CHART, PT)
    assert (right.anchor, right.x, right.lines) == ("start", 313.0, ())
    left = op.place_label(label, 770.0, 790.0, None, CHART, PT)
    assert (left.anchor, left.x) == ("end", 767.0)
    assert op.place_label(label, 290.0, 310.0, None, CHART, PT, own=(290.0, 310.0)) == right


def test_a_side_the_ghost_ends_is_not_the_labels() -> None:
    label = "Gate review (3/1/27)"
    w = _w(label)
    # slipped: ghost 500..520, solid diamond 770..790 — no room right; left is the GHOST's side
    was = op.place_label(label, 500.0, 790.0, None, CHART, PT)
    assert (was.anchor, was.x) == ("end", 497.0), "what the slide did: left of the ghost"
    now = op.place_label(label, 500.0, 790.0, None, CHART, PT, own=(770.0, 790.0))
    assert now.lines == (label,) and now.below is not None
    assert now.below == pytest.approx((799.0 - w, 799.0))  # under the solid diamond, in the chart
    # pulled in: solid diamond 290..310, ghost 500..520 — there IS room right of the ghost
    was = op.place_label(label, 290.0, 520.0, None, CHART, PT)
    assert (was.anchor, was.x) == ("start", 523.0)
    now = op.place_label(label, 290.0, 520.0, None, CHART, PT, own=(290.0, 310.0))
    assert (now.anchor, now.x, now.lines) == ("end", 287.0, ())  # left of the solid diamond
    # a ghost bar's tail past the solid bar's end is the ghost's side too (a pulled-in finish)
    bar = (290.0, 340.0)
    now = op.place_label(label, 290.0, 400.0, bar, CHART, PT, own=bar)
    assert (now.anchor, now.x) == ("end", 287.0)
    # ... and where both end together the solid shape is drawn over the ghost: its side
    now = op.place_label(label, 250.0, 340.0, bar, CHART, PT, own=bar)
    assert (now.anchor, now.x) == ("start", 343.0)


def test_between_the_ghost_and_the_shape_when_the_gap_holds_it_clear_of_the_ghost() -> None:
    label = "Gate review (3/1/27)"
    w = _w(label)
    own, row = (770.0, 790.0), (400.0, 790.0)  # ghost 400..420, the gap 420..770
    spot = op.place_label(label, *row, None, CHART, PT, own=own, gap=(420.0, 770.0))
    assert (spot.anchor, spot.x, spot.lines, spot.inside) == ("end", 767.0, (), False)
    assert (spot.ext0, spot.ext1) == row, "the row's extent is still ghost to shape"
    # the gap must hold it an em (and never under GHOST_CLEAR) clear of the ghost
    need = op.LABEL_GAP + w + max(op.GHOST_CLEAR, PT)
    tight = (770.0 - need + 0.01, 770.0)
    assert op.place_label(label, *row, None, CHART, PT, own=own, gap=tight).lines == (label,)
    exact = (770.0 - need, 770.0)
    assert op.place_label(label, *row, None, CHART, PT, own=own, gap=exact).anchor == "end"
    assert op.GHOST_CLEAR == 2 * op.LABEL_GAP
    edge = (780.0, 800.0)  # at 3.4 pt the em is under GHOST_CLEAR: the 6 pt hold
    small = op.place_label("Go", 700.0, 800.0, None, CHART, 3.4, own=edge, gap=(765.0, 780.0))
    assert small.anchor == "end" and 4.0 < small.width < 5.0
    assert 777.0 - small.width - 765.0 >= op.GHOST_CLEAR > 3.4
    near = op.place_label("Go", 700.0, 800.0, None, CHART, 3.4, own=edge, gap=(767.0, 780.0))
    assert near.lines == ("Go",), "5.5 pt clear of the ghost is not enough"
    # no gap handed over (they touch, or the connector would cross a label): rows of its own
    assert op.place_label(label, *row, None, CHART, PT, own=own).lines == (label,)
    # the mirror: a diamond pulled in to the chart's left edge, its ghost to the right
    own, row = (100.0, 120.0), (100.0, 520.0)
    spot = op.place_label(label, *row, None, CHART, PT, own=own, gap=(120.0, 500.0))
    assert (spot.anchor, spot.x, spot.lines) == ("start", 123.0, ())
    # a complete item's check stands between the label and the solid shape
    spot = op.place_label(label, *row, None, CHART, PT, own=own, gap=(120.0, 500.0), done_r=5.0)
    assert spot.done_x == pytest.approx(128.0) and spot.x == pytest.approx(123.0 + 10.0 + 1.5)


def test_rows_of_its_own_start_under_the_current_shape() -> None:
    label = "A label too long for either side of its shape, and for the gap (3/1/27 \u2013 9/1/27)"
    w = _w(label)
    assert 300 < w < 500
    # ghost bar 150..300, solid bar 400..460: under the solid bar (it started at the ghost, 150)
    spot = op.place_label(label, 150.0, 460.0, (400.0, 460.0), CHART, PT, own=(400.0, 460.0))
    assert spot.lines == (label,) and spot.below == pytest.approx((400.0, 400.0 + w))
    wide = (700.0, 760.0)  # near the chart's right edge the edge holds it: still under the bar
    spot = op.place_label(label, 150.0, 760.0, wide, CHART, PT, own=wide)
    assert spot.lines == (label,) and spot.below == pytest.approx((799.0 - w, 799.0))
    assert spot.below[0] < 700.0 < spot.below[1]
    short = "Short (3/1/27 \u2013 9/1/27)"
    spot = op.place_label(short, 150.0, 800.0, (790.0, 800.0), CHART, PT, own=(790.0, 800.0))
    assert spot.lines == (short,) and spot.below is not None
    assert spot.below[1] == pytest.approx(799.0)  # the chart's edge holds it, still under the bar
    spot = op.place_label(label, 150.0, 460.0, (200.0, 460.0), CHART, PT, own=(200.0, 460.0))
    assert spot.lines == (label,) and spot.below is not None
    assert spot.below[0] == pytest.approx(200.0)  # where the solid bar starts


def test_a_label_is_not_set_inside_a_bar_across_a_connector_lowered_onto_it() -> None:
    label = "Fits its bar (3/1/27)"
    bar = (300.0, 795.0)  # no room right; the ghost 250..500 ends the row's left
    free = op.place_label(label, 250.0, 795.0, bar, CHART, PT, own=bar)
    assert free.inside and free.x == pytest.approx(302.0)
    crossed = op.place_label(label, 250.0, 795.0, bar, CHART, PT, own=bar, shaft=(350.0, 795.0))
    assert not crossed.inside and crossed.lines == (label,)
    beyond = op.place_label(label, 250.0, 795.0, bar, CHART, PT, own=bar, shaft=(600.0, 795.0))
    assert beyond.inside, "a connector that starts past the label's end is not across it"


def test_the_check_of_a_label_not_beside_its_shape_stands_by_the_current_shape() -> None:
    label = "A label too long for either side of its shape, and for the gap (3/1/27 \u2013 9/1/27)"
    kw: dict[str, Any] = {"done_r": 5.0}
    # the row's right end is the ghost's tail (a pulled-in bar), its left end the solid bar's
    bar = (300.0, 400.0)
    was = op.place_label(label, 300.0, 460.0, None, CHART, PT, **kw)
    assert was.done_x == pytest.approx(468.0), "what the slide did: after the ghost's tail"
    now = op.place_label(label, 300.0, 460.0, bar, CHART, PT, own=bar, **kw)
    assert now.lines and now.done_x == pytest.approx(292.0)  # left of the solid bar
    # neither end is the solid shape's, the gap holds a check: in the gap, beside the shape
    own = (300.0, 320.0)
    now = op.place_label(label, 150.0, 520.0, None, CHART, PT, own=own, gap=(320.0, 500.0), **kw)
    assert now.lines and now.done_x == pytest.approx(328.0)
    # no better place: at the row's end, as before (never dropped, never on the shape for this)
    now = op.place_label(label, 150.0, 520.0, None, CHART, PT, own=own, **kw)
    assert now.lines and now.done_x == pytest.approx(528.0)


def test_a_shape_is_never_packed_onto_a_label_row_nor_a_label_onto_a_shape_row() -> None:
    """``take_row``'s answers, derived by hand from the ruling (R-A193-21; lead note: they were
    first-fit's until LODESTAR 2.9). Items come in the swimlane's order; two a row; the first row
    with room at or after the last one shared, else a new one."""

    def spot(ext: tuple[float, float], below: tuple[float, float] | None = None) -> op.LabelSpot:
        lines = ("x",) if below else ()
        return op.LabelSpot("start", ext[0], ext[0], ext[1], False, None, 0.0, 10.0, lines, below)

    row_end: list[float] = []
    label_rows: set[int] = set()
    held: dict[int, int] = {}

    def take(ext: tuple[float, float], below: tuple[float, float] | None = None, **kw: int) -> int:
        most, floor = kw.get("most", 2), kw.get("floor", 0)
        return op.take_row(row_end, label_rows, spot(ext, below), 10.0, 20.0, held, most, floor)

    assert take((100.0, 150.0)) == 0
    assert take((100.0, 150.0)) == 1  # no room beside the first: a new row
    # a label on a row of its own: its shape has room on row 0, but its text would stand on row 1,
    # where ANOTHER item's shape is (review F2: it read as that item's label) — so on row 1, whose
    # next row is a new one, and row 0 is not taken again: row 1 is the last one shared
    assert take((300.0, 350.0), (300.0, 400.0)) == 1
    assert label_rows == {2} and row_end == [150.0, 350.0, 400.0]
    # a shape wholly right of everything: row 0 lies above the last shared row, row 1 holds two,
    # row 2 is a label's — a new row
    assert take((500.0, 700.0)) == 3
    assert label_rows == {2} and row_end[2] == 400.0
    # two labels on rows of their own may share a label row, each under its own shape
    assert take((90.0, 95.0), (90.0, 200.0)) == 4 and label_rows == {2, 5}
    assert take((720.0, 760.0), (720.0, 790.0)) == 4 and row_end[5] == 790.0
    # ... but not where the first one's text is: its shape has room there, its label has not
    assert take((90.0, 95.0), (90.0, 300.0)) == 6
    assert take((765.0, 780.0), (295.0, 795.0)) == 8
    assert label_rows == {2, 5, 7, 9} and len(row_end) == 10
    assert not label_rows & set(held) and all(math.isfinite(e) for e in row_end)
    # one a row: always a new row, whatever room there is — and never above the floor
    assert take((900.0, 910.0), most=1) == 10
    assert take((950.0, 960.0), floor=11) == 11
    assert take((970.0, 980.0), floor=11) == 11


def _clears_when_drawn_taller() -> tuple[int, int]:
    """Over a grid of packed row heights (3 to 120 pt), label sizes (3.4 to 14 pt) and extra
    pitch (0.01 to 40 pt): ``(combinations where the connector clears a label on the packed
    rows, those of them where it no longer does on the taller drawn rows)`` — for a label
    between ghost and shape (with its halo) and for one inside the bar."""
    clear = lost = 0
    for tenths in range(30, 1200, 7):
        row = tenths / 10
        bar_h = min(row, op.GLYPH_MAX) * op.BAR_F
        for pt in (size / 10 for size in range(34, 141, 3)):
            for extra in (0.01, 0.3, 1.0, 5.0, 40.0):
                packed, drawn = oc.arrow_fit(row, bar_h, pt), oc.arrow_fit(row + extra, bar_h, pt)
                for halo, part in ((op.LABEL_HALO, "shaft"), (0.0, "head")):
                    reach = [
                        lift - (oc.MOVE_W if part == "shaft" else max(head, oc.MOVE_W)) / 2
                        for head, lift in (packed, drawn)
                    ]
                    need = (op.TEXT_UP + halo) * pt
                    clear += reach[0] >= need
                    lost += reach[0] >= need > reach[1]
    return clear, lost


def test_a_connector_that_clears_a_label_on_the_packed_rows_clears_it_as_drawn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The gap is handed over (and a bar's inside allowed) by the connector's lift at the height
    the rows were PACKED at; the slide draws them at the pitch, never closer."""
    clear, lost = _clears_when_drawn_taller()
    assert clear > 50_000 and lost == 0
    # teeth: a reach that SHRINKS as rows grow would lose some — and this count would say so
    monkeypatch.setattr(oc, "row_reach", lambda row_h, label_pt: max(0.3, 60.0 - row_h))
    assert _clears_when_drawn_taller()[1] > 1000


def test_a_diamond_is_packed_as_wide_as_it_is_drawn() -> None:
    """On rows under ~10 pt a diamond is drawn at the 3-pt minimum (never over its row's reach)
    and was packed at its nominal ``ms_w / 2`` — up to 1.9 pt nearer the label before it than
    the packing's 4-pt gap, nearer than that label's own shape."""
    assert op.diamond_reserve(24.8, 40.0, 14.0) == 12.4  # a roomy row: its own size
    assert op.diamond_reserve(3.8, 6.1, 4.1) == op.MS_OVERHANG  # the minimum is the larger
    tiny = op.diamond_reserve(2.2, 3.6, 3.4)
    assert tiny == pytest.approx(op.row_reach(3.6, 3.4)) and 1.1 < tiny < op.MS_OVERHANG
    for case in (pop.timeline_cases()[233], pop.compare_cases()[215]):  # the two slides it bit
        lay, expect = pop.build(case)
        assert faults(lay, expect=expect) == [], case.ident
        reserve = op.diamond_reserve(lay.ms, min(lay.row_h, op.GLYPH_MAX), lay.label_pt)
        drawn = [p.ms for p in lay.items if p.milestone and p.x0 is not None]
        assert drawn and max(drawn) <= 2 * reserve + 1e-9, case.ident
        assert lay.ms < 2 * op.MS_OVERHANG, "a slide whose diamonds are drawn at the minimum"


# ── mutation twins: each rule broken in memory, and named ─────────────────────────────────────


def test_mutation_the_ghosts_side_taken_again_is_named_by_the_oracle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = op.place_label

    def ghost_blind(*args: Any, **kw: Any) -> op.LabelSpot:
        kw.pop("own", None), kw.pop("gap", None)
        return real(*args, **kw)

    monkeypatch.setattr(oc, "place_label", ghost_blind)
    files = ("prior.xlsx", "current.xlsx")
    case = pop.Case("twin-op6", "compare", (), D(2027, 5, 15), files, _op6_current(OP6), OP6)
    found = faults(pop.build(case)[0])
    assert [f.kind for f in found] == ["label_not_by_own_shape"]
    assert "'Boots 2 (5/15/28)'" in found[0].detail
    assert "3.0 pt from its own PRIOR ghost" in found[0].detail
    case = pop.Case(
        "twin-ghostcross",
        "compare",
        (),
        D(2027, 6, 28),
        files,
        GHOSTCROSS_CURRENT,
        GHOSTCROSS_PRIOR,
    )
    found = faults(pop.build(case)[0])
    short = [f for f in found if "'Short one (11/1/27)'" in f.detail]
    assert [f.kind for f in short] == ["label_not_by_own_shape"]
    assert "it stands under its PRIOR ghost" in short[0].detail
    # and under a date window: the three labels of rows whose current side is beyond the edge
    found = faults(_windowed())
    assert {f.kind for f in found} == {"label_not_by_own_shape"} and len(found) == 3
    assert all("3.0 pt from its own PRIOR ghost" in f.detail for f in found)
    assert (
        sum(
            "'Slips out (9/1/27)'" in f.detail or "'Pulled out (11/1/26)'" in f.detail
            for f in found
        )
        == 2
    )


def _first_fit(
    row_end: list[float],
    _rows: set[int],
    spot: op.LabelSpot,
    label_pt: float,
    row_h: float,
    *_: Any,
) -> int:
    """``take_row`` as it stood before the review: the rows' rightmost extents alone."""
    span = op.rows_below(len(spot.lines), label_pt, row_h) if spot.below is not None else 0
    row = 0
    while not (
        (row >= len(row_end) or row_end[row] + 4 <= spot.ext0)
        and all(
            row + j >= len(row_end) or row_end[row + j] + 4 <= spot.below[0]
            for j in range(1, span + 1)
            if spot.below is not None
        )
    ):
        row += 1
    row_end.extend([-math.inf] * (row + span + 1 - len(row_end)))
    row_end[row] = spot.ext1
    for j in range(1, span + 1):
        assert spot.below is not None
        row_end[row + j] = spot.below[1]
    return row


def _population_slide(slide: str) -> Any:
    kind, index = slide.split("-")
    cases = pop.timeline_cases() if kind == "timeline" else pop.compare_cases()
    return pop.build(cases[int(index)])[0]


# RE-DERIVED 2026-12-01 (ADR-0545, S4b4 — a label on rows of its own now stands just under its
# shape's row): timeline-031 was the first witness. Its rows are 67 pt apart, so the label the
# old rule packed a shape beside now stands 20 pt ABOVE that shape, not at its height — on that
# slide the old first-fit alone is no longer a fault the oracle can see (the test after this one
# pins that, and that the two old rules TOGETHER are named there again). compare-013, rows 31
# pt apart, takes its place: 94 of the 95 population slides that named the old rule still do.
#
# WITNESSES MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): a bar's label is
# its name alone, fewer labels take rows of their own, and timeline-081 (none left) and
# compare-008 (one left, on a row nothing else is packed onto) no longer name the old rule.
# With the dates at the bar it is named on 98 of the 648 population slides — ONE of them a
# Timeline, timeline-267 — and on compare-001 and, still, compare-013. The three witnesses as
# they were pinned are kept on the switch-off layout (``@2.2``).
#
# LEAD NOTE (LODESTAR 2.9, finish order and two items a row at most): timeline-081@2.2 and
# compare-008@2.2 name it no more, and no Timeline slide of the 324 does with the switch off;
# compare-005@2.2 takes their place. The Timeline is held by timeline-267.
@pytest.mark.parametrize(
    "slide",
    [
        "timeline-267",
        "compare-001",
        "compare-013",
        "compare-005@2.2",
        "compare-013@2.2",
    ],
)
def test_mutation_label_rows_not_remembered_are_named_by_the_oracle(
    monkeypatch: pytest.MonkeyPatch, slide: str
) -> None:
    slide, _, as_2_2 = slide.partition("@")
    monkeypatch.setattr(op, "DATE_RUNS", not as_2_2)
    monkeypatch.setattr(op, "take_row", _first_fit)
    monkeypatch.setattr(oc, "take_row", _first_fit)
    found = by_kind(faults(_population_slide(slide)))
    assert found.get("label_row_shared", 0) >= 1, found


def _forgetful(row_end: list[float], _rows: set[int], *rest: Any) -> int:
    """Today's ``take_row`` that does not know which rows hold a label."""
    return _TAKE_ROW(row_end, set(), *rest)


_TAKE_ROW = op.take_row


@pytest.mark.parametrize(
    "slide",
    ["compare-024", "compare-048", "compare-066", "compare-005@2.2", "compare-023@2.2"],
)
def test_mutation_todays_packing_blind_to_the_label_rows_is_named_by_the_oracle(
    monkeypatch: pytest.MonkeyPatch, slide: str
) -> None:
    """LODESTAR 2.9's own way to break the rule: the packing as it is, its label rows forgotten."""
    slide, _, as_2_2 = slide.partition("@")
    monkeypatch.setattr(op, "DATE_RUNS", not as_2_2)
    assert faults(_population_slide(slide)) == []
    monkeypatch.setattr(oc, "take_row", _forgetful)
    found = by_kind(faults(_population_slide(slide)))
    assert found.get("label_row_shared", 0) >= 1, found


def test_mutation_todays_packing_blind_to_the_label_rows_is_named_on_the_timeline_too(
    monkeypatch: pytest.MonkeyPatch, two_per_row: None
) -> None:
    """No Timeline slide of the population's 324 names it, so this one is built: a bar whose long
    name stands on the row under it, a bar beside the first on its row, and a third, right of that
    name, which must not stand on the name's row — on a slide dense enough (34 bars more) that the
    name stands at its row's height."""

    def day(n: int) -> dt.date:
        return D(2027, 1, 4) + dt.timedelta(days=n)

    name = "A name that fits on neither side of its bar nor inside it, whatever the slide does " * 2
    bars = [("A", name[:142], 234, 452), ("A", "Bee", 569, 579), ("A", "Cee", 754, 769)]
    bars += [("A", "Whole", 0, 860), *(("B", f"F{k}", 0, 850) for k in range(34))]
    items = [
        op.OnePagerItem(lane, what, day(a), day(b), n)
        for n, (lane, what, a, b) in enumerate(bars, start=2)
    ]

    def slide() -> Any:
        return op.build_layout(items, day(100), "T")

    lay = slide()
    assert faults(lay) == [] and _named(lay, name[:142]).lines
    assert [p.row for p in lay.items if p.lane == 0] == [0, 0, 2, 3]
    monkeypatch.setattr(op, "take_row", _forgetful)
    assert by_kind(faults(slide())) == {"label_row_shared": 1}


def test_mutation_on_roomy_rows_the_old_first_fit_is_named_with_the_label_a_pitch_under(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """timeline-031, rows 67 pt apart: a shape packed onto a label's row is at that label's
    height only when the label stands on the row — a row PITCH under its shape, as it did. Just
    under its own shape's row it is 20 pt clear of the shape below (the rows are still reserved:
    the packing did not change, ADR-0545's ruling of 2026-12-01).

    SCOPED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): timeline-031 is this
    witness on the SWITCH-OFF layout only (``DATE_RUNS`` off, set below). With the dates at the
    bar its labels are names alone, none needs rows of its own (and its rows are 57.5 pt
    apart), and no slide of the population takes its place: of the 57 Timeline slides that
    still set such a label, the old first-fit is named on one (timeline-267, rows 28.75 pt
    apart, by itself — the mutation above), and on none of the sixteen roomiest does a pitch
    under add ``label_row_shared`` to ``label_far_under_shape``. So with the switch on the two
    old rules are held one each (the two mutation twins above), not together."""
    monkeypatch.setattr(op, "DATE_RUNS", False)
    monkeypatch.setattr(op, "take_row", _first_fit)
    lay = _population_slide("timeline-031")
    assert lay.row_h > 60 and faults(lay) == []
    packed = [p for p in lay.items if p.lines]
    assert packed, "the slide sets a label on rows of its own"
    for p in packed:  # ... the foot of its last line is far above the next row's tallest shape
        foot = p.label_y + ((len(p.lines) - 1) * 1.2 + 0.55) * lay.label_pt
        assert foot < p.y + lay.row_h - lay.bar_h / 2 - 15
    monkeypatch.setattr(op, "label_drop", lambda row_h, _ink, _pt: row_h)
    found = by_kind(faults(_population_slide("timeline-031")))
    assert found.get("label_row_shared", 0) >= 1, found
    assert found.get("label_far_under_shape", 0) >= 1, found


def test_mutation_a_label_under_a_low_connector_is_reported(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The gap is handed over only where the move's connector clears a label and its halo. With
    that check off, a slide of 3.4-pt labels sets one between ghost and shape UNDER the line."""
    case = pop.compare_cases()[212]

    def crossed() -> list[str]:
        own = [a for a in advisories(pop.build(case)[0]) if a.kind == "label_on_own_glyph"]
        return [a.where for a in own if " on connector of " in a.detail]

    assert crossed() == []
    monkeypatch.setattr(oc, "LABEL_HALO", -10.0)
    assert crossed() == ["item:31"]


def _nominal(ms_w: float, row_h: float, label_pt: float) -> float:
    """The mutation: a diamond packed at its nominal half-width, as it was before the ruling."""
    return ms_w / 2


#: The bar's name in the two families below with the dates at the bar (D1c, 2026-12-02): a name
#: that stands beyond its outside date keeps AIR beyond itself — what the date's ink lacks of
#: its cell in Helvetica, less what the name's own ink lacks (``reports.onepager.name_air``) —
#: and a family whose next diamond is packed 4 pt off a name with air does not show a diamond
#: drawn 1.2 pt wider than packed. This name's own ink lacks MORE than its date's (l, i, f, t
#: are 0.222 / 0.278 em in Helvetica, 0.25 - 0.35 in IBM Plex Sans): its air is 0.0, and the
#: next diamond is packed exactly 4 pt off it, as the class needs.
NO_AIR_NAME = "lift tilt lift tilt"


def test_mutation_a_diamond_packed_at_its_nominal_size_is_named_by_the_oracle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """WITNESS MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar). The witness was
    population slide compare-215, by a fraction of a point (as timeline-233 once was for the
    twin below). With a bar's dates drawn at its ends its label is its name alone, every row
    packs a little differently, and NO slide of the 324 shows the mutation any more. So this
    witness is BUILT as the Timeline's is: the family of lists below, as a Compare slide of
    each list against itself, days 204-228 after the bar's finish (it is day 216, the only one
    of days 100-519, found by walking them all). compare-215 is kept as the switch-off
    layout's witness, exactly as it was pinned.

    FAMILY MOVED BY NAME (D1c, 2026-12-02 — the name's air, ``reports.onepager.name_air``):
    'Before' keeps 1.57 pt of air beyond itself at this slide's 4.2 pt, and NO day of 100-599
    shows the mutation with it. The bar is now named :data:`NO_AIR_NAME` (air 0.0, so the next
    diamond is packed exactly 4 pt off the name, as the class needs): days 259-283 (it is day
    271, the only one of days 100-599, found by walking them all).

    LEAD NOTE (LODESTAR 2.9, finish order): the lists are rebuilt (:func:`_bar_then_milestone`), so
    it is day 264 with the dates at the bar and day 306 with the switch off, whose witness is the
    family too: compare-215 packs no milestone beside a label any more."""
    for date_runs, family, name, label in (
        (True, range(259, 270), NO_AIR_NAME, f"'{NO_AIR_NAME}'"),
        (False, range(301, 312), "Before", "'Before ("),
    ):
        monkeypatch.setattr(op, "DATE_RUNS", date_runs)
        assert [d for d in family if faults(_compared_with_itself(d, name))] == []
        with monkeypatch.context() as broken:
            broken.setattr(op, "diamond_reserve", _nominal)
            broken.setattr(oc, "diamond_reserve", _nominal)
            named = {d: faults(_compared_with_itself(d, name)) for d in family}
        named = {d: found for d, found in named.items() if found}
        assert named, "no list of the family names the mutation"
        for found in named.values():
            assert [f.kind for f in found] == ["label_not_by_own_shape"]
            assert label in found[0].detail
            assert "from the diamond of item:1 " in found[0].detail


def _bar_then_milestone(days_after: int, name: str = "Before") -> list[op.OnePagerItem]:
    """One swimlane: a bar (``name``) labelled to its right, a milestone ``days_after`` its
    finish on the bar's row, 72 bars that each need a row, and 72 more past those — on a
    timescale of ten years, so a day is a quarter of a point and the milestone can be set
    anywhere after the label to that precision.

    LEAD NOTE (LODESTAR 2.9): rows are taken in FINISH order and shared only by a long list, so the
    pair comes FIRST in that order (it took the last places before), and the second 72 are what
    makes two a row worth taking."""

    def day(n: int) -> dt.date:
        return D(2027, 1, 4) + dt.timedelta(days=n)

    late = day(2000 + days_after)
    rows = [op.OnePagerItem("Lane", name, day(1800), day(2000), 900)]
    rows.append(op.OnePagerItem("Lane", "Milestone", late, late, 901))
    for first, last, at, word in ((0, 2500, 2, "Row"), (3200, 3500, 100, "Late")):
        rows += [
            op.OnePagerItem("Lane", f"{word} {k:03d}", day(first + k % 3), day(last), k + at)
            for k in range(72)
        ]
    return op.keyed(rows)


def _compared_with_itself(days_after: int, name: str = "Before") -> Any:
    """:func:`_bar_then_milestone` as a Compare slide: the list as PRIOR and as CURRENT (every
    row unchanged, so the slide is the Timeline's rows in the Compare slide's narrower chart)."""
    items = tuple(_bar_then_milestone(days_after, name))
    doc = oc.compare_onepager_docs(
        op.OnePagerDoc("prior.xlsx", "S", items, (), ()),
        op.OnePagerDoc("current.xlsx", "S", items, (), ()),
    )
    return oc.build_compare_layout(doc, D(2027, 3, 1), "T")


@pytest.mark.parametrize(
    ("date_runs", "family", "name", "label"),
    [
        (True, range(220, 231), NO_AIR_NAME, f"'{NO_AIR_NAME}'"),
        (False, range(255, 266), "Before", "'Before ("),
    ],
    ids=["dates-at-the-bar", "switch-off"],
)
def test_mutation_a_diamond_packed_at_its_nominal_size_is_named_on_the_timeline_too(
    monkeypatch: pytest.MonkeyPatch, date_runs: bool, family: range, name: str, label: str
) -> None:
    """RE-DERIVED ON PURPOSE (ADR-0545, review of 2026-12-01, V2's F5). This twin was pinned to
    population slide timeline-233, the ONE Timeline slide of 324 that showed it — by a tenth of
    a point: a milestone packed onto a bar's row exactly 4 pt past the bar's label, and drawn
    1.2 pt wider than packed. The data-date caption's zone grew 6.3 -> 7.5 for the legend's
    rule, every row lost 0.3 % of its height, and that slide's milestone no longer lands in the
    quarter-point window (the compare twin, compare-215, still does). The class is unchanged
    and the witness is now BUILT instead of found: a family of lists that walks a milestone
    past a label a quarter of a point at a time, so the window cannot be stepped over. Without
    the mutation no list of the family has a fault; with it the oracle names the label that
    stands nearer the milestone than its own bar.

    FAMILY MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the family was
    days 255-279 after the bar's finish. The bar now draws its finish date beside it and then
    its NAME — a shorter run than the one-string label — so the quarter-point window in which
    the mutation shows lies earlier: days 172-196 (25 lists as before; it is day 184, the only
    one of days 150-519, found by walking them all). The label the oracle names is the name,
    ``'Before'``, nearer the diamond than the finish date it stands beside. Days 255-279 are
    kept as the switch-off layout's family (second case).

    FAMILY MOVED BY NAME AGAIN (D1c, 2026-12-02 — the name's air): with 'Before''s 1.57 pt of
    air no day of 100-599 shows the mutation; the bar is :data:`NO_AIR_NAME` (air 0.0) and the
    family days 219-243 (it is day 231, the only one of days 100-599).

    LEAD NOTE (LODESTAR 2.9, finish order): the lists are rebuilt; it is day 225 with the dates at
    the bar and day 260 with the switch off (days 205-299 walked; eleven days a family)."""
    monkeypatch.setattr(op, "DATE_RUNS", date_runs)
    today = D(2027, 3, 1)

    def built(days_after: int) -> Any:
        return op.build_layout(_bar_then_milestone(days_after, name), today, "T")

    clean = [d for d in family if faults(built(d))]
    assert clean == []
    monkeypatch.setattr(op, "diamond_reserve", _nominal)
    named = {d: faults(built(d)) for d in family}
    named = {d: found for d, found in named.items() if found}
    assert named, "no list of the family names the mutation"
    for found in named.values():
        assert [f.kind for f in found] == ["label_not_by_own_shape"]
        assert label in found[0].detail and "from the diamond of item:1 " in found[0].detail
