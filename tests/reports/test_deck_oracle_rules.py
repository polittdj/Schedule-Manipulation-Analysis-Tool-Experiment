"""The deck oracle's own rules, judged on HAND-BUILT decks (LODESTAR 2.5.0, A177's G2 rulings).

R-7 — a row's identity. Two rows of a list may share their swimlane AND their name (the
population holds 39 such cases, 3 more in 2.3's deck cases); a rule keyed by ``(swimlane, name)``
then counts two rows as one. :mod:`reports.deck_oracle` identifies a drawn item by its WHOLE
identity in the case — ``(swimlane, name, start, finish, role)`` — and the page oracle's
``item_missing`` counts each row. One twin per rule of the class: those that false-faulted or
missed on the unamended oracle (``slide_pair``, ``task_twice`` / ``task_missing``,
``split_order``, ``lane_order``'s risk, ``field_not_shown`` — ``field_shown`` since
LODESTAR 2.7 —, the page oracle's ``item_missing``)
and the two that were sound (``page_fault``'s spelling map, ``link_wrong``'s notes).

R-8 — d.1 yields on the OLD slide's own faults. A list that fits one slide IS the old slide, byte
for byte (d.12 — the 2.4 compatibility promise), so the deck cannot fix what the old slide already
draws wrong: on a K = 1 deck that d.12 holds to the old slide, a page fault the old slide carries
IDENTICALLY (kind, owner, detail) is the advisory ``old_slide_fault`` — returned by
:func:`~reports.deck_oracle.advisories`, never by :func:`~reports.deck_oracle.judge`. THE LEDGER
of those old-slide defects is pinned here, case by case, from the OLD seam's own slides: any
change is red. The decks are hand-built: the product's layouts are INPUTS judged (as d.12 already
does), never an expectation.
"""

from __future__ import annotations

import copy
import datetime as dt
import json
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from typing import Any

import reports.page_space_population as pop
from reports import deck_oracle as do
from reports import deck_population as dp
from reports import page_space_oracle as pso
from reports.deck_oracle import DeckExpect
from schedule_forensics.reports import onepager as layout_engine
from schedule_forensics.web import onepager as page_timeline

# ── hand-built decks ──────────────────────────────────────────────────────────────────────────


def _expect(
    items: tuple[do.CaseItem, ...],
    extras: tuple[Any, ...] = (),
    links: tuple[tuple[str, str, str], ...] = (),
) -> DeckExpect:
    return DeckExpect(
        items=items,
        lanes=tuple(dict.fromkeys(i[0] for i in items)),
        title="t",
        extras=extras,
        unselected=(),
        links=links,
        old_left_off=(),
        old_layout_json=None,
        old_label_pt=3.4,
        at_the_floor=False,
    )


def _deck(*pages: dict[str, Any]) -> dict[str, Any]:
    return {
        "pages": list(pages),
        "size": [7.0, 5.0],
        "continued": [[] for _ in pages],
        "more": [[] for _ in pages],
    }


def _page(*items: dict[str, Any], lanes: tuple[str, ...] = ("Logistics",)) -> dict[str, Any]:
    return {"lanes": [{"name": n} for n in lanes], "items": list(items), "link_notes": []}


def _run(rule: Callable[[Any], None], deck: dict[str, Any], expect: DeckExpect) -> list[str]:
    d = do._Deck(deck, expect)
    rule(d)
    return [str(f) for f in d.out]


def _bar(
    name: str, key: str, start: str, finish: str, lane: int = 0, label: str = ""
) -> dict[str, Any]:
    """A Timeline bar as ``layout_json`` writes one (the fields the deck rules read)."""
    return {
        "lane": lane,
        "name": name,
        "key": key,
        "start": start,
        "finish": finish,
        "label": label or name,
        "kind": "item",
    }


def _moved(name: str, key: str, prior: tuple[str, str], current: tuple[str, str]) -> dict[str, Any]:
    """A Compare row that SLIPPED: its ghost (prior) and its current shape, both drawn."""
    return {
        "lane": 0,
        "name": name,
        "key": key,
        "status": "slipped",
        "kind": "item",
        "x0": 300.0,
        "x1": 340.0,
        "ghost_x0": 200.0,
        "ghost_x1": 240.0,
        "prior_start": prior[0],
        "prior_finish": prior[1],
        "current_start": current[0],
        "current_finish": current[1],
        "label": name,
    }


L = "Logistics"
A = (L, "Test", "2026-03-02", "2026-03-10", "row")
B = (L, "Test", "2026-06-01", "2026-06-10", "row")
MA = (L, "Test", "2026-03-09", "2026-03-17", "matched")
MB = (L, "Test", "2026-06-08", "2026-06-17", "matched")
ROW_A = _moved("Test", "a", ("2026-03-02", "2026-03-10"), ("2026-03-09", "2026-03-17"))
ROW_B = _moved("Test", "b", ("2026-06-01", "2026-06-10"), ("2026-06-08", "2026-06-17"))


# ── R-7: d.19 slide_pair ──────────────────────────────────────────────────────────────────────


def test_two_matched_rows_sharing_lane_and_name_each_whole_on_its_own_page_are_clean() -> None:
    """compare-264's shape (two distinct 'Structures' rows of one swimlane, one per page), with
    MOVED rows: each row's ghost and current shape on ONE page — no ``slide_pair``."""
    deck = _deck(_page(copy.deepcopy(ROW_A)), _page(copy.deepcopy(ROW_B)))
    assert _run(do._d19_slide_pair, deck, _expect((MA, MB))) == []


def test_one_rows_ghost_on_page_one_and_its_current_on_page_two_is_slide_pair() -> None:
    """Row A apart (ghost on page 1, current shape on page 2), row B whole on page 1: the deck
    names ``slide_pair`` for 'Test' on pages [1, 2], and each half on its page."""
    ghost, current = copy.deepcopy(ROW_A), copy.deepcopy(ROW_A)
    ghost["x0"] = ghost["x1"] = None
    current["ghost_x0"] = current["ghost_x1"] = None
    deck = _deck(_page(ghost, copy.deepcopy(ROW_B)), _page(current))
    found = _run(do._d19_slide_pair, deck, _expect((MA, MB)))
    assert "slide_pair [deck] 'Test' on pages [1, 2]" in found
    assert "slide_pair [page 1] 'Test': ghost and current shape apart" in found
    assert "slide_pair [page 2] 'Test': ghost and current shape apart" in found
    assert len(found) == 3, found


def test_two_rows_with_the_same_whole_identity_are_judged_by_count() -> None:
    """Two rows alike in swimlane, name AND dates: each whole on its own page is clean; a THIRD
    drawn copy (one of them drawn apart) is ``slide_pair``."""
    deck = _deck(_page(copy.deepcopy(ROW_A)), _page(copy.deepcopy(ROW_A) | {"key": "a2"}))
    assert _run(do._d19_slide_pair, deck, _expect((MA, MA))) == []
    ghost, current = copy.deepcopy(ROW_A), copy.deepcopy(ROW_A)
    ghost["x0"] = ghost["x1"] = None
    current["ghost_x0"] = current["ghost_x1"] = None
    deck = _deck(_page(ghost, copy.deepcopy(ROW_A) | {"key": "a2"}), _page(current))
    assert "slide_pair [deck] 'Test' on pages [1, 2]" in _run(
        do._d19_slide_pair, deck, _expect((MA, MA))
    )


# ── R-16: d.19 asks only for the sides the CASE'S window admits ───────────────────────────────

#: Row A's two sides as the case gives them: PRIOR 3/2 to 3/10, CURRENT 3/9 to 3/17 (bars).
SIDE_PRIOR: do.Side = ("2026-03-02", "2026-03-10", False)
SIDE_CURRENT: do.Side = ("2026-03-09", "2026-03-17", False)


