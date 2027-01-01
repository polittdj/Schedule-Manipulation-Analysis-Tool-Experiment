"""The DECK population (LODESTAR 2.5.0, stage P: PLAN-R 1.2) — what ``deck_oracle`` judges.

Every case here is SYNTHETIC (Law 1): words from ``page_space_population``'s fixed vocabulary and
a seeded generator, or a schedule this module writes itself; no row is, or is derived from, an
operator's schedule. Three families, in this order:

1. EVERY case of ``page_space_population`` (``timeline_cases()`` + ``compare_cases()``, imported,
   never copied — 648 today), then any ``schedule_cases()`` that module grows (stage D2b's, G2;
   taken by name, so they ride along the day they exist);
2. the 49 deck cases of the shelved LODESTAR 2.3 (ADR-0546's appended family, its ``SEED_0546``
   seeds and idents kept — swimlanes taller than a slide, swimlanes just over half a slide,
   thirty to sixty one-row swimlanes with two-line names, far-dated rows, long time scales,
   logic links that cross a page break, overflowing change logs, file names at the cap, names at
   2.3's ruling-4 lengths), RE-TYPED here with 2.3's page-size and name-length-refusal parts
   DROPPED (both are out of 2.5.0);
3. a SCHEDULE family written by this module's OWN MSPDI task writer (:func:`schedule_xml`: seven
   text fields beside the swimlane and the include flag, every value escaped, dates over any
   span): tasks N in {30, 120, 300} x swimlanes {1, 3, 8} x selected extras {0, 2, 6}, values up
   to 122 characters, one task per case carrying the sentinel ``S1<b>&"'`` in an UNSELECTED field
   and the five marks ``Area & "Team" <b>'s`` in a selected one (and in a swimlane's name); a
   Compare pair per size; and ONE case of plan10's measured shape for ``slide_minimal`` (b).

Each case goes through the product's own intake (``page_space_population.session`` for a list;
``schedule_read`` + ``lodestar_schedule`` — the builders of ``test_onepager_schedule_tables`` —
for a schedule) and its deck through the page's own seam, ``web.onepager.onepager_deck`` /
``web.onepager_compare.onepager_compare_deck`` — the SAME seam for BOTH programs (PLAN-R 1.2:
POLARIS² paginates too), looked up by name: absent, :func:`build_deck` skips.
"""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import random
import xml.etree.ElementTree as ET
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from functools import cache
from typing import Any
from xml.sax.saxutils import escape

import pytest

import reports.page_space_population as pop
from reports.deck_oracle import OBJECT_NOTES, CaseItem, DeckExpect, Side
from reports.page_space_population import (
    Case,
    Row,
    ScheduleCase,
    _phrase,
    _prior_of,
    _row_id,
    _task_name,
)
from reports.test_onepager_schedule_tables import (
    FIXTURES,
    FLAG1,
    LEFT_OUT,
    SSI_PAIR,
    TEXT1,
    UNSELECTED,
    _defs,
    _doc,
    _mspdi,
    _pair,
    _ssi,
)
from schedule_forensics.reports import onepager as layout_engine
from schedule_forensics.reports import onepager_compare as compare_engine
from schedule_forensics.reports import onepager_metrics as om
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_actions as act
from schedule_forensics.web import onepager_compare as page_compare
from schedule_forensics.web.lodestar_desk import LodestarState

#: The lists drawn at 4.6 pt by the OLD seam that fit ONE page at 5.0 pt (JUDGE-P j1b; d.12 (b)),
#: written whole as a census over the population's 648 prints them. Lead note (LODESTAR 2.9): five
#: until 2.8.1 (:data:`AT_THE_FLOOR_2_8_1`); one task per row makes a list taller, so 228, 030, 084
#: and 282 now take two slides, and 264 and 138 come down to the floor (census of 2026-12-23).
AT_THE_FLOOR: tuple[str, ...] = (
    "timeline-264-long-lanes+dense+caps+long-files",
    "compare-066-long-lanes+dense+long-tasks",
    "compare-138-long-lanes+dense+edge+reordered",
)
AT_THE_FLOOR_PREFIXES = ("timeline-264", "compare-066", "compare-138")
#: ... and 2.8.1's five, for the byte pins that put its order and packing back (``as_2_8_1``).
AT_THE_FLOOR_2_8_1 = ("timeline-228", "compare-030", "compare-066", "compare-084", "compare-282")

#: LAW 1's probe strings: the sentinel goes in an UNSELECTED field (no page may show it); the five
#: marks in a selected one (they must reach the label whole, as text).
SENTINEL = "S1<b>&\"'"
MARKS = 'Area & "Team" <b>\'s'


@dataclass(frozen=True)
class SchedTask:
    """One flagged task of a written schedule. ``values`` holds the text of each extra field by its
    place in :data:`EXTRA_FIELDS` (the last place, :data:`UNSELECTED_AT`, is never selected)."""

    uid: int
    lane: str
    name: str
    start: dt.datetime
    finish: dt.datetime
    milestone: bool = False
    values: tuple[str, ...] = ()


