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
import gzip
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from functools import cache
from typing import Any

from reports import percent_oracle as po
from reports.page_space_oracle import Expect
from reports.test_onepager_schedule_tables import (
    APART,
    FIXTURES,
    LEFT_OUT,
    PHASE,
    STAGE,
    TEN,
    TEXT3,
    UNSELECTED,
    _at,
    _chain,
    _chain_tasks,
    _doc,
    _mspdi,
    _pair,
    _ssi,
    _task,
)
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager_links import LINK_TYPES
from schedule_forensics.reports.onepager_risks import RISK_TEMPLATE_HEADER
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_actions import EXAMPLE_PRIOR_ROWS
from schedule_forensics.web.lodestar_desk import LodestarState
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
    st = LodestarState()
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


def expect(case: Case, st: Any) -> Expect:
    """What ``case``'s own rows say the slide must show — from the rows this module wrote, not
    from what the product read back. On a pair: every current row, and every prior row the
    current list no longer has (by Unique ID when the template carries one, else by swimlane and
    name — the product's own identity for a list without ids)."""
    if case.kind == "timeline":
        items = [(lane, name) for _uid, lane, name, *_rest in case.rows]
        title = page_timeline.onepager_title(st)
        return Expect(tuple(lane for lane, _n in items), tuple(items), title)
    if has_uid_column():
        have = {uid for uid, *_rest in case.rows}
        gone = [r for r in case.prior if r[0] not in have]
    else:
        seen = {_row_id(lane, name) for _uid, lane, name, *_rest in case.rows}
        gone = [r for r in case.prior if _row_id(r[1], r[2]) not in seen]
    items = [(lane, name) for _uid, lane, name, *_rest in (*case.rows, *gone)]
    title = page_compare.onepager_compare_title(st)
    return Expect(tuple(lane for lane, _n in items), tuple(items), title)


def build(case: Case) -> tuple[Any, Expect]:
    """``(layout, expectation)`` for one case, laid out by the page's own function."""
    st = session(case)
    layout: Callable[..., Any] = page_timeline.onepager_layout
    if case.kind == "compare":
        layout = page_compare.onepager_compare_layout
    lay = layout(st, case.today)
    assert lay is not None, case.ident
    return lay, expect(case, st)


# ── LODESTAR 2.5 (D2b): SCHEDULES, through the product's reader and the OLD seam ──────────────
#
# The cases below are DATA — the bytes of hand-built MSPDI files (the builders of
# ``test_onepager_schedule_tables``) and, for two cases, the committed SSI pair — never callables,
# so a case is collected, named and printed without being laid out. Each case's ``parts`` is the
# done part (A176's L-15 / L-15a) of EVERY drawn Unique ID, worked BY HAND beside it: ``num`` =
# Stop - Start and ``den`` = Finish - Start in seconds, ``days`` = Finish's date - Start's date,
# ``k`` = num / den * days rounded half up, the part ``k / days`` to six places (``None`` at
# ``k = 0``, ``1.0`` at ``k = days``); a complete task or summary ``1.0``; a milestone, a
# task with no Stop, one not started ``None``. Never read from the code
# under test. ``parts=()`` means "not checked" and only the two SSI cases (D2a owns those
# witnesses) carry it.

#: The LAW-1 sentinel: the value of an UNSELECTED field (Owner) on ONE task — written ESCAPED in
#: the file (the builders' ``_ext`` does not escape) so that the reader holds it whole.
SENTINEL = "S1<b>&\"'"
ESCAPED_SENTINEL = "S1&lt;b&gt;&amp;&quot;&apos;"
#: A case whose ``current`` is this reads the committed SSI pair (``_ssi()``: Large Test File as
#: PRIOR, its leveled twin as CURRENT, target 152, its own field mapping) instead of bytes.
SSI = b""
#: The drawn Unique IDs the SSI pair's CURRENT file marks Summary under the SSI cases' window (17
#: in progress, 3 at 0 %, none complete) — read from the file by the test that pins it.
SSI_SUMMARIES = (
    *("147", "158", "160", "172", "179", "195", "1249", "3848", "3850", "3857"),
    *("3863", "4180", "6289", "6636", "7186", "7188", "7189", "7190", "7193", "7196"),
)
SSI_WINDOW: tuple[dt.date, dt.date] = (dt.date(2025, 1, 1), dt.date(2025, 6, 30))
SSI_TODAY = dt.date(2025, 2, 7)
#: Stored text with the five marks, which must reach a label RAW (a SELECTED field's value).
MARKS = "&lt;b&gt;&amp;&quot;&apos;"