def _windowed(window: tuple[str, str], prior: do.Side = SIDE_PRIOR) -> DeckExpect:
    """Row A (``MA``) under a date window, its sides from the CASE (``sides``), never the page."""
    return replace(_expect((MA,)), window=window, sides=((MA, prior, SIDE_CURRENT),))


def _apart() -> dict[str, Any]:
    """Row A split: its ghost alone on page 1, its current shape alone on page 2 (each page's
    scale padded to whole months — 3/1 to 7/1 — wider than any window below)."""
    ghost, current = copy.deepcopy(ROW_A), copy.deepcopy(ROW_A)
    ghost["x0"] = ghost["x1"] = None
    current["ghost_x0"] = current["ghost_x1"] = None
    pad = {"t0": "2026-03-01", "t1": "2026-07-01"}
    return _deck(_page(ghost) | pad, _page(current) | pad)


def _current_only() -> dict[str, Any]:
    """Row A drawn ONCE with its current shape and NO ghost, on a page padded 3/1 to 7/1."""
    item = copy.deepcopy(ROW_A)
    item["ghost_x0"] = item["ghost_x1"] = None
    return _deck(_page(item) | {"t0": "2026-03-01", "t1": "2026-07-01"})


def test_both_sides_inside_the_window_split_across_pages_is_slide_pair() -> None:
    """Window 3/1 to 6/30: PRIOR 3/2-3/10 and CURRENT 3/9-3/17 both touch it (3/2 <= 6/30 and
    3/10 >= 3/1; 3/9 <= 6/30 and 3/17 >= 3/1), so both shapes are asked for on ONE page: split
    over pages 1 and 2 is ``slide_pair`` on each page and on the deck (3 faults)."""
    found = _run(do._d19_slide_pair, _apart(), _windowed(("2026-03-01", "2026-06-30")))
    assert found == [
        "slide_pair [page 1] 'Test': ghost and current shape apart",
        "slide_pair [page 2] 'Test': ghost and current shape apart",
        "slide_pair [deck] 'Test' on pages [1, 2]",
    ], found


def test_a_side_finishing_on_the_windows_first_day_still_touches_it() -> None:
    """Window 3/10 to 6/30: PRIOR finishes 3/10 = the window's first day — inclusive days, it
    TOUCHES (3/2 <= 6/30 and 3/10 >= 3/10), so its ghost is asked for: drawn apart from the
    current shape (pages 1 and 2) is ``slide_pair``; drawn with no ghost at all is too."""
    expect = _windowed(("2026-03-10", "2026-06-30"))
    found = _run(do._d19_slide_pair, _apart(), expect)
    assert "slide_pair [page 1] 'Test': ghost and current shape apart" in found
    assert "slide_pair [deck] 'Test' on pages [1, 2]" in found
    assert _run(do._d19_slide_pair, _current_only(), expect) == [
        "slide_pair [page 1] 'Test': ghost and current shape apart"
    ]


def test_a_side_finishing_the_day_before_the_window_is_not_asked_for() -> None:
    """Window 3/11 to 6/30: PRIOR finishes 3/10, the day BEFORE (3/10 < 3/11) — wholly outside,
    the product draws no ghost and keeps the row: drawn once with its current shape only is
    CLEAN — although the page's own scale (padded 3/1 to 7/1) still holds 3/2-3/10."""
    expect = _windowed(("2026-03-11", "2026-06-30"))
    assert _run(do._d19_slide_pair, _current_only(), expect) == []
    # the CURRENT side (3/9-3/17 touches 3/11) is still asked for: no shape at all is a fault
    item = copy.deepcopy(ROW_A)
    item["ghost_x0"] = item["ghost_x1"] = item["x0"] = item["x1"] = None
    assert _run(do._d19_slide_pair, _deck(_page(item)), expect) == [
        "slide_pair [page 1] 'Test': ghost and current shape apart"
    ]


def test_a_milestone_side_is_judged_at_its_finish() -> None:
    """Window 3/1 to 6/30. A PRIOR MILESTONE stored 6/25 to 7/3 stands at its FINISH 7/3 (7/3 >
    6/30): wholly outside — no ghost asked, clean. The same dates as a BAR touch (6/25 <= 6/30):
    its ghost is asked for. A prior milestone stored 2/20 to 3/5 stands at 3/5 (inside): asked."""
    window = ("2026-03-01", "2026-06-30")
    assert (
        _run(
            do._d19_slide_pair,
            _current_only(),
            _windowed(window, ("2026-06-25", "2026-07-03", True)),
        )
        == []
    )
    bar = _windowed(window, ("2026-06-25", "2026-07-03", False))
    assert _run(do._d19_slide_pair, _current_only(), bar) == [
        "slide_pair [page 1] 'Test': ghost and current shape apart"
    ]
    early = _windowed(window, ("2026-02-20", "2026-03-05", True))
    assert _run(do._d19_slide_pair, _current_only(), early) == [
        "slide_pair [page 1] 'Test': ghost and current shape apart"
    ]


def test_with_no_window_both_sides_are_asked_for_as_before() -> None:
    """No window (every list case today): a moved row drawn with no ghost is ``slide_pair`` —
    R-16 changes nothing for a case without one."""
    assert _run(do._d19_slide_pair, _current_only(), _expect((MA,))) == [
        "slide_pair [page 1] 'Test': ghost and current shape apart"
    ]


# ── R-7: d.3 / d.4 by whole identity ──────────────────────────────────────────────────────────


def test_one_row_drawn_twice_and_its_namesake_never_is_task_twice_and_task_missing() -> None:
    deck = _deck(_page(_bar("Test", "a", A[2], A[3]), _bar("Test", "a", A[2], A[3])))
    expect = _expect((A, B))
    assert _run(do._d03_task_twice, deck, expect) == [
        "task_twice [deck] 'Test' drawn 2 times, the case has 1"
    ]
    assert _run(do._d04_task_missing, deck, expect) == [
        "task_missing [deck] 'Test': 1 of 1 not drawn (2026-06-01 to 2026-06-10)"
    ]
    clean = _deck(_page(_bar("Test", "a", A[2], A[3]), _bar("Test", "b", B[2], B[3])))
    assert _run(do._d03_task_twice, clean, expect) == []
    assert _run(do._d04_task_missing, clean, expect) == []


def test_a_row_drawn_with_dates_the_case_does_not_have_is_task_unknown() -> None:
    deck = _deck(_page(_bar("Test", "a", A[2], A[3]), _bar("Test", "b", B[2], "2026-06-11")))
    found = _run(do._d04_task_missing, deck, _expect((A, B)))
    assert [f.split(" ", 1)[0] for f in found] == ["task_missing", "task_unknown"], found


# ── R-7: d.9 split_order by the row's own dates ───────────────────────────────────────────────


def test_a_split_swimlane_with_namesakes_in_the_wrong_order_is_split_order() -> None:
    """June's 'Test' on page 1, March's on page 2: inverted — judged although the name repeats."""
    deck = _deck(_page(_bar("Test", "b", B[2], B[3])), _page(_bar("Test", "a", A[2], A[3])))
    assert _run(do._d09_split_order, deck, _expect((A, B))) == [
        "split_order [page 2] swimlane 'logistics': an item sorts before page 1's"
    ]
    right = _deck(_page(_bar("Test", "a", A[2], A[3])), _page(_bar("Test", "b", B[2], B[3])))
    assert _run(do._d09_split_order, right, _expect((A, B))) == []


# ── R-7: d.10 a risk in its own swimlane ──────────────────────────────────────────────────────


def _risk(name: str, lane: int, when: str) -> dict[str, Any]:
    return {"lane": lane, "name": name, "kind": "risk", "key": "", "start": when, "finish": when}