@dataclass(frozen=True)
class Sched:
    """A schedule case: its tasks (the CURRENT ones on a Compare), the prior's, and which extra
    fields (places in :data:`EXTRA_FIELDS`) the analyst selected, in selection order."""

    tasks: tuple[SchedTask, ...]
    prior: tuple[SchedTask, ...] = ()
    selected: tuple[int, ...] = ()
    today: dt.date = dt.date(2026, 9, 1)


@dataclass(frozen=True)
class DeckCase:
    """One deck to judge: a list case (``case``, with 2.3's named links in ``link_pairs``), a
    schedule this module writes (``sched``) or one of ``page_space_population``'s schedule cases
    (``schedule``, D2b's ``ScheduleCase``: A177's R-1). ``family``: ``population`` / ``deck23`` /
    ``schedule`` / ``d2b``."""

    ident: str
    kind: str
    family: str
    case: Case | None = None
    link_pairs: tuple[tuple[int, int, str], ...] = ()
    sched: Sched | None = None
    schedule: ScheduleCase | None = None


# ── the schedule writer ───────────────────────────────────────────────────────────────────────

#: MS Project's Text2 … Text8 field IDs (Text1 is the swimlane, Flag1 the include flag — the
#: builders' own, so ``_doc`` maps them): ``(field ID, field name, alias)``.
EXTRA_FIELDS: tuple[tuple[int, str, str], ...] = (
    (188743734, "Text2", "Phase"),
    (188743737, "Text3", "Stage"),
    (188743740, "Text4", "Owner"),
    (188743743, "Text5", "Area"),
    (188743746, "Text6", "Contract"),
    (188743747, "Text7", "Notes"),
    (188743748, "Text8", "Hidden"),
)
UNSELECTED_AT = len(EXTRA_FIELDS) - 1
SCHED_DEFS = _defs(
    (TEXT1, "Text1", "Swimlane"),
    *EXTRA_FIELDS,
    (FLAG1, "Flag1", "One Pager"),
)


def field_key(at: int) -> str:
    return f"ext:{EXTRA_FIELDS[at][0]}"


def field_label(at: int) -> str:
    """A field's label as the reader names it: ``"<alias> (<field name>)"`` — typed here, the
    way ``test_onepager_schedule_tables`` types ``"Phase (Text2)"``."""
    _fid, raw, alias = EXTRA_FIELDS[at]
    return f"{alias} ({raw})"


def _iso(when: dt.datetime) -> str:
    return when.strftime("%Y-%m-%dT%H:%M:%S")


def task_xml(t: SchedTask) -> str:
    """One task, every text escaped (``_ext`` does not escape: the marks would break the file)."""
    parts = [
        f"<UID>{t.uid}</UID><Name>{escape(t.name)}</Name>",
        f"<Start>{_iso(t.start)}</Start><Finish>{_iso(t.finish)}</Finish>",
        "<Milestone>1</Milestone>" if t.milestone else "",
        _attr(TEXT1, t.lane),
        _attr(FLAG1, "1"),
        *(_attr(EXTRA_FIELDS[at][0], v) for at, v in enumerate(t.values) if v),
    ]
    return f"<Task>{''.join(parts)}</Task>"


def _attr(field_id: int, value: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{escape(value)}</Value>"
        "</ExtendedAttribute>"
    )


def schedule_xml(tasks: Sequence[SchedTask]) -> bytes:
    """An MSPDI file of ``tasks`` on the builders' 8-hour calendar, under :data:`SCHED_DEFS`."""
    return _mspdi("".join(task_xml(t) for t in tasks), defs=SCHED_DEFS)


def _value(rng: random.Random, at: int, uid: int, long: bool) -> str:
    if long:
        text = f"{EXTRA_FIELDS[at][2]} {uid} " + " ".join(rng.choice(pop._WORDS) for _ in range(20))
        return text[:122].rstrip()
    return f"{EXTRA_FIELDS[at][2][0]}{uid}-{rng.randrange(10, 99)}"


_DAY0 = dt.datetime(2026, 3, 2, 8, 0)


def _workday(n: int) -> dt.datetime:
    """The ``n``-th working day after 2026-03-02 (a Monday), 08:00."""
    weeks, day = divmod(n, 5)
    return _DAY0 + dt.timedelta(days=7 * weeks + day)


