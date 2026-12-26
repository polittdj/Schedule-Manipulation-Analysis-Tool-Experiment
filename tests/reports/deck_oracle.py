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

THE RULES (:data:`KINDS`, one function each, ``_d01_page_fault`` … ``_d22_summary_below``):
``page_fault`` (every page by the page oracle, each continued part's swimlane written as the page
draws it), ``left_off_on_deck``, ``task_twice``, ``task_missing``, ``task_unknown``,
``timescale_differs``, ``size_differs``, ``page_mark``, ``continued_mark``, ``split_order``,
``lane_order``, ``room_left``, ``one_page_not_tried``, ``legend_not_page``, ``field_shown``
(LAW 1 — the lead's model checks this; ``field_not_shown`` until LODESTAR 2.7's item 10),
``link_wrong``, ``headline_count`` (NUMBERS — the lead's model checks this), ``deck_words``,
``slide_small``, ``slide_pair``, ``slide_minimal`` — and LODESTAR 2.9's two (R-A193-1, 21, 22),
``row_order`` and ``summary_below``.

ADVISORY (:data:`ADVISORY_KINDS`): ``room_left`` and ``slide_minimal`` are counted and reported on
the population, never failed there, until the paginating stage (Pa) shows they hold; ``judge(...,
strict=True)`` fails them too (the hand-built twins use it). ``room_left`` is a NECESSARY test of
"fewest slides", not a sufficient one (a gutter chosen per page and a shared row move a lane's
rows); ``slide_minimal``'s part (a) is the layout's OWN one-page trial, so it is NOT independent.

YIELDED (:data:`YIELD_KINDS`, A177's R-8): ``old_slide_fault`` — on a K = 1 deck that d.12 holds to
the OLD slide, a page fault the old slide carries identically (kind, owner, detail). A list that
fits one slide IS the old slide, byte for byte (the 2.4 compatibility promise), so the deck cannot
fix it. Returned by :func:`advisories`, NEVER by :func:`judge` (strict or not); not a rule's kind.

IDENTITY (A177's R-7). Two rows of a list may share their swimlane AND their name. A drawn item is
the case's row ``(swimlane identity, name, start, finish, role)`` (:func:`case_identity`,
:meth:`_Deck.identity`) — read from the item's own dates (a Compare row's CURRENT dates, a removed
row's PRIOR ones) and its role (a risk; a Compare row's status). Every rule that counts, orders or
pairs rows (d.3, d.4, d.9, d.10's risks, d.19) uses it: a rule keyed by ``(swimlane, name)``
counts two rows as one. d.9 and d.19 judge an item whose own dates the case does not give
as the case's ONE row of its ``(swimlane, name)`` when there is exactly one (as before R-7; d.4
names it ``task_unknown``); d.10 a risk's unknown date by its name.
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
    "timescale_differs",  # d.5  t0 / t1 / months / years / tiers / data-date x differ by page
    "size_differs",  # d.6  a page's label is not the deck's one size
    "page_mark",  # d.7  "slide k of K" missing, wrong, or present on a one-page deck
    "continued_mark",  # d.8  a later part unmarked, a first part marked, continued/more wrong
    "split_order",  # d.9  a split swimlane's parts are not consecutive runs of its date order
    "lane_order",  # d.10 swimlanes out of deck order, a part not on consecutive pages
    "room_left",  # d.11 (ADVISORY) a page ends with room for the next unit at the floor pitch
    "one_page_not_tried",  # d.12 K = 1 where one page fits, K >= 2 where it does not
    "legend_not_page",  # d.13 a page's legend is not that page's: chips, colours, entries
    "field_shown",  # d.14 a selected field's run on a page (2.7: Excel only); a sentinel shown
    "link_wrong",  # d.15 a link drawn where it may not be, or not drawn / not named where it must
    "headline_count",  # d.16 the headline's or a subtitle's counts are not the deck's
    "deck_words",  # d.17 a one-slide sentence on the deck path; a note twice in deck_notes
    "slide_small",  # ruling 28: a page under the 5.0-pt label / 7.0-pt row floor
    "slide_pair",  # Compare: a matched row's ghost and current shape on different pages
    "slide_minimal",  # (ADVISORY) a slide the deck did not need
    "row_order",  # d.21 a part's rows do not read as a waterfall, or a row holds a third item
    "summary_below",  # d.22 a summary bar is not above every task it sums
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
#: A row's WHOLE identity (R-7): ``(swimlane identity, name, start, finish, role)`` — the swimlane
#: folded (:func:`~reports.page_space_oracle._fold`), each date its ``YYYY-MM-DD``.
Identity = tuple[str, str, str, str, str]
#: R-16 — one side of a matched row as the CASE has it: ``(start ISO, finish ISO, milestone)``.
Side = tuple[str, str, bool]
#: R-8 — the kinds :func:`advisories` returns and :func:`judge` never does (no rule's kind).
YIELD_KINDS: tuple[str, ...] = ("old_slide_fault",)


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
    ``title`` the title asked for; ``extras`` per row the SELECTED fields with a value as
    ``(label, value)`` in selection order, keyed by ``(swimlane, name)`` or by the row's whole
    :data:`CaseItem` — since LODESTAR 2.7 the runs d.14 must find on NO page; ``unselected``
    the sentinels put in fields NOT selected (no page may show them); ``links`` the operator's
    links as ``(pred key, succ key, type)``; ``old_left_off`` / ``old_layout_json`` /
    ``old_label_pt`` the OLD seam's one-page layout of the same case (d.12); ``at_the_floor``
    whether the case is one of the five lists drawn at 4.6 pt today that fit one page at 5.0
    (d.12 (b)); ``headline`` the page's headline sentence (d.16 is judged only when given);
    ``trial`` "do these item keys, in deck order, fit ONE page at the deck's size" — the layout's
    own trial (``slide_minimal`` (a), not independent; ``None``: not judged); ``window`` the
    CASE'S INPUT date window as ``(first day, last day)`` ISO, both inclusive (``None``: none);
    ``sides`` per MATCHED row of the case its PRIOR and its CURRENT side as ``(start ISO, finish
    ISO, milestone)``, read from the case's own files (d.19 judges a side against ``window`` from
    these — A177's R-16; a row with no entry has both sides asked for); ``summaries`` each
    ``(summary, task)`` pair of the case's rows where the task stands under the summary in its own
    file's outline — read from the FILE, never from the product's ``parent`` (d.9, d.21, d.22)."""

    items: tuple[CaseItem, ...]
    lanes: tuple[str, ...]
    title: str
    extras: tuple[tuple[tuple[str, ...], tuple[tuple[str, str], ...]], ...]
    unselected: tuple[str, ...]
    links: tuple[tuple[str, str, str], ...]
    old_left_off: tuple[str, ...]
    old_layout_json: Mapping[str, Any] | None
    old_label_pt: float
    at_the_floor: bool
    headline: str | None = None
    trial: Callable[[Sequence[str]], bool] | None = None
    window: tuple[str, str] | None = None
    sides: tuple[tuple[CaseItem, Side, Side], ...] = ()
    summaries: tuple[tuple[CaseItem, CaseItem], ...] = ()


# ── reading ───────────────────────────────────────────────────────────────────────────────────


def case_identity(item: CaseItem) -> Identity:
    """A case row's whole identity (R-7)."""
    lane, name, start, finish, role = item
    return (_fold(lane), name, str(start)[:10], str(finish)[:10], role)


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
        #: R-7 — each drawn item's WHOLE identity, in ``drawn``'s order
        self.whole: list[Identity] = [self.identity(it, ident[0]) for _k, it, ident in self.drawn]
        #: R-7 — how many rows of the case have each whole identity
        self.want: Counter[Identity] = Counter(case_identity(it) for it in expect.items)
        #: R-7 — the case's row each drawn item IS (``drawn``'s order): its whole identity when
        #: the case has it; else, as before R-7, the ONE row of the case with its ``(swimlane,
        #: name)`` (a name taken off its own dates is still judged as that row); else ``None``
        alone: dict[tuple[str, str], list[Identity]] = {}
        for row in self.want:
            alone.setdefault(row[:2], []).extend([row] * self.want[row])
        self.row: list[Identity | None] = []
        for (_k, _item, ident), whole in zip(self.drawn, self.whole, strict=True):
            named = alone.get(ident, [])
            self.row.append(whole if whole in self.want else named[0] if len(named) == 1 else None)
        #: 2.9 — ``(summary, task)`` of ONE swimlane, by whole identity
        self.sums = [
            (a, b)
            for a, b in ((case_identity(s), case_identity(t)) for s, t in expect.summaries)
            if a[0] == b[0]
        ]

    @staticmethod
    def identity(item: Any, lane: str) -> Identity:
        """A drawn item's whole identity (R-7), from the item's OWN fields: a Compare row
        (``status`` present) is ``removed`` (its PRIOR dates), ``row`` when ``new``, else
        ``matched`` (its CURRENT dates); a Timeline item is a ``row``; a risk is a ``risk``."""
        risk = _get(item, "kind") == "risk"
        if _get(item, "status") is not None:
            status = _get(item, "status")
            role = "risk" if risk else {"removed": "removed", "new": "row"}.get(status, "matched")
            side = "prior" if role == "removed" else "current"
            start, finish = _get(item, f"{side}_start"), _get(item, f"{side}_finish")
        else:
            role = "risk" if risk else "row"
            start, finish = _get(item, "start"), _get(item, "finish")
        name = str(_get(item, "name", ""))
        return (lane, name, str(start)[:10], str(finish)[:10], role)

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


def _page_expect(d: _Deck, k: int) -> Expect:
    """Page ``k``'s Expect: each continued part's swimlane written as the page draws it
    (``"<name> (continued)"``) in ``Expect.lanes`` and in every one of its items' lanes (with the
    bare name the oracle would call those items missing); one ``(swimlane, name)`` per DRAWN item
    of the case, spelled as the case spells its swimlane (two namesakes share that spelling).
    No extras run (A177's R-6 handed each drawn item its case's run until LODESTAR 2.7): since
    build 2's item 10 no label carries one, so every no-run bar must be its old label ALONE —
    the page oracle's R-6 rule with no run — and d.14 names a run wherever it stands."""
    spelled: dict[tuple[str, str], str] = {}
    for lane, name, *_rest in d.expect.items:
        spelled.setdefault((_fold(lane), name), lane)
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
    return Expect(tuple(lanes), tuple(items), d.expect.title)


def _fits_one(e: DeckExpect) -> bool:
    """d.12 (a)'s test: the OLD seam leaves nothing off, draws its label at >= ``DECK_FLOOR[1]``
    and writes no chip note — the deck is then ONE page, and that page IS the old slide."""
    old_note = str(_get(e.old_layout_json or {}, "legend_note", "") or "")
    return not e.old_left_off and e.old_label_pt >= _deck_floor()[1] - 1e-9 and not old_note


def _d01_page_fault(d: _Deck) -> None:
    """d.1 — every page by the page oracle, its Expect THE PAGE'S (:func:`_page_expect`).

    R-8 (A177) — on a K = 1 deck that d.12 holds to the OLD slide (:func:`_fits_one`, the case's
    old layout given), the page oracle also judges the OLD slide, with the Expect built the same
    way; a page fault the old slide carries IDENTICALLY — kind, owner and detail, counted — is the
    advisory ``old_slide_fault`` (:data:`YIELD_KINDS`: :func:`advisories`, never :func:`judge`).
    Every other page fault stays ``page_fault``: one the old slide lacks, one that differs in any
    word, a page of a K >= 2 deck, and a K = 1 deck d.12 does not hold to the old slide."""
    old: Counter[tuple[str, str, str]] = Counter()
    if d.k == 1 and d.expect.old_layout_json is not None and _fits_one(d.expect):
        one = {"pages": [d.expect.old_layout_json], "size": list(d.size)}
        was = _Deck(one, d.expect)
        old.update(
            (f.kind, f.where, f.detail)
            for f in oracle.faults(was.pages[0], expect=_page_expect(was, 0))
        )
    for k, page in enumerate(d.pages):
        for f in oracle.faults(page, expect=_page_expect(d, k)):
            if old[(f.kind, f.where, f.detail)] > 0:
                old[(f.kind, f.where, f.detail)] -= 1
                d.fault("old_slide_fault", _where(k), str(f))
            else:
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
    """d.3 — an item key on more than one page, or an item drawn more often than the case has it
    (counted by WHOLE identity, R-7: two namesakes are two rows)."""
    pages_of: dict[str, set[int]] = {}
    for k, item, _ident in d.drawn:
        key = str(_get(item, "key", "") or "")
        if key:
            pages_of.setdefault(key, set()).add(k)
    for key, pages in pages_of.items():
        if len(pages) > 1:
            d.fault("task_twice", "deck", f"key {key} on pages {sorted(p + 1 for p in pages)}")
    have = Counter(d.whole)
    for ident, n in have.items():
        if ident in d.want and n > d.want[ident]:
            d.fault(
                "task_twice", "deck", f"{ident[1]!r} drawn {n} times, the case has {d.want[ident]}"
            )


def _d04_task_missing(d: _Deck) -> None:
    """d.4 — every expected item on exactly one page; nothing else drawn (``task_unknown``) —
    by WHOLE identity (R-7): a namesake drawn twice does not stand in for the other, and a row
    drawn with dates or a role the case does not give it is not the case's row."""
    have = Counter(d.whole)
    for ident, n in d.want.items():
        if have[ident] < n:
            d.fault(
                "task_missing",
                "deck",
                f"{ident[1]!r}: {n - have[ident]} of {n} not drawn ({ident[2]} to {ident[3]})",
            )
    for ident in have:
        if ident not in d.want:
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
    """d.5 — ``t0``, ``t1``, ``months``, ``years``, ``today_x`` identical on every page, and the
    chosen timeline rows (``tiers``, LODESTAR 2.10; none on any page: nothing chosen) — less how
    far down each stroke runs, which is each page's own swimlanes'."""
    if not d.pages:
        return
    first = d.pages[0]
    for k, page in enumerate(d.pages[1:], start=1):
        for name in ("t0", "t1", "months", "years", "today_x"):
            if not _same(_get(page, name), _get(first, name)):
                d.fault("timescale_differs", _where(k), f"{name} is not page 1's")
        if not _same(_strip(page), _strip(first)):
            d.fault("timescale_differs", _where(k), "tiers is not page 1's")


def _strip(page: Any) -> list[Any]:
    """A page's chosen rows as plain values, each stroke cut at the strip's foot."""
    out = []
    for t in _list(page, "tiers"):
        row = dict(_plain(t))
        row["lines"] = [[x, y0, min(y1, 72.0)] for x, y0, y1 in row["lines"]]
        out.append(row)
    return out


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


def _turn(item: Any, row: Identity) -> tuple[str, str]:
    """What a row of the case is ordered by since LODESTAR 2.9 (R-A193-1): its FINISH, then its
    start — a milestone stands at its finish. The CASE's dates, never the item's own."""
    return row[3], row[3] if _get(item, "milestone") else row[2]


def _d09_split_order(d: _Deck) -> None:
    """d.9 — inside a split swimlane, part i's items all sort before part i+1's by ``(finish,
    start)`` (lead note: ``(start, finish)`` until LODESTAR 2.9, whose swimlanes read as a
    waterfall) — the CASE's dates, of the case's row each drawn item is (``_Deck.row``, R-7: two
    namesakes are judged each by its own dates; an item that is no row of the case is d.4's). A
    summary with a task of its own in the swimlane stands above that task instead: d.22's."""
    summing = {a for a, _task in d.sums}
    parts: dict[str, dict[int, list[tuple[str, str]]]] = {}
    for (k, item, ident), row in zip(d.drawn, d.row, strict=True):
        if row is not None and row not in summing:
            parts.setdefault(ident[0], {}).setdefault(k, []).append(_turn(item, row))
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
    # a risk is told by its name AND its date (R-7: two risks may share a name): drawn in a
    # swimlane none of the case's risks of that name and date is in, it is away from its own;
    # a date no risk of the case has falls back to the name (as before R-7)
    risk_lanes: dict[tuple[str, ...], set[str]] = {}
    for lane, name, start, finish, role in d.expect.items:
        if role == "risk":
            risk_lanes.setdefault((name, start[:10], finish[:10]), set()).add(_fold(lane))
            risk_lanes.setdefault((name,), set()).add(_fold(lane))
    for (k, item, ident), whole in zip(d.drawn, d.whole, strict=True):
        lanes = risk_lanes.get(whole[1:4], risk_lanes.get(whole[1:2], {ident[0]}))
        if _get(item, "kind") == "risk" and ident[0] not in lanes:
            d.fault("lane_order", _where(k), f"risk {ident[1]!r} away from its swimlane")


def _d11_room_left(d: _Deck) -> None:
    """d.11 — re-worded for the FILL split (fewest slides, a swimlane cut anywhere): at every
    boundary k|k+1, page k's free height at the deck's FLOOR pitch ``size[0]`` — ``room(k) -
    need(k)``, ``need = Σ lane.rows x size[0] + n x 2·LANE_PAD + (n - 1)·LANE_GAP``, ``room =
    legend_y0 - CAPTION_ZONE - LANES_Y0`` — is less than one more row when page k+1 continues page
    k's last swimlane, else less than ``size[0] + 2·LANE_PAD + LANE_GAP``. A NECESSARY test, not a
    sufficient one: a gutter chosen per page and a shared row can move a lane's rows (ADVISORY on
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
    if _fits_one(e):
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
    the risk, link, progress, split and slack entries present iff an item of the page needs them;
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
            # a split bar is shaded piece by piece (LODESTAR 2.9: ``shaded``)
            "progress": any(_get(i, "progress_x") is not None or _get(i, "shaded") for i in items),
            "split": any(bool(_get(i, "dots")) for i in items),  # a dotted line over a stop
            "slack": any(bool(_get(i, "slack")) for i in items),
            "percent": any(bool(_get(i, "percent_label")) for i in items),  # LODESTAR 2.10
        }
        for kind, needed in needs.items():
            if needed != (kind in kinds):
                d.fault("legend_not_page", _where(k), f"entry {kind!r}: needed {needed}")
        if any(_get(i, "done") is True for i in items) and "done" not in kinds:
            d.fault("legend_not_page", _where(k), "a check is drawn and the legend has no 'done'")


def _d14_field_shown(d: _Deck) -> None:
    """d.14 (LAW 1 — the lead's model checks this; LODESTAR 2.7, build 2, item 10) — a SELECTED
    field goes to the Excel export only (the operator: "add fields to the export file in Excel
    but not have them show in PowerPoint or .pdf exports"), so NO text of any page holds a
    selected field's run ``" · <label> <value>"`` — of any task the case selected it on, with a
    value: not in its own label (a label's lines read joined), not in another item's, not in a
    note; and NO text of any page holds a sentinel put in an UNSELECTED field.

    Until 2.7 this rule was ``field_not_shown`` (every drawn task showed its runs in its OWN
    label, namesakes matched by a maximum matching, R-7 / R-13 OD-2): a run is now named
    wherever it stands, so no matching is needed — a namesake's run is a fault on either."""
    runs = sorted(
        {
            _squeeze(f" \u00b7 {label} {value}")
            for _key, run in d.expect.extras
            for label, value in run
            if value
        }
    )
    seen: set[tuple[int, str]] = set()
    for k, page in enumerate(d.pages):
        texts = [_squeeze(s) for s in _strings(page)]
        texts += [_item_text(item) for item in _list(page, "items")]
        for text in runs:
            if (k, text) not in seen and any(text in t for t in texts):
                seen.add((k, text))
                d.fault("field_shown", _where(k), f"a selected field's run {text!r} is shown")
        for s in _strings(page):
            for sentinel in d.expect.unselected:
                if sentinel and sentinel in s:
                    d.fault("field_shown", _where(k), "an UNSELECTED field's value is shown")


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


def _admitted(side: Side, window: tuple[str, str] | None) -> bool:
    """R-16 — whether the case's INPUT window admits one side of a row: its DRAWN dates (a
    milestone at its FINISH, whatever its stored start) touch the window, inclusive days. No
    window admits every side. Never the page's ``t0`` / ``t1`` (a padded scale would ask for a
    side the window hides) and never whether a shape was drawn."""
    if window is None:
        return True
    start, finish, milestone = str(side[0])[:10], str(side[1])[:10], side[2]
    if milestone:
        start = finish
    return start <= window[1] and finish >= window[0]


def _d19_slide_pair(d: _Deck) -> None:
    """Compare — every MATCHED row of the case is on exactly ONE page and, where it has both, with
    its ghost (``ghost_x0``) and its current shape (``x0``) on the same placed row.

    R-7 (A177) — a row is the case's row the item IS (``_Deck.row``: its WHOLE identity —
    swimlane, name, CURRENT dates, ``matched`` — never ``(swimlane, name)`` alone): two namesakes
    may sit on different pages, each whole. A row is drawn ONCE; a row the case has ``n`` times
    drawn more than ``n`` times across more than one page is a row drawn apart (``deck``).

    R-16 (A177) — under a date window the product draws NO shape for a side lying wholly outside
    it, and keeps the row (ruling 2026-09-23). So a moved row's placed item must carry the shape
    of each side the CASE'S window admits (:func:`_admitted`, from ``expect.window`` and the
    row's own sides in ``expect.sides``): an admitted side with no shape on the row's placed item
    is ``slide_pair`` here (the row drawn once, that side on no page); the whole row on no page is
    d.4's ``task_missing``. A row whose sides the case does not give (no window, or no entry —
    two entries of one identity that disagree included) has BOTH sides asked for, as before."""
    window = d.expect.window
    sides: dict[Identity, list[tuple[Side, Side]]] = {}
    for item, prior, current in d.expect.sides:
        sides.setdefault(case_identity(item), []).append((prior, current))
    drawn: dict[Identity, list[int]] = {}
    for (k, item, ident), row in zip(d.drawn, d.row, strict=True):
        if row is None or row[4] != "matched" or _get(item, "kind") == "risk":
            continue
        drawn.setdefault(row, []).append(k)
        moved = _get(item, "status") not in ("unchanged", "removed", "new")
        if not (moved and _get(item, "prior_finish") and _get(item, "current_finish")):
            continue
        asks = {(_admitted(p, window), _admitted(c, window)) for p, c in sides.get(row, [])}
        prior_asked, current_asked = asks.pop() if len(asks) == 1 else (True, True)
        if (prior_asked and _get(item, "ghost_x0") is None) or (
            current_asked and _get(item, "x0") is None
        ):
            d.fault("slide_pair", _where(k), f"{ident[1]!r}: ghost and current shape apart")
    for row, pages in drawn.items():
        if len(set(pages)) > 1 and len(pages) > d.want[row]:
            d.fault("slide_pair", "deck", f"{row[1]!r} on pages {sorted({p + 1 for p in pages})}")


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


def _d21_row_order(d: _Deck) -> None:
    """d.21 (LODESTAR 2.9, R-A193-1 and 21) — each swimlane's part of a page reads as a waterfall:
    the FIRST items of its rows, top to bottom, are in the order of the case's finishes, and so are
    the SECOND ones. (The rows as wholes are not: a row's second item may finish after a row under
    it.) A row holds two items at most, and which of them is first is read off where they are
    drawn. A summary with a task of its own there is d.22's."""
    summing = {a for a, _task in d.sums}
    rows: dict[tuple[int, str], dict[int, list[tuple[float, tuple[str, str] | None]]]] = {}
    for (k, item, ident), row in zip(d.drawn, d.row, strict=True):
        if row is None:
            continue
        edges = [_get(item, n) for n in ("x0", "ghost_x0") if _get(item, n) is not None]
        turn = None if row in summing else _turn(item, row)
        rows.setdefault((k, ident[0]), {}).setdefault(int(_get(item, "row", 0)), []).append(
            (float(min(edges, default=math.inf)), turn)
        )
    for (k, lane), held in rows.items():
        for at, on in held.items():
            if len(on) > 2:
                d.fault("row_order", _where(k), f"swimlane {lane!r}, row {at + 1}: {len(on)} items")
        for place, which in enumerate(("first", "second")):
            column = [sorted(held[at])[place][1] for at in sorted(held) if len(held[at]) > place]
            turns = [t for t in column if t is not None]
            if turns != sorted(turns):
                d.fault(
                    "row_order",
                    _where(k),
                    f"swimlane {lane!r}: the {which} items of its rows are not in finish order",
                )


def _d22_summary_below(d: _Deck) -> None:
    """d.22 (LODESTAR 2.9, R-A193-22; the operator, 2026-12-23: a flagged summary may not stand
    below its own tasks) — every task a summary sums, in the summary's swimlane, stands on a lower
    ROW than the summary, or on a later page."""
    at: dict[Identity, list[tuple[int, int]]] = {}
    for (k, item, _ident), row in zip(d.drawn, d.row, strict=True):
        if row is not None:
            at.setdefault(row, []).append((k, int(_get(item, "row", 0))))
    for summary, task in d.sums:
        if summary in at and task in at and max(at[summary]) >= min(at[task]):
            d.fault(
                "summary_below",
                _where(max(at[summary])[0]),
                f"swimlane {summary[0]!r}: {summary[1]!r} is not above its own {task[1]!r}",
            )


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
    _d14_field_shown,
    _d15_link_wrong,
    _d16_headline_count,
    _d17_deck_words,
    _d18_slide_small,
    _d19_slide_pair,
    _d20_slide_minimal,
    _d21_row_order,
    _d22_summary_below,
)


def judge_all(deck: Any, expect: DeckExpect) -> list[DeckFault]:
    """Every fault of the deck, advisories and yielded old-slide faults included."""
    d = _Deck(deck, expect)
    for rule in RULES:
        rule(d)
    return d.out


def judge(deck: Any, expect: DeckExpect, strict: bool = False) -> list[DeckFault]:
    """The deck's faults — ``[]`` is the pass. On the population (``strict=False``) the advisories
    (:data:`ADVISORY_KINDS`) are left out (:func:`advisories` counts them); the twins judge
    ``strict=True``, which fails them too. A yielded old-slide fault (:data:`YIELD_KINDS`, R-8)
    is NEVER returned here, strict or not."""
    found = [f for f in judge_all(deck, expect) if f.kind not in YIELD_KINDS]
    return found if strict else [f for f in found if f.kind not in ADVISORY_KINDS]


def advisories(deck: Any, expect: DeckExpect) -> list[DeckFault]:
    """What is counted and printed on the population, never failed there: the advisories and
    the old slide's own faults a K = 1 deck yields (R-8)."""
    keep = (*ADVISORY_KINDS, *YIELD_KINDS)
    return [f for f in judge_all(deck, expect) if f.kind in keep]


def by_kind(found: Iterable[DeckFault]) -> dict[str, int]:
    """``{kind: count}``, most frequent first."""
    return dict(Counter(f.kind for f in found).most_common())
