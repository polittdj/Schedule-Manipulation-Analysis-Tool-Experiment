"""The One-Pager date window (operator request 2026-09-23, ADR-0527) in the layout engine.

Rulings (asked and given 2026-09-23): an item that TOUCHES the window stays and is CUT at the
edge it runs past — only an item wholly outside is omitted, and named; on the compare slide a row
stays when its PRIOR or its CURRENT position touches the window, so an item that slipped out of
the window is still on it. The timescale is exactly the window — never widened to whole months
or to today. Without a window every layout is the ADR-0446 / ADR-0526 layout, unchanged.

Red-first (2026-09-24): on the pristine tree ``window_items`` / ``window_compare`` did not exist
and ``build_layout`` / ``build_compare_layout`` took no window — every test here errored.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc

D = dt.date
TODAY = D(2027, 3, 1)
WIN = (D(2027, 1, 1), D(2027, 6, 30))


def _item(name: str, start: D, finish: D, lane: str = "A", row: int = 2) -> op.OnePagerItem:
    return op.OnePagerItem(lane, name, start, finish, row)


ITEMS = [
    _item("Before", D(2026, 6, 1), D(2026, 12, 31), row=2),  # ends the day before: omitted
    _item("Straddle left", D(2026, 11, 1), D(2027, 3, 15), row=3),  # cut at the left edge
    _item("Inside", D(2027, 2, 1), D(2027, 4, 1), row=4),
    _item("Milestone in", D(2027, 5, 5), D(2027, 5, 5), "B", 5),
    _item("Straddle right", D(2027, 6, 1), D(2027, 9, 1), "B", 6),  # cut at the right edge
    _item("Ends on day one", D(2026, 10, 1), D(2027, 1, 1), "B", 7),  # touches: kept
    _item("Starts on last day", D(2027, 6, 30), D(2027, 8, 1), "C", 8),  # touches: kept
    _item("After", D(2027, 7, 1), D(2027, 7, 1), "C", 9),  # a milestone the day after: omitted
]


def test_window_items_keeps_every_item_that_touches_the_window_and_omits_the_rest() -> None:
    kept, omitted = op.window_items(ITEMS, WIN)
    assert [i.name for i in omitted] == ["Before", "After"]
    assert [i.name for i in kept] == [i.name for i in ITEMS if i.name not in ("Before", "After")]


def test_the_timescale_is_exactly_the_window_never_whole_months_or_today() -> None:
    kept, _ = op.window_items(ITEMS, (D(2027, 1, 15), D(2027, 3, 10)))
    lay = op.build_layout(kept, D(2027, 9, 1), "T", window=(D(2027, 1, 15), D(2027, 3, 10)))
    assert (lay.t0, lay.t1) == ("2027-01-15", "2027-03-11")  # the last day is included
    assert lay.today_x is None and "chosen date window" in lay.today_note
    # the first tick is the window's edge; the partial first month is labelled only if it fits
    assert lay.months[0].x == pytest.approx(op.X0)
    assert [m.label for m in lay.months] == ["Jan", "Feb", "Mar"]
    assert all(op.X0 <= m.x <= op.X1 for m in lay.months)


def test_today_inside_the_window_is_drawn_and_outside_it_is_not() -> None:
    kept, _ = op.window_items(ITEMS, WIN)
    assert op.build_layout(kept, TODAY, "T", window=WIN).today_x is not None
    assert op.build_layout(kept, D(2027, 7, 1), "T", window=WIN).today_x is None


def test_a_straddling_bar_is_cut_at_the_edge_and_keeps_its_true_dates_in_its_label(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kept, _ = op.window_items(ITEMS, WIN)
    lay = op.build_layout(kept, TODAY, "T", window=WIN)
    by = {p.name: p for p in lay.items}
    assert by["Straddle left"].x0 == pytest.approx(op.X0)
    assert by["Straddle right"].x1 == pytest.approx(op.X1)
    # Re-derived on purpose (ADR-0545, D4, 2026-11-30): it pinned "Straddle right (9/1/27)", the
    # true FINISH; the label now carries both dates, and both are the item's TRUE dates — the
    # start that is drawn at the window's edge is not rewritten to the edge's date either.
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — the operator's ruling: the start date at
    # the bar's left end, the finish date at its right end, inside the bar where the chart has
    # no room beside it). These pinned ONE string each, "Straddle right (6/1/27 to 9/1/27)" and
    # "Straddle left (11/1/26 to 3/15/27)": the same two names and the same four TRUE dates are
    # now three runs per bar, and the date at the CUT edge is the one set inside the bar.
    right, left = by["Straddle right"], by["Straddle left"]
    assert (right.label, right.start_label, right.finish_label) == (
        "Straddle right",
        "6/1/27",
        "9/1/27",
    )
    assert (left.label, left.start_label, left.finish_label) == (
        "Straddle left",
        "11/1/26",
        "3/15/27",
    )
    assert (right.start_inside, right.finish_inside) == (False, True)  # cut at the RIGHT edge
    assert (left.start_inside, left.finish_inside) == (True, False)  # cut at the LEFT edge
    assert right.finish_anchor == "end" and right.finish_x == pytest.approx(op.X1 - 2)
    assert left.start_anchor == "start" and left.start_x == pytest.approx(op.X0 + 2)
    assert right.start_anchor == "end" and right.start_x == pytest.approx(right.x0 - 5)
    assert left.finish_anchor == "start" and left.finish_x == pytest.approx(left.x1 + 5)
    # a 3-pt bar at the chart's edge can hold no date and has no room beside it on that side:
    # the item is drawn exactly as 2.2 drew it (flag G2) — ONE label, both TRUE dates
    for name, label in (
        ("Ends on day one", "Ends on day one (10/1/26 \u2013 1/1/27)"),
        ("Starts on last day", "Starts on last day (6/30/27 \u2013 8/1/27)"),
    ):
        assert (by[name].label, by[name].start_label, by[name].finish_label) == (label, "", "")
    # ... and with the switch off every label is 2.2's one string, to the character
    with monkeypatch.context() as off:
        off.setattr(op, "DATE_RUNS", False)
        was = {p.name: p for p in op.build_layout(kept, TODAY, "T", window=WIN).items}
    assert was["Straddle right"].label == "Straddle right (6/1/27 \u2013 9/1/27)"
    assert was["Straddle left"].label == "Straddle left (11/1/26 \u2013 3/15/27)"
    assert not any(p.start_label or p.finish_label for p in was.values())
    for p in lay.items:
        assert op.X0 <= p.x0 <= p.x1 <= op.X1, p.name
    # a bar touching only the first day still draws its 3-pt floor INSIDE the chart
    assert by["Ends on day one"].x0 == pytest.approx(op.X0)
    assert by["Ends on day one"].x1 == pytest.approx(op.X0 + 3)
    assert by["Starts on last day"].x1 == pytest.approx(op.X1)
    cut_note = next(n for n in lay.notes if "cut at it" in n)
    for name in ("Straddle left", "Straddle right", "Ends on day one", "Starts on last day"):
        assert name in cut_note
    assert "Inside" not in cut_note


def test_build_layout_refuses_an_item_wholly_outside_its_window() -> None:
    with pytest.raises(ValueError, match="wholly outside"):
        op.build_layout(ITEMS, TODAY, "T", window=WIN)


def test_windowed_doc_names_every_omitted_item_and_the_excel_says_so() -> None:
    doc = op.OnePagerDoc("list.xlsx", "Sheet1", tuple(ITEMS), (), ())
    view, omitted = op.windowed_doc(doc, WIN)
    assert len(view.items) == 6 and len(omitted) == 2
    assert omitted[0] == "A · Before (6/1/26 to 12/31/26, row 2)"
    assert omitted[1] == "C · After (7/1/27, row 9)"
    same, none = op.windowed_doc(doc, None)
    assert same is doc and none == []
    ts = op.onepager_tableset(view, WIN, omitted)
    items_table, _, notes = ts.tables
    assert len(items_table.rows) == 6
    flat = [r[0] for r in notes.rows]
    assert flat[0].startswith("date window 2027-01-01 to 2027-06-30: 2 item(s)")
    assert "left off (outside the window): A · Before (6/1/26 to 12/31/26, row 2)" in flat
    assert op.subtitle_for(view, 3, TODAY, WIN).startswith(
        "Prepared 2027-03-01 · window 1/1/27 \u2013 6/30/27 · 6 items"
    )


#: The no-window layout of a fixed list, digested — first on the pristine tree (8c71c639), so
#: the window work left every existing slide byte-identical; RE-PINNED under ADR-0540, whose
#: full-page fill moved every row on purpose (a 13-pt cap became 100-pt rows on this list), so
#: the pin now holds the ADR-0540 geometry: any later change to the no-window slide must be
#: deliberate enough to re-pin this by hand. Re-pinned once more under ADR-0540's review: the
#: glyph cap (`GLYPH_MAX` — this 8-item list's 67-pt rows drew 45-pt bars, now 27) and the
#: per-diamond size and footnote line height the JSON now carries. Re-pinned under ADR-0541:
#: the red line is the DATA DATE (the caption reads `DATA DATE m/d/yy`, the legend `Data date
#: (m/d/yy)`) and its caption's baseline moved from 4.5 to 5.5 pt below the last band
#: (`TODAY_CAPTION_DY`) so its text box clears the band — the only two fields that moved.
#: Re-derived under ADR-0543, which RETIRED ADR-0540's fitting fields (``fit_notes``, the
#: footnote's five, ``gutter``): the digest below is the pristine tree's own (fac5773), computed
#: THERE with those seven fields stripped — so this pin still proves the geometry byte-identical,
#: not merely re-pinned to whatever the new tree emits (07483a31… with them, 64cac171… without).
#: Split under ADR-0544, which MOVED four fields of the Compare slide — ``label_w`` (a delta set in
#: a monospace face), ``badge_w`` / ``badge_x`` (a tag sized for it) and the summary strip's
#: ``lines`` / ``pt`` (wrapped for it) — and nothing else: the Timeline's digest is the pristine
#: tree's own (e75a751e, computed THERE), and so is the Compare's with those fields stripped
#: (``_MOVED_COMPARE_FIELDS``) — the pin still proves every other coordinate byte-identical. The
#: whole Compare digest is re-derived on the new tree (its pristine value was a379a17f…).
#:
#: RE-DERIVED TOGETHER, ON PURPOSE, under ADR-0545 (2026-11-30) — the operator's four asks move
#: these slides by design, and the diff of this test's two layouts against the pristine tree
#: (098b8b51, field by field) is exactly this, and nothing else:
#:
#: * D4 — every activity's ``label`` carries both dates, so ``label_w`` grew and, on the
#:   Timeline, two items took the next row (``row``; one swimlane's ``rows`` 2 -> 3), which
#:   moves ``row_h`` and every ``y`` / lane ``y0`` / ``y1`` under it;
#: * D3 — the Compare labels lost their ``delta`` run (``label_w`` shrank; one label that had
#:   been end-anchored now fits to the right: ``label_anchor`` / ``label_x``; ``badge_x``
#:   follows the text), the two move entries of the legend were reworded, and the summary
#:   boxes' ``lines`` gained one line per changed row;
#: * D6 — widths come from the committed advance tables, not 0.52 em (``label_w``, a legend
#:   entry's ``w`` and so the next entry's ``x``); the caption's zone is 6.3 pt, not 6.0
#:   (``lanes_y1``, ``today_label_y``, ``row_h``, every ``y``); ``clipped`` is gone;
#: * and the fields ADR-0545 ADDED: ``title_pt`` / ``title_lines`` / ``sub_pt`` /
#:   ``subtitle_lines`` / ``today_gaps`` / ``left_off``, per item ``lines`` / ``label_y`` /
#:   ``uid`` (and ``prior_name`` / ``prior_lane`` on the Compare slide).
#:
#: So the two ``_PRISTINE_*`` pins keep doing what they always did — proving a coordinate that
#: was NOT meant to move byte-identical to the pristine tree: each is the digest of the slide
#: with exactly the fields above stripped (``_MOVED_0545``), computed ON THE PRISTINE TREE
#: (098b8b51: the same ``_unmoved`` over that tree's own JSON) and reproduced by this one — every
#: shape's ``x0`` / ``x1``, the ghosts, the arrows' x, the months, the years, the timescale, the
#: chart's and the name column's edges, the legend's rows and size. The two whole-slide digests
#: are this tree's own (the Timeline's was 47b57449…, the Compare's 82570700…).
#:
#: THE COMPARE PINS RE-DERIVED ON PURPOSE (ADR-0545, review of 2026-12-01 — a label never stands
#: beside the PRIOR ghost). The Timeline's two pins did not move. On the Compare slide the diff
#: against the tree before that ruling (7f0b82c3, field by field) is ONE label and what follows
#: from it: the label of "After" (7/1/27 to 7/31/27) had no room right of its bar and was set
#: END-anchored left of its row — beside its ghost; it now stands on a row of its own under
#: its bar (``label_anchor`` / ``label_x`` / ``lines`` / ``label_y``), which gives its swimlane
#: a second row (``lanes[].rows`` 1 -> 2) and so moves ``row_h``, every ``y`` / ``arrow_y``, the
#: bands, the summary boxes and ``today_gaps``. Of those only ``lanes[].rows`` was still in the
#: stripped pin, so it joins ``_MOVED_0545`` and the pin is the digest of the PRISTINE tree's
#: slide (098b8b51) without it — 5b9ba075…, computed THERE, reproduced on 7f0b82c3 and here
#: (it was c3c19bff… with the field). The whole-slide digest was 303176e0….
#:
#: THE TWO WHOLE-SLIDE PINS RE-DERIVED ON PURPOSE (ADR-0545, review of 2026-12-01, V2's F3 / F4 /
#: F5 — the data-date caption clear of the legend, a year label clear of the data-date marker,
#: the legend's swimlane chips giving way before a row does). The diff against the tree before
#: (9d0e7da3, field by field, both slides) is: the caption's zone 6.3 -> 7.5, so ``lanes_y1``
#: 497.7 -> 496.5 and with it ``row_h``, every ``y`` / ``label_y`` / ``arrow_y``, the bands, the
#: summary boxes, ``today_gaps`` and ``today_label_y`` (503.2 -> 502.0); and two ADDED fields,
#: ``years[].label_x`` and ``legend_note`` (``""`` here). Every moved field was already in
#: ``_MOVED_0545``; the two added ones join it, and the two PRISTINE pins did NOT move — the
#: digests computed on the pristine tree (which carries neither field) are reproduced here.
#: The whole-slide digests were ad85f3d6… (Timeline) and 2e523bdf… (Compare).
#:
#: THE COMPARE WHOLE-SLIDE PIN RE-DERIVED ON PURPOSE (ADR-0545, the lead's finding of 2026-12-01 —
#: a label on rows of its own stands just under its shape's row, not a row pitch under it). The
#: diff against the tree before (4825d4ac, field by field, both slides) is ONE number: the
#: ``label_y`` of "After", the one label of these two slides on a row of its own — 471.639 (its
#: ``y`` 426.917 + the 44.722-pt row pitch) -> 452.757 (``y`` + 25.84: half the 27.2-pt bar, the
#: 3-pt label gap, the halo and rise of the 14-pt label). ``label_y`` was already in
#: ``_MOVED_0545``, so the two PRISTINE pins did NOT move, and neither did the Timeline's whole
#: digest (it has no such label). The Compare's whole-slide digest was eaf2aecd….
_PRISTINE_TIMELINE_DIGEST = "06a38ab1a44e8221e27e383a89012f5690b5493916e74b8ada4550b38d9c0f67"
_PRISTINE_COMPARE_STRIPPED_DIGEST = (
    "5b9ba0750f7271ca8c5064a545b78b96dfb5c342fc2c3d49627b478afeecae75"
)
_TIMELINE_DIGEST = "b2bd02efceb3f3613ddd624c94a4c45f5ab937ff9aff8288f945277cfd896353"
#: RE-PINNED for LODESTAR 2.6 (the operator's request of 2026-12-18: the CHANGE SUMMARY names each
#: task once, its start before its finish) — the Compare whole-slide digests, here and
#: ``_COMPARE_DIGEST_2_4`` below. Were 457ba689… / 752c773c…: measured 2026-12-19 on origin/main
#: 4dc85376 and on this tree, both switch states — the slide with ``summaries`` taken off is equal
#: on both (96dff811… off, e94b9c41… on); only the boxes' text moved. The pristine pins and the
#: Timeline's did not move.
_COMPARE_DIGEST = "a775a489dd68928bb99c284c21d0bd5790ae5a364c3fbc4246a05a2d473ba436"
#: LODESTAR 2.4 (D1, 2026-12-02) — DATES AT THE BAR, behind ``reports.onepager.DATE_RUNS``.
#: THE FOUR PINS ABOVE DID NOT MOVE. They are 2.2's slides, and the test below reproduces them
#: with the switch OFF and the keys the unit added taken off — ten on every item and, since
#: D1c, one on the slide (``reports.onepager.ADDED_2_4``, each at a default that draws
#: nothing): "with the switch off
#: every layout equals main's, key for key" — on this list here, on the whole seeded population
#: against a pristine checkout in ``test_onepager_date_runs.py``. (Until 2026-12-02 the test
#: digested the slides as built by default; with the switch on those are no longer 2.2's.)
#:
#: With the switch ON (the default) the two slides move ON PURPOSE. The two whole-slide digests
#: below are this tree's own, and the diff against the switch-off slides, field by field, is
#: TYPED (``_MOVED_2_4``) and ASSERTED by
#: ``test_with_the_dates_at_the_bar_the_slides_move_only_where_the_ruling_moves_them``:
#:
#: * every bar's ``label`` is its name alone, so ``label_w`` shrank and ``label_x`` follows the
#:   date the name now stands after (on Compare ``badge_x`` follows the text); the two dates
#:   are the ``ADDED_2_4`` keys;
#: * on the Timeline three names now stand INSIDE their bars and one changed sides (``inside``,
#:   ``label_anchor``), and two items took another row (``row``; one swimlane's ``rows`` 2 -> 3,
#:   another's 3 -> 2 — seven rows as before, so ``row_h`` did not move), which moves ``y`` /
#:   ``label_y``, two bands (``y0`` / ``y1``) and ``today_gaps``;
#: * NO SHAPE MOVED along x on either slide — every ``x0`` / ``x1``, the ghosts, the arrows and
#:   the timescale are 2.2's: the Compare slide's stripped pristine pin holds with the switch
#:   ON as well (asserted), and on the Timeline nothing outside the fields listed differs.
#:
#: MOVED BY NAME (D1c, 2026-12-02): the two whole-slide digests were ee1fbcb0671f… / 03bb4fb153fc…;
#: the slide itself now says its dates are at the bar (``"date_runs": true``, flag G20 —
#: ``reports.onepager.ADDED_2_4_SLIDE``). Taken off, each slide is the old pin exactly
#: (checked when the pins moved) — the name's air and ruling 5 move nothing on these two slides.
_TIMELINE_DIGEST_2_4 = "e6ec9897187cb1f57df946411644b2947a30d883cfcc69665e170ecbfef95385"
_COMPARE_DIGEST_2_4 = "44bf203bf1ca1e3244f5c73de7eed2e81bd08b7f08578e55280bec5f1dea0c07"
#: What the switch moves on these two slides beside the ``ADDED_2_4`` keys themselves, by level
#: (``""``: the slide's own fields) — and nothing else.
_MOVED_2_4: dict[str, dict[str, list[str]]] = {
    "timeline": {
        "": ["today_gaps"],
        "items": ["inside", "label", "label_anchor", "label_w", "label_x", "label_y", "row", "y"],
        "lanes": ["rows", "y0", "y1"],
    },
    "compare": {"items": ["badge_x", "label", "label_w", "label_x"]},
}
#: What ADR-0545 moved or added, per slide and level (see above) — stripped for the two
#: pristine pins. ``clipped`` is listed because the pristine JSON still carries it.
_ADDED_0545 = (
    "title_pt",
    "title_lines",
    "sub_pt",
    "subtitle_lines",
    "today_gaps",
    "left_off",
    "legend_note",
)
_MOVED_0545: dict[str, dict[str, tuple[str, ...]]] = {
    "timeline": {
        "": ("lanes_y1", "row_h", "today_label_y", *_ADDED_0545),
        "items": ("clipped", "label", "label_w", "row", "y", "lines", "label_y", "uid"),
        "lanes": ("rows", "y0", "y1"),
        "legend": ("w", "x"),
        "years": ("label_x",),
    },
    "compare": {
        "": ("lanes_y1", "row_h", "today_label_y", *_ADDED_0545),
        "items": (
            "clipped",
            "label",
            "label_w",
            "label_x",
            "label_anchor",
            "delta",
            "badge_x",
            "arrow_y",
            "y",
            "lines",
            "label_y",
            "uid",
            "prior_name",
            "prior_lane",
        ),
        "lanes": ("rows", "y0", "y1"),
        "legend": ("label", "w", "x"),
        "summaries": ("lines", "y0", "y1"),
        "years": ("label_x",),
    },
}


def _digest(obj: object) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


#: ADR-0539 ADDED fields — each item's link key, the drawn links, their notes and the status
#: column's letter — and ADR-0544's per-item ``kind`` / ``prob`` / ``impact`` (a risk's marks,
#: ``"item"`` / ``""`` / ``""`` on every item here). Stripped before the pristine digest so the
#: pin keeps proving what it always proved (every slide's GEOMETRY is byte-identical) instead of
#: being re-pinned blind; the new fields have their own tests (tests/reports/test_onepager_links.py,
#: tests/reports/test_onepager_risks_layout.py).
_ADDED_LAYOUT_FIELDS = ("links", "link_notes", "status_label")
#: LODESTAR 2.5 (D2a) adds ``ADDED_2_5_ITEMS`` — the finished part, its x, the slack run and the
#: done part (None / "" on every item here: no percent, no target); its own tests are
#: tests/reports/test_onepager_progress_layout.py.
_ADDED_ITEM_FIELDS = ("key", "kind", "prob", "impact", *op.ADDED_2_5_ITEMS)


def _pristine(layout: dict) -> dict:
    out = {k: v for k, v in layout.items() if k not in _ADDED_LAYOUT_FIELDS}
    out["items"] = [
        {k: v for k, v in it.items() if k not in _ADDED_ITEM_FIELDS} for it in layout["items"]
    ]
    return out


def _unmoved(layout: dict, slide: str) -> dict:
    """The slide without the fields ADR-0545 moved or added (``_MOVED_0545``): what must still
    be the pristine tree's, to the byte."""
    moved = _MOVED_0545[slide]
    out = {k: v for k, v in layout.items() if k not in moved[""]}
    for level, fields in moved.items():
        if level:
            out[level] = [{k: v for k, v in e.items() if k not in fields} for e in layout[level]]
    return out


