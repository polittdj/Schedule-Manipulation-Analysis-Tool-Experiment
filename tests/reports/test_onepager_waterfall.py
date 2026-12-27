"""The waterfall (LODESTAR 2.9, R-A193-1, 2, 21 and 22): the order of a swimlane's tasks, how many
stand on a row, and where a flagged summary bar stands.

The operator, 2026-12-22 and 23: a swimlane reads "like a waterfall", earliest finish first; one
task per row, "but for long lists I don't care if you put two per row"; a flagged summary may not
stand below its own tasks. Every rule is judged from the SOURCE — dates typed here, or the file's
own XML (its ``OutlineNumber``, which the program never reads) — against what the PowerPoint, the
PDF or the layout shows. No test here uses ``as_2_8_1``: this module is the partner of every byte
pin that does (``tests/conftest.py``), and each rule has a mutant that turns it red by name.
"""

from __future__ import annotations

import datetime as dt
import gzip
import re
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import replace
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

from reports import deck_oracle as do
from reports import deck_population as pop
from reports import test_onepager_schedule_tables as schedule_tables
from reports.deck_population import outline_of
from reports.test_onepager_lane_grounds import _pdf_ops, _pptx_shapes
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.pdf import render_onepager_compare_pdf, render_onepager_pdf
from schedule_forensics.reports.pptx import render_onepager_compare_pptx, render_onepager_pptx
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

D = dt.date
TODAY = D(2026, 4, 1)
GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"


# ── the order, read back out of the files ─────────────────────────────────────────────────────

#: One swimlane, in SHEET order, and the order its rows must read in: earliest finish first; two
#: that finish together, the earlier start first; two alike in both, the sheet's row. The start
#: order (2.8.1's) is another one: Long first.
ROWS = (
    ("Long", D(2026, 1, 5), D(2026, 9, 30)),
    ("Twin two", D(2026, 5, 4), D(2026, 7, 31)),
    ("Late mark", D(2026, 9, 30), D(2026, 9, 30)),
    ("Early", D(2026, 2, 2), D(2026, 3, 31)),
    ("Twin one", D(2026, 5, 4), D(2026, 7, 31)),
    ("Wide", D(2026, 1, 12), D(2026, 7, 31)),
)
READS = ["Early", "Wide", "Twin two", "Twin one", "Long", "Late mark"]


def _item(name: str, start: dt.date, finish: dt.date, row: int, **kw: Any) -> op.OnePagerItem:
    return op.OnePagerItem(kw.pop("lane", "Lane"), name, start, finish, row, None, **kw)


def _hand() -> list[op.OnePagerItem]:
    return [_item(name, a, b, n) for n, (name, a, b) in enumerate(ROWS, start=2)]


def _doc(items: Sequence[op.OnePagerItem], source: str = "list.xlsx") -> op.OnePagerDoc:
    return op.OnePagerDoc(source, "Sheet", tuple(items), (), ())


def _shapes_down(data: bytes, names: Sequence[str]) -> list[str]:
    """The items of a PowerPoint slide, top to bottom, by where their shapes stand."""
    tops = {}
    for name, _colour, (_x, y, _w, h) in _pptx_shapes(data):
        kind, _, what = name.partition(": ")
        if kind in ("Activity", "Milestone", "Prior") or kind.startswith("Ghost"):
            tops.setdefault(what, y + h / 2)
    return sorted(names, key=lambda n: tops[n])


def _words_down(data: bytes, names: Sequence[str]) -> list[str]:
    """The items of a PDF page, top to bottom, by where their names are set."""
    tops = {}
    for y, text in re.findall(
        r"1 0 0 1 [\d.]+ ([\d.]+) Tm [^(]*\(((?:\\.|[^)])*)\) Tj", _pdf_ops(data)
    ):
        for name in names:
            if text == name or text.startswith(f"{name} \\("):
                tops[name] = 540 - float(y)
    return sorted(names, key=lambda n: tops[n])


def _rows_down(lay: Any) -> list[str]:
    return [i.name for i in sorted(lay.items, key=lambda i: (i.lane, i.y))]


def test_a_timeline_reads_in_finish_order_in_the_powerpoint_the_pdf_and_the_layout() -> None:
    lay = op.build_deck(_hand(), TODAY, "T").pages[0]
    assert _shapes_down(render_onepager_pptx(lay, marking="CUI", source="s"), READS) == READS
    assert _words_down(render_onepager_pdf(lay, marking="CUI", source="s"), READS) == READS
    assert _rows_down(lay) == READS
    assert sorted(i.row for i in lay.items) == [0, 1, 2, 3, 4, 5]  # and one task to a row


