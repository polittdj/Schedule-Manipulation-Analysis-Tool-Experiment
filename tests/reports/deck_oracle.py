"""The DECK oracle for the One-Pager pages (LODESTAR 2.5.0, stage P: PLAN-R 1.2) — tests only.

The operator's rulings 23 and 25-28 (CONTRACT): NO task is ever left off for space, a label never
loses a field, as many slides as the tasks need — and only if it has to; the text stops shrinking
at a 5.0-pt label. ``page_space_oracle`` judges ONE slide; this module judges the DECK those slides
make. It is written the same way: by someone who does not write the layout, BEFORE it, from the
plan (planP's P-PLAN (d) d.1-d.17 as PLAN-R 1.2 amends them, and plan10's (d) ``slide_small``,
``slide_pair``, ``slide_minimal``) and from what a correct deck must be. It imports the page oracle
and reads a handful of the layout's CONSTANTS by name, at call time (``LANE_PAD``, ``LANE_GAP``,
``LANES_Y0``, ``CAPTION_ZONE``, ``LANE_COLORS``, ``FLOORS``, ``DECK_FLOOR``, ``CONTINUED``,
``ON_SLIDE_REASON``) — never a layout FUNCTION (the one exception, ``deck_notes``, is a reader of
the deck's own notes, looked up by name and not judged when absent).

WHAT IT READS. A deck as ``deck_json`` gives it — a dict (or its JSON text) with ``pages`` (each a
``layout_json`` / ``compare_layout_json`` dict), ``size`` ``(row pitch floor, label)``,
``continued`` and ``more`` (per page, the positions of the swimlanes continued FROM / ONTO another
page) and, when ``deck_population.build_deck`` made the dict, :data:`OBJECT_NOTES` (what
``deck_notes`` read on the ``Deck`` object before it was turned into a dict, for d.17) — or the
``Deck`` object itself (both read through :func:`_get`); and a :class:`DeckExpect`
typed from the CASE (the rows a population module wrote, the session's own record of the links,
the OLD seam's one-page answer) — never from the deck's read-back.

THE RULES (:data:`KINDS`, one function each, ``_d01_page_fault`` … ``_d20_slide_minimal``):
``page_fault`` (every page by the page oracle, each continued part's swimlane written as the page
draws it), ``left_off_on_deck``, ``task_twice``, ``task_missing``, ``task_unknown``,
``timescale_differs``, ``size_differs``, ``page_mark``, ``continued_mark``, ``split_order``,
``lane_order``, ``room_left``, ``one_page_not_tried``, ``legend_not_page``, ``field_not_shown``
(LAW 1 — the lead's model checks this), ``link_wrong``, ``headline_count`` (NUMBERS — the lead's
model checks this), ``deck_words``, ``slide_small``, ``slide_pair``, ``slide_minimal``.

ADVISORY (:data:`ADVISORY_KINDS`): ``room_left`` and ``slide_minimal`` are counted and reported on
the population, never failed there, until the paginating stage (Pa) shows they hold; ``judge(...,
strict=True)`` fails them too (the hand-built twins use it). ``room_left`` is a NECESSARY test of
"fewest slides", not a sufficient one (a gutter chosen per page and first-fit rows move a lane's
rows); ``slide_minimal``'s part (a) is the layout's OWN one-page trial, so it is NOT independent.
"""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

from reports import page_space_oracle as oracle
from reports.page_space_oracle import EPS, Expect, _fold
from schedule_forensics.reports import onepager as layout_engine

KINDS: tuple[str, ...] = (
    "page_fault",  # d.1  a page fails the page-space oracle
    "left_off_on_deck",  # d.2  a page leaves rows off, or says so, or gives up its chips
    "task_twice",  # d.3  an item drawn on more than one page (or more often than the case has it)
    "task_missing",  # d.4  an expected item drawn on no page
    "task_unknown",  # d.4  a drawn item the case does not have
    "timescale_differs",  # d.5  t0 / t1 / months / years / data-date x differ between pages
    "size_differs",  # d.6  a page's label is not the deck's one size
    "page_mark",  # d.7  "slide k of K" missing, wrong, or present on a one-page deck
    "continued_mark",  # d.8  a later part unmarked, a first part marked, continued/more wrong
    "split_order",  # d.9  a split swimlane's parts are not consecutive runs of its date order
    "lane_order",  # d.10 swimlanes out of deck order, a part not on consecutive pages
    "room_left",  # d.11 (ADVISORY) a page ends with room for the next unit at the floor pitch
    "one_page_not_tried",  # d.12 K = 1 where one page fits, K >= 2 where it does not
    "legend_not_page",  # d.13 a page's legend is not that page's: chips, colours, entries
    "field_not_shown",  # d.14 a selected field missing from its task's own label; a sentinel shown
    "link_wrong",  # d.15 a link drawn where it may not be, or not drawn / not named where it must
    "headline_count",  # d.16 the headline's or a subtitle's counts are not the deck's
    "deck_words",  # d.17 a one-slide sentence on the deck path; a note twice in deck_notes
    "slide_small",  # ruling 28: a page under the 5.0-pt label / 7.0-pt row floor
    "slide_pair",  # Compare: a matched row's ghost and current shape on different pages
    "slide_minimal",  # (ADVISORY) a slide the deck did not need
)
ADVISORY_KINDS: tuple[str, ...] = ("room_left", "slide_minimal")