def test_a_risk_drawn_in_its_namesakes_swimlane_is_lane_order() -> None:
    """Two risks named 'Vendor' (Logistics 4/1, Mission 5/1); Logistics' drawn in Mission."""
    rl = (L, "Vendor", "2026-04-01", "2026-04-01", "risk")
    rm = ("Mission", "Vendor", "2026-05-01", "2026-05-01", "risk")
    lanes = (L, "Mission")
    wrong = _deck(_page(_risk("Vendor", 1, rl[2]), _risk("Vendor", 1, rm[2]), lanes=lanes))
    assert _run(do._d10_lane_order, wrong, _expect((rl, rm))) == [
        "lane_order [page 1] risk 'Vendor' away from its swimlane"
    ]
    right = _deck(_page(_risk("Vendor", 0, rl[2]), _risk("Vendor", 1, rm[2]), lanes=lanes))
    assert _run(do._d10_lane_order, right, _expect((rl, rm))) == []


# ── R-7: d.14 field_shown (field_not_shown until LODESTAR 2.7) ──────────────────────────────
#
# LEAD NOTE (anti-weakening, ADR-0564): these three twins judged ``field_not_shown`` — each drawn
# task shows its selected fields' run in its OWN label, two namesakes' runs matched (R-7, R-13
# OD-2). Item 10 (build 2: added fields go to the Excel export only) INVERTS the rule: a selected
# run on ANY page is ``field_shown``. Each twin keeps its namesake pair and now asserts the run
# is named wherever it stands — on its own label, on the other namesake's, on either of two that
# both hold it — and that labels with no run are clean.


def _labelled(row: do.CaseItem, key: str, run: str) -> dict[str, Any]:
    return _bar(row[1], key, row[2], row[3], label=f"{row[1]} (dates){run}")


def test_two_namesakes_showing_no_selected_field_are_clean_and_a_run_on_either_is_named() -> None:
    extras = (((L, "Test"), (("Stage", "S-A"),)), ((L, "Test"), (("Stage", "S-B"),)))
    deck = _deck(_page(_labelled(A, "a", ""), _labelled(B, "b", "")))
    assert _run(do._d14_field_shown, deck, _expect((A, B), extras)) == []
    # ... and a run that ONE namesake shows (its own, as 2.6 drew it) is named
    shown = _deck(_page(_labelled(A, "a", ""), _labelled(B, "b", " · Stage S-B")))
    assert _run(do._d14_field_shown, shown, _expect((A, B), extras)) == [
        "field_shown [page 1] a selected field's run '· Stage S-B' is shown"
    ]


def test_extras_keyed_by_the_whole_identity_are_named_on_either_namesake() -> None:
    """Keyed by the row's whole identity: each run shown on its OWN namesake (2.6's answer) and
    the two runs SWAPPED are named alike — a run is a fault wherever it stands."""
    extras = ((A, (("Stage", "S-A"),)), (B, (("Stage", "S-B"),)))
    want = [
        "field_shown [page 1] a selected field's run '· Stage S-A' is shown",
        "field_shown [page 1] a selected field's run '· Stage S-B' is shown",
    ]
    own = _deck(_page(_labelled(A, "a", " · Stage S-A"), _labelled(B, "b", " · Stage S-B")))
    assert _run(do._d14_field_shown, own, _expect((A, B), extras)) == want
    swapped = _deck(_page(_labelled(A, "a", " · Stage S-B"), _labelled(B, "b", " · Stage S-A")))
    assert _run(do._d14_field_shown, swapped, _expect((A, B), extras)) == want
    bare = _deck(_page(_labelled(A, "a", ""), _labelled(B, "b", "")))
    assert _run(do._d14_field_shown, bare, _expect((A, B), extras)) == []


def test_d14_names_each_field_of_a_namesakes_run_once_per_page() -> None:
    """A177's R-13 OD-2's two namesakes, each keyed by ``(swimlane, name)`` — runs ' · Stage A'
    and ' · Stage A · Phase B'. Shown on both labels (2.6's answer) each FIELD's run is named
    once on the page, whichever label holds it; on neither label, clean."""
    p, q = "Pour", "Ops"
    ta, tb = (q, p, "2026-03-02", "2026-03-06", "row"), (q, p, "2026-05-04", "2026-05-08", "row")
    extras = (((q, p), (("Stage", "A"),)), ((q, p), (("Stage", "A"), ("Phase", "B"))))
    both = _page(
        _bar(p, "a", ta[2], ta[3], label="Pour (d) · Stage A · Phase B"),
        _bar(p, "b", tb[2], tb[3], label="Pour (d) · Stage A"),
        lanes=(q,),
    )
    assert _run(do._d14_field_shown, _deck(both), _expect((ta, tb), extras)) == [
        "field_shown [page 1] a selected field's run '· Phase B' is shown",
        "field_shown [page 1] a selected field's run '· Stage A' is shown",
    ]
    none = _page(
        _bar(p, "a", ta[2], ta[3], label="Pour (d)"),
        _bar(p, "b", tb[2], tb[3], label="Pour (d)"),
        lanes=(q,),
    )
    assert _run(do._d14_field_shown, _deck(none), _expect((ta, tb), extras)) == []


# ── R-7: the two rules of the class that were SOUND (their twins, printed) ────────────────────


def test_link_notes_between_two_namesakes_across_pages_are_sound() -> None:
    """d.15 reads links by KEY; its notes by the other end's name and page — two namesakes on two
    pages, each page's note naming the other: clean; a page without its note: named."""
    p1 = _page(_bar("Test", "a", A[2], A[3]))
    p2 = _page(_bar("Test", "b", B[2], B[3]))
    p1["link_notes"] = ["logic link “Test” → “Test” (FS) is not drawn — “Test” is on slide 2."]
    p2["link_notes"] = ["logic link “Test” → “Test” (FS) is not drawn — “Test” is on slide 1."]
    expect = _expect((A, B), links=(("a", "b", "FS"),))
    found = _run(do._d15_link_wrong, _deck(p1, p2), expect)
    print("d.15 two namesakes across pages:", found)
    assert found == []
    p2["link_notes"] = []
    assert _run(do._d15_link_wrong, _deck(p1, p2), expect) == [
        "link_wrong [page 2] no note: 'Test' is on slide 1"
    ]


TODAY = dt.date(2026, 6, 1)


@cache
def _namesakes_page() -> str:
    """The OLD seam's own slide of a list with two rows 'Test' in one swimlane (an input)."""
    rows: tuple[pop.Row, ...] = (
        ("1", L, "Test", dt.date(2026, 3, 2), dt.date(2026, 3, 10), ""),
        ("2", L, "Test", dt.date(2026, 6, 1), dt.date(2026, 6, 10), ""),
        ("3", "Mission", "Launch", dt.date(2026, 9, 1), dt.date(2026, 9, 30), ""),
    )
    case = pop.Case("namesakes", "timeline", ("t",), TODAY, ("n.xlsx",), rows)
    st = pop.session(case)
    lay = page_timeline.onepager_layout(st, TODAY)
    assert lay is not None and not lay.left_off
    return json.dumps(layout_engine.layout_json(lay))


def test_page_fault_spelling_map_is_sound_for_two_namesakes() -> None:
    """d.1 hands the page oracle one ``(swimlane, name)`` per DRAWN item, spelled by the case:
    two namesakes on one real page are judged clean; one taken off the page is the page
    oracle's ``item_missing`` only when the page's own Expect asks for it (d.4 counts the
    deck)."""
    page = json.loads(_namesakes_page())
    items = (
        (L, "Test", "2026-03-02", "2026-03-10", "row"),
        (L, "Test", "2026-06-01", "2026-06-10", "row"),
        ("Mission", "Launch", "2026-09-01", "2026-09-30", "row"),
    )
    expect = replace(_expect(items), title=str(page["title"]))
    deck = _deck(page) | {"size": [page["row_h"], page["label_pt"]]}
    found = _run(do._d01_page_fault, deck, expect)
    print("d.1 two namesakes on one real page:", found)
    assert found == []
    assert [i["name"] for i in page["items"]].count("Test") == 2