@dataclass(frozen=True)
class ScheduleCase:
    """One schedule slide's inputs: ``current`` (and ``prior``, a Compare case's) the file's
    bytes; ``target`` the slack target's Unique ID; ``show`` "show driving slack" and "show the
    change"; ``extras`` the selected extra fields (CURRENT's, on a pair); ``window``; the data
    date; ``summaries`` the drawn Unique IDs the FILE marks Summary, each with the done part the
    file gives it (lead note, 2026-12-28, ADR-0598: WAS the Unique IDs alone, no summary having
    one); ``parts`` ``(uid, done part)`` for every drawn item, worked by hand; ``values`` (A177's
    R-6) per Unique ID the SELECTED fields that hold a value, as ``(label, value)`` in selection
    order — written by hand from what the case's own file stores, never read back from the
    product."""

    ident: str
    kind: str  # "timeline" | "compare"
    current: bytes
    prior: bytes = b""
    target: int | None = None
    show: bool = False
    extras: tuple[str, ...] = ()
    window: tuple[dt.date, dt.date] | None = None
    today: dt.date = dt.date(2026, 3, 1)
    summaries: tuple[tuple[str, float | None], ...] = ()
    parts: tuple[tuple[str, float | None], ...] = ()
    values: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = ()


def _with(task: str, *, stop: str | None = None, summary: bool = False, ms: bool = False) -> str:
    """One task's XML with a stored ``<Stop>`` (an ISO instant), a ``<Summary>1</Summary>`` or a
    ``<Milestone>1</Milestone>`` inserted after its ``<Finish>``."""
    extra = (
        (f"<Stop>{stop}</Stop>" if stop else "")
        + ("<Summary>1</Summary>" if summary else "")
        + ("<Milestone>1</Milestone>" if ms else "")
    )
    return task.replace("</Finish>", f"</Finish>{extra}", 1)


def _s1() -> bytes:
    """S1: nine tasks — three in progress with a Stop, one complete, a milestone at 50 %, a
    complete and an in-progress SUMMARY, one in progress with no Stop, one not started with one."""
    return _mspdi(
        _with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=70), stop=_at(12, "12:00:00"))
        + _with(_task(3, 16, last=20, percent=20), stop=_at(18, "17:00:00"))
        + _task(4, 23, last=27, percent=100)
        + _with(_task(5, 23, last=23, percent=50), ms=True)
        + _with(_task(6, 23, last=27, percent=100), summary=True)
        + _with(_task(7, 16, last=20, percent=40), stop=_at(17, "17:00:00"), summary=True)
        + _task(8, 2, last=6, percent=50)
        + _with(_task(9, 2, last=6, percent=0), stop=_at(3))
    )


S1_PARTS: tuple[tuple[str, float | None], ...] = (
    # 3/2 08:00 to 3/9 17:00, Stop 3/5 17:00: 291600 / 637200 * 7 = 3.20 -> k 3: 3 / 7 = 0.428571
    ("1", 0.428571),
    # 3/9 08:00 to 3/13 17:00, Stop 3/12 12:00: 273600 / 378000 * 4 = 2.90 -> k 3: 3 / 4
    ("2", 0.75),
    # 3/16 08:00 to 3/20 17:00, Stop 3/18 17:00: 205200 / 378000 * 4 = 2.17 -> k 2: 2 / 4
    ("3", 0.5),
    ("4", 1.0),  # 100 %, no Stop: a complete task is the whole bar
    ("5", None),  # a milestone
    ("6", 1.0),  # a COMPLETE summary: the whole bar (lead note, 2026-12-28, ADR-0598: WAS None)
    ("7", None),  # an in-progress summary with a Stop of its own and nothing under it (LAW 2)
    ("8", None),  # 50 %, no Stop: nothing (LAW 2)
    ("9", None),  # 0 % with a Stop: not started
)


