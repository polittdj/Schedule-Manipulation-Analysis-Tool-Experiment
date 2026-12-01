"""The DECK oracle for the One-Pager slides (ADR-0546, D9 "every deck") — tests only.

The operator's ask of 2026-12-01: nothing is ever omitted because it does not fit — a list too
big for one slide becomes a DECK. ``page_space_oracle`` judges one slide; this module judges
the deck those slides make, and it is written the same way: by someone who does not write the
layout, BEFORE it, from the contract (``docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md`` — D1 to
D5, D7 and D9 as amended, rulings 1, 4, 5 and 6, and its own "Field contract (S0b)") and from
what a correct deck must be. It imports the page oracle and nothing of the product.

WHAT IT READS. A deck as the layout EMITS it — ``deck_json(deck)`` (plain dicts) or the
dataclasses — and an expectation written from the operator's LISTS (:class:`DeckExpect`):
never how the planner reached the deck, and never the planner's own record of what it did. A
field the contract names and the deck does not state is ``field_missing`` — a missing field is
a fault, never a pass.

THE RULES (:data:`DECK_KINDS`), in the order of the contract's list "Every deck":

* EVERY SLIDE is judged by the page oracle with the 2.3 slide rules switched ON
  (:data:`SLIDE_RULES` — this is how they are asked for) and the header's edge the deck's
  marks leave it (:data:`MARK_GAP`); a change-log slide by this module's own reading of it.
  Their faults come back under the page oracle's own names, with the slide's number.
* ``row_missing`` / ``row_twice`` / ``row_unknown`` — every row of the list and every risk of
  the register is drawn on exactly ONE slide, once; nothing else is drawn.
* ``time_scale_differs`` / ``name_column_differs`` / ``label_size_differs`` /
  ``title_size_differs`` / ``subtitle_size_differs`` / ``page_size_differs`` — ONE of each.
* ``lane_identity`` / ``chip_colour`` — a swimlane keeps its index (its place in the list's
  own order) and its colour on every slide, and its legend chip is its band's colour.
* ``slide_order`` / ``slide_tag_wrong`` / ``continuation_note_wrong`` / ``part_mark_wrong`` /
  ``parts_broken`` — list slides then change-log slides; "slide k of n" on every slide;
  "Continues on slide k+1" / "Continued from slide k-1" on the list slides that owe them and
  nowhere else; "(continued)" on every later part and on no first part; a swimlane's parts on
  consecutive slides, in order, swimlanes in the list's own order (next-fit).
* ``link_not_shown`` / ``link_shown_twice`` / ``link_half_shown`` / ``stub_misplaced`` /
  ``stub_key_wrong`` / ``link_not_asked`` / ``link_note_wrong`` — every link is drawn whole on
  the ONE slide that holds both its ends, or as exactly one OUT and one IN stub of its number
  on the slides where THIS MODULE finds its two ends, each with a key line naming the other
  end's slide and both names whole — or is not shown at all and has its one note. No note
  says "is on slide".
* ``change_missing`` / ``change_twice`` / ``change_unknown`` / ``change_misstated`` /
  ``pointer_wrong`` / ``counts_not_once`` — per swimlane the deck draws, the entries its
  CHANGE SUMMARY boxes show and its entries on the change-log slides are, together and each
  once, its entries of the whole comparison's change log; a box's "+N more on slide m" is
  true (N, and the slide THIS MODULE finds the group on); the counts are stated once.
* ``log_cell`` / ``log_rows`` / ``log_group`` — a change-log slide's table: every pre-wrapped
  line inside its cell in every face, rows inside the table's zone and clear of each other,
  every entry under a group row of its own swimlane, no group row last in a block; a
  swimlane's first group row spells its name and is not "(continued)", every later one is
  (what a first group row COUNTS — N, the slides — is ``pointer_wrong``'s).
* ``squeeze_needed`` — no slide needs a painter's squeeze: no text is wider than the width
  the layout reserved for it (the page oracle's ``reserve_short`` / ``inside_overflow``).
* ``rows_too_close`` — the floor is a PAIR: rows at least 1.5 x the label size apart.
* ``count_not_tight`` — the count, from geometry alone: no whole swimlane that begins slide
  k+1 fits the room slide k has left at 1.5 x L, and no next row group of a split swimlane
  fits the room before it. Judged to ONE ROW (:func:`_tight`: the oracle sees the rows as
  DRAWN, the planner fits them at 1.5 x L — a slide is named only when the next unit and a
  further row fit), and from the swimlanes' own identity: which unit begins a slide is never
  read from ``lanes[].part`` / ``.more``, so the count is judged before a band says them.
* ``count_not_minimal`` / ``label_not_largest`` / ``column_not_narrowest`` / ``pin_not_kept``
  / ``floor_plan_faulty`` — the count, over the ladder (:func:`minimal_faults`): the planner
  pinned at every label size and name column, EACH PINNED DECK JUDGED BY THE RULES ABOVE,
  never needs fewer slides; no larger label reaches the deck's count; no narrower column
  reaches it at the deck's label. It does not read the planner's record of its search.
* ``marking_missing`` — the marking on every slide and page (:func:`marking_faults`: on a
  painter's furniture, page by page — no layout field carries the marking).

THE MINIMAL-COUNT SWEEP IS SLOW (105 pinned plans a deck: 15 label sizes x 7 name columns), so
a population runs it on a SAMPLE by default — :func:`sweep_sample`: :data:`SWEEP_SAMPLE` decks
of those that paginate, evenly spaced in population order — and on EVERY deck when the
environment says ``LODESTAR_DECK_SWEEP=full``.
"""

from __future__ import annotations

import math
import os
import re
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Any

from reports import page_space_oracle as oracle
from reports.page_space_oracle import EPS, Box, Expect, FieldMissing, om

# ── the contract's constants (this module's own copies — written from the contract) ──────────

#: The ladder of label sizes a deck is planned on (D2: 7.0 to 14.0 by 0.5) and the candidate
#: name columns (their right edges). Pinned to the layout's ``LABEL_LADDER`` / ``GUTTERS``.
LADDER: tuple[float, ...] = tuple(7.0 + 0.5 * i for i in range(15))
COLUMNS: tuple[float, ...] = oracle.NAME_COLUMNS
#: The floor is a PAIR (A6, D2): rows at least this many label sizes apart.
PITCH_F = 1.5
#: A band's furniture, in points: it is ``2.5 + rows x pitch + 2.5`` tall; bands 2 pt apart.
LANE_PAD, LANE_GAP = 2.5, 2.0
#: The header of a deck's slides is fitted to an edge at most this far left of the leftmost
#: ink of any mark on any slide (R6 judges against ``that ink - MARK_GAP``).
MARK_GAP = 12.0
#: What a deck mark reads, by its kind (``k``: this slide, the next, the one before).
MARK_TEXT: Mapping[str, str] = {
    "slide": "slide {k} of {n}",
    "continues": "Continues on slide {k}",
    "continued-from": "Continued from slide {k}",
}
#: A later part's mark; what a change-log slide's title begins with; its line pitch in em; and
#: what the UNIQUE ID cell of an entry with no id reads (DESIGN-SYSTEM: missing shows a dash).
PART_MARK = "(continued)"
LOG_TITLE = "Change log (continued)"
LOG_PITCH = 1.25
NO_ID = "\u2014"
#: The faces a change-log slide's lines are set in: its entries, and its heads and group rows.
LOG_FACES: tuple[str, ...] = (om.MONO, om.HELVETICA)
LOG_BOLD_FACES: tuple[str, ...] = (om.MONO, om.HELVETICA, om.HELVETICA_BOLD)
#: The 2.3 slide rules this module switches ON for every list slide of a deck — all of the
#: page oracle's opt-in rules that a LAYOUT can be judged by (the marking is a painter's).
SLIDE_RULES: tuple[str, ...] = tuple(k for k in oracle.OPT_IN_KINDS if k != "marking_missing")
#: The minimal-count sweep: the environment variable that asks for every deck, and how many
#: decks the default sample holds.
SWEEP_ENV, SWEEP_SAMPLE = "LODESTAR_DECK_SWEEP", 4

DECK_FIELDS: tuple[str, ...] = (
    "page_size",
    "slides",
    "label_pt",
    "lane_col_x1",
    "links",
    "link_notes",
    "notes",
    "other_page",
)
SLIDE_FIELDS: tuple[str, ...] = ("kind", "w", "h", "page_size", "slide", "slides", "deck_marks")
LANE_FIELDS: tuple[str, ...] = ("index", "color", "mark", "part", "more")
LOG_FIELDS: tuple[str, ...] = (
    "title",
    "title_y",
    "title_pt",
    "subtitle",
    "sub_y",
    "sub_pt",
    "x0",
    "x1",
    "size",
    "pitch",
    "head_y",
    "columns",
    "rows",
)