# ── R-7: the page oracle's item_missing counts each row ───────────────────────────────────────


def _scene(items: list[tuple[Any, ...]], left_off: list[str]) -> pso.Scene:
    sc = pso.Scene(w=960, h=540)
    sc.lanes = [(0, L, [L], 21, 107, 80, 100, 6), (1, "Mission", ["Mission"], 21, 107, 100, 120, 6)]
    sc.items = items
    sc.left_off = left_off
    return sc


def _missing(sc: pso.Scene, expect: pso.Expect) -> list[str]:
    out: list[pso.Fault] = []
    pso._expect_faults(sc, expect, out)
    return [str(f) for f in out]


def test_one_of_two_namesakes_neither_drawn_nor_named_is_item_missing() -> None:
    two = pso.Expect((L,), ((L, "Test"), (L, "Test")), "")
    sc = _scene([(0, "Test", 0, "Test", False, None)], [])
    assert _missing(sc, two) == [
        "item_missing [expect] 'Test' of 'Logistics': not drawn, not named"
    ]
    sc = _scene(
        [(0, "Test", 0, "Test", False, None)], ["Logistics · Test (3/2/26 \u2013 3/10/26, row 2)"]
    )
    assert _missing(sc, two) == []
    sc = _scene([(0, "Test", 0, "Test", False, None), (1, "Test", 0, "Test", False, None)], [])
    assert _missing(sc, two) == []


def test_one_left_off_entry_names_one_row_never_both_namesakes() -> None:
    """Each ``left_off`` entry stands for ONE row (R-7): two rows of Logistics named 'Test', NONE
    drawn, and a single entry naming Logistics' 'Test' — by hand: 2 asked - 0 drawn - 1 named =
    1 missing. An entry that excused every namesake would leave nothing missing (D2b-r2v-r1's m6,
    the entry never used up). With a second entry: 2 - 0 - 2 = 0, clean."""
    two = pso.Expect((L,), ((L, "Test"), (L, "Test")), "")
    sc = _scene([], ["Logistics \u00b7 Test (3/2/26 \u2013 3/10/26, row 2)"])
    assert _missing(sc, two) == [
        "item_missing [expect] 'Test' of 'Logistics': not drawn, not named"
    ]
    sc = _scene(
        [],
        [
            "Logistics \u00b7 Test (3/2/26 \u2013 3/10/26, row 2)",
            "Logistics \u00b7 Test (6/1/26 \u2013 6/10/26, row 3)",
        ],
    )
    assert _missing(sc, two) == []


def test_a_row_named_left_off_in_another_swimlane_does_not_excuse_its_namesake() -> None:
    expect = pso.Expect((L, "Mission"), ((L, "Test"), ("Mission", "Test")), "")
    sc = _scene([], ["Logistics · Test (row 3)"])
    assert _missing(sc, expect) == [
        "item_missing [expect] 'Test' of 'Mission': not drawn, not named"
    ]
    sc = _scene([], ["Logistics · Test (row 3)", "Mission · Test (row 4)"])
    assert _missing(sc, expect) == []


def test_a_namesakes_left_off_entry_does_not_excuse_the_row_listed_first() -> None:
    """The twin above in the OTHER order: 'Mission' · 'Test' is asked for FIRST, and the only
    ``left_off`` entry names Logistics' 'Test'. Read by name alone, Mission's row would take that
    entry and Logistics' row would be the one called missing; the swimlane decides, so Mission's
    row is missing and Logistics' is named (D2b-r2v's M7)."""
    expect = pso.Expect((L, "Mission"), (("Mission", "Test"), (L, "Test")), "")
    sc = _scene([], ["Logistics · Test (row 3)"])
    assert _missing(sc, expect) == [
        "item_missing [expect] 'Test' of 'Mission': not drawn, not named"
    ]


# ── R-13 OD-1: a left_off entry names a row by the product's OWN format, never by a substring ──

#: Two rows of Logistics whose names nest ('464' is inside 'R1464'), each left off with its own
#: entry — the Timeline format and the Compare format (D2b-r2v-r2's ``probes/sub.py``).
NESTED = (((L, "464"), (L, "R1464")), ((L, "R1464"), (L, "464")))
NESTED_TIMELINE = [
    "Logistics \u00b7 R1464 (3/2/26 to 3/10/26, row 3)",
    "Logistics \u00b7 464 (3/2/26 to 3/10/26, row 2)",
]
NESTED_COMPARE = [
    "Logistics \u00b7 R1464 \u2014 slipped (prior 3/2/26 to 3/10/26, current 3/9/26 to 3/17/26)",
    "Logistics \u00b7 464 \u2014 new (current 3/2/26 to 3/10/26)",
]


def test_a_row_whose_name_is_inside_another_rows_name_is_named_by_its_own_entry() -> None:
    """A177's R-13 OD-1: '464' and 'R1464' both left off, each named by its own entry — in either
    order of the rows and of the entries, Timeline and Compare: clean. Read as "the FIRST entry
    CONTAINING the name", '464' takes 'R1464''s entry and 'R1464' is called missing. An entry
    names a row in the product's own words: ``f"{i.lane} · {i.name} ({item_when(i)}, …)"``
    (``reports/onepager.py``) and ``f"{r.lane} · {r.name} — {r.status} (…)"``
    (``reports/onepager_compare.py``)."""
    for entries in (NESTED_TIMELINE, NESTED_COMPARE):
        for items in NESTED:
            for left in (entries, entries[::-1]):
                assert _missing(_scene([], left), pso.Expect((L,), items, "")) == [], left


def test_an_entry_of_the_longer_name_never_excuses_the_shorter_one() -> None:
    """Only 'R1464' is named: '464' is missing in either order — its name inside another row's
    entry is not its entry (read as a substring, '464' took it and 'R1464' was called missing)."""
    for entries in (NESTED_TIMELINE, NESTED_COMPARE):
        for items in NESTED:
            assert _missing(_scene([], entries[:1]), pso.Expect((L,), items, "")) == [
                "item_missing [expect] '464' of 'Logistics': not drawn, not named"
            ], items


def test_a_risks_entry_or_another_swimlanes_never_names_a_row() -> None:
    """The swimlane is the part BEFORE `` · <name>`` (by its identity), so 'Mission' never names a
    Logistics row whose name it holds, nor does a risk's entry (``"risk: …"``) name a row."""
    expect = pso.Expect((L,), ((L, "464"),), "")
    for entry in (
        "Mission \u00b7 464 (3/2/26 to 3/10/26, row 2)",
        "risk: Logistics \u00b7 464 (3/2/26, row 2)",
        "Logistics \u00b7 464x (3/2/26 to 3/10/26, row 2)",
    ):
        assert _missing(_scene([], [entry]), expect) == [
            "item_missing [expect] '464' of 'Logistics': not drawn, not named"
        ], entry
    assert _missing(_scene([], ["LOGISTICS \u00b7 464 (3/2/26 to 3/10/26, row 2)"]), expect) == []


#: Each entry names ONLY its own row (F1: read from the right, 'Pour (phase 2)''s entry no longer
#: reads as one of 'Pour' by the tail ``" · Pour ("``) (JOIN-v's ``probes/m2twin.py``).
POUR = (((L, "Pour"), (L, "Pour (phase 2)")), ((L, "Pour (phase 2)"), (L, "Pour")))
POUR_TIMELINE = [
    "Logistics \u00b7 Pour (phase 2) (3/2/26 to 3/10/26, row 3)",
    "Logistics \u00b7 Pour (3/2/26 to 3/10/26, row 2)",
]
POUR_COMPARE = [
    "Logistics \u00b7 Pour (phase 2) \u2014 slipped"
    " (prior 3/2/26 to 3/10/26, current 3/9/26 to 3/17/26)",
    "Logistics \u00b7 Pour \u2014 new (current 3/2/26 to 3/10/26)",
]