def _s2() -> bytes:
    """S2, THE FLOOR: a 2-day bar 3/2 to 3/4 at 50 % beside a bar to 2028-03-31, so a day is
    ~1.09 pt and the 2-day bar is floored to 3 pt (dates by string insertion: ``_at`` is March
    2026 only)."""
    long = _task(2, 2, last=31).replace("2026-03-31T17:00:00", "2028-03-31T17:00:00")
    return _mspdi(_with(_task(1, 2, last=4, percent=50), stop=_at(3)) + long)


#: S3: A176's L-16 on the window's first day — ``(Stop day, the bar's last day, the window's
#: first day, the done part)``; each bar 3/2 08:00 to its last day 08:00 (den = days * 86400 s),
#: its Stop at 08:00, so num / den * days = k exactly.
WINDOW_DAY: dict[str, tuple[int, int, int, float]] = {
    # 3 days, Stop 3/4: k = 172800 / 259200 * 3 = 2: 2 / 3; the window opens on day 2
    "k-2-of-3-on-the-first-day": (4, 5, 4, 0.666667),
    # 3 days, Stop 3/3: k = 86400 / 259200 * 3 = 1: 1 / 3; the window opens on day 1
    "k-1-of-3-on-the-first-day": (3, 5, 3, 0.333333),
    # 4 days, Stop 3/4: k = 172800 / 345600 * 4 = 2: 2 / 4; the window opens on day 2
    "k-2-of-4-on-the-first-day": (4, 6, 4, 0.5),
    # 3 days, Stop 3/4: k 2: 2 / 3; the window opens on day 1: one day past it
    "k-2-of-3-a-day-past-the-first-day": (4, 5, 3, 0.666667),
    # 6 days, Stop 3/4: k = 172800 / 518400 * 6 = 2: 2 / 6 = 0.333333 (rounds DOWN); day 1
    "k-2-of-6-rounds-down-a-day-past-the-first-day": (4, 8, 3, 0.333333),
}

#: S4: a 30 % bar 3/2 08:00 to 3/27 17:00 (25 drawn days, den 25 d 9 h = 2192400 s) under the
#: window 3/16 to 3/24, cut at both edges; its Stop at 17:00 on ``(day, the done part)``.
STOPS: dict[str, tuple[int, float]] = {
    "before-the-window": (10, 0.32),  # 723600 / 2192400 * 25 = 8.25 -> k 8: 8 / 25
    "inside-the-window": (20, 0.72),  # 1587600 / 2192400 * 25 = 18.10 -> k 18: 18 / 25
    "past-the-window": (26, 0.96),  # 2106000 / 2192400 * 25 = 24.01 -> k 24: 24 / 25
}
S4_WINDOW: tuple[dt.date, dt.date] = (dt.date(2026, 3, 16), dt.date(2026, 3, 24))


def _s7() -> bytes:
    """S7, the extra fields: Stage and Phase selected (``APART``: two fields, two names); the
    milestone's values carry the five marks; task 3 stores no Phase; task 4's values are 122
    characters long; and task 3's UNSELECTED Owner is the LAW-1 sentinel, escaped. (Task 1 holds
    no marks: its Stage would read ``S1<b>&"'`` — the sentinel itself, SELECTED.)"""
    three = _task(3, 16, last=20, stores=(TEXT3,)).replace(UNSELECTED, ESCAPED_SENTINEL, 1)
    return _mspdi(
        _task(1, 2, last=6)
        + _with(_task(2, 9, tag=MARKS), ms=True)
        + three
        + _task(4, 23, last=27, tag="x" * 122),
        defs=APART,
    )


