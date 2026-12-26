"""The DECK oracle's own proof, and the deck population (LODESTAR 2.5.0, stage P: PLAN-R 1.2).

Rulings 23 and 25-28 (CONTRACT): no task is ever left off for space, as many slides as the tasks
need and only if it has to, the label stops shrinking at 5.0 pt. ``deck_oracle`` judges a deck
against them; this module proves the oracle has teeth, then judges every deck of
``deck_population`` — once the deck seam exists.

(i) THE TWINS — a hand-built two-page deck in ``deck_json``'s shape: two REAL one-page layouts of
two small lists laid out by the product's own page (the second list's swimlane spelled "Bravo
(continued)" as the page draws a later part; the swimlane colours set to the deck's; the
subtitles carrying the deck's counts and "slide k of 2"), and its clean twin passes every rule
STRICTLY (advisories too); ONE test per rule applies one edit to the clean twin and the rule goes
red BY NAME. A one-page Compare twin (byte-equal to its old layout) carries ``slide_pair`` and
d.12's equality. Each twin test was SEEN red with every rule's body emptied, in a scratch copy.

(ii) THE POPULATION — every case of ``deck_cases()`` through the page's own deck seam:
``judge(deck, expect) == []`` (advisories counted and printed, never failed), one test per
family — each was behind ONE skip line until stage Pa deleted them all when the seam existed
(E-19-X1, WP-3: this text said they still were) — and the F-1 pin (a five-task list keeps its
label) and the one-page census (NUMBERS — the lead's model checks this: 509 one page of the
648, 506 byte-equal, those at the floor by name).

(iii) no skip line may be put back (the guard below forbids every one); (iv) the deck population
begins with ``page_space_population``'s own cases, unchanged.
"""

from __future__ import annotations

import copy
import datetime as dt
import json
import re
from collections import Counter
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Any

import pytest

import reports.page_space_population as pop
from reports import deck_oracle as do
from reports import deck_population as dp
from reports.deck_oracle import DeckExpect, judge
from reports.test_onepager_schedule_tables import _ext
from reports.timescale_population import problems
from schedule_forensics.reports import onepager as layout_engine
from schedule_forensics.reports import onepager_compare as compare_engine
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act

# ── the twins ─────────────────────────────────────────────────────────────────────────────────

T0, T1, TODAY = dt.date(2026, 3, 2), dt.date(2026, 12, 14), dt.date(2026, 6, 1)
EXTRA = " · Stage S1"
SENTINEL = dp.SENTINEL
MARK = " (continued)"


def _d(month: int, day: int) -> dt.date:
    return dt.date(2026, month, day)


def _page1_rows(alpha: str) -> tuple[pop.Row, ...]:
    return (
        ("1", alpha, "Kickoff", T0, T0, ""),
        ("2", alpha, "Design", _d(3, 9), _d(5, 29), ""),
        ("3", alpha, "Build", _d(6, 1), _d(9, 30), ""),
        ("4", alpha, "Ship", T1, T1, "Complete"),
        ("5", "Bravo", "Bravo early one", _d(3, 16), _d(4, 10), ""),
        ("6", "Bravo", "Bravo early two", _d(4, 13), _d(5, 8), ""),
    )


PAGE2_ROWS: tuple[pop.Row, ...] = (
    ("7", "Bravo" + MARK, "Bravo late one", _d(7, 6), _d(8, 14), ""),
    ("8", "Bravo" + MARK, "Bravo late two", _d(8, 17), _d(9, 25), ""),
    ("9", "Charlie", "Charlie start", T0, T0, ""),
    ("10", "Charlie", "Charlie end", T1, T1, ""),
)
PAGE2_RISKS = (("Charlie", "Vendor late", 10, "High", _d(10, 1)),)
#: the deck's counts, typed from the rows above: 3 swimlanes, 4 milestones (start == finish),
#: 6 activities — the risk is drawn as a milestone and is NOT one (d.16)
COUNTS = "10 items · 3 swimlanes · 4 milestones · 6 activities"
HEADLINE = "3 swimlanes, 4 milestones and 6 activities on 2 slides — Mar 2026 to Dec 2026."
_COUNTED = re.compile(r"\d+ items? · \d+ swimlanes? · \d+ milestones? · \d+ activit\w+")


def _keys(st: Any) -> dict[int, str]:
    """Sheet row -> item key (row 2 is the first data row)."""
    return {row: key for key, _label, row in page_timeline.linkable_items(st)}


def _lay(rows: Sequence[pop.Row], risks: tuple[Any, ...] = ()) -> tuple[Any, Any]:
    case = pop.Case("twin", "timeline", ("twin",), TODAY, ("twin.xlsx",), tuple(rows), (), risks)
    st = pop.session(case)
    return st, page_timeline.onepager_layout(st, TODAY)


