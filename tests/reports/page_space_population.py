"""A seeded population of One-Pager lists for the page-space oracle (ADR-0545, D6).

Every list here is SYNTHETIC — words drawn from a fixed vocabulary by a seeded generator; no
row is, or is derived from, an operator's schedule (Law 1). The one list that is not generated
is the product's own template pair (``TEMPLATE_ROWS`` and ``EXAMPLE_PRIOR_ROWS``, the six rows of
the workbook the operator attached on 2026-11-30), read from the product so that it follows the
template wherever the data stage takes it.

The population is deliberately harsher than a typical list, because the operator's sentence is
universal ("nothing flows off the page, nothing overlaps"): long swimlane names (one of exactly
90 characters, single words of exactly 40), all-capitals, dense lists, many swimlanes, items
clustered at the chart's two edges, bars that span the whole timescale, long task names, long
file names (the default title is built from them), renames and swimlane moves between the two
lists of a pair, and prior lists in a different row order.

Each case goes through the REAL intake — a workbook written the way Excel writes one
(``twin_xlsx``), the session's own ``load_list`` / ``load_compare`` / ``load_risks`` /
``edit_links`` actions, and the page's own ``onepager_layout`` / ``onepager_compare_layout`` — so
the title, the subtitle and whatever the intake decides are the product's, not this module's.
The workbook's columns are the product's ``TEMPLATE_HEADER``: five today, six once the template
carries a Unique ID (the generator fills that column from each row's id when the header has it).

Deterministic: a case is a pure function of its index (``random.Random`` seeded with a string,
and only ``random`` / ``randrange`` / ``choice`` / ``shuffle``, whose streams are the same on
every supported Python).

ADR-0546 (LODESTAR 2.3 — stage S0c). The 648 cases above are FROZEN: they are referenced by
index and by ident in thirty places, and ``test_onepager_page_space.py`` pins a digest of their
inputs. What they cannot test is APPENDED under a new seed (:func:`appended_cases` — the second
half of this module): swimlanes taller than a slide, swimlanes just over half a slide, thirty to
sixty one-row swimlanes with two-line names, a pair of lists that differ by one far-dated row, a
time scale of forty years and more, logic links that cross a slide break, comparisons whose
change log overflows its boxes, file names at the cap on a Compare, and lists at the limits of
ruling 4 — and, kept apart because the intake must REFUSE them, lists just past those limits
(:func:`refused_cases`). An expectation now carries the risks and the links too
(:func:`expect`), a deck its own (:func:`deck_expect`), and ONE function asks the product for a
deck the way the operator does (:func:`build_deck`).
"""

from __future__ import annotations

import datetime as dt
import os
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cache, lru_cache
from typing import Any

from reports.deck_oracle import DeckExpect
from reports.page_space_oracle import PAGES, Expect, om
from schedule_forensics.reports import onepager as layout_engine
from schedule_forensics.reports import onepager_compare as compare_engine
from schedule_forensics.reports.onepager_links import LINK_TYPES
from schedule_forensics.reports.onepager_risks import RISK_TEMPLATE_HEADER
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_actions import EXAMPLE_PRIOR_ROWS
from schedule_forensics.web.state import SessionState
from web.onepager_twin import twin_xlsx

N_TIMELINE = 324
N_COMPARE = 324
MB = 8 * 1024 * 1024

#: A swimlane name of exactly 90 characters, and two single words of exactly 40.
LANE_90 = (
    "Integrated Avionics and Flight Software Verification and Validation for the Cruise Stage 2"
)
WORD_40 = ("Electrohydrodynamicmagnetoplasmatronicsy", "INTERCONNECTIVITYSUBSYSTEMQUALIFICATIONS")

_WORDS = (
    "Avionics",
    "Propulsion",
    "Structures",
    "Thermal",
    "Power",
    "Software",
    "Ground",
    "Flight",
    "Mission",
    "Operations",
    "Integration",
    "Verification",
    "Qualification",
    "Assembly",
    "Fabrication",
    "Procurement",
    "Delivery",
    "Checkout",
    "Readiness",
    "Review",
    "Design",
    "Analysis",
    "Test",
    "Campaign",
    "Interface",
    "Subsystem",
    "Vehicle",
    "Payload",
    "Communications",
    "Navigation",
    "Guidance",
    "Control",
    "Telemetry",
    "Harness",
    "Mechanism",
    "Deployment",
    "Vibration",
    "Vacuum",
    "Acoustic",
    "Static",
    "Fire",
    "Rollout",
    "Stacking",
    "Closeout",
    "Certification",
    "Safety",
    "Logistics",
    "Training",
    "Simulation",
    "Rehearsal",
)
_GLUE = ("and", "of", "for", "to", "with", "the")
_CODES = ("PDR", "CDR", "TRR", "SRR", "ORR", "FRR", "SIR", "MRR", "KDP-C", "WBS 1.4.2", "Rev B")
#: Names that carry the typographic keys an operator's paste brings, and awkward kerning pairs.
_TYPOGRAPHIC = (
    "Contractor\u2019s Review (joint)",
    "Phase A \u2013 Concept Study",
    "\u201cHot Fire\u201d Test",
    "P.O. Award / AV-8B Fit Check",
    "T-0 Rehearsal, Wet & Dry",
)

Row = tuple[str, str, str, dt.date, dt.date, str]  # id, swimlane, name, start, finish, complete


@dataclass(frozen=True)
class Case:
    """One slide's inputs. ``rows`` is the (current) list; ``prior`` the prior list of a pair
    (empty on a Timeline case). ``risks`` are ``(swimlane, risk, impact days, probability,
    date)``; ``links`` how many logic links to draw between consecutive linkable rows."""

    ident: str
    kind: str  # "timeline" | "compare"
    traits: tuple[str, ...]
    today: dt.date
    files: tuple[str, ...]
    rows: tuple[Row, ...]
    prior: tuple[Row, ...] = ()
    risks: tuple[tuple[str, str, int, str, dt.date], ...] = ()
    links: int = 0
    #: ADR-0546 — the logic links a case NAMES: ``(predecessor, successor, type)``, the two ends
    #: as indices into ``rows``. Made after the ``links`` random ones, through the same action.
    link_pairs: tuple[tuple[int, int, str], ...] = ()


# ── names ─────────────────────────────────────────────────────────────────────────────────────


def _phrase(rng: random.Random, words: int) -> str:
    out: list[str] = []
    for i in range(words):
        if i and i % 3 == 2 and rng.random() < 0.5:
            out.append(rng.choice(_GLUE))
        out.append(rng.choice(_WORDS))
    return " ".join(out)


def _lane_names(rng: random.Random, n: int, traits: Sequence[str]) -> list[str]:
    names: list[str] = []
    while len(names) < n:
        if "long-lanes" in traits:
            name = _phrase(rng, rng.randrange(5, 11))[:88].rstrip()
        elif "one-word" in traits:
            name = "".join(rng.choice(_WORDS) for _ in range(rng.randrange(2, 4)))
            name = name[: rng.randrange(18, 39)]
        elif "many-lanes" in traits:
            name = _phrase(rng, rng.randrange(1, 5))
        else:
            name = _phrase(rng, rng.randrange(1, 4))
        if rng.random() < 0.15:
            name = f"{name} {rng.choice(_CODES)}"
        if "caps" in traits:
            name = name.upper()
        if _row_id(name, "") not in {_row_id(x, "") for x in names}:
            names.append(name)
    if "long-lanes" in traits:
        names[0] = LANE_90
        if n > 1:
            names[1] = WORD_40[0]
        if n > 2:
            names[2] = WORD_40[1]
    return names


