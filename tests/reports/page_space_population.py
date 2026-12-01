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
"""

from __future__ import annotations

import datetime as dt
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cache
from typing import Any

from reports.page_space_oracle import PAGES, Expect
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
    return st


#: The session attribute that carries each page's size setting (ADR-0546: the names the contract
#: fixes), and the size a session that never set one is on.
PAGE_SIZE_ATTR = {"timeline": "onepager_page_size", "compare": "onepager_compare_page_size"}
DEFAULT_PAGE = "16x9"


def expect(case: Case, st: Any, page: str = DEFAULT_PAGE) -> Expect:
    """What ``case``'s own rows say the slide must show — from the rows this module wrote, not
    from what the product read back — on the ``page`` that was asked for (a name of the
    oracle's ``PAGES``; never read back from the layout). On a pair: every current row, and
    every prior row the current list no longer has (by Unique ID when the template carries one,
    else by swimlane and name — the product's own identity for a list without ids)."""
    if case.kind == "timeline":
        items = [(lane, name) for _uid, lane, name, *_rest in case.rows]
        title = page_timeline.onepager_title(st)
        return Expect(tuple(lane for lane, _n in items), tuple(items), title, page=PAGES[page])
    if has_uid_column():
        have = {uid for uid, *_rest in case.rows}
        gone = [r for r in case.prior if r[0] not in have]
    else:
        seen = {_row_id(lane, name) for _uid, lane, name, *_rest in case.rows}
        gone = [r for r in case.prior if _row_id(r[1], r[2]) not in seen]
    items = [(lane, name) for _uid, lane, name, *_rest in (*case.rows, *gone)]
    title = page_compare.onepager_compare_title(st)
    return Expect(tuple(lane for lane, _n in items), tuple(items), title, page=PAGES[page])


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