def test_the_order_does_not_depend_on_the_order_of_the_list_but_for_a_tie() -> None:
    """Total and deterministic: two rows alike in both dates keep their ROW's order, however the
    list is handed over."""
    for turned in (list(reversed(_hand())), _hand()[3:] + _hand()[:3]):
        assert _rows_down(op.build_deck(turned, TODAY, "T").pages[0]) == READS


#: A pair: ``(name, prior dates, current dates)`` — a REMOVED row has no current ones.
PAIR = (
    ("Slipped", (D(2026, 2, 2), D(2026, 3, 31)), (D(2026, 2, 2), D(2026, 8, 31))),
    ("Same", (D(2026, 1, 5), D(2026, 6, 30)), (D(2026, 1, 5), D(2026, 6, 30))),
    ("Gone", (D(2026, 1, 5), D(2026, 5, 29)), None),
    ("Gone with same", (D(2026, 1, 5), D(2026, 6, 30)), None),
    ("New", None, (D(2026, 5, 4), D(2026, 5, 15))),
)
#: By the finish each label states: a REMOVED row's is its prior one, and it stands after a current
#: row of the same dates.
PAIR_READS = ["New", "Gone", "Same", "Gone with same", "Slipped"]


def _pair(rows: Sequence[Any] = PAIR) -> oc.CompareDoc:
    sides: list[op.OnePagerDoc] = []
    for side in (1, 2):
        items = [_item(r[0], *r[side], n) for n, r in enumerate(rows, start=2) if r[side]]
        sides.append(_doc(items, f"{side}.xlsx"))
    return oc.compare_onepager_docs(*sides)


def test_a_comparison_reads_in_the_order_of_the_finish_each_label_states() -> None:
    lay = oc.build_compare_deck(_pair(), TODAY, "T").pages[0]
    assert _rows_down(lay) == PAIR_READS
    pdf = render_onepager_compare_pdf(lay, marking="CUI", source="s")
    assert _words_down(pdf, PAIR_READS) == PAIR_READS
    pptx = render_onepager_compare_pptx(lay, marking="CUI", source="s")
    solid = [n for n in PAIR_READS if not n.startswith("Gone")]
    assert _shapes_down(pptx, solid) == solid


