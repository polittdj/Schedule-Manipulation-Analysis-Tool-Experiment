"""LODESTAR 2.5.0, stage Pa (PLAN-R 1.2) — the PAGES: ``Deck``, ``build_deck``,
``build_compare_deck``, one page first at 5.0 pt, the fill and the whole-swimlane cut, one size /
one gutter / one timescale per deck, "(continued)", deck colours, notes and links over the whole
list, the seams' own cache slots, and the headline / subtitle counts.

Every expected value is typed here from the case or computed by this module's own arithmetic,
never read back from the rule under test. NUMBERS and LAW 1 lines are marked for the lead's model
(stage E).
"""

from __future__ import annotations

import datetime as dt
import gzip
import json
import os
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict, replace
from functools import cache
from pathlib import Path
from typing import Any

import pytest

import reports.page_space_population as pop
from reports import deck_population as dp
from reports.test_onepager_progress_layout import _with
from reports.test_onepager_schedule_tables import FIXTURES, _doc, _mspdi, _task
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports import onepager_risks as op_risks
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_desk import LodestarState


def _compare_scene(case: pop.Case, per_row: int) -> Any:
    """The WHOLE comparison's scene of ``case``, its rows holding at most ``per_row`` items."""
    st = pop.session(case)
    doc, _omitted = page_compare.onepager_compare_view(st)
    assert doc is not None and doc.rows, case.ident
    engine = oc._compare(doc, case.today, "t").at(per_row)
    return engine.scene(engine.total, True)