@cache
def _twin_parts(alpha: str) -> tuple[str, dict[str, Any], dict[str, Any], tuple[Any, ...], str]:
    """The two real one-page layouts (as JSON), the deck's links, and the title."""
    st1, _ = _lay(_page1_rows(alpha))
    k1 = _keys(st1)
    act.edit_links(st1, "onepager", "add", k1[2], k1[3], "FS")  # Kickoff -> Design, page 1
    lay1 = page_timeline.onepager_layout(st1, TODAY)
    st2, lay2 = _lay(PAGE2_ROWS, PAGE2_RISKS)
    k2 = _keys(st2)
    links = ((k1[2], k1[3], "FS"), (k1[7], k2[2], "FS"))  # Bravo early two -> Bravo late one
    p1 = json.loads(json.dumps(layout_engine.layout_json(lay1)))
    p2 = json.loads(json.dumps(layout_engine.layout_json(lay2)))
    return page_timeline.onepager_title(st1), p1, p2, links, page_timeline.onepager_title(st2)


def _floor_pitch(page: dict[str, Any]) -> float:
    """A floor pitch at which ``page`` is FULL (d.11): less than one more row stays free."""
    lanes = page["lanes"]
    n = len(lanes)
    pads = n * 2 * layout_engine.LANE_PAD + (n - 1) * layout_engine.LANE_GAP
    room = page["legend_y0"] - layout_engine.CAPTION_ZONE - layout_engine.LANES_Y0
    rows = sum(ln["rows"] for ln in lanes)
    return float((room - pads) / (rows + 0.5))


def _twin(alpha: str = "Alpha") -> tuple[dict[str, Any], DeckExpect]:
    """THE CLEAN TWIN: a two-page deck and what its case asks of it."""
    title, p1, p2, links, title2 = _twin_parts(alpha)
    assert title == title2, (title, title2)
    p1, p2 = copy.deepcopy(p1), copy.deepcopy(p2)
    # the deck's colours on page 2: Bravo is the list's swimlane 1, Charlie 2
    for pos, lane in enumerate(p2["lanes"]):
        lane["index"] = lane["color"] = pos + 1
    chips = [e for e in p2["legend"] if e["kind"] == "lane"]
    for pos, chip in enumerate(chips):
        chip["color"] = pos + 1
    # the cross-page link: named on both pages, drawn on neither
    note = (
        "logic link “Bravo early two” → “Bravo late one” (FS) is not drawn — “{}” is on slide {}."
    )
    p1["link_notes"] = [*p1["link_notes"], note.format("Bravo late one", 2)]
    p2["link_notes"] = [*p2["link_notes"], note.format("Bravo early two", 1)]
    for k, page in enumerate((p1, p2), start=1):
        page["subtitle"] = _COUNTED.sub(COUNTS, page["subtitle"]) + f" · slide {k} of 2"
    deck = {
        "pages": [p1, p2],
        "size": [_floor_pitch(p1), p1["label_pt"]],
        "continued": [[], [0]],
        "more": [[1], []],
    }
    items = (
        tuple(
            (lane, name, start.isoformat(), finish.isoformat(), "row")
            for _uid, lane, name, start, finish, _done in _page1_rows(alpha)
        )
        + tuple(
            (lane.removesuffix(MARK), name, start.isoformat(), finish.isoformat(), "row")
            for _uid, lane, name, start, finish, _done in PAGE2_ROWS
        )
        + tuple(
            (lane, name, d.isoformat(), d.isoformat(), "risk") for lane, name, *_r, d in PAGE2_RISKS
        )
    )
    expect = DeckExpect(
        items=items,
        lanes=(alpha, "Bravo", "Charlie"),
        title=title,
        extras=(((alpha, "Design"), (("Stage", "S1"),)),),
        unselected=(SENTINEL,),
        links=links,
        old_left_off=(),
        old_layout_json=None,
        old_label_pt=3.4,  # the old seam drew it below 5.0 pt: it must paginate
        at_the_floor=False,
        headline=HEADLINE.replace("Alpha", alpha),
    )
    return deck, expect


def _kinds(deck: Any, expect: DeckExpect) -> list[str]:
    return [f.kind for f in judge(deck, expect, strict=True)]


def _item(page: dict[str, Any], name: str) -> dict[str, Any]:
    (found,) = [i for i in page["items"] if i["name"] == name]
    return found


def test_the_clean_twin_passes_every_rule_strictly() -> None:
    """The clean two-page twin: no fault of any kind, the advisories included — and it IS two
    pages, both at one label size, with a continued swimlane named on its lane and its chip."""
    deck, expect = _twin()
    assert judge(deck, expect, strict=True) == []
    p1, p2 = deck["pages"]
    assert p1["label_pt"] == p2["label_pt"] == deck["size"][1]
    assert p2["lanes"][0]["name"] == "Bravo" + MARK
    assert next(e["label"] for e in p2["legend"] if e["kind"] == "lane") == "Bravo" + MARK


def test_the_twin_is_made_of_real_layouts_with_nothing_left_off() -> None:
    """The twin's pages are the product's own layouts: each passes the page oracle unedited."""
    _title, p1, p2, _links, _t2 = _twin_parts("Alpha")
    for page in (p1, p2):
        assert page["left_off"] == [] and page["legend_note"] == ""
        assert do.oracle.faults(page) == []


# d.1
def test_a_label_off_the_page_is_a_page_fault() -> None:
    deck, expect = _twin()
    _item(deck["pages"][1], "Charlie end")["label_x"] = 990.0
    assert "page_fault" in _kinds(deck, expect)


# d.2
def test_a_row_left_off_a_page_is_left_off_on_the_deck() -> None:
    deck, expect = _twin()
    deck["pages"][0]["left_off"] = ["Bravo · Bravo early two"]
    assert "left_off_on_deck" in _kinds(deck, expect)