def _task_name(rng: random.Random, traits: Sequence[str]) -> str:
    if "long-tasks" in traits and rng.random() < 0.6:
        name = _phrase(rng, rng.randrange(7, 14))[:110].rstrip()
    elif rng.random() < 0.06:
        name = rng.choice(_TYPOGRAPHIC)
    else:
        name = _phrase(rng, rng.randrange(1, 5))
    if rng.random() < 0.25:
        name = f"{name} {rng.choice(_CODES)}"
    return name.upper() if "caps" in traits else name


def _file_name(rng: random.Random, traits: Sequence[str], stem: str) -> str:
    if "long-files" not in traits:
        return f"{stem}.xlsx"
    words = [stem.replace("-", "_")]
    while len("_".join(words)) < rng.randrange(60, 112):
        words.append(rng.choice(_WORDS))
    return "_".join(words)[:112] + ".xlsx"


# ── one list ──────────────────────────────────────────────────────────────────────────────────

#: The profiles, one per case in turn; each case draws two more traits at random on top.
_PROFILES: tuple[tuple[str, ...], ...] = (
    ("template",),
    ("typical",),
    ("long-lanes",),
    ("one-word",),
    ("caps",),
    ("dense",),
    ("many-lanes",),
    ("edge",),
    ("full-span",),
    ("long-tasks",),
    ("long-files",),
    ("tiny",),
    ("long-lanes", "dense"),
    ("caps", "long-lanes"),
    ("many-lanes", "long-lanes"),
    ("edge", "long-tasks"),
    ("full-span", "long-tasks"),
    ("capacity",),
)
_EXTRA = ("caps", "edge", "full-span", "long-tasks", "long-files", "long-lanes", "risks", "links")


def _shape(rng: random.Random, traits: Sequence[str]) -> tuple[int, int, int]:
    """``(swimlanes, fewest rows per swimlane, most rows per swimlane)``."""
    if "capacity" in traits:
        return rng.randrange(8, 14), 9, 16
    if "dense" in traits:
        return rng.randrange(6, 11), 6, 14
    if "many-lanes" in traits:
        return rng.randrange(18, 47), 1, 3
    if "tiny" in traits:
        return rng.randrange(1, 3), 1, 2
    return rng.randrange(3, 9), 1, 6