def test_each_entry_names_only_its_own_row_never_a_shorter_namesake() -> None:
    """A177's R-13 OD-1 (JOIN-v's M2), after F1: 'Pour' and 'Pour (phase 2)' both left off, each
    with its own entry; each entry names only its own row (by the old prefix tail, 'Pour (phase
    2)''s named 'Pour' too). By hand: 2 rows asked - 0 drawn - 2 entries -> 0 missing, in every
    order of rows and entries, Timeline and Compare. The matching's own twin (an entry that CAN
    name two rows) is :func:`test_an_entry_naming_two_rows_is_given_by_a_maximum_matching`."""
    for entries in (POUR_TIMELINE, POUR_COMPARE):
        assert not pso._names_row(entries[0], L, "Pour")  # F1: phase 2's entry is not 'Pour''s
        assert not pso._names_row(entries[1], L, "Pour (phase 2)")
        for items in POUR:
            for left in (entries, entries[::-1]):
                assert _missing(_scene([], left), pso.Expect((L,), items, "")) == [], (items, left)


# ── F1 (JOIN-fix-v's onlyB.py): an entry names the ONE row the product wrote into it ──────────


def _named_by(entry: str, rows: tuple[tuple[str, str], ...]) -> list[str]:
    """The names of ``rows`` (all of Logistics) the oracle reads ``entry`` as naming."""
    return [name for _lane, name in rows if pso._names_row(entry, L, name)]


def _timeline_entry(name: str, row: int) -> str:
    """``reports/onepager.py``'s own words: ``f"{i.lane} · {i.name} ({item_when(i)}, {at})"``."""
    return f"Logistics · {name} (3/2/26 to 3/10/26, row {row})"


def _compare_entry(name: str, status: str = "new") -> str:
    """``reports/onepager_compare.py``'s own: ``f"{r.lane} · {r.name} — {r.status} (…)"``."""
    return f"Logistics · {name} — {status} (current 3/2/26 to 3/10/26)"


def _missing_names(left: list[str], rows: tuple[tuple[str, str], ...]) -> list[str]:
    return _missing(_scene([], left), pso.Expect((L,), rows, ""))


def _gone(name: str) -> str:
    return f"item_missing [expect] {name!r} of 'Logistics': not drawn, not named"


def test_the_longer_names_entry_alone_leaves_exactly_the_shorter_name_missing() -> None:
    """F1 (JOIN-fix-v's ``onlyB.py``): rows 'Pour' and 'Pour (phase 2)', and ONLY 'Pour (phase
    2)''s entry, in the Timeline's words and in the Compare's, in both orders of the rows. By
    hand: 2 asked - 0 drawn - 1 entry, and that entry is 'Pour (phase 2)''s (the product wrote
    that name into it) -> exactly 'Pour' missing. Read by the tail ``" · Pour ("`` the entry
    names 'Pour' too, and in one order of the rows 'Pour' takes it: 'Pour (phase 2)' is called
    missing - the right count, the WRONG row."""
    for entry in (
        "Logistics · Pour (phase 2) (3/2/26 to 3/10/26, row 3)",
        "Logistics · Pour (phase 2) — slipped (prior 3/2/26 to 3/10/26, current 3/9/26 to 3/17/26)",
    ):
        for rows in POUR:
            print([n for _l, n in rows], entry, _missing_names([entry], rows))
            assert _missing_names([entry], rows) == [_gone("Pour")], (rows, entry)


def test_each_of_two_nested_names_is_named_by_its_own_entry_only() -> None:
    """A name that is a PREFIX of another ('Pour' / 'Pour (phase 2)') or INSIDE another ('464' /
    'R1464'): each entry, in both formats, names exactly the one row the product wrote into it;
    both entries -> clean in every order; the shorter name's entry alone -> exactly the longer
    name missing."""
    for short, long in (("Pour", "Pour (phase 2)"), ("464", "R1464")):
        rows = ((L, short), (L, long))
        for make in (lambda n: _timeline_entry(n, 2), _compare_entry):
            assert _named_by(make(short), rows) == [short]
            assert _named_by(make(long), rows) == [long]
            for order in (rows, rows[::-1]):
                both = [make(short), make(long)]
                for left in (both, both[::-1]):
                    assert _missing_names(left, order) == [], (order, left)
                assert _missing_names([make(short)], order) == [_gone(long)], order
                assert _missing_names([make(long)], order) == [_gone(short)], order


#: Names that hold the entry's own separators — ``" ("``, ``" · "`` and ``" — "`` — beside the
#: shorter names they begin with.
HOLDERS = (
    (L, "Pour"),
    (L, "Pour (phase 2)"),
    (L, "Site"),
    (L, "Site · North"),
    (L, "Fit"),
    (L, "Fit — out"),
)


def test_a_name_holding_the_entrys_separators_is_named_by_its_own_entry() -> None:
    """Each of the six rows above, left off with its own entry, is named by that entry ONLY — in
    the Timeline's words and in the Compare's under every status the product writes: all six
    entries -> clean (and reversed); one row's entry missing -> exactly that row missing."""
    statuses = ("slipped", "pulled in", "start moved", "unchanged", "new", "removed", "ambiguous")
    for status in statuses:
        for make in (lambda n: _timeline_entry(n, 7), lambda n, s=status: _compare_entry(n, s)):
            entries = [make(name) for _lane, name in HOLDERS]
            for entry, (_lane, name) in zip(entries, HOLDERS, strict=True):
                assert _named_by(entry, HOLDERS) == [name], (entry, status)
            assert _missing_names(entries, HOLDERS) == []
            assert _missing_names(entries[::-1], HOLDERS[::-1]) == []
            for k, (_lane, name) in enumerate(HOLDERS):
                left = entries[:k] + entries[k + 1 :]
                assert _missing_names(left, HOLDERS) == [_gone(name)], (name, status)


def test_a_compare_entry_whose_name_reads_like_a_timeline_entry_names_only_its_row() -> None:
    """Rows 'Pour' and 'Pour (3/2/26 to 3/10/26, row 3)' (a name that reads like a Timeline
    entry's tail). The Compare entry of the long name is read from the RIGHT - its trailing group,
    then its status - and names the long row only: alone, it leaves exactly 'Pour' missing. Read
    from the left (the first ``" ("``) it is 'Pour''s Timeline entry."""
    long = "Pour (3/2/26 to 3/10/26, row 3)"
    rows = ((L, "Pour"), (L, long))
    entry = _compare_entry(long, "slipped")
    assert _named_by(entry, rows) == [long]
    assert _named_by(_compare_entry("Pour"), rows) == ["Pour"]
    assert _named_by(_timeline_entry("Pour", 3), rows) == ["Pour"]
    for order in (rows, rows[::-1]):
        assert _missing_names([entry], order) == [_gone("Pour")], order
        assert _missing_names([_compare_entry("Pour")], order) == [_gone(long)], order


def test_a_compare_entrys_status_is_never_read_as_part_of_the_name() -> None:
    """Rows 'Pour' and 'Pour — new'. 'Pour''s COMPARE entry ``"Logistics · Pour — new (…)"``
    names 'Pour' (its status stripped), never 'Pour — new'; 'Pour — new''s TIMELINE entry names
    'Pour — new' (a Timeline entry carries no status), never 'Pour'."""
    rows = ((L, "Pour"), (L, "Pour — new"))
    assert _named_by(_compare_entry("Pour"), rows) == ["Pour"]
    assert _named_by(_timeline_entry("Pour — new", 4), rows) == ["Pour — new"]
    for order in (rows, rows[::-1]):
        assert _missing_names([_compare_entry("Pour")], order) == [_gone("Pour — new")]
        assert _missing_names([_timeline_entry("Pour — new", 4)], order) == [_gone("Pour")]