#: The words of a page's subtitle mark, and the plan's defaults for the names the deck seam will
#: carry (read by name at call time; these are only used while the seam does not exist).
CONTINUED_DEFAULT = " (continued)"
ON_SLIDE_DEFAULT = "is on slide {m}"
DECK_FLOOR_DEFAULT = (7.0, 5.0)
_MARK = re.compile(r" · slide (\d+) of (\d+)")
#: d.17 — sentences that are false on the deck path (a note PREFIX for the two density ones, so
#: an item's own name inside a note never trips them).
DECK_WORDS: tuple[str, ...] = ("to fit one slide", "two one-pagers", "left off")
DENSITY_PREFIXES: tuple[str, ...] = ("Dense ", "Extremely dense ")
#: plan10's measured shape for ``slide_minimal`` (b): ``p_cap.py`` — 54 rows all overlapping in 6
#: lanes fit ONE slide at (7.0, 5.0); with long lane names the bound is false (``bound54.py``).
MEASURED_ROWS, MEASURED_LANES = 54, 6
_MEASURED_LANE = re.compile(r"Swimlane \d+")
_MEASURED_TASK = re.compile(r"Task \d{3}")
#: d.17 — the key under which ``deck_population.build_deck`` hands over, in the dict deck, what
#: ``deck_notes`` read on the ``Deck`` object (``deck_notes`` reads a Deck, never its dict).
OBJECT_NOTES = "_deck_notes_read_on_the_deck_object"

#: An item of the case: ``(swimlane, name, start ISO, finish ISO, role)`` — ``role`` is ``"row"``
#: (a Timeline row, or a Compare row new in the current list), ``"matched"`` (a Compare row in both
#: lists), ``"removed"`` (a Compare row only in the prior list) or ``"risk"``.
CaseItem = tuple[str, str, str, str, str]


@dataclass(frozen=True)
class DeckFault:
    """One fault of a deck: ``where`` names the page (``page k``, from 1) or ``deck``."""

    kind: str
    where: str
    detail: str

    def __str__(self) -> str:
        return f"{self.kind} [{self.where}] {self.detail}"


@dataclass(frozen=True)
class DeckExpect:
    """What the CASE asks of its deck — every field typed from the case's own rows, the session's
    record of its links and the OLD seam's answer, never from the deck.

    ``items`` every row and risk the deck must draw (:data:`CaseItem`), in the list's own order;
    ``lanes`` the swimlanes as the list spells them, first seen (rows, then risk-only swimlanes);
    ``title`` the title asked for; ``extras`` per ``(swimlane, name)`` the SELECTED fields with a
    value as ``(label, value)`` in selection order; ``unselected`` the sentinels put in fields NOT
    selected (no page may show them); ``links`` the operator's links as ``(pred key, succ key,
    type)``; ``old_left_off`` / ``old_layout_json`` / ``old_label_pt`` the OLD seam's one-page
    layout of the same case (d.12); ``at_the_floor`` whether the case is one of the five lists
    drawn at 4.6 pt today that fit one page at 5.0 (d.12 (b)); ``headline`` the page's headline
    sentence (d.16 is judged only when given); ``trial`` "do these item keys, in deck order, fit
    ONE page at the deck's size" — the layout's own trial (``slide_minimal`` (a), not independent;
    ``None``: not judged)."""

    items: tuple[CaseItem, ...]
    lanes: tuple[str, ...]
    title: str
    extras: tuple[tuple[tuple[str, str], tuple[tuple[str, str], ...]], ...]
    unselected: tuple[str, ...]
    links: tuple[tuple[str, str, str], ...]
    old_left_off: tuple[str, ...]
    old_layout_json: Mapping[str, Any] | None
    old_label_pt: float
    at_the_floor: bool
    headline: str | None = None
    trial: Callable[[Sequence[str]], bool] | None = None


# ── reading ───────────────────────────────────────────────────────────────────────────────────


def _get(obj: Any, name: str, default: Any = None) -> Any:
    if isinstance(obj, Mapping):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _list(obj: Any, name: str) -> list[Any]:
    value = _get(obj, name)
    return list(value) if isinstance(value, (list, tuple)) else []


def _plain(obj: Any) -> Any:
    """A page as plain JSON values (a dataclass through the layout's own ``asdict`` shape)."""
    if isinstance(obj, Mapping):
        return json.loads(json.dumps(obj))
    from dataclasses import asdict, is_dataclass

    if is_dataclass(obj) and not isinstance(obj, type):
        return json.loads(json.dumps(asdict(obj)))
    return obj


def _const(name: str, default: Any) -> Any:
    """A layout constant, read by NAME at call time (a test may patch it)."""
    return getattr(layout_engine, name, default)


def _deck_floor() -> tuple[float, float]:
    floor = _const("DECK_FLOOR", None)
    if floor is None:
        return DECK_FLOOR_DEFAULT
    return float(floor[0]), float(floor[1])