def test_mutation_the_order_of_2_8_1_is_caught_on_both_slides(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """2.8.1's key — the START first — put back in the one place either slide's order comes from."""
    monkeypatch.setattr(op, "turn_key", lambda turn: turn)
    lay = op.build_deck(_hand(), TODAY, "T").pages[0]
    assert _rows_down(lay) == ["Long", "Wide", "Early", "Twin two", "Twin one", "Late mark"]
    assert _shapes_down(render_onepager_pptx(lay, marking="CUI", source="s"), READS) != READS
    assert _rows_down(oc.build_compare_deck(_pair(), TODAY, "T").pages[0]) != PAIR_READS


# ── the operator's files ──────────────────────────────────────────────────────────────────────


@cache
def _xml(name: str) -> bytes:
    path = GOLDEN / name
    data = path.read_bytes()
    return gzip.decompress(data) if name.endswith(".gz") else data


@cache
def _file(name: str) -> sr.Schedule:
    return sr.read_mspdi(_xml(name), name)


@cache
def _outline(name: str) -> dict[str, tuple[str, ...]]:
    """Whose summary is whose, by the file's own ``OutlineNumber``."""
    return outline_of(_xml(name))


LTF, LTF2 = (f"fuse_ltf/Large_Test_File{n}.mspdi.xml.gz" for n in ("", "2"))
HARD = "fuse_hardfile/Hard_File.mspdi.xml.gz"


@cache
def _tasks(name: str, include: str, lane: str = "Event") -> op.OnePagerDoc:
    """The tasks a file flags, by the ALIAS its author gave the two fields (``std:`` a standard
    field) — the document the program itself makes."""
    schedule = _file(name)

    def key(words: str) -> str:
        if words.startswith("std:"):
            return words
        return next(f.key for f in schedule.fields if f.alias == words)

    mapping = sr.FieldMapping(lane=key(lane), include=key(include), extras=())
    return ls.document(schedule, mapping, source=name, digest=name)


def _case(item: op.OnePagerItem) -> do.CaseItem:
    return (item.lane, item.name, item.start.isoformat(), item.finish.isoformat(), "row")


def _expect(doc: op.OnePagerDoc, outline: dict[str, tuple[str, ...]]) -> do.DeckExpect:
    by = {i.uid: _case(i) for i in doc.items}
    pairs = [(by[up], by[u]) for u in by for up in outline[u] if up in by]
    return do.DeckExpect(
        items=tuple(by.values()),
        lanes=tuple(dict.fromkeys(i.lane for i in doc.items)),
        title="T",
        extras=(),
        unselected=(),
        links=(),
        old_left_off=(),
        old_layout_json=None,
        old_label_pt=0.0,
        at_the_floor=False,
        summaries=tuple(pairs),
    )


def _judged(deck: op.Deck, expect: do.DeckExpect) -> Counter[str]:
    """The oracle's three rules of the waterfall on a real deck."""
    d = do._Deck(op.deck_json(deck), expect)
    for rule in (do._d09_split_order, do._d21_row_order, do._d22_summary_below):
        rule(d)
    return Counter(f.kind for f in d.out)


def _build(doc: op.OnePagerDoc) -> op.Deck:
    return op.build_deck(doc.items, D(2025, 2, 7), "T", derived=doc.derived)


def _shared(deck: op.Deck) -> int:
    """How many rows of the deck hold more than one item."""
    held = Counter((k, i.lane, i.row) for k, p in enumerate(deck.pages) for i in p.items)
    return sum(n > 1 for n in held.values())


@pytest.mark.parametrize(
    "name",
    sorted(
        str(p.relative_to(GOLDEN))
        for p in GOLDEN.rglob("*.mspdi.xml*")
        if p.suffix in (".xml", ".gz")
    ),
)
def test_every_tasks_summary_is_the_one_the_files_outline_number_names(name: str) -> None:
    """``OnePagerItem.parent`` on every committed file, all active tasks drawn and again with every
    second summary not drawn (the chain is then looked through them)."""
    schedule, outline = _file(name), _outline(name)
    flagged = {task.uid for task in schedule.tasks if task.active and task.uid}
    summaries = [t.uid for t in schedule.tasks if t.summary and t.uid]
    for drawn in (flagged, flagged - set(summaries[::2])):
        got = ls._summaries(schedule, drawn)
        assert {str(u): up for u, up in got.items()} == {
            u: near
            for u, over in outline.items()
            if (near := next((up for up in over if int(up) in drawn), ""))
        }
    assert summaries, name


# ── one task per row, two on a long list ──────────────────────────────────────────────────────

#: Each real list: the file, its include flag, the swimlane field; then ``(slides, label size)`` at
#: ONE task per row, of the deck as drawn, and how many a row it takes. Measured 2026-12-23.
LISTS = {
    # lead note: 5.72 until LODESTAR 2.10, whose % complete after a name takes room (R-A195-25)
    "one slide, larger type: 46 tasks": (LTF, "Plng Pkg", (1, 5.0), (1, 5.45), 2),
    "one slide, no gain: 39 tasks": (LTF, "90Day", (1, 5.98), (1, 5.98), 1),
    "a slide saved: 75 tasks": (LTF, "Honeycutt", (2, 6.0), (1, 5.0), 2),
    "a slide saved: 185 tasks": (LTF, "Handoff", (4, 5.0), (3, 5.0), 2),
}


@pytest.mark.parametrize("which", list(LISTS))
def test_two_tasks_share_a_row_only_for_a_gain(which: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """R-A193-21: one per row, unless that needs more slides, or type under 7 pt, AND two per row
    then takes fewer slides, or as many at a larger type."""
    name, include, strict, drawn, per_row = LISTS[which]
    doc = _tasks(name, include)
    deck = _build(doc)
    assert (len(deck.pages), round(deck.size[1], 2)) == drawn
    assert deck.per_row == per_row and bool(_shared(deck)) == (per_row > 1)
    assert _judged(deck, _expect(doc, _outline(name))) == Counter()
    monkeypatch.setattr(op, "SHARE_MOST", 1)
    alone = _build(doc)
    assert (len(alone.pages), round(alone.size[1], 2)) == strict and not _shared(alone)


def _wide(n: int, lanes: int = 1) -> list[op.OnePagerItem]:
    """``n`` short bars one after the other in time, so any two fit one row."""
    first = D(2026, 1, 5)
    return [
        _item(
            f"T{i}",
            first + dt.timedelta(9 * i),
            first + dt.timedelta(9 * i + 4),
            i + 2,
            lane=f"L{i % lanes}",
        )
        for i in range(n)
    ]


@pytest.mark.parametrize("which", ["timeline-266-", "compare-150-"])
def test_a_deck_that_reads_well_keeps_one_task_a_row(
    which: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The one clause of the ruling that was narrowed (the attack on it, 2026-12-23): "as many
    slides at a larger type" is no reason to share while the type is readable. Two slides at 7.5
    pt, one task a row. MUTANT: asked of every size, the rule shares rows here for 1 pt more."""
    (case,) = [c for c in pop.deck_cases() if c.ident.startswith(which)]
    seam = onepager_deck if case.kind == "timeline" else onepager_compare_deck
    deck = seam(pop.session(case), pop.today(case))
    assert deck is not None
    assert (len(deck.pages), deck.size[1], deck.per_row, _shared(deck)) == (2, 7.5, 1, 0)
    monkeypatch.setattr(op, "SHARE_UNDER", 99.0)
    eager = seam(pop.session(case), pop.today(case))
    assert eager is not None and eager.per_row == 2 and _shared(eager) > 0
    assert len(eager.pages) == 2 and eager.size[1] > 8


@pytest.mark.parametrize(("n", "alone", "per_row"), [(35, 7.14, 1), (36, 6.942, 2)])
def test_type_is_small_below_seven_points(
    n: int, alone: float, per_row: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The ruling's own number (R-A193-21), a hair to either side of it: both lists fit one slide
    and both gain 5 pt from sharing, and only the one whose type is under 7 pt shares — the deck and
    the old one-page seam alike. MUTANTS: 6.0 and 7.4 for 7.0, each red on one of the two."""
    monkeypatch.setattr(op, "SHARE_MOST", 1)
    strict = op.build_deck(_wide(n), TODAY, "T")
    assert (len(strict.pages), round(strict.size[1], 3)) == (1, alone)
    monkeypatch.undo()
    deck = op.build_deck(_wide(n), TODAY, "T")
    assert (len(deck.pages), deck.per_row, bool(_shared(deck))) == (1, per_row, per_row > 1)
    assert op.layout_json(op.build_layout(_wide(n), TODAY, "T")) == op.layout_json(deck.pages[0])


def test_the_old_seam_past_one_slide_takes_the_packing_that_leaves_fewer_rows_off(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """300 short bars fit no slide either way, and no deck draws this one: two a row leave 73 off,
    one a row 185, at one type size. MUTANT: more rows no reason, a larger type alone."""
    two = op.build_layout(_wide(300), TODAY, "T")
    monkeypatch.setattr(op, "SHARE_MOST", 1)
    one = op.build_layout(_wide(300), TODAY, "T")
    assert (len(one.items), len(two.items)) == (115, 227)
    assert one.label_pt == two.label_pt


def test_mutation_a_third_item_on_a_row_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    doc = _tasks(LTF, "Handoff")
    expect = _expect(doc, _outline(LTF))
    monkeypatch.setattr(op, "SHARE_MOST", 3)
    d = do._Deck(op.deck_json(_build(doc)), expect)
    do._d21_row_order(d)
    assert any("3 items" in str(f) for f in d.out)


def test_mutation_sharing_that_gains_nothing_is_caught(two_per_row: None) -> None:
    """The 39 tasks set two to a row all the same: shared rows, and not a hair more type."""
    name, include, strict, drawn, _per_row = LISTS["one slide, no gain: 39 tasks"]
    deck = _build(_tasks(name, include))
    assert strict == drawn == (len(deck.pages), round(deck.size[1], 2))
    assert deck.per_row == 2 and _shared(deck) > 0  # what the test above says it may not have


def test_mutation_a_row_shared_out_of_order_is_named(monkeypatch: pytest.MonkeyPatch) -> None:
    """The first row with room, wherever it is (first-fit): the second items then jump about."""
    true = op.take_row

    def anywhere(row_end: Any, label_rows: Any, spot: Any, pt: Any, h: Any, held: Any, *rest: Any):
        seen = {r: min(n, 1) for r, n in held.items() if n < 2} | {
            r: 9 for r, n in held.items() if n > 1
        }
        # a shared row is full, and is not remembered as the LAST one shared
        row = next(
            (
                r
                for r in range(len(row_end))
                if seen.get(r) == 1 and r not in label_rows and row_end[r] + 4 <= spot.ext0
            ),
            None,
        )
        if row is None or spot.below is not None:
            return true(row_end, label_rows, spot, pt, h, held, 1, 0)
        row_end[row] = spot.ext1
        held[row] = 2
        return row

    doc = _tasks(LTF, "Handoff")
    monkeypatch.setattr(op, "take_row", anywhere)
    assert _judged(_build(doc), _expect(doc, _outline(LTF)))["row_order"] > 0


@pytest.mark.parametrize("include", ["Honeycutt", "Handoff"])
def test_the_old_seam_and_the_trial_agree_with_the_decks_own_choice(include: str) -> None:
    """A one-slide deck IS the old one-page slide, shared rows and all; and no two consecutive
    slides of a longer one fit one, asked at the deck's own two per row."""
    doc = _tasks(LTF, include)
    args = {"today": D(2025, 2, 7), "title": "T", "derived": doc.derived}
    deck = op.build_deck(doc.items, **args)
    assert deck.per_row == 2
    if len(deck.pages) == 1:
        old = op.build_layout(doc.items, **args)
        assert op.layout_json(old) == op.layout_json(deck.pages[0])
        return
    keys = [[p.key for p in page.items] for page in deck.pages]
    trial = op.deck_trial(deck, doc.items, **args)
    assert [trial([*a, *b]) for a, b in pairwise(keys)] == [False] * (len(keys) - 1)


def test_the_trial_is_asked_at_the_decks_own_items_per_row(two_per_row: None) -> None:
    """MUTANT, in place: a trial asked at another number of items per row answers otherwise. A deck
    cut in two by hand, whose halves fit ONE slide at two a row and do not at one."""
    items = _wide(100)
    whole = op.build_deck(items, TODAY, "T")
    assert len(whole.pages) == 1
    half = [
        replace(whole.pages[0], items=whole.pages[0].items[a:b]) for a, b in ((0, 50), (50, 100))
    ]
    keys = [p.key for p in whole.pages[0].items]
    for per_row, fits in ((2, True), (1, False)):
        cut = replace(whole, pages=tuple(half), size=op.DECK_FLOOR, per_row=per_row)
        assert op.deck_trial(cut, items, TODAY, "T")(keys) is fits


# ── a flagged summary above its own tasks ─────────────────────────────────────────────────────


def _under(rows: Sequence[tuple[str, int, int, str]], **kw: Any) -> list[op.OnePagerItem]:
    """``(uid, start day, finish day, parent uid)`` -> schedule items, in file order."""
    first = D(2026, 1, 5)
    return [
        _item(
            f"t{uid}",
            first + dt.timedelta(a),
            first + dt.timedelta(b),
            n,
            uid=uid,
            shape="task",
            parent=parent,
            **kw,
        )
        for n, (uid, a, b, parent) in enumerate(rows, start=2)
    ]


#: An outer summary (1) over an inner one (2) and a task (5); the inner over 3 and 4; and two tasks
#: that are nobody's (6, 7). By finish alone the summaries stand under everything they sum.
NEST = (
    ("1", 0, 300, ""),
    ("2", 40, 250, "1"),
    ("3", 40, 90, "2"),
    ("4", 60, 250, "2"),
    ("5", 0, 70, "1"),
    ("6", 0, 20, ""),
    ("7", 100, 200, ""),
)


def _order(items: Sequence[op.OnePagerItem]) -> list[str]:
    return [i.name.removeprefix("t") for i in _down(op.build_deck(items, TODAY, "T"))]


def _down(deck: op.Deck) -> list[Any]:
    return [i for page in deck.pages for i in sorted(page.items, key=lambda i: (i.lane, i.y))]


def test_a_summary_stands_directly_above_the_first_of_its_own_tasks() -> None:
    """Outer above inner, each directly above its first own task; everything else by finish."""
    assert _order(_under(NEST)) == ["6", "1", "5", "2", "3", "7", "4"]
    # by finish alone (the mutant below): 6 5 3 7 2 4 1 — both summaries under their own tasks


def test_a_summary_that_ends_before_its_first_task_waits_for_it() -> None:
    """A manual summary may finish first of all: it still stands directly above the first of its own
    tasks, not where its finish would put it — and an outer one with it, above the inner."""
    rows = (("1", 0, 10, ""), ("2", 0, 12, "1"), ("3", 0, 50, "2"), ("5", 0, 20, ""))
    assert _order(_under(rows)) == ["5", "1", "2", "3"]


def test_a_summary_with_none_of_its_own_in_the_swimlane_is_ordered_like_any_task() -> None:
    """Its tasks unflagged, or in another swimlane, it stands where its finish puts it — and it
    does not lift what stands in the other swimlane."""
    items = _under(NEST)
    alone = [replace(i, lane="Other") if i.uid in "345" else i for i in items if i.uid != "2"]
    assert _order([replace(i, parent=i.parent.replace("2", "1")) for i in alone]) == [
        *["6", "7", "1"],
        *["5", "3", "4"],
    ]


@pytest.mark.parametrize("mutant", ["order", "parent"])
def test_mutation_a_summary_left_to_its_own_finish_is_named(
    mutant: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The 185 tasks hold flagged summaries with tasks of their own (counted here, by the file's
    outline numbers): clean as drawn, named with the rule left out and with the outline not read."""
    doc = _tasks(LTF, "Handoff")
    expect = _expect(doc, _outline(LTF))
    here = [(a, b) for a, b in expect.summaries if a[0] == b[0]]
    assert len(here) >= 8 and _judged(_build(doc), expect) == Counter()
    if mutant == "parent":
        doc = replace(doc, items=tuple(replace(i, parent="") for i in doc.items))
    else:
        true = op.waterfall
        monkeypatch.setattr(
            op, "waterfall", lambda m, turns, over: true(m, turns, [()] * len(over))
        )
    assert _judged(_build(doc), expect)["summary_below"] > 0


def test_a_shared_row_never_sets_a_task_beside_or_above_its_summary(
    two_per_row: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A manual summary may end before its task begins: there is room BESIDE it, and on the row of
    the task above it. MUTANT: with no floor under the summary, its task takes that room."""
    rows = (("9", 0, 30, ""), ("1", 400, 460, ""), ("2", 700, 760, "1"), ("8", 0, 900, ""))
    assert _rows_of(rows) == {"9": 0, "1": 0, "2": 1, "8": 2}
    true = op.take_row
    monkeypatch.setattr(op, "take_row", lambda *a: true(*a[:-1], 0))
    nested = (("1", 0, 60, ""), ("2", 700, 760, "1"), ("8", 0, 900, ""))
    assert _rows_of(nested) == {"1": 0, "2": 0, "8": 1}
    monkeypatch.setattr(op, "take_row", true)
    assert _rows_of(nested) == {"1": 0, "2": 1, "8": 2}


def test_nor_does_a_shared_row_of_a_comparison(two_per_row: None) -> None:
    """The Compare slide's own packer: there is room beside the summary, a task that is nobody's
    takes it, and the summary's own stands under it."""
    rows = (("1", 0, 60, ""), ("2", 700, 760, "1"), ("8", 0, 900, ""), ("9", 1000, 1010, ""))
    (page,) = oc.build_compare_deck(_sides(rows, rows), TODAY, "T").pages
    assert {i.uid: i.row for i in page.items} == {"1": 0, "2": 1, "8": 2, "9": 0}


def _rows_of(rows: Sequence[tuple[str, int, int, str]]) -> dict[str, int]:
    (page,) = op.build_deck(_under(rows), TODAY, "T").pages
    return {i.uid: i.row for i in page.items}


def test_two_schedules_that_number_their_tasks_alike_keep_their_own_summaries() -> None:
    """A Unique ID names a task of its own file only. The second file's 1 is a plain task that
    finishes last: by the ID alone it would be lifted above the first file's tasks."""
    first = _under((("1", 0, 300, ""), ("2", 0, 50, "1")), file="a.mpp")
    second = [
        replace(i, name=f"b{i.uid}", key=f"b{i.uid}")
        for i in _under((("1", 0, 400, ""), ("2", 0, 20, "3"), ("3", 0, 90, "")), file="b.mpp")
    ]
    want = ["b3", "b2", "t1", "t2", "b1"]
    assert [i.name for i in _down(op.build_deck([*first, *second], TODAY, "T"))] == want
    assert [i.name for i in _down(op.build_deck([*second, *first], TODAY, "T"))] == want


def test_a_window_that_hides_the_inner_summary_leaves_its_tasks_under_the_outer_one() -> None:
    """The chain is followed past a summary the window leaves off (:func:`~.window_items`)."""
    rows = (("1", 0, 300, ""), ("2", 0, 30, "1"), ("3", 0, 120, "2"), ("6", 0, 150, ""))
    window = (D(2026, 3, 2), D(2026, 12, 31))  # day 56: the inner summary (2) is over by then
    kept, gone = op.window_items(_under(rows), window)
    assert [i.uid for i in gone] == ["2"]
    assert {i.uid: i.parent for i in kept} == {"1": "", "3": "1", "6": ""}
    deck = op.build_deck(kept, TODAY, "T", window=window)
    assert [i.uid for i in _down(deck)] == ["1", "3", "6"]


def test_a_window_leaves_a_task_under_the_next_summary_out_not_the_outermost() -> None:
    """Four levels, the third outside the window: task 4 stands under 2, the next one out, and not
    under 1. MUTANT: the chain read from its far end."""
    rows = (("1", 0, 300, ""), ("2", 0, 250, "1"), ("3", 0, 30, "2"), ("4", 0, 120, "3"))
    kept, gone = op.window_items(_under(rows), (D(2026, 3, 2), D(2026, 12, 31)))
    assert [i.uid for i in gone] == ["3"]
    assert {i.uid: i.parent for i in kept} == {"1": "", "2": "1", "4": "2"}


def test_an_outline_that_loops_or_nests_without_end_drops_nothing_and_ends() -> None:
    """No file has one; a damaged record may (it carries ``parent``)."""
    loop = _under((("1", 0, 10, "2"), ("2", 0, 20, "1"), ("3", 0, 5, "2"), ("4", 0, 15, "4")))
    assert sorted(_order(loop)) == ["1", "2", "3", "4"]
    deep = [(str(n), 0, 3000 - n, str(n - 1) if n > 1 else "") for n in range(1, 1500)]
    over = op.summaries_over(_under(deep))
    assert [len(o) for o in over] == list(range(1499))
    turns = [(D(2026, 1, 1), D(2036, 1, 1) - dt.timedelta(n), 0, n) for n in range(1499)]
    assert op.waterfall(range(1499), turns, over) == list(range(1499))


# ── the same on Compare ───────────────────────────────────────────────────────────────────────


def _sides(prior: Sequence[Any], current: Sequence[Any]) -> oc.CompareDoc:
    return oc.compare_onepager_docs(
        replace(_doc(_under(prior), "p.xml"), derived="schedule", uid_column="B"),
        replace(_doc(_under(current), "c.xml"), derived="schedule", uid_column="B"),
    )


def _uids(doc: oc.CompareDoc) -> list[tuple[str, str]]:
    return [(i.uid, i.status) for i in _down(oc.build_compare_deck(doc, TODAY, "T"))]


def test_compare_orders_by_the_current_outline() -> None:
    got = _uids(_sides(NEST, NEST))
    assert [uid for uid, _s in got] == ["6", "1", "5", "2", "3", "7", "4"]


def test_a_removed_summary_stands_above_the_first_task_it_summed_in_prior() -> None:
    """The inner summary (2) is gone from CURRENT, whose tasks now stand under 1 directly: it stands
    above the first row that was its own, under the outer one — by finish it is under both."""
    now = [r if r[3] != "2" else (*r[:3], "1") for r in NEST if r[0] != "2"]
    got = _uids(_sides(NEST, now))
    assert ("2", oc.REMOVED) in got
    assert [uid for uid, _s in got] == ["6", "1", "5", "2", "3", "7", "4"]


def test_a_removed_outer_summary_is_found_past_one_that_stayed() -> None:
    """1 is gone and 2 stayed: 1 stood over 2 and its tasks in PRIOR, so it stands over them."""
    now = [r if r[3] != "1" else (*r[:3], "") for r in NEST if r[0] != "1"]
    got = [uid for uid, _s in _uids(_sides(NEST, now))]
    assert got == ["6", "1", "5", "2", "3", "7", "4"]


#: What a flagged summary stands above on Compare, by hand: ``(prior, current, the order)``. By
#: finish alone each reads the other way round.
OWN = {
    # MUTANT: a NEW row under nothing (``from_current`` without ``under``)
    "a new task of its own": (
        (("1", 0, 300, ""),),
        (("1", 0, 300, ""), ("2", 0, 50, "1")),
        [("1", oc.UNCHANGED), ("2", oc.ADDED)],
    ),
    # MUTANTS: a REMOVED row under nothing; a summary that stayed looked for among the removed
    "a removed task of its own": (
        (("1", 0, 300, ""), ("2", 0, 50, "1")),
        (("1", 0, 300, ""),),
        [("1", oc.UNCHANGED), ("2", oc.REMOVED)],
    ),
    # 1 is new over 2, which stayed; 3 stood under 2 and is gone. MUTANT: the outline not followed
    # to its end (``over_all``) knows nothing of 1 over 3
    "a removed task under a new outer summary": (
        (("2", 0, 250, ""), ("3", 0, 50, "2")),
        (("1", 0, 300, ""), ("2", 0, 250, "1")),
        [("1", oc.ADDED), ("2", oc.UNCHANGED), ("3", oc.REMOVED)],
    ),
    # 2 left 1 between the lists, and 1 stayed: it is 1's own no more. MUTANT: a matched row given
    # its whole PRIOR outline
    "not a task that left it": (
        (("1", 0, 300, ""), ("2", 0, 50, "1")),
        (("1", 0, 300, ""), ("2", 0, 50, "")),
        [("2", oc.UNCHANGED), ("1", oc.UNCHANGED)],
    ),
}


@pytest.mark.parametrize("which", list(OWN))
def test_a_summary_of_a_comparison_stands_above_its_own_and_no_others(which: str) -> None:
    prior, current, want = OWN[which]
    assert _uids(_sides(prior, current)) == want


def test_no_summary_of_the_operators_pair_stands_below_a_task_it_sums() -> None:
    """Large_Test_File to Large_Test_File2, every active task, by the two files' outline numbers:
    the current one for a row that is in it; for a REMOVED summary, the prior one. MUTANT: each
    side's own outline alone leaves every REMOVED summary under tasks of its own."""
    doc = oc.compare_onepager_docs(_tasks(LTF, "std:Active"), _tasks(LTF2, "std:Active"))
    then, now = _outline(LTF), _outline(LTF2)

    def below(rows: Sequence[oc.CompareRow]) -> tuple[int, set[str]]:
        engine = oc._compare(replace(doc, rows=tuple(rows)), TODAY, "T")
        order = [rows[u.at] for u in engine.units]
        at = {r.uid: n for n, r in enumerate(order)}
        gone = {r.uid for r in rows if r.status == oc.REMOVED}
        lane = {r.uid: oc.lane_key(r.lane) for r in rows}
        wrong: set[tuple[str, str]] = set()
        for r in rows:
            own = then if r.uid in gone else now
            ups = {*own[r.uid], *(u for u in then.get(r.uid, ()) if u in gone)}
            wrong |= {(u, r.uid) for u in ups if u in at and lane[u] == lane[r.uid]}
        wrong = {(u, uid) for u, uid in wrong if at[u] > at[uid]}
        return len(wrong), {u for u, _uid in wrong}

    assert below(doc.rows) == (0, set())
    kept = [replace(r, under=tuple(u for u in r.under if u[0] == 0)) for r in doc.rows]
    count, which = below(kept)
    gone = {r.uid for r in doc.rows if r.status == oc.REMOVED}
    assert count > 50 and which <= gone and len(which) == 4


# ── the helper of the byte pins ───────────────────────────────────────────────────────────────


def test_the_old_rules_draw_the_old_order_and_the_old_packing(as_2_8_1: None) -> None:
    """``as_2_8_1`` gives 2.8.1's picture: by start, a row shared wherever there is room. The rows
    are those the clean 2.8.1 tree (``efa90cea``) draws this very list on."""
    (page,) = op.build_deck(_hand(), TODAY, "T").pages
    assert {i.name: i.row for i in page.items} == {
        "Long": 0,
        "Wide": 1,
        "Early": 2,
        "Twin two": 3,
        "Twin one": 4,
        "Late mark": 2,
    }


@cache
def _shaded_splits() -> int:
    """How many split tasks of the SSI pair's CURRENT schedule the builders of another test module
    (``test_onepager_schedule_tables._ssi``, a ``@cache``) hand over with a done part."""
    _prior, current, _was, _now = schedule_tables._ssi()
    return sum(i.done_part is not None for i in current.items if i.pieces)


def test_the_old_rules_leave_nothing_in_a_test_modules_cache(
    old_rules: Callable[..., Any],
) -> None:
    """In one process: a builder kept before the old rules is made again under them, one kept under
    them is made again after them, and the two answers differ. Red without the clearing: CI's shard
    4 of 6 on 158f1101, ten tests of ``test_onepager_progress_exports.py``, each green alone."""
    today = _shaded_splits()
    with old_rules():
        old = _shaded_splits()
    assert old < 10 < today == _shaded_splits()  # 2.8.1 shaded none stopped before its done point


def test_a_builder_first_asked_under_the_old_rules_keeps_their_answer_for_that_test_only(
    as_2_8_1: None,
) -> None:
    assert 0 < _shaded_splits() < 10


def test_the_test_after_it_reads_todays() -> None:
    assert _shaded_splits() > 10


def test_the_old_rules_shade_by_whole_days_alone(old_rules: Callable[..., Any]) -> None:
    """File2's 4593, one day worked of 164: 2.8.1 shaded nothing of it. 2.9 shades the piece that
    was over by the Stop (the second verifier's V2-2)."""
    data = gzip.decompress((GOLDEN / "fuse_ltf" / "Large_Test_File2.mspdi.xml.gz").read_bytes())
    (task,) = [t for t in sr.read_mspdi(data, "f.xml").tasks if t.uid == 4593]
    with old_rules():
        assert ls._done_part(task) is None
    assert ls._done_part(task) == 0.000001


def test_the_old_rules_refuse_a_session_that_holds_a_new_deck(
    old_rules: Callable[..., Any],
) -> None:
    for kind, seam in (("timeline", onepager_deck), ("compare", onepager_compare_deck)):
        case = next(c for c in pop.deck_cases() if c.kind == kind)
        held, fresh = pop.session(case), pop.session(case)
        assert seam(held, pop.today(case)) is not None
        with old_rules():
            with pytest.raises(AssertionError, match="already holds a slide"):
                seam(held, pop.today(case))
            first = seam(fresh, pop.today(case))
            assert first is seam(fresh, pop.today(case))  # its own cached deck is no trespass