def test_two_namesakes_each_need_an_entry_of_their_own_beside_a_longer_name() -> None:
    """R-7 in the product's words: two rows (Logistics, 'Test') - two entries -> clean, one ->
    exactly one 'Test' missing. Beside them 'Test (2)', with its own entry: its entry never
    stands in for a 'Test' (read by the tail ``" · Test ("`` it would, and 'Test (2)' would be
    the row called missing)."""
    for make in (lambda n: _timeline_entry(n, 5), _compare_entry):
        two = ((L, "Test"), (L, "Test"))
        assert _missing_names([make("Test"), make("Test")], two) == []
        assert _missing_names([make("Test")], two) == [_gone("Test")]
        three = ((L, "Test"), (L, "Test"), (L, "Test (2)"))
        for order in (three, three[::-1]):
            for left in ([make("Test"), make("Test (2)")], [make("Test (2)"), make("Test")]):
                assert _missing_names(left, order) == [_gone("Test")], (order, left)
            assert _missing_names([make("Test"), make("Test"), make("Test (2)")], order) == []


# ── F1-v (defects 2-4): a schedule's Unique ID, the product's statuses, the matching ───────────


def _schedule_entry(name: str, uid: int) -> str:
    """``reports/onepager.py``'s own words for a SCHEDULE's task: ``Words.at`` says ``Unique ID
    <uid>`` (``f"Unique ID {uid}"``, ``uid = str(task.uid)`` of the reader's ``int(raw)``)."""
    return f"Logistics · {name} (3/3/26 to 3/3/26, Unique ID {uid})"


def test_a_schedule_entry_names_its_row_by_its_unique_id_group() -> None:
    """F1-v defect 4: a schedule's ``left_off`` entry ends ``Unique ID <n>``, not ``row <n>``.
    Rows 'Pour' / 'Pour (phase 2)' (a prefix) and '464' / 'R1464' (inside), each left off with
    its own schedule entry: each entry names exactly its own row; both -> clean in every order;
    one alone -> exactly the other row missing. An oracle that reads only ``row <n>`` as a
    Timeline group names no row from a schedule's entry: every row is called missing."""
    for short, long in (("Pour", "Pour (phase 2)"), ("464", "R1464")):
        rows = ((L, short), (L, long))
        assert _named_by(_schedule_entry(short, 152), rows) == [short]
        assert _named_by(_schedule_entry(long, 160), rows) == [long]
        for order in (rows, rows[::-1]):
            both = [_schedule_entry(short, 152), _schedule_entry(long, 160)]
            for left in (both, both[::-1]):
                assert _missing_names(left, order) == [], (order, left)
            assert _missing_names(both[:1], order) == [_gone(long)], order
            assert _missing_names(both[1:], order) == [_gone(short)], order


def test_a_negative_unique_id_the_reader_accepts_still_names_its_row() -> None:
    """F1-v defect 3: the schedule reader takes a task's ``<UID>`` by ``int(raw)``, so ``-5`` is
    read, and the product writes ``"Lane A · Neg task (3/3/26 to 3/3/26, Unique ID -5)"`` into
    ``left_off`` (F1-v's ``probes/neguid.py``, through ``web.onepager.onepager_layout``; re-run
    by F1-fix-v). That entry names 'Neg task' and only it: alone -> clean; beside 'Neg task (2)'
    with ITS entry -> clean; without its entry -> exactly 'Neg task' missing. Read with
    ``Unique ID \\d+`` the entry names nothing and 'Neg task' is called missing."""
    lane = "Lane A"
    entry = "Lane A · Neg task (3/3/26 to 3/3/26, Unique ID -5)"
    other = "Lane A · Neg task (2) (3/3/26 to 3/3/26, Unique ID -6)"
    assert pso._names_row(entry, lane, "Neg task")
    assert not pso._names_row(entry, lane, "Neg task (2)")
    assert not pso._names_row(other, lane, "Neg task")
    rows = ((lane, "Neg task"), (lane, "Neg task (2)"))
    for order in (rows, rows[::-1]):
        for left in ([entry, other], [other, entry]):
            assert _missing(_scene([], left), pso.Expect((lane,), order, "")) == [], left
        assert _missing(_scene([], [other]), pso.Expect((lane,), order, "")) == [
            "item_missing [expect] 'Neg task' of 'Lane A': not drawn, not named"
        ], order
    single = pso.Expect((lane,), rows[:1], "")
    assert _missing(_scene([], [entry]), single) == []


def test_every_status_the_product_writes_is_stripped_and_never_read_as_the_name() -> None:
    """F1-v (the oracle's statuses are its own list): for EVERY word of the product's
    ``onepager_compare.STATUSES``, 'Pour (phase 2)''s Compare entry names 'Pour (phase 2)' only
    and 'Pour''s names 'Pour' only; alone, each leaves exactly the other row missing. A status
    the oracle does not know leaves its entry unread (a false ``item_missing``): red here."""
    from schedule_forensics.reports import onepager_compare as compare_engine

    rows = ((L, "Pour"), (L, "Pour (phase 2)"))
    assert len(compare_engine.STATUSES) == 7, compare_engine.STATUSES
    for status in compare_engine.STATUSES:
        for short, long in (("Pour", "Pour (phase 2)"), ("Pour (phase 2)", "Pour")):
            assert _named_by(_compare_entry(short, status), rows) == [short], status
            for order in (rows, rows[::-1]):
                assert _missing_names([_compare_entry(short, status)], order) == [_gone(long)]


#: Two rows whose product text is ONE string: swimlane 'A · B' with 'C', and swimlane 'A' with
#: 'B · C' — ``"A · B · C (…)"`` names both. A second entry spells the first swimlane 'a · b'
#: (the same swimlane by :func:`~reports.page_space_oracle._fold`), so it names ONLY 'C' of
#: 'A · B' (F1-v's ``probes/ma_twin.py``).
SPLIT = (("A · B", "C"), ("A", "B · C"))
SPLIT_BOTH = "A · B · C (3/2/26 to 3/10/26, row 2)"
SPLIT_ONE = "a · b · C (3/2/26 to 3/10/26, row 3)"


def _split_missing(left: list[str], rows: tuple[tuple[str, str], ...]) -> list[str]:
    sc = pso.Scene(w=960, h=540)
    sc.lanes = [
        (0, "A · B", ["A · B"], 21, 107, 80, 100, 6),
        (1, "A", ["A"], 21, 107, 100, 120, 6),
    ]
    sc.left_off = left
    return _missing(sc, pso.Expect(("A · B", "A"), rows, ""))


def test_an_entry_naming_two_rows_is_given_by_a_maximum_matching() -> None:
    """A177's R-13 OD-2 after F1 (F1-v defect 2): an entry CAN still name two rows when their
    product text is one string. Both rows left off; ``SPLIT_BOTH`` names both, ``SPLIT_ONE`` names
    'C' only. By hand: 2 asked - 0 drawn - 2 entries, and a matching of size 2 exists ('C' <-
    ``SPLIT_ONE``, 'B · C' <- ``SPLIT_BOTH``) -> clean in every order of rows and entries. First
    come with no augmenting step, rows ['C', 'B · C'] with entries [``SPLIT_BOTH``, ``SPLIT_ONE``]:
    'C' takes ``SPLIT_BOTH`` and 'B · C' is left with none -> 1 false ``item_missing``. With only
    ``SPLIT_ONE``: exactly 'B · C' missing, in both orders."""
    assert _named_by_lanes(SPLIT_BOTH) == list(SPLIT)
    assert _named_by_lanes(SPLIT_ONE) == [SPLIT[0]]
    for rows in (SPLIT, SPLIT[::-1]):
        for left in ([SPLIT_BOTH, SPLIT_ONE], [SPLIT_ONE, SPLIT_BOTH]):
            assert _split_missing(left, rows) == [], (rows, left)
        assert _split_missing([SPLIT_ONE], rows) == [
            "item_missing [expect] 'B · C' of 'A': not drawn, not named"
        ], rows