def _strings(obj: Any) -> Iterable[str]:
    """Every string a page holds, anywhere in it."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, Mapping):
        for value in obj.values():
            yield from _strings(value)
    elif isinstance(obj, (list, tuple)):
        for value in obj:
            yield from _strings(value)


def _squeeze(text: str) -> str:
    return " ".join(text.split())


class _Deck:
    """A deck being judged: its pages, each page's swimlanes by identity, and the faults so far."""

    def __init__(self, deck: Any, expect: DeckExpect) -> None:
        if isinstance(deck, (str, bytes)):
            deck = json.loads(deck)
        self.deck, self.expect = deck, expect
        self.pages: list[Any] = [_plain(p) for p in _list(deck, "pages")]
        self.k = len(self.pages)
        raw_size = _get(deck, "size") or (0.0, 0.0)
        self.size = (float(raw_size[0]), float(raw_size[1]))
        self.continued = [set(c) for c in (_list(deck, "continued") or [()] * self.k)]
        self.more = [set(c) for c in (_list(deck, "more") or [()] * self.k)]
        while len(self.continued) < self.k:
            self.continued.append(set())
        while len(self.more) < self.k:
            self.more.append(set())
        self.mark = str(_const("CONTINUED", CONTINUED_DEFAULT))
        self.out: list[DeckFault] = []
        #: per page, per lane position: (drawn name, bare name, identity) — bare by deck.continued
        self.lanes: list[list[tuple[str, str, str]]] = []
        for k, page in enumerate(self.pages):
            row = []
            for pos, lane in enumerate(_list(page, "lanes")):
                name = str(_get(lane, "name", ""))
                bare = name
                if pos in self.continued[k] and name.endswith(self.mark):
                    bare = name[: -len(self.mark)]
                row.append((name, bare, _fold(bare)))
            self.lanes.append(row)
        #: the deck order of the case's swimlanes, by identity
        self.order: dict[str, int] = {}
        for lane in expect.lanes:
            self.order.setdefault(_fold(lane), len(self.order))
        for lane, *_rest in expect.items:
            self.order.setdefault(_fold(lane), len(self.order))
        #: every drawn item: (page, item, identity (lane identity, name))
        self.drawn: list[tuple[int, Any, tuple[str, str]]] = []
        for k, page in enumerate(self.pages):
            for item in _list(page, "items"):
                pos = _get(item, "lane")
                ident = ""
                if isinstance(pos, int) and 0 <= pos < len(self.lanes[k]):
                    ident = self.lanes[k][pos][2]
                self.drawn.append((k, item, (ident, str(_get(item, "name", "")))))

    def fault(self, kind: str, where: str, detail: str) -> None:
        self.out.append(DeckFault(kind, where, detail))

    def spellings(self, ident: str) -> list[str]:
        """The case's spellings of a swimlane identity (the operator's, first seen first)."""
        out = [lane for lane in self.expect.lanes if _fold(lane) == ident]
        out += [lane for lane, *_r in self.expect.items if _fold(lane) == ident and lane not in out]
        return out


def _where(k: int) -> str:
    return f"page {k + 1}"


def _item_text(item: Any) -> str:
    """An item's OWN label as a reader sees it: its lines when it has rows of its own."""
    lines = [str(s) for s in _list(item, "lines")]
    return _squeeze(" ".join(lines) if lines else str(_get(item, "label", "")))


# ── the rules ─────────────────────────────────────────────────────────────────────────────────


def _d01_page_fault(d: _Deck) -> None:
    """d.1 — every page by the page oracle, its Expect THE PAGE'S: each continued part's swimlane
    written as the page draws it (``"<name> (continued)"``) in ``Expect.lanes`` and in every one of
    its items' lanes (with the bare name the oracle would call those items missing)."""
    spelled: dict[tuple[str, str], str] = {}
    for lane, name, *_rest in d.expect.items:
        spelled.setdefault((_fold(lane), name), lane)
    for k, page in enumerate(d.pages):
        lanes: list[str] = []
        for pos, (_name, bare, ident) in enumerate(d.lanes[k]):
            mark = d.mark if pos in d.continued[k] else ""
            lanes += [spelling + mark for spelling in d.spellings(ident) or [bare]]
        items: list[tuple[str, str]] = []
        for kk, item, ident in d.drawn:
            lane = spelled.get(ident)
            if kk != k or lane is None:
                continue
            pos = _get(item, "lane")
            items.append((lane + (d.mark if pos in d.continued[k] else ""), ident[1]))
        ask = Expect(tuple(lanes), tuple(items), d.expect.title)
        for f in oracle.faults(page, expect=ask):
            d.fault("page_fault", _where(k), str(f))


def _d02_left_off_on_deck(d: _Deck) -> None:
    """d.2 — no exception: the chips never yield on the deck path, nothing is left off, and no
    page's notes, subtitle or legend note say so."""
    for k, page in enumerate(d.pages):
        if _list(page, "left_off"):
            d.fault("left_off_on_deck", _where(k), f"{len(_list(page, 'left_off'))} left off")
        if str(_get(page, "legend_note", "") or ""):
            d.fault("left_off_on_deck", _where(k), "a chip note: the legend gave up its chips")
        for text in (*[str(n) for n in _list(page, "notes")], str(_get(page, "subtitle", ""))):
            if "left off" in text or "colour chips" in text:
                d.fault("left_off_on_deck", _where(k), f"says so: {text[:80]!r}")