def test_a_chip_note_on_page_one_is_left_off_on_the_deck() -> None:
    deck, expect = _twin()
    note = layout_engine.legend_chips_note(1)
    deck["pages"][0]["legend_note"] = note
    deck["pages"][0]["notes"] = [*deck["pages"][0]["notes"], note]
    assert "left_off_on_deck" in _kinds(deck, expect)


# d.3
def test_an_item_on_two_pages_is_a_task_twice() -> None:
    deck, expect = _twin()
    again = copy.deepcopy(_item(deck["pages"][0], "Bravo early one"))
    again["lane"] = 0
    deck["pages"][1]["items"].append(again)
    assert "task_twice" in _kinds(deck, expect)


# d.4
def test_an_item_on_no_page_is_a_task_missing() -> None:
    deck, expect = _twin()
    page = deck["pages"][1]
    page["items"] = [i for i in page["items"] if i["name"] != "Charlie end"]
    assert "task_missing" in _kinds(deck, expect)


def test_an_item_the_case_does_not_have_is_a_task_unknown() -> None:
    deck, expect = _twin()
    _item(deck["pages"][1], "Charlie end")["name"] = "Charlie later"
    assert "task_unknown" in _kinds(deck, expect)


# d.5
def test_a_page_with_another_timescale_is_timescale_differs() -> None:
    deck, expect = _twin()
    assert deck["pages"][1]["t1"] == "2027-01-01"
    deck["pages"][1]["t1"] = "2027-03-01"
    assert _kinds(deck, expect) == ["timescale_differs"]


# d.6
def test_a_page_at_a_larger_label_is_size_differs() -> None:
    deck, expect = _twin()
    deck["pages"][1]["label_pt"] = deck["pages"][1]["label_pt"] + 1.0
    assert "size_differs" in _kinds(deck, expect)


# d.7
def test_page_two_saying_slide_one_is_a_page_mark() -> None:
    deck, expect = _twin()
    page = deck["pages"][1]
    page["subtitle"] = page["subtitle"].replace("slide 2 of 2", "slide 1 of 2")
    assert _kinds(deck, expect) == ["page_mark"]


# d.8
def test_a_real_swimlane_named_continued_on_page_one_is_not_a_continuation() -> None:
    """A swimlane the operator NAMED "Alpha (continued)" is a first part: the deck's
    ``continued`` says so, never the suffix (the clean twin re-laid out with that name)."""
    deck, expect = _twin("Alpha" + MARK)
    assert deck["pages"][0]["lanes"][0]["name"] == "Alpha" + MARK
    assert judge(deck, expect, strict=True) == []


def test_a_later_part_without_its_mark_is_a_continued_mark() -> None:
    deck, expect = _twin()
    page = deck["pages"][1]
    page["lanes"][0]["name"] = "Bravo"
    next(e for e in page["legend"] if e["kind"] == "lane")["label"] = "Bravo"
    assert "continued_mark" in _kinds(deck, expect)


# d.9
def test_an_item_out_of_its_part_is_a_split_order() -> None:
    deck, expect = _twin()
    early = _item(deck["pages"][0], "Bravo early two")
    late = _item(deck["pages"][1], "Bravo late one")
    early["name"], late["name"] = late["name"], early["name"]
    assert "split_order" in _kinds(deck, expect)


def test_a_part_that_starts_later_but_finishes_sooner_is_a_split_order() -> None:
    """The key is the FINISH (LODESTAR 2.9): page 2's item starts after page 1's and finishes
    before it. By the start, 2.8.1's key, the two parts were in order."""
    deck, expect = _twin()
    late = _item(deck["pages"][0], "Bravo early two")
    late["finish"] = "2026-12-01"
    moved = tuple(
        (*i[:3], "2026-12-01", i[4]) if i[1] == "Bravo early two" else i for i in expect.items
    )
    assert "split_order" in _kinds(deck, expect.__class__(**{**expect.__dict__, "items": moved}))


# d.21, d.22 (LODESTAR 2.9)
def _to_row(page: dict[str, Any], name: str, row: int) -> None:
    item = _item(page, name)
    item["row"] = row


def test_rows_out_of_finish_order_are_a_row_order() -> None:
    """Alpha's rows by hand: Design and Build finish in that order; swapped, and on one row with
    a third item, each is named — and the drawn rows alone are read, never the items' own order."""
    deck, expect = _twin()
    page = deck["pages"][0]
    rows = {n: _item(page, n)["row"] for n in ("Kickoff", "Design", "Build", "Ship")}
    assert sorted(rows, key=rows.__getitem__) == ["Kickoff", "Design", "Build", "Ship"]
    page["items"].reverse()
    assert "row_order" not in _kinds(deck, expect)
    _to_row(page, "Design", rows["Build"]), _to_row(page, "Build", rows["Design"])
    assert "row_order" in _kinds(deck, expect)
    for name in ("Kickoff", "Design", "Ship"):
        _to_row(page, name, 0)
    (said,) = [f for f in judge(deck, expect) if f.kind == "row_order"]
    assert "row 1: 3 items" in said.detail