def _named_by_lanes(entry: str) -> list[tuple[str, str]]:
    return [(lane, name) for lane, name in SPLIT if pso._names_row(entry, lane, name)]


# ── R-8: d.1 yields on the OLD slide's own faults ─────────────────────────────────────────────

#: THE LEDGER (R-8): the K = 1 cases whose OLD slide — the OLD seam's one-page layout, which d.12
#: holds the deck to byte for byte — carries a page fault, with each fault's page-oracle kind and
#: owner and how many. Re-derived from the old slides (ATK-O's ledger is testimony): OS-1 a
#: swimlane chip's NAME runs off the slide at the widest limits; OS-2 the year labels of a
#: 38-44-year span stand on each other. Any change is red.
LEDGER: dict[str, dict[tuple[str, str], int]] = {
    "timeline-A26-limits-widest": {("off_slide", "legend:4"): 1},
    "compare-A17-limits-widest": {("off_slide", "legend:8"): 1},
    "timeline-A28-years-44": {("text_on_text", "frame"): 41},
    "compare-A19-years-38": {("text_on_text", "frame"): 35},
}


@cache
def _old_case(ident: str) -> tuple[str, DeckExpect]:
    """``(the old slide as JSON text, the case's expectation)`` for a 2.3 deck case."""
    (dc,) = [c for c in dp.deck23_cases() if c.ident == ident]
    old = dp.old_layout(dc)
    expect = dp.deck_expect(dc, dp.session(dc), old)
    return json.dumps(expect.old_layout_json), expect


def _one_page(ident: str) -> tuple[dict[str, Any], DeckExpect]:
    """The K = 1 deck d.12 asks for: page 1 IS the old slide."""
    text, expect = _old_case(ident)
    page = json.loads(text)
    deck = {
        "pages": [page],
        "size": [page["row_h"], page["label_pt"]],
        "continued": [[]],
        "more": [[]],
    }
    return deck, expect


def _parsed(found: list[do.DeckFault]) -> Counter[tuple[str, str]]:
    """``(page-oracle kind, owner)`` of each d.1 fault (its detail is the page fault's text)."""
    out: Counter[tuple[str, str]] = Counter()
    for f in found:
        kind, rest = f.detail.split(" [", 1)
        out[(kind, rest.split("] ", 1)[0])] += 1
    return out


def test_the_ledger_of_old_slide_faults_is_exactly_these_four() -> None:
    for ident, ledger in LEDGER.items():
        deck, expect = _one_page(ident)
        assert expect.old_label_pt >= do._deck_floor()[1] and not expect.old_left_off, ident
        assert do.judge(deck, expect, strict=True) == [], ident
        yielded = [f for f in do.advisories(deck, expect) if f.kind == "old_slide_fault"]
        print(ident, dict(_parsed(yielded)))
        assert dict(_parsed(yielded)) == ledger, ident
        assert {f.where for f in yielded} == {"page 1"}, ident


def test_the_old_slide_faults_of_every_case_that_fits_one_slide_are_exactly_the_ledger() -> None:
    """THE CENSUS (D2b-r2v's defect 1: the test above reads only the ledger's own four cases, so a
    fifth old-slide defect elsewhere went unseen). EVERY deck case whose OLD seam fits one slide
    (:func:`~reports.deck_oracle._fits_one`, d.12's test) is judged as the K = 1 deck d.12 asks
    for — page 1 IS its old slide — and the old-slide faults d.1 yields over the WHOLE population
    must be exactly :data:`LEDGER`; a case outside the ledger yields none, and nothing else is
    named on any of them. A D2b schedule case is in it since A177's R-1 joined the family at the
    carry-in (``DeckCase.schedule``): 31 of its 33 fit (the SSI pair's two do not — 829 / 837
    left off at 3.4 pt by the OLD seam: their decks are judged whole by d.1-d.20). Excluded BY
    NAME, and counted: a ``d2b`` case wired to neither ``schedule`` nor ``sched`` (none)."""
    cases = dp.deck_cases()
    waiting = [
        dc.ident for dc in cases if dc.family == "d2b" and dc.schedule is None and dc.sched is None
    ]
    assert len(waiting) in (0, len(pop.schedule_cases())), waiting
    yielded: dict[str, dict[tuple[str, str], int]] = {}
    other: dict[str, list[str]] = {}
    fits: Counter[str] = Counter()
    for dc in cases:
        if dc.ident in waiting:
            continue
        old = dp.old_layout(dc)
        expect = dp.deck_expect(dc, dp.session(dc), old)
        if not do._fits_one(expect):
            continue
        fits[dc.family] += 1
        page = json.loads(json.dumps(expect.old_layout_json))
        deck = {
            "pages": [page],
            "size": [page["row_h"], page["label_pt"]],
            "continued": [[]],
            "more": [[]],
        }
        d = do._Deck(deck, expect)
        do._d01_page_fault(d)
        mine = _parsed([f for f in d.out if f.kind == "old_slide_fault"])
        if mine:
            yielded[dc.ident] = dict(mine)
        if any(f.kind != "old_slide_fault" for f in d.out):
            other[dc.ident] = [str(f) for f in d.out if f.kind != "old_slide_fault"]
    print(f"{len(cases)} cases, {len(waiting)} d2b not yet wired; fit one slide {dict(fits)}")
    print("yielded:", yielded)
    # the census itself cannot shrink unseen: P0's 526 population lists that fit (the 648 less
    # its 122 that do not), D2b's 31 (R-1), 2.3's 22 and this module's 19 schedules (each printed
    # by the census). PIN MOVED (LODESTAR 2.7, build 2, item 10 — no extras on a label): the
    # schedules that fit went 13 -> 19 (17 Timeline + 2 Compare, the F3 census of
    # ``test_onepager_deck_layout``); the six newly fitting are the 120-task schedules with 2 or 6
    # fields (1 and 3 swimlanes, and 8 with 2) and the 120-task Compare.
    # LEAD NOTE (LODESTAR 2.9): one task per row, two on a long list, makes a list taller, so 20
    # lists, 3 of 2.3's and 8 schedules more need a second slide (526, 22 and 19 before)
    assert dict(fits) == {
        "population": 506,
        "d2b": 31,
        "deck23": 19,
        "schedule": 11,
    }
    assert other == {}
    assert yielded == LEDGER


def test_a_fault_the_old_slide_lacks_on_a_k1_deck_is_a_page_fault() -> None:
    """The old slide's own chip fault stays advisory; a label the deck moved off is a fault."""
    deck, expect = _one_page("timeline-A26-limits-widest")
    item = deck["pages"][0]["items"][0]
    item["label_x"] = 990.0
    found = [f for f in do.judge(deck, expect, strict=True) if f.kind == "page_fault"]
    assert found and all("item:0" in f.detail for f in found), found
    assert dict(_parsed(found)).keys() >= {("off_slide", "item:0")}
    yielded = [f for f in do.advisories(deck, expect) if f.kind == "old_slide_fault"]
    assert dict(_parsed(yielded)) == {("off_slide", "legend:4"): 1}


def test_the_old_fault_moved_further_is_not_identical_and_is_a_page_fault() -> None:
    """Identical means kind, owner AND detail: the same chip, moved, is the deck's own fault."""
    deck, expect = _one_page("timeline-A26-limits-widest")
    chip = deck["pages"][0]["legend"][4]
    chip["x"] = float(chip["x"]) + 40.0
    found = [f for f in do.judge(deck, expect, strict=True) if f.kind == "page_fault"]
    assert ("off_slide", "legend:4") in _parsed(found), found
    assert not [f for f in do.advisories(deck, expect) if f.kind == "old_slide_fault"]