def _d03_task_twice(d: _Deck) -> None:
    """d.3 — an item key on more than one page, or an item drawn more often than the case has it."""
    pages_of: dict[str, set[int]] = {}
    for k, item, _ident in d.drawn:
        key = str(_get(item, "key", "") or "")
        if key:
            pages_of.setdefault(key, set()).add(k)
    for key, pages in pages_of.items():
        if len(pages) > 1:
            d.fault("task_twice", "deck", f"key {key} on pages {sorted(p + 1 for p in pages)}")
    want = Counter((_fold(it[0]), it[1]) for it in d.expect.items)
    have = Counter(ident for _k, _item, ident in d.drawn)
    for ident, n in have.items():
        if ident in want and n > want[ident]:
            d.fault(
                "task_twice", "deck", f"{ident[1]!r} drawn {n} times, the case has {want[ident]}"
            )


def _d04_task_missing(d: _Deck) -> None:
    """d.4 — every expected item on exactly one page; nothing else drawn (``task_unknown``)."""
    want = Counter((_fold(it[0]), it[1]) for it in d.expect.items)
    have = Counter(ident for _k, _item, ident in d.drawn)
    for ident, n in want.items():
        if have[ident] < n:
            d.fault("task_missing", "deck", f"{ident[1]!r}: {n - have[ident]} of {n} not drawn")
    for ident in have:
        if ident not in want:
            d.fault(
                "task_unknown", "deck", f"{ident[1]!r} in swimlane {ident[0]!r}: not the case's"
            )


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return abs(float(a) - float(b)) <= EPS
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[n], b[n]) for n in a)
    return bool(a == b)


def _d05_timescale_differs(d: _Deck) -> None:
    """d.5 — ``t0``, ``t1``, ``months``, ``years``, ``today_x`` identical on every page."""
    if not d.pages:
        return
    first = d.pages[0]
    for k, page in enumerate(d.pages[1:], start=1):
        for name in ("t0", "t1", "months", "years", "today_x"):
            if not _same(_get(page, name), _get(first, name)):
                d.fault("timescale_differs", _where(k), f"{name} is not page 1's")


def _d06_size_differs(d: _Deck) -> None:
    """d.6 — ONE label size per deck: every page's ``label_pt`` is ``deck.size[1]``; for K = 1 the
    deck's size is the one page's own ``(row_h, label_pt)``."""
    for k, page in enumerate(d.pages):
        label = float(_get(page, "label_pt", 0.0) or 0.0)
        if abs(label - d.size[1]) > 1e-9:
            d.fault("size_differs", _where(k), f"label {label} where the deck's is {d.size[1]}")
    if d.k == 1:
        row = float(_get(d.pages[0], "row_h", 0.0) or 0.0)
        if abs(row - d.size[0]) > 1e-9:
            d.fault("size_differs", "deck", f"size {d.size} is not the one page's row {row}")


def _d07_page_mark(d: _Deck) -> None:
    """d.7 — K >= 2: page k's subtitle ends ``" · slide k of K"``; K = 1: no such mark."""
    for k, page in enumerate(d.pages):
        subtitle = str(_get(page, "subtitle", ""))
        if d.k >= 2:
            if not subtitle.endswith(f" · slide {k + 1} of {d.k}"):
                d.fault("page_mark", _where(k), f"the subtitle does not end slide {k + 1} of {d.k}")
        elif _MARK.search(subtitle):
            d.fault("page_mark", _where(k), "a one-page deck says 'slide k of n'")


def _d08_continued_mark(d: _Deck) -> None:
    """d.8 — a swimlane on several pages is unmarked on its first page and ``"<name> (continued)"``
    on every later one — its name AND its chip — and listed in ``deck.continued`` / ``deck.more``.
    A continuation is what ``deck.continued`` says, NEVER the suffix: a real swimlane named
    ``"X (continued)"`` on its first page is not one."""
    first_name: dict[str, str] = {}
    pages_of: dict[str, list[int]] = {}
    for k in range(d.k):
        for _pos, (_name, _bare, ident) in enumerate(d.lanes[k]):
            pages_of.setdefault(ident, []).append(k)
    for k, page in enumerate(d.pages):
        chips = [e for e in _list(page, "legend") if _get(e, "kind") == "lane"]
        for pos, (name, bare, ident) in enumerate(d.lanes[k]):
            cont = pos in d.continued[k]
            if ident not in first_name:
                first_name[ident] = name
                if cont:
                    d.fault("continued_mark", _where(k), f"{name!r}: a first part marked continued")
                continue
            if not cont:
                d.fault("continued_mark", _where(k), f"{name!r}: a later part not in continued")
            if name != first_name[ident] + d.mark:
                d.fault("continued_mark", _where(k), f"{name!r} is not {bare!r} + the mark")
            if pos < len(chips) and str(_get(chips[pos], "label", "")) != name:
                d.fault("continued_mark", _where(k), f"the chip of {name!r} is not marked")
        for pos, (name, _bare, ident) in enumerate(d.lanes[k]):
            later = [p for p in pages_of.get(ident, []) if p > k]
            if bool(later) != (pos in d.more[k]):
                d.fault("continued_mark", _where(k), f"{name!r}: deck.more does not say it goes on")