def test_a_second_item_out_of_order_is_a_row_order() -> None:
    """Two rows of two: the first items run down in finish order and the second ones do not."""
    deck, expect = _twin()
    page = deck["pages"][0]
    for name, row in (("Kickoff", 0), ("Ship", 0), ("Design", 1), ("Build", 1)):
        _to_row(page, name, row)
    (said,) = [f for f in judge(deck, expect) if f.kind == "row_order"]
    assert "the second items" in said.detail


def test_a_summary_under_or_beside_its_own_task_is_a_summary_below() -> None:
    """Say Build sums Design: it finishes later, so by the finish it stands under it — a fault;
    set above, it is none, and it is out of finish order by right (``row_order`` lets it be)."""
    deck, expect = _twin()
    by = {i[1]: i for i in expect.items}
    sums = expect.__class__(**{**expect.__dict__, "summaries": ((by["Build"], by["Design"]),)})
    assert "summary_below" in _kinds(deck, sums)
    page = deck["pages"][0]
    rows = (_item(page, "Build")["row"], _item(page, "Design")["row"])
    _to_row(page, "Design", rows[0]), _to_row(page, "Build", rows[1])
    assert not {"summary_below", "row_order"} & set(_kinds(deck, sums))
    _to_row(page, "Design", rows[1])  # beside it
    assert "summary_below" in _kinds(deck, sums)
    # ... and its own task may go on to the next slide, never stand on the one before
    other = expect.__class__(
        **{**expect.__dict__, "summaries": ((by["Bravo early two"], by["Bravo late one"]),)}
    )
    assert "summary_below" not in _kinds(deck, other)
    back = expect.__class__(
        **{**expect.__dict__, "summaries": ((by["Bravo late one"], by["Bravo early two"]),)}
    )
    assert "summary_below" in _kinds(deck, back)


# d.10
def test_pages_in_the_wrong_order_are_a_lane_order() -> None:
    deck, expect = _twin()
    deck["pages"].reverse()
    deck["continued"].reverse()
    deck["more"].reverse()
    assert "lane_order" in _kinds(deck, expect)


# d.11
def test_page_one_with_half_its_height_free_is_room_left() -> None:
    deck, expect = _twin()
    deck["size"][0] = deck["size"][0] / 2
    assert _kinds(deck, expect) == ["room_left"]
    assert judge(deck, expect) == []  # ADVISORY: counted on the population, never failed there


# d.12 — NUMBERS — the lead's model checks this
def test_a_fitting_case_split_in_two_is_one_page_not_tried() -> None:
    deck, expect = _twin()
    fits = expect.__class__(**{**expect.__dict__, "old_label_pt": 14.0})
    assert _kinds(deck, fits) == ["one_page_not_tried"]


def _one_page(deck: dict[str, Any], expect: DeckExpect, label: float) -> tuple[Any, DeckExpect]:
    """Page 1 of the twin alone, at ``label``, as a one-page deck, and its own items."""
    page = copy.deepcopy(deck["pages"][0])
    page["subtitle"] = page["subtitle"].replace(" · slide 1 of 2", "")
    page["label_pt"] = label
    page["link_notes"] = page["link_notes"][:-1]
    one = {"pages": [page], "size": [page["row_h"], label], "continued": [[]], "more": [[]]}
    names = {i["name"] for i in page["items"]}
    items = tuple(i for i in expect.items if i[1] in names)
    lanes = tuple(dict.fromkeys(i[0] for i in items))
    asked = expect.__class__(
        **{**expect.__dict__, "items": items, "lanes": lanes, "links": expect.links[:1]}
    )
    return one, asked


def test_one_of_the_five_left_at_four_point_six_is_one_page_not_tried() -> None:
    deck, expect = _twin()
    one, asked = _one_page(deck, expect, 4.6)
    five = asked.__class__(**{**asked.__dict__, "at_the_floor": True, "old_label_pt": 4.6})
    assert "one_page_not_tried" in [f.kind for f in judge(one, five, strict=True)]
    one, asked = _one_page(deck, expect, 5.0)
    five = asked.__class__(**{**asked.__dict__, "at_the_floor": True, "old_label_pt": 4.6})
    assert "one_page_not_tried" not in [f.kind for f in judge(one, five, strict=True)]


def test_a_three_point_four_case_on_one_page_is_one_page_not_tried() -> None:
    deck, expect = _twin()
    one, asked = _one_page(deck, expect, deck["pages"][0]["label_pt"])
    assert "one_page_not_tried" in [f.kind for f in judge(one, asked, strict=True)]


# d.13
def test_a_chip_of_a_swimlane_not_on_the_page_is_legend_not_page() -> None:
    deck, expect = _twin()
    legend = deck["pages"][0]["legend"]
    extra = copy.deepcopy([e for e in legend if e["kind"] == "lane"][-1])
    extra["label"], extra["color"] = "Charlie", 2
    legend.append(extra)
    assert "legend_not_page" in _kinds(deck, expect)


def test_a_colour_that_differs_on_page_two_is_legend_not_page() -> None:
    deck, expect = _twin()
    deck["pages"][1]["lanes"][1]["color"] = 0
    assert "legend_not_page" in _kinds(deck, expect)