def _s8() -> bytes:
    """S8, the extra fields on bars with NO date runs (A177's R-6): two 2-day bars, 3/2 to 3/4 and
    3/9 to 3/11, beside a bar to 2028-03-31 (so a day is ~1.09 pt and each short bar is floored to
    3 pt: no room for its dates at its ends, the old label ``Name (start - finish)`` stays) —
    Stage and Phase selected (``APART``); task 2 stores no Phase, task 3's values end ``-x``."""
    long = _task(2, 2, last=31, stores=(TEXT3,)).replace(
        "2026-03-31T17:00:00", "2028-03-31T17:00:00"
    )
    return _mspdi(_task(1, 2, last=4) + long + _task(3, 9, last=11, tag="-x"), defs=APART)


#: S8's selected fields with a value, per Unique ID, in selection order (Stage, then Phase): the
#: labels are the file's alias with its field name (``APART``: Text3 "Stage", Text2 "Phase"), the
#: values what ``_task`` stores (``S<uid><tag>`` / ``P<uid><tag>``; task 2 stores Stage alone).
S8_VALUES: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("1", (("Stage (Text3)", "S1"), ("Phase (Text2)", "P1"))),
    ("2", (("Stage (Text3)", "S2"),)),
    ("3", (("Stage (Text3)", "S3-x"), ("Phase (Text2)", "P3-x"))),
)


def _shaded_pair() -> tuple[bytes, bytes]:
    """C1: 1 MATCHED and moved, 2 MATCHED and unchanged — each with a DIFFERENT Stop on the two
    sides — 3 ADDED (in progress, a Stop), 4 REMOVED (in progress, a Stop), 5 a CURRENT milestone
    at 50 %, 6 a COMPLETE SUMMARY and 7 a complete task, on both sides."""
    complete = _with(_task(6, 23, last=27, percent=100), summary=True) + _task(
        7, 16, last=18, percent=100
    )
    prior = _mspdi(
        _with(_task(1, 2, last=6, percent=40), stop=_at(3, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=40), stop=_at(10, "17:00:00"))
        + _with(_task(4, 16, last=20, percent=40), stop=_at(17, "17:00:00"))
        + _with(_task(5, 23, last=23, percent=50), ms=True)
        + complete
    )
    current = _mspdi(
        _with(_task(1, 2, last=9, percent=60), stop=_at(5, "17:00:00"))
        + _with(_task(2, 9, last=13, percent=70), stop=_at(12, "12:00:00"))
        + _with(_task(3, 16, last=20, percent=20), stop=_at(18, "17:00:00"))
        + _with(_task(5, 23, last=23, percent=50), ms=True)
        + complete
    )
    return prior, current


C1_PARTS: tuple[tuple[str, float | None], ...] = (
    # CURRENT 3/2 08:00 to 3/9 17:00, Stop 3/5 17:00: 291600 / 637200 * 7 = 3.20 -> k 3: 3 / 7
    ("1", 0.428571),
    # CURRENT 3/9 08:00 to 3/13 17:00, Stop 3/12 12:00: 273600 / 378000 * 4 = 2.90 -> k 3: 3 / 4
    # (PRIOR's Stop 3/10 17:00 would give 118800 / 378000 * 4 = 1.26 -> k 1: 0.25)
    ("2", 0.75),
    # 3/16 08:00 to 3/20 17:00, Stop 3/18 17:00: 205200 / 378000 * 4 = 2.17 -> k 2: 2 / 4
    ("3", 0.5),
    ("4", None),  # REMOVED: no current bar
    ("5", None),  # a current milestone
    ("6", 1.0),  # a COMPLETE summary (lead note, 2026-12-28, ADR-0598: WAS None)
    ("7", 1.0),  # complete: the whole bar
)