def _d09_split_order(d: _Deck) -> None:
    """d.9 — inside a split swimlane, part i's items all sort before part i+1's by ``(start,
    finish)`` — the CASE's dates (an item the case names twice is not judged)."""
    dates: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for lane, name, start, finish, _role in d.expect.items:
        dates.setdefault((_fold(lane), name), []).append((start, finish))
    parts: dict[str, dict[int, list[tuple[str, str]]]] = {}
    for k, _item, ident in d.drawn:
        when = dates.get(ident, [])
        if len(when) == 1:
            parts.setdefault(ident[0], {}).setdefault(k, []).append(when[0])
    for lane, by_page in parts.items():
        pages = sorted(by_page)
        for a, b in pairwise(pages):
            if max(by_page[a]) > min(by_page[b]):
                d.fault(
                    "split_order",
                    _where(b),
                    f"swimlane {lane!r}: an item sorts before page {a + 1}'s",
                )


def _d10_lane_order(d: _Deck) -> None:
    """d.10 — swimlanes in deck order (first seen in the sheet), a page never starts a swimlane
    before finishing the one before it, a swimlane's parts on CONSECUTIVE pages, a risk on the page
    (and in the swimlane) of its own."""
    seen: list[str] = []
    for k in range(d.k):
        for pos, (_name, _bare, ident) in enumerate(d.lanes[k]):
            goes_on = pos == 0 and k > 0 and bool(d.lanes[k - 1]) and d.lanes[k - 1][-1][2] == ident
            if not (goes_on and seen and seen[-1] == ident):
                seen.append(ident)
    for ident, n in Counter(seen).items():
        if n > 1:
            d.fault("lane_order", "deck", f"swimlane {ident!r} in {n} runs: not consecutive")
    for k in range(d.k - 1):
        here, there = d.lanes[k], d.lanes[k + 1]
        shared = {i for _n, _b, i in here} & {i for _n, _b, i in there}
        for ident in shared:
            if here[-1][2] != ident or there[0][2] != ident:
                d.fault("lane_order", _where(k + 1), f"{ident!r} goes on but is not last/first")
    ranks = [d.order.get(ident, math.inf) for ident in dict.fromkeys(seen)]
    if ranks != sorted(ranks):
        d.fault("lane_order", "deck", "the swimlanes are not in the list's own order")
    risk_lanes: dict[str, set[str]] = {}
    for lane, name, *_rest, role in d.expect.items:
        if role == "risk":
            risk_lanes.setdefault(name, set()).add(_fold(lane))
    for k, item, ident in d.drawn:
        if _get(item, "kind") == "risk" and ident[0] not in risk_lanes.get(ident[1], {ident[0]}):
            d.fault("lane_order", _where(k), f"risk {ident[1]!r} away from its swimlane")


def _d11_room_left(d: _Deck) -> None:
    """d.11 — re-worded for the FILL split (fewest slides, a swimlane cut anywhere): at every
    boundary k|k+1, page k's free height at the deck's FLOOR pitch ``size[0]`` — ``room(k) -
    need(k)``, ``need = Σ lane.rows x size[0] + n x 2·LANE_PAD + (n - 1)·LANE_GAP``, ``room =
    legend_y0 - CAPTION_ZONE - LANES_Y0`` — is less than one more row when page k+1 continues page
    k's last swimlane, else less than ``size[0] + 2·LANE_PAD + LANE_GAP``. A NECESSARY test, not a
    sufficient one: a gutter chosen per page and first-fit rows can move a lane's rows (ADVISORY on
    the population)."""
    pad, gap = float(_const("LANE_PAD", 2.5)), float(_const("LANE_GAP", 2.0))
    y0, zone = float(_const("LANES_Y0", 75.0)), float(_const("CAPTION_ZONE", 7.5))
    pitch = d.size[0]
    for k in range(d.k - 1):
        lanes = _list(d.pages[k], "lanes")
        n = len(lanes)
        need = sum(int(_get(ln, "rows", 0) or 0) for ln in lanes) * pitch
        need += n * 2 * pad + max(0, n - 1) * gap
        room = float(_get(d.pages[k], "legend_y0", 0.0) or 0.0) - zone - y0
        goes_on = bool(d.lanes[k + 1]) and 0 in d.continued[k + 1]
        unit = pitch if goes_on else pitch + 2 * pad + gap
        if room - need >= unit - 1e-9:
            d.fault(
                "room_left", _where(k), f"{room - need:.1f} pt free, the next unit takes {unit:.1f}"
            )