# d.14 — LAW 1 — the lead's model checks this
#
# LEAD NOTE (anti-weakening, ADR-0564): d.14 was ``field_not_shown`` (a selected field's run
# missing from its task's OWN label); LODESTAR 2.7's item 10 inverts it to ``field_shown`` (a
# selected run on ANY page). The clean twin's "Design" no longer carries the run in its name (it
# stood for the 2.6 label); the moved-run twin keeps its case — on another item's label — and
# the run on its OWN label (2.6's answer) is the new twin beside it.
def test_a_selected_fields_run_on_its_own_or_another_items_label_is_field_shown() -> None:
    """The selected field's run is on the page — on its own label (as 2.6 drew it), or moved to
    ANOTHER item's label: each is ``field_shown``."""
    for holder in ("Design", "Build"):
        deck, expect = _twin()
        assert "field_shown" not in _kinds(deck, expect)
        _item(deck["pages"][0], holder)["label"] += EXTRA
        assert "field_shown" in _kinds(deck, expect), holder


def test_an_unselected_fields_value_on_a_page_is_field_shown() -> None:
    deck, expect = _twin()
    _item(deck["pages"][1], "Charlie end")["label"] += f" · Hidden {SENTINEL}"
    assert "field_shown" in _kinds(deck, expect)


# d.15
def test_a_cross_page_link_drawn_on_page_one_is_link_wrong() -> None:
    deck, expect = _twin()
    page = deck["pages"][0]
    drawn = copy.deepcopy(page["links"][0])
    drawn["pred"], drawn["succ"] = expect.links[1][0], expect.links[1][1]
    page["links"].append(drawn)
    assert "link_wrong" in _kinds(deck, expect)


def test_a_cross_page_link_named_on_one_page_only_is_link_wrong() -> None:
    deck, expect = _twin()
    deck["pages"][1]["link_notes"] = deck["pages"][1]["link_notes"][:-1]
    assert _kinds(deck, expect) == ["link_wrong"]


# d.16 — NUMBERS — the lead's model checks this
def test_a_headline_saying_one_slide_on_two_pages_is_headline_count() -> None:
    deck, expect = _twin()
    said = expect.__class__(
        **{**expect.__dict__, "headline": HEADLINE.replace("on 2 slides", "on one slide")}
    )
    assert _kinds(deck, said) == ["headline_count"]


def test_a_subtitle_with_page_ones_swimlanes_is_headline_count() -> None:
    deck, expect = _twin()
    page = deck["pages"][0]
    page["subtitle"] = page["subtitle"].replace("3 swimlanes", "2 swimlanes")
    assert _kinds(deck, expect) == ["headline_count"]


# d.17
def test_a_page_note_saying_to_fit_one_slide_is_deck_words() -> None:
    deck, expect = _twin()
    page = deck["pages"][1]
    page["notes"] = [*page["notes"], "Labels reduced to 5.0 pt to fit one slide."]
    assert _kinds(deck, expect) == ["deck_words"]


def test_a_note_twice_in_deck_notes_is_deck_words() -> None:
    """d.17's second half on a dict deck: what ``deck_notes`` read on the Deck object, as
    ``build_deck`` carries it under ``OBJECT_NOTES`` — each note once passes, a note twice fails."""
    deck, expect = _twin()
    deck[do.OBJECT_NOTES] = ["Note A", "Note B"]
    assert _kinds(deck, expect) == []
    deck[do.OBJECT_NOTES] = ["Note A", "Note B", "Note A"]
    assert _kinds(deck, expect) == ["deck_words"]