def test_the_old_slides_fault_on_a_two_page_deck_is_a_page_fault() -> None:
    deck, expect = _one_page("timeline-A26-limits-widest")
    deck["pages"].append(copy.deepcopy(deck["pages"][0]))
    deck["continued"].append([])
    deck["more"].append([])
    found = [f for f in do.judge(deck, expect, strict=True) if f.kind == "page_fault"]
    assert _parsed(found)[("off_slide", "legend:4")] == 2, found
    assert not [f for f in do.advisories(deck, expect) if f.kind == "old_slide_fault"]


def test_a_k1_deck_d12_does_not_hold_to_the_old_slide_keeps_its_page_fault() -> None:
    """An old slide under the 5.0-pt floor is not the deck's promise: its fault is the deck's."""
    deck, expect = _one_page("timeline-A26-limits-widest")
    expect = replace(expect, old_label_pt=4.6)
    found = [f for f in do.judge(deck, expect) if f.kind == "page_fault"]
    assert dict(_parsed(found)) == {("off_slide", "legend:4"): 1}
    assert not [f for f in do.advisories(deck, expect) if f.kind == "old_slide_fault"]


def test_old_slide_fault_is_never_returned_by_judge() -> None:
    assert "old_slide_fault" not in do.KINDS
    assert "old_slide_fault" in do.YIELD_KINDS
    deck, expect = _one_page("compare-A17-limits-widest")
    for strict in (False, True):
        assert all(f.kind != "old_slide_fault" for f in do.judge(deck, expect, strict=strict))
    assert [f.kind for f in do.advisories(deck, expect)] == ["old_slide_fault"]


# ── R-6: d.1 hands each page NO extras run (LODESTAR 2.7, item 10) ──────────────────────────
#
# LEAD NOTE (anti-weakening, ADR-0564): until 2.7 d.1 handed each page its items' extras runs
# (R-6) and these twins proved a label with its OWN run clean and another's named. Item 10 takes
# every run off the slide, so d.1 hands none: the twins now prove the old label ALONE is clean,
# and that the 2.6 label (its own run), another item's run, two namesakes' runs (own or swapped,
# by either key) and a run neither has are each ``dates_not_once`` on that item.

S8_RUN_1 = (("Stage (Text3)", "S1"), ("Phase (Text2)", "P1"))
S8_RUN_2 = (("Stage (Text3)", "S2"),)
S8_RUN_3 = (("Stage (Text3)", "S3-x"), ("Phase (Text2)", "P3-x"))
LA = "Lane A"
S8_ROWS = (
    (LA, "Activity 1", "2026-03-02", "2026-03-04", "row"),
    (LA, "Activity 2", "2026-03-02", "2028-03-31", "row"),
    (LA, "Activity 3", "2026-03-09", "2026-03-11", "row"),
)
DASH = chr(0x2013)


@cache
def _s8_page() -> str:
    """The OLD seam's slide of D2b's S8 (two 2-day bars with NO date runs, each its old label —
    and until LODESTAR 2.7 then its selected fields; a long bar with its runs) — an input, as
    JSON text."""
    (case,) = [c for c in pop.schedule_cases() if c.ident == "s8-extras-no-date-runs-timeline"]
    lay, _expect = pop.build_schedule(case)
    return json.dumps(layout_engine.layout_json(lay))


def _s8_deck(
    rows: tuple[do.CaseItem, ...], extras: tuple[Any, ...], **labels: str
) -> tuple[dict[str, Any], DeckExpect]:
    page = json.loads(_s8_page())
    # the page's items in the ROWS' order, each found by its own dates: since LODESTAR 2.9 a slide
    # is laid out by finish, and Activity 2 finishes last
    dates = [(row[2], row[3]) for row in rows]
    page["items"].sort(key=lambda item: dates.index((item["start"], item["finish"])))
    for i, item in enumerate(page["items"]):
        item["name"] = rows[i][1]
        item["label"] = labels.get(f"label{i}", item["label"])
    deck = _deck(page) | {"size": [page["row_h"], page["label_pt"]]}
    return deck, replace(_expect(rows, extras), title=str(page["title"]))


def test_d1_judges_a_no_run_label_as_its_old_label_alone() -> None:
    """S8 as one page, extras keyed ``(swimlane, name)`` as ``deck_population`` writes them: the
    2.7 slide (no run on any label) is clean; the 2.6 label — its OWN run after the old label —
    and ANOTHER item's run on item 0 are each that page's ``dates_not_once``."""
    extras = (
        ((LA, "Activity 1"), S8_RUN_1),
        ((LA, "Activity 2"), S8_RUN_2),
        ((LA, "Activity 3"), S8_RUN_3),
    )
    deck, expect = _s8_deck(S8_ROWS, extras)
    found = _run(do._d01_page_fault, deck, expect)
    print("d.1 S8 by (swimlane, name):", found)
    assert found == []
    own = f"Activity 1 (3/2/26 {DASH} 3/4/26) · Stage (Text3) S1 · Phase (Text2) P1"
    other = f"Activity 1 (3/2/26 {DASH} 3/4/26) · Stage (Text3) S3-x · Phase (Text2) P3-x"
    for label in (own, other):
        deck, expect = _s8_deck(S8_ROWS, extras, label0=label)
        found = _run(do._d01_page_fault, deck, expect)
        assert len(found) == 1, found
        assert found[0].startswith("page_fault [page 1] dates_not_once [item:0]"), found


def test_d1_runs_of_two_namesakes_are_named_by_either_key() -> None:
    """Items 0 and 2 renamed 'Twin' (one swimlane, one name, their own dates): with no run, clean
    by either key; each label with its OWN run (2.6's answer) and the two runs SWAPPED are named
    on both items, whether the extras are keyed by the whole row or by ``(swimlane, name)``; a
    run NEITHER namesake has is named too."""
    rows = (
        (LA, "Twin", "2026-03-02", "2026-03-04", "row"),
        S8_ROWS[1],
        (LA, "Twin", "2026-03-09", "2026-03-11", "row"),
    )
    whole = ((rows[0], S8_RUN_1), (rows[1], S8_RUN_2), (rows[2], S8_RUN_3))
    pair = (((LA, "Twin"), S8_RUN_1), ((LA, "Activity 2"), S8_RUN_2), ((LA, "Twin"), S8_RUN_3))
    bare = {
        "label0": f"Twin (3/2/26 {DASH} 3/4/26)",
        "label2": f"Twin (3/9/26 {DASH} 3/11/26)",
    }
    own = {
        "label0": f"Twin (3/2/26 {DASH} 3/4/26) · Stage (Text3) S1 · Phase (Text2) P1",
        "label2": f"Twin (3/9/26 {DASH} 3/11/26) · Stage (Text3) S3-x · Phase (Text2) P3-x",
    }
    swapped = {
        "label0": f"Twin (3/2/26 {DASH} 3/4/26) · Stage (Text3) S3-x · Phase (Text2) P3-x",
        "label2": f"Twin (3/9/26 {DASH} 3/11/26) · Stage (Text3) S1 · Phase (Text2) P1",
    }
    for extras in (whole, pair):
        assert _run(do._d01_page_fault, *_s8_deck(rows, extras, **bare)) == []
        for labels in (own, swapped):
            found = _run(do._d01_page_fault, *_s8_deck(rows, extras, **labels))
            print("d.1 two namesakes:", found)
            assert [f.split(" ")[4] for f in found] == ["[item:0]", "[item:2]"], found
            assert all(f.startswith("page_fault [page 1] dates_not_once") for f in found), found
    neither = dict(bare, label0=f"Twin (3/2/26 {DASH} 3/4/26) · Stage (Text3) S9")
    found = _run(do._d01_page_fault, *_s8_deck(rows, pair, **neither))
    assert len(found) == 1 and "dates_not_once [item:0]" in found[0], found