def _digest_slides() -> tuple[dict, dict]:
    lay = op.build_layout(ITEMS, TODAY, "T", "S")
    prior = op.OnePagerDoc("p.xlsx", "S", tuple(ITEMS), (), ())
    moved = tuple(
        op.OnePagerItem(i.lane, i.name, i.start, i.finish + dt.timedelta(days=30), i.row)
        for i in ITEMS
    )
    cd = oc.compare_onepager_docs(prior, op.OnePagerDoc("c.xlsx", "S", moved, (), ()))
    cl = oc.build_compare_layout(cd, TODAY, "T", "S")
    return _pristine(op.layout_json(lay)), _pristine(oc.compare_layout_json(cl))


def _without_2_4(layout: dict) -> dict:
    """The slide without the keys LODESTAR 2.4 added — to its items and to the slide itself
    (``ADDED_2_4``: since D1c, 2026-12-02, the slide's own ``date_runs`` too)."""
    out = {k: v for k, v in layout.items() if k not in op.ADDED_2_4}
    out["items"] = [
        {k: v for k, v in it.items() if k not in op.ADDED_2_4} for it in layout["items"]
    ]
    return out


def _fields_that_differ(a: dict, b: dict) -> dict[str, list[str]]:
    """``{level: [field, ...]}`` — every field whose value differs between two slides' JSON:
    ``""`` holds the slide's own fields (a list that is not a list of records counts whole)."""
    out: dict[str, list[str]] = {}
    for key in sorted(set(a) | set(b)):
        va, vb = a.get(key), b.get(key)
        if va == vb:
            continue
        records = (
            isinstance(va, list)
            and isinstance(vb, list)
            and len(va) == len(vb)
            and all(isinstance(e, dict) for e in [*va, *vb])
        )
        if not records:
            out.setdefault("", []).append(key)
            continue
        out[key] = sorted(
            {
                f
                for ea, eb in zip(va, vb, strict=True)
                for f in set(ea) | set(eb)
                if ea.get(f) != eb.get(f)
            }
        )
    return out