#: C2's pairs (``_chain`` — "1 is 100 % complete, 2 half, 3 not started", 4 stores none): only
#: task 1 is shaded, whole; 2 has no Stop, 3 is not started, 4 holds no percent.
CHAIN_PARTS: tuple[tuple[str, float | None], ...] = (
    ("1", 1.0),
    ("2", None),
    ("3", None),
    ("4", None),
)


def _unflagged_target() -> bytes:
    """The chain with its target, 4, NOT flagged — no drawn row — and named the left-out
    sentinel."""
    flag = "<ExtendedAttribute><FieldID>188743752</FieldID><Value>1</Value></ExtendedAttribute>"
    four = _task(4, 6, after=3, name=LEFT_OUT).replace(flag, "")
    return _mspdi(_chain_tasks().split("<Task><UID>4</UID>")[0] + four)


def _long_target(n: int) -> bytes:
    name = ("Long target " * 100)[:n]
    return _mspdi(_chain_tasks().replace("<Name>Activity 4</Name>", f"<Name>{name}</Name>"))


def _ssi_summaries() -> tuple[tuple[str, float | None], ...]:
    """:data:`SSI_SUMMARIES`, each with the done part the file's own XML gives it."""
    rel = "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz"
    black = po.black(gzip.decompress((FIXTURES / rel).read_bytes()))
    parts = {uid: black[uid] for uid in SSI_SUMMARIES}
    return tuple((uid, None if p is None else round(p[0] / p[1], 6)) for uid, p in parts.items())