def _d12_one_page_not_tried(d: _Deck) -> None:
    """d.12 (AMENDED, PLAN-R 1.2; NUMBERS — the lead's model checks this) — K = 1 EXACTLY where (a)
    the OLD seam leaves nothing off, draws its label at >= ``DECK_FLOOR[1]`` and writes no chip note
    — and then page 1 IS the old layout, byte for byte — or (b) the case is one of the five lists
    drawn at 4.6 pt today that fit one page at 5.0 pt — page 1 then at exactly 5.0 pt, not
    byte-equal; K >= 2 everywhere else."""
    e = d.expect
    floor = _deck_floor()[1]
    old_note = str(_get(e.old_layout_json or {}, "legend_note", "") or "")
    fits = not e.old_left_off and e.old_label_pt >= floor - 1e-9 and not old_note
    if fits:
        if d.k != 1:
            d.fault("one_page_not_tried", "deck", f"{d.k} pages where the old seam fits one")
        elif e.old_layout_json is not None:
            old = json.dumps(_plain(e.old_layout_json))
            if json.dumps(d.pages[0]) != old:
                d.fault("one_page_not_tried", "page 1", "not the old one-page layout byte for byte")
    elif e.at_the_floor:
        if d.k != 1:
            d.fault("one_page_not_tried", "deck", f"{d.k} pages for a list that fits one at 5.0 pt")
        elif abs(float(_get(d.pages[0], "label_pt", 0.0) or 0.0) - floor) > 1e-9:
            label = _get(d.pages[0], "label_pt")
            d.fault("one_page_not_tried", "page 1", f"label {label}, not {floor}")
    elif d.k < 2:
        d.fault("one_page_not_tried", "deck", "one page for a list the old seam cannot fit at 5.0")


def _d13_legend_not_page(d: _Deck) -> None:
    """d.13 — a page's legend is THAT page's: one chip per swimlane on it, each its DRAWN name, in
    the DECK colour (``Lane.index`` the swimlane's first-seen place in the whole list,
    ``Lane.color`` and the chip's colour that index modulo ``LANE_COLORS``, on every page);
    the risk, link, progress and slack entries present iff an item of the page needs them;
    the done entry present when a check is drawn on the page (one way: a list's status
    column carries it with no check)."""
    colours = int(_const("LANE_COLORS", 10))
    for k, page in enumerate(d.pages):
        legend = _list(page, "legend")
        chips = [e for e in legend if _get(e, "kind") == "lane"]
        lanes = _list(page, "lanes")
        names = [n for n, _b, _i in d.lanes[k]]
        if [str(_get(c, "label", "")) for c in chips] != names:
            d.fault("legend_not_page", _where(k), "the chips are not the page's swimlanes")
        for pos, lane in enumerate(lanes):
            ident = d.lanes[k][pos][2]
            want = d.order.get(ident)
            if want is None:
                continue
            index, colour = _get(lane, "index"), _get(lane, "color")
            if index != want or colour != want % colours:
                d.fault("legend_not_page", _where(k), f"{names[pos]!r} index/colour not the deck's")
            if pos < len(chips) and _get(chips[pos], "color") != colour:
                d.fault(
                    "legend_not_page", _where(k), f"the chip of {names[pos]!r} is another colour"
                )
        kinds = {str(_get(e, "kind")) for e in legend}
        items = _list(page, "items")
        probs = {f"risk-{_get(i, 'prob')}" for i in items if _get(i, "kind") == "risk"}
        for kind in sorted(kinds | probs):
            if kind.startswith("risk-") and (kind in kinds) != (kind in probs):
                d.fault("legend_not_page", _where(k), f"entry {kind!r} without / for its risks")
        needs = {
            "link": bool(_list(page, "links")),
            "progress": any(_get(i, "progress_x") is not None for i in items),
            "slack": any(bool(_get(i, "slack")) for i in items),
        }
        for kind, needed in needs.items():
            if needed != (kind in kinds):
                d.fault("legend_not_page", _where(k), f"entry {kind!r}: needed {needed}")
        if any(_get(i, "done") is True for i in items) and "done" not in kinds:
            d.fault("legend_not_page", _where(k), "a check is drawn and the legend has no 'done'")


def _d14_field_not_shown(d: _Deck) -> None:
    """d.14 (LAW 1 — the lead's model checks this) — every drawn task whose case selected extras
    shows, in its OWN label, ``" · <label> <value>"`` for every selected field with a value, in
    selection order; EXEMPT a Compare REMOVED row (or a duplicate's prior copy: no current side) and
    a risk. NO text of any page holds a sentinel put in an UNSELECTED field."""
    wanted = {(_fold(lane), name): run for (lane, name), run in d.expect.extras}
    for k, item, ident in d.drawn:
        run = wanted.get(ident)
        if not run or _get(item, "kind") == "risk":
            continue
        no_current = "current_finish" in item and item["current_finish"] is None
        if _get(item, "status") == "removed" or no_current:
            continue
        text = "".join(f" · {label} {value}" for label, value in run if value)
        if _squeeze(text) not in _item_text(item):
            d.fault("field_not_shown", _where(k), f"{ident[1]!r}: its own label lacks {text!r}")
    for k, page in enumerate(d.pages):
        for s in _strings(page):
            for sentinel in d.expect.unselected:
                if sentinel and sentinel in s:
                    d.fault("field_not_shown", _where(k), "an UNSELECTED field's value is shown")