@pytest.mark.usefixtures("as_2_8_1")
def test_without_a_window_the_slides_are_the_pristine_slides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """2.2's four pins, unmoved: the slides with ``DATE_RUNS`` off, less the ``ADDED_2_4`` keys
    (see the note above ``_TIMELINE_DIGEST_2_4``)."""
    monkeypatch.setattr(op, "DATE_RUNS", False)
    timeline, compare = _digest_slides()
    for slide in (timeline, compare):  # the ten new keys are there, and they draw nothing ...
        assert all(set(op.ADDED_2_4_ITEMS) <= set(it) for it in slide["items"])
        assert not any(it[key] for it in slide["items"] for key in op.ADDED_2_4_ITEMS)
        assert slide["date_runs"] is False  # ... and the slide says its dates are not at the bar
    timeline, compare = _without_2_4(timeline), _without_2_4(compare)
    assert _digest(_unmoved(timeline, "timeline")) == _PRISTINE_TIMELINE_DIGEST
    assert _digest(_unmoved(compare, "compare")) == _PRISTINE_COMPARE_STRIPPED_DIGEST
    assert _digest(timeline) == _TIMELINE_DIGEST
    assert _digest(compare) == _COMPARE_DIGEST


@pytest.mark.usefixtures("as_2_8_1")
def test_with_the_dates_at_the_bar_the_slides_move_only_where_the_ruling_moves_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The same two slides with the switch ON (the default): pinned whole, and held field by
    field to the switch-off slides — what differs is exactly ``_MOVED_2_4`` and the new keys."""
    assert op.DATE_RUNS is True
    on_timeline, on_compare = _digest_slides()
    with monkeypatch.context() as off:
        off.setattr(op, "DATE_RUNS", False)
        off_timeline, off_compare = _digest_slides()
    assert _digest(on_timeline) == _TIMELINE_DIGEST_2_4
    assert _digest(on_compare) == _COMPARE_DIGEST_2_4
    for slide, off_slide, on_slide in (
        ("timeline", off_timeline, on_timeline),
        ("compare", off_compare, on_compare),
    ):
        moved = _fields_that_differ(_without_2_4(off_slide), _without_2_4(on_slide))
        assert moved == _MOVED_2_4[slide], slide
        # ... and the new keys do carry runs: a start and a finish date on the same items
        dated = [it["name"] for it in on_slide["items"] if it["start_label"]]
        assert len(dated) >= 5 and dated == [
            it["name"] for it in on_slide["items"] if it["finish_label"]
        ]
    # no shape moved: the Compare slide's pristine pin (its labels stripped) holds here too
    stripped = _digest(_unmoved(_without_2_4(on_compare), "compare"))
    assert stripped == _PRISTINE_COMPARE_STRIPPED_DIGEST


def test_the_pristine_pins_still_cover_every_shapes_x_and_the_timescale() -> None:
    """The stripped pins are not stripped to nothing: what ADR-0545 was NOT meant to move is
    still in them — and a moved coordinate there turns the pin red (the mutation below)."""
    timeline, compare = _digest_slides()
    kept = _unmoved(compare, "compare")
    assert {"x0", "x1", "ghost_x0", "ghost_x1", "arrow_x0", "arrow_x1"} <= set(kept["items"][0])
    assert {"months", "years", "t0", "t1", "x0", "x1", "lane_col_x1", "legend_pt"} <= set(kept)
    assert {"x0", "x1", "label_x", "label_anchor", "done_x"} <= set(
        _unmoved(timeline, "timeline")["items"][0]
    )
    nudged = json.loads(json.dumps(timeline))
    nudged["items"][3]["x0"] += 0.001
    assert _digest(_unmoved(nudged, "timeline")) != _PRISTINE_TIMELINE_DIGEST
    nudged = json.loads(json.dumps(compare))
    nudged["months"][2]["x"] += 0.001
    assert _digest(_unmoved(nudged, "compare")) != _PRISTINE_COMPARE_STRIPPED_DIGEST


# ── the compare slide ─────────────────────────────────────────────────────────────────────────


def _cmp(prior: list[op.OnePagerItem], current: list[op.OnePagerItem]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(
        op.OnePagerDoc("p.xlsx", "S", tuple(prior), (), ()),
        op.OnePagerDoc("c.xlsx", "S", tuple(current), (), ()),
    )


PRIOR = [
    _item("Slipped out", D(2027, 4, 1), D(2027, 5, 1)),  # current 8/1: out of the window
    _item("Slipped in", D(2026, 9, 1), D(2026, 11, 1)),  # prior outside, current inside
    _item("MS out", D(2027, 6, 1), D(2027, 6, 1)),  # a milestone that slipped out
    _item("Far past", D(2026, 1, 1), D(2026, 2, 1)),  # both sides outside: omitted
    _item("Unchanged", D(2027, 2, 1), D(2027, 3, 1)),
    _item("Gone", D(2027, 2, 10), D(2027, 2, 20)),  # removed, inside
    _item("Gone early", D(2026, 2, 10), D(2026, 2, 20)),  # removed, outside: omitted
]
CURRENT = [
    _item("Slipped out", D(2027, 4, 1), D(2027, 8, 1)),
    _item("Slipped in", D(2027, 1, 20), D(2027, 2, 15)),
    _item("MS out", D(2027, 9, 1), D(2027, 9, 1)),
    _item("Far past", D(2026, 1, 1), D(2026, 3, 1)),
    _item("Unchanged", D(2027, 2, 1), D(2027, 3, 1)),
    _item("New late", D(2027, 12, 1), D(2027, 12, 1)),  # new, outside: omitted
]


def test_a_row_stays_when_its_prior_or_its_current_position_touches_the_window() -> None:
    full = _cmp(PRIOR, CURRENT)
    view, omitted = oc.window_compare(full, WIN)
    names = {r.name for r in view.rows}
    assert names == {"Slipped out", "Slipped in", "MS out", "Unchanged", "Gone"}
    assert len(omitted) == 3
    assert any(o.startswith("A · Far past — slipped (prior") for o in omitted)
    assert any(o.startswith("A · New late — new (current 12/1/27)") for o in omitted)
    # the counts are the window's, recounted — not the full comparison's
    assert (full.totals.slipped, view.totals.slipped) == (4, 3)
    assert (full.totals.removed, view.totals.removed) == (2, 1)
    assert view.totals.new == 0 and full.totals.new == 1
    assert [s.slipped for s in view.lanes] == [3]
    assert oc.window_compare(full, None) == (full, [])


def test_the_compare_slide_cuts_at_the_edge_and_runs_an_arrow_out_of_the_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    view, _ = oc.window_compare(_cmp(PRIOR, CURRENT), WIN)
    lay = oc.build_compare_layout(view, TODAY, "T", window=WIN)
    by = {p.name: p for p in lay.items}
    out = by["Slipped out"]
    assert out.x1 == pytest.approx(oc.X1)  # the current bar is cut at the right edge
    assert out.arrow_x1 == pytest.approx(oc.X1)  # its arrow runs to the edge
    # ...and its move keeps the true figure — in the CHANGE SUMMARY since ADR-0545 (the label
    # carried it as ``delta == "+92 cal d"``; re-derived 2026-11-30).
    # MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02): ``label`` was ONE string, "Slipped out
    # (4/1/27 to 8/1/27)". The same name and the same two TRUE current dates are three runs —
    # the start date beside the bar, the finish date (the bar is cut at the window's edge, the
    # chart has no room beyond it) INSIDE the bar's right end.
    assert out.delta == "" and out.label == "Slipped out"
    assert (out.start_label, out.finish_label) == ("4/1/27", "8/1/27")
    assert (out.start_inside, out.finish_inside) == (False, True)
    assert out.start_anchor == "end" and out.start_x == pytest.approx(out.x0 - 5)
    assert out.finish_anchor == "end" and out.finish_x == pytest.approx(oc.X1 - 2)
    with monkeypatch.context() as off:  # the switch off: 2.2's one string, to the character
        off.setattr(op, "DATE_RUNS", False)
        was = oc.build_compare_layout(view, TODAY, "T", window=WIN)
    old = next(p for p in was.items if p.name == "Slipped out")
    assert (old.label, old.start_label, old.finish_label) == (
        "Slipped out (4/1/27 \u2013 8/1/27)",
        "",
        "",
    )
    assert "Slipped out: finish +92 cal d" in " ".join(lay.summaries[0].lines)
    ms = by["MS out"]
    assert ms.x0 is None and ms.ghost_x0 is not None  # the current diamond is off the slide
    assert ms.arrow_x1 == pytest.approx(oc.X1) and ms.arrow_x0 == pytest.approx(ms.ghost_x0)
    slip_in = by["Slipped in"]
    assert slip_in.ghost_x0 is None and slip_in.x0 is not None  # the prior bar is off the slide
    assert slip_in.arrow_x0 == pytest.approx(oc.X0)
    for p in lay.items:
        for x in (p.x0, p.x1, p.ghost_x0, p.ghost_x1, p.arrow_x0, p.arrow_x1):
            assert x is None or oc.X0 <= x <= oc.X1, p.name
    note = next(n for n in lay.notes if "run past the date window" in n)
    assert "Slipped out (slipped)" in note and "Unchanged" not in note
    assert (lay.t0, lay.t1) == ("2027-01-01", "2027-07-01")


def test_build_compare_layout_refuses_a_row_wholly_outside_its_window() -> None:
    with pytest.raises(ValueError, match="wholly outside"):
        oc.build_compare_layout(_cmp(PRIOR, CURRENT), TODAY, "T", window=WIN)


def test_the_compare_excel_states_the_window_and_names_every_row_it_left_off() -> None:
    view, omitted = oc.window_compare(_cmp(PRIOR, CURRENT), WIN)
    ts = oc.compare_tableset(view, WIN, omitted)
    rows = {t.title: t for t in ts.tables}
    assert len(ts.tables[0].rows) == 5
    notes = [r[0] for r in rows["Notes"].rows]
    assert any(n.startswith("date window 2027-01-01 to 2027-06-30: 3 item(s)") for n in notes)
    assert sum(n.startswith("left off (outside the window): ") for n in notes) == 3
    assert oc.compare_subtitle(view, TODAY, WIN).count("window 1/1/27 \u2013 6/30/27") == 1


def test_a_bar_filling_the_window_carries_its_label_on_the_bar_not_over_the_lane_names(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rendered 2026-09-24: an UNCHANGED bar spanning the whole window had its label end-anchored
    left of the chart, over the swimlane names ("Overall GTA Window" over "BobbySon"). With a
    window, a row whose ghost and arrow are off the slide — or whose shapes leave no room outside
    — carries its label on its solid bar when it fits.

    MOVED BY NAME (LODESTAR 2.4, D1, 2026-12-02 — dates at the bar): the name began at
    ``X0 + 2``, the bar's own left pad. A bar that fills the window has no chart room beside
    either end, so BOTH its dates are now set inside it — the start date at ``X0 + 2``, the
    finish date ending at ``X1 - 2`` — and its name begins 4 pt after the start date. The date
    widths are typed here from the committed advance table of the label face, not read from
    the layout: a digit is 0.600 em and a slash 0.383 em, so at 14 pt "6/10/26" (5 digits, 2
    slashes) is 52.724 pt and "5/1/26" (4 and 2) is 44.324 pt. With the switch off the name is
    back at ``X0 + 2`` (the pin as it stood)."""
    start_w = {"Overall GTA Window": 52.724, "Long slip": 44.324}
    finish_w = {"Overall GTA Window": 52.724, "Long slip": 44.324}  # "6/22/28", "2/1/28"
    prior = [
        _item("Overall GTA Window", D(2026, 6, 10), D(2028, 6, 22)),
        _item("Long slip", D(2026, 5, 1), D(2027, 12, 1)),
    ]
    current = [
        _item("Overall GTA Window", D(2026, 6, 10), D(2028, 6, 22)),
        _item("Long slip", D(2026, 5, 1), D(2028, 2, 1)),
    ]
    view, _ = oc.window_compare(_cmp(prior, current), WIN)
    lay = oc.build_compare_layout(view, TODAY, "T", window=WIN)
    by = {p.name: p for p in lay.items}
    for name in ("Overall GTA Window", "Long slip"):
        p = by[name]
        # ``clipped`` is gone (ADR-0545: a label is never clipped, so there is nothing to flag);
        # what it stood for is asserted outright — the label lies inside the chart, on its bar
        assert p.inside and p.x0 is not None and p.x1 is not None, name
        assert p.x0 <= p.label_x and p.label_x + p.label_w <= p.x1 <= oc.X1, name
        assert (p.start_inside, p.finish_inside) == (True, True), name
        assert p.start_anchor == "start" and p.start_x == pytest.approx(oc.X0 + 2), name
        assert p.finish_anchor == "end" and p.finish_x == pytest.approx(oc.X1 - 2), name
        assert p.label_anchor == "start", name
        assert p.label_x == pytest.approx(oc.X0 + 2 + start_w[name] + 4), name
        # the name ends at least 4 pt before the finish date begins
        assert p.label_x + p.label_w <= oc.X1 - 2 - finish_w[name] - 4 + 1e-6, name
    with monkeypatch.context() as off:  # the switch off: the pin as it stood in 2.2
        off.setattr(op, "DATE_RUNS", False)
        was = oc.build_compare_layout(view, TODAY, "T", window=WIN)
    for p in was.items:
        assert p.inside and p.label_anchor == "start", p.name
        assert p.label_x == pytest.approx(oc.X0 + 2) and not p.start_label, p.name
    # without a window an unchanged row keeps the ADR-0526 rule — a row with a prior side takes
    # its label OUTSIDE its bar — wherever a side of the row has the room for it.
    # Re-derived on purpose (ADR-0545, D6, 2026-11-30): this pinned ``not inside`` for "Overall
    # GTA Window" itself, whose two-year bar leaves room on NEITHER side: the old rule then ran
    # its label left, off the chart and over the swimlane names (``clipped``) — without a window
    # too. It now sits on its bar there as well; the ADR-0526 rule is pinned on a row with room.
    steady = _item("Short steady", D(2027, 2, 1), D(2027, 3, 1))
    plain = oc.build_compare_layout(_cmp([*prior, steady], [*current, steady]), TODAY, "T")
    by = {p.name: p for p in plain.items}
    assert not by["Short steady"].inside and by["Short steady"].label_anchor == "start"
    wide = by["Overall GTA Window"]
    assert wide.inside and wide.x0 <= wide.label_x and wide.label_x + wide.label_w <= wide.x1
    for p in plain.items:  # and no label of the slide leaves the chart, on either side
        left = p.label_x - p.label_w if p.label_anchor == "end" else p.label_x
        assert plain.x0 - 1 <= left and left + p.label_w <= plain.x1 + 1, p.name


def test_an_edge_month_sliver_is_labelled_only_as_its_visible_part_allows() -> None:
    """Mutation battery 2026-09-24 (M8a / M9 survived a 55-day window): on a multi-year window the
    first and last months are ~9-pt slivers. Each is labelled only as its VISIBLE part allows (a
    letter, never 'Jan') and every label sits inside its own visible slice, inside the chart."""
    win = (D(2026, 1, 20), D(2028, 12, 10))
    only = [_item("x", D(2027, 1, 1), D(2027, 2, 1))]
    lay = op.build_layout(only, D(2027, 1, 1), "T", window=win)
    ms = lay.months
    assert len(ms) == 36
    assert (ms[0].label, ms[1].label, ms[-2].label, ms[-1].label) == ("J", "Feb", "Nov", "D")
    edges = [m.x for m in ms] + [op.X1]
    for m, right in zip(ms, edges[1:], strict=True):
        assert m.x <= m.label_x <= right, m
        assert m.label_x == pytest.approx((m.x + right) / 2)