@cache
def schedule_cases() -> tuple[ScheduleCase, ...]:
    """The schedule population (33 slides): S1 at two data dates, S2 the floor, S3 the window's
    first day and S4 a bar cut at both edges (each on both slides), S5 a complete bar relocated
    inside a window, S7 the extra fields, S8 the extra fields on bars with no date runs (both
    slides), C1 the Compare slide's shading, C2 the slack runs and
    their legend, and T3 / C3 the committed SSI pair under a window."""
    out = [
        ScheduleCase(
            "s1-data-date-3-1", "timeline", _s1(), summaries=S1_PARTS[5:7], parts=S1_PARTS
        ),
        ScheduleCase(
            "s1-data-date-3-10",
            "timeline",
            _s1(),
            today=dt.date(2026, 3, 10),
            summaries=S1_PARTS[5:7],
            parts=S1_PARTS,
        ),
        # 3/2 08:00 to 3/4 17:00, Stop 3/3 08:00: 86400 / 205200 * 2 = 0.84 -> k 1: 1 / 2
        ScheduleCase("s2-floor", "timeline", _s2(), parts=(("1", 0.5), ("2", None))),
    ]
    for case, (stop_day, last, first, part) in WINDOW_DAY.items():
        bare = _task(1, 2, last=last, percent=50, finish="08:00:00")
        task = _mspdi(_with(bare, stop=_at(stop_day)))
        window = (dt.date(2026, 3, first), dt.date(2026, 4, 30))
        out.append(
            ScheduleCase(
                f"s3-{case}-timeline", "timeline", task, window=window, parts=(("1", part),)
            )
        )
        out.append(
            ScheduleCase(
                f"s3-{case}-compare",
                "compare",
                task,
                _mspdi(bare),
                window=window,
                parts=(("1", part),),
            )
        )
    for case, (day, part) in STOPS.items():
        task = _mspdi(_with(_task(1, 2, last=27, percent=30), stop=_at(day, "17:00:00")))
        prior = _mspdi(_task(1, 2, last=27, percent=30))
        out.append(
            ScheduleCase(
                f"s4-{case}-timeline", "timeline", task, window=S4_WINDOW, parts=(("1", part),)
            )
        )
        out.append(
            ScheduleCase(
                f"s4-{case}-compare", "compare", task, prior, window=S4_WINDOW, parts=(("1", part),)
            )
        )
    # a complete bar 3/2 to 3/16 under a window from 3/16: its right end lies on the window's
    # left edge, so it is relocated to (x0, x0 + 3) — shaded to EXACTLY that drawn right end
    relocated = _mspdi(_task(1, 2, last=16, percent=100))
    s5_window = (dt.date(2026, 3, 16), dt.date(2026, 3, 31))
    out.append(
        ScheduleCase(
            "s5-complete-relocated", "timeline", relocated, window=s5_window, parts=(("1", 1.0),)
        )
    )
    s7_parts = tuple((uid, None) for uid in ("1", "2", "3", "4"))  # no percent anywhere
    out.append(ScheduleCase("s7-extras", "timeline", _s7(), extras=(STAGE, PHASE), parts=s7_parts))
    s8_parts = tuple((uid, None) for uid in ("1", "2", "3"))  # no percent anywhere
    out.append(
        ScheduleCase(
            "s8-extras-no-date-runs-timeline",
            "timeline",
            _s8(),
            extras=(STAGE, PHASE),
            parts=s8_parts,
            values=S8_VALUES,
        )
    )
    out.append(
        ScheduleCase(
            "s8-extras-no-date-runs-compare",
            "compare",
            _s8(),
            _s8(),
            extras=(STAGE, PHASE),
            parts=s8_parts,
            values=S8_VALUES,
        )
    )
    prior, current = _shaded_pair()
    out.append(
        ScheduleCase(
            "c1-shaded-pair", "compare", current, prior, summaries=C1_PARTS[5:6], parts=C1_PARTS
        )
    )
    chain = _chain(3)
    pairs: dict[str, tuple[bytes, bytes, bool, tuple[tuple[str, float | None], ...]]] = {
        # DS 2.00 d (was 1.00 d, +1.00 d): 4 on the next Monday, every slack a day more
        "change": (chain, _chain(3, target_day=9), True, CHAIN_PARTS),
        # DS -2.00 d (was 0.00 d, -2.00 d), minus U+2212: 4 on Wednesday, 3 two days late
        "negative": (chain, _chain(3, target_day=4), True, CHAIN_PARTS),
        # DS 0.20 d: CURRENT counts a 600-minute day, so no "was" in another day length
        "two-day-lengths": (chain, _mspdi(_chain_tasks(), TEN), True, CHAIN_PARTS),
        "show-off": (chain, _chain(3, target_day=9), False, CHAIN_PARTS),
        # the target SET but not flagged: the legend reads "Unique ID 4", never its name
        "target-unflagged": (_unflagged_target(), _unflagged_target(), True, CHAIN_PARTS[:3]),
        "target-255": (_long_target(255), _long_target(255), True, CHAIN_PARTS),
        "target-1000": (_long_target(1000), _long_target(1000), True, CHAIN_PARTS),
    }
    for case, (p, c, show, parts) in pairs.items():
        out.append(ScheduleCase(f"c2-{case}", "compare", c, p, target=4, show=show, parts=parts))
    out.append(
        ScheduleCase(
            "t3-ssi-timeline-window",
            "timeline",
            SSI,
            window=SSI_WINDOW,
            today=SSI_TODAY,
            summaries=_ssi_summaries(),
        )
    )
    out.append(
        ScheduleCase(
            "c3-ssi-compare-window",
            "compare",
            SSI,
            window=SSI_WINDOW,
            today=SSI_TODAY,
            summaries=_ssi_summaries(),
        )
    )
    return tuple(out)