def _tasks(n: int, lanes: int, selected: Sequence[int], seed: str) -> list[SchedTask]:
    rng = random.Random(f"LODESTAR 2.5 P0 schedule {seed}")
    names = [f"Lane {pop._WORDS[i % len(pop._WORDS)]} {i + 1}" for i in range(lanes)]
    names[-1] = f"{names[-1]} {MARKS}"
    out = []
    for i in range(n):
        uid = 10 + i
        first = rng.randrange(0, 400)
        milestone = rng.random() < 0.2
        last = first if milestone else first + rng.randrange(1, 60)
        values = [""] * len(EXTRA_FIELDS)
        for at in selected:
            values[at] = _value(rng, at, uid, long=i % 7 == 3)
        if i == n // 2:
            if selected:
                values[selected[0]] = MARKS
            values[UNSELECTED_AT] = SENTINEL
        start = _workday(first)
        finish = _workday(last).replace(hour=17) if not milestone else start
        name = f"Activity {uid} {_phrase(rng, rng.randrange(1, 4))}"
        out.append(SchedTask(uid, names[i % lanes], name, start, finish, milestone, tuple(values)))
    return out


def _measured() -> Sched:
    """plan10's measured shape (``p_cap.py``): 54 tasks ``Task nnn``, all overlapping, in six
    swimlanes ``Swimlane k``, no extras, no risks, no links."""
    out = []
    for i in range(54):
        start = _workday(i % 9)
        finish = _workday(40 + i % 13).replace(hour=17)
        out.append(SchedTask(100 + i, f"Swimlane {i % 6 + 1}", f"Task {i + 1:03d}", start, finish))
    return Sched(tuple(out))


@cache
def schedule_family() -> tuple[DeckCase, ...]:
    """27 Timeline schedules, a Compare pair per size, and the measured shape."""
    out = []
    for n in (30, 120, 300):
        for lanes in (1, 3, 8):
            for extras in (0, 2, 6):
                selected = tuple(range(extras))[::-1]  # selection order is NOT field order
                tasks = _tasks(n, lanes, selected, f"{n}-{lanes}-{extras}")
                ident = f"schedule-{n}-tasks-{lanes}-lanes-{extras}-extras"
                sched = Sched(tuple(tasks), (), selected)
                out.append(DeckCase(ident, "timeline", "schedule", sched=sched))
    for n in (30, 120, 300):
        selected = (1, 0)
        tasks = _tasks(n, 3, selected, f"compare-{n}")
        rng = random.Random(f"LODESTAR 2.5 P0 schedule prior {n}")
        prior = []
        for t in tasks:
            roll = rng.random()
            if roll < 0.08:
                continue  # NEW in the current schedule
            by = dt.timedelta(days=rng.randrange(-20, 30)) if roll < 0.5 else dt.timedelta(0)
            prior.append(SchedTask(t.uid, t.lane, t.name, t.start - by, t.finish - by, t.milestone))
        for j in range(3):  # REMOVED since
            base = tasks[j * 7]
            gone = SchedTask(9000 + j, base.lane, f"Withdrawn {j + 1}", base.start, base.finish)
            prior.append(gone)
        sched = Sched(tuple(tasks), tuple(prior), selected)
        out.append(DeckCase(f"schedule-compare-{n}-tasks", "compare", "schedule", sched=sched))
    out.append(DeckCase("schedule-measured-54-in-6", "timeline", "schedule", sched=_measured()))
    return tuple(out)


# ── 2.3's 49 deck cases (ADR-0546, re-typed; 2.3's page-size and refusal parts dropped) ────────

SEED_0546 = "ADR-0546"
#: 2.3's name-floor pair, used only to DRAW two-line swimlane names (the ident depends on it).
LABEL_FLOOR = 7.0
#: A swimlane name's line in the widest name column (2.3: 210 - 14 - 7 - 1 - 2).
NAME_ROOM = 186.0
#: The longest swimlane / item name 2.3's ruling 4 took, and the widest letter of every face.
LANE_NAME_LIMIT, ITEM_NAME_LIMIT = 500, 1000
WIDEST = "W"
FILE_NAME_CAP = 120
_T0 = dt.date(2026, 1, 5)
_BOLD = om.HELVETICA_BOLD


def _days(n: int) -> dt.timedelta:
    return dt.timedelta(days=n)


class _Sheet:
    """A list under construction: a seeded generator, a running Unique ID, rows in sheet order."""

    def __init__(self, name: str, uid: int = 1000) -> None:
        self.rng = random.Random(f"{SEED_0546} {name}")
        self.rows: list[Row] = []
        self.uid = uid

    def add(self, lane: str, name: str, start: dt.date, finish: dt.date, done: str = "") -> int:
        self.uid += 1
        self.rows.append((str(self.uid), lane, name, start, finish, done))
        return len(self.rows) - 1

    def stack(self, lane: str, n: int, t0: dt.date, t1: dt.date, *, whole: bool = True) -> None:
        """``n`` activities of ``lane`` that ALL cover the middle day of ``t0 .. t1``."""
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
        span = (t1 - t0).days
        for _ in range(n):
            start = t0 + _days(self.rng.randrange(0, span + 1))
            finish = start
            if self.rng.random() >= 0.4:
                finish = min(t1, start + _days(self.rng.randrange(5, 220)))
            done = "Complete" if self.rng.random() < 0.2 else self.rng.choice(("", "In Progress"))
            self.add(lane, _task_name(self.rng, traits), start, finish, done)

    def spread(self, lane: str, n: int, t0: dt.date, t1: dt.date, word: str = "Review") -> None:
        span = (t1 - t0).days
        for i in range(n):
            when = t0 + _days(round((i + 0.5) * span / n))
            self.add(lane, f"{word} {i + 1}", when, when)