def test_build_deck_hands_d17_what_deck_notes_read_on_the_deck_object(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The population's path: ``build_deck`` turns the Deck into a dict and ``deck_notes`` reads a
    Deck, so ``build_deck`` reads it first and carries it (P0 verifier D-1: before, d.17's second
    half never ran on the population). A stand-in seam, ``deck_json`` and ``deck_notes``,
    monkeypatched — the product is untouched."""
    rows = tuple(
        (str(i + 1), "Critical Path", f"Step {i + 1}", start, start + dt.timedelta(days=4), "")
        for i, start in enumerate(T0 + dt.timedelta(days=7 * n) for n in range(5))
    )
    case = pop.Case("five", "timeline", ("five",), TODAY, ("five.xlsx",), rows)
    dc = dp.DeckCase(case.ident, "timeline", "five", case=case)
    page = layout_engine.layout_json(dp.old_layout(dc))
    said = ["Note A", "Note A"]
    one = {"pages": [page], "size": [7.0, 5.0], "continued": [[]], "more": [[]]}
    monkeypatch.setattr(page_timeline, "onepager_deck", lambda st, today: object(), raising=False)
    monkeypatch.setattr(layout_engine, "deck_json", lambda deck: copy.deepcopy(one), raising=False)
    monkeypatch.setattr(layout_engine, "deck_notes", lambda deck: list(said), raising=False)
    deck, expect = dp.build_deck(dc)
    words = [str(f) for f in do.judge_all(deck, expect) if f.kind == "deck_words"]
    assert words == ["deck_words [deck] deck_notes holds 'Note A' 2 times"]
    said = ["Note A"]
    deck, expect = dp.build_deck(dc)
    assert [f for f in do.judge_all(deck, expect) if f.kind == "deck_words"] == []


# ruling 28
def test_a_page_at_six_and_four_point_six_is_slide_small() -> None:
    deck, expect = _twin()
    for page in deck["pages"]:
        page["row_h"], page["label_pt"] = 6.0, 4.6
    deck["size"][1] = 4.6
    assert "slide_small" in _kinds(deck, expect)


# slide_minimal
def test_a_deck_whose_pages_fit_together_is_slide_minimal() -> None:
    """(a) — the layout's own trial says pages 1 and 2 fit ONE page: a slide spent for nothing.
    (The trial is the layout's: NOT independent — Pa wires the real one.)"""
    deck, expect = _twin()
    said: list[Sequence[str]] = []

    def fits(keys: Sequence[str]) -> bool:
        said.append(keys)
        return True

    asked = expect.__class__(**{**expect.__dict__, "trial": fits})
    assert _kinds(deck, asked) == ["slide_minimal"]
    assert len(said) == 1 and len(said[0]) == sum(len(p["items"]) for p in deck["pages"])
    held = expect.__class__(**{**expect.__dict__, "trial": lambda keys: False})
    assert _kinds(deck, held) == []


def test_the_measured_shape_on_two_pages_is_slide_minimal() -> None:
    """(b) — INDEPENDENT, only for plan10's measured shape: 54 rows of ``Task nnn`` all
    overlapping in six ``Swimlane k`` fit one page; the twin's deck has two."""
    deck, expect = _twin()
    shape = tuple(
        (f"Swimlane {i % 6 + 1}", f"Task {i + 1:03d}", "2026-03-02", "2026-05-01", "row")
        for i in range(54)
    )
    measured = expect.__class__(
        **{**expect.__dict__, "items": shape, "lanes": (), "extras": (), "links": ()}
    )
    assert "slide_minimal" in _kinds(deck, measured)
    assert "slide_minimal" not in [f.kind for f in judge(deck, measured)]  # ADVISORY


# Compare: one page, byte-equal to its old layout — slide_pair and d.12's equality

COMPARE_PRIOR: tuple[pop.Row, ...] = (
    ("1", "Alpha", "Kickoff", T0, T0, ""),
    ("2", "Alpha", "Design", _d(3, 9), _d(5, 1), ""),
    ("3", "Bravo", "Build", _d(6, 1), _d(8, 31), ""),
    ("4", "Bravo", "Ship", T1, T1, ""),
)
COMPARE_CURRENT: tuple[pop.Row, ...] = (
    ("1", "Alpha", "Kickoff", T0, T0, ""),
    ("2", "Alpha", "Design", _d(3, 9), _d(5, 29), ""),
    ("3", "Bravo", "Build", _d(6, 1), _d(9, 30), ""),
    ("4", "Bravo", "Ship", T1, T1, ""),
)


@cache
def _compare_parts() -> tuple[dict[str, Any], DeckExpect]:
    case = pop.Case(
        "compare-twin",
        "compare",
        ("twin",),
        TODAY,
        ("prior.xlsx", "current.xlsx"),
        COMPARE_CURRENT,
        COMPARE_PRIOR,
    )
    dc = dp.DeckCase(case.ident, "compare", "twin", case=case)
    st = dp.session(dc)
    old = dp.old_layout(dc)
    page = json.loads(json.dumps(compare_engine.compare_layout_json(old)))
    deck = {"pages": [page], "size": [old.row_h, old.label_pt], "continued": [[]], "more": [[]]}
    return deck, dp.deck_expect(dc, st, old)


def _compare_twin() -> tuple[dict[str, Any], DeckExpect]:
    deck, expect = _compare_parts()
    return copy.deepcopy(deck), expect


def test_the_clean_compare_twin_is_its_old_layout_and_passes_strictly() -> None:
    deck, expect = _compare_twin()
    assert expect.old_label_pt >= 5.0 and not expect.old_left_off
    assert judge(deck, expect, strict=True) == []


def test_a_one_page_deck_that_is_not_its_old_layout_is_one_page_not_tried() -> None:
    """d.12 (a): K = 1 is not enough — the page IS the old layout, byte for byte."""
    deck, expect = _compare_twin()
    page = deck["pages"][0]
    page["label_pt"] = page["label_pt"] - 0.5
    deck["size"][1] = page["label_pt"]
    assert "one_page_not_tried" in _kinds(deck, expect)


def test_a_matched_rows_ghost_and_shape_on_two_pages_is_slide_pair() -> None:
    deck, expect = _compare_twin()
    p1 = deck["pages"][0]
    p2 = copy.deepcopy(p1)
    (row,) = [i for i in p1["items"] if i["name"] == "Build"]
    current = copy.deepcopy(row)
    row["x0"] = row["x1"] = None  # page 1 keeps its ghost
    current["ghost_x0"] = current["ghost_x1"] = None  # page 2 its current shape
    p2["items"] = [current]
    deck["pages"].append(p2)
    deck["continued"].append([])
    deck["more"].append([])
    assert "slide_pair" in _kinds(deck, expect)


def test_every_rule_has_a_function_and_every_kind_a_rule() -> None:
    """``KINDS`` is the brief's list exactly (and LODESTAR 2.9's two at its end), one
    ``_dNN_<kind>`` function per kind (d.4 judges two kinds), and the advisories are the two the
    plan names."""
    assert do.KINDS == (
        "page_fault",
        "left_off_on_deck",
        "task_twice",
        "task_missing",
        "task_unknown",
        "timescale_differs",
        "size_differs",
        "page_mark",
        "continued_mark",
        "split_order",
        "lane_order",
        "room_left",
        "one_page_not_tried",
        "legend_not_page",
        "field_shown",
        "link_wrong",
        "headline_count",
        "deck_words",
        "slide_small",
        "slide_pair",
        "slide_minimal",
        "row_order",
        "summary_below",
    )
    assert do.ADVISORY_KINDS == ("room_left", "slide_minimal")
    names = [rule.__name__ for rule in do.RULES]
    assert names == [f"_d{n:02d}_{k}" for n, k in enumerate(_rule_kinds(), start=1)]


def _rule_kinds() -> list[str]:
    return [k for k in do.KINDS if k != "task_unknown"]


# ── the schedule writer ───────────────────────────────────────────────────────────────────────


def test_the_schedule_writer_escapes_what_the_builders_ext_does_not() -> None:
    """The five marks reach the reader whole through ``deck_population``'s writer; through the
    builders' unescaped ``_ext`` the same file is not XML at all."""
    task = dp.SchedTask(
        7,
        "Lane A",
        f"Pump {dp.MARKS}",
        dt.datetime(2027, 1, 4, 8),
        dt.datetime(2027, 2, 26, 17),
        values=(dp.MARKS, "", "", "", "", "", dp.SENTINEL),
    )
    read = sr.read_mspdi(dp.schedule_xml((task,)), "plan.xml")
    (t,) = read.tasks
    assert sr.display(read, t, dp.field_key(0)) == dp.MARKS
    assert sr.display(read, t, dp.field_key(dp.UNSELECTED_AT)) == dp.SENTINEL
    assert sr.value(t, "std:Name") == f"Pump {dp.MARKS}"
    raw = (
        dp.schedule_xml((task,))
        .decode()
        .replace(dp._attr(dp.EXTRA_FIELDS[0][0], dp.MARKS), _ext(dp.EXTRA_FIELDS[0][0], dp.MARKS))
    )
    with pytest.raises(sr.ScheduleError, match="not well-formed"):
        sr.read_mspdi(raw.encode(), "plan.xml")


def test_the_2_3_deck_cases_are_2_3s_own() -> None:
    """The 49 re-typed cases ARE 2.3's: the digest its own module printed (``appended_cases()``
    of ``claude/lodestar-app-updates-q4xos3`` at ``580e652e``, run by P0 on this tree)."""
    assert len(dp.deck23_cases()) == 49
    assert dp.deck23_digest() == (
        "cd724160c5ca7a5d60b736bb7fa94f2940a2d9cc977c2eadecd613265e811c4b"
    )


def test_the_lists_at_the_floor_are_drawn_at_four_point_six_by_the_old_seam() -> None:
    """d.12 (b)'s premise: each of the lists is ONE population case, its old layout at 4.6 pt with
    nothing left off and no chip note (that it fits one page at 5.0 is the deck's to show)."""
    every = [dc for dc in dp.deck_cases() if dc.family == "population"]
    for prefix, ident in zip(dp.AT_THE_FLOOR_PREFIXES, dp.AT_THE_FLOOR, strict=True):
        (dc,) = [c for c in every if c.ident.startswith(prefix + "-")]
        assert dc.ident == ident
        old = dp.old_layout(dc)
        assert (old.label_pt, list(old.left_off), old.legend_note) == (4.6, [], ""), ident


# ── (ii) the population — every test runs (its stage-Pa skip lines are gone) ─────────────────


def _judge_family(family: str, kind: str | None = None) -> None:
    cases = [
        dc
        for dc in dp.deck_cases()
        if dc.family in ((family,) if family != "schedule" else ("schedule", "d2b"))
        and (kind is None or dc.kind == kind)
    ]
    assert cases, family
    failed: dict[str, list[str]] = {}
    advised: Counter[str] = Counter()
    for dc in cases:
        # LODESTAR 2.10: every deck of the population is also laid out with a timeline chosen,
        # here because each is built here once (``timescale_population``: eight choices)
        rows: list[str] = []
        deck, expect = dp.build_deck(dc, seen=lambda d, rows=rows: rows.extend(problems(d)))
        found = [*(str(f) for f in judge(deck, expect)), *(f"timescale {p}" for p in rows)]
        if found:
            failed[dc.ident] = found
        advised.update(f.kind for f in do.advisories(deck, expect))
    print(f"{family} {kind or ''}: {len(cases)} decks, advisories {dict(advised)}")
    kinds = Counter(line.split(" ", 1)[0] for lines in failed.values() for line in lines)
    first = {ident: lines[:3] for ident, lines in list(failed.items())[:5]}
    assert not failed, f"{len(failed)} of {len(cases)} decks fail: {dict(kinds)} — {first}"


def test_every_timeline_list_of_the_population_draws_a_correct_deck() -> None:
    _judge_family("population", "timeline")


def test_every_compare_pair_of_the_population_draws_a_correct_deck() -> None:
    _judge_family("population", "compare")


def test_every_one_of_2_3s_deck_cases_draws_a_correct_deck() -> None:
    _judge_family("deck23")


def test_every_schedule_of_the_deck_population_draws_a_correct_deck() -> None:
    _judge_family("schedule")


def test_a_five_task_list_keeps_its_fourteen_point_label_on_the_deck() -> None:
    """JUDGE-P F-1: a ruling-28 ladder written ``EMERGENCY = FLOORS[0]`` lands EVERY list at 5.0
    pt. A five-task list's deck page keeps the label its old layout draws (read from the old
    layout, never typed)."""
    rows = tuple(
        (str(i + 1), "Critical Path", f"Step {i + 1}", start, start + dt.timedelta(days=4), "")
        for i, start in enumerate(T0 + dt.timedelta(days=7 * n) for n in range(5))
    )
    case = pop.Case("five", "timeline", ("five",), TODAY, ("five.xlsx",), rows)
    dc = dp.DeckCase(case.ident, "timeline", "five", case=case)
    old = dp.old_layout(dc)
    deck, _expect = dp.build_deck(dc)
    print(f"five tasks: old label {old.label_pt} row {old.row_h:.2f}")
    assert old.label_pt > do._deck_floor()[1] + 1.0
    assert len(deck["pages"]) == 1
    assert deck["pages"][0]["label_pt"] == old.label_pt


def test_the_one_page_census_and_the_lists_at_the_floor() -> None:
    """NUMBERS — the lead's model checks this: of the 648 population cases, ONE page for 509 —
    byte-equal to the old layout for the 506 the old seam fits at >= 5.0 pt, and the three
    AT_THE_FLOOR at exactly 5.0 pt — and K >= 2 for the other 139. (Lead note: 531, 526 and five
    until LODESTAR 2.9, whose lists are taller: one task per row, two on a long list.)"""
    one: list[str] = []
    equal: list[str] = []
    for dc in dp.deck_cases()[:648]:
        deck, expect = dp.build_deck(dc)
        if len(deck["pages"]) == 1:
            one.append(dc.ident)
            if json.dumps(deck["pages"][0]) == json.dumps(expect.old_layout_json):
                equal.append(dc.ident)
    floor = [i for i in one if i not in equal]
    print(f"one page {len(one)} byte-equal {len(equal)} at the floor {floor}")
    assert (len(one), len(equal), sorted(floor)) == (509, 506, sorted(dp.AT_THE_FLOOR))


# ── (iii) the switches ─────────────────────────────────────────────────────────────────────────

#: written in two parts so this constant is not itself a skip line
SKIP_LINE = "    pytest." + 'skip("LODESTAR 2.5 P: deleted by Pa when the deck seam exists")'
SKIPPED_TESTS = (
    "test_every_timeline_list_of_the_population_draws_a_correct_deck",
    "test_every_compare_pair_of_the_population_draws_a_correct_deck",
    "test_every_one_of_2_3s_deck_cases_draws_a_correct_deck",
    "test_every_schedule_of_the_deck_population_draws_a_correct_deck",
    "test_a_five_task_list_keeps_its_fourteen_point_label_on_the_deck",
    "test_the_one_page_census_and_the_lists_at_the_floor",
)


def test_the_skip_lines_are_the_only_switches() -> None:
    """No skip line is left, and none may be put back (E-19-T1, WP-3). At P0's head six population
    tests each sat behind ONE stage-Pa skip line and this guard let a later stage DELETE them (and
    nothing else); stage Pa deleted all six, but the guard still ALLOWED the line on each of the
    six — one put back on the census test gave "1 passed, 1 skipped", green — so a skipped
    population is now red by name. Every population test is still here, and there is no other
    skip or xfail. (The checks that allowed the line — ``SKIP_LINE``, the owners — stay below,
    now vacuous: a lead note for the tightened guard.)"""
    source = Path(__file__).read_text(encoding="utf-8").splitlines()
    skips = [i for i, line in enumerate(source) if "pytest." + "skip(" in line]
    assert skips == [], [source[i] for i in skips]  # none at all (it ALLOWED the six before)
    assert all(source[i] == SKIP_LINE for i in skips), [source[i] for i in skips]
    owners = []
    for i in skips:
        defs = [j for j in range(i, -1, -1) if source[j].startswith("def test_")]
        owners.append(source[defs[0]].split("(")[0].removeprefix("def "))
    assert len(set(owners)) == len(owners) and set(owners) <= set(SKIPPED_TESTS), owners
    assert all(f"def {name}() -> None:" in source for name in SKIPPED_TESTS)
    marks = ("pytest.mark." + "skip", "pytest.mark." + "xfail", "pytest." + "xfail(")
    assert not [line for line in source if any(m in line for m in marks)]


# ── (iv) the population's first cases ─────────────────────────────────────────────────────────

#: The sha256 of the first 648 cases' inputs (``deck_population.rows_digest``) at P0's head
#: ``cc165f5``: a later stage may APPEND cases to ``page_space_population``, never change these.
FIRST_648_DIGEST = "4e5f2b5e4a59b00fb64d94d2e6168bc10171a30c034295f1842569982738b661"


def test_the_deck_population_begins_with_page_space_populations_own() -> None:
    cases = dp.deck_cases()
    own = (*pop.timeline_cases(), *pop.compare_cases())
    assert [dc.ident for dc in cases[: len(own)]] == [c.ident for c in own]
    assert all(dc.case is c for dc, c in zip(cases, own, strict=False))
    assert len(own) >= 648
    assert dp.rows_digest(cases[:648]) == FIRST_648_DIGEST