def build_schedule(case: ScheduleCase) -> tuple[Any, Expect]:
    """``(layout, expectation)`` for one schedule case through the OLD seam. Under a window the
    product's own filter runs first (``window_items`` / ``window_compare``: ``build_layout``
    refuses an item wholly outside the window), and ``Expect.items`` holds the KEPT items or
    rows only — an omitted one is named by its caller, never in ``left_off``."""
    w = case.window
    if case.kind == "timeline":
        doc = _ssi()[1] if case.current == SSI else _doc(case.current, case.extras)
        kept = op.window_items(doc.items, w)[0] if w is not None else list(doc.items)
        lay: Any = op.build_layout(
            kept, case.today, case.ident, window=w, extra_fields=doc.extra_fields
        )
        items = tuple((it.lane, it.name) for it in kept)
    else:
        if case.current == SSI:
            prior, current = _ssi()[:2]
        else:
            prior, current = _pair(
                case.prior, case.current, case.target, show=case.show, current_extras=case.extras
            )
        compared = oc.compare_onepager_docs(prior, current)
        if w is not None:
            compared = oc.window_compare(compared, w)[0]
        lay = oc.build_compare_layout(compared, case.today, case.ident, window=w)
        items = tuple((r.lane, r.name) for r in compared.rows)
    lanes = tuple(dict.fromkeys(lane for lane, _name in items))
    # LODESTAR 2.7 (build 2, item 10): no label carries an extras run — the selected fields go to
    # the Excel export only — so the expectation names NONE (every no-run bar is its old label
    # alone). The case's ``values`` still say which run each item WOULD carry: the 2.5 / 2.6
    # expectation is :func:`extras_expectation`, the twin the oracle must refuse.
    return lay, Expect(lanes, items, case.ident, summaries=case.summaries)


def extras_expectation(case: ScheduleCase, lay: Any) -> tuple[tuple[int, tuple[Any, ...]], ...]:
    """A177's R-6 as LODESTAR 2.5 and 2.6 drew it — each drawn item's extras run, from the case's
    own ``values`` by its Unique ID (the schedule's identity), none on a risk or on a Compare row
    with no current side — for ``Expect.extras``. Since 2.7 (item 10) the layout draws none, so
    this is the expectation the page oracle must REFUSE on a 2.7 layout (and accept on a 2.6
    one)."""
    values = dict(case.values)
    return tuple(
        (i, (values[str(p.uid)],))
        for i, p in enumerate(lay.items)
        if str(p.uid) in values
        and getattr(p, "kind", "item") != "risk"
        and getattr(p, "current_finish", "") is not None
    )


# ── a label on rows of its own under a bar, on a roomy slide (no case of the population) ───────

#: The hand-made witness — on Compare one list loaded as both the prior and the current one (every
#: row unchanged — no ghost, no connector) — six rows in three swimlanes, so the rows stand 57.5
#: pt apart (80.5 until LODESTAR 2.9) at the 14-pt cap. Its first row's NAME — 310.3 pt at 14 pt —
#: fits neither beside its bar and dates (183.7 pt of chart left of them, 185.0 right), nor inside
#: the 225.3-pt bar: it is set on rows of its own, beginning under the bar's left end; its two
#: dates stand beside the bar. The data date (4/19/27) stands left of that bar, clear of the strip
#: the pixels are read down. (Measured on the layout as built, 2026-12-02.)
_UNDER_NAME = "Integrated propulsion qualification test campaign"
_UNDER_PAIR = (
    ("101", "Propulsion", _UNDER_NAME, (2027, 5, 3), (2027, 8, 27)),
    ("102", "Propulsion", "Hot fire", (2027, 10, 4), (2027, 11, 12)),
    ("201", "Avionics", "Bench build", (2027, 1, 11), (2027, 3, 19)),
    ("202", "Avionics", "SIL", (2027, 9, 6), (2027, 9, 6)),
    ("301", "Structures", "Tank weld", (2027, 2, 1), (2027, 4, 2)),
    ("302", "Structures", "Proof", (2027, 11, 22), (2027, 12, 17)),
)


def under_case(kind: str) -> Case:
    """That list as a slide of either kind: what the painters, the renders and both pages measure a
    label's place under its bar on."""
    rows = tuple(
        (uid, lane, name, dt.date(*a), dt.date(*b), "") for uid, lane, name, a, b in _UNDER_PAIR
    )
    pair = kind == "compare"
    files = ("prior.xlsx", "current.xlsx") if pair else ("list.xlsx",)
    today = dt.date(2027, 4, 19)
    return Case(f"{kind}-under", kind, ("under",), today, files, rows, rows if pair else ())