def test_compare_rows_pack_prefix_stable() -> None:
    """U1 (planP E3, Compare): a prefix of a swimlane's own order packs onto exactly the rows it
    holds in the whole swimlane's packing — :func:`~.onepager.take_row` is online — so a page that
    takes a prefix never re-shuffles what it shows. Checked on every 6th Compare pair of the
    population, three sizes, three prefix lengths per swimlane, two items a row (R-A193-21; one a
    row is a new row for each). TWIN (in-test): every OTHER row (not a prefix) packs onto other
    rows in some swimlane — the check can fail. (Lead note: the scene is taken from the engine, not
    from ``settle_capacity``, since LODESTAR 2.9: the packing is the engine's.)"""
    checked = differing = twin_checked = twin_differing = shared = 0
    x0 = 112.0
    for case in pop.compare_cases()[::6]:
        sc = _compare_scene(case, 2)
        for ordered in sc.by_lane.values():  # each swimlane's own order
            for label_pt, row_h in ((5.0, 7.0), (4.2, 5.5), (8.0, 13.33)):
                whole, _n = sc.pack(ordered, label_pt, row_h, x0)
                shared += len({p.row for p in whole}) < len(whole)
                for m in sorted({1, len(ordered) // 2, len(ordered) - 1} - {0}):
                    part, _k = sc.pack(ordered[:m], label_pt, row_h, x0)
                    checked += 1
                    differing += [p.row for p in part] != [p.row for p in whole[:m]]
                if len(ordered) >= 4:
                    sub, _k = sc.pack(ordered[::2], label_pt, row_h, x0)
                    twin_checked += 1
                    twin_differing += [p.row for p in sub] != [p.row for p in whole[::2]]
    print(f"U1 compare prefix-stability: checked {checked} differing {differing}, shared {shared}")
    print(f"U1 twin (every other row): checked {twin_checked} differing {twin_differing}")
    assert checked > 100 and differing == 0 and shared > 100
    assert twin_differing > 0


# ── hand lists (every item, date and name typed here) ────────────────────────────────────────

TODAY = dt.date(2026, 6, 1)
A0, A1 = dt.date(2026, 3, 2), dt.date(2026, 11, 27)  # a long bar: every two of them overlap
FIVE = 'Area & "Team" <b>\'s'  # the five marks (LAW 1)
SENT = "S1<b>&\"'"  # an UNSELECTED field's value (LAW 1): on no page, in no note, in no JSON
SELECTED = (("sel", "Sel"),)


def _it(lane: str, name: str, start: dt.date, finish: dt.date, row: int, **kw: Any) -> Any:
    """One item of a hand list, keyed ``k<row>``; every item carries the unselected sentinel."""
    extras = kw.pop("extras", (("unsel", SENT),))
    return op.OnePagerItem(lane, name, start, finish, row, None, f"k{row}", extras=extras, **kw)


def _tall(lane: str, n: int, row0: int, name: str = "Task") -> list[Any]:
    """``n`` bars of ``lane`` that all overlap (each needs its own row), dated one day apart so
    the date order is the sheet order."""
    return [_it(lane, f"{name} {i + 1}", A0 + dt.timedelta(days=i), A1, row0 + i) for i in range(n)]


def _deck(items: Sequence[Any], **kw: Any) -> Any:
    return op.build_deck(list(items), TODAY, "Deck test", "Deck test subtitle", **kw)


def _old(items: Sequence[Any], **kw: Any) -> Any:
    return op.build_layout(list(items), TODAY, "Deck test", "Deck test subtitle", **kw)


def _js(deck: Any) -> str:
    return json.dumps(op.deck_json(deck))


def _fits_one(n: int) -> bool:
    """Whether ``n`` overlapping bars in one swimlane are ONE page at 5.0 pt (the deck's try)."""
    return len(_deck(_tall("Solo", n, 2)).pages) == 1


@cache
def _capacity() -> int:
    """The most overlapping bars ONE swimlane holds on one page at the floor — measured by the
    deck's own one-page try (printed; every hand list below is sized from it)."""
    lo, hi = 1, 200
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _fits_one(mid):
            lo = mid
        else:
            hi = mid
    print(f"one swimlane holds {lo} overlapping bars on one page at 5.0 pt")
    return lo


def _lanes(*sizes: int, prefix: str = "Lane") -> list[Any]:
    out: list[Any] = []
    for n, size in enumerate(sizes):
        out += _tall(f"{prefix} {chr(65 + n)}", size, 2 + 1000 * n)
    return out


# ── F2 / F3 / U4: the one page is the old slide ──────────────────────────────────────────────


def _old_fits(old: Any) -> bool:
    return not old.left_off and old.label_pt >= op.DECK_FLOOR[1] - 1e-9 and not old.legend_note


def test_a_list_that_fits_one_page_is_the_old_slide() -> None:
    """F2 (NUMBERS): every 4th population case the OLD seam fits at >= 5.0 pt with no chip note
    is ONE page, byte for byte the old ``layout_json`` (the census test of ``test_onepager_deck``
    takes all 506). TWIN (mutant 7): a ``build_deck`` that always re-lays at the deck ladder."""
    seen = equal = 0
    for dc in dp.deck_cases()[:648][::4]:
        st = dp.session(dc)
        old = dp.old_layout(dc)
        if not _old_fits(old):
            continue
        seen += 1
        if dc.kind == "compare":
            deck = page_compare.onepager_compare_deck(st, dp.today(dc))
            same = [oc.compare_layout_json(p) for p in deck.pages] == [oc.compare_layout_json(old)]
        else:
            deck = page_timeline.onepager_deck(st, dp.today(dc))
            same = [op.layout_json(p) for p in deck.pages] == [op.layout_json(old)]
        equal += bool(same) and json.dumps(_plain(deck.pages[0])) == json.dumps(_plain(old))
    print(f"F2: fitting cases {seen}, one page byte-equal {equal}")
    assert seen > 100 and equal == seen


def _plain(page: Any) -> Any:
    return (
        oc.compare_layout_json(page) if isinstance(page, oc.CompareLayout) else op.layout_json(page)
    )


def test_a_schedule_that_fits_one_page_is_the_old_slide() -> None:
    """F3: the schedule family's decks whose OLD slide fits at >= 5.0 pt (10 Timeline + 1
    Compare, counted and printed) are each ONE page, byte for byte the old slide. TWIN: mutant 7.

    PIN MOVED (LODESTAR 2.7, build 2, item 10 — no extras on a label): 12 + 1 -> 17 + 2; the
    five Timeline schedules of 120 tasks with 2 or 6 fields (1 and 3 swimlanes; 8 with 2) and
    the 120-task Compare now fit one slide. LEAD NOTE (LODESTAR 2.9): 17 + 2 -> 10 + 1, the lists
    are taller (one task per row, two on a long list)."""
    seen: Counter[str] = Counter()
    for dc in dp.schedule_family():
        st = dp.session(dc)
        old = dp.old_layout(dc)
        if not _old_fits(old):
            continue
        seam = (
            page_compare.onepager_compare_deck
            if dc.kind == "compare"
            else page_timeline.onepager_deck
        )
        deck = seam(st, dp.today(dc))
        assert len(deck.pages) == 1, dc.ident
        assert json.dumps(_plain(deck.pages[0])) == json.dumps(_plain(old)), dc.ident
        seen[dc.kind] += 1
    print(f"F3: schedule decks that are the old slide {dict(seen)}")
    assert seen == Counter({"timeline": 10, "compare": 1})


# ── the size, the fill and the cut ───────────────────────────────────────────────────────────


def _counts(engine: Any) -> list[tuple[tuple[float, float], int]]:
    """The fill's slide count at EVERY ladder pair (the deck's own fill — what the size search
    reads; this test judges the SEARCH, top-down, not the fill)."""
    pager = op._Pager(engine)
    out = []
    for pair in op.DECK_LADDER:
        runs = pager.fill(pair)
        assert runs is not None
        out.append((pair, len(runs)))
    return out


def test_the_largest_size_that_keeps_the_fewest_pages() -> None:
    """NUMBERS: the deck is drawn at the FIRST ladder pair, searched TOP-DOWN (14.0 pt first),
    whose fill needs no more slides than the fill at 5.0 pt — every page at it. A hand list of
    three swimlanes of 0.45 x capacity bars: two slides at 5.0 pt, and still two at a larger
    size. TWINS: mutant 1b (the first ascending hit, always the floor) -> red here; mutant 1a
    (ascending, stop at the first pair past K_min) is red only where K is NOT monotone in the
    size — UNVERIFIED: no such case exists (probe ``deckprobe.py`` over the population's 117, the
    schedule family's 18 and 2.3's 27 decks of two or more slides: 0 non-monotone)."""
    cap = _capacity()
    items = _lanes(*(int(cap * 0.45),) * 3)
    counts = _counts(op._timeline(items, TODAY, "Deck test", "s"))
    least = counts[0][1]
    want = next(pair for pair, k in reversed(counts) if k <= least)
    deck = _deck(items)
    print(f"counts {[(p[1], k) for p, k in counts]} K_min {least} size {deck.size}")
    assert least == 2 and len(deck.pages) == least
    assert deck.size == want and deck.size != op.DECK_FLOOR
    assert {(p.row_h >= deck.size[0] - 1e-9, p.label_pt) for p in deck.pages} == {
        (True, deck.size[1])
    }


def _case(ident: str) -> Any:
    (dc,) = [c for c in dp.deck_cases() if c.ident == ident]
    return dc


def test_fewest_slides_and_whole_swimlanes_when_free() -> None:
    """L-9 (NUMBERS): FEWEST slides first; whole swimlanes only when that costs no slide.
    Three swimlanes of 0.6 x capacity bars: the fill takes two slides (a swimlane continued),
    whole swimlanes would take three. Swimlanes of 0.9, 0.05, 0.9, 0.05 x capacity: whole
    swimlanes take two slides as the fill does -> nothing continued. TWINS: mutant 5 (whole
    swimlanes always) red on the first; mutant 8 (fill always) red on the second."""
    cap = _capacity()
    split = _deck(_lanes(*(int(cap * 0.6),) * 3))
    print(f"0.6 x3: K {len(split.pages)} continued {split.continued} more {split.more}")
    assert len(split.pages) == 2 and any(split.continued)
    big, small = int(cap * 0.9), max(1, int(cap * 0.05))
    whole = _deck(_lanes(big, small, big, small))
    print(f"0.9/0.05: K {len(whole.pages)} continued {whole.continued}")
    assert len(whole.pages) == 2 and not any(whole.continued) and not any(whole.more)
    assert [[ln.name for ln in p.lanes] for p in whole.pages] == [
        ["Lane A", "Lane B"],
        ["Lane C", "Lane D"],
    ]


def test_one_size_one_gutter_one_timescale_on_every_page() -> None:
    """NUMBERS: every page of a deck at ONE size, in ONE name column and on ONE timescale.
    Page 1's swimlanes have short names; a later swimlane's one word needs the 125-pt column at
    6 pt — so the pages WANT different columns (printed). TWIN: mutant 6 (a column per page)."""
    cap = _capacity()
    long_word = "Electrohydrodynamicmagnetoplasmatronics"
    items = [*_tall("A", int(cap * 0.9), 2), *_tall(long_word, int(cap * 0.9), 2000)]
    deck = _deck(items)
    wants = [op.deck_gutter([ln.name for ln in p.lanes]) for p in deck.pages]
    print(
        f"pages {len(deck.pages)}, each page's own column {wants},",
        f"the deck's {deck.pages[0].lane_col_x1}",
    )
    assert len(deck.pages) >= 2 and len(set(wants)) > 1
    same = {
        (
            p.x0,
            p.lane_col_x1,
            p.t0,
            p.t1,
            p.today_x,
            p.label_pt,
            json.dumps([asdict(t) for t in p.months]),
            json.dumps([asdict(b) for b in p.years]),
        )
        for p in deck.pages
    }
    assert len(same) == 1


def test_a_tall_swimlane_continues_marked_on_its_name_and_chip() -> None:
    """A swimlane taller than a page continues onto the next: its later part's name, its lines
    and its legend chip read ``name (continued)``; ``Deck.continued`` / ``more`` hold the lane
    POSITIONS; the earlier part holds the EARLIER dates (the cut is in DATE order, here the
    reverse of the sheet's). TWINS: mutant 2 (sheet order), mutant 9 (the chip's bare name)."""
    cap = _capacity()
    n = int(cap * 1.5)
    items = [
        _it("Tall", f"Late-first {i}", A0 + dt.timedelta(days=n - i), A1, 2 + i) for i in range(n)
    ]
    deck = _deck(items)
    assert len(deck.pages) == 2
    p1, p2 = deck.pages
    assert [ln.name for ln in p1.lanes] == ["Tall"] and [ln.name for ln in p2.lanes] == [
        "Tall" + op.CONTINUED
    ]
    assert " ".join(p2.lanes[0].lines) == "Tall (continued)"
    chips = [e.label for e in p2.legend if e.kind == "lane"]
    assert chips == ["Tall (continued)"]
    assert deck.continued == ((), (0,)) and deck.more == ((0,), ())
    last1 = max(dt.date.fromisoformat(p.start) for p in p1.items)
    first2 = min(dt.date.fromisoformat(p.start) for p in p2.items)
    print(f"page 1 starts up to {last1}, page 2 from {first2}")
    assert last1 < first2


def test_a_continued_swimlane_is_counted_once() -> None:
    """NUMBERS (``deck_lanes``, what the subtitle and the headline count): a swimlane drawn on two
    pages is ONE swimlane — by hand: one swimlane "Tall" of 1.5 x the one-page capacity is 2
    pages, each drawing one lane (page lanes 1 + 1 = 2), and 1 distinct swimlane; with a short
    second swimlane "Short" beside it, 2. TWIN: V10 (``deck_lanes`` as the sum of the pages'
    lanes: 2 and 3)."""
    cap = _capacity()
    tall = _tall("Tall", int(cap * 1.5), 2)
    deck = _deck(tall)
    per_page = [len(p.lanes) for p in deck.pages]
    print(f"Tall alone: pages {len(deck.pages)}, lanes per page {per_page}")
    assert per_page == [1, 1] and op.deck_lanes(deck) == 1
    deck = _deck([*tall, *_tall("Short", 2, 5000)])
    per_page = [len(p.lanes) for p in deck.pages]
    print(f"Tall + Short: pages {len(deck.pages)}, lanes per page {per_page}")
    assert sum(per_page) > 2 and op.deck_lanes(deck) == 2


def test_a_real_swimlane_named_continued_is_not_a_continuation() -> None:
    """A swimlane whose REAL name ends ``(continued)`` and is drawn whole on page 1 is no
    continuation: ``Deck.continued`` is empty there and its name is not marked twice. TWIN:
    mutant 10 (continuation judged by the suffix)."""
    cap = _capacity()
    items = [*_tall("Ops (continued)", 3, 2), *_tall("Big", int(cap * 1.2), 100)]
    deck = _deck(items)
    assert len(deck.pages) >= 2
    assert deck.continued[0] == ()
    assert deck.pages[0].lanes[0].name == "Ops (continued)"
    assert all("(continued) (continued)" not in ln.name for p in deck.pages for ln in p.lanes)


def test_a_swimlane_keeps_its_deck_colour_on_every_page() -> None:
    """NUMBERS: ``Lane.index`` is the swimlane's first-seen place in the WHOLE list and
    ``Lane.color`` / the chip's colour that index modulo ``LANE_COLORS`` on every page. Eleven
    swimlanes: page 2 starts at a deck index d with d % 10 != 0 and holds index 10 (printed).
    TWIN: mutant 3 (the colour from the page position)."""
    cap = _capacity()
    each = max(1, int(cap * 0.12))
    items = _lanes(*([each] * 5 + [int(cap * 0.5)] + [1] * 5))
    deck = _deck(items)
    rows = []
    for k, page in enumerate(deck.pages):
        chips = [e for e in page.legend if e.kind == "lane"]
        assert len(chips) == len(page.lanes)
        for pos, (ln, chip) in enumerate(zip(page.lanes, chips, strict=True)):
            want = ord(ln.name.removesuffix(op.CONTINUED)[-1]) - 65  # "Lane A" .. "Lane K"
            rows.append((k + 1, pos, ln.index, ln.color))
            assert ln.index == want and ln.color == want % op.LANE_COLORS
            assert chip.color == want % op.LANE_COLORS
    print(rows)
    page2 = [r for r in rows if r[0] == 2]
    assert len(deck.pages) == 2 and page2[0][2] % 10 != 0 and 10 in [r[2] for r in page2]


# ── links, notes, the K-slides sentence ──────────────────────────────────────────────────────


def test_a_cross_page_link_is_named_not_drawn() -> None:
    """A link across pages is drawn on NEITHER and named on BOTH end pages — "is on slide m" and
    the other end's name; a page with neither end says nothing of it; a link with no end on any
    page is ONE note, on page 1. LAW 1: one end's task carries the five marks (verbatim in the
    note and in ``deck_json``'s string value — no markup is made of them); an UNSELECTED field's
    value is on no page, in no note, in no JSON. TWIN: mutant 11 (every page handed every link)."""
    cap = _capacity()
    n = int(cap * 0.9)
    a = _tall("A", n, 2)
    b = _tall("B", n, 2000)
    c = _tall("C", n, 4000)
    a[0] = replace(a[0], name=FIVE)
    links = (
        op.Link(a[0].key, c[0].key, "FS"),  # pages 1 and 3
        op.Link("gone1", "gone2", "FS"),  # no end on any page
    )
    deck = _deck([*a, *b, *c], links=links, extra_fields=SELECTED)
    assert len(deck.pages) == 3
    assert op.deck_links(deck) == []
    notes = [p.link_notes for p in deck.pages]
    print(notes)
    on1 = [x for x in notes[0] if "is on slide 3" in x]
    on3 = [x for x in notes[2] if "is on slide 1" in x]
    assert len(on1) == 1 and len(on3) == 1 and FIVE in on1[0] and FIVE in on3[0]
    assert not any(FIVE in x or "slide" in x for x in notes[1])
    gone = [x for p in notes for x in p if "gone" in x or "no longer in the list" in x]
    assert len(gone) == 1 and gone[0] in notes[0]
    text = json.loads(_js(deck))
    assert any(FIVE in x for x in text["pages"][0]["link_notes"])
    raw = _js(deck)
    for s in (SENT, json.dumps(SENT)[1:-1], "S1<b>", "S1\\u003cb"):
        assert s not in raw
    assert all(SENT not in x for x in op.deck_notes(deck) + op.deck_link_notes(deck))


def _risk(lane: str, name: str, date: dt.date, row: int) -> Any:
    return op_risks.OnePagerRisk(lane, name, date, "", None, "high", row, f"r{row}")


def test_the_notes_are_judged_over_the_whole_list() -> None:
    """The far-risk note and the "named only in the risk register" note are judged over the
    WHOLE list; the merge note once, on the swimlane's first part. A risk inside the list's
    span but outside its page's items' span is NOT far; a continued part holding only risks is
    no risk-only swimlane; a swimlane spelled "Alpha" on page 1 and "alpha " on its page-2 part
    draws "Alpha (continued)" and is merged ONCE. TWINS: mutant 12a (notes from the page's
    items) and 12b (a page's name from its own first-seen item)."""
    cap = _capacity()
    n = int(cap * 1.4)
    alpha = [
        _it("Alpha" if i < n // 2 else "alpha ", f"Step {i}", A0 + dt.timedelta(days=i), A1, 2 + i)
        for i in range(n)
    ]
    early = _it("Early", "Early bird", dt.date(2026, 1, 5), dt.date(2026, 1, 9), 900)
    risks = [
        # inside the WHOLE list's span (1/5/26 to 11/27/26), before every item of Alpha's
        # first part (from 3/2/26): far only to a note judged over the page
        _risk("Alpha", "Inside the list", dt.date(2026, 2, 1), 2),
        _risk("alpha ", "Far out", dt.date(2027, 9, 1), 3),
    ]
    deck = _deck([*alpha, early], risks=risks)
    notes = op.deck_notes(deck)
    print(len(deck.pages), notes)
    assert len(deck.pages) >= 2
    names = [ln.name for p in deck.pages for ln in p.lanes]
    assert "Alpha (continued)" in names and "alpha " not in names
    merged = [x for x in notes if "merged into" in x]
    assert merged == [
        "swimlane “alpha ” merged into “Alpha” (same name, different spacing or case)"
    ]
    far = [x for x in notes if "dated outside the list's own span" in x]
    assert len(far) == 1 and "Far out" in far[0] and "Inside the list" not in far[0]
    assert "(1/5/26 to 11/27/26)" in far[0]
    assert not any("named only in the risk register" in x for x in notes)


def test_the_k_slides_sentence() -> None:
    """NUMBERS / LAW 1 (counts only): a deck of K >= 2 slides opens page 1's notes with the
    K-slides sentence — a list's, a schedule's and a comparison's words — ONCE in
    ``deck_notes``; a one-slide deck never. TWIN: mutant 13 (written on K = 1 too)."""
    cap = _capacity()
    items = _lanes(int(cap * 0.9), int(cap * 0.9))
    for derived, what, every in (
        ("", "list", "every row of the list"),
        (op.FROM_SCHEDULE, "schedule", "every flagged task"),
    ):
        deck = _deck(items, derived=derived)
        k = len(deck.pages)
        want = (
            f"This {what} needs {k} slides so that its labels stay readable (at least 5.0 pt): "
            f"{every} is drawn once."
        )
        assert k >= 2 and deck.pages[0].notes[0] == want
        assert op.deck_notes(deck).count(want) == 1
        assert all(want not in p.notes for p in deck.pages[1:])
    one = _deck(_tall("A", 3, 2))
    assert len(one.pages) == 1 and not any("slides so that" in x for x in one.pages[0].notes)
    dc = _case("compare-305-capacity+caps+reordered")
    deck = page_compare.onepager_compare_deck(dp.session(dc), dp.today(dc))
    k = len(deck.pages)
    want = (
        f"This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every compared row is drawn once."
    )
    print(k, deck.pages[0].notes[:1])
    assert k >= 2 and deck.pages[0].notes[0] == want and op.deck_notes(deck).count(want) == 1
    # a pair of SCHEDULES hears its own words (CONTRACT G48, A177 R-10): a task is never a row.
    # LEAD NOTE (anti-weakening, ADR-0564): the witness was ``schedule-compare-120-tasks`` (3
    # slides on 2.6); item 10 (no extras on a label) draws it on ONE, so it is re-pointed to the
    # 300-task pair, which still pages (3 slides; 7 on 2.6) — ``k >= 2`` below is unchanged
    dc = _case("schedule-compare-300-tasks")
    deck = page_compare.onepager_compare_deck(dp.session(dc), dp.today(dc))
    k = len(deck.pages)
    want = (
        f"This comparison needs {k} slides so that its labels stay readable (at least 5.0 pt): "
        "every compared task is drawn once."
    )
    print(k, deck.pages[0].notes[:1])
    assert k >= 2 and deck.pages[0].notes[0] == want and op.deck_notes(deck).count(want) == 1


def test_the_chips_never_yield_and_nothing_is_left_off() -> None:
    """PT-01: of the 648 OLD layouts, those that left rows off or gave up the chips (selected
    here from the old layouts, never typed — printed) each draw a deck with NOTHING left off, no
    chip note and one chip per swimlane on every page. TWIN: mutant 14 (3a through
    ``settle_capacity`` whole). Lead note: (37, 41) until LODESTAR 2.9's taller lists."""
    left = chip = both = 0
    for dc in dp.deck_cases()[:648]:
        old = dp.old_layout(dc)
        if not old.left_off and not old.legend_note:
            continue
        left += bool(old.left_off)
        chip += bool(old.legend_note)
        both += bool(old.left_off) and bool(old.legend_note)
        st = dp.session(dc)
        seam = (
            page_compare.onepager_compare_deck
            if dc.kind == "compare"
            else page_timeline.onepager_deck
        )
        deck = seam(st, dp.today(dc))
        for p in deck.pages:
            assert p.left_off == [] and p.legend_note == "", dc.ident
            assert len([e for e in p.legend if e.kind == "lane"]) == len(p.lanes), dc.ident
    print(f"old left off {left}, old chip note {chip}, both {both}")
    assert (left, chip) == (46, 50)


def test_the_subtitle_and_headline_count_the_deck() -> None:
    """NUMBERS: the subtitle counts the DECK's swimlanes — ``timeline-006-many-lanes``'s old
    first build drew 35 of its 38 — on every page; ``slide_sentences`` with its defaults is the
    one slide's own three strings, and with ``slides`` / ``lanes`` the deck's. TWIN: mutant 15
    (the subtitle from the first build's lanes)."""
    dc = _case("timeline-006-many-lanes")
    st = dp.session(dc)
    old = dp.old_layout(dc)
    deck = page_timeline.onepager_deck(st, dp.today(dc))
    print(
        f"old drawn lanes {len(old.lanes)}, deck lanes {op.deck_lanes(deck)}, K {len(deck.pages)}"
    )
    assert len(old.lanes) == 35 and op.deck_lanes(deck) == 38
    for k, p in enumerate(deck.pages, start=1):
        assert " · 38 swimlanes · " in p.subtitle and p.subtitle.endswith(
            f" · slide {k} of {len(deck.pages)}"
        )
    view, _o = page_timeline.onepager_view(st)
    doc = st.onepager
    head, sub, prov = page_timeline.slide_sentences(old, view, doc, None, dp.today(dc), False)
    ms = sum(i.milestone for i in view.items)
    acts = len(view.items) - ms
    span = f"{old.years[0].label} to {old.years[-1].label}"
    assert head == f"35 swimlanes, {ms} milestones and {acts} activities on one slide — {span}."
    assert sub.endswith("⤓ POWERPOINT exports the same slide as native, editable shapes.")
    head2, sub2, prov2 = page_timeline.slide_sentences(
        deck.pages[0], view, doc, None, dp.today(dc), False, slides=len(deck.pages), lanes=38
    )
    assert (
        head2 == f"38 swimlanes, {ms} milestones and {acts} activities on {len(deck.pages)} slides"
        f" — {span}."
    )
    assert sub2.endswith(
        f"⤓ POWERPOINT exports the {len(deck.pages)} slides as native, editable shapes."
    )
    assert prov2 == prov


def test_a_split_swimlanes_summary_box_is_the_swimlanes() -> None:
    """LP6 (NUMBERS): every part of a split Compare swimlane draws the SWIMLANE's change summary
    — the old one-page slide's box lines for it, whatever rows the part holds. TWIN: mutant 16
    (the box over the PART's rows)."""
    hits = 0
    for dc in dp.deck_cases()[:648]:
        if dc.kind != "compare":
            continue
        st = dp.session(dc)
        deck = page_compare.onepager_compare_deck(st, dp.today(dc))
        if not any(deck.continued):
            continue
        doc, _o = page_compare.onepager_compare_view(st)
        for k, page in enumerate(deck.pages):
            for pos in (*deck.continued[k], *deck.more[k]):
                bare = (
                    page.lanes[pos].name.removesuffix(op.CONTINUED)
                    if pos in deck.continued[k]
                    else page.lanes[pos].name
                )
                (box,) = [b for b in page.summaries if b.lane == pos]
                rows = [r for r in doc.rows if oc.lane_key(r.lane) == oc.lane_key(bare)]
                whole = oc._summary_box(
                    next(s for s in doc.lanes if oc.lane_key(s.lane) == oc.lane_key(bare)),
                    rows,
                    pos,
                    box.y0,
                    box.y1,
                    sum(
                        1
                        for e in oc.change_log(page_compare.change_log_doc(st) or doc)
                        if oc.lane_key(e.lane) == oc.lane_key(bare)
                    ),
                )
                assert box.lines == whole.lines, (dc.ident, k, pos)
                hits += 1
        if hits >= 12:
            break
    print(f"split swimlane boxes checked {hits}")
    assert hits >= 12


def test_the_deck_has_its_own_cache_slot() -> None:
    """PB-11: the deck is cached in its OWN slot ("onepager-deck" / "onepager-compare-deck"):
    laying the old slide and the deck out keeps BOTH, and a second deck call is the same object.
    TWIN: mutant 17 (the deck in the old slide's slot)."""
    dc = _case("timeline-006-many-lanes")
    st = dp.session(dc)
    lay = page_timeline.onepager_layout(st, dp.today(dc))
    deck = page_timeline.onepager_deck(st, dp.today(dc))
    assert set(st.onepager_cache) >= {"onepager", "onepager-deck"}
    assert page_timeline.onepager_layout(st, dp.today(dc)) is lay
    assert page_timeline.onepager_deck(st, dp.today(dc)) is deck
    dc = _case("compare-305-capacity+caps+reordered")
    st = dp.session(dc)
    clay = page_compare.onepager_compare_layout(st, dp.today(dc))
    cdeck = page_compare.onepager_compare_deck(st, dp.today(dc))
    assert set(st.onepager_cache) >= {"compare", "onepager-compare-deck"}
    assert page_compare.onepager_compare_layout(st, dp.today(dc)) is clay
    assert page_compare.onepager_compare_deck(st, dp.today(dc)) is cdeck


def test_the_deck_ladder_and_floor_are_the_planned_sizes() -> None:
    """NUMBERS (brief item 2): the floor is ``FLOORS[0]`` = (7.0-pt pitch, 5.0-pt label); the
    ladder is the floor, then the labels 5.5 … 14.0 pt in half points, each at the pitch it fills
    at, label / LABEL_F with LABEL_F = 0.6 — 19 pairs in that order, typed here by hand (the
    pitch to 6 places). TWIN: V6 (``range(11, 28)``: the 14.0 pair lost)."""
    assert op.LABEL_F == 0.6 and op.DECK_FLOOR == (7.0, 5.0)
    want = [
        (7.0, 5.0),  # the floor
        (9.166667, 5.5),  # 5.5 / 0.6
        (10.0, 6.0),  # 6.0 / 0.6
        (10.833333, 6.5),  # 6.5 / 0.6
        (11.666667, 7.0),  # 7.0 / 0.6
        (12.5, 7.5),  # 7.5 / 0.6
        (13.333333, 8.0),  # 8.0 / 0.6
        (14.166667, 8.5),  # 8.5 / 0.6
        (15.0, 9.0),  # 9.0 / 0.6
        (15.833333, 9.5),  # 9.5 / 0.6
        (16.666667, 10.0),  # 10.0 / 0.6
        (17.5, 10.5),  # 10.5 / 0.6
        (18.333333, 11.0),  # 11.0 / 0.6
        (19.166667, 11.5),  # 11.5 / 0.6
        (20.0, 12.0),  # 12.0 / 0.6
        (20.833333, 12.5),  # 12.5 / 0.6
        (21.666667, 13.0),  # 13.0 / 0.6
        (22.5, 13.5),  # 13.5 / 0.6
        (23.333333, 14.0),  # 14.0 / 0.6
    ]
    got = [(round(pitch, 6), label) for pitch, label in op.DECK_LADDER]
    print(f"ladder {len(got)} pairs: {got[0]} … {got[-1]}")
    assert got == want


def test_deck_ladder_and_floor_are_read_at_call_time(monkeypatch: pytest.MonkeyPatch) -> None:
    """``DECK_LADDER`` and ``DECK_FLOOR`` are read when the deck is built, never bound at import:
    a ladder patched to the floor alone draws the deck at the floor. TWIN: mutant 18."""
    cap = _capacity()
    items = _lanes(*(int(cap * 0.45),) * 3)
    assert _deck(items).size != op.DECK_FLOOR
    monkeypatch.setattr(op, "DECK_LADDER", (op.DECK_FLOOR,))
    assert _deck(items).size == op.DECK_FLOOR
    monkeypatch.setattr(op, "DECK_FLOOR", (6.0, 4.6))
    monkeypatch.setattr(op, "DECK_LADDER", ((6.0, 4.6),))
    deck = _deck(items)
    assert deck.size == (6.0, 4.6) and "(at least 4.6 pt)" in deck.pages[0].notes[0]


# ── the finished part, LAW 2, time ───────────────────────────────────────────────────────────


def test_the_progress_legend_is_per_page() -> None:
    """The progress legend is THAT page's: page 1 holds a task in progress shaded by the
    reader's done part — 3/2 08:00 to 3/13 17:00, Stop 3/6 17:00: num 378000 s (4 d 9 h), den
    982800 s (11 d 9 h), 11 drawn days, k = 378000 / 982800 x 11 = 4.23 -> 4, part 4/11 =
    0.363636 — page 2 a summary and a task at 0 %, and nothing complete: the legend says "Shaded" on
    page 1 only. TWIN: mutant 19 (the legend judged over the whole list).

    Lead note (2026-12-28, ADR-0598): the summary WAS 100 % complete, which was never shaded to
    3.0.0 and is shaded whole now."""
    cap = _capacity()
    fill = "".join(_task(100 + i, 2, last=27) for i in range(int(cap * 0.9)))
    shaded = _with(_task(1, 2, last=13, percent=40), stop="2026-03-06T17:00:00")
    later = "".join(_task(300 + i, 3, last=27, lane="Lane B") for i in range(int(cap * 0.5)))
    summary = _with(_task(2, 4, last=20, percent=0, lane="Lane B"), summary=True)
    zero = _task(3, 5, last=9, percent=0, lane="Lane B")
    doc = _doc(_mspdi(shaded + fill + summary + zero + later))
    deck = op.build_deck(doc.items, dt.date(2026, 3, 1), "t", derived=doc.derived)
    assert len(deck.pages) >= 2
    legends = [[e.label for e in p.legend] for p in deck.pages]
    print([op.PROGRESS_LEGEND in x for x in legends])
    assert op.PROGRESS_LEGEND in legends[0]
    assert all(op.PROGRESS_LEGEND not in x for x in legends[1:])
    (one,) = [p for p in deck.pages[0].items if p.uid == "1"]
    assert one.done_part == 0.363636 and one.progress_x is not None
    assert all(p.progress_x is None for page in deck.pages[1:] for p in page.items)


def test_the_deck_adds_no_value_of_an_item() -> None:
    """LAW 2: over the schedule family's decks of two or more slides (both kinds), every placed
    item's ``done_part``, ``progress``, ``uid``, ``start``, ``finish`` (Compare: and ``slack``) is
    what the OLD one-page layout writes for the same reader's item, by key; ``done_part`` None
    => no span; no page has a field the old ``layout_json`` lacks. TWIN: mutant 20 (a per-page
    ``done_part = percent / 100``)."""
    checked = decks = 0
    for dc in dp.schedule_family():
        st = dp.session(dc)
        if dc.kind == "compare":
            deck = page_compare.onepager_compare_deck(st, dp.today(dc))
            doc, _o = page_compare.onepager_compare_view(st)
            by_key = {r.key: r for r in doc.rows if r.key}
        else:
            deck = page_timeline.onepager_deck(st, dp.today(dc))
            view, _o = page_timeline.onepager_view(st)
            by_key = {i.key: i for i in view.items}
        if len(deck.pages) < 2:
            continue
        decks += 1
        old_fields = set(_plain(dp.old_layout(dc)))
        for page in deck.pages:
            assert set(_plain(page)) == old_fields, dc.ident
            for p in page.items:
                if p.kind == "risk" or not p.key:
                    continue
                src = by_key[p.key]
                if dc.kind == "compare":
                    want = oc.current_part(src, bool(doc.current_derived))
                    assert (p.uid, p.slack) == (src.uid, oc.slack_run(src, doc)), dc.ident
                else:
                    want = op.shade_part(src.milestone, src.percent, src.done_part, bool(src.shape))
                    assert (p.uid, p.start, p.finish) == (
                        src.uid,
                        src.start.isoformat(),
                        src.finish.isoformat(),
                    ), dc.ident
                assert p.done_part == want, (dc.ident, p.key)
                if want is None:
                    assert p.progress_x is None and p.progress is None, dc.ident
                checked += 1
    print(f"LAW 2: decks of 2+ slides {decks}, items checked {checked}")
    assert decks >= 10 and checked > 1000


def _load() -> str:
    """The machine's load average (other work on it slows a timed test: printed beside it)."""
    return " ".join(f"{x:.2f}" for x in os.getloadavg())


def _lp11_session() -> tuple[Any, dt.date, Any]:
    """P-PLAN LP11's input (A177 R-9): the committed ``Large_Test_File2`` MSPDI, swimlane
    ``Event``, include ``Handoff``, four fields (WBS, Outline Number, Total Slack, % Complete),
    data date 2025-06-01 — read and adopted as the LODESTAR program does."""
    rel = "golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz"
    sched = sr.read_mspdi(gzip.decompress((FIXTURES / rel).read_bytes()), rel)
    keys: dict[str, str] = {}
    for f in sched.fields:
        keys.setdefault(f.alias or "", f.key)
    extras = ("std:WBS", "std:Outline Number", "std:Total Slack", "std:% Complete")
    mapping = sr.FieldMapping(lane=keys["Event"], include=keys["Handoff"], extras=extras)
    doc = lodestar_schedule.adopt(
        lodestar_schedule.document(sched, mapping, source=Path(rel).name, digest="d"), None
    )
    st = LodestarState()
    st.onepager = doc
    return st, dt.date(2025, 6, 1), doc


#: The deck is timed this many times in the child; the MIN is judged (the least-disturbed run).
_TIME_RUNS = 3
#: Environment variables that hand a coverage tracer to a new interpreter (A177 R-20, read in the
#: installed packages): pytest-cov 5/6's ``pytest-cov.pth`` starts coverage when
#: ``COV_CORE_SOURCE`` is set (its engine sets ``COV_CORE_SOURCE`` / ``_CONFIG`` / ``_DATAFILE`` /
#: ``_BRANCH``); coverage 7's ``a1_coverage.pth`` starts it when ``COVERAGE_PROCESS_START`` or
#: ``COVERAGE_PROCESS_CONFIG`` is set (``[run] patch = subprocess`` sets the latter).
_TRACER_ENV = ("COV_CORE_", "COVERAGE_")
_CHILD = (
    "import json, sys\n"
    "from reports.test_onepager_deck_layout import _timed_deck\n"
    "print('R20-CHILD ' + json.dumps(_timed_deck(sys.argv[1])))\n"
)


def _timed_deck(which: str) -> dict[str, Any]:
    """Run IN THE CHILD (:func:`_deck_time`): build the input (untimed), then time the deck
    through the seam ``_TIME_RUNS`` times, each COLD — a fresh session and the text-width memo
    cleared (its size at each run's start reported, so "cold" is asserted, not assumed).
    Reports every time, the slide counts, the input's pins, the module it imported and
    whether anything traces this interpreter (``sys.gettrace()``, ``coverage`` imported, a
    ``sys.monitoring`` coverage tool)."""
    import schedule_forensics

    if which == "lp11":
        _st, today, doc = _lp11_session()
        pins: dict[str, Any] = {
            "items": len(doc.items),
            "fields": [key for key, _label in doc.extra_fields],
        }

        def fresh() -> Any:
            st = LodestarState()
            st.onepager = doc
            return st

    else:
        dc = _case(which)
        today = dp.today(dc)
        pins = {}

        def fresh() -> Any:
            return dp.session(dc)

    mon = getattr(sys, "monitoring", None)
    times: list[float] = []
    slides: list[int] = []
    untraced: list[bool] = []
    memo: list[int] = []
    for _ in range(_TIME_RUNS):
        st = fresh()
        op._em.cache_clear()
        memo.append(op._em.cache_info().currsize)
        untraced.append(sys.gettrace() is None)
        t = time.perf_counter()
        deck = page_timeline.onepager_deck(st, today)
        times.append(time.perf_counter() - t)
        slides.append(len(deck.pages))
    return {
        "times": times,
        "slides": slides,
        "memo": memo,
        "pins": pins,
        "untraced": untraced,
        "coverage_imported": "coverage" in sys.modules,
        "monitor_tool": None if mon is None else mon.get_tool(mon.COVERAGE_ID),
        "module": schedule_forensics.__file__,
    }


def _deck_time(which: str) -> dict[str, Any]:
    """A177 R-20: time the deck in a CHILD interpreter (``sys.executable``) that no coverage
    tracer reaches — the tracer variables (``_TRACER_ENV``) removed from its environment, the
    parent's ``sys.path`` as its ``PYTHONPATH`` (so it imports THIS tree). Asserts the child
    imported the parent's ``schedule_forensics`` and ran untraced, and returns its report."""
    import schedule_forensics

    env = {k: v for k, v in os.environ.items() if not k.startswith(_TRACER_ENV)}
    env["PYTHONPATH"] = os.pathsep.join(p for p in sys.path if p)
    load = _load()
    out = subprocess.run(
        [sys.executable, "-c", _CHILD, which],
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
        check=False,
    )
    assert out.returncode == 0, out.stderr[-4000:]
    (line,) = [x for x in out.stdout.splitlines() if x.startswith("R20-CHILD ")]
    got: dict[str, Any] = json.loads(line.removeprefix("R20-CHILD "))
    print(
        f"\n{which}: child untraced {got['untraced']}, coverage imported "
        f"{got['coverage_imported']}, monitoring tool {got['monitor_tool']}, parent traced "
        f"{sys.gettrace() is not None}; memo at start {got['memo']}; slides {got['slides']}; times "
        f"{', '.join(f'{x:.3f}' for x in got['times'])} s, min {min(got['times']):.3f} s "
        f"(load before {load}, after {_load()})"
    )
    assert got["module"] == schedule_forensics.__file__, got["module"]
    assert got["untraced"] == [True] * _TIME_RUNS, got["untraced"]
    assert got["coverage_imported"] is False
    assert got["monitor_tool"] is None
    assert got["memo"] == [0] * _TIME_RUNS, got["memo"]  # COLD: each run starts with no width
    return got


def test_the_deck_time_on_a_big_schedule() -> None:
    """LP11 (P-PLAN :115/:397/:426; A177 R-9, R-20): the deck of Large Test File 2's Handoff tasks
    in swimlane Event with four fields, through the seam, COLD each run (the text-width memo
    cleared, a fresh session), timed in an UNTRACED child (:func:`_deck_time`): the MIN of
    three runs within 3 s; every time and the load printed. The input is pinned (186 tasks, the
    four fields selected) so the clock times LP11's list and no other; 3 slides. TWINS: a 0.001-s
    bound -> red (the clock is read); a 4-s sleep in ``reports.onepager.build_deck`` (a scratch
    copy of the tree) -> red (the child's clock times the product).

    PIN MOVED (LODESTAR 2.7, build 2, item 10 — no extras on a label): 4 slides -> 3; the input
    is the same list (186 tasks, the four fields selected), so the clock still times LP11's."""
    got = _deck_time("lp11")
    assert got["pins"] == {
        "items": 186,
        "fields": ["std:WBS", "std:Outline Number", "std:Total Slack", "std:% Complete"],
    }
    assert got["slides"] == [3] * _TIME_RUNS
    assert min(got["times"]) <= 3.0


def test_the_deck_time_on_a_stress_list() -> None:
    """STRESS (A177 R-9: not LP11's bound; R-20): the 300-task, 8-swimlane, six-field schedule of
    the deck population through the seam, COLD each run, timed in an UNTRACED child
    (:func:`_deck_time`): the MIN of three runs within 10 s (about twice the slowest standalone
    run measured, 4.88 s); every time and the load printed; 4 slides. TWINS: a 0.001-s bound ->
    red; an 11-s sleep in ``reports.onepager.build_deck`` (a scratch copy) -> red.
    LEAD NOTE (LODESTAR 2.9): 3 slides -> 4, one task per row having needed 6; 2.4 s, both
    packings counted.

    PIN MOVED (LODESTAR 2.7, build 2, item 10 — no extras on a label): 8 slides -> 3; the list
    is the same (300 tasks, 8 swimlanes, six fields selected), so the clock still times it."""
    got = _deck_time("schedule-300-tasks-8-lanes-6-extras")
    assert got["slides"] == [4] * _TIME_RUNS
    assert min(got["times"]) <= 10.0