def _earlier(
    rng: random.Random, rows: Sequence[Row], share: float = 1.0, most: int = 60
) -> tuple[Row, ...]:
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
    while True:
        name = _phrase(rng, rng.randrange(5, 9))
        wide = max(om.text_width(name, LABEL_FLOOR, face) for face in (om.SANS_600, _BOLD))
        word = max(
            om.text_width(w, LABEL_FLOOR, face)
            for w in name.split()
            for face in (om.SANS_600, _BOLD)
        )
        fits = 1.15 * NAME_ROOM <= wide <= 1.6 * NAME_ROOM and word <= NAME_ROOM / 3
        if fits and _row_id(name, "")[0] not in taken:
            taken.add(_row_id(name, "")[0])
            return name


def _worded(rng: random.Random, length: int) -> str:
    words: list[str] = []
    while len(" ".join(words)) < length:
        words.append(rng.choice(pop._WORDS))
    text = " ".join(words)[:length]
    return text if not text.endswith(" ") else f"{text[:-1]}s"


def _capped_file(stem: str, *, one_word: bool) -> str:
    body = FILE_NAME_CAP - len(".xlsx")
    if one_word:
        return (stem + "Qualification" * 12)[:body] + ".xlsx"
    words = [stem]
    rng = random.Random(f"{SEED_0546} file {stem}")
    while len("_".join(words)) < body:
        words.append(rng.choice(pop._WORDS))
    name = "_".join(words)[:body]
    return (name if not name.endswith("_") else f"{name[:-1]}s") + ".xlsx"