DECK_KINDS: tuple[str, ...] = (
    "field_missing",  # the deck, a slide, a band or a table does not state a contract field
    "slide_order",  # list slides, then change-log slides (none on a Timeline deck)
    "row_missing",  # a row of the list / a risk of the register is on no slide
    "row_twice",  # ... or drawn more than once
    "row_unknown",  # a row is drawn that the list does not have
    "time_scale_differs",  # t0, t1, x0, x1, the months, the years or the data date differ
    "name_column_differs",  # the name column is not the deck's ONE column on every slide
    "label_size_differs",  # the label size is not the deck's ONE size on every slide
    "title_size_differs",  # the title is not ONE size on every slide
    "subtitle_size_differs",  # the subtitle is not ONE size on every slide
    "page_size_differs",  # a slide is not on the deck's page, or the deck not on the asked one
    "lane_identity",  # a swimlane's index or colour is not the whole list's on every slide
    "chip_colour",  # a legend chip is not its band's colour
    "slide_tag_wrong",  # "slide k of n" is not on the slide, or not right
    "continuation_note_wrong",  # "Continues on" / "Continued from" missing, wrong or unowed
    "part_mark_wrong",  # "(continued)" on a first part, or not on a later one
    "parts_broken",  # a swimlane's parts are not contiguous and in order (or swimlanes not)
    "link_not_shown",  # a link is neither drawn, nor stubbed, nor explained by a note
    "link_shown_twice",  # ... or shown more than once
    "link_half_shown",  # ... or one of its two stubs is missing / a whole link lacks an end
    "stub_misplaced",  # a stub is not on its end's slide, or not at its item
    "stub_key_wrong",  # a stub's key line is missing or does not say where the link goes
    "link_not_asked",  # a link is drawn that the operator did not make
    "link_note_wrong",  # a link note says "is on slide", or the notes are not one per link
    "change_missing",  # a change-log entry is in no box and on no change-log slide
    "change_twice",  # ... or shown more than once
    "change_unknown",  # an entry is shown that the change log does not have
    "change_misstated",  # an entry's lines do not carry its change
    "pointer_wrong",  # "+N more on slide m": N or m is not what the deck holds
    "counts_not_once",  # a swimlane's counts are stated nowhere, or twice
    "log_cell",  # a change-log slide's line leaves its cell
    "log_rows",  # ... its rows overlap or leave the table's zone
    "log_group",  # ... an entry is not under its swimlane's group row, or a group row is last
    "squeeze_needed",  # a text is wider than the width the layout reserved for it
    "rows_too_close",  # rows nearer than 1.5 x the label size
    "count_not_tight",  # a slide leaves room for the unit that begins the next one
    "count_not_minimal",  # a pinned plan, judged legal, needs fewer slides
    "label_not_largest",  # a larger label reaches the deck's count
    "column_not_narrowest",  # a narrower name column reaches it at the deck's label
    "pin_not_kept",  # the planner pinned to one label and one column drew another
    "floor_plan_faulty",  # the planner pinned at the floor and the widest column drew faults
    "marking_missing",  # a page of an export lacks the marking (top, foot) or the source
)