def _d15_link_wrong(d: _Deck) -> None:
    """d.15 — a link with both ends on one page is drawn there (or named there, as the slide names
    a link it cannot route), and on no other; a link across pages is drawn on NO page and
    named in each end's page's link notes with ``"is on slide m"`` (m the OTHER end's page)
    and the other end's name."""
    reason = str(_const("ON_SLIDE_REASON", ON_SLIDE_DEFAULT))
    where: dict[str, tuple[int, str]] = {}
    for k, item, _ident in d.drawn:
        key = str(_get(item, "key", "") or "")
        if key and _get(item, "kind") != "risk":
            where.setdefault(key, (k, str(_get(item, "name", ""))))
    # a link IS its keys and its type (``onepager_links.Link``): two types on one pair are two
    drawn_on: dict[tuple[str, str, str], list[int]] = {}
    for k, page in enumerate(d.pages):
        for ln in _list(page, "links"):
            ident = (str(_get(ln, "pred")), str(_get(ln, "succ")), str(_get(ln, "kind")))
            drawn_on.setdefault(ident, []).append(k)
    for pred, succ, kind in d.expect.links:
        a, b = where.get(pred), where.get(succ)
        on = drawn_on.get((pred, succ, kind), [])
        if a is None or b is None:
            if on:
                d.fault("link_wrong", "deck", f"{pred}->{succ} drawn with an end not drawn")
            continue
        (pa, na), (pb, nb) = a, b
        if pa == pb:
            notes = " ".join(str(n) for n in _list(d.pages[pa], "link_notes"))
            if on != [pa] and not (not on and na in notes and nb in notes):
                d.fault("link_wrong", _where(pa), f"{kind} {na!r} -> {nb!r}: drawn on {on}")
            continue
        if on:
            d.fault("link_wrong", "deck", f"{na!r} -> {nb!r} spans pages and is drawn on {on}")
        for here, other, other_name in ((pa, pb, nb), (pb, pa, na)):
            said = reason.format(m=other + 1)
            notes = [str(n) for n in _list(d.pages[here], "link_notes")]
            if not any(said in n and other_name in n for n in notes):
                d.fault("link_wrong", _where(here), f"no note: {other_name!r} {said}")


_HEAD = re.compile(
    r"(\d+) swimlanes?, (\d+) milestones? and (\d+) activit(?:y|ies) on (one slide|(\d+) slides)"
)
_SUB = re.compile(r"(\d+) items? · (\d+) swimlanes? · (\d+) milestones? · (\d+) activit")


def _d16_headline_count(d: _Deck) -> None:
    """d.16 (NUMBERS — the lead's model checks this) — the headline's and every subtitle's counts
    are the deck's: items ``kind == "item"`` only (a risk is drawn as a milestone and is NOT
    one), the swimlanes distinct BARE names (a risk-only swimlane counted); "on one slide"
    iff K = 1, else "on K slides". Judged only when the case gives the headline."""
    if d.expect.headline is None:
        return
    items = [item for _k, item, _i in d.drawn if _get(item, "kind", "item") == "item"]
    ms = sum(1 for item in items if _get(item, "milestone") is True)
    acts = len(items) - ms
    lanes = len({ident for row in d.lanes for _n, _b, ident in row})
    found = _HEAD.search(d.expect.headline)
    slides = "one slide" if d.k == 1 else f"{d.k} slides"
    if found is None:
        d.fault("headline_count", "headline", f"no counts in {d.expect.headline!r}")
    elif (found.group(1), found.group(2), found.group(3), found.group(4)) != (
        str(lanes),
        str(ms),
        str(acts),
        slides,
    ):
        d.fault(
            "headline_count", "headline", f"says {found.group(0)!r}: {lanes}/{ms}/{acts}/{slides}"
        )
    for k, page in enumerate(d.pages):
        said = _SUB.search(str(_get(page, "subtitle", "")))
        if said is None:
            d.fault("headline_count", _where(k), "the subtitle carries no counts")
            continue
        if said.groups() != (str(len(items)), str(lanes), str(ms), str(acts)):
            d.fault("headline_count", _where(k), f"subtitle says {said.group(0)!r}")


def _d17_deck_words(d: _Deck) -> None:
    """d.17 — no page's notes or subtitle say "to fit one slide", "two one-pagers", "left off", or
    begin "Dense" / "Extremely dense"; ``deck_notes(deck)`` (when the seam has it) holds each page
    note once — read on the ``Deck`` object, or, for a dict deck, as :data:`OBJECT_NOTES` carries
    it (not judged when the dict does not carry it)."""
    for k, page in enumerate(d.pages):
        notes = [str(n) for n in _list(page, "notes")]
        for text in (*notes, str(_get(page, "subtitle", ""))):
            bad = [w for w in DECK_WORDS if w in text]
            bad += [w for w in DENSITY_PREFIXES if text.startswith(w)]
            if bad:
                d.fault("deck_words", _where(k), f"{bad[0]!r} in {text[:80]!r}")
    if isinstance(d.deck, Mapping):
        if d.deck.get(OBJECT_NOTES) is None:
            return
        said = list(d.deck[OBJECT_NOTES])
    else:
        reader = _const("deck_notes", None)
        if reader is None:
            return
        said = list(reader(d.deck))
    for note, n in Counter(str(s) for s in said).items():
        if n > 1:
            d.fault("deck_words", "deck", f"deck_notes holds {note[:60]!r} {n} times")