def _deck23() -> list[DeckCase]:
    out: list[DeckCase] = []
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
    ) -> None:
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
        )
        out.append(DeckCase(made.ident, kind, "deck23", case=made, link_pairs=link_pairs))

    year = _T0 + _days(364)
    two = _T0 + _days(729)

    # tall: swimlanes of 39 … 200 rows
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

    # half: swimlanes just over half a slide
    for lanes, rows in ((3, 20), (4, 21), (3, 33)):
        sheet = _Sheet(f"half {lanes}x{rows}")
        for i in range(lanes):
            sheet.stack(f"Stage {i + 1} Assembly", rows, _T0, two)
        case("timeline", "half", f"{lanes}x{rows}", sheet)
    sheet = _Sheet("compare half 3x20")
    for i in range(3):
        sheet.stack(f"Stage {i + 1} Assembly", 20, _T0, two)
    case("compare", "half", "3x20", sheet)

    # one-row: 30 to 60 swimlanes of one row each, every name two lines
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

    # far-row: one list, the same list and a row a year past its end, and a row inside it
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

    # years: 38 to 90 years of time scale, a row in every third year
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

    # links: two small swimlanes with 45 or 70 stacked rows between them
    for kind, between in (("timeline", 45), ("timeline", 70), ("compare", 45)):
        sheet = _Sheet(f"{kind} links {between}")
        a = [sheet.add("Design Authority", f"Design Review {i + 1}", year, year) for i in range(3)]
        mark = len(sheet.rows)
        sheet.stack("Manufacturing", between, _T0, two)
        b = list(range(mark, mark + between))
        c = [sheet.add("Launch Campaign", f"Readiness Review {i + 1}", two, two) for i in range(3)]
        pairs = (
            (a[0], c[0], "FS"),
            (a[1], c[1], "SS"),
            (c[2], a[2], "FF"),
            (a[0], a[1], "FS"),
            (b[0], b[1], "SF"),
            (a[2], b[between // 2], "FS"),
        )
        case(kind, "links", f"cross-{between}", sheet, link_pairs=pairs)
    sheet = _Sheet("links in split")
    sheet.stack("Integration", 100, _T0, two, whole=False)
    case("timeline", "links", "in-split-100", sheet, links=8)

    # log: change logs that overflow their boxes (and two that must not)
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
    kept = [row for i, row in enumerate(sheet.rows) if i % 3]
    gone = [
        (f"R{i}", row[1], f"{_task_name(sheet.rng, ())} (cancelled)", row[3], row[4], "")
        for i, row in enumerate(sheet.rows[::2])
    ]
    case("compare", "log", "new-and-removed", sheet, prior=(*kept, *gone))

    # files: both names at the cap, on a list that takes several slides
    for variant, one_word in (("words", False), ("one-word", True)):
        sheet = _Sheet(f"files {variant}")
        for i in range(8):
            sheet.scatter(f"{_phrase(sheet.rng, 2)} {i + 1}", 12, _T0, two)
        files = (
            _capped_file("prior", one_word=one_word),
            _capped_file("current", one_word=one_word),
        )
        case("compare", "files", f"120-{variant}", sheet, files=files)

    # limits: a list AT 2.3's name lengths (the intake's refusal past them is NOT 2.5.0's)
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

    # years, added last in 2.3 (no ident above moves)
    years_case("timeline", 44)
    years_case("compare", 38)
    return out


@cache
def deck23_cases() -> tuple[DeckCase, ...]:
    """2.3's 49 deck cases, in 2.3's order and under 2.3's idents."""
    return tuple(_deck23())


def deck23_digest() -> str:
    """The sha256 of the 49 cases' inputs in 2.3's own ``repr`` order — 2.3's module printed
    ``cd724160…`` for its ``appended_cases()`` (P0's notes): the re-typing is 2.3's."""
    h = hashlib.sha256()
    for dc in deck23_cases():
        c = dc.case
        assert c is not None
        made = (c.ident, c.kind, c.traits, c.today, c.files, c.rows, c.prior, c.risks, c.links)
        h.update(repr((*made, dc.link_pairs)).encode())
    return h.hexdigest()


# ── the whole population ──────────────────────────────────────────────────────────────────────


@cache
def deck_cases() -> tuple[DeckCase, ...]:
    """Every deck to judge: ``page_space_population``'s own cases first, in its order, then its
    ``schedule_cases()`` when it has them (D2b, G2), then 2.3's 49, then this module's schedules."""
    out = [
        DeckCase(c.ident, c.kind, "population", case=c)
        for c in (*pop.timeline_cases(), *pop.compare_cases())
    ]
    more: Callable[[], Sequence[ScheduleCase]] | None = getattr(pop, "schedule_cases", None)
    for c in more() if more is not None else ():
        out.append(DeckCase(c.ident, c.kind, "d2b", schedule=c))
    return (*out, *deck23_cases(), *schedule_family())


def rows_digest(cases: Sequence[DeckCase]) -> str:
    """The sha256 of the list cases' inputs (ident, kind, traits, data date, files, rows, prior,
    risks, links) — what ``test_the_deck_population_begins_with_…`` pins for the first 648."""
    h = hashlib.sha256()
    for dc in cases:
        c = dc.case
        assert c is not None, dc.ident
        made = (c.ident, c.kind, c.traits, c.today, c.files, c.rows, c.prior, c.risks, c.links)
        h.update(repr(made).encode())
    return h.hexdigest()


# ── a case through the product's own intake ───────────────────────────────────────────────────


def session(dc: DeckCase) -> Any:
    """The session a browser would be in after uploading ``dc`` — every step the product's own."""
    if dc.schedule is not None:
        return _d2b_session(dc.schedule)
    if dc.sched is None:
        assert dc.case is not None, dc.ident
        st = pop.session(dc.case)
        _add_link_pairs(st, dc)
        return st
    st = LodestarState()
    s = dc.sched
    keys = tuple(field_key(at) for at in s.selected)
    if dc.kind == "timeline":
        st.onepager = _doc(schedule_xml(s.tasks), keys, source=f"{dc.ident}.xml")
        return st
    prior, current = _pair(
        schedule_xml(s.prior),
        schedule_xml(s.tasks),
        None,
        prior_extras=keys,
        current_extras=keys,
    )
    st.onepager_prior, st.onepager_current = prior, current
    return st


def _d2b_session(c: ScheduleCase) -> Any:
    """A D2b schedule case (A177's R-1) read the way its own ``build_schedule`` reads it — the
    builders' ``_doc`` / ``_pair`` (target, "show", CURRENT's extras), or the committed SSI pair —
    put on a session as this module's schedules are, with the case's date window set on the
    session (the page's own window: the deck seam scopes the list with it)."""
    st = LodestarState()
    if c.kind == "timeline":
        st.onepager = _ssi()[1] if c.current == pop.SSI else _doc(c.current, c.extras)
        st.onepager_window = c.window
        return st
    if c.current == pop.SSI:
        prior, current = _ssi()[:2]
    else:
        prior, current = _pair(c.prior, c.current, c.target, show=c.show, current_extras=c.extras)
    st.onepager_prior, st.onepager_current = prior, current
    st.onepager_compare_window = c.window
    return st


def _add_link_pairs(st: Any, dc: DeckCase) -> None:
    """2.3's NAMED links, each through the page's own action — and each must be TAKEN. A row's end
    is found by its sheet row (row 1 is the header)."""
    if not dc.link_pairs:
        return
    compare = dc.kind == "compare"
    page = "compare" if compare else "onepager"
    linkable = page_compare.linkable_rows(st) if compare else page_timeline.linkable_items(st)
    key_of = {row: key for key, _label, row in linkable}
    for a, b, kind in dc.link_pairs:
        act.edit_links(st, page, "add", key_of[a + 2], key_of[b + 2], kind)
        refused = st.onepager_compare_links_is_error if compare else st.onepager_links_is_error
        assert not refused, (dc.ident, a, b, kind)


def today(dc: DeckCase) -> dt.date:
    if dc.schedule is not None:
        return dc.schedule.today
    if dc.sched is not None:
        return dc.sched.today
    assert dc.case is not None
    return dc.case.today


def old_layout(dc: DeckCase) -> Any:
    """The OLD seam's one-page layout of ``dc``, on a session of its own (d.12)."""
    st = session(dc)
    seam: Callable[..., Any] = page_timeline.onepager_layout
    if dc.kind == "compare":
        seam = page_compare.onepager_compare_layout
    lay = seam(st, today(dc))
    assert lay is not None, dc.ident
    return lay


#: ``(swimlane, name, drawn start, drawn finish, milestone)`` of one flagged task, by its Unique ID.
_Read = dict[str, tuple[str, str, dt.date, dt.date, bool]]


def _read_file(data: bytes, ssi: bool) -> _Read:
    """A D2b case's file read HERE, by the std-lib (never the product's reader): every task the
    file flags — the builders' Flag1 = 1, swimlane Text1; the SSI pair's own mapping (swimlane
    WBS, include Active) — but the project's own summary task (Unique ID 0); a milestone at its
    Finish (the drawn dates: it stands there). Seen equal, whole identity and count, to the
    product's read on every D2b case (the G2 JOIN's probe at the carry-in: 33 of 33)."""
    root = ET.fromstring(data)
    ns = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
    out: _Read = {}
    for t in root.iter(f"{ns}Task"):

        def text(tag: str, t: ET.Element = t) -> str:
            return t.findtext(f"{ns}{tag}") or ""

        ext = {
            a.findtext(f"{ns}FieldID"): a.findtext(f"{ns}Value") or ""
            for a in t.findall(f"{ns}ExtendedAttribute")
        }
        flagged = text("Active") == "1" if ssi else ext.get(str(FLAG1)) == "1"
        if not flagged or not text("Start") or text("UID") == "0":
            continue
        lane = text("WBS") if ssi else ext.get(str(TEXT1), "")
        start = dt.datetime.fromisoformat(text("Start")).date()
        finish = dt.datetime.fromisoformat(text("Finish")).date()
        milestone = text("Milestone") == "1"
        if milestone:
            start = finish
        out[text("UID")] = (lane, text("Name"), start, finish, milestone)
    return out


def outline_of(data: bytes) -> dict[str, tuple[str, ...]]:
    """THE ORACLE of whose summary is whose (LODESTAR 2.9, R-A193-22): Unique ID -> the summary
    tasks over it, nearest first, by the file's own ``OutlineNumber`` ("1.4.2" stands under "1.4"
    and "1"). The program reads another part of the file (its tasks' order and ``OutlineLevel``)."""
    root = ET.fromstring(data)
    ns = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
    number: dict[str, str] = {}
    at: dict[str, str] = {}
    for t in root.iter(f"{ns}Task"):
        uid = t.findtext(f"{ns}UID")
        if uid is None or t.findtext(f"{ns}IsNull") == "1":
            continue
        number[uid] = t.findtext(f"{ns}OutlineNumber") or ""
        if number[uid] and t.findtext(f"{ns}Summary") == "1":
            at[number[uid]] = uid
    out: dict[str, tuple[str, ...]] = {}
    for uid, n in number.items():
        parts = n.split(".")
        over = (".".join(parts[:k]) for k in range(len(parts) - 1, 0, -1))
        out[uid] = tuple(at[up] for up in over if up in at)
    return out


def _d2b_files(c: ScheduleCase) -> tuple[bytes, bytes]:
    """``(current, prior)`` as bytes — ``prior`` empty on a Timeline case."""
    if c.current == pop.SSI:
        prior, current = (gzip.decompress((FIXTURES / rel).read_bytes()) for rel in SSI_PAIR)
        return current, prior
    return c.current, c.prior or b""


def _summaries(c: ScheduleCase) -> tuple[tuple[CaseItem, CaseItem], ...]:
    """Each ``(summary, task)`` of a D2b case where both are asked for and the task stands under
    the summary in its own file (:func:`outline_of`): the CURRENT file for a task it holds — and a
    summary only PRIOR has, for each task that stood under it there."""
    current, prior = _d2b_files(c)
    now, then = outline_of(current), outline_of(prior) if prior else {}
    by = {uid: item for item, uid in _d2b_items(c)}
    out = []
    for uid, item in by.items():
        over = then[uid] if item[4] == "removed" else now[uid]
        gone = [up for up in then.get(uid, ()) if up in by and by[up][4] == "removed"]
        out += [(by[up], item) for up in dict.fromkeys([*over, *gone]) if up in by]
    return tuple(out)


def _d2b_read(c: ScheduleCase) -> tuple[_Read, _Read]:
    """``(current, prior)`` as :func:`_read_file` reads the case's files (``prior`` empty on a
    Timeline case); the SSI pair from its committed files (Large Test File the PRIOR)."""
    current, prior = _d2b_files(c)
    ssi = c.current == pop.SSI
    return _read_file(current, ssi), _read_file(prior, ssi) if prior else {}


def _touches(start: dt.date, finish: dt.date, window: tuple[dt.date, dt.date] | None) -> bool:
    return window is None or (start <= window[1] and finish >= window[0])


def _d2b_items(c: ScheduleCase) -> tuple[tuple[CaseItem, str], ...]:
    """Every item a D2b case asks for, with its Unique ID: on a Timeline each flagged task that
    touches the window; on a pair a task in both files ``matched`` (kept when its CURRENT or its
    PRIOR dates touch the window — the operator's 2026-09-23 ruling), one in CURRENT only a
    ``row``, one in PRIOR only ``removed`` (its PRIOR dates)."""
    cur, pri = _d2b_read(c)
    w = c.window

    def item(t: tuple[str, str, dt.date, dt.date, bool], role: str) -> CaseItem:
        return (t[0], t[1], t[2].isoformat(), t[3].isoformat(), role)

    if c.kind == "timeline":
        return tuple((item(t, "row"), u) for u, t in cur.items() if _touches(t[2], t[3], w))
    out = []
    for u, t in cur.items():
        if u in pri and (_touches(t[2], t[3], w) or _touches(pri[u][2], pri[u][3], w)):
            out.append((item(t, "matched"), u))
        elif u not in pri and _touches(t[2], t[3], w):
            out.append((item(t, "row"), u))
    out += [
        (item(t, "removed"), u) for u, t in pri.items() if u not in cur and _touches(t[2], t[3], w)
    ]
    return tuple(out)


def _items(dc: DeckCase) -> tuple[CaseItem, ...]:
    """Every item the case asks for, from the rows THIS side wrote (never the product's read)."""
    if dc.schedule is not None:
        return tuple(it for it, _uid in _d2b_items(dc.schedule))
    if dc.sched is not None:
        s = dc.sched
        if dc.kind == "timeline":
            return tuple(
                (t.lane, t.name, t.start.date().isoformat(), t.finish.date().isoformat(), "row")
                for t in s.tasks
            )
        before = {t.uid for t in s.prior}
        now = {t.uid for t in s.tasks}
        cur = [
            (t.lane, t.name, t.start.date().isoformat(), t.finish.date().isoformat(), role)
            for t in s.tasks
            for role in ("matched" if t.uid in before else "row",)
        ]
        gone = [
            (t.lane, t.name, t.start.date().isoformat(), t.finish.date().isoformat(), "removed")
            for t in s.prior
            if t.uid not in now
        ]
        return (*cur, *gone)
    c = dc.case
    assert c is not None
    risks = [
        (lane, name, d.isoformat(), d.isoformat(), "risk") for lane, name, _i, _p, d in c.risks
    ]
    if c.kind == "timeline":
        rows = [(r[1], r[2], r[3].isoformat(), r[4].isoformat(), "row") for r in c.rows]
        return (*rows, *risks)
    before = {r[0] for r in c.prior}
    have = {r[0] for r in c.rows}
    cur = [
        (r[1], r[2], r[3].isoformat(), r[4].isoformat(), "matched" if r[0] in before else "row")
        for r in c.rows
    ]
    gone = [
        (r[1], r[2], r[3].isoformat(), r[4].isoformat(), "removed")
        for r in c.prior
        if r[0] not in have
    ]
    return (*cur, *gone, *risks)


def _sides(c: ScheduleCase) -> tuple[tuple[CaseItem, Side, Side], ...]:
    """R-16 — each MATCHED row of a D2b pair with its PRIOR and its CURRENT side as the case's own
    files give them (:func:`_read_file`: ``(start, finish, milestone)``, a milestone at its
    finish) — what d.19 judges against the case's window."""
    if c.kind != "compare":
        return ()
    cur, pri = _d2b_read(c)

    def side(t: tuple[str, str, dt.date, dt.date, bool]) -> Side:
        return (t[2].isoformat(), t[3].isoformat(), t[4])

    return tuple(
        (it, side(pri[uid]), side(cur[uid])) for it, uid in _d2b_items(c) if it[4] == "matched"
    )


def _extras(dc: DeckCase) -> tuple[tuple[tuple[str, ...], tuple[tuple[str, str], ...]], ...]:
    if dc.schedule is not None:
        # D2b's ``values`` (R-6, by hand per Unique ID), keyed by the row's WHOLE item (R-7) —
        # none on a REMOVED row (no current side; d.14 exempts it)
        values = dict(dc.schedule.values)
        return tuple(
            (it, values[uid])
            for it, uid in _d2b_items(dc.schedule)
            if uid in values and it[4] != "removed"
        )
    s = dc.sched
    if s is None or not s.selected:
        return ()
    out = []
    for t in s.tasks:
        run = tuple(
            (field_label(at), t.values[at])
            for at in s.selected
            if at < len(t.values) and t.values[at]
        )
        if run:
            out.append(((t.lane, t.name), run))
    return tuple(out)


def deck_expect(dc: DeckCase, st: Any, old: Any) -> DeckExpect:
    """What ``dc`` asks of its deck — its rows, its swimlanes in first-seen order, its title, its
    selected extras in selection order, the unselected sentinel, the session's links, and the
    OLD seam's ``left_off`` / ``layout_json`` / ``label_pt`` (d.12); is it one of the five."""
    items = _items(dc)
    lanes = tuple(dict.fromkeys(lane for lane, *_rest in items))
    if dc.kind == "compare":
        title = page_compare.onepager_compare_title(st)
        made = st.onepager_compare_links
        old_json = compare_engine.compare_layout_json(old)
    else:
        title = page_timeline.onepager_title(st)
        made = st.onepager_links
        old_json = layout_engine.layout_json(old)
    unselected: tuple[str, ...] = (SENTINEL,) if dc.sched is not None else ()
    window: tuple[str, str] | None = None
    sides: tuple[tuple[CaseItem, Side, Side], ...] = ()
    summaries: tuple[tuple[CaseItem, CaseItem], ...] = ()
    if dc.schedule is not None:
        # every builders' task stores UNSELECTED in its unselected Owner; S7 one the sentinel;
        # C2's unflagged target is named LEFT_OUT (only its Unique ID may be said)
        unselected = (UNSELECTED, pop.SENTINEL, LEFT_OUT)
        # R-16: the case's OWN input window (the one put on the session) and each matched
        # row's two sides, for d.19 — never the layout's t0 / t1
        w = dc.schedule.window
        window = None if w is None else (w[0].isoformat(), w[1].isoformat())
        sides = _sides(dc.schedule)
        summaries = _summaries(dc.schedule)
    return DeckExpect(
        items=items,
        lanes=lanes,
        title=title,
        extras=_extras(dc),
        unselected=unselected,
        links=tuple((ln.pred, ln.succ, ln.kind) for ln in made),
        old_left_off=tuple(old.left_off),
        old_layout_json=json.loads(json.dumps(old_json)),
        old_label_pt=float(old.label_pt),
        at_the_floor=dc.ident.startswith(AT_THE_FLOOR_PREFIXES),
        # ``trial`` stays None here: stage Pa (G2) wires the layout's own one-page trial
        trial=None,
        window=window,
        sides=sides,
        summaries=summaries,
    )


def deck_seam(kind: str) -> Callable[..., Any] | None:
    """The page's deck seam (PLAN-R's names), or ``None`` while it does not exist."""
    if kind == "compare":
        return getattr(page_compare, "onepager_compare_deck", None)
    return getattr(page_timeline, "onepager_deck", None)


def build_deck(dc: DeckCase, seen: Callable[[Any], None] | None = None) -> tuple[Any, DeckExpect]:
    """``(deck, expectation)`` for one case: the deck through the page's own seam (as its
    ``deck_json`` gives it when the layout has one — then with what ``deck_notes`` read on the
    ``Deck`` object, under ``OBJECT_NOTES``, for d.17), the expectation from the case and the OLD
    seam. Skips while the seam does not exist. ``seen`` is handed the ``Deck`` object itself."""
    seam = deck_seam(dc.kind)
    if seam is None:
        pytest.skip(f"the deck seam for {dc.kind} does not exist yet (stage Pa builds it)")
    st = session(dc)
    deck = seam(st, today(dc))
    assert deck is not None, dc.ident
    if seen is not None:
        seen(deck)
    to_json = getattr(layout_engine, "deck_json", None)
    if dc.kind == "compare":
        to_json = getattr(compare_engine, "compare_deck_json", to_json)
    if to_json is not None:
        reader = getattr(layout_engine, "deck_notes", None)
        notes = None if reader is None else [str(n) for n in reader(deck)]
        deck = to_json(deck)
        if isinstance(deck, (str, bytes)):
            deck = json.loads(deck)
        if notes is not None:
            deck = {**deck, OBJECT_NOTES: notes}
    # ``trial`` (stage Pa): the layout's OWN one-page trial, from ONE private helper per seam
    helper = page_compare._compare_deck_trial if dc.kind == "compare" else page_timeline._deck_trial
    return deck, replace(deck_expect(dc, st, old_layout(dc)), trial=helper(st, today(dc)))