_ABSENT: Any = object()
_get = oracle._get
_fold = oracle._fold
_squash = oracle._squash
#: The typographic twins of a hyphen: "slides 1-2" says the same with any of them.
_DASHES = str.maketrans(dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212", "-"))


@dataclass(frozen=True)
class DeckFault:
    """One fault of a deck: ``slide`` is the slide's number (0: the deck itself)."""

    slide: int
    kind: str
    where: str
    detail: str

    def __str__(self) -> str:
        at = "deck" if self.slide == 0 else f"slide {self.slide}"
        return f"{at}: {self.kind} [{self.where}] {self.detail}"


@dataclass(frozen=True)
class DeckExpect:
    """What was ASKED of the deck, from the operator's lists — never from the layout.

    ``page`` is the page size by NAME (a key of ``page_space_oracle.PAGES``); ``rows`` every
    row of the list as ``(swimlane, name)`` in the list's own order (on a Compare: every
    current row, then every prior row the current list no longer has); ``risks`` every risk
    of the register that must be drawn; ``links`` the operator's links in the order made, as
    ``(pred key, succ key, type)`` — the link's NUMBER is its place here, from 1; ``changes``
    the whole comparison's change log as ``(swimlane, uid, name, text)`` in the log's order —
    ``None`` on a Timeline, which has no change log and no change-log slide; ``counts`` (may
    be empty) the fragments a swimlane's counts statement carries (``"slipped 2"``), by the
    swimlane's name."""

    page: str
    title: str
    rows: tuple[tuple[str, str], ...]
    risks: tuple[tuple[str, str], ...] = ()
    links: tuple[tuple[str, str, str], ...] = ()
    changes: tuple[tuple[str, str, str, str], ...] | None = None
    counts: Mapping[str, tuple[str, ...]] = field(default_factory=dict)


# ── reading ───────────────────────────────────────────────────────────────────────────────────


def _num(obj: Any, name: str) -> float | None:
    return oracle._stated(obj, name)


def _int(obj: Any, name: str) -> int | None:
    value = _get(obj, name, _ABSENT)
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _flat(lines: Iterable[Any]) -> str:
    """Lines as ONE run of text: joined by spaces, whitespace collapsed."""
    return " ".join(" ".join(str(s) for s in lines).split())


def _hyphened(text: str) -> str:
    """``text`` squashed, every twin of a hyphen a hyphen: what a line SAYS, not how it is set."""
    return _squash(text.translate(_DASHES))


def _list(obj: Any, name: str) -> list[Any]:
    value = _get(obj, name)
    return list(value) if isinstance(value, (list, tuple)) else []


def _same(a: Any, b: Any) -> bool:
    """Equal, numbers to :data:`EPS` (a layout's floats are not compared to the last bit)."""
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b or a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= EPS
    return bool(a == b)


def _ink(
    text: str, x: float, baseline: float, pt: float, faces: Sequence[str], anchor: str = "start"
) -> tuple[float, float, float, float]:
    """A run's ink box ``(x0, y0, x1, y1)``: as wide as the widest face a painter sets it in."""
    wide = max(om.text_width(text, pt, face) for face in faces)
    x0 = x - wide if anchor == "end" else x - wide / 2 if anchor == "middle" else x
    return x0, baseline - oracle.ASCENT * pt, x0 + wide, baseline + oracle.DESCENT * pt


def _mark_boxes(slide: Any) -> list[tuple[str, str, tuple[float, float, float, float], float]]:
    """A slide's deck marks as ``(kind, text of the line, ink box, size)`` per line."""
    out = []
    for mark in _list(slide, "deck_marks"):
        pt = _num(mark, "size") or 0.0
        x, y = _num(mark, "x") or 0.0, _num(mark, "y") or 0.0
        anchor = str(_get(mark, "anchor", "start") or "start")
        for j, line in enumerate(str(s) for s in _list(mark, "lines")):
            box = _ink(line, x, y + j * oracle.LINE_PITCH * pt, pt, oracle.MARK_FACES, anchor)
            out.append((str(_get(mark, "kind", "")), line, box, pt))
    return out


@dataclass
class _Band:
    """One swimlane band of one list slide, as the deck rules see it."""

    slide: int
    pos: int
    name: str
    lane: Any
    y0: float
    y1: float

    @property
    def key(self) -> str:
        return _fold(self.name)


def _bands(k: int, slide: Any) -> list[_Band]:
    out = []
    for pos, lane in enumerate(_list(slide, "lanes")):
        y0, y1 = _num(lane, "y0") or 0.0, _num(lane, "y1") or 0.0
        out.append(_Band(k, pos, str(_get(lane, "name", "")), lane, y0, y1))
    return out


def _shape_x(slide: Any, item: Any) -> tuple[float, float] | None:
    """The x-extent of an item's CURRENT shape (``None``: it draws none)."""
    x0 = _num(item, "x0")
    if x0 is None:
        return None
    if _get(item, "milestone") or _get(item, "kind") == "risk":
        half = ((_num(item, "ms") or 0.0) or (_num(slide, "ms") or 0.0)) / 2
        return x0 - half, x0 + half
    x1 = _num(item, "x1")
    return (x0, x0) if x1 is None else (min(x0, x1), max(x0, x1))


# ── the deck's rules ──────────────────────────────────────────────────────────────────────────


class _Deck:
    """A deck being judged: its slides by kind, and the faults found so far."""

    def __init__(self, deck: Any, expect: DeckExpect) -> None:
        if expect.page not in oracle.PAGES:
            raise ValueError(f"{expect.page!r} is no page an ask can name: {sorted(oracle.PAGES)}")
        self.deck, self.expect = deck, expect
        self.out: list[DeckFault] = []
        self.slides: list[Any] = _list(deck, "slides")
        self.n = len(self.slides)
        numbered = list(enumerate(self.slides, start=1))
        self.lists = [(k, s) for k, s in numbered if _get(s, "kind") == "list"]
        self.logs = [(k, s) for k, s in numbered if _get(s, "kind") == "log"]
        self.bands: list[_Band] = [b for k, s in self.lists for b in _bands(k, s)]
        #: the list's swimlanes in its own order (first seen: the rows, then the risks)
        self.order: dict[str, int] = {}
        for lane, _name in (*expect.rows, *expect.risks):
            self.order.setdefault(_fold(lane), len(self.order))
        #: per item key: the slides it is drawn on, with the item and its band
        self.at: dict[str, list[tuple[int, Any, _Band | None]]] = {}
        for k, s in self.lists:
            bands = [b for b in self.bands if b.slide == k]
            for item in _list(s, "items"):
                key = str(_get(item, "key", "") or "")
                pos = _int(item, "lane")
                band = bands[pos] if pos is not None and 0 <= pos < len(bands) else None
                if key:
                    self.at.setdefault(key, []).append((k, item, band))

    def fault(self, slide: int, kind: str, where: str, detail: str) -> None:
        self.out.append(DeckFault(slide, kind, where, detail))

    def need(self, slide: int, obj: Any, names: Sequence[str], where: str) -> None:
        """``field_missing`` for each of ``names`` that ``obj`` does not state."""
        for name in names:
            if _get(obj, name, _ABSENT) is _ABSENT:
                detail = "the contract's field is not stated: the oracle supplies none"
                self.fault(slide, "field_missing", f"{where}{name}", detail)


def _fields(d: _Deck) -> None:
    d.need(0, d.deck, DECK_FIELDS, "")
    if not d.slides:
        d.fault(0, "field_missing", "slides", "a deck is never empty: it has no slide")
    for k, slide in enumerate(d.slides, start=1):
        d.need(k, slide, SLIDE_FIELDS, "")
        kind = _get(slide, "kind")
        if kind not in ("list", "log"):
            d.fault(k, "field_missing", "kind", f"{kind!r} is neither 'list' nor 'log'")
        elif kind == "log":
            d.need(k, slide, LOG_FIELDS, "")
        else:
            d.need(k, slide, ("link_key",), "")
            for pos, lane in enumerate(_list(slide, "lanes")):
                d.need(k, lane, LANE_FIELDS, f"lanes[{pos}].")


def _order(d: _Deck) -> None:
    """List slides, then change-log slides; every slide says which it is of how many."""
    kinds = [str(_get(s, "kind", "")) for s in d.slides]
    if kinds and kinds[0] != "list":
        detail = f"the first slide is {kinds[0]!r}: a deck begins with a list slide"
        d.fault(1, "slide_order", "slides", detail)
    for (k, a), (_j, b) in pairwise(enumerate(kinds, start=1)):
        if a == "log" and b == "list":
            detail = "a list slide follows a change-log slide: the change log ends the deck"
            d.fault(k + 1, "slide_order", "slides", detail)
    if d.expect.changes is None and d.logs:
        detail = f"{len(d.logs)} change-log slide(s) on a Timeline deck, which has no change log"
        d.fault(d.logs[0][0], "slide_order", "slides", detail)
    for k, slide in enumerate(d.slides, start=1):
        said = (_int(slide, "slide"), _int(slide, "slides"))
        if said != (k, d.n):
            detail = f"the slide states slide {said[0]} of {said[1]}; it is slide {k} of {d.n}"
            d.fault(k, "slide_tag_wrong", "slide", detail)


def _slides(d: _Deck) -> None:
    """Every slide by the page oracle, the 2.3 rules ON; a change-log slide by this module."""
    inks = [box[0] for _k, s in enumerate(d.slides) for _kind, _t, box, _pt in _mark_boxes(s)]
    edge = min(inks) - MARK_GAP if inks else None
    names = tuple(lane for lane, _name in (*d.expect.rows, *d.expect.risks))
    ask = Expect(names, (), d.expect.title, page=oracle.PAGES[d.expect.page], header_x1=edge)
    for k, slide in d.lists:
        try:
            sc = oracle.scene(slide)
        except FieldMissing as gone:
            for name in gone.fields:
                d.fault(k, "field_missing", name, "the layout does not emit it (a finite number)")
            continue
        found, notes = oracle.judge(sc, expect=ask, also=SLIDE_RULES)
        for f in found:
            d.fault(k, f.kind, f.where, f.detail)
        for note in notes:
            if note.kind in ("reserve_short", "inside_overflow"):
                detail = f"a painter must squeeze it ({note.kind}): {note.detail}"
                d.fault(k, "squeeze_needed", note.where, detail)
    for k, slide in d.logs:
        _log_slide(d, k, slide)


def _one_of_each(d: _Deck) -> None:
    """ONE time scale, name column, label size, title size, subtitle size and page size."""
    if not d.lists:
        return
    first_k, first = d.lists[0]
    scale = ("t0", "t1", "x0", "x1", "today_x", "today_iso")
    ticks = {"months": ("x", "label", "label_x"), "years": ("x0", "x1", "label", "label_x")}

    def rows(slide: Any, name: str) -> list[tuple[Any, ...]]:
        return [tuple(_get(t, f) for f in ticks[name]) for t in _list(slide, name)]

    for k, slide in d.lists[1:]:
        differ = [f for f in scale if not _same(_get(slide, f), _get(first, f))]
        for name in ticks:
            a, b = rows(slide, name), rows(first, name)
            same = len(a) == len(b) and all(
                _same(x, y)
                for ra, rb in zip(a, b, strict=False)
                for x, y in zip(ra, rb, strict=True)
            )
            if not same:
                differ.append(name)
        if differ:
            said = ", ".join(f"{f} {_get(slide, f)!r}" for f in differ if f not in ticks)
            detail = f"{', '.join(differ)} differ from slide {first_k}'s"
            d.fault(k, "time_scale_differs", "scale", f"{detail} ({said})" if said else detail)
    column, label = _num(d.deck, "lane_col_x1"), _num(d.deck, "label_pt")
    for k, slide in d.lists:
        here = (_num(slide, "lane_col_x0"), _num(slide, "lane_col_x1"))
        want = (_num(first, "lane_col_x0"), column)
        if not (_same(here[0], want[0]) and _same(here[1], want[1])):
            detail = f"the name column is {here[0]}..{here[1]}; the deck's is {want[0]}..{want[1]}"
            d.fault(k, "name_column_differs", "lane_col_x1", detail)
        if not _same(_num(slide, "label_pt"), label):
            detail = f"label_pt is {_get(slide, 'label_pt')!r}; the deck's ONE size is {label!r}"
            d.fault(k, "label_size_differs", "label_pt", detail)
        own = [i for i, p in enumerate(_list(slide, "items")) if _get(p, "label_pt") is not None]
        if own:
            detail = f"{len(own)} item(s) carry a label_pt of their own (first: items[{own[0]}])"
            d.fault(k, "label_size_differs", "items", detail)
    page = _get(d.deck, "page_size")
    if page != d.expect.page:
        detail = f"the deck says {page!r}; {d.expect.page!r} was asked for"
        d.fault(0, "page_size_differs", "page_size", detail)
    want_wh = oracle.PAGES.get(str(page))
    sizes = {"title_size_differs": "title_pt", "subtitle_size_differs": "sub_pt"}
    for k, slide in enumerate(d.slides, start=1):
        wh = (_num(slide, "w"), _num(slide, "h"))
        if _get(slide, "page_size") != page or want_wh is None or not _same(wh[0], want_wh[0]):
            detail = f"the slide is {_get(slide, 'page_size')!r} ({wh[0]} x {wh[1]}); the deck"
            d.fault(k, "page_size_differs", "page_size", f"{detail} is {page!r}")
        elif not _same(wh[1], want_wh[1]):
            detail = f"the slide is {wh[0]} x {wh[1]}; the page {page!r} is {want_wh}"
            d.fault(k, "page_size_differs", "h", detail)
        for kind, name in sizes.items():
            if k > 1 and not _same(_num(slide, name), _num(d.slides[0], name)):
                detail = (
                    f"{name} is {_get(slide, name)!r}; slide 1 sets {_get(d.slides[0], name)!r}"
                )
                d.fault(k, kind, name, detail)


def _rows(d: _Deck) -> None:
    """Every row of the list and every risk of the register on exactly ONE slide, once."""
    drawn: dict[bool, dict[tuple[str, str], list[int]]] = {False: {}, True: {}}
    spelled: dict[tuple[str, str], str] = {}
    for k, slide in d.lists:
        bands = [b for b in d.bands if b.slide == k]
        for item in _list(slide, "items"):
            pos = _int(item, "lane")
            lane = bands[pos].name if pos is not None and 0 <= pos < len(bands) else ""
            key = (_fold(lane), str(_get(item, "name", "")))
            spelled.setdefault(key, lane)
            drawn[_get(item, "kind") == "risk"].setdefault(key, []).append(k)
    for risk, asked in ((False, d.expect.rows), (True, d.expect.risks)):
        what = "the risk" if risk else "the row"
        want = Counter((_fold(lane), name) for lane, name in asked)
        named = {(_fold(lane), name): lane for lane, name in asked}
        for key, n in want.items():
            on = drawn[risk].get(key, [])
            if len(on) < n:
                detail = f"{what} {key[1]!r} of {named[key]!r} is asked for {n} time(s) and"
                d.fault(0, "row_missing", "rows", f"{detail} drawn {len(on)} (slides {on})")
        for key, on in drawn[risk].items():
            if len(on) > want[key]:
                kind = "row_twice" if want[key] else "row_unknown"
                detail = f"{what} {key[1]!r} of {spelled[key]!r} is drawn {len(on)} time(s), on"
                detail += f" slides {on}; the list has it {want[key]} time(s)"
                d.fault(on[-1], kind, "rows", detail)


def _lanes(d: _Deck) -> None:
    """A swimlane keeps its index and colour; its chip is its band's colour; the mark stands
    on every later part and on no first part; parts contiguous, in order; swimlanes in the
    list's own order."""
    seen: dict[str, tuple[Any, Any, int]] = {}
    for b in d.bands:
        index, color = _get(b.lane, "index"), _get(b.lane, "color")
        want = d.order.get(b.key)
        if want is not None and index != want:
            detail = f"{b.name!r} has index {index!r}; it is swimlane {want} of the list"
            d.fault(b.slide, "lane_identity", f"lanes[{b.pos}].index", detail)
        if b.key in seen and seen[b.key][:2] != (index, color):
            was = seen[b.key]
            detail = f"{b.name!r} has index {index!r} and colour {color!r}; on slide {was[2]} it"
            detail += f" has index {was[0]!r} and colour {was[1]!r}"
            d.fault(b.slide, "lane_identity", f"lanes[{b.pos}]", detail)
        seen.setdefault(b.key, (index, color, b.slide))
        part, mark = _int(b.lane, "part"), _get(b.lane, "mark")
        if part is not None and mark != (PART_MARK if part > 0 else ""):
            which = "a later part" if part > 0 else "a first part"
            detail = f"{b.name!r} is {which} (part {part}) and its mark is {mark!r}"
            d.fault(b.slide, "part_mark_wrong", f"lanes[{b.pos}].mark", detail)
    for k, slide in d.lists:
        colours = {b.name: _get(b.lane, "color") for b in d.bands if b.slide == k}
        for i, entry in enumerate(_list(slide, "legend")):
            label = str(_get(entry, "label", ""))
            chip = _get(entry, "kind") == "lane" and label in colours
            if chip and _get(entry, "color") != colours[label]:
                detail = f"the chip of {label!r} is colour {_get(entry, 'color')!r}; its band"
                d.fault(k, "chip_colour", f"legend[{i}]", f"{detail} is {colours[label]!r}")
    _parts(d)


def _parts(d: _Deck) -> None:
    def said(b: _Band) -> tuple[Any, int | None, Any]:
        return _get(b.lane, "index"), _int(b.lane, "part"), _get(b.lane, "more")

    per_slide: dict[int, list[_Band]] = {}
    for b in d.bands:
        per_slide.setdefault(b.slide, []).append(b)
    for k, bands in per_slide.items():
        for upper, lower in pairwise(bands):
            if lower.y0 < upper.y0 - EPS:
                detail = f"{lower.name!r} is listed after {upper.name!r} and drawn above it"
                d.fault(k, "parts_broken", f"lanes[{lower.pos}]", detail)
    for prev, b in pairwise(d.bands):
        (pi, pp, pm), (index, part, _more) = said(prev), said(b)
        where = f"lanes[{b.pos}]"
        if not isinstance(pi, int) or not isinstance(index, int) or part is None or pp is None:
            continue
        if index < pi:
            detail = f"{b.name!r} (swimlane {index}) follows {prev.name!r} (swimlane {pi}):"
            d.fault(b.slide, "parts_broken", where, f"{detail} the list's own order is kept")
        elif index == pi:
            first = b.pos == 0 and b.slide == prev.slide + 1
            last = prev.pos == len(per_slide[prev.slide]) - 1
            if not (part == pp + 1 and first and last and pm is True):
                detail = f"{b.name!r} part {part} follows its part {pp} (slide {prev.slide},"
                detail += f" more {pm!r}): a part continues the LAST band of the slide before"
                detail += " as the FIRST band of its own, one part on"
                d.fault(b.slide, "parts_broken", where, detail)
        else:
            if part != 0:
                detail = f"{b.name!r} begins the deck's swimlane {index} as part {part}"
                d.fault(b.slide, "parts_broken", where, detail)
            if pm is not False:
                detail = f"{prev.name!r} says a later part follows (more {pm!r}) and"
                detail += f" {b.name!r} follows it"
                d.fault(prev.slide, "parts_broken", f"lanes[{prev.pos}].more", detail)
    if d.bands:
        first, last = d.bands[0], d.bands[-1]
        if _int(first.lane, "part") not in (0, None):
            detail = f"{first.name!r} begins the deck as part {_get(first.lane, 'part')!r}"
            d.fault(first.slide, "parts_broken", "lanes[0]", detail)
        if _get(last.lane, "more") is True:
            detail = f"{last.name!r} ends the deck and says a later part follows"
            d.fault(last.slide, "parts_broken", f"lanes[{last.pos}].more", detail)


def _marks(d: _Deck) -> None:
    """ "slide k of n" on every slide; the two notes on the list slides that owe them."""
    list_ks = [k for k, _s in d.lists]
    for k, slide in enumerate(d.slides, start=1):
        marks = _list(slide, "deck_marks")
        by_kind: dict[str, list[str]] = {}
        for mark in marks:
            by_kind.setdefault(str(_get(mark, "kind", "")), []).append(_flat(_list(mark, "lines")))
        if d.n == 1:
            if marks:
                detail = f"a one-slide deck paints no mark; this one carries {sorted(by_kind)}"
                d.fault(k, "slide_tag_wrong", "deck_marks", detail)
            continue
        is_list = k in list_ks
        owed = {
            "slide": MARK_TEXT["slide"].format(k=k, n=d.n),
            "continues": MARK_TEXT["continues"].format(k=k + 1)
            if is_list and k != list_ks[-1]
            else None,
            "continued-from": MARK_TEXT["continued-from"].format(k=k - 1)
            if is_list and k != list_ks[0]
            else None,
        }
        for kind, want in owed.items():
            name = "slide_tag_wrong" if kind == "slide" else "continuation_note_wrong"
            got = by_kind.get(kind, [])
            if (want is None and got) or (want is not None and got != [want]):
                detail = f"the {kind!r} mark reads {got!r}; this slide owes {want!r}"
                d.fault(k, name, f"deck_marks[{kind}]", detail)
        for kind in sorted(set(by_kind) - set(owed)):
            detail = f"{kind!r} is no kind of deck mark ({sorted(MARK_TEXT)})"
            d.fault(k, "continuation_note_wrong", "deck_marks", detail)
        # in the header zone, at its right edge: above the time scale (or the table's heads)
        right = (_num(slide, "w") or 0.0) - oracle.PAGE_RIGHT
        floor = _num(slide, "year_y0") if is_list else None
        if not is_list and _num(slide, "head_y") is not None and _num(slide, "size") is not None:
            floor = (_num(slide, "head_y") or 0.0) - oracle.ASCENT * (_num(slide, "size") or 0.0)
        for kind, text, box, _pt in _mark_boxes(slide):
            if box[2] > right + EPS or (floor is not None and box[3] > floor + EPS):
                name = "slide_tag_wrong" if kind == "slide" else "continuation_note_wrong"
                detail = f"{text!r} (x {box[0]:.1f}..{box[2]:.1f}, y {box[1]:.1f}..{box[3]:.1f})"
                detail += f" is not in the header zone (right edge {right:.1f}, above {floor})"
                d.fault(k, name, f"deck_marks[{kind}]", detail)


def _links(d: _Deck) -> None:
    """Every link whole on one slide, or one OUT and one IN stub of its number on the slides
    where the ORACLE finds its two ends, each with its key line — or not shown, and noted."""
    asked = list(d.expect.links)
    wholes: dict[tuple[str, str, str], list[int]] = {}
    stubs: dict[tuple[int, str], list[tuple[int, Any]]] = {}
    keys: dict[tuple[int, int], list[str]] = {}
    for k, slide in d.lists:
        for i, link in enumerate(_list(slide, "links")):
            kind = str(_get(link, "kind", ""))
            ends = (str(_get(link, "pred", "")), str(_get(link, "succ", "")))
            if kind not in ("stub-out", "stub-in"):
                wholes.setdefault((*ends, kind), []).append(k)
                continue
            tag = str(_get(link, "tag", "") or "")
            number = int(tag) if tag.isdigit() else 0
            if not 1 <= number <= len(asked) or asked[number - 1][:2] != ends:
                detail = f"the {kind} tagged {tag!r} joining {ends} is no link of the"
                detail += f" operator's list by that number ({len(asked)} link(s))"
                d.fault(k, "stub_key_wrong", f"links[{i}]", detail)
                continue
            stubs.setdefault((number, kind), []).append((k, link))
        for i, key in enumerate(_list(slide, "link_key")):
            number = _int(key, "number")
            if number is None:
                d.fault(k, "field_missing", f"link_key[{i}].number", "a key line names its stub")
                continue
            keys.setdefault((k, number), []).append(_flat(_list(key, "lines")))
    for (k, number), lines in keys.items():
        if not any(
            k == at for kind in ("stub-out", "stub-in") for at, _l in stubs.get((number, kind), [])
        ):
            detail = f"the key line {lines[0]!r} explains stub {number}, which is not on this slide"
            d.fault(k, "stub_key_wrong", f"link_key[{number}]", detail)
    for link, on in wholes.items():
        if link not in asked:
            d.fault(on[0], "link_not_asked", "links", f"{link} is drawn; the operator made no such")
    unshown = 0
    for number, (pred, succ, kind) in enumerate(asked, start=1):
        what = f"link {number} ({pred!r} \u2192 {succ!r}, {kind})"
        whole = wholes.get((pred, succ, kind), [])
        outs, ins = stubs.get((number, "stub-out"), []), stubs.get((number, "stub-in"), [])
        p_on, s_on = (sorted({k for k, _i, _b in d.at.get(key, [])}) for key in (pred, succ))
        if not whole and not outs and not ins:
            unshown += 1
            continue
        if len(whole) > 1 or (whole and (outs or ins)) or len(outs) > 1 or len(ins) > 1:
            detail = f"{what} is drawn whole on slides {whole} and stubbed out on"
            detail += f" {[k for k, _l in outs]}, in on {[k for k, _l in ins]}"
            d.fault(0, "link_shown_twice", f"link:{number}", detail)
            continue
        if whole:
            if p_on != whole or s_on != whole:
                detail = f"{what} is drawn whole on slide {whole[0]}; its ends are on slides"
                d.fault(
                    whole[0], "link_half_shown", f"link:{number}", f"{detail} {p_on} and {s_on}"
                )
            continue
        if not outs or not ins:
            gone = "IN" if outs else "OUT"
            detail = f"{what} has an {'OUT' if outs else 'IN'} stub and no {gone} stub"
            d.fault(0, "link_half_shown", f"link:{number}", detail)
        for which, found, own, other, word in (
            ("stub-out", outs, pred, succ, "to"),
            ("stub-in", ins, succ, pred, "from"),
        ):
            for k, stub in found:
                _stub(d, number, kind, which, k, stub, own, other, word, keys)
    notes = [str(n) for n in _list(d.deck, "link_notes")]
    if len(notes) != unshown:
        detail = f"{unshown} of the {len(asked)} link(s) are not shown and the deck has"
        detail += f" {len(notes)} link note(s): one sentence per link not shown, none for one shown"
        d.fault(
            0, "link_not_shown" if len(notes) < unshown else "link_note_wrong", "link_notes", detail
        )
    for where, k, lines in [("deck", 0, notes)] + [
        ("slide", k, [str(n) for n in _list(s, "link_notes")]) for k, s in d.lists
    ]:
        for note in lines:
            if "is on slide" in " ".join(note.split()).casefold():
                d.fault(k, "link_note_wrong", "link_notes", f"a {where} note says where: {note!r}")
            elif where == "slide" and note not in notes:
                detail = f"the slide's note is not one of the deck's: {note!r}"
                d.fault(k, "link_note_wrong", "link_notes", detail)


def _stub(
    d: _Deck,
    number: int,
    kind: str,
    which: str,
    k: int,
    stub: Any,
    own: str,
    other: str,
    word: str,
    keys: Mapping[tuple[int, int], list[str]],
) -> None:
    """One stub of link ``number``: on its own end's slide, at its item, and explained."""
    where = f"link:{number}"
    own_at, other_at = d.at.get(own, []), d.at.get(other, [])
    own_on = sorted({at for at, _i, _b in own_at})
    other_on = sorted({at for at, _i, _b in other_at})
    if own_on != [k]:
        detail = f"the {which} of link {number} is on slide {k}; its end {own!r} is drawn on"
        d.fault(k, "stub_misplaced", where, f"{detail} slides {own_on}")
        return
    if other_on == [k]:
        detail = f"both ends of link {number} are on slide {k}: it is drawn whole there, not"
        d.fault(k, "stub_misplaced", where, f"{detail} as a {which}")
        return
    slide = d.slides[k - 1]
    _at, item, _band = own_at[0]
    points = _list(stub, "shaft") if which == "stub-out" else _list(stub, "head")
    extent, y = _shape_x(slide, item), _num(item, "y")
    try:
        px, py = float(points[0][0]), float(points[0][1])
    except (IndexError, TypeError, ValueError):
        px = py = math.nan
    touching = (
        extent is not None
        and y is not None
        and abs(py - y) <= 0.5
        and extent[0] - 0.5 <= px <= extent[1] + 0.5
    )
    if not touching:
        end = "shaft starts" if which == "stub-out" else "tip is"
        detail = f"the {which} of link {number}: its {end} at ({px:.1f}, {py:.1f}); its item"
        detail += f" {_get(item, 'name')!r} is drawn x {extent} at y {y}"
        d.fault(k, "stub_misplaced", where, detail)
    lines = keys.get((k, number), [])
    if len(lines) != 1:
        detail = f"the {which} of link {number} has {len(lines)} key line(s) on its slide"
        d.fault(k, "stub_key_wrong", where, detail)
        return
    text, squashed = lines[0], _squash(lines[0])
    wants = [f"{number} "] if not text.startswith(f"{number} ") else []
    there = other_on[0] if len(other_on) == 1 else None
    if there is None or _squash(f"{word} slide {there}:") not in squashed:
        wants.append(f"'{word} slide {there}:' (where its other end is drawn)")
    named = re.findall(r"slides? (\d+)", text)
    if there is not None and any(int(n) != there for n in named):
        wants.append(f"no other slide than {there} (it names {named})")
    if f"({kind})" not in text:
        wants.append(f"({kind})")
    for _at2, it, b in (own_at[0], *other_at[:1]):
        for part in (b.name if b is not None else "", str(_get(it, "name", ""))):
            if not part or _squash(part) not in squashed:
                wants.append(f"the whole name {part!r}")
    if wants:
        detail = f"the key line {text!r} of the {which} of link {number} lacks"
        d.fault(k, "stub_key_wrong", where, f"{detail} {'; '.join(wants)}")


_FIGURE = re.compile(r"[+\u2212-]\d+ cal d")


def _changes(d: _Deck) -> None:
    """Per swimlane the deck draws: what its boxes show and what the change-log slides list
    are, together and each once, its entries of the whole change log; the pointers are true;
    the counts are stated once."""
    if d.expect.changes is None:
        return
    asked: dict[str, list[tuple[str, str, str]]] = {}
    spelled: dict[str, str] = {}  # an item's name as the change log spells it
    for lane, uid, name, text in d.expect.changes:
        asked.setdefault(_fold(lane), []).append((_squash(uid), _squash(name), _squash(text)))
        spelled.setdefault(_squash(name), name)
    drawn = {b.key: b for b in reversed(d.bands)}  # the swimlanes the deck draws (first band)
    on: dict[str, list[int]] = {}
    for b in d.bands:
        on.setdefault(b.key, []).append(b.slide)
    boxed: dict[str, list[tuple[int, str, str, list[str]]]] = {}
    pointers: dict[str, list[tuple[int, int, int, int, int]]] = {}
    counted: dict[str, list[tuple[int, str, str]]] = {}
    boxes_of: dict[str, list[tuple[int, int, str]]] = {}
    for k, slide in d.lists:
        bands = [b for b in d.bands if b.slide == k]
        for i, box in enumerate(_list(slide, "summaries")):
            pos = _int(box, "lane")
            if pos is None or not 0 <= pos < len(bands):
                continue
            key, lines = bands[pos].key, [str(s) for s in _list(box, "lines")]
            boxes_of.setdefault(key, []).append((k, i, _squash(" ".join(lines))))
            head, more = _int(box, "head"), _int(box, "more")
            entries = _get(box, "entries")
            if head is None or more is None or not isinstance(entries, (list, tuple)):
                continue  # what it shows is not stated: change_not_shown names it on its slide
            at = head
            for entry in entries:
                n = _int(entry, "n") or 0
                uid, name = str(_get(entry, "uid", "") or ""), str(_get(entry, "name", "") or "")
                boxed.setdefault(key, []).append(
                    (k, _squash(uid), _squash(name), lines[at : at + n])
                )
                at += n
            m, m_to = _int(box, "more_slide") or 0, _int(box, "more_slide_to") or 0
            pointers.setdefault(key, []).append((k, i, more, m, m_to))
            if _get(box, "counts") is True:
                counted.setdefault(key, []).append(
                    (k, f"summary:{i}", _squash(" ".join(lines[:head])))
                )
    logged: dict[str, list[tuple[int, str, str, str]]] = {}
    groups: dict[str, list[tuple[int, Any]]] = {}
    for k, slide in d.logs:
        for row in _list(slide, "rows"):
            key = _fold(str(_get(row, "swimlane", "")))
            if _get(row, "kind") == "group":
                groups.setdefault(key, []).append((k, row))
                if _get(row, "counts") is True:
                    text = _squash(" ".join(str(s) for s in _list(row, "lines")))
                    counted.setdefault(key, []).append((k, "group", text))
            elif _get(row, "kind") == "entry":
                cells = [_squash("".join(str(s) for s in cell)) for cell in _list(row, "cells")]
                cells += [""] * (3 - len(cells))
                uid = "" if cells[0] == NO_ID else cells[0]
                logged.setdefault(key, []).append((k, uid, cells[1], cells[2]))
    for key, band in drawn.items():
        name = band.name
        want = asked.get(key, [])
        shown = Counter((uid, n) for _k, uid, n, _lines in boxed.get(key, []))
        listed = Counter((uid, n) for _k, uid, n, _text in logged.get(key, []))
        have, exp = shown + listed, Counter((uid, n) for uid, n, _text in want)
        for (uid, item), n in (exp - have).items():
            detail = f"{n} change-log entr{'y' if n == 1 else 'ies'} of {name!r} for the item"
            detail += f" {spelled.get(item, item)!r} (id {uid!r}) is in no box and on no"
            detail += " change-log slide"
            d.fault(0, "change_missing", name, detail)
        for uid, item in have - exp:
            kind = "change_twice" if exp[(uid, item)] else "change_unknown"
            detail = f"the entry of {name!r} for the item {spelled.get(item, item)!r} (id"
            detail += f" {uid!r}) is shown"
            detail += f" {have[(uid, item)]} time(s) (boxes {shown[(uid, item)]}, change-log"
            detail += f" slides {listed[(uid, item)]}); the change log has it {exp[(uid, item)]}"
            d.fault(0, kind, name, detail)
        texts: dict[tuple[str, str], list[str]] = {}
        for uid, item, text in want:
            texts.setdefault((uid, item), []).append(text)
        for k, uid, item, lines in boxed.get(key, []):
            own = _squash(" ".join(lines))
            options = [
                [_squash(f) for f in _FIGURE.findall(text_of)]
                for text_of in _plain(d, key, uid, item)
            ]
            if options and not any(all(fig in own for fig in figs) for figs in options):
                detail = f"the box's line(s) {lines!r} for {item!r} carry none of its changes'"
                d.fault(k, "change_misstated", name, f"{detail} day figures {options!r}")
        left = Counter((uid, item, text) for uid, item, text in want)
        for k, uid, item, text in logged.get(key, []):
            if left[(uid, item, text)] > 0:
                left[(uid, item, text)] -= 1
            elif (uid, item) in texts:
                detail = f"the change-log row for {item!r} (id {uid!r}) reads {text!r}; the"
                d.fault(
                    k, "change_misstated", name, f"{detail} change log has {texts[(uid, item)]!r}"
                )
        _pointers(d, key, name, pointers.get(key, []), logged.get(key, []), groups.get(key, []), on)
        if boxes_of.get(key):
            said = counted.get(key, [])
            if len(said) != 1:
                detail = f"the counts of {name!r} are stated {len(said)} time(s)"
                detail += f" ({[(k, w) for k, w, _t in said]}): once, in a box or on a group row"
                d.fault(0, "counts_not_once", name, detail)
            parts = [_squash(p) for p in d.expect.counts.get(name, ())]
            for k, where, text in said:
                lost = [p for p in parts if p not in text]
                if lost:
                    detail = f"the counts of {name!r} ({where}) do not carry {lost!r}"
                    d.fault(k, "counts_not_once", name, detail)
            carrying = [
                k for k, _i, text in boxes_of[key] if parts and all(p in text for p in parts)
            ]
            if len(carrying) > 1:
                detail = f"{len(carrying)} boxes of {name!r} carry its counts (slides {carrying})"
                d.fault(carrying[-1], "counts_not_once", name, detail)
    total = sum(more for found in pointers.values() for _k, _i, more, _m, _t in found)
    if d.logs and not total:
        detail = "the deck ends with change-log slide(s) and no box points at one"
        d.fault(d.logs[0][0], "pointer_wrong", "slides", detail)


def _plain(d: _Deck, key: str, uid: str, item: str) -> list[str]:
    """The change-log texts (as written, not squashed) of the entries ``(uid, item)`` of the
    swimlane ``key``."""
    return [
        text
        for lane, u, name, text in d.expect.changes or ()
        if _fold(lane) == key and _squash(u) == uid and _squash(name) == item
    ]


def _pointers(
    d: _Deck,
    key: str,
    name: str,
    pointers: Sequence[tuple[int, int, int, int, int]],
    logged: Sequence[tuple[int, str, str, str]],
    groups: Sequence[tuple[int, Any]],
    on: Mapping[str, list[int]],
) -> None:
    """A swimlane's pointers and its group on the change-log slides say the same thing."""
    total = sum(more for _k, _i, more, _m, _t in pointers)
    rows_on = sorted({k for k, *_rest in logged} | {k for k, _row in groups})
    if total != len(logged):
        detail = f"the boxes of {name!r} point at {total} more entr{'y' if total == 1 else 'ies'}"
        detail += f" and the change-log slides list {len(logged)} of its entries"
        d.fault(0, "pointer_wrong", name, detail)
    for k, i, more, m, m_to in pointers:
        if more and (not rows_on or (m, m_to) != (rows_on[0], rows_on[-1])):
            detail = f"the box of {name!r} points at slide {m}..{m_to}; its group is on slides"
            d.fault(k, "pointer_wrong", f"summary:{i}", f"{detail} {rows_on}")
    if not groups:
        if logged:
            detail = f"{len(logged)} entr{'y' if len(logged) == 1 else 'ies'} of {name!r} stand"
            d.fault(logged[0][0], "log_group", name, f"{detail} under no group row of its own")
        return
    span = sorted(set(on.get(key, [])))
    where = f"(slide {span[0]})" if len(span) == 1 else f"(slides {span[0]}\u2013{span[-1]})"
    for j, (k, row) in enumerate(groups):
        text = _flat(_list(row, "lines"))
        if j == 0:
            # HOW MANY more, and on which slides its bands are: the pointer's own claim ...
            want = f"{len(logged)} more than its box holds {where}"
            ok = _int(row, "more") == len(logged) and _hyphened(want) in _hyphened(text)
            # ... and WHOSE group it is, begun here: the group's
            flaws = []
            if _squash(name) not in _squash(text):
                flaws.append("it does not spell the swimlane's whole name")
            if _get(row, "continued") is not False or PART_MARK in text:
                flaws.append(f"it is the swimlane's FIRST group row and says {PART_MARK!r}")
            for flaw in flaws:
                detail = f"the group row of {name!r} reads {text!r} (continued"
                d.fault(k, "log_group", name, f"{detail} {_get(row, 'continued')!r}): {flaw}")
        else:
            want = f"{name} {PART_MARK}"
            ok = _get(row, "continued") is True and _squash(want) in _squash(text)
        if not ok:
            detail = f"group row {j + 1} of {name!r} reads {text!r} (continued"
            detail += f" {_get(row, 'continued')!r}, more {_get(row, 'more')!r}); it owes {want!r}"
            d.fault(k, "pointer_wrong" if j == 0 else "log_group", name, detail)


def _log_slide(d: _Deck, k: int, slide: Any) -> None:
    """One change-log slide: its header and marks on the page, and its table — every
    pre-wrapped line inside its cell, rows in their zone and clear of each other, every entry
    under a group row of its own swimlane, no group row last in its block."""
    w, h = _num(slide, "w") or 0.0, _num(slide, "h") or 0.0
    x0, x1 = _num(slide, "x0"), _num(slide, "x1")
    size, pitch, head_y = _num(slide, "size"), _num(slide, "pitch"), _num(slide, "head_y")
    if None in (x0, x1, size, pitch, head_y) or not w or not h:
        return  # ``field_missing`` already names what is not stated
    assert x0 is not None and x1 is not None and size is not None and pitch is not None
    assert head_y is not None
    if abs(x1 - (w - oracle.PAGE_RIGHT)) > EPS:
        detail = (
            f"x1 is {x1:.1f}: on a page {w:g} wide the content ends {w - oracle.PAGE_RIGHT:.1f}"
        )
        d.fault(k, "content_right", "x1", detail)
    title = str(_get(slide, "title", "") or "")
    if not title.startswith(LOG_TITLE):
        d.fault(k, "title_cut", "title", f"{title!r} does not begin {LOG_TITLE!r}")
    texts: list[tuple[str, str, tuple[float, float, float, float], float]] = []
    for role, pt_name, y_name, lines_name, text, faces in (
        ("title", "title_pt", "title_y", "title_lines", title, oracle.TITLE_SET),
        (
            "subtitle",
            "sub_pt",
            "sub_y",
            "subtitle_lines",
            str(_get(slide, "subtitle", "") or ""),
            oracle.SUB_SET,
        ),
    ):
        pt, y = _num(slide, pt_name) or 0.0, _num(slide, y_name) or 0.0
        lines = [str(s) for s in _list(slide, lines_name)] or ([text] if text else [])
        if not oracle.segmentation(text, lines)[0]:
            d.fault(k, "title_cut", role, f"the lines {lines!r} are not {text!r}")
        for j, line in enumerate(lines):
            wide = max(om.text_width(line, pt * f, face) for face, f in faces)
            base = y + j * oracle.LINE_PITCH * pt
            texts.append((role, line, (x0, base - 0.8 * pt, x0 + wide, base + 0.2 * pt), pt))
    for _kind, line, box, pt in _mark_boxes(slide):
        texts.append(("deck-mark", line, box, pt))  # the role a list slide's mark has
    # ── the table ──
    blocks: dict[int, list[Any]] = {}
    for column in _list(slide, "columns"):
        block = _int(column, "block")
        blocks.setdefault(-1 if block is None else block, []).append(column)
    spans: dict[int, tuple[float, float]] = {}
    for block, columns in blocks.items():
        said = [_get(c, "key") for c in columns]
        if said != ["uid", "item", "change"] or any(
            _num(c, "x0") is None or _num(c, "x1") is None for c in columns
        ):
            detail = f"block {block} has the columns {said!r}: uid, item, change — each with x0, x1"
            d.fault(k, "field_missing", "columns", detail)
            continue
        spans[block] = (_num(columns[0], "x0") or 0.0, _num(columns[-1], "x1") or 0.0)
        for column in columns:
            cx0, cx1 = _num(column, "x0") or 0.0, _num(column, "x1") or 0.0
            label = str(_get(column, "label", "") or "")
            box = _ink(label, cx0, head_y, size, LOG_BOLD_FACES)
            texts.append(("log-head", label, box, size))
            if box[2] > cx1 + EPS:
                detail = f"the head {label!r} ends x {box[2]:.1f}; its cell {cx0:.1f}..{cx1:.1f}"
                d.fault(k, "log_cell", f"columns[{block}:{_get(column, 'key')}]", detail)
    if pitch < LOG_PITCH - 1e-6:
        detail = f"the table's lines are {pitch:g} em apart: at least {LOG_PITCH:g}"
        d.fault(k, "log_rows", "pitch", detail)
    step, top, foot = pitch * size, head_y + oracle.DESCENT * size, h - oracle.LEGEND_FLOOR
    last: dict[int, tuple[float, str, str]] = {}  # per block: where its last row ends, its kind
    group_of: dict[int, str] = {}
    colours = {b.key: _get(b.lane, "color") for b in d.bands}
    ranks: list[int] = []
    for i, row in enumerate(_list(slide, "rows")):
        where = f"rows[{i}]"
        kind, block, y = _get(row, "kind"), _int(row, "block"), _num(row, "y")
        swimlane = str(_get(row, "swimlane", "") or "")
        if kind not in ("group", "entry") or block not in spans or y is None or not swimlane:
            detail = f"kind {kind!r}, block {block!r}, y {y!r}, swimlane {swimlane!r}: a row states"
            d.fault(k, "field_missing", where, f"{detail} each (a block of `columns`)")
            continue
        key = _fold(swimlane)
        if key in colours and _get(row, "color") != colours[key]:
            detail = f"the row of {swimlane!r} is colour {_get(row, 'color')!r}; its band is"
            d.fault(k, "lane_identity", where, f"{detail} {colours[key]!r}")
        if key in d.order:
            ranks.append(d.order[key])
        cells: list[tuple[str, list[str], float, float, Sequence[str]]] = []
        if kind == "group":
            bx0, bx1 = spans[block]
            cells.append(("group", [str(s) for s in _list(row, "lines")], bx0, bx1, LOG_BOLD_FACES))
            group_of[block] = key
        else:
            said = _list(row, "cells")
            if len(said) != 3:
                d.fault(k, "field_missing", f"{where}.cells", "an entry has three cells")
                continue
            for column, cell in zip(blocks[block], said, strict=True):
                cx0, cx1 = _num(column, "x0") or 0.0, _num(column, "x1") or 0.0
                name, lines = str(_get(column, "key")), [str(s) for s in cell]
                cells.append((name, lines, cx0, cx1, LOG_FACES))
                if not "".join(lines).strip():
                    detail = f"the {name} cell is empty: a text that is missing is shown as"
                    detail += f" {NO_ID!r}, never left out"
                    d.fault(k, "log_cell", f"{where}.{name}", detail)
            if group_of.get(block) != key:
                detail = f"the entry of {swimlane!r} stands under no group row of its own in"
                d.fault(k, "log_group", where, f"{detail} block {block}")
        tall = max((len(lines) for _n, lines, *_r in cells), default=0)
        if tall == 0:
            d.fault(k, "field_missing", where, "the row paints no line")
            continue
        ink0, ink1 = y - oracle.ASCENT * size, y + (tall - 1) * step + oracle.DESCENT * size
        if block in last and ink0 < last[block][0] - EPS:
            detail = (
                f"the row's ink begins y {ink0:.1f}; the row above it ends {last[block][0]:.1f}"
            )
            d.fault(k, "log_rows", where, detail)
        if ink0 < top - EPS or ink1 > foot + EPS:
            detail = f"the row's ink spans y {ink0:.1f}..{ink1:.1f}; the table's zone is"
            d.fault(k, "log_rows", where, f"{detail} {top:.1f}..{foot:.1f}")
        last[block] = (ink1, str(kind), where)
        for name, lines, cx0, cx1, faces in cells:
            for j, line in enumerate(lines):
                box = _ink(line, cx0, y + j * step, size, faces)
                texts.append((f"log-{name}", line, box, size))
                if box[2] > cx1 + EPS:
                    detail = f"{line!r} ends x {box[2]:.1f}; its cell is {cx0:.1f}..{cx1:.1f}"
                    d.fault(k, "log_cell", f"{where}.{name}", detail)
    for block, (_end, kind, where) in last.items():
        if kind == "group":
            d.fault(k, "log_group", where, f"a group row is the last row of block {block}")
    if ranks != sorted(ranks):
        detail = f"the groups stand in the swimlane order {ranks}: the list's own order"
        d.fault(k, "log_group", "rows", detail)
    # ── every text: on the page, at the floor, clear of every other ──
    for role, line, box, pt in texts:
        shown = f"{line!r} x {box[0]:.1f}..{box[2]:.1f} y {box[1]:.1f}..{box[3]:.1f}"
        if box[0] < -EPS or box[1] < -EPS or box[2] > w + EPS or box[3] > h + EPS:
            d.fault(k, "off_slide", role, shown)
        if pt < oracle.FLOOR_PT - 1e-6:
            detail = f"{shown} is set at {pt:g} pt, under the {oracle.FLOOR_PT:g}-pt floor"
            d.fault(k, "text_under_floor", role, detail)
    for i, (role, line, a, _pt) in enumerate(texts):
        for other, line2, c, _pt2 in texts[i + 1 :]:
            if oracle._hit(a, c):
                d.fault(k, "text_on_text", role, f"{line!r} | {other} {line2!r}")


def _pitch(d: _Deck) -> None:
    """The floor is a PAIR: rows at least 1.5 x the label size apart — as stated, and as drawn."""
    for k, slide in d.lists:
        label, row_h = _num(slide, "label_pt"), _num(slide, "row_h")
        if label is None:
            continue
        least = PITCH_F * label
        if row_h is None or row_h < least - EPS:
            detail = f"row_h is {row_h!r}: at {label:g} pt the rows are at least {least:g} apart"
            d.fault(k, "rows_too_close", "row_h", detail)
        rows: dict[int, set[float]] = {}
        for item in _list(slide, "items"):
            y, pos = _num(item, "y"), _int(item, "lane")
            if y is not None and pos is not None:
                rows.setdefault(pos, set()).add(round(y, 3))
        for pos, ys in rows.items():
            for a, b in pairwise(sorted(ys)):
                if EPS < b - a < least - EPS:
                    detail = f"two rows of band {pos} are {b - a:.2f} pt apart (y {a:.1f} and"
                    detail += f" {b:.1f}): at {label:g} pt the rows are at least {least:g} apart"
                    d.fault(k, "rows_too_close", f"lanes[{pos}]", detail)
                    break


def _rows_of(slide: Any, band: _Band) -> float:
    """How many rows a band holds AS DRAWN: its height less its pads, in row pitches."""
    row_h = _num(slide, "row_h") or 0.0
    return max(0.0, band.y1 - band.y0 - 2 * LANE_PAD) / row_h if row_h > 0 else math.inf


def _name_block(band: _Band) -> float:
    """The least height a band is for its NAME as painted: its lines at their pitch, and a
    point. (At the least pitch the name may be set smaller: counting it as painted can only
    make a slide look fuller than it is — the safe side of a rule that names waste.)"""
    lines, pt = len(_list(band.lane, "lines")), _num(band.lane, "name_pt") or 0.0
    return lines * oracle.LINE_PITCH * pt + 1.0


def _least(slide: Any, band: _Band, least: float, rows: float | None = None) -> float:
    """The least height of a band: its rows (``rows``, or all it holds) at the least pitch and
    its pads — never less than its name needs."""
    rows = _rows_of(slide, band) if rows is None else rows
    return max(rows * least + 2 * LANE_PAD, _name_block(band))


def _first_group(slide: Any, band: _Band, least: float, label: float) -> tuple[float, list[Any]]:
    """The first ROW GROUP of a band — its first shape row and the rows of the labels that
    stand under those shapes — as ``(rows at the least pitch, the items of that row)``."""
    row_h = _num(slide, "row_h") or 0.0
    top = [
        item
        for item in _list(slide, "items")
        if _int(item, "lane") == band.pos
        and row_h > 0
        and round(((_num(item, "y") or 0.0) - band.y0 - LANE_PAD - row_h / 2) / row_h) == 0
    ]
    rows = 1.0
    for item in top:
        lines = len(_list(item, "lines"))
        if lines:
            under = 1 + math.ceil((lines - 1) * oracle.LINE_PITCH * label / least - 1e-9)
            rows = max(rows, 1.0 + under)
    return rows, top


def _tight(d: _Deck) -> None:
    """The count from geometry alone (the contract's "plan's arithmetic"): at the least pitch
    ``1.5 x L`` the bands of slide k leave ``room``; the unit that begins slide k+1 — a whole
    swimlane, or the next row group of a split one — needs ``need``, and brings at most
    ``bring`` of legend rows and key lines with it. Slide k is NAMED when ``need + bring`` and
    one further row fit ``room``: the oracle sees the rows as drawn and the planner fits them
    at the least pitch, so the rule is judged to one row and never nearer. Which unit it is, is
    read from the swimlanes themselves (the same swimlane on both sides of a break), not from
    ``lanes[].part`` / ``.more``: a deck is judged tight before its bands say which part they
    are."""
    label = _num(d.deck, "label_pt")
    if label is None or label <= 0:
        return
    least = PITCH_F * label
    per_slide = [[b for b in d.bands if b.slide == k] for k, _slide in d.lists]
    for at, ((k, slide), (k2, nxt)) in enumerate(pairwise(d.lists)):
        bands, after = per_slide[at], per_slide[at + 1]
        beyond = per_slide[at + 2] if at + 2 < len(per_slide) else []
        y0, y1 = _num(slide, "lanes_y0"), _num(slide, "lanes_y1")
        if not bands or not after or y0 is None or y1 is None:
            continue
        used = sum(_least(slide, b, least) for b in bands)
        room = (y1 - y0) - used - (len(bands) - 1) * LANE_GAP
        unit = after[0]
        # WHICH unit, by the swimlanes' identity — never by what a band says of itself (the
        # count is the planner's; ``part`` and ``more`` come later, with the marks): a LATER
        # part continues the last band of slide k; a FIRST part is alone on its slide and its
        # swimlane goes on at the top of the slide after
        later = unit.key == bands[-1].key
        first = len(after) == 1 and bool(beyond) and beyond[0].key == unit.key
        items = [it for it in _list(nxt, "items") if _int(it, "lane") == unit.pos]
        if not later and not first:
            what = f"the whole swimlane {unit.name!r}"
            need = _least(nxt, unit, least) + LANE_GAP
        else:
            rows, items = _first_group(nxt, unit, least, label)
            what = f"the next row group of {unit.name!r} ({rows:g} row(s))"
            # a later part's rows join the band before it; a FIRST part is a new band there
            need = rows * least if later else _least(nxt, unit, least, rows) + LANE_GAP
        bring = _brings(slide, nxt, unit, items, new_band=not later)
        if bring is None:
            continue  # a link would newly cross the break: its key cannot be sized from here
        if need + bring + least <= room + EPS:
            detail = f"at {least:g} pt a row the bands of slide {k} leave {room:.1f} pt;"
            detail += f" {what}, which begins slide {k2}, needs {need:.1f} (+ {bring:.1f} of"
            detail += " legend) and a further row fits"
            d.fault(k, "count_not_tight", f"slide {k2}", detail)


def _brings(
    slide: Any, nxt: Any, unit: _Band, items: Sequence[Any], *, new_band: bool
) -> float | None:
    """The most legend height the unit could add to the slide before it: the legend entries
    of its own slide that the slide before lacks (its chip when it is a new band; any symbol),
    a row each line, and the key lines of the stubs at its items. ``None``: a whole link of
    its slide has ONE end among its items — moved, it would cross, with a key nobody drew."""
    have = {(str(_get(e, "kind")), str(_get(e, "label"))) for e in _list(slide, "legend")}
    pt = _num(slide, "legend_pt") or 0.0
    rows = 0
    for entry in _list(nxt, "legend"):
        kind, text = str(_get(entry, "kind")), str(_get(entry, "label"))
        if (kind, text) in have or (kind == "lane" and not (new_band and text == unit.name)):
            continue
        rows += max(1, len(_list(entry, "lines")))
    bring = rows * (pt + oracle.LEGEND_ROW_GAP)
    moved = {str(_get(it, "key", "") or "") for it in items} - {""}
    sizes = {_int(key, "number"): key for key in _list(nxt, "link_key")}
    for link in _list(nxt, "links"):
        kind = str(_get(link, "kind", ""))
        pred, succ = str(_get(link, "pred", "")), str(_get(link, "succ", ""))
        if kind in ("stub-out", "stub-in"):
            tag = str(_get(link, "tag", "") or "")
            if (pred if kind == "stub-out" else succ) in moved and tag.isdigit():
                key = sizes.get(int(tag))
                lines, size = len(_list(key, "lines")), _num(key, "size") or 0.0
                bring += max(1, lines) * oracle.LINE_PITCH * size
        elif (pred in moved) != (succ in moved):
            return None
    return bring


def judge(deck: Any, expect: DeckExpect) -> list[DeckFault]:
    """Every fault of a deck that its GEOMETRY shows — ``[]`` is the pass. (The count's
    minimum over the ladder needs the planner: :func:`minimal_faults`. The marking needs a
    painter: :func:`marking_faults`.)"""
    d = _Deck(deck, expect)
    _fields(d)
    if not d.slides:
        return d.out
    _order(d)
    _slides(d)
    _one_of_each(d)
    _rows(d)
    _lanes(d)
    _marks(d)
    _links(d)
    _changes(d)
    _pitch(d)
    _tight(d)
    return d.out


def kinds(found: Iterable[DeckFault]) -> set[str]:
    return {f.kind for f in found}


def by_kind(found: Iterable[DeckFault]) -> dict[str, int]:
    """``{kind: count}``, most frequent first."""
    return dict(Counter(f.kind for f in found).most_common())


# ── the count, over the ladder ────────────────────────────────────────────────────────────────


def _list_slides(deck: Any) -> list[Any]:
    return [s for s in _list(deck, "slides") if _get(s, "kind") == "list"]


def _drawn(deck: Any) -> list[list[tuple[Any, Any, list[str]]]]:
    """What a deck draws where: per list slide, per band, its swimlane's index, its part and
    its items' names — what two decks agree on when they are the same plan."""
    out = []
    for slide in _list_slides(deck):
        bands = _list(slide, "lanes")
        names: list[list[str]] = [[] for _ in bands]
        for item in _list(slide, "items"):
            pos = _int(item, "lane")
            if pos is not None and 0 <= pos < len(bands):
                names[pos].append(str(_get(item, "name", "")))
        out.append(
            [
                (_get(b, "index"), _get(b, "part"), sorted(n))
                for b, n in zip(bands, names, strict=True)
            ]
        )
    return out


def minimal_faults(
    deck: Any,
    expect: DeckExpect,
    plan: Callable[[float, float], Any],
    *,
    ladder: Sequence[float] = LADDER,
    columns: Sequence[float] = COLUMNS,
) -> list[DeckFault]:
    """The deck's count is MINIMAL over the ladder, its label the LARGEST that reaches it and
    its name column the NARROWEST that reaches both (D2) — ``[]`` is the pass.

    ``plan(label_pt, column)`` returns the deck the planner draws PINNED to that one label
    size and that one name column (the Field contract's hook). Nothing the planner says about
    its own search is read: every pinned deck is JUDGED (:func:`judge`), and only one with no
    fault is a plan — so a planner cannot reach a smaller count by drawing rows off the slide,
    under the floor or closer than the pitch. A pinned deck whose only fault is a word broken
    needlessly is not a plan either: that column breaks a word (D2 searches the columns that
    break none). The count is of LIST slides.

    What keeps the rule from passing on nothing: the pin must be KEPT (``pin_not_kept`` — a
    pinned deck of several slides is at the pinned size and column; the deck's own pin draws
    the deck again), and the planner pinned at the floor and the widest column must draw a
    deck with no fault (``floor_plan_faulty``). A one-slide deck has nothing to be fewer than
    (its label is the fill's, not the ladder's): ``[]``."""
    out: list[DeckFault] = []
    n = len(_list_slides(deck))
    if n <= 1:
        return out
    size, column = _num(deck, "label_pt") or 0.0, _num(deck, "lane_col_x1") or 0.0
    if not any(abs(size - s) <= EPS for s in ladder):
        detail = f"the deck's label is {size:g} pt, which is no size of the ladder {list(ladder)}"
        out.append(DeckFault(0, "label_not_largest", "label_pt", detail))
    if not any(abs(column - c) <= EPS for c in columns):
        detail = f"the deck's name column ends {column:g}, which is no candidate {list(columns)}"
        out.append(DeckFault(0, "column_not_narrowest", "lane_col_x1", detail))
    plans: dict[tuple[float, float], int] = {}
    for s in ladder:
        for c in columns:
            pinned = plan(s, c)
            lists = _list_slides(pinned)
            where = f"pin({s:g}, {c:g})"
            kept = all(_same(_num(sl, "lane_col_x1"), c) for sl in lists)
            if len(lists) > 1:
                kept = kept and all(_same(_num(sl, "label_pt"), s) for sl in lists)
            if not lists or not kept:
                said = sorted({(_get(sl, "label_pt"), _get(sl, "lane_col_x1")) for sl in lists})
                detail = f"the pinned deck has {len(lists)} list slide(s) at (label, column) {said}"
                out.append(DeckFault(0, "pin_not_kept", where, detail))
                continue
            found = judge(pinned, expect)
            if abs(s - size) <= EPS and abs(c - column) <= EPS and _drawn(pinned) != _drawn(deck):
                detail = f"pinned to the deck's own label and column the planner draws {len(lists)}"
                detail += f" list slide(s) of other rows than the deck's {n}"
                out.append(DeckFault(0, "pin_not_kept", where, detail))
            if abs(s - ladder[0]) <= EPS and abs(c - columns[-1]) <= EPS and found:
                detail = "pinned at the floor and the widest column the planner draws"
                detail += f" {by_kind(found)} (first: {found[0]})"
                out.append(DeckFault(0, "floor_plan_faulty", where, detail))
            if not found:
                plans[(s, c)] = len(lists)
    fewer = sorted((count, s, c) for (s, c), count in plans.items() if count < n)
    if fewer:
        count, s, c = fewer[0]
        detail = f"the deck has {n} list slides; pinned at {s:g} pt and column {c:g} the planner"
        detail += f" draws {count} with no fault ({len(fewer)} such pin(s))"
        out.append(DeckFault(0, "count_not_minimal", "slides", detail))
    larger = sorted((s, c) for (s, c), count in plans.items() if count <= n and s > size + EPS)
    if larger:
        s, c = larger[-1]
        detail = f"the deck's label is {size:g} pt; pinned at {s:g} pt (column {c:g}) the planner"
        detail += f" also draws {plans[(s, c)]} list slide(s) with no fault"
        out.append(DeckFault(0, "label_not_largest", "label_pt", detail))
    narrower = sorted(
        c
        for (s, c), count in plans.items()
        if count <= n and abs(s - size) <= EPS and c < column - EPS
    )
    if narrower:
        detail = (
            f"the deck's name column ends {column:g}; at {size:g} pt the column {narrower[0]:g}"
        )
        detail += " also reaches its count with no fault and no broken word"
        out.append(DeckFault(0, "column_not_narrowest", "lane_col_x1", detail))
    return out


def sweep_sample(decks: Sequence[Any]) -> list[Any]:
    """Which decks the minimal-count sweep runs on. ``decks`` are the cases that PAGINATE, in
    population order: all of them when the environment says ``LODESTAR_DECK_SWEEP=full``;
    by default :data:`SWEEP_SAMPLE` of them, evenly spaced, the first and the last included."""
    decks = list(decks)
    if os.environ.get(SWEEP_ENV, "").strip().casefold() == "full" or len(decks) <= SWEEP_SAMPLE:
        return decks
    last = len(decks) - 1
    picks = sorted({round(i * last / (SWEEP_SAMPLE - 1)) for i in range(SWEEP_SAMPLE)})
    return [decks[i] for i in picks]


# ── the marking, on a painter's pages ─────────────────────────────────────────────────────────


def marking_faults(
    pages: Sequence[Sequence[Box]],
    *,
    slides: int,
    page: str,
    marking: str,
    source: str = "",
) -> list[DeckFault]:
    """The marking on every slide and page (Law 1): an export of a deck of ``slides`` slides
    has that many pages, and on EACH the ``marking`` asked for stands at the top and at the
    foot (and the ``source`` line is on it). ``pages`` are each page's furniture as a painter's
    proof read it; ``page`` names the page size."""
    out: list[DeckFault] = []
    if not marking:
        raise ValueError("the marking that was asked for is not stated: nothing to hold a page to")
    _w, h = oracle.PAGES[page]
    if len(pages) != slides:
        detail = f"the export has {len(pages)} page(s) for {slides} slide(s): a slide with no"
        out.append(DeckFault(0, "marking_missing", "pages", f"{detail} page carries no marking"))
    for k, boxes in enumerate(pages, start=1):
        for f in oracle.marking_faults(h, list(boxes), marking=marking, source=source):
            out.append(DeckFault(k, f.kind, f.where, f.detail))
    return out