def _rows(rng: random.Random, traits: Sequence[str]) -> tuple[list[Row], dt.date, dt.date]:
    n_lanes, low, high = _shape(rng, traits)
    lanes = _lane_names(rng, n_lanes, traits)
    t0 = dt.date(2026, 1, 1) + dt.timedelta(days=rng.randrange(0, 400))
    span = rng.randrange(180, 1100)
    t1 = t0 + dt.timedelta(days=span)
    rows: list[Row] = []
    uid = 100
    for lane in lanes:
        for _ in range(rng.randrange(low, high + 1)):
            uid += rng.randrange(1, 9)
            if "edge" in traits and rng.random() < 0.7:
                near = rng.randrange(0, max(2, span // 25))
                start = t0 + dt.timedelta(days=near if rng.random() < 0.5 else span - near)
            else:
                start = t0 + dt.timedelta(days=rng.randrange(0, span + 1))
            if rng.random() < 0.4:
                finish = start
            else:
                finish = min(t1, start + dt.timedelta(days=rng.randrange(5, 220)))
            if "full-span" in traits and rng.random() < 0.3:
                start, finish = t0, t1
            done = "Complete" if rng.random() < 0.2 else rng.choice(("", "", "In Progress"))
            rows.append((str(uid), lane, _task_name(rng, traits), start, finish, done))
    # the timescale is pinned at both ends, so an edge cluster really is at an edge
    rows[0] = (*rows[0][:3], t0, t0, rows[0][5])
    rows[-1] = (*rows[-1][:3], t1, t1, rows[-1][5])
    return rows, t0, t1


def _today(rng: random.Random, t0: dt.date, t1: dt.date) -> dt.date:
    if rng.random() < 0.12:
        return t0 - dt.timedelta(days=rng.randrange(10, 200))  # no data-date line on the slide
    return t0 + dt.timedelta(days=rng.randrange(0, (t1 - t0).days + 1))


def _risks(
    rng: random.Random, rows: Sequence[Row], t0: dt.date, t1: dt.date
) -> tuple[tuple[str, str, int, str, dt.date], ...]:
    lanes = sorted({r[1] for r in rows})
    out = []
    for _ in range(rng.randrange(2, 6)):
        when = t0 + dt.timedelta(days=rng.randrange(0, (t1 - t0).days + 1))
        name = f"{_phrase(rng, rng.randrange(2, 6))} late"
        prob = rng.choice(("High", "Medium", "Low"))
        out.append((rng.choice(lanes), name, rng.randrange(3, 90), prob, when))
    return tuple(out)


def _traits(rng: random.Random, index: int) -> tuple[str, ...]:
    traits = list(_PROFILES[index % len(_PROFILES)])
    if "template" not in traits:
        for _ in range(2):
            extra = rng.choice(_EXTRA)
            if rng.random() < 0.35 and extra not in traits:
                traits.append(extra)
    return tuple(traits)


def _template_rows(rows: Sequence[Sequence[Any]]) -> tuple[Row, ...]:
    """The product's own template rows as this module's rows — whatever columns they carry
    (five today: swimlane, task, start, finish, complete; six with a Unique ID after column A)."""
    head = [_squash(h) for h in page_timeline.TEMPLATE_HEADER]
    out = []
    for n, cells in enumerate(rows, start=1):
        cell = dict(zip(head, (str(c) for c in cells), strict=True))
        start, finish = _mdy(cell["start"]), _mdy(cell["finish"])
        uid = cell.get("uniqueid", str(n))
        out.append((uid, cell["swimlanename"], cell["task"], start, finish, cell["complete"]))
    return tuple(out)


def _squash(text: str) -> str:
    return "".join(ch for ch in text.casefold() if ch.isalnum())


def _row_id(lane: str, name: str) -> tuple[str, str]:
    """A row's identity in a list without ids, as the product documents it: the swimlane with
    its whitespace removed and its case folded, the name with its whitespace collapsed and its
    case folded."""
    return ("".join(lane.split()).casefold(), " ".join(name.split()).casefold())


def _mdy(text: str) -> dt.date:
    month, day, year = (int(part) for part in text.split("/"))
    return dt.date(year, month, day)


@cache
def timeline_cases() -> tuple[Case, ...]:
    out = []
    for i in range(N_TIMELINE):
        rng = random.Random(f"ADR-0545 timeline {i}")
        traits = _traits(rng, i)
        if "template" in traits:
            rows = list(_template_rows(page_timeline.TEMPLATE_ROWS))
            t0, t1 = min(r[3] for r in rows), max(r[4] for r in rows)
            file = "example-list.xlsx"
        else:
            rows, t0, t1 = _rows(rng, traits)
            file = _file_name(rng, traits, f"list-{i:03d}")
        risks = _risks(rng, rows, t0, t1) if "risks" in traits else ()
        links = rng.randrange(1, 6) if "links" in traits else 0
        ident = f"timeline-{i:03d}-{'+'.join(traits)}"
        today = _today(rng, t0, t1)
        out.append(Case(ident, "timeline", traits, today, (file,), tuple(rows), (), risks, links))
    return tuple(out)


def _prior_of(rng: random.Random, rows: Sequence[Row], traits: Sequence[str]) -> list[Row]:
    """Last month's version of ``rows``: most rows as they are, some slipped or pulled in since,
    some renamed (same id), some in another swimlane, some new since (absent here), and a few
    that have since been removed (present only here)."""
    lanes = sorted({r[1] for r in rows})
    rename = 0.3 if "renames" in traits else 0.05
    out: list[Row] = []
    for uid, lane, name, start, finish, done in rows:
        roll = rng.random()
        if roll < 0.07:
            continue  # NEW in the current list
        if roll < 0.25:  # slipped since: it used to finish (and maybe start) earlier
            by = dt.timedelta(days=rng.randrange(3, 150))
            if start == finish or rng.random() < 0.5 or finish - by < start:
                start -= by
            finish -= by
        elif roll < 0.35:  # pulled in since
            by = dt.timedelta(days=rng.randrange(3, 90))
            start, finish = (start + by, finish + by) if start == finish else (start, finish + by)
        elif roll < 0.4 and start != finish:  # only the start moved
            start = min(finish, start + dt.timedelta(days=rng.randrange(2, 40)))
        if rng.random() < rename:
            name = _task_name(rng, traits)
        if rng.random() < (0.12 if "renames" in traits else 0.02) and len(lanes) > 1:
            lane = rng.choice([x for x in lanes if x != lane])
        if done == "Complete" and rng.random() < 0.3:
            done = "In Progress"
        out.append((uid, lane, name, start, finish, done))
    for n in range(rng.randrange(0, 1 + max(1, len(rows) // 12))):
        base = rows[rng.randrange(len(rows))]
        gone = (f"R{n}{base[0]}", base[1], _task_name(rng, traits), base[3], base[4], "")
        out.append(gone)  # REMOVED since
    if "reordered" in traits:
        rng.shuffle(out)
    return out


@cache
def compare_cases() -> tuple[Case, ...]:
    out = []
    for i in range(N_COMPARE):
        rng = random.Random(f"ADR-0545 compare {i}")
        traits = _traits(rng, i)
        if "template" in traits:
            rows = list(_template_rows(page_timeline.TEMPLATE_ROWS))
            prior = list(_template_rows(EXAMPLE_PRIOR_ROWS))
            t0, t1 = min(r[3] for r in rows), max(r[4] for r in rows)
            files: tuple[str, ...] = ("example-prior.xlsx", "example-current.xlsx")
        else:
            traits = (*traits, *(t for t in ("renames", "reordered") if rng.random() < 0.4))
            rows, t0, t1 = _rows(rng, traits)
            prior = _prior_of(rng, rows, traits)
            files = (
                _file_name(rng, traits, f"prior-{i:03d}"),
                _file_name(rng, traits, f"current-{i:03d}"),
            )
        risks = _risks(rng, rows, t0, t1) if "risks" in traits else ()
        links = rng.randrange(1, 6) if "links" in traits else 0
        ident = f"compare-{i:03d}-{'+'.join(traits)}"
        today = _today(rng, t0, t1)
        out.append(
            Case(ident, "compare", traits, today, files, tuple(rows), tuple(prior), risks, links)
        )
    return tuple(out)


# ── through the real intake ───────────────────────────────────────────────────────────────────


def has_uid_column() -> bool:
    """Whether the product's template carries a Unique-ID column (ADR-0545, D1)."""
    return "uniqueid" in [_squash(h) for h in page_timeline.TEMPLATE_HEADER]


def workbook(rows: Sequence[Row]) -> bytes:
    """``rows`` as a workbook in the product's own template columns, dates as ``m/d/yyyy``."""
    head = tuple(page_timeline.TEMPLATE_HEADER)
    lines: list[tuple[object, ...]] = [head]
    for uid, lane, name, start, finish, done in rows:
        cell = {
            "swimlanename": lane,
            "uniqueid": uid,
            "task": name,
            "start": f"{start.month}/{start.day}/{start.year}",
            "finish": f"{finish.month}/{finish.day}/{finish.year}",
            "complete": done,
        }
        lines.append(tuple(cell[_squash(h)] for h in head))
    return twin_xlsx(lines)


def _risk_workbook(risks: Sequence[tuple[str, str, int, str, dt.date]]) -> bytes:
    lines: list[tuple[object, ...]] = [tuple(RISK_TEMPLATE_HEADER)]
    for lane, name, days, prob, when in risks:
        lines.append((lane, name, days, prob, f"{when.month}/{when.day}/{when.year}"))
    return twin_xlsx(lines)


def _add_links(st: Any, page: str, keys: Sequence[str], rng: random.Random, n: int) -> None:
    """``n`` logic links between rows in sheet order (so no cycle), through the page's action."""
    for _ in range(n):
        if len(keys) < 2:
            return
        a = rng.randrange(0, len(keys) - 1)
        b = rng.randrange(a + 1, len(keys))
        act.edit_links(st, page, "add", keys[a], keys[b], rng.choice(LINK_TYPES))


def session(case: Case) -> Any:
    """The session a browser would be in after uploading ``case``'s workbook(s), its register
    and drawing its links — every step through the product's own action."""
    st = SessionState()
    rng = random.Random(f"ADR-0545 links {case.ident}")
    if case.kind == "timeline":
        act.load_list(st, case.files[0], workbook(case.rows), max_bytes=MB)
        assert st.onepager is not None and not st.onepager_is_error, (case.ident, st.onepager_msg)
        page = "onepager"
        keys = [key for key, _label, _row in page_timeline.linkable_items(st)]
    else:
        act.load_compare(st, "prior", case.files[0], workbook(case.prior), max_bytes=MB)
        act.load_compare(st, "current", case.files[1], workbook(case.rows), max_bytes=MB)
        loaded = st.onepager_prior is not None and st.onepager_current is not None
        assert loaded and not st.onepager_compare_is_error, (case.ident, st.onepager_compare_msg)
        page = "compare"
        keys = [key for key, _label, _row in page_compare.linkable_rows(st)]
    if case.risks:
        act.load_risks(st, page, "risks.xlsx", _risk_workbook(case.risks), max_bytes=MB)
        assert st.onepager_risks is not None, case.ident
    _add_links(st, page, keys, rng, case.links)
    _add_link_pairs(st, page, case)
    return st


def _add_link_pairs(st: Any, page: str, case: Case) -> None:
    """The links ``case`` NAMES (ADR-0546), each through the page's own action — and each must
    be TAKEN: a designed link the product refuses would leave the case short of what it was
    added for, silently. A row's end is found by its sheet row (row 1 is the header)."""
    if not case.link_pairs:
        return
    compare = case.kind == "compare"
    linkable = page_compare.linkable_rows(st) if compare else page_timeline.linkable_items(st)
    key_of = {row: key for key, _label, row in linkable}
    for a, b, kind in case.link_pairs:
        act.edit_links(st, page, "add", key_of[a + 2], key_of[b + 2], kind)
        refused = st.onepager_compare_links_is_error if compare else st.onepager_links_is_error
        said = st.onepager_compare_links_msg if compare else st.onepager_links_msg
        assert not refused, (case.ident, a, b, kind, said)


#: The session attribute that carries each page's size setting (ADR-0546: the names the contract
#: fixes), and the size a session that never set one is on.
PAGE_SIZE_ATTR = {"timeline": "onepager_page_size", "compare": "onepager_compare_page_size"}
DEFAULT_PAGE = "16x9"


def expect(case: Case, st: Any, page: str = DEFAULT_PAGE) -> Expect:
    """What ``case``'s own rows say the slide must show — from the rows this module wrote, not
    from what the product read back — on the ``page`` that was asked for (a name of the
    oracle's ``PAGES``; never read back from the layout). On a pair: every current row, and
    every prior row the current list no longer has (by Unique ID when the template carries one,
    else by swimlane and name — the product's own identity for a list without ids). Since
    ADR-0546 it states the case's RISKS and the session's logic LINKS as well: a slide that
    lost one is ``risk_missing`` / ``link_missing``, where the oracle used to be blind."""
    items, title = asked_rows(case), asked_title(case, st)
    lanes = tuple(lane for lane, _n in items)
    return Expect(
        lanes, items, title, page=PAGES[page], risks=asked_risks(case), links=asked_links(case, st)
    )


def asked_rows(case: Case) -> tuple[tuple[str, str], ...]:
    """Every row ``case`` asks a slide (or a deck) to draw, as ``(swimlane, name)`` in the
    list's own order — on a pair: every current row, then every prior row the current list no
    longer has."""
    if case.kind == "timeline":
        return tuple((lane, name) for _uid, lane, name, *_rest in case.rows)
    if has_uid_column():
        have = {uid for uid, *_rest in case.rows}
        gone = [r for r in case.prior if r[0] not in have]
    else:
        seen = {_row_id(lane, name) for _uid, lane, name, *_rest in case.rows}
        gone = [r for r in case.prior if _row_id(r[1], r[2]) not in seen]
    return tuple((lane, name) for _uid, lane, name, *_rest in (*case.rows, *gone))


def asked_title(case: Case, st: Any) -> str:
    """The slide's title as the page words it for this session (the operator typed none)."""
    if case.kind == "timeline":
        return page_timeline.onepager_title(st)
    return page_compare.onepager_compare_title(st)


def asked_risks(case: Case) -> tuple[tuple[str, str], ...]:
    """Every risk of ``case``'s register, as ``(swimlane, name)`` — from the rows this module
    wrote into the register's workbook. Each is dated inside the list's own span and stands in
    one of its swimlanes, so each must be drawn."""
    return tuple((lane, name) for lane, name, *_rest in case.risks)


def asked_links(case: Case, st: Any) -> tuple[tuple[str, str, str], ...]:
    """The operator's logic links in the order made, as ``(pred key, succ key, type)`` — the
    SESSION's record of them (what the page's own "Logic links" table lists), never what a
    layout drew. A link's NUMBER is its place here, from 1."""
    made = st.onepager_compare_links if case.kind == "compare" else st.onepager_links
    return tuple((ln.pred, ln.succ, ln.kind) for ln in made)


def build(case: Case, page: str = DEFAULT_PAGE) -> tuple[Any, Expect]:
    """``(layout, expectation)`` for one case, laid out by the page's own function. A ``page``
    other than the default is ASKED FOR the way the operator asks: the session's page-size
    setting is set before the page's seam is called — nothing else tells the layout."""
    st = session(case)
    if page != DEFAULT_PAGE:
        setattr(st, PAGE_SIZE_ATTR[case.kind], page)
    layout: Callable[..., Any] = page_timeline.onepager_layout
    if case.kind == "compare":
        layout = page_compare.onepager_compare_layout
    lay = layout(st, case.today)
    assert lay is not None, case.ident
    return lay, expect(case, st, page)


# ══ ADR-0546 (LODESTAR 2.3, stage S0c): what the 648 cannot test — APPENDED under a new seed ═══
#
# Nothing above this line moves: the first 648 cases are a pure function of the ADR-0545 seeds
# and ``_PROFILES`` is keyed by their index. Everything below is seeded "ADR-0546 <name>", each
# list built for ONE thing a deck must get right and named for it — and each is PROVEN, by a
# test and on the tree LODESTAR 2.2 shipped, to reach what it was added for.

SEED_0546 = "ADR-0546"
#: The floor is a PAIR (the contract's A6 / D2): rows at least this far apart, labels this size.
ROW_FLOOR, LABEL_FLOOR = 10.5, 7.0
#: What ONE swimlane fills at that pair (A6): the rows of a 16:9 slide, and of an 11 x 17 page.
ROWS_A_SLIDE: dict[str, int] = {"16x9": 39, "11x17": 63}
#: Ruling 4 — the longest swimlane name and the longest item name (a task's, a milestone's, a
#: risk's) the intake takes. One character more and the list is REFUSED, by name.
LANE_NAME_LIMIT, ITEM_NAME_LIMIT = 500, 1000
#: The widest LETTER of every face a name or a label is set in (0.89 to 0.95 em: measured in
#: the advance tables) — "the widest glyphs; one unbroken word" of ruling 4's worst case.
WIDEST = "W"
#: The longest file name the page carries (the intake's cap, said at upload).
FILE_NAME_CAP = 120
#: A swimlane name's line in the WIDEST name column, in points at any size: the column ends
#: 210, begins 14, the text starts 7 in, its cell ends 1 short and the wrap 2 inside that.
NAME_ROOM = 186.0
#: Per ``years`` case, the pages on which EVERY year band holds its own label (a year label is
#: 20 pt of 7-pt type): there every year is labelled; on the other page — and on both for a
#: case not listed — a middle band is narrower than its label, and ruling 6's tier labels
#: every k-th year. Measured by the page-space module's proof of the family.
YEARS_THAT_FIT: dict[tuple[str, int], tuple[str, ...]] = {
    ("timeline", 40): ("16x9", "11x17"),
    ("timeline", 44): ("11x17",),
    ("compare", 38): ("11x17",),
    ("compare", 40): ("11x17",),
}
#: What each appended family was added for — the claim its proof holds it to.
ADDED_FOR: dict[str, str] = {
    "tall": "a swimlane of more rows than one slide holds at the floor pair: it must be SPLIT",
    "half": "swimlanes just over half a slide: no two share one, each fits an empty one",
    "one-row": "30 to 60 swimlanes of ONE row whose names need two lines at 7 pt",
    "far-row": "a pair of lists that differ by one row, dated far past (or inside) the span",
    "years": "a time scale of 40 years and more: a middle year band narrower than its label",
    "links": "logic links whose two ends no one slide can hold",
    "log": "a comparison whose change log overflows its CHANGE SUMMARY boxes (or does not)",
    "files": "both file names of a Compare at the 120-character cap, on a deck",
    "limits": "a list AT ruling 4's limits: a 500-character swimlane name, a 1,000-character item",
}

_T0 = dt.date(2026, 1, 5)


def _days(n: int) -> dt.timedelta:
    return dt.timedelta(days=n)


class _Sheet:
    """A list under construction: a seeded generator, a running Unique ID, rows in sheet order."""

    def __init__(self, name: str, uid: int = 1000) -> None:
        self.rng = random.Random(f"{SEED_0546} {name}")
        self.rows: list[Row] = []
        self.uid = uid

    def add(self, lane: str, name: str, start: dt.date, finish: dt.date, done: str = "") -> int:
        """One row; returns its index in the sheet (what a named link refers to)."""
        self.uid += 1
        self.rows.append((str(self.uid), lane, name, start, finish, done))
        return len(self.rows) - 1

    def stack(self, lane: str, n: int, t0: dt.date, t1: dt.date, *, whole: bool = True) -> None:
        """``n`` activities of ``lane`` that ALL cover the middle day of ``t0 .. t1`` — no two of
        them can share a row at any label size, so the swimlane has at least ``n`` rows on any
        slide. ``whole``: each spans ``t0 .. t1`` exactly (its label stands inside its bar, and
        the swimlane has exactly ``n`` rows); else each begins before and ends after that day
        by its own draw, under a longer name."""
        mid = t0 + (t1 - t0) // 2
        half = (mid - t0).days
        for i in range(n):
            if whole:
                self.add(lane, f"Build {i + 1}", t0, t1)
                continue
            start = t0 + _days(self.rng.randrange(0, half))
            finish = mid + _days(self.rng.randrange(1, half + 1))
            name = f"{_phrase(self.rng, self.rng.randrange(1, 4))} {i + 1}"
            self.add(lane, name, start, min(finish, t1))

    def scatter(
        self, lane: str, n: int, t0: dt.date, t1: dt.date, traits: Sequence[str] = ()
    ) -> None:
        """``n`` rows of ``lane`` as the ADR-0545 generator draws them: a milestone four times
        in ten, else an activity of 5 to 219 days, anywhere in ``t0 .. t1``."""
        span = (t1 - t0).days
        for _ in range(n):
            start = t0 + _days(self.rng.randrange(0, span + 1))
            finish = start
            if self.rng.random() >= 0.4:
                finish = min(t1, start + _days(self.rng.randrange(5, 220)))
            done = "Complete" if self.rng.random() < 0.2 else self.rng.choice(("", "In Progress"))
            self.add(lane, _task_name(self.rng, traits), start, finish, done)

    def spread(self, lane: str, n: int, t0: dt.date, t1: dt.date, word: str = "Review") -> None:
        """``n`` milestones of ``lane`` evenly spaced over ``t0 .. t1`` (many to a row)."""
        span = (t1 - t0).days
        for i in range(n):
            when = t0 + _days(round((i + 0.5) * span / n))
            self.add(lane, f"{word} {i + 1}", when, when)


def _earlier(
    rng: random.Random, rows: Sequence[Row], share: float = 1.0, most: int = 60
) -> tuple[Row, ...]:
    """Last month's version of ``rows``: ``share`` of them ended 3 to ``most`` days EARLIER
    (each has slipped since) — a milestone, or an activity too short to shorten, stood earlier
    whole; the others are as they are. Same Unique IDs, same names, same order."""
    out: list[Row] = []
    for uid, lane, name, start, finish, done in rows:
        if rng.random() < share:
            by = _days(rng.randrange(3, most + 1))
            if (finish - start).days > most + 1:
                finish -= by
            else:
                start, finish = start - by, finish - by
        out.append((uid, lane, name, start, finish, done))
    return tuple(out)


def _two_line_name(rng: random.Random, taken: set[str]) -> str:
    """A swimlane name of whole words that needs TWO lines at 7 pt in the widest name column:
    1.15 to 1.6 lines wide in the wider of the two faces a name is set in, no word a third of
    a line — so a greedy wrap ends on the second line, and no column holds it on one."""
    while True:
        name = _phrase(rng, rng.randrange(5, 9))
        wide = max(om.text_width(name, LABEL_FLOOR, face) for face in (om.SANS_600, _BOLD))
        word = max(
            om.text_width(w, LABEL_FLOOR, face)
            for w in name.split()
            for face in (om.SANS_600, _BOLD)
        )
        fits = 1.15 * NAME_ROOM <= wide <= 1.6 * NAME_ROOM and word <= NAME_ROOM / 3
        if fits and _row_id(name, "") not in taken:
            taken.add(_row_id(name, ""))
            return name


_BOLD = om.HELVETICA_BOLD


def _worded(rng: random.Random, length: int) -> str:
    """A phrase of whole words, exactly ``length`` characters long (it ends on a letter)."""
    words: list[str] = []
    while len(" ".join(words)) < length:
        words.append(rng.choice(_WORDS))
    text = " ".join(words)[:length]
    return text if not text.endswith(" ") else f"{text[:-1]}s"


def _capped_file(stem: str, *, one_word: bool) -> str:
    """A file name of exactly :data:`FILE_NAME_CAP` characters: words joined by underscores
    (the title turns them into spaces), or ONE unbroken word."""
    body = FILE_NAME_CAP - len(".xlsx")
    if one_word:
        return (stem + "Qualification" * 12)[:body] + ".xlsx"
    words = [stem]
    rng = random.Random(f"{SEED_0546} file {stem}")
    while len("_".join(words)) < body:
        words.append(rng.choice(_WORDS))
    name = "_".join(words)[:body]
    return (name if not name.endswith("_") else f"{name[:-1]}s") + ".xlsx"


def stack_of(case: Case, lane: str) -> int:
    """The most rows of one swimlane of ``case`` that cover ONE day (the current list's). No
    two of them can share a row — whatever the label size, the page or the planner — so the
    swimlane has at least this many rows on any deck: a bound read off the list alone."""
    edges: list[tuple[dt.date, int]] = []
    for _uid, name, _task, start, finish, _done in case.rows:
        if name == lane:
            edges += [(start, 1), (finish + _days(1), -1)]
    most = now = 0
    for _day, step in sorted(edges):
        now += step
        most = max(most, now)
    return most


def lanes_of(case: Case) -> tuple[str, ...]:
    """The swimlanes of ``case`` in the list's own order (first seen)."""
    return tuple(dict.fromkeys(lane for _uid, lane, *_rest in case.rows))


def rows_between(case: Case, a: int, b: int) -> int:
    """How many rows AT LEAST stand between rows ``a`` and ``b`` of ``case`` on any deck: the
    stacks (:func:`stack_of`) of the swimlanes strictly between theirs, in the list's order. A
    deck keeps that order and a slide holds :data:`ROWS_A_SLIDE` rows at most — more than that
    between two rows, and no one slide holds both."""
    order = lanes_of(case)
    first, last = sorted((order.index(case.rows[a][1]), order.index(case.rows[b][1])))
    return sum(stack_of(case, lane) for lane in order[first + 1 : last])


def _appended() -> list[Case]:
    out: list[Case] = []
    count = {"timeline": 0, "compare": 0}

    def case(
        kind: str,
        family: str,
        variant: str,
        sheet: _Sheet,
        *,
        prior: Sequence[Row] | None = None,
        today: dt.date | None = None,
        files: tuple[str, ...] | None = None,
        risks: tuple[tuple[str, str, int, str, dt.date], ...] = (),
        links: int = 0,
        link_pairs: tuple[tuple[int, int, str], ...] = (),
    ) -> Case:
        n = count[kind]
        count[kind] += 1
        stem = f"{family}-{variant}"
        if files is None:
            files = (f"{stem}.xlsx",)
            if kind == "compare":
                files = (f"prior-{stem}.xlsx", f"current-{stem}.xlsx")
        if kind == "compare" and prior is None:
            prior = _earlier(sheet.rng, sheet.rows)
        made = Case(
            f"{kind}-A{n:02d}-{stem}",
            kind,
            (family, variant),
            _T0 + _days(200) if today is None else today,
            files,
            tuple(sheet.rows),
            tuple(prior or ()),
            risks,
            links,
            link_pairs,
        )
        out.append(made)
        return made

    year = _T0 + _days(364)
    two = _T0 + _days(729)

    # ── tall: swimlanes of 39 (the last that fits), 40, 63 (the last on 11 x 17), 64 … 200 rows ──
    for rows in (39, 40, 63, 64, 150, 200):
        sheet = _Sheet(f"stack {rows}")
        sheet.stack("Integration", rows, _T0, two)
        case("timeline", "tall", f"stack-{rows}", sheet)
    sheet = _Sheet("tall between")
    sheet.scatter("Flight Software", 12, _T0, two)
    sheet.stack("Integration and Test", 120, _T0, two, whole=False)
    sheet.scatter("Ground Systems", 9, _T0, two)
    case("timeline", "tall", "between-120", sheet)
    sheet = _Sheet("tall mixed")
    sheet.scatter("Avionics", 6, _T0, two)
    sheet.stack("Vehicle Assembly", 45, _T0, two, whole=False)
    sheet.scatter("Vehicle Assembly", 60, _T0, two, ("long-tasks",))
    sheet.scatter("Range Safety", 5, _T0, two)
    case("timeline", "tall", "mixed-105", sheet)
    sheet = _Sheet("tall two")
    sheet.stack("Propulsion Qualification", 41, _T0, two, whole=False)
    sheet.stack("Structures Qualification", 79, _T0, two, whole=False)
    case("timeline", "tall", "two-41-79", sheet)
    sheet = _Sheet("tall risks links")
    sheet.scatter("Mission Operations", 7, _T0, two)
    sheet.stack("Payload Integration", 60, _T0, two, whole=False)
    sheet.scatter("Launch Site", 8, _T0, two)
    risks = tuple(
        (lane, f"{_phrase(sheet.rng, 3)} late", 5 + 9 * i, prob, _T0 + _days(90 + 130 * i))
        for i, (lane, prob) in enumerate(
            (
                ("Payload Integration", "High"),
                ("Payload Integration", "Low"),
                ("Launch Site", "Medium"),
                ("Mission Operations", "High"),
            )
        )
    )
    case("timeline", "tall", "risks-links-60", sheet, risks=risks, links=4)
    for rows in (40, 80, 200):
        sheet = _Sheet(f"compare stack {rows}")
        sheet.scatter("Flight Software", 5, _T0, two)
        sheet.stack("Integration", rows, _T0, two)
        case("compare", "tall", f"stack-{rows}", sheet)

    # ── half: swimlanes just over half a slide (20, 21 rows) and half an 11 x 17 page (33) ──
    for lanes, rows in ((3, 20), (4, 21), (3, 33)):
        sheet = _Sheet(f"half {lanes}x{rows}")
        for i in range(lanes):
            sheet.stack(f"Stage {i + 1} Assembly", rows, _T0, two)
        case("timeline", "half", f"{lanes}x{rows}", sheet)
    sheet = _Sheet("compare half 3x20")
    for i in range(3):
        sheet.stack(f"Stage {i + 1} Assembly", 20, _T0, two)
    case("compare", "half", "3x20", sheet)

    # ── one-row: 30 to 60 swimlanes of one row each, every name two lines at 7 pt ──
    for kind, lanes in (
        ("timeline", 30),
        ("timeline", 45),
        ("timeline", 57),
        ("timeline", 60),
        ("compare", 40),
    ):
        sheet = _Sheet(f"{kind} one-row {lanes}")
        taken: set[str] = set()
        for i in range(lanes):
            start = _T0 + _days(sheet.rng.randrange(0, 700))
            finish = start if i % 2 else start + _days(sheet.rng.randrange(20, 160))
            name = _task_name(sheet.rng, ())
            sheet.add(_two_line_name(sheet.rng, taken), name, start, finish)
        case(kind, "one-row", str(lanes), sheet)

    # ── far-row: one list, the same list and a row a year past its end, and a row inside it ──
    def base() -> _Sheet:
        sheet = _Sheet("far-row base")
        for i in range(7):
            sheet.scatter(f"{_phrase(sheet.rng, 2)} {i + 1}", 9 + i, _T0, year)
        return sheet

    sheet = base()
    case("timeline", "far-row", "base", sheet)
    sheet = base()
    late = max(row[4] for row in sheet.rows) + _days(400)
    sheet.add(sheet.rows[-1][1], "Final Acceptance Review", late, late)
    case("timeline", "far-row", "plus-one-far", sheet)
    sheet = base()
    inside = _T0 + _days(180)
    sheet.add(sheet.rows[-1][1], "Final Acceptance Review", inside, inside)
    case("timeline", "far-row", "plus-one-inside", sheet)

    # ── years: 40 (the contract's), 60 and 90 years of time scale, a row in every third year ──
    def years_case(kind: str, years: int) -> None:
        sheet = _Sheet(f"{kind} years {years}")
        first, last = dt.date(2026, 1, 1), dt.date(2026 + years, 1, 1) - _days(1)
        sheet.add("Program Reviews", "Authority to Proceed", first, first)
        for i in range(1, years, 3):
            when = dt.date(2026 + i, 1 + sheet.rng.randrange(0, 12), 1 + sheet.rng.randrange(0, 28))
            lane = ("Program Reviews", "Flight Units", "Ground Segment")[i % 3]
            end = when if i % 2 else when + _days(sheet.rng.randrange(200, 900))
            sheet.add(lane, _task_name(sheet.rng, ()), when, min(end, last))
        sheet.add("Ground Segment", "Program Closeout", last, last)
        case(kind, "years", str(years), sheet, today=dt.date(2026 + years // 2, 6, 15))

    for kind, years in (
        ("timeline", 40),
        ("timeline", 60),
        ("timeline", 90),
        ("compare", 40),
        ("compare", 60),
    ):
        years_case(kind, years)

    # ── links: two small swimlanes with 45 (16:9) or 70 (11 x 17) stacked rows between them ──
    for kind, between in (("timeline", 45), ("timeline", 70), ("compare", 45)):
        sheet = _Sheet(f"{kind} links {between}")
        a = [sheet.add("Design Authority", f"Design Review {i + 1}", year, year) for i in range(3)]
        mark = len(sheet.rows)
        sheet.stack("Manufacturing", between, _T0, two)
        b = list(range(mark, mark + between))
        c = [sheet.add("Launch Campaign", f"Readiness Review {i + 1}", two, two) for i in range(3)]
        pairs = (
            (a[0], c[0], "FS"),  # crosses: `between` stacked rows stand between its ends
            (a[1], c[1], "SS"),  # a second crossing link, another type
            (c[2], a[2], "FF"),  # and one that runs BACK across the break
            (a[0], a[1], "FS"),  # both ends in one small swimlane
            (b[0], b[1], "SF"),  # both ends in the tall swimlane
            (a[2], b[between // 2], "FS"),  # into the middle of the tall swimlane
        )
        case(kind, "links", f"cross-{between}", sheet, link_pairs=pairs)
    sheet = _Sheet("links in split")
    sheet.stack("Integration", 100, _T0, two, whole=False)
    case("timeline", "links", "in-split-100", sheet, links=8)

    # ── log: change logs that overflow their boxes (and the two that must not) ──
    sheet = _Sheet("log 160")
    sheet.spread("Verification Events", 160, _T0, two)
    case("compare", "log", "one-lane-160", sheet)
    sheet = _Sheet("log 3x60")
    for name in ("Avionics Reviews", "Propulsion Reviews", "Structures Reviews"):
        sheet.spread(name, 60, _T0, two)
    case("compare", "log", "3x60", sheet)
    sheet = _Sheet("log renames")
    traits = ("long-tasks", "renames", "reordered")
    for i in range(6):
        sheet.scatter(f"{_phrase(sheet.rng, 2)} Team {i + 1}", 14, _T0, two, traits)
    case("compare", "log", "renames", sheet, prior=_prior_of(sheet.rng, sheet.rows, traits))
    sheet = _Sheet("log split")
    sheet.stack("Integration and Test", 80, _T0, two, whole=False)
    sheet.scatter("Launch Site", 6, _T0, two)
    case("compare", "log", "split-80", sheet)
    sheet = _Sheet("log none")
    for name in ("Avionics", "Propulsion", "Structures"):
        sheet.scatter(name, 8, _T0, two)
    case("compare", "log", "none", sheet, prior=tuple(sheet.rows))
    sheet = _Sheet("log fits")
    for name in ("Avionics", "Propulsion", "Structures"):
        sheet.stack(name, 10, _T0, two)
    case("compare", "log", "fits", sheet, prior=_earlier(sheet.rng, sheet.rows, share=0.1))
    sheet = _Sheet("log removed")
    for name in ("Avionics", "Propulsion", "Structures"):
        sheet.scatter(name, 18, _T0, two)
    kept = [row for i, row in enumerate(sheet.rows) if i % 3]  # a third of the rows are NEW
    gone = [
        (f"R{i}", row[1], f"{_task_name(sheet.rng, ())} (cancelled)", row[3], row[4], "")
        for i, row in enumerate(sheet.rows[::2])
    ]
    case("compare", "log", "new-and-removed", sheet, prior=(*kept, *gone))

    # ── files: both names at the cap, on a list that takes several slides ──
    for variant, one_word in (("words", False), ("one-word", True)):
        sheet = _Sheet(f"files {variant}")
        for i in range(8):
            sheet.scatter(f"{_phrase(sheet.rng, 2)} {i + 1}", 12, _T0, two)
        files = (
            _capped_file("prior", one_word=one_word),
            _capped_file("current", one_word=one_word),
        )
        case("compare", "files", f"120-{variant}", sheet, files=files)

    # ── limits: a list AT ruling 4's limits, the long-named swimlane itself split ──
    for kind in ("timeline", "compare"):
        sheet = _Sheet(f"{kind} limits widest")
        lane = WIDEST * LANE_NAME_LIMIT
        sheet.add(lane, WIDEST * ITEM_NAME_LIMIT, year, year)
        sheet.stack(lane, 45, _T0, two)
        sheet.scatter("Launch Site", 4, _T0, two)
        case(kind, "limits", "widest", sheet)
        sheet = _Sheet(f"{kind} limits words")
        lane = _worded(sheet.rng, LANE_NAME_LIMIT)
        sheet.add(lane, _worded(sheet.rng, ITEM_NAME_LIMIT), year, year)
        sheet.scatter(lane, 6, _T0, two)
        sheet.scatter("Launch Site", 4, _T0, two)
        risk = ((lane, _worded(sheet.rng, ITEM_NAME_LIMIT), 12, "High", year + _days(60)),)
        case(kind, "limits", "words", sheet, risks=risk)

    # ── years, added last (no ident above moves): year bands BETWEEN 18 and 20 pt on a 16:9
    # slide — wider than the 18 pt LODESTAR 2.2 asks before it writes a year, narrower than
    # the 20 pt the year takes: 2.2 writes every one of them on its neighbour ──
    years_case("timeline", 44)
    years_case("compare", 38)
    return out


@cache
def appended_cases() -> tuple[Case, ...]:
    """The ADR-0546 cases, in a fixed order: what the first 648 cannot test."""
    return tuple(_appended())


def appended(family: str, kind: str | None = None) -> tuple[Case, ...]:
    """The appended cases of one family (:data:`ADDED_FOR`), of one page kind when given."""
    assert family in ADDED_FOR, family
    return tuple(c for c in appended_cases() if c.traits[0] == family and kind in (None, c.kind))


def named(ident: str) -> Case:
    """One case of the whole population by its ident (or the start of it)."""
    every = (*timeline_cases(), *compare_cases(), *appended_cases())
    found = [c for c in every if c.ident == ident]
    found = found or [c for c in every if c.ident.startswith(ident)]
    assert len(found) == 1, (ident, [c.ident for c in found])
    return found[0]


# ── the lists the intake must REFUSE (ruling 4): one character past a limit ───────────────────


@dataclass(frozen=True)
class Refusal:
    """A list one character past one of ruling 4's limits: ``slot`` is the upload that must be
    refused (``list`` | ``prior`` | ``current`` | ``risks``), ``cell`` the cell that holds the
    name too long (column letter and sheet row), ``length`` its length and ``limit`` the
    limit it passes. ``case`` is otherwise a list the intake takes."""

    ident: str
    slot: str
    what: str  # "swimlane" | "item" | "risk"
    cell: str
    length: int
    limit: int
    case: Case


def _column(header: Sequence[str], name: str) -> str:
    return chr(ord("A") + [_squash(h) for h in header].index(name))


@cache
def refused_cases() -> tuple[Refusal, ...]:
    """Four lists, each ONE character past a limit in ONE cell — never the first data row, so
    the cell a refusal names is not the one a careless message would."""
    out: list[Refusal] = []
    head = page_timeline.TEMPLATE_HEADER

    def sheet(name: str) -> _Sheet:
        made = _Sheet(f"refused {name}")
        made.scatter("Avionics", 3, _T0, _T0 + _days(300))
        return made

    def case(kind: str, name: str, made: _Sheet, risks: Any = ()) -> Case:
        files = ("past.xlsx",) if kind == "timeline" else ("prior-past.xlsx", "current-past.xlsx")
        prior = tuple(made.rows[:3]) if kind == "compare" else ()
        ident = f"{kind}-refused-{name}"
        return Case(ident, kind, ("refused", name), _T0, files, tuple(made.rows), prior, risks)

    made = sheet("swimlane")
    at = made.add(WIDEST * (LANE_NAME_LIMIT + 1), "Fit Check", _T0, _T0)
    cell = f"{_column(head, 'swimlanename')}{at + 2}"
    one = case("timeline", "swimlane-501", made)
    out.append(
        Refusal(one.ident, "list", "swimlane", cell, LANE_NAME_LIMIT + 1, LANE_NAME_LIMIT, one)
    )

    made = sheet("item")
    at = made.add("Avionics", WIDEST * (ITEM_NAME_LIMIT + 1), _T0, _T0)
    cell = f"{_column(head, 'task')}{at + 2}"
    one = case("timeline", "item-1001", made)
    out.append(Refusal(one.ident, "list", "item", cell, ITEM_NAME_LIMIT + 1, ITEM_NAME_LIMIT, one))

    made = sheet("compare item")
    at = made.add("Avionics", _worded(made.rng, ITEM_NAME_LIMIT + 1), _T0, _T0)
    cell = f"{_column(head, 'task')}{at + 2}"
    one = case("compare", "current-item-1001", made)
    out.append(
        Refusal(one.ident, "current", "item", cell, ITEM_NAME_LIMIT + 1, ITEM_NAME_LIMIT, one)
    )

    made = sheet("risk")
    risks = (
        ("Avionics", "Vendor late", 10, "High", _T0 + _days(30)),
        ("Avionics", _worded(made.rng, ITEM_NAME_LIMIT + 1), 10, "Low", _T0 + _days(60)),
    )
    names = [_squash(h) for h in RISK_TEMPLATE_HEADER]
    column = next(i for i, h in enumerate(names) if "risk" in h and "swimlane" not in h)
    cell = f"{chr(ord('A') + column)}3"
    one = case("timeline", "risk-1001", made, risks)
    out.append(Refusal(one.ident, "risks", "risk", cell, ITEM_NAME_LIMIT + 1, ITEM_NAME_LIMIT, one))
    return tuple(out)


def upload(ref: Refusal) -> tuple[Any, bool, str]:
    """Upload a list the intake must refuse, the way the operator would — every other upload
    of the case first — and return ``(session, refused, message)``: whether the slot said it
    was an error, and its one-shot message."""
    st = SessionState()
    case = ref.case
    if case.kind == "timeline":
        act.load_list(st, case.files[0], workbook(case.rows), max_bytes=MB)
        said = (st.onepager_is_error, st.onepager_msg)
        if ref.slot == "risks":
            act.load_risks(st, "onepager", "risks.xlsx", _risk_workbook(case.risks), max_bytes=MB)
            said = (st.onepager_is_error, st.onepager_msg)
        return st, *said
    act.load_compare(st, "prior", case.files[0], workbook(case.prior), max_bytes=MB)
    act.load_compare(st, "current", case.files[1], workbook(case.rows), max_bytes=MB)
    return st, st.onepager_compare_is_error, st.onepager_compare_msg


# ── the decks (ADR-0546): which cases, what each is asked, and the ONE call that builds one ───

#: The environment variable that asks for a deck of EVERY case, and the stride of the default
#: sample over the first 324 of a kind (coprime with the 18 profiles: every profile is in it).
SAMPLE_ENV, SAMPLE_STRIDE = "LODESTAR_DECK_POPULATION", 11


def deck_cases(kind: str, *, full: bool | None = None) -> tuple[Case, ...]:
    """The cases of ``kind`` whose DECK is built and judged: every appended case, and of the
    first 324 every :data:`SAMPLE_STRIDE`-th — or all of them when ``full`` (default: when the
    environment says ``LODESTAR_DECK_POPULATION=full``). Population order, appended last."""
    if full is None:
        full = os.environ.get(SAMPLE_ENV, "").strip().casefold() == "full"
    first = timeline_cases() if kind == "timeline" else compare_cases()
    kept = first if full else first[::SAMPLE_STRIDE]
    return (*kept, *(c for c in appended_cases() if c.kind == kind))


#: A swimlane's counts as its CHANGE SUMMARY states them: the words, and the comparison's field.
_COUNTED: tuple[tuple[str, str], ...] = (
    ("slipped", "slipped"),
    ("pulled in", "pulled_in"),
    ("start moved", "start_moved"),
    ("unchanged", "unchanged"),
    ("new", "new"),
    ("removed", "removed"),
    ("ambiguous", "ambiguous"),
    ("complete", "complete"),
    ("renamed", "renamed"),
    ("swimlane changed", "rehomed"),
)


def deck_expect(case: Case, st: Any, page: str = DEFAULT_PAGE) -> DeckExpect:
    """What ``case`` ASKS of its deck on ``page`` — from the rows this module wrote and from the
    product's records that are NOT the layout: the session's links, and for a pair the WHOLE
    comparison's change log and per-swimlane counts (the comparison engine's, as the Excel
    export's "Change log" and summary tables have them — a date window never narrows them)."""
    changes = None
    counts: dict[str, tuple[str, ...]] = {}
    if case.kind == "compare":
        doc = page_compare.change_log_doc(st)
        assert doc is not None, case.ident
        log = compare_engine.change_log(doc)
        changes = tuple((e.lane, e.uid, e.name, e.text) for e in log)
        for lane in doc.lanes:
            said = tuple(f"{word} {getattr(lane, name)}" for word, name in _COUNTED)
            counts[lane.lane] = tuple(s for s in said if not s.endswith(" 0"))
    return DeckExpect(
        page,
        asked_title(case, st),
        asked_rows(case),
        asked_risks(case),
        asked_links(case, st),
        changes,
        counts,
    )


def build_deck(case: Case, page: str = DEFAULT_PAGE) -> tuple[Any, DeckExpect]:
    """THE DECK ADAPTER — ``(the deck's JSON, its expectation)`` for one case on one page.

    It does what the operator does and nothing else: the session's page-size setting is SET
    (always — the default too), and the page's own deck seam is called —
    ``web/onepager.py::onepager_deck`` or ``web/onepager_compare.py::onepager_compare_deck``
    (the names the lead fixed; they exist from S2b / S2c on, so they are looked up when
    called). The JSON is ``reports/onepager.py::deck_json``'s. Uncached: a pinned plan (the
    minimal-count hook) is a build of its own."""
    st = session(case)
    setattr(st, PAGE_SIZE_ATTR[case.kind], page)
    if case.kind == "compare":
        built = page_compare.onepager_compare_deck(st, case.today)
    else:
        built = page_timeline.onepager_deck(st, case.today)
    assert built is not None, case.ident
    return layout_engine.deck_json(built), deck_expect(case, st, page)


@lru_cache(maxsize=128)
def _deck(case: Case, page: str) -> tuple[Any, DeckExpect]:
    return build_deck(case, page)


def deck(case: Case, page: str = DEFAULT_PAGE) -> tuple[Any, DeckExpect]:
    """:func:`build_deck`, built ONCE per (case, page size): the last 128 are kept. What it
    returns is shared — a caller that changes a deck copies it first."""
    return _deck(case, page)