def _d18_slide_small(d: _Deck) -> None:
    """Ruling 28 — every page's ``label_pt >= DECK_FLOOR[1]`` and ``row_h >= DECK_FLOOR[0]``."""
    row_floor, label_floor = _deck_floor()
    for k, page in enumerate(d.pages):
        label = float(_get(page, "label_pt", 0.0) or 0.0)
        row = float(_get(page, "row_h", 0.0) or 0.0)
        if label < label_floor - 1e-9 or row < row_floor - 1e-9:
            d.fault("slide_small", _where(k), f"row {row:.2f} label {label:.2f}")


def _d19_slide_pair(d: _Deck) -> None:
    """Compare — every MATCHED row of the case is on exactly ONE page and, where it has both, with
    its ghost (``ghost_x0``) and its current shape (``x0``) on the same placed row."""
    matched = {
        (_fold(lane), name) for lane, name, *_rest, role in d.expect.items if role == "matched"
    }
    pages_of: dict[tuple[str, str], set[int]] = {}
    for k, item, ident in d.drawn:
        if ident not in matched or _get(item, "kind") == "risk":
            continue
        pages_of.setdefault(ident, set()).add(k)
        moved = _get(item, "status") not in ("unchanged", "removed", "new")
        whole = _get(item, "x0") is not None and _get(item, "ghost_x0") is not None
        if moved and not whole and _get(item, "prior_finish") and _get(item, "current_finish"):
            d.fault("slide_pair", _where(k), f"{ident[1]!r}: ghost and current shape apart")
    for ident, pages in pages_of.items():
        if len(pages) > 1:
            d.fault("slide_pair", "deck", f"{ident[1]!r} on pages {sorted(p + 1 for p in pages)}")


def _d20_slide_minimal(d: _Deck) -> None:
    """ONLY IF YOU HAVE TO — (a) NOT INDEPENDENT: with ``expect.trial`` (the layout's own one-page
    trial, wired by Pa), no two CONSECUTIVE pages' items fit one page together; (b) INDEPENDENT,
    only for plan10's measured shape (lane names ``Swimlane k``, task names ``Task nnn``, at most
    54 rows all overlapping in at most 6 lanes, no extras, risks or links): ONE page."""
    trial = d.expect.trial
    if trial is not None:
        keys = [[str(_get(i, "key", "")) for i in _list(page, "items")] for page in d.pages]
        for k in range(d.k - 1):
            if trial([*keys[k], *keys[k + 1]]):
                d.fault("slide_minimal", _where(k), f"pages {k + 1} and {k + 2} fit one page")
    items = d.expect.items
    shape = (
        0 < len(items) <= MEASURED_ROWS
        and len({_fold(i[0]) for i in items}) <= MEASURED_LANES
        and all(_MEASURED_LANE.fullmatch(i[0]) and _MEASURED_TASK.fullmatch(i[1]) for i in items)
        and all(i[4] == "row" for i in items)
        and not d.expect.extras
        and not d.expect.links
        and max(i[2] for i in items) <= min(i[3] for i in items)
    )
    if shape and d.k != 1:
        d.fault("slide_minimal", "deck", f"the measured shape fits one page; the deck has {d.k}")


RULES: tuple[Callable[[_Deck], None], ...] = (
    _d01_page_fault,
    _d02_left_off_on_deck,
    _d03_task_twice,
    _d04_task_missing,
    _d05_timescale_differs,
    _d06_size_differs,
    _d07_page_mark,
    _d08_continued_mark,
    _d09_split_order,
    _d10_lane_order,
    _d11_room_left,
    _d12_one_page_not_tried,
    _d13_legend_not_page,
    _d14_field_not_shown,
    _d15_link_wrong,
    _d16_headline_count,
    _d17_deck_words,
    _d18_slide_small,
    _d19_slide_pair,
    _d20_slide_minimal,
)


def judge_all(deck: Any, expect: DeckExpect) -> list[DeckFault]:
    """Every fault of the deck, advisories included."""
    d = _Deck(deck, expect)
    for rule in RULES:
        rule(d)
    return d.out


def judge(deck: Any, expect: DeckExpect, strict: bool = False) -> list[DeckFault]:
    """The deck's faults — ``[]`` is the pass. On the population (``strict=False``) the advisories
    (:data:`ADVISORY_KINDS`) are left out (:func:`advisories` counts them); the twins judge
    ``strict=True``, which fails them too."""
    found = judge_all(deck, expect)
    return found if strict else [f for f in found if f.kind not in ADVISORY_KINDS]


def advisories(deck: Any, expect: DeckExpect) -> list[DeckFault]:
    """What is counted and printed on the population, never failed there."""
    return [f for f in judge_all(deck, expect) if f.kind in ADVISORY_KINDS]


def by_kind(found: Iterable[DeckFault]) -> dict[str, int]:
    """``{kind: count}``, most frequent first."""
    return dict(Counter(f.kind for f in found).most_common())
