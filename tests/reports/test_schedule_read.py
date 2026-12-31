"""LODESTAR's standard-library schedule reader, held to the product importer.

``reports/schedule_read.py`` reads an MS Project XML (MSPDI) document with nothing but the standard
library, because LODESTAR cannot carry the product's pydantic importer. Its claim is that what it
reads IS what ``importers.mspdi.parse_mspdi`` reads. The oracles here are never the reader itself:

* the product importer — over every tracked MSPDI fixture, and over small documents written to
  reach the rules the fixtures do not (calendar chains, exceptions, odd lags, refused files, dates
  in forms only the product's parser reads);
* the product's own scalar helpers — fed thousands of strings beside the reader's;
* values worked out by hand, in the comments, for what a page shows (:func:`display`,
  :func:`select`, :func:`guess_mapping`), on documents shaped like the reference conversions of
  ``Project5.mpp`` and ``Large_Test_File.mpp``.

Every test was seen to fail first, by breaking the rule it pins in a scratch copy of the module;
each docstring names that break. Nothing here needs a browser, and only one test needs Java: the
split-bars test that reads each committed ``.mpp`` through LODESTAR's bridge (it skips by name
where there is no Java, as ``test_schedule_splits.py``'s do).
"""

from __future__ import annotations

import ast
import contextlib
import dataclasses
import datetime as dt
import gzip
import hashlib
import io
import random
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from reports import splits_oracle as so
from reports import test_schedule_splits as splits
from schedule_forensics.importers import _common as product_common
from schedule_forensics.importers import mspdi as product_mspdi
from schedule_forensics.importers.mspdi import decode_mspdi_bytes, parse_mspdi_text
from schedule_forensics.model import source_values as product_values
from schedule_forensics.model.schedule import Schedule as ProductSchedule
from schedule_forensics.model.source_values import ImporterError
from schedule_forensics.model.units import minutes_to_days
from schedule_forensics.reports import onepager
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import schedule_slack as ss
from schedule_forensics.reports.schedule_read import FieldMapping, ScheduleError

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures"
MODULES = (Path(sr.__file__), Path(ss.__file__))
NS = 'xmlns="http://schemas.microsoft.com/project"'


# --- small documents ---------------------------------------------------------------------------


def _times(*spans: tuple[str, str]) -> str:
    blocks = "".join(
        f"<WorkingTime><FromTime>{a}</FromTime><ToTime>{b}</ToTime></WorkingTime>" for a, b in spans
    )
    return f"<WorkingTimes>{blocks}</WorkingTimes>"


_DAY = _times(("08:00:00", "12:00:00"), ("13:00:00", "17:00:00"))


def _weekday(day_type: int, times: str | None) -> str:
    """One ``<WeekDay>``: ``times`` is its working-times XML, ``None`` for a day off."""
    body = "<DayWorking>0</DayWorking>" if times is None else f"<DayWorking>1</DayWorking>{times}"
    return f"<WeekDay><DayType>{day_type}</DayType>{body}</WeekDay>"


def _week(days: dict[int, str | None] | None = None) -> str:
    """A ``<WeekDays>`` block; by default Monday to Friday, 08-12 and 13-17."""
    plan = {1: None, 2: _DAY, 3: _DAY, 4: _DAY, 5: _DAY, 6: _DAY, 7: None}
    plan.update(days or {})
    return "".join(_weekday(day_type, times) for day_type, times in plan.items())


def _calendar(uid: str, body: str, *, name: str = "Standard", base: str = "-1") -> str:
    return (
        f"<Calendar><UID>{uid}</UID><Name>{name}</Name>"
        f"<BaseCalendarUID>{base}</BaseCalendarUID>{body}</Calendar>"
    )


def _dated(day_from: str, day_to: str, *, working: bool = False) -> str:
    """An old-style dated ``<WeekDay>`` (DayType 0) — how the converter writes an exception."""
    return (
        f"<WeekDay><DayType>0</DayType><DayWorking>{int(working)}</DayWorking><TimePeriod>"
        f"<FromDate>{day_from}T00:00:00</FromDate><ToDate>{day_to}T23:59:00</ToDate>"
        "</TimePeriod></WeekDay>"
    )


def _exception(day_from: str, day_to: str, *, working: bool = False, occurrences: str = "") -> str:
    count = f"<Occurrences>{occurrences}</Occurrences>" if occurrences else ""
    return (
        f"<Exception><TimePeriod><FromDate>{day_from}T00:00:00</FromDate>"
        f"<ToDate>{day_to}T23:59:00</ToDate></TimePeriod>{count}"
        f"<DayWorking>{int(working)}</DayWorking></Exception>"
    )


_STANDARD = _calendar("1", f"<WeekDays>{_week()}</WeekDays>")


def _task(uid: object, start: str = "", finish: str = "", *children: str, name: str = "") -> str:
    parts = [f"<UID>{uid}</UID>", f"<Name>{name or f'Activity {uid}'}</Name>"]
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    return f"<Task>{''.join(parts)}{''.join(children)}</Task>"


def _link(pred: object, kind: object = 1, lag: object = 0, fmt: object = 7) -> str:
    parts = [f"<PredecessorUID>{pred}</PredecessorUID>"]
    if kind is not None:
        parts.append(f"<Type>{kind}</Type>")
    if lag is not None:
        parts.append(f"<LinkLag>{lag}</LinkLag>")
    if fmt is not None:
        parts.append(f"<LagFormat>{fmt}</LagFormat>")
    return f"<PredecessorLink>{''.join(parts)}</PredecessorLink>"


def _value(field_id: object, text: str, extra: str = "") -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{text}</Value>{extra}"
        "</ExtendedAttribute>"
    )


def _define(field_id: object, name: str = "", alias: str = "") -> str:
    parts = [f"<FieldID>{field_id}</FieldID>"]
    if name:
        parts.append(f"<FieldName>{name}</FieldName>")
    if alias:
        parts.append(f"<Alias>{alias}</Alias>")
    return f"<ExtendedAttribute>{''.join(parts)}</ExtendedAttribute>"


def _baseline(number: object, start: str = "", finish: str = "", extra: str = "") -> str:
    parts = [f"<Number>{number}</Number>"]
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    return f"<Baseline>{''.join(parts)}{extra}</Baseline>"


def _doc(
    tasks: str = "",
    *,
    calendars: str = _STANDARD,
    start: str | None = "2026-03-02T08:00:00",
    calendar_uid: str | None = "1",
    head: str = "",
    defs: str = "",
    root: str = f"<Project {NS}>",
    close: str = "</Project>",
) -> str:
    """A whole MSPDI document. 2026-03-02 is a Monday."""
    parts = ['<?xml version="1.0" encoding="UTF-8"?>', root]
    if start is not None:
        parts.append(f"<StartDate>{start}</StartDate>")
    if calendar_uid is not None:
        parts.append(f"<CalendarUID>{calendar_uid}</CalendarUID>")
    parts.append(head)
    if defs:
        parts.append(f"<ExtendedAttributes>{defs}</ExtendedAttributes>")
    parts.append(f"<Calendars>{calendars}</Calendars><Tasks>{tasks}</Tasks>{close}")
    return "".join(parts)


def _read(document: str) -> sr.Schedule:
    return sr.read_mspdi(document.encode("utf-8"), "synthetic.xml")


# --- the differential: this reader beside the product importer -------------------------------


def _calendar_fields(calendar: Any) -> tuple[object, ...]:
    """A calendar's pattern, field for field, from either model."""
    mine = isinstance(calendar, sr.SchedCalendar)
    return (
        calendar.uid,
        calendar.name,
        calendar.minutes_per_day if mine else calendar.working_minutes_per_day,
        calendar.work_weekdays,
        calendar.holidays,
        calendar.working_days,
        calendar.day_segments,
    )


def _disagreements(product: ProductSchedule, mine: sr.Schedule) -> tuple[int, list[str]]:
    """``(values compared, what differs)`` between the product's reading and this reader's."""
    compared = 0
    differs: list[str] = []

    def same(what: str, theirs: object, ours: object) -> None:
        nonlocal compared
        compared += 1
        if theirs != ours:
            differs.append(f"{what}: product {theirs!r}, reader {ours!r}")

    same("population", [t.unique_id for t in product.tasks], [t.uid for t in mine.tasks])
    same("project start", product.project_start, mine.project_start)
    same("status date", product.status_date, mine.status_date)
    same("title", product.project_title or "", mine.title)
    same(
        "declared minutes per day",
        product.calendar.declared_minutes_per_day,
        mine.declared_minutes_per_day,
    )
    same("minutes per day", product.calendar.working_minutes_per_day, mine.minutes_per_day)
    same("project calendar", _calendar_fields(product.calendar), _calendar_fields(mine.calendar))
    used = {t.calendar_uid for t in product.tasks if t.calendar_uid is not None}
    used.add(product.calendar.uid)
    same(
        "task calendars",
        {c.uid: _calendar_fields(c) for c in product.calendars if c.uid in used},
        {c.uid: _calendar_fields(c) for c in mine.calendars},
    )
    same(
        "links",
        [
            (r.predecessor_id, r.successor_id, r.type.value, r.lag_minutes)
            for r in product.relationships
        ],
        [(link.pred, link.succ, link.kind, link.lag_minutes) for link in mine.links],
    )
    # the product keys a custom value by its label: the alias, else the raw name, else the id
    label = {f.key: f.alias or f.raw or f.key[4:] for f in mine.fields if f.group == "custom"}
    by_uid = {task.uid: task for task in mine.tasks}
    for theirs in product.tasks:
        ours = by_uid.get(theirs.unique_id)
        if ours is None:
            continue
        who = f"UID {theirs.unique_id}"
        same(f"{who} name", theirs.name, ours.name)
        same(f"{who} start", theirs.start, ours.start)
        same(f"{who} finish", theirs.finish, ours.finish)
        same(f"{who} percent", theirs.percent_complete, ours.percent)
        same(f"{who} milestone", theirs.is_milestone, ours.milestone)
        same(f"{who} summary", theirs.is_summary, ours.summary)
        same(f"{who} active", theirs.is_active, ours.active)
        same(f"{who} manual", theirs.is_manual, ours.manual)
        same(f"{who} calendar", theirs.calendar_uid, ours.calendar_uid)
        same(f"{who} duration", theirs.duration_minutes, ours.duration_minutes)
        same(f"{who} wbs", theirs.wbs or "", ours.wbs)
        same(f"{who} outline level", theirs.outline_level, ours.outline_level)
        if (
            sr.value(ours, "bl:0:Start")
            or sr.value(ours, "bl:0:Finish")
            or not any(key.startswith("bl:") for key, _ in ours.values)
        ):
            # the product's "else the first block" fallback is pinned apart, below
            same(
                f"{who} baseline start",
                theirs.baseline_start,
                sr._parse_datetime(sr.value(ours, "bl:0:Start") or None),
            )
            same(
                f"{who} baseline finish",
                theirs.baseline_finish,
                sr._parse_datetime(sr.value(ours, "bl:0:Finish") or None),
            )
        custom: dict[str, str] = {}
        for key, stored in ours.values:
            if key.startswith("ext:"):
                custom.setdefault(label[key], stored)  # the product keeps the first per label
        same(f"{who} custom fields", theirs.custom_fields, tuple(custom.items()))
    return compared, differs


def _root_tag(data: bytes) -> str:
    """The document's root element name, by the standard library's own parser (not the reader's)."""
    try:
        for _event, element in ET.iterparse(io.BytesIO(data), events=("start",)):
            return str(element.tag).rpartition("}")[2]
    except ET.ParseError:
        pass
    return ""


def _corpus() -> list[str]:
    """Every MSPDI fixture: an ``.xml`` or ``.xml.gz`` under ``tests/fixtures`` whose root is
    ``<Project>`` (one of them opens with a 4.6 KB comment, so the root is parsed, not sniffed)."""
    found = []
    for path in sorted(FIXTURES.rglob("*")):
        if path.name.endswith((".xml", ".xml.gz")) and path.is_file():
            relative = path.relative_to(FIXTURES).as_posix()
            if _root_tag(_bytes(relative)) == "Project":
                found.append(relative)
    return found


@cache
def _bytes(relative: str) -> bytes:
    data = (FIXTURES / relative).read_bytes()
    return gzip.decompress(data) if relative.endswith(".gz") else data


@cache
def _pair(relative: str) -> tuple[ProductSchedule, sr.Schedule]:
    """One fixture through both readers — parsed once for the whole module."""
    data = _bytes(relative)
    text = data.decode("utf-8-sig", errors="replace")
    return parse_mspdi_text(text, source_file=relative), sr.read_mspdi(data, relative)


CORPUS = _corpus()


# --- scalar readers beside the product's own -------------------------------------------------

_DATE_SEEDS = (
    "2026-03-02T08:00:00",
    "2026-03-02 08:00:00",
    "2026-03-02T08:00",
    "2026-03-02",
    "2026-03-02T16:59:59.5",
    "2026-03-02T16:59:59.123456789",
    "2026-03-02T08:00:00Z",
    "2026-03-02T08:00:00+05:30",
    "2026-03-02T08:00-08:00",
    "1984-01-01T00:00:00",
    "1985-01-01T00:00:00",
    "0001-01-01T00:00:00",
    "2026-02-29T08:00:00",
    "2024-02-29T23:59:59",
    "2026-12-31T23:59:59",
    "9999-12-31T23:59:59",
)
#: Forms the reader must READ (and read as the product does), so the "or not at all" half of the
#: claim cannot be met by reading nothing.
_MUST_READ = {
    "2026-03-02T08:00:00": dt.datetime(2026, 3, 2, 8),
    "2026-03-02 08:00:00": dt.datetime(2026, 3, 2, 8),
    "2026-03-02T08:00": dt.datetime(2026, 3, 2, 8),
    "2026-03-02": dt.datetime(2026, 3, 2),
    "  2026-03-02T17:00:00  ": dt.datetime(2026, 3, 2, 17),
    "2026-03-02T16:59:59.5": dt.datetime(2026, 3, 2, 16, 59, 59, 500000),
    "2026-03-02T08:00:00Z": dt.datetime(2026, 3, 2, 8),
    "2026-03-02T08:00:00+05:30": dt.datetime(2026, 3, 2, 8),
    "2026-03-02T08:00:00-08:00": dt.datetime(2026, 3, 2, 8),
}


def _date_strings() -> list[str]:
    """The seeds, and 6,000 one- and two-character corruptions of them (fixed seed)."""
    rng = random.Random(20261201)
    alphabet = "0123456789-:T Zz+.,/W\u0661\u0662\u0663\uff11"
    out = list(_DATE_SEEDS) + list(_MUST_READ)
    out += ["", "   ", "garbage", "2026-03-02+05:00", "2026-03-02T08:00:00+25:00"]
    out += ["2026-03-02T08:00:00+05:60", "\u0662\u0660\u0662\u0666-\u0660\u0663-\u0660\u0662"]
    out += ["2026-03-02T24:00:00", "2026-03-02T08", "20260302T080000", "2026-W10-1"]
    for _ in range(6000):
        text = list(rng.choice(_DATE_SEEDS))
        for _ in range(rng.choice((1, 1, 2))):
            at = rng.randrange(len(text) + 1)
            action = rng.choice(("digit", "digit", "replace", "insert", "delete"))
            if action == "digit":  # another digit in a digit's place: often still a date
                places = [i for i, ch in enumerate(text) if ch in "0123456789"]
                text[rng.choice(places)] = rng.choice("0123456789")
            elif action == "insert" or at == len(text):
                text.insert(at, rng.choice(alphabet))
            elif action == "replace":
                text[at] = rng.choice(alphabet)
            else:
                del text[at]
        out.append("".join(text))
    return out


def test_a_date_is_read_as_the_product_reads_it_or_not_at_all() -> None:
    """Every string the reader takes for a date is a date to the product's ``parse_datetime`` and
    the SAME instant; the reader may decline a form the product reads, never the reverse.

    Seen red: dropping ``re.ASCII`` from the pattern (an Arabic-Indic year is then read where
    ``fromisoformat`` reads nothing); letting an offset follow a bare date; dropping the 1985
    sentinel rule; dropping the range check on the offset."""
    read = 0
    for text in _date_strings():
        ours = sr._parse_datetime(text)
        theirs = product_values.parse_datetime(text)
        assert ours is None or ours == theirs, (text, ours, theirs)
        read += ours is not None
    assert read > 1000, f"only {read} strings were read as dates — the comparison proves little"
    for text, expected in _MUST_READ.items():
        assert sr._parse_datetime(text) == expected == product_values.parse_datetime(text), text


def _span_strings() -> list[str]:
    rng = random.Random(7)
    out = ["PT0H0M0S", "PT8H0M0S", "PT405H5M30S", "PT0H0M29S", "PT0H0M30S", "P1DT0H0M0S"]
    out += ["PT1.5H", "P2D", "PT", "P", "", "  ", "PT8H0M0S ", "PT-8H0M0S", "-PT8H", "P1W", "8H"]
    out += ["PT0.5M", "PT0H0M89.9S", "PT1H2.5M", "P0.25DT6H", "PT\u0663H", "pt8h", "PT8H0M0S\n"]
    for _ in range(3000):
        hours, minutes, seconds = rng.randrange(5000), rng.randrange(120), rng.randrange(120)
        shape = rng.randrange(6)
        if shape == 0:
            out.append(f"PT{hours}H{minutes}M{seconds}S")
        elif shape == 1:
            out.append(f"PT{hours}H{minutes}M{seconds}.{rng.randrange(10)}S")
        elif shape == 2:
            out.append(f"P{rng.randrange(40)}DT{hours}H")
        elif shape == 3:
            out.append(f"PT{minutes}M{seconds}S")
        elif shape == 4:
            out.append(f"PT{hours}.{rng.randrange(100):02d}H")
        else:
            out.append(f"PT{hours}H{rng.choice('-+ x')}{minutes}M0S")
    return out


def test_a_duration_is_the_products_minutes_and_unreadable_where_the_product_refuses() -> None:
    """``_span_minutes`` equals ``iso_duration_to_minutes`` on every span the product reads and is
    ``None`` exactly where the product raises.

    Seen red: rounding half to even instead of half up (``PT0H0M30S`` reads 0, the product 1);
    counting a ``D`` as a working day of 480 instead of the 1,440 the product counts."""
    read = 0
    for text in _span_strings():
        try:
            theirs: int | None = product_values.iso_duration_to_minutes(text)
        except ImporterError:
            theirs = None
        assert sr._span_minutes(text) == theirs, text
        read += theirs is not None
    assert read > 2000


def test_a_stored_slack_rounds_as_the_products_round_does() -> None:
    """Tenths of a minute to minutes: the reader's exact half-to-even is the product's
    ``round(raw / 10)`` for every integer tried (``mspdi.py:425``) — 4805 is 480, 4815 is 482.

    Seen red: rounding half up (4805 reads 481)."""
    for tenths in [*range(-60_000, 60_001), 10**12 + 5, -(10**12) - 5, 2**53 + 5]:
        assert sr._tenths_to_minutes(tenths) == round(tenths / 10), tenths
    assert (sr._tenths_to_minutes(4805), sr._tenths_to_minutes(4815)) == (480, 482)


def test_working_times_and_the_dominant_day_are_the_products() -> None:
    """A working-time block and the dominant day length, beside ``_common``'s own functions.

    Seen red: reading a ``00:00`` finish as zero instead of 24:00 (a 24-hour day vanishes);
    breaking a tie of day lengths toward the SHORTER day."""
    clocks = ["08:00", "8:00", "08:00:00", "12:30:59", "00:00", "24:00", "24:30", "25:00", "08:60"]
    clocks += ["", " 17:00 ", "1700", "aa:bb", "\u0661\u0667:00", "7", "007:00"]
    for start in [*clocks, None]:
        for finish in [*clocks, None]:
            assert sr._working_time_span(start, finish) == product_common.working_time_span(
                start, finish
            ), (start, finish)
    rng = random.Random(3)
    for _ in range(2000):
        totals = [rng.choice((0, 240, 480, 540, 600, 1440)) for _ in range(rng.randrange(8))]
        assert sr._dominant_day_minutes(totals) == product_common.dominant_day_minutes(totals)
    assert sr._dominant_day_minutes([480, 480, 600, 600]) == 600


def test_the_slides_date_form_is_the_one_pagers_own() -> None:
    """``display`` writes a date exactly as ``reports.onepager.mdy`` does (``9/1/26``), every day
    of four years.

    Seen red: zero-padding the day (``9/01/26``)."""
    day = dt.date(2024, 1, 1)
    while day < dt.date(2028, 1, 1):
        assert sr._show_date(f"{day.isoformat()}T17:00:00") == onepager.mdy(day), day
        day += dt.timedelta(days=1)
    assert sr._show_date("2026-09-01T08:00:00") == "9/1/26"


def test_a_shown_date_reads_back_as_its_own_date_every_year() -> None:
    """Lead A189's round-2 ruling (the re-verifier's lead item 5): a date this module shows — a
    slide's date column, an Excel column, the DATA drawer — follows ``onepager.mdy``'s window: two
    digits only for 2000-2068, four for every other year, so a cell re-read as a list
    (``onepager.parse_date``) is its own date. Every year from the first real one this module
    shows (``_MIN_REAL_YEAR``, 1985; an earlier one is shown as nothing) to 9998. Red on
    ``4308620`` (two digits for every year: ``3/1/75`` for 2075 read back as 1975, ``3/1/85`` for
    2185 as 1985)."""
    assert sr._show_date("1984-12-31T17:00:00") == ""
    wrong = [
        year
        for year in range(sr._MIN_REAL_YEAR, 9999)
        if (shown := sr._show_date(f"{year:04d}-03-01T08:00:00"))
        != onepager.mdy(dt.date(year, 3, 1))
        or onepager.parse_date(shown) != (dt.date(year, 3, 1),) * 2
    ]
    assert wrong == []


# --- documents written to reach the rules the fixtures do not -------------------------------

_CALENDAR_CASES: dict[str, str] = {
    # a derived calendar with no week of its own takes its base's week and adds its exceptions
    "a derived calendar inherits its base week": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD
        + _calendar("2", f"<WeekDays>{_dated('2026-03-04', '2026-03-04')}</WeekDays>", base="1"),
    ),
    "a base chain that loops is walked once": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar("1", "", base="2")
        + _calendar("2", f"<WeekDays>{_week()}</WeekDays>", base="1"),
    ),
    "dated week-day entries are exceptions, working and not": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week()
            + _dated("2026-03-04", "2026-03-05")
            + _dated("2026-03-07", "2026-03-07", working=True)
            + _dated("2026-03-08", "2026-03-08")  # a Sunday holiday changes nothing
            + _dated("2026-03-10", "2026-03-10", working=True)  # a working weekday: nothing
            + "</WeekDays>",
        ),
    ),
    "a holiday recovered as a working day is an extra working day": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            f"<WeekDays>{_week()}{_dated('2026-03-04', '2026-03-04')}</WeekDays><Exceptions>"
            + _exception("2026-03-04", "2026-03-04", working=True)
            + "</Exceptions>",
        ),
    ),
    "a recurring exception is skipped, a contiguous one is kept": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            f"<WeekDays>{_week()}</WeekDays><Exceptions>"
            + _exception("2026-03-09", "2026-03-13", occurrences="2")
            + _exception("2026-03-16", "2026-03-18", occurrences="3")
            + _exception("2026-03-23", "2026-03-23", occurrences="1")
            + _exception("2026-03-25", "2026-03-26")
            + "</Exceptions>",
        ),
    ),
    "an exception range is capped at 366 days": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            f"<WeekDays>{_week()}{_dated('2027-01-01', '2029-06-30')}</WeekDays>",
        ),
    ),
    "an inverted or half-dated exception is nothing": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            f"<WeekDays>{_week()}{_dated('2026-03-06', '2026-03-04')}"
            "<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod>"
            "<FromDate>2026-03-11T00:00:00</FromDate></TimePeriod></WeekDay>"
            # inverted within ONE day: a count of days alone would keep it
            "<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking><TimePeriod>"
            "<FromDate>2026-03-12T17:00:00</FromDate><ToDate>2026-03-12T08:00:00</ToDate>"
            "</TimePeriod></WeekDay></WeekDays>",
        ),
    ),
    "a yes or no is also spelled true and false": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + "".join(
                f"<WeekDay><DayType>{d}</DayType><DayWorking>{'true' if 2 <= d <= 6 else 'false'}"
                f"</DayWorking>{_DAY if 2 <= d <= 6 else ''}</WeekDay>"
                for d in range(1, 8)
            )
            + _dated("2026-03-07", "2026-03-07").replace(
                "<DayWorking>0</DayWorking>", "<DayWorking>TRUE</DayWorking>"
            )
            + "</WeekDays><Exceptions>"
            + _exception("2026-03-04", "2026-03-04").replace(
                "<DayWorking>0</DayWorking>", "<DayWorking>False</DayWorking>"
            )
            + _exception("2026-03-14", "2026-03-14").replace(
                "<DayWorking>0</DayWorking>", "<DayWorking>True</DayWorking>"
            )
            + "</Exceptions>",
        ),
    ),
    "two days of one length: the first seen gives the blocks": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week(
                dict.fromkeys(
                    (3, 4, 5, 6), _times(("07:00:00", "11:00:00"), ("12:00:00", "16:00:00"))
                )
            )
            + "</WeekDays>",
        ),
    ),
    "a working day with no working times works the default day": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week({2: _times(("08:00:00", "12:00:00")), 3: "", 4: "", 5: "", 6: ""})
            + "</WeekDays>",
        ),
    ),
    "equal counts of two day lengths resolve to the longer": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week(
                {
                    4: _times(("07:00:00", "12:00:00"), ("13:00:00", "18:00:00")),
                    5: _times(("07:00:00", "12:00:00"), ("13:00:00", "18:00:00")),
                    6: None,
                }
            )
            + "</WeekDays>",
        ),
    ),
    "one block a day carries no intraday segments": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T16:00:00"),
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week({d: _times(("08:00:00", "16:00:00")) for d in (2, 3, 4, 5, 6)})
            + "</WeekDays>",
        ),
    ),
    "a 24-hour day is written midnight to midnight": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-03T08:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD
        + _calendar(
            "2",
            "<WeekDays>"
            + _week({d: _times(("00:00:00", "00:00:00")) for d in range(1, 8)})
            + "</WeekDays>",
            name="24 Hours",
        ),
    ),
    "a week-day code outside 1 to 7 is noise": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        # 8 would be a Sunday and -2 a Thursday if the code were used as it stands
        calendars=_calendar(
            "1", f"<WeekDays>{_week({5: None})}{_weekday(8, _DAY)}{_weekday(-2, _DAY)}</WeekDays>"
        ),
    ),
    "a declared week with no working day is no calendar": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD
        + _calendar(
            "2", "<WeekDays>" + "".join(_weekday(d, None) for d in range(1, 8)) + "</WeekDays>"
        ),
    ),
    "a calendar with no week at all works the default week and keeps its exceptions": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar("1", f"<WeekDays>{_dated('2026-03-04', '2026-03-04')}</WeekDays>"),
    ),
    "no project calendar is the standard calendar": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"), calendar_uid=None
    ),
    "a project calendar the file does not hold is the standard calendar": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"), calendar_uid="77"
    ),
    "a task calendar the file does not hold is not registered": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>99</CalendarUID>")
    ),
    "a week-day code that is not a number sinks only its calendar": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD
        + _calendar("2", f"<WeekDays>{_week()}<WeekDay><DayType>x</DayType></WeekDay></WeekDays>"),
    ),
    "a working block past midnight sinks the calendar that carries segments": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD
        + _calendar(
            "2",
            "<WeekDays>"
            + _week(
                {d: _times(("08:00:00", "12:00:00"), ("23:00:00", "24:30:00")) for d in range(2, 7)}
            )
            + "</WeekDays>",
        ),
    ),
    "a calendar UID that is not a number is read as zero": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_calendar("main", f"<WeekDays>{_week()}</WeekDays>"),
        calendar_uid="main",
    ),
    "a later calendar with the same UID replaces the earlier": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        calendars=_STANDARD
        + _calendar("1", f"<WeekDays>{_week({7: _DAY})}</WeekDays>", name="Six days"),
    ),
    "a late project start is moved to the calendar's first block": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"), start="2026-03-02T20:15:30"
    ),
    "a late project start on a one-block calendar is moved to midnight": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T16:00:00"),
        start="2026-03-02T17:00:00",
        calendars=_calendar(
            "1",
            "<WeekDays>"
            + _week({d: _times(("08:00:00", "16:00:00")) for d in (2, 3, 4, 5, 6)})
            + "</WeekDays>",
        ),
    ),
    "the file's own day length differs from its calendar's": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        head="<MinutesPerDay>600</MinutesPerDay><StatusDate>2026-03-05T17:00:00</StatusDate>"
        "<Title>Pump Station Refit</Title>",
    ),
    "a day length of zero or less is not the file's": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
        head="<MinutesPerDay>0</MinutesPerDay>",
    ),
}

_TASK_CASES: dict[str, str] = {
    "blank rows, the project summary, inactive and manual tasks": _doc(
        _task(0, "2026-03-02T08:00:00", "2026-03-06T17:00:00")
        + "<Task><UID>7</UID><ID>1</ID><IsNull>1</IsNull></Task>"
        + _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<Active>0</Active>")
        + _task(2, "2026-03-03T08:00:00", "2026-03-03T17:00:00", "<Manual>1</Manual>")
        + _task(3, "2026-03-04T08:00:00", "2026-03-04T17:00:00", "<Summary>true</Summary>")
        + _task(4, "2026-03-04T08:00:00", "2026-03-04T08:00:00", "<Milestone>TRUE</Milestone>")
        + "<Task><UID>5</UID><IsNull>true</IsNull><Start>2026-03-05T08:00:00</Start></Task>"
        + "<Task><UID>6</UID></Task>"
    ),
    "dates in every form the sources write": _doc(
        _task(1, "2026-03-02T08:00:00Z", "2026-03-02T17:00:00+05:30")
        + _task(2, "2026-03-03", "2026-03-03 17:00")
        + _task(3, "1984-01-01T00:00:00", "0001-01-01T00:00:00")
        + _task(4, "not a date", "2026-13-40T08:00:00")
        + _task(5, "  2026-03-05T08:00:00  ", "2026-03-05T16:59:59.99")
        + _task(6, "2026-03-06T08:00:00", "")
    ),
    "percent, durations, levels and calendars at their edges": _doc(
        _task(1, "", "", "<PercentComplete>150</PercentComplete><Duration>PT8H0M0S</Duration>")
        + _task(2, "", "", "<PercentComplete>-5</PercentComplete><Duration>P1DT2H</Duration>")
        + _task(3, "", "", "<PercentComplete>NaN</PercentComplete><Duration>PT0H0M30S</Duration>")
        + _task(4, "", "", "<PercentComplete>33.5</PercentComplete><Duration>PT1.25H</Duration>")
        + _task(5, "", "", "<PercentComplete>Infinity</PercentComplete><Duration></Duration>")
        + _task(6, "", "", "<OutlineLevel>deep</OutlineLevel><CalendarUID>-1</CalendarUID>")
        + _task(
            7, "", "", "<OutlineLevel>3</OutlineLevel><CalendarUID>1</CalendarUID><WBS>1.2</WBS>"
        )
        + _task(8, "", "", "<PercentComplete>1e400</PercentComplete><CalendarUID>+1</CalendarUID>")
    ),
    "baselines: the primary is number 0 wherever it stands": _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            _baseline(3, "2026-02-02T08:00:00", "2026-02-02T17:00:00"),
            _baseline(0, "2026-02-09T08:00:00", "2026-02-09T17:00:00"),
            _baseline(0, "2026-02-16T08:00:00", "2026-02-16T17:00:00"),
        )
        + _task(2, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _baseline(0))
        + _task(3, "2026-03-03T08:00:00", "2026-03-03T17:00:00")
    ),
    "custom fields: aliases, repeats and values with no definition": _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            _value(188743749, "Structures"),
            _value(188743749, "Second value under the same field"),
            _value(188743753, "1"),
            _value(188743999, "A second field sharing an alias"),
            _value(188743731, "  padded  "),
            _value(188740000, "no definition"),
            _value(188743767, ""),
            "<ExtendedAttribute><Value>no field id</Value></ExtendedAttribute>",
            _value("odd-id", "kept"),
        )
        + _task(2, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _value(188743731, "x &amp; y")),
        defs=_define(188743731, "Text1")
        + _define(188743749, "Text9", "A name the file later replaces")
        + _define(188743753, "Flag2", "Plng Pkg")
        + _define(188743767, "Number1", "VAR to Compare Finish")
        + _define(188743999, "Text13", "IPT/ SUB")
        + _define(188743975, "Flag14", "Temp Flag")
        + _define("odd-id")
        + "<ExtendedAttribute><FieldName>No id</FieldName></ExtendedAttribute>"
        + _define(188743749, "Text9", "IPT/ SUB"),
    ),
    "a prefixed namespace and none at all read alike": _doc(
        "<p:Task><p:UID>1</p:UID><p:Name>Excavate</p:Name>"
        "<p:Start>2026-03-02T08:00:00</p:Start><p:Finish>2026-03-02T17:00:00</p:Finish></p:Task>",
        root='<p:Project xmlns:p="http://schemas.microsoft.com/project">',
        close="</p:Project>",
        calendars="",
        calendar_uid=None,
        start=None,
        head="<p:StartDate>2026-03-02T08:00:00</p:StartDate>",
    )
    .replace("<Calendars></Calendars><Tasks>", "<p:Tasks>")
    .replace("</Tasks>", "</p:Tasks>"),
    "no namespace": _doc(_task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"), root="<Project>"),
    "the first of two children of one name is the one read": _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            "<Name>A second name</Name><Start>2026-04-01T08:00:00</Start>"
            "<Finish>2026-04-01T17:00:00</Finish><Duration>PT8H0M0S</Duration>"
            "<Duration>PT80H0M0S</Duration><PercentComplete>10</PercentComplete>"
            "<PercentComplete>90</PercentComplete><Milestone>0</Milestone><Milestone>1</Milestone>"
            "<CalendarUID>-1</CalendarUID><CalendarUID>1</CalendarUID><WBS>1.1</WBS><WBS>9.9</WBS>",
        )
    ),
}

_LINK_CASES: dict[str, str] = {
    "the four link types, a missing type and an unknown one": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")
        + _task(2, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, 0))
        + _task(3, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, 1))
        + _task(4, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, 2))
        + _task(5, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, 3))
        + _task(6, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, None))
        + _task(7, "2026-03-03T08:00:00", "2026-03-03T17:00:00", _link(1, 9))
    ),
    "a lag is tenths of a minute, rounded half up, sign kept": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")
        + _task(2, "", "", _link(1, 1, 4805))
        + _task(3, "", "", _link(1, 1, -4805))
        + _task(4, "", "", _link(1, 1, 4804))
        + _task(5, "", "", _link(1, 1, "NaN"))
        + _task(6, "", "", _link(1, 1, None, None))
        + _task(7, "", "", _link(1, 1, " 9600 "))
        + _task(8, "", "", _link(1, 1, "4800.5"))
        + _task(9, "", "", _link(1, 1, "-Infinity"))
    ),
    "a percent lag is read as the product reads it; an elapsed lag as minutes": _doc(
        _task(2, "", "", _link(1, 1, 250, 19), _link(9, 1, 250, 19), _link(3, 3, 500, 20))
        + _task(1, "", "", "<Duration>PT80H0M0S</Duration>")
        + _task(3, "", "", "<Duration>PT8H0M0S</Duration>")
        + _task(4, "", "", _link(1, 1, 28800, 8), _link(3, 1, 25, 51))
    ),
    "links to itself, out of the file and repeated are dropped": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", _link(1))
        + _task(
            2,
            "2026-03-03T08:00:00",
            "2026-03-03T17:00:00",
            _link(1, 1, 4800),
            _link(1, 1, 9600),
            _link(1, 3, 0),
            _link(404),
            _link(7),
        )
        + "<Task><UID>7</UID><IsNull>1</IsNull></Task>"
    ),
    "a link on a summary is read, and said": _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")
        + _task(2, "2026-03-02T08:00:00", "2026-03-04T17:00:00", "<Summary>1</Summary>", _link(1))
        + _task(3, "2026-03-04T08:00:00", "2026-03-04T17:00:00", _link(2), _link(1, 3))
    ),
}


def _named_cases() -> list[tuple[str, str]]:
    return [*_CALENDAR_CASES.items(), *_TASK_CASES.items(), *_LINK_CASES.items()]


@pytest.mark.parametrize(("name", "document"), _named_cases(), ids=[n for n, _ in _named_cases()])
def test_a_written_document_reads_as_the_product_reads_it(name: str, document: str) -> None:
    """Each document isolates one rule of ``importers/mspdi.py`` the tracked fixtures never
    reach; the product importer is the oracle, not this reader.

    Seen red, one break per rule (the mutation record names each): the base chain not walked,
    dated week-days ignored, the ``Occurrences`` rule dropped, the 366-day cap dropped, a
    no-times working day skipped, a tie broken to the shorter day, segments kept for a single
    block, the week-day mapping shifted, the late-start anchor dropped, blank rows read as tasks,
    the UID-0 summary rule dropped, percent not clamped, lags rounded half to even, a percent lag
    read as minutes, the link type codes swapped, duplicates kept, a value's first-wins dropped."""
    product = parse_mspdi_text(document, source_file="synthetic.xml")
    mine = _read(document)
    compared, differs = _disagreements(product, mine)
    assert not differs, f"{name}: {differs[:5]}"
    assert compared >= 9 + 13 * len(product.tasks)
    _values_are_one_per_offered_field(mine)


def _values_are_one_per_offered_field(schedule: sr.Schedule) -> None:
    """Every value a task carries sits under a field the schedule offers, once."""
    offered = {field.key for field in schedule.fields}
    for task in schedule.tasks:
        keys = [key for key, _ in task.values]
        assert len(keys) == len(set(keys)), (task.uid, keys)
        assert set(keys) <= offered, (task.uid, set(keys) - offered)


def test_the_written_documents_reach_what_they_claim_to_reach() -> None:
    """A differential agrees trivially on a document that never triggers its rule, so the rules'
    EFFECTS are pinned here against the reader's own output (the agreement above then carries
    them to the product).

    Seen red: each assertion fails under the break its rule names in the mutation record."""
    cases = {name: _read(document) for name, document in _named_cases()}
    march = dt.date(2026, 3, 1)

    def day(n: int) -> dt.date:
        return march.replace(day=n)

    assert cases["a derived calendar inherits its base week"].notes == ()
    derived = cases["a derived calendar inherits its base week"].calendars[1]
    assert (derived.uid, derived.work_weekdays, derived.holidays) == (2, (0, 1, 2, 3, 4), (day(4),))
    assert derived.day_segments == ((480, 720), (780, 1020))
    dated = cases["dated week-day entries are exceptions, working and not"].calendar
    assert dated.holidays == (day(4), day(5)) and dated.working_days == (day(7),)
    recovered = cases["a holiday recovered as a working day is an extra working day"].calendar
    assert recovered.holidays == (day(4),) and recovered.working_days == (day(4),)
    recurring = cases["a recurring exception is skipped, a contiguous one is kept"].calendar
    assert recurring.holidays == (day(16), day(17), day(18), day(23), day(25), day(26))
    capped = cases["an exception range is capped at 366 days"].calendar
    assert len(capped.holidays) == 261  # the working weekdays among 366 days from 2027-01-01
    assert capped.holidays[-1] == dt.date(2027, 12, 31)
    assert cases["an inverted or half-dated exception is nothing"].calendar.holidays == ()
    spelled = cases["a yes or no is also spelled true and false"].calendar
    assert (spelled.work_weekdays, spelled.holidays, spelled.working_days) == (
        (0, 1, 2, 3, 4),
        (day(4),),
        (day(7), day(14)),
    )
    first_seen = cases["two days of one length: the first seen gives the blocks"].calendar
    assert first_seen.day_segments == ((480, 720), (780, 1020))  # Monday's, not Tuesday's
    noise = cases["a week-day code outside 1 to 7 is noise"].calendar
    assert noise.work_weekdays == (0, 1, 2, 4)  # Thursday is off; codes 8 and -2 are not days
    default_day = cases["a working day with no working times works the default day"].calendar
    assert (default_day.minutes_per_day, default_day.day_segments) == (480, ())
    tie = cases["equal counts of two day lengths resolve to the longer"].calendar
    assert (tie.minutes_per_day, tie.day_segments) == (600, ((420, 720), (780, 1080)))
    assert tie.work_weekdays == (0, 1, 2, 3)
    block = cases["one block a day carries no intraday segments"].calendar
    assert (block.minutes_per_day, block.day_segments) == (480, ())
    full = cases["a 24-hour day is written midnight to midnight"].calendars[1]
    assert (full.minutes_per_day, full.work_weekdays, full.day_segments) == (
        1440,
        (0, 1, 2, 3, 4, 5, 6),
        (),
    )
    no_week = cases["a declared week with no working day is no calendar"]
    assert [c.uid for c in no_week.calendars] == [1] and "1 task names a calendar" in " ".join(
        no_week.notes
    )
    bare = cases[
        "a calendar with no week at all works the default week and keeps its exceptions"
    ].calendar
    assert (bare.work_weekdays, bare.holidays, bare.minutes_per_day) == (
        (0, 1, 2, 3, 4),
        (day(4),),
        480,
    )
    for name in (
        "no project calendar is the standard calendar",
        "a project calendar the file does not hold is the standard calendar",
    ):
        assert cases[name].calendar == sr.SchedCalendar() and cases[name].calendars == ()
        assert any("no project calendar that can be read" in note for note in cases[name].notes)
    assert cases["a calendar UID that is not a number is read as zero"].calendar.uid == 0
    replaced = cases["a later calendar with the same UID replaces the earlier"].calendar
    assert (replaced.name, replaced.work_weekdays) == ("Six days", (0, 1, 2, 3, 4, 5))
    sunk = cases["a working block past midnight sinks the calendar that carries segments"]
    assert [c.uid for c in sunk.calendars] == [1]
    moved = cases["a late project start is moved to the calendar's first block"]
    assert moved.project_start == dt.datetime(2026, 3, 2, 8, 0)
    assert any("read as 08:00, not 20:15" in note for note in moved.notes)
    midnight = cases["a late project start on a one-block calendar is moved to midnight"]
    assert midnight.project_start == dt.datetime(2026, 3, 2, 0, 0)
    declared = cases["the file's own day length differs from its calendar's"]
    assert (declared.declared_minutes_per_day, declared.minutes_per_day) == (600, 480)
    assert (declared.title, declared.status_date) == (
        "Pump Station Refit",
        dt.datetime(2026, 3, 5, 17),
    )
    assert any("600 minutes to a day" in note for note in declared.notes)
    assert cases["a day length of zero or less is not the file's"].declared_minutes_per_day is None

    rows = cases["blank rows, the project summary, inactive and manual tasks"]
    assert [t.uid for t in rows.tasks] == [0, 1, 2, 3, 4, 5, 6]  # 7 is blank; "true" is not "1"
    assert [(t.summary, t.active, t.manual, t.milestone) for t in rows.tasks[:5]] == [
        (True, True, False, False),
        (False, False, False, False),
        (False, True, True, False),
        (True, True, False, False),
        (False, True, False, True),
    ]
    assert (
        rows.tasks[6].name == "Task 6" and rows.notes[0] == "1 blank row of the file was skipped."
    )
    dates = cases["dates in every form the sources write"].tasks
    assert (dates[0].start, dates[0].finish) == (
        dt.datetime(2026, 3, 2, 8),
        dt.datetime(2026, 3, 2, 17),
    )
    assert (dates[1].start, dates[1].finish) == (
        dt.datetime(2026, 3, 3),
        dt.datetime(2026, 3, 3, 17),
    )
    assert [(t.start, t.finish) for t in dates[2:4]] == [(None, None), (None, None)]
    assert dates[4].finish == dt.datetime(2026, 3, 5, 16, 59, 59, 990000)
    assert dates[5].finish is None
    edges = cases["percent, durations, levels and calendars at their edges"].tasks
    # 150 clamps; -5 clamps; NaN and Infinity are noise (0); 1e400 is a number, and clamps
    assert [t.percent for t in edges] == [100.0, 0.0, 0.0, 33.5, 0.0, 0.0, 0.0, 100.0]
    assert [t.duration_minutes for t in edges[:5]] == [480, 1560, 1, 75, 0]
    assert [(t.outline_level, t.calendar_uid, t.wbs) for t in edges[5:]] == [
        (0, None, ""),
        (3, 1, "1.2"),
        (0, 1, ""),
    ]

    doubled = cases["the first of two children of one name is the one read"].tasks
    assert (doubled[0].name, doubled[0].start, doubled[0].duration_minutes) == (
        "Activity 1",
        dt.datetime(2026, 3, 2, 8),
        480,
    )
    assert (doubled[0].percent, doubled[0].milestone, doubled[0].calendar_uid, doubled[0].wbs) == (
        10.0,
        False,
        None,
        "1.1",
    )
    custom = cases["custom fields: aliases, repeats and values with no definition"]
    assert [pair for pair in custom.tasks[0].values if pair[0].startswith("ext:")] == [
        ("ext:188743749", "Structures"),  # the first of the two values under Text9
        ("ext:188743753", "1"),
        ("ext:188743999", "A second field sharing an alias"),
        ("ext:188743731", "padded"),
        ("ext:odd-id", "kept"),
    ]
    assert custom.notes[-1] == (
        "1 custom value on 1 task names a field the file does not define and cannot be offered."
    )
    # a FieldID defined twice takes its LAST definition and keeps its first place in the list
    assert [(f.key, f.label) for f in custom.fields if f.group == "custom"][:2] == [
        ("ext:188743731", "Text1"),
        ("ext:188743749", "IPT/ SUB (Text9)"),
    ]
    primary = cases["baselines: the primary is number 0 wherever it stands"].tasks[0]
    assert [pair for pair in primary.values if pair[0].startswith("bl:")] == [
        ("bl:3:Start", "2026-02-02T08:00:00"),
        ("bl:3:Finish", "2026-02-02T17:00:00"),
        ("bl:0:Start", "2026-02-09T08:00:00"),  # the FIRST block numbered 0
        ("bl:0:Finish", "2026-02-09T17:00:00"),
    ]

    types = cases["the four link types, a missing type and an unknown one"]
    assert [link.kind for link in types.links] == ["FF", "FS", "SF", "SS", "FS", "FS"]
    lags = cases["a lag is tenths of a minute, rounded half up, sign kept"]
    assert [link.lag_minutes for link in lags.links] == [481, -481, 480, 0, 0, 960, 480, 0]
    assert [link.lag_format for link in lags.links[:5]] == [7, 7, 7, 7, None]
    odd = cases["a percent lag is read as the product reads it; an elapsed lag as minutes"]
    assert [(k.pred, k.succ, k.kind, k.lag_minutes, k.lag_format, k.exact) for k in odd.links] == [
        (1, 2, "FS", 1200, 19, False),  # 25.0 % of 4,800 minutes — the product's reading
        (3, 2, "SS", 240, 20, False),  # 50.0 % of 480
        (1, 4, "FS", 2880, 8, False),  # "2 ed" read as working minutes — the product's reading
        (3, 4, "FS", 3, 51, False),  # an estimated-percent code the product reads as minutes
    ]
    assert odd.notes == (
        "1 logic link was not read: 1 to a task that is not in this file, 0 from a task to "
        "itself, 0 repeating a link already read.",
        "4 logic links carry a lag in a percent, an elapsed or an unrecognised format; driving "
        "slack is not shown for a path that crosses one.",
        "4 tasks carry no stored start or finish (4 of them active and not a summary); such a "
        "task cannot be drawn, and driving slack is not shown for a path that crosses one.",
    )
    dropped = cases["links to itself, out of the file and repeated are dropped"]
    assert [(k.pred, k.succ, k.kind, k.lag_minutes) for k in dropped.links] == [
        (1, 2, "FS", 480),
        (1, 2, "SS", 0),
    ]
    assert dropped.notes == (
        "1 blank row of the file was skipped.",
        "4 logic links were not read: 2 to a task that is not in this file, 1 from a task to "
        "itself, 1 repeating a link already read.",
    )
    on_summary = cases["a link on a summary is read, and said"]
    assert [(k.pred, k.succ, k.kind) for k in on_summary.links] == [
        (1, 2, "FS"),
        (2, 3, "FS"),
        (1, 3, "SS"),
    ]
    assert on_summary.notes == (
        "2 logic links touch a summary task; driving slack does not follow a link through a "
        "summary.",
    )


def test_a_zero_lag_is_exact_in_any_format_and_a_working_format_is_exact_at_any_size() -> None:
    """``SchedLink.exact`` is False only for a NON-ZERO lag in a format that is not working time.

    Seen red: marking every percent-format link inexact whatever its size (the zero lag below
    then refuses a slack the engine computes); treating an unknown code as working time."""
    schedule = _read(
        _doc(
            _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")
            + _task(2, "", "", _link(1, 1, 0, 19))
            + _task(3, "", "", _link(1, 1, 0, 8))
            + _task(4, "", "", _link(1, 1, 4800, 39))
            + _task(5, "", "", _link(1, 1, 4800, None))
            + _task(6, "", "", _link(1, 1, 4800, 99))
            + _task(7, "", "", _link(1, 1, 4800, 53))
            + _task(
                8, "", "", *(_link(1, kind, 60, code) for kind, code in enumerate((3, 5, 9, 11)))
            )
            + _task(
                9, "", "", *(_link(1, kind, 60, code) for kind, code in enumerate((35, 37, 41, 43)))
            )
        )
    )
    assert [(link.succ, link.exact) for link in schedule.links] == [
        (2, True),
        (3, True),
        (4, True),
        (5, True),
        (6, False),
        (7, False),
        *[(8, True)] * 4,
        *[(9, True)] * 4,
    ]


def test_the_products_first_block_fallback_for_a_baseline_is_not_copied() -> None:
    """Where a task has baselines but none numbered 0, the product takes the FIRST block as the
    primary (``mspdi.py:882-888``, a branch no tracked fixture reaches). This reader offers that
    block under its own number and offers no ``Baseline Start`` — it never relabels Baseline3.

    Seen red: a baseline numbered 3 relabelled as the primary; any digits taken for a baseline
    number (``00`` and 11 then carry values no field offers)."""
    document = _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            _baseline(3, "2026-02-02T08:00:00", "2026-02-02T17:00:00"),
            _baseline("00", "2026-01-05T08:00:00", "2026-01-05T17:00:00"),
            _baseline(11, "2026-01-12T08:00:00"),
            _baseline("", "2026-01-19T08:00:00"),
        )
    )
    product = parse_mspdi_text(document)
    mine = _read(document)
    assert product.tasks[0].baseline_start == dt.datetime(2026, 2, 2, 8)  # the fallback
    assert [(f.key, f.label) for f in mine.fields if f.key.startswith("bl:")] == [
        ("bl:3:Start", "Baseline3 Start"),
        ("bl:3:Finish", "Baseline3 Finish"),
    ]
    assert sr.value(mine.tasks[0], "bl:0:Start") == ""
    assert sr.display(mine, mine.tasks[0], "bl:3:Start") == "2/2/26"
    _values_are_one_per_offered_field(mine)  # "00" and 11 are not baselines: nothing is kept


# --- what the reader refuses ------------------------------------------------------------------

_REFUSED_BY_BOTH: dict[str, tuple[str, str]] = {
    # name -> (document, a word the reader's sentence must carry)
    "no project start": (_doc(start=None), "project start"),
    "a project start that is the sentinel": (_doc(start="1984-01-01T00:00:00"), "project start"),
    "a root that is not Project": (
        _doc(root="<Schedule>", close="</Schedule>"),
        "outermost element",
    ),
    "a task with no Unique ID": (_doc("<Task><Name>Orphan</Name></Task>"), "no Unique ID"),
    "a task whose FIRST Unique ID element is empty": (
        _doc("<Task><UID></UID><UID>2</UID><Name>Orphan</Name></Task>"),
        "no Unique ID",
    ),
    "a Unique ID that is not a number": (_doc(_task("A7")), "<UID>"),
    "two tasks sharing a Unique ID": (_doc(_task(4) + _task(5) + _task(4)), "Unique ID 4"),
    "a duration that is not a span": (
        _doc(_task(3, "", "", "<Duration>8 hours</Duration>")),
        "Unique ID 3",
    ),
    "a negative duration": (_doc(_task(3, "", "", "<Duration>PT-8H0M0S</Duration>")), "duration"),
    "a percent complete that is not a number": (
        _doc(_task(3, "", "", "<PercentComplete>half</PercentComplete>")),
        "percent complete",
    ),
    "a task calendar that is not a number": (
        _doc(_task(3, "", "", "<CalendarUID>std</CalendarUID>")),
        "<CalendarUID>",
    ),
    "a link with no predecessor": (
        _doc(_task(1) + _task(2, "", "", "<PredecessorLink><Type>1</Type></PredecessorLink>")),
        "names no predecessor",
    ),
    "a link type that is not a number": (
        _doc(_task(1) + _task(2, "", "", _link(1, "FS"))),
        "<Type>",
    ),
    "a lag that is not a number": (
        _doc(_task(1) + _task(2, "", "", _link(1, 1, "two days"))),
        "lag",
    ),
    "a lag format that is not a number": (
        _doc(_task(1) + _task(2, "", "", _link(1, 1, 0, "days"))),
        "<LagFormat>",
    ),
    "a day length that is not a number": (
        _doc(_task(1), head="<MinutesPerDay>eight hours</MinutesPerDay>"),
        "<MinutesPerDay>",
    ),
    "a project calendar that works more than a day": (
        _doc(
            _task(1),
            calendars=_calendar(
                "1",
                "<WeekDays>"
                + _week(
                    {
                        d: _times(("00:00:00", "00:00:00"), ("00:00:00", "12:00:00"))
                        for d in range(2, 7)
                    }
                )
                + "</WeekDays>",
            ),
        ),
        "does not fit inside a day",
    ),
}
_SECRETS = ("Orphan", "A7", "8 hours", "half", "std", "two days", "eight hours", "Schedule>")


@pytest.mark.parametrize("name", list(_REFUSED_BY_BOTH))
def test_a_file_the_product_refuses_is_refused_by_name_and_quotes_nothing(name: str) -> None:
    """Wherever the product raises ``ImporterError`` on a value a number would be built on, this
    reader raises :class:`ScheduleError` with a sentence that names the fault and holds none of
    the file's text (the product's own message quotes the bad value; this one must not).

    Seen red: each refusal removed in turn (the reader then returns a schedule); and the
    offending text written into the message (the secrets check)."""
    document, word = _REFUSED_BY_BOTH[name]
    with pytest.raises(ImporterError):
        parse_mspdi_text(document)
    with pytest.raises(ScheduleError) as refusal:
        _read(document)
    message = str(refusal.value)
    assert word in message, message
    assert not [secret for secret in _SECRETS if secret in message], message
    assert message.endswith("."), message


def test_a_lag_past_any_schedule_is_refused_though_the_product_takes_it() -> None:
    """A lag of more than a billion minutes (1,900 years) is not a lag: the product keeps the
    number, and a table built on it could not even be rounded to days. Refused by name.

    Seen red: the bound dropped (the file is read with the lag in it)."""
    document = _doc(_task(1) + _task(2, "", "", _link(1, 1, "1E+30")))
    assert parse_mspdi_text(document).relationships[0].lag_minutes == 10**29
    with pytest.raises(ScheduleError, match="Unique ID 2 carries a lag that cannot be read"):
        _read(document)
    kept = _read(_doc(_task(1) + _task(2, "", "", _link(1, 1, 10**10))))  # exactly the bound
    assert kept.links[0].lag_minutes == 10**9


def test_two_calendars_that_read_as_one_unique_id_are_refused() -> None:
    """The product's registry keeps whichever of two same-numbered calendars a SET yields last
    (``mspdi.py:516-528``) — no oracle. The reader refuses the file rather than pick one.

    Seen red: letting the later calendar overwrite the earlier."""
    six = _calendar("1", f"<WeekDays>{_week({7: _DAY})}</WeekDays>")
    five = _calendar("01", f"<WeekDays>{_week()}</WeekDays>")
    task = _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", "<CalendarUID>1</CalendarUID>")
    with pytest.raises(
        ScheduleError, match="Two calendars of the file read as calendar Unique ID 1"
    ):
        _read(_doc(task, calendars=five + six, calendar_uid="01"))
    assert len(_read(_doc(task, calendars=five + six, calendar_uid="1")).calendars) == 1


# --- G14: every file the product refuses is refused here, by name -----------------------------

_S, _F = "2026-03-02T08:00:00", "2026-03-02T17:00:00"
_MARK = "ZQX7"  # the bad value: no sentence may carry it
_HUGE = "1" + "0" * 400  # a whole number whose tenth is past any float
_LONG_SPAN = "P" + "9" * 29 + "D"  # more minutes than the product can round to a minute


def _product_reads_bytes(data: bytes) -> ProductSchedule:
    """The product on BYTES, as its upload and its file importer give them to the parser: through
    its one decoder, ``importers/mspdi.py::decode_mspdi_bytes``. (Until ADR-0558, landed
    2026-12-28, that was UTF-8 with every other byte REPLACED, and this helper did the same.)"""
    return parse_mspdi_text(decode_mspdi_bytes(data))


def _resource(uid: object, *children: str, name: str | None = "Crew") -> str:
    named = "" if name is None else f"<Name>{name}</Name>"
    return f"<Resource><UID>{uid}</UID>{named}{''.join(children)}</Resource>"


def _assignment(task: object, resource: object, *children: str) -> str:
    return (
        f"<Assignment><TaskUID>{task}</TaskUID><ResourceUID>{resource}</ResourceUID>"
        f"{''.join(children)}</Assignment>"
    )


def _block(kind: object, value: str, start: str = _S, finish: str = _F) -> str:
    """One ``TimephasedData`` block of an assignment."""
    dates = (f"<Start>{start}</Start>" if start else "") + (
        f"<Finish>{finish}</Finish>" if finish else ""
    )
    return f"<TimephasedData><Type>{kind}</Type>{dates}<Value>{value}</Value></TimephasedData>"


def _rate(value: str, *, since: str = "1984-01-01T00:00:00", table: str = "0") -> str:
    """One row of a resource's cost-rate table, its standard rate ``value``."""
    return (
        f"<Rate><RatesFrom>{since}</RatesFrom><RateTable>{table}</RateTable>"
        f"<StandardRate>{value}</StandardRate></Rate>"
    )


def _available(units: str) -> str:
    return (
        "<AvailabilityPeriods><AvailabilityPeriod><AvailableFrom>1984-01-01T00:00:00</AvailableFrom>"
        f"<AvailableUnits>{units}</AvailableUnits></AvailabilityPeriod></AvailabilityPeriods>"
    )


def _booked(resources: str = "", assignments: str = "") -> str:
    """One dated task, Unique ID 1, with the resources and assignments given."""
    tail = f"<Resources>{resources}</Resources>" if resources else ""
    tail += f"<Assignments>{assignments}</Assignments>" if assignments else ""
    return _doc(_task(1, _S, _F), close=f"{tail}</Project>")


def _on_task_3(*children: str) -> str:
    return _doc(_task(3, _S, _F, *children))


def _article(tag: str) -> str:
    """The article a sentence puts before an element's name (``a <Work>``, ``an <ActualWork>``)."""
    return "an" if tag[0] in "AEIO" else "a"


def _wide(encoding: str, mark: bytes) -> bytes:
    return mark + _doc(_task(1, _S, _F)).encode(encoding)


_CREW = _resource(1)
#: name -> (the document, a phrase the reader's sentence must carry, what the PRODUCT raises —
#: ``ImporterError`` where it refuses, a bare arithmetic error where it breaks)
_G14_REFUSED: dict[str, tuple[str | bytes, str, type[Exception]]] = {
    # the bytes: UTF-32 is refused by both. (UTF-16 with a mark LEFT this table by name with
    # ADR-0558: the product reads it now. It stands in ``_G14_STRICTER``, below.)
    "UTF-32 little-endian with a byte-order mark": (
        _wide("utf-32-le", b"\xff\xfe\x00\x00"),
        "begins with a UTF-16 or UTF-32 byte-order mark",
        ImporterError,
    ),
    "UTF-32 big-endian with a byte-order mark": (
        _wide("utf-32-be", b"\x00\x00\xfe\xff"),
        "begins with a UTF-16 or UTF-32 byte-order mark",
        ImporterError,
    ),
    # the project
    "a week length that is not a whole number": (
        _doc(_task(1, _S, _F), head=f"<MinutesPerWeek>{_MARK}</MinutesPerWeek>"),
        "carries a <MinutesPerWeek> that is not a whole number",
        ImporterError,
    ),
    "a month length that is not a whole number": (
        _doc(_task(1, _S, _F), head=f"<DaysPerMonth>{_MARK}</DaysPerMonth>"),
        "carries a <DaysPerMonth> that is not a whole number",
        ImporterError,
    ),
    # a task: fields no number of this reader is built on, which the product reads
    **{
        f"a task's {tag} that is not a span": (
            _on_task_3(f"<{tag}>{_MARK}</{tag}>"),
            f"Unique ID 3 carries {_article(tag)} <{tag}> that cannot be read",
            ImporterError,
        )
        for tag in ("RemainingDuration", "Work", "ActualWork")
    },
    "a remaining duration too long to round to a minute": (
        _on_task_3(f"<RemainingDuration>{_LONG_SPAN}</RemainingDuration>"),
        "Unique ID 3 carries a <RemainingDuration> that cannot be read",
        ArithmeticError,
    ),
    **{
        f"a task's {tag} that is not a whole number": (
            _on_task_3(f"<{tag}>{_MARK}</{tag}>"),
            f"Unique ID 3 carries a <{tag}> that is not a whole number",
            ImporterError,
        )
        for tag in ("TotalSlack", "ConstraintType", "DurationFormat", "Type", "LevelingDelay")
    },
    "a total slack whose minutes are past any float": (
        _on_task_3(f"<TotalSlack>{_HUGE}</TotalSlack>"),
        "Unique ID 3 carries a <TotalSlack> too large to be read",
        OverflowError,
    ),
    **{
        f"a task's {tag} that is not a number": (
            _on_task_3(f"<{tag}>{_MARK}</{tag}>"),
            f"Unique ID 3 carries {_article(tag)} <{tag}> that is not a number",
            ImporterError,
        )
        for tag in ("PhysicalPercentComplete", "Cost", "ActualCost")
    },
    **{
        f"the primary baseline's {tag}": (
            _on_task_3(_baseline(0, extra=f"<{tag}>{_MARK}</{tag}>")),
            f"Unique ID 3 carries a baseline <{tag}> that",
            ImporterError,
        )
        for tag in ("Cost", "Duration", "Work")
    },
    "the first baseline, taken for the primary when none is numbered 0": (
        _on_task_3(_baseline(3, extra=f"<Duration>{_MARK}</Duration>"), _baseline(5)),
        "Unique ID 3 carries a baseline <Duration> that cannot be read",
        ImporterError,
    ),
    # a blank row: the product reads its Unique ID and baseline for the project's baseline finish
    "a blank row whose Unique ID is not a whole number": (
        _doc(_task(1, _S, _F) + f"<Task><UID>{_MARK}</UID><IsNull>1</IsNull></Task>"),
        "A blank row of the file carries a <UID> that is not a whole number",
        ImporterError,
    ),
    "a blank row whose baseline cost is not a number": (
        _doc(
            _task(1, _S, _F)
            + f"<Task><UID>7</UID><IsNull>1</IsNull>{_baseline(0, extra=f'<Cost>{_MARK}</Cost>')}"
            "</Task>"
        ),
        "A blank row of the file carries a baseline <Cost> that is not a number",
        ImporterError,
    ),
    # a resource
    "a resource whose Unique ID is not a whole number": (
        _booked(_resource(_MARK, name=None)),
        "A resource of the file carries a <UID> that is not a whole number",
        ImporterError,
    ),
    "a resource type that is not a whole number": (
        _booked(_resource(1, f"<Type>{_MARK}</Type>")),
        "resource with Unique ID 1 carries a <Type> that is not a whole number",
        ImporterError,
    ),
    "available units that are not a number": (
        _booked(_resource(1, _available(_MARK))),
        "resource with Unique ID 1 carries an <AvailableUnits> that is not a number",
        ImporterError,
    ),
    "available units below zero": (
        _booked(_resource(1, _available("-0.5"))),
        "resource with Unique ID 1 carries an <AvailableUnits> below zero",
        ImporterError,
    ),
    "max units that are not a number": (
        _booked(_resource(1, f"<MaxUnits>{_MARK}</MaxUnits>")),
        "resource with Unique ID 1 carries a <MaxUnits> that is not a number",
        ImporterError,
    ),
    "max units below zero": (
        _booked(_resource(1, "<MaxUnits>-0.5</MaxUnits>")),
        "resource with Unique ID 1 carries a <MaxUnits> below zero",
        ImporterError,
    ),
    "a standard rate that is not a number": (
        _booked(_resource(1, f"<StandardRate>{_MARK}</StandardRate>")),
        "resource with Unique ID 1 carries a <StandardRate> that is not a number",
        ImporterError,
    ),
    "a standard rate below zero": (
        _booked(_resource(1, "<StandardRate>-0.5</StandardRate>")),
        "resource with Unique ID 1 carries a <StandardRate> below zero",
        ImporterError,
    ),
    "an overtime rate that is not a number": (
        _booked(_resource(1, f"<OvertimeRate>{_MARK}</OvertimeRate>")),
        "resource with Unique ID 1 carries an <OvertimeRate> that is not a number",
        ImporterError,
    ),
    "a rate-table row that is not a number": (
        _booked(_resource(1, f"<Rates>{_rate(_MARK)}</Rates>")),
        "resource with Unique ID 1 carries a <StandardRate> that is not a number",
        ImporterError,
    ),
    "the rate in force below zero": (
        _booked(_resource(1, f"<Rates>{_rate('25')}{_rate('-0.5', since=_S)}</Rates>")),
        "resource with Unique ID 1 carries a <StandardRate> below zero",
        ImporterError,
    ),
    "a resource calendar that is not a whole number": (
        _booked(_resource(1, f"<CalendarUID>{_MARK}</CalendarUID>")),
        "resource with Unique ID 1 carries a <CalendarUID> that is not a whole number",
        ImporterError,
    ),
    "two resources sharing a Unique ID": (
        _booked(_resource(1) + _resource(1, name="Second crew")),
        "Two resources of the file carry Unique ID 1",
        ImporterError,
    ),
    # an assignment
    "an assignment whose task is not a whole number": (
        _booked(_CREW, _assignment(_MARK, 1)),
        "An assignment of the file carries a <TaskUID> that is not a whole number",
        ImporterError,
    ),
    "an assignment whose resource is not a whole number": (
        _booked(_CREW, _assignment(1, _MARK)),
        "An assignment of the file carries a <ResourceUID> that is not a whole number",
        ImporterError,
    ),
    **{
        f"an assignment's {tag} that is not a span": (
            _booked(_CREW, _assignment(1, 1, f"<{tag}>{_MARK}</{tag}>")),
            f"assignment of resource 1 to the task with Unique ID 1 carries a <{tag}> that",
            ImporterError,
        )
        for tag in ("Work", "RemainingWork")
    },
    "an assignment's units that are not a number": (
        _booked(_CREW, _assignment(1, 1, f"<Units>{_MARK}</Units>")),
        "carries a <Units> that is not a number",
        ImporterError,
    ),
    "an assignment's leveling delay that is not a whole number": (
        _booked(_CREW, _assignment(1, 1, f"<LevelingDelay>{_MARK}</LevelingDelay>")),
        "carries a <LevelingDelay> that is not a whole number",
        ImporterError,
    ),
    "an assignment's leveling delay whose minutes are past any float": (
        _booked(_CREW, _assignment(1, 1, f"<LevelingDelay>{_HUGE}</LevelingDelay>")),
        "carries a <LevelingDelay> too large to be read",
        OverflowError,
    ),
    "a dated block of remaining work that is not a span": (
        _booked(_CREW, _assignment(1, 1, _block(1, _MARK))),
        "carries a time-phased <Value> that cannot be read",
        ImporterError,
    ),
    "an undated block of actual work that is not a span": (
        _booked(_CREW, _assignment(1, 1, _block(2, _MARK, "", ""))),
        "carries a time-phased <Value> that cannot be read",
        ImporterError,
    ),
    "a block of actual overtime that is not a span": (
        _booked(_CREW, _assignment(1, 1, _block(3, _MARK, "", ""))),
        "carries a time-phased <Value> that cannot be read",
        ImporterError,
    ),
    "a block of actual work too long to round": (
        _booked(_CREW, _assignment(1, 1, _block(2, _LONG_SPAN, "", ""))),
        "carries a time-phased <Value> that cannot be read",
        ArithmeticError,
    ),
    "a dated block of baseline cost that is not a number": (
        _booked(_CREW, _assignment(1, 1, _block(5, _MARK))),
        "carries a time-phased <Value> that is not a number",
        ImporterError,
    ),
    "a booking's baseline cost that is not a number": (
        _booked(_CREW, _assignment(1, 1, _baseline(0, extra=f"<Cost>{_MARK}</Cost>"))),
        "carries a baseline <Cost> that is not a number",
        ImporterError,
    ),
    "a booking's actual cost that is not a number": (
        _booked(_CREW, _assignment(1, 1, f"<ActualCost>{_MARK}</ActualCost>")),
        "carries an <ActualCost> that is not a number",
        ImporterError,
    ),
    # a date only the product's parser reads decides that the product reads the value
    "a block dated in a form only the product's parser reads": (
        _booked(_CREW, _assignment(1, 1, _block(1, _MARK, "20260302T080000", _F))),
        "carries a time-phased <Value> that cannot be read",
        ImporterError,
    ),
    "a rate below zero in force from a date only the product's parser reads": (
        _booked(
            _resource(1, f"<Rates>{_rate('25')}{_rate('-0.5', since='20260302T080000')}</Rates>")
        ),
        "resource with Unique ID 1 carries a <StandardRate> below zero",
        ImporterError,
    ),
}


@pytest.mark.parametrize("name", list(_G14_REFUSED))
def test_every_file_the_product_refuses_is_refused_here_by_name(name: str) -> None:
    """G14: LODESTAR reads exactly the files POLARIS² reads. Each document carries ONE value the
    product cannot read — in a field this reader builds no number on (a remaining duration, a
    resource's rate, an assignment's time-phased work, a blank row's Unique ID) — and the product,
    the oracle, refuses it (``ImporterError``) or breaks on it (the arithmetic error named). This
    reader refuses it with a sentence that names the field and quotes nothing of the file.

    Seen red: every case, against the reader as stage A left it — it read all of them, showing the
    stored text where the product refuses (``fuzz/closer_probe.log``: 20 such fields)."""
    document, phrase, product_raises = _G14_REFUSED[name]
    data = document if isinstance(document, bytes) else document.encode("utf-8")
    with pytest.raises(product_raises):
        _product_reads_bytes(data)
    with pytest.raises(ScheduleError) as refusal:
        sr.read_mspdi(data, "synthetic.xml")
    message = str(refusal.value)
    assert phrase in message, message
    assert _MARK not in message and "000000" not in message and "99999" not in message, message
    assert message.endswith("."), message


#: Where the product reads a bad value ONLY in some places, the reader must not refuse it in the
#: others: each of these documents carries a value the product would refuse elsewhere, in a
#: place the product passes over — and both read it, and agree.
_G14_READ_BY_BOTH: dict[str, str | bytes] = {
    "a blank SUMMARY row whose Unique ID is not a number": _doc(
        _task(1, _S, _F) + f"<Task><UID>{_MARK}</UID><IsNull>1</IsNull><Summary>1</Summary></Task>"
    ),
    "a blank row numbered 0 whose baseline cost is not a number": _doc(
        _task(1, _S, _F)
        + "<Task><UID>0</UID><IsNull>1</IsNull>"
        + f"{_baseline(0, extra=f'<Cost>{_MARK}</Cost>')}</Task>"
    ),
    "an inactive blank row whose baseline cost is not a number": _doc(
        _task(1, _S, _F)
        + "<Task><UID>7</UID><IsNull>1</IsNull><Active>0</Active>"
        + f"{_baseline(0, extra=f'<Cost>{_MARK}</Cost>')}</Task>"
    ),
    "a blank row with no Unique ID": _doc(_task(1, _S, _F) + "<Task><IsNull>1</IsNull></Task>"),
    "a baseline that is not the primary, whose duration is not a span": _on_task_3(
        _baseline(0), _baseline(1, extra=f"<Duration>{_MARK}</Duration>")
    ),
    "task fields the product does not read": _on_task_3(
        f"<FreeSlack>{_MARK}</FreeSlack><PercentWorkComplete>{_MARK}</PercentWorkComplete>"
        f"<Priority>{_MARK}</Priority><OutlineLevel>{_MARK}</OutlineLevel>"
        f"<RemainingWork>{_MARK}</RemainingWork><Deadline>{_MARK}</Deadline>"
    ),
    "a link of a task to itself whose type is not a number": _doc(
        _task(1, _S, _F, _link(1, _MARK))
    ),
    "a resource with no name, whose type is not a number": _booked(
        _resource(1, f"<Type>{_MARK}</Type>", name=None)
    ),
    "max units beside an availability table": _booked(
        _resource(1, _available("1"), f"<MaxUnits>{_MARK}</MaxUnits>")
    ),
    "a rate in another rate table": _booked(
        _resource(1, f"<Rates>{_rate(_MARK, table='1')}</Rates>")
    ),
    "a scalar rate beside a rate table": _booked(
        _resource(1, f"<Rates>{_rate('25')}</Rates>", f"<StandardRate>{_MARK}</StandardRate>")
    ),
    "a rate below zero that is no longer in force": _booked(
        _resource(1, f"<Rates>{_rate('-0.5')}{_rate('25', since='2026-01-01T00:00:00')}</Rates>")
    ),
    "an assignment of no resource, whose work is not a span": _booked(
        _CREW, _assignment(1, -1, f"<Work>{_MARK}</Work>")
    ),
    "an assignment of no task, whose work is not a span": _booked(
        _CREW, f"<Assignment><ResourceUID>1</ResourceUID><Work>{_MARK}</Work></Assignment>"
    ),
    "an undated block of remaining work that is not a span": _booked(
        _CREW, _assignment(1, 1, _block(1, _MARK, "", ""))
    ),
    "a block of baseline cost that ends where it starts": _booked(
        _CREW, _assignment(1, 1, _block(5, _MARK, _S, _S))
    ),
    "a block of baseline cost dated before 1985": _booked(
        _CREW, _assignment(1, 1, _block(5, _MARK, "1984-01-01T00:00:00", _F))
    ),
    "a block of a series the product does not read": _booked(
        _CREW, _assignment(1, 1, _block(4, _MARK))
    ),
    "a booking's baseline that is not its primary": _booked(
        _CREW, _assignment(1, 1, _baseline(1, extra=f"<Cost>{_MARK}</Cost>"))
    ),
    "a block whose start is no date at all": _booked(
        _CREW, _assignment(1, 1, _block(1, _MARK, "TBD", _F))
    ),
    "a rate below zero from no date at all, and no longer in force": _booked(
        _resource(1, f"<Rates>{_rate('-0.5', since='TBD')}{_rate('25', since=_S)}</Rates>")
    ),
    # PIN MOVED BY NAME (E-08-F2, lead rulings R-89 / R-177): the two cases below were READ BY
    # BOTH here; they now stand in :data:`_G14_OVERRULED`, refused by this reader by the exact
    # sentence while the product still reads them. The old entries, kept:
    #   "a declared encoding, which the product does not read": _doc(_task(1, _S, _F)).replace(
    #       'encoding="UTF-8"', 'encoding="no-such-code"'
    #   ),
    #   "a byte that is not UTF-8, which the product replaces": _doc(
    #       _task(1, _S, _F, name="Caf\xe9")
    #   ).encode("latin-1"),
}

#: E-08-F2 overrules G14 for exactly these two (lead rulings R-89, R-177): the product reads each
#: (a declared encoding passed over; a byte that is not UTF-8 replaced) and this reader refuses it
#: by its sentence — typed here, never read off the module.
_NOT_UTF8 = (
    "The file's bytes are not UTF-8 text, so its letters cannot be read as written; an MS "
    "Project XML file is read as UTF-8 only. Save it as XML again from MS Project, which "
    "writes UTF-8."
)
_OTHER_ENCODING = (
    "The file declares a text encoding other than UTF-8; an MS Project XML file is read as "
    "UTF-8 only. Save it as XML again from MS Project, which writes UTF-8."
)
#: What the product passed over until ADR-0558 and refuses now: R-89 / R-177 had this reader
#: refuse each first, against G14; since 2026-12-28 the two agree.
_G14_AGREED_SINCE_0558: dict[str, tuple[bytes, str]] = {
    "a declared encoding, which is not one": (
        _doc(_task(1, _S, _F)).replace('encoding="UTF-8"', 'encoding="no-such-code"').encode(),
        _OTHER_ENCODING,
    ),
    "a byte that is not UTF-8": (
        _doc(_task(1, _S, _F, name="Caf\xe9")).encode("latin-1"),
        _NOT_UTF8,
    ),
}
_WIDE_MARK = (
    "The file begins with a UTF-16 or UTF-32 byte-order mark; an MS Project XML file is read as "
    "UTF-8, so save it as UTF-8."
)
#: What the product reads since ADR-0558 and this reader refuses: the safe direction.
_G14_STRICTER: dict[str, tuple[bytes, str]] = {
    f"UTF-16 {order}-endian with a byte-order mark": (
        mark
        + _doc(_task(1, _S, _F, name="Caf\xe9")).replace(' encoding="UTF-8"', "").encode(codec),
        _WIDE_MARK,
    )
    for order, codec, mark in (
        ("little", "utf-16-le", b"\xff\xfe"),
        ("big", "utf-16-be", b"\xfe\xff"),
    )
}


@pytest.mark.parametrize("name", list(_G14_READ_BY_BOTH))
def test_a_bad_value_where_the_product_passes_over_it_refuses_nothing(name: str) -> None:
    """The twin of the test above: the new refusals reach exactly as far as the product's, no
    further — a blank SUMMARY row's Unique ID, a baseline that is not the primary, a resource with
    no name, a rate in table B or no longer in force, an assignment of no resource, a block the
    product skips: the product reads each file, and so does this reader, value for value.

    Seen red: the refusals written too wide, one per case (every baseline read for the primary;
    every blank row's Unique ID; the rate of every row, not the one in force; ...). (This
    paragraph once also named the declared encoding and the stray byte, seen red against the reader
    as stage A left it; those two cases LEFT this population by R-89 / R-177 — the product still
    reads them, this reader now refuses them by name — and stand in :data:`_G14_AGREED_SINCE_0558`,
    where they are witnessed below: the product refuses them too since ADR-0558.)"""
    document = _G14_READ_BY_BOTH[name]
    data = document if isinstance(document, bytes) else document.encode("utf-8")
    product = _product_reads_bytes(data)
    mine = sr.read_mspdi(data, "synthetic.xml")
    compared, differs = _disagreements(product, mine)
    assert not differs and compared >= 9 + 13 * len(product.tasks), differs


@pytest.mark.parametrize("name", list(_G14_AGREED_SINCE_0558))
def test_an_encoding_nobody_can_vouch_for_is_refused_by_both(name: str) -> None:
    """A PIN MOVED BY NAME: until ADR-0558 (landed 2026-12-28) this was
    ``test_a_bad_value_where_the_product_passes_over_it_is_refused_by_name_where_r_89_overrules_g14``,
    with the product READING each as its contrast. The product refuses both now, so the case is an
    agreement; this reader's exact sentence, which quotes nothing of the file, is held as before.

    Seen red: on the reader as it stood (f197e16) both were READ; on the product before ADR-0558
    both were read (the second with a replacement character in the name)."""
    data, sentence = _G14_AGREED_SINCE_0558[name]
    with pytest.raises(ImporterError, match="Save it as XML again from Microsoft Project"):
        _product_reads_bytes(data)
    with pytest.raises(ScheduleError) as refusal:
        sr.read_mspdi(data, "synthetic.xml")
    assert str(refusal.value) == sentence


@pytest.mark.parametrize("name", list(_G14_STRICTER))
def test_utf16_with_a_mark_is_read_by_the_product_and_refused_here_by_name(name: str) -> None:
    """Since ADR-0558 the product reads UTF-16 that carries its mark, letter for letter; this
    reader still refuses it by name. It refuses more, never less: the safe direction, and a
    LODESTAR release's to close (ADR-0558, "At the landing").

    Seen red: on the product before ADR-0558, which refused these as malformed."""
    data, sentence = _G14_STRICTER[name]
    assert [task.name for task in _product_reads_bytes(data).tasks] == ["Caf\xe9"]
    with pytest.raises(ScheduleError) as refusal:
        sr.read_mspdi(data, "synthetic.xml")
    assert str(refusal.value) == sentence


_DECLARES = {
    "no declaration": "",
    "a declaration naming no encoding": '<?xml version="1.0"?>',
    **{
        name: f'<?xml version="1.0" encoding="{name}"?>'
        for name in ("UTF-8", "UTF-16", "UTF-16LE", "windows-1252", "ISO-8859-1", "US-ASCII")
    },
}
_WRITTEN_IN: dict[str, tuple[bytes, str]] = {
    "UTF-8": (b"", "utf-8"),
    "UTF-8 with a mark": (b"\xef\xbb\xbf", "utf-8"),
    "UTF-16LE": (b"", "utf-16-le"),
    "UTF-16BE": (b"", "utf-16-be"),
    "UTF-16LE with a mark": (b"\xff\xfe", "utf-16-le"),
    "UTF-16BE with a mark": (b"\xfe\xff", "utf-16-be"),
    "windows-1252": (b"", "cp1252"),
}


def test_no_encoding_makes_either_program_show_a_name_that_is_not_the_files() -> None:
    """The invariant behind both rules: whatever a file is written in and whatever it declares, a
    name is read right or the file is refused, in POLARIS and in LODESTAR. And what is left of
    G14 is pinned whole: the ONLY files LODESTAR reads that the product refuses are UTF-16
    without a mark that does not declare UTF-16 (ADR-0558) and is ASCII throughout, which it
    reads right. When a LODESTAR release refuses them, this set becomes empty.

    Seen red: on the product before ADR-0558, 48 of the 168 show a wrong name."""
    wrong: list[tuple[str, ...]] = []
    only_here: set[tuple[str, str, str]] = set()
    tried = 0
    for name in ("Plain", "Caf\xe9", "\u0141\xf3d\u017a \u8ba1\u5212"):
        body = _doc(_task(1, _S, _F, name=name)).split("?>", 1)[1]
        for declares, declaration in _DECLARES.items():
            for written, (mark, codec) in _WRITTEN_IN.items():
                data = mark + (declaration + body).encode(codec, "replace")
                there: str | None = None
                here: str | None = None
                with contextlib.suppress(ImporterError):
                    there = _product_reads_bytes(data).tasks[0].name
                with contextlib.suppress(ScheduleError):
                    here = sr.read_mspdi(data, "synthetic.xml").tasks[0].name
                shown = name.encode(codec, "replace").decode(codec)  # what the file really holds
                wrong += [
                    (program, name, declares, written)
                    for program, read in (("POLARIS", there), ("LODESTAR", here))
                    if read not in (None, shown)
                ]
                if there is None and here is not None:
                    only_here.add((name, declares, written))
                tried += 1
    assert tried == 168 and wrong == []
    assert only_here == {
        ("Plain", declares, written)
        for declares in ("no declaration", "a declaration naming no encoding", "UTF-8")
        for written in ("UTF-16LE", "UTF-16BE")
    }


def test_a_text_the_products_parser_reads_as_a_date_always_begins_as_one() -> None:
    """Whether the product reads a booking's block or which row of a rate table is in force turns
    on a date; where that date is in a form this reader does not read, it cannot tell, and refuses
    — but only where the PRODUCT could read the text as a date. ``_may_be_a_date_to_the_product``
    says when it could not, and must never say so of a text the product's ``parse_datetime`` reads
    (the 6,000 corrupted dates above, every form only the product reads, week dates and basic
    forms). Measured beside ``fromisoformat`` on 3.11, 3.12 and 3.13 over 700,000 more texts
    (stage F-reader's notes): no text it reads fails the test.

    Seen red: the week-date branch dropped (``2026-W10-3`` is a date to the product); the year
    bound raised; a basic ``YYYYMMDD`` date not looked for."""
    texts = [*_date_strings(), *_ONLY_THE_PRODUCT_READS, "2026W103", "2026-W10", "20260304T08"]
    read = 0
    for text in texts:
        if product_values.parse_datetime(text) is not None:
            read += 1
            assert sr._may_be_a_date_to_the_product(text), text
    assert read > 1000
    for junk in ("TBD", "1", "4800", "Infinity", "PT8H0M0S", "1984-12-31T08:00:00", "2026-02-30"):
        assert not sr._may_be_a_date_to_the_product(junk), junk
        assert sr._products_date(junk) == (True, None), junk
    assert sr._products_date("20260304T080000") == (False, None)  # only the product reads it
    assert sr._products_date("2026-03-04T08:00:00") == (True, dt.datetime(2026, 3, 4, 8))


def test_a_value_whose_reading_turns_on_a_date_this_reader_cannot_read_is_refused() -> None:
    """An extra refusal, the safe direction, named in the module's docstring: a rate below zero
    in a row whose start is in a form this reader does not read, and which the PRODUCT does not
    read either (``24:00`` — Python 3.11 to 3.13 take no 24th hour), so the product starts that
    row at no date, finds a later row in force and reads the file. This reader cannot tell which
    row is in force, and refuses rather than guess. (Where the product DOES read the start and
    the row is in force, it refuses too: the case above.)

    Seen red: this stage's FW07 (every row's rate held at zero always) is the wide twin; the
    narrow one: the rule dropped (the file is then read)."""
    document = _booked(
        _resource(
            1, f"<Rates>{_rate('-0.5', since='2026-03-02T24:00:00')}{_rate('25', since=_S)}</Rates>"
        )
    )
    assert _product_reads_bytes(document.encode()).resources[0].standard_rate == 25.0
    with pytest.raises(ScheduleError, match="carries a <StandardRate> below zero"):
        _read(document)


#: Dates Python 3.11's ``fromisoformat`` — the product's parser — reads, and this reader's spelled-
#: out forms do not: an hour alone, no separators, a comma, a short offset, a week date, another
#: character between date and time.
_ONLY_THE_PRODUCT_READS = (
    "2026-03-04T00",
    "20260304",
    "20260304T000000",
    "2026-03-04T00:00:00,5",
    "2026-03-04T00:00+05",
    "2026-W10-3",
    "2026-03-04t00:00:00",
    "2026-03-04_00:00:00",
)


def _holiday_from(form: str, *, modern: bool = False, uid: str = "1") -> str:
    """A calendar whose one exception — Wednesday 4 March, off — starts on ``form``."""
    period = (
        f"<TimePeriod><FromDate>{form}</FromDate><ToDate>2026-03-04T23:59:00</ToDate></TimePeriod>"
    )
    if modern:
        body = (
            f"<WeekDays>{_week()}</WeekDays><Exceptions><Exception>{period}"
            "<DayWorking>0</DayWorking></Exception></Exceptions>"
        )
    else:
        body = (
            f"<WeekDays>{_week()}<WeekDay><DayType>0</DayType><DayWorking>0</DayWorking>"
            f"{period}</WeekDay></WeekDays>"
        )
    return _calendar(uid, body)


@pytest.mark.parametrize("form", [*_ONLY_THE_PRODUCT_READS, "TBD", "2026-03-04T24:00:00"])
def test_a_calendar_exception_dated_in_a_form_this_reader_does_not_read_refuses_the_file(
    form: str,
) -> None:
    """ "Equal or absent" is safe for a task's date — absent is named — and silent for a
    calendar's: a holiday the product reads and this reader passes over is a working day here and
    a day off there, and every count across it differs. So the file is refused, by name, without
    the date in the sentence. THE RED CONTROL is the product itself: for each of these forms it
    reads the holiday.

    Seen red: the check absent, as this module was first written (the file is read with no
    holiday, where the product has one — a driving slack of 480 minutes against the engine's 0);
    the refusal swallowed with the calendar (the file is read on the standard calendar)."""
    wednesday = dt.date(2026, 3, 4)
    for modern in (False, True):
        document = _doc(
            _task(1, "2026-03-03T08:00:00", "2026-03-05T17:00:00"),
            calendars=_holiday_from(form, modern=modern),
        )
        with pytest.raises(ScheduleError) as refusal:
            _read(document)
        message = str(refusal.value)
        assert "exception whose date is not written as a date this program reads" in message
        assert form not in message and message.endswith(".")
        if form in _ONLY_THE_PRODUCT_READS:
            assert parse_mspdi_text(document).calendar.holidays == (wednesday,), form


def test_an_unread_exception_date_matters_only_where_the_schedule_uses_the_calendar() -> None:
    """A date in a form both read, the sources' "not set" date and no date at all refuse
    nothing, and neither does an unread date in a calendar no task is scheduled on — the product
    does not build that calendar either.

    Seen red: the check absent (the calendar a task is scheduled on is read without its
    holiday); refusing the 1984 sentinel; looking at the exception's start alone."""
    task = _task(1, "2026-03-03T08:00:00", "2026-03-05T17:00:00")
    for form, holidays in (
        ("2026-03-04T00:00:00", 1),
        ("2026-03-04", 1),
        ("1984-01-01T00:00:00", 0),
        ("", 0),
    ):
        document = _doc(task, calendars=_holiday_from(form))
        product, mine = parse_mspdi_text(document), _read(document)
        assert len(mine.calendar.holidays) == len(product.calendar.holidays) == holidays, form
    unused = _doc(task, calendars=_STANDARD + _holiday_from("20260304", uid="2"))
    assert [c.uid for c in _read(unused).calendars] == [1]
    used = _doc(
        _task(1, "2026-03-03T08:00:00", "2026-03-05T17:00:00", "<CalendarUID>2</CalendarUID>"),
        calendars=_STANDARD + _holiday_from("20260304", uid="2"),
    )
    with pytest.raises(ScheduleError, match="exception whose date is not written"):
        _read(used)
    # the END of the exception counts as its start does
    ends_unread = _holiday_from("2026-03-04T00:00:00").replace(
        "<ToDate>2026-03-04T23:59:00</ToDate>", "<ToDate>20260304T235900</ToDate>"
    )
    with pytest.raises(ScheduleError, match="exception whose date is not written"):
        _read(_doc(task, calendars=ends_unread))
    assert parse_mspdi_text(_doc(task, calendars=ends_unread)).calendar.holidays == (
        dt.date(2026, 3, 4),
    )


def test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over() -> None:
    """Task 2 starts on ``2026-03-04T08``, task 4 finishes on ``20260309T170000`` and the status
    date is ``20260305``: the product reads all three (the control), this reader none. Each task
    is then one with no stored start or finish — said in a note of its own, left off the slide
    by name, and refused by Unique ID as soon as a path crosses it; the status date is said too.
    Task 3's 1984 start is the sources' "not set", which both read as absent and which is no
    unread form — for a task, and for the status date of the second document.

    Seen red: the two notes absent (a task with a start in the file is called undated and
    nothing says why; a status date vanishes); the sentinel counted as an unread form, for a
    task and for the status date; the finish not looked at."""
    tasks = (
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", _value(188743752, "1"))
        + _task(2, "2026-03-04T08", "2026-03-04T17:00:00", _link(1), _value(188743752, "1"))
        + _task(3, "1984-01-01T00:00:00", "2026-03-06T17:00:00")
        + _task(4, "2026-03-09T08:00:00", "20260309T170000")
    )
    document = _doc(
        tasks, head="<StatusDate>20260305</StatusDate>", defs=_define(188743752, "Flag1")
    )
    product, mine = parse_mspdi_text(document), _read(document)
    assert product.tasks[1].start == dt.datetime(2026, 3, 4, 8)
    assert product.tasks[3].finish == dt.datetime(2026, 3, 9, 17)
    assert product.status_date == dt.datetime(2026, 3, 5)
    assert (mine.tasks[1].start, mine.tasks[2].start, mine.tasks[3].finish) == (None, None, None)
    assert mine.status_date is None
    assert mine.notes == (
        "3 tasks carry no stored start or finish (3 of them active and not a summary); such a "
        "task cannot be drawn, and driving slack is not shown for a path that crosses one.",
        "2 tasks carry a start or a finish that is not written as a date this program reads; "
        "it is taken as not stored.",
        "The file's status date is not written as a date this program reads; no status date "
        "is shown.",
    )
    not_set = _read(
        _doc(
            tasks,
            head="<StatusDate>1984-01-01T00:00:00</StatusDate>",
            defs=_define(188743752, "Flag1"),
        )
    )
    assert not_set.status_date is None and not_set.notes == mine.notes[:2]
    chosen = sr.select(mine, FieldMapping(lane="std:Name", include="ext:188743752"))
    assert [t.uid for t in chosen.tasks] == [1]
    # MOVED BY NAME (LODESTAR 2.5, stage B1, CONTRACT G35): ``left_out`` was this sentence —
    # "1 flagged task has no stored start or finish and is not drawn: Unique ID 2 (Activity 2)."
    # — and is now its structure, (Unique ID, name, reason): the page writes the words.
    assert chosen.left_out == ((2, "Activity 2", "undated"),)
    with pytest.raises(ss.SlackUnavailable, match="Unique ID 2 on its path carries no stored"):
        ss.driving_slack(mine, 2)


# --- the XML guards ----------------------------------------------------------------------------

_DTD_DOCUMENT = (
    '<?xml version="1.0"?>'
    '<!DOCTYPE Project [<!ENTITY e "EXPANDED BY THE ENTITY">]>'
    f"<Project {NS}><Title>&e;</Title><StartDate>2026-03-02T08:00:00</StartDate>"
    "<Tasks><Task><UID>1</UID><Name>A</Name></Task></Tasks></Project>"
)
_PLAIN_DOCUMENT = _DTD_DOCUMENT.replace(
    '<!DOCTYPE Project [<!ENTITY e "EXPANDED BY THE ENTITY">]>', ""
).replace("&e;", "Plain")
_ENCODINGS = {
    "UTF-8": lambda text: text.encode("utf-8"),
    "UTF-8 with a byte-order mark": lambda text: b"\xef\xbb\xbf" + text.encode("utf-8"),
    "UTF-16 little-endian, no mark": lambda text: text.encode("utf-16-le"),
    "UTF-16 big-endian, no mark": lambda text: text.encode("utf-16-be"),
    "UTF-16 little-endian with a mark": lambda text: b"\xff\xfe" + text.encode("utf-16-le"),
    "UTF-16 big-endian with a mark": lambda text: b"\xfe\xff" + text.encode("utf-16-be"),
}
_DECLARATION = "document type or entity declaration"


def _declaring_utf16(document: str) -> str:
    return document.replace('version="1.0"', 'version="1.0" encoding="UTF-16"')


@pytest.mark.parametrize("encoding", list(_ENCODINGS))
def test_a_declaration_is_refused_in_every_encoding_and_a_plain_document_is_read(
    encoding: str,
) -> None:
    """A document type / entity declaration is refused whatever the bytes' encoding, by the product
    and by this reader; the same document without one is read by each where its encoding is one it
    takes. PINS MOVED BY NAME with ADR-0558 (landed 2026-12-28), for UTF-16 only: with a mark the
    product READS the plain document (it refused it as malformed), without one it reads it only
    when it declares UTF-16. This reader is as it was: it refuses the mark by name, and reads the
    unmarked form (both named whole in ``test_no_encoding_makes_either_program_...``).

    Seen red: the parser hook removed (the UTF-16 declarations without a mark are then read, the
    entity expanded — the keyword test cannot see them); against the reader as stage A left it,
    the two plain documents with a mark (read)."""
    encode = _ENCODINGS[encoding]
    wide = "UTF-16" in encoding
    theirs = _declaring_utf16 if wide else str
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        _product_reads_bytes(encode(theirs(_DTD_DOCUMENT)))
    assert _product_reads_bytes(encode(theirs(_PLAIN_DOCUMENT))).project_title == "Plain"
    if wide and "with a mark" in encoding:
        for document in (_DTD_DOCUMENT, _PLAIN_DOCUMENT):
            with pytest.raises(ScheduleError, match="UTF-16 or UTF-32 byte-order mark"):
                sr.read_mspdi(encode(document))
        return
    with pytest.raises(ScheduleError, match=_DECLARATION):
        sr.read_mspdi(encode(_DTD_DOCUMENT))
    plain = sr.read_mspdi(encode(_PLAIN_DOCUMENT))
    assert (plain.title, [t.uid for t in plain.tasks]) == ("Plain", [1])


@pytest.mark.parametrize(
    "encoding", ["UTF-16 little-endian, no mark", "UTF-16 big-endian, no mark"]
)
def test_a_utf16_declaration_the_keyword_test_cannot_see_is_refused_by_both(encoding: str) -> None:
    """The one case this reader's keyword test cannot see: a UTF-16 document with no byte-order
    mark hides the declaration from the text read as UTF-8 (the precondition, asserted, so a
    keyword refusal can never make this green), and expat's own document-type callback refuses it.

    PINS MOVED BY NAME. Until ADR-0550 this was the RED CONTROL
    ``test_red_control_the_products_substring_test_lets_utf16_through`` (the product READ this
    document, its title the expanded entity). From ADR-0550 to ADR-0558 the product refused it by
    the same callback. Since ADR-0558 it refuses it one step sooner, for its encoding: UTF-16
    without a mark has to declare itself, and the one that does is decoded as UTF-16, where the
    keyword test sees the declaration.

    Seen red: against the product as it was at ``92d64277`` (it reads the document; the title is
    the entity's text), and against this reader with its document-type hook removed (it reads
    the document the product refuses)."""
    data = _ENCODINGS[encoding](_DTD_DOCUMENT)
    text = data.decode("utf-8-sig", errors="replace")
    assert "<!DOCTYPE" not in text and "<!ENTITY" not in text
    with pytest.raises(ImporterError, match="without a byte-order mark must declare UTF-16"):
        _product_reads_bytes(data)
    with pytest.raises(ImporterError, match="DTD or entity declaration"):
        _product_reads_bytes(_ENCODINGS[encoding](_declaring_utf16(_DTD_DOCUMENT)))
    with pytest.raises(ScheduleError, match=_DECLARATION):
        sr.read_mspdi(data)


def _bomb(depth: int = 9) -> str:
    """Billion laughs: ``depth`` levels of ten — a billion expansions of a three-letter word."""
    levels = "".join(f'<!ENTITY l{i} "{f"&l{i - 1};" * 10}">' for i in range(1, depth + 1))
    return (
        f'<?xml version="1.0"?><!DOCTYPE Project [<!ENTITY l0 "lol">{levels}]>'
        f"<Project {NS}><Title>&l{depth};</Title></Project>"
    )


@pytest.mark.parametrize(
    "encoding", ["UTF-8", "UTF-16 little-endian, no mark", "UTF-16 big-endian, no mark"]
)
def test_an_entity_expansion_bomb_is_refused_before_anything_is_expanded(
    encoding: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The refusal comes from the document-type hook, which stops the parser at once: no element
    and no character of the document reaches the tree builder, so nothing is expanded.

    Seen red: with the hook removed the document is handed to expat whole — the refusal is then
    expat's amplification limit ("not well-formed XML"), not this guard, and on an expat older
    than 2.4 it would be no refusal at all."""
    seen: list[str] = []

    class Watching(ET.TreeBuilder):
        def start(self, tag: Any, attrs: Any) -> ET.Element:
            seen.append(tag)
            return super().start(tag, attrs)

        def data(self, text: str) -> None:
            seen.append(text)
            super().data(text)

    monkeypatch.setattr(sr.ET, "TreeBuilder", Watching)
    with pytest.raises(ScheduleError, match=_DECLARATION):
        sr.read_mspdi(_ENCODINGS[encoding](_bomb()))
    assert seen == []


def test_an_external_subset_and_a_declaration_after_a_comment_are_refused() -> None:
    """In UTF-8 the product's keyword test refuses each of these first; in UTF-16 without a mark
    it cannot see them, and the parser hook must.

    Seen red: refusing only a document type that has an INTERNAL subset (the ``SYSTEM``,
    ``PUBLIC`` and bare forms are then read in UTF-16); the hook removed (all four are read in
    UTF-16); the keyword test removed AND the hook narrowed (read in UTF-8)."""
    for prolog in (
        '<!DOCTYPE Project SYSTEM "http://example.invalid/project.dtd">',
        '<!DOCTYPE Project PUBLIC "-//X//Y" "project.dtd">',
        "<!-- a comment --><?target data?><!DOCTYPE Project>",
        "<!DOCTYPE Project [<!ELEMENT Project ANY>]>",
    ):
        document = f'<?xml version="1.0"?>{prolog}<Project/>'
        for data in (document.encode(), document.encode("utf-16-le")):
            with pytest.raises(ScheduleError, match=_DECLARATION):
                sr.read_mspdi(data)


@pytest.mark.parametrize(
    ("task_name", "head"),
    [("<![CDATA[<!DOCTYPE x>]]>", ""), ("Activity 1", "<!-- <!ENTITY e 'x'> -->")],
    ids=["in a CDATA section", "in a comment"],
)
def test_a_declaration_keyword_anywhere_in_the_text_is_refused_as_the_product_refuses_it(
    task_name: str, head: str
) -> None:
    """A PIN MOVED BY NAME (G14). Stage A's reader read a document that merely spells a
    declaration — in a CDATA section, in a comment — as content (``the_guard_reads_markup_not_
    substrings``). The product refuses it: its first guard is a keyword test on the decoded text
    (``importers/mspdi.py:307``), and LODESTAR reads exactly the files POLARIS² reads, so the
    keyword test now stands in front of the parser here too, with the same sentence. (The parser
    hook stays: it refuses the declaration the keyword test cannot see — as the product's own
    callback has since ADR-0550; above.)

    Seen red: against the reader as stage A left it (the task's name read as ``<!DOCTYPE x>``)."""
    document = _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00", name=task_name), head=head
    )
    with pytest.raises(ImporterError, match="DTD or entity"):
        parse_mspdi_text(document)
    with pytest.raises(ScheduleError, match=_DECLARATION):
        _read(document)


def test_an_oversized_file_is_refused_before_a_byte_is_parsed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The cap is 64 MB and is checked first: bytes over it are refused for their SIZE even when
    they are not XML at all, and a document one byte under it is read.

    Seen red: the cap check moved after the parse (the junk is then "not well-formed"); the
    cap not enforced; the comparison turned ``>=`` (the document exactly at the cap is refused)."""
    assert sr.MAX_SCHEDULE_BYTES == 64 * 1024 * 1024
    document = _doc(_task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")).encode()
    monkeypatch.setattr(sr, "MAX_SCHEDULE_BYTES", len(document))
    assert [t.uid for t in sr.read_mspdi(document).tasks] == [1]
    with pytest.raises(ScheduleError) as refused:
        sr.read_mspdi(document + b" ")
    # (the stage-A re-check, AV-09: the size in exact bytes, said to be larger than the cap)
    assert str(refused.value) == (
        f"The file is {len(document) + 1:,} bytes, larger than the 0 MB ({len(document):,} "
        "bytes) a schedule may be."
    )
    with pytest.raises(ScheduleError, match=r"^The file is 15,000 bytes, larger than the 0 MB "):
        sr.read_mspdi(b"\x00not xml at all" * 1000)


def test_a_file_one_byte_over_the_cap_is_never_said_in_words_that_read_as_within_it() -> None:
    """The stage-A re-check (AV-09, the reader's half of the stage-A attack's V-11): a file ONE
    byte over 64 MB was refused as "The file is 64.0 MB; a schedule of at most 64 MB can be read"
    — a size rounded to a tenth of a MB that reads as within the cap. The sentence now says the
    file is LARGER than the cap, with both counts exact."""
    with pytest.raises(ScheduleError) as refused:
        sr.read_mspdi(b" " * (sr.MAX_SCHEDULE_BYTES + 1))
    assert str(refused.value) == (
        "The file is 67,108,865 bytes, larger than the 64 MB (67,108,864 bytes) a schedule may be."
    )


# --- the task cap and the element cap (LODESTAR 2.5, stage B10; CONTRACT G31) ---------------------


def _dated_tasks(count: int, *, blank: int = 0) -> str:
    """``count`` one-day tasks, then ``blank`` blank rows (MS Project's empty rows: ``IsNull``)."""
    rows = "".join(
        _task(k, "2026-03-02T08:00:00", "2026-03-02T17:00:00") for k in range(1, count + 1)
    )
    return rows + "".join(
        f"<Task><UID>{900 + k}</UID><IsNull>1</IsNull></Task>" for k in range(blank)
    )


def _elements(data: bytes) -> int:
    """How many elements a document holds — by the standard library's own parser, not the reader's
    count (the oracle is independent of the code under test)."""
    return sum(1 for _ in ET.fromstring(data).iter())


class _Watching(ET.TreeBuilder):
    """The tree builder, counting the elements handed to it."""

    started = 0

    def start(self, tag: Any, attrs: Any) -> ET.Element:
        type(self).started += 1
        return super().start(tag, attrs)


def test_a_file_past_the_task_cap_is_refused_by_name(monkeypatch: pytest.MonkeyPatch) -> None:
    """A schedule may hold at most ``MAX_SCHEDULE_TASKS`` task rows — blank rows count: each is a
    ``<Task>`` the reader walks — and one past it is refused by a sentence that names the count
    allowed and says the file was not read, and quotes nothing of the file. The count is taken AS
    THE ELEMENTS ARRIVE: the row past the cap never reaches the tree builder, and nothing after it
    is parsed. An extra refusal (G14's safe direction): the product's importer is untouched.

    The cap is patched DOWN here (to 3) for speed; it is run at its real value by
    ``test_the_task_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands``.
    Seen red: the reader as it was (no cap: the fourth task read); the count taken after the parse
    (the builder then saw every element); a cap of none (``10**9``: read)."""
    assert sr.MAX_SCHEDULE_TASKS == 200_000
    monkeypatch.setattr(sr, "MAX_SCHEDULE_TASKS", 3)
    assert [t.uid for t in _read(_doc(_dated_tasks(3))).tasks] == [1, 2, 3]
    assert [t.uid for t in _read(_doc(_dated_tasks(2, blank=1))).tasks] == [1, 2]
    sentence = "The file holds more than 3 tasks, the most a schedule may have; it was not read."
    for document in (_doc(_dated_tasks(4)), _doc(_dated_tasks(2, blank=2))):
        with pytest.raises(ScheduleError) as refused:
            _read(document)
        assert str(refused.value) == sentence
    # a <Task> anywhere but the project's task table is no row of it (the reader walks the
    # root's FIRST <Tasks>): a second table's and an unknown element's are not counted
    elsewhere = "<Tasks>" + _dated_tasks(4) + "</Tasks><Extra>" + "<Task/>" * 9 + "</Extra>"
    assert [t.uid for t in _read(_doc(_dated_tasks(3), close=elsewhere + "</Project>")).tasks] == [
        1,
        2,
        3,
    ]
    # refused as the fourth row ARRIVES: the builder never sees it, nor anything after it
    monkeypatch.setattr(sr.ET, "TreeBuilder", _Watching)
    document = _doc(_dated_tasks(4) + "".join(f"<Note{k}/>" for k in range(500)))
    _Watching.started = 0
    with pytest.raises(ScheduleError, match="more than 3 tasks"):
        _read(document)
    before_the_fourth = document.split("<Task><UID>4</UID>")[0]
    assert _Watching.started == before_the_fourth.count("<") - before_the_fourth.count("</") - 1
    assert _Watching.started < _elements(document.encode()) - 500


def test_a_project_of_tiny_elements_past_the_element_cap_is_refused_by_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A ``<Project>`` of tiny elements that are no tasks escapes a task cap (map M2: 64 MiB of
    ``<a/>`` read as no tasks at +1,415 MB). A document may hold at most ``MAX_SCHEDULE_ELEMENTS``
    elements, counted inside the parse as each one ARRIVES: one past it is refused by a sentence
    that names the count allowed and that the file was not read — before the rest of the tree is
    built (the builder sees exactly the elements allowed).

    The cap is patched DOWN here for speed; it is run at its real value by
    ``test_the_element_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands``.
    Seen red: the reader as it was (read as no tasks); the count taken after the parse (the
    builder saw every element); the comparison turned ``>=`` (a document exactly at the cap
    refused)."""
    assert sr.MAX_SCHEDULE_ELEMENTS == 5_000_000
    tiny = _doc(head="<a/>" * 200).encode()
    count = _elements(tiny)
    assert count > 200
    monkeypatch.setattr(sr, "MAX_SCHEDULE_ELEMENTS", count)
    assert sr.read_mspdi(tiny).tasks == ()
    monkeypatch.setattr(sr, "MAX_SCHEDULE_ELEMENTS", count - 1)
    with pytest.raises(ScheduleError) as refused:
        sr.read_mspdi(tiny)
    assert str(refused.value) == (
        f"The file holds more than {count - 1:,} XML elements, the most a schedule may have; "
        "it was not read."
    )
    monkeypatch.setattr(sr, "MAX_SCHEDULE_ELEMENTS", 50)
    monkeypatch.setattr(sr.ET, "TreeBuilder", _Watching)
    _Watching.started = 0
    with pytest.raises(ScheduleError, match=r"^The file holds more than 50 XML elements"):
        sr.read_mspdi(tiny)
    assert _Watching.started == 50


def _tracked_schedules() -> dict[str, bytes]:
    """Every MSPDI in the tree the reader is held to: each file under ``tests/fixtures`` and under
    ``00_REFERENCE_INTAKE`` — any name, gzip opened (the intake's extensions are not trusted) —
    whose root element is ``<Project>``."""
    found: dict[str, bytes] = {}
    for top in (FIXTURES, ROOT / "00_REFERENCE_INTAKE"):
        for path in sorted(top.rglob("*")):
            if not path.is_file():
                continue
            with path.open("rb") as raw:
                packed = raw.read(2) == b"\x1f\x8b"
            with gzip.open(path, "rb") if packed else path.open("rb") as stream:
                head = stream.read(65536)
            if _root_tag(head) != "Project":
                continue
            data = path.read_bytes()
            found[path.relative_to(ROOT).as_posix()] = gzip.decompress(data) if packed else data
    return found


def test_no_tracked_schedule_comes_near_either_cap() -> None:
    """Every tracked MSPDI — 29 under ``tests/fixtures``, 14 under ``00_REFERENCE_INTAKE``, at the
    time of writing — holds under a TENTH of each cap, counted by the standard library's parser:
    a later cap that bites a real file is red here, and stage A's differential suites read every
    one of them unchanged. (The largest: 484,889 elements and 2,126 tasks.)

    Seen red: the reader as it was (no caps); either cap lowered under ten times the largest."""
    found = _tracked_schedules()
    assert sum(name.startswith("tests/") for name in found) >= 29
    assert sum(name.startswith("00_REFERENCE_INTAKE/") for name in found) >= 14
    worst_elements, worst_tasks = 0, 0
    for name, data in found.items():
        root = ET.fromstring(data)
        elements = sum(1 for _ in root.iter())
        tables = [child for child in root if str(child.tag).rpartition("}")[2] == "Tasks"]
        tasks = (
            sum(1 for row in tables[0] if str(row.tag).rpartition("}")[2] == "Task")
            if tables
            else 0
        )
        assert elements < sr.MAX_SCHEDULE_ELEMENTS // 10, (name, elements)
        assert tasks < sr.MAX_SCHEDULE_TASKS // 10, (name, tasks)
        worst_elements, worst_tasks = max(worst_elements, elements), max(worst_tasks, tasks)
    assert (worst_elements, worst_tasks) == (484_889, 2_126)


def test_the_task_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands() -> None:
    """The task cap AT ITS REAL VALUE, nothing patched. A schedule of 200,000 rows — one task and
    199,999 blank rows, each a row the reader walks — is read; ONE blank row more is refused in
    the words the operator reads, typed here in full. The count allowed is written with its
    thousands separated, "200,000", never as a run of digits. The cap's other test patches it
    down to 3, where a separator cannot show.

    Seen red (stage B10's verifier, V1): the sentence written without the separator ("200000") —
    every other test stayed green. And: the separator written as an underscore ("200_000"); a cap
    that fires ONE row late at this size and at no size another test patches it to (the 200,001
    rows were read), and one that fires one row early (the 200,000 were refused)."""
    assert sr.MAX_SCHEDULE_TASKS == 200_000
    at_the_cap = _dated_tasks(1, blank=199_999)
    assert at_the_cap.count("<Task>") == 200_000
    assert [t.uid for t in _read(_doc(at_the_cap)).tasks] == [1]
    one_past = _dated_tasks(1, blank=200_000)
    assert one_past.count("<Task>") == 200_001
    with pytest.raises(ScheduleError) as refused:
        _read(_doc(one_past))
    assert str(refused.value) == (
        "The file holds more than 200,000 tasks, the most a schedule may have; it was not read."
    )


class _Counting(ET.TreeBuilder):
    """A tree builder that counts the elements handed to it and builds NOTHING — for a document
    too large to build in a test (5,000,000 elements hold about 450 MiB as a tree, measured). The
    reader's count refuses an element BEFORE it hands it on, so what this does with the ones it is
    given cannot move the count or the sentence. Reaching :meth:`close` means the parse ran to its
    end: no cap stopped it."""

    started = 0

    def start(self, tag: Any, attrs: Any) -> Any:
        type(self).started += 1

    def end(self, tag: Any) -> Any:
        return None

    def data(self, data: Any) -> Any:
        return None

    def close(self) -> Any:
        raise AssertionError("no cap refused the document: it was parsed to its end")


def test_the_element_cap_at_its_real_value_is_refused_in_words_that_separate_its_thousands(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The element cap AT ITS REAL VALUE — the cap is not patched: a document of 5,000,001
    elements, ONE past it, is refused in the words the operator reads, typed here in full. The
    count allowed is written with its thousands separated, "5,000,000", never as a run of digits.
    The cap's other test patches it down to a few hundred and to 50, where a separator cannot
    show.

    Only the tree builder is swapped (:class:`_Counting`), for the memory: it is handed exactly
    the 5,000,000 elements allowed, and the one past them — the document's last — never reaches
    it.

    Seen red (stage B10's verifier, V1): the sentence written without the separator ("5000000")
    — every other test stayed green. And: the separator written as an underscore; a cap that
    fires ONE element late at this size and at no size another test patches it to (the document
    was parsed to its end), and one that fires one early (the builder was handed 4,999,999)."""
    assert sr.MAX_SCHEDULE_ELEMENTS == 5_000_000
    # the frame's elements by the standard library's parser, the rest tiny ones in its head: the
    # 5,000,001st to arrive is then the document's LAST element, its <Tasks>
    frame = _elements(_doc().encode())
    assert _elements(_doc(head="<a/>" * 9).encode()) == frame + 9
    tiny = _doc(head="<a/>" * (5_000_001 - frame))
    assert tiny.count("<a/>") + frame == 5_000_001
    monkeypatch.setattr(sr.ET, "TreeBuilder", _Counting)
    _Counting.started = 0
    with pytest.raises(ScheduleError) as refused:
        _read(tiny)
    assert str(refused.value) == (
        "The file holds more than 5,000,000 XML elements, the most a schedule may have; "
        "it was not read."
    )
    assert _Counting.started == 5_000_000


_MS_PROJECT = "http://schemas.microsoft.com/project"
_ANOTHER = "urn:example:another"
#: How the tags of a ``<Project>`` may carry a namespace, each with the namespace its root, its
#: task table and a task row then hold, and a row's start tag as it is written. The reader drops
#: EVERY namespace from a tag before it walks the tree, and so does the product importer, so each
#: of these is a document both read — and one the task cap must count the rows of. Every tracked
#: schedule has the first shape (43 of 43).
_TAG_SHAPES: dict[str, tuple[str, str, str, str]] = {
    "the MS Project namespace by default": (_MS_PROJECT, _MS_PROJECT, _MS_PROJECT, "<Task>"),
    "no namespace at all": ("", "", "", "<Task>"),
    "a prefix on every tag": (_MS_PROJECT, _MS_PROJECT, _MS_PROJECT, "<p:Task>"),
    "another namespace by default": (_ANOTHER, _ANOTHER, _ANOTHER, "<Task>"),
    "a plain table of prefixed rows": ("", "", _MS_PROJECT, "<p:Task>"),
    "a prefixed table of plain rows": ("", _MS_PROJECT, "", "<Task>"),
}


def _shaped(shape: str, tasks: str, *, close: str = "</Project>") -> str:
    """The document of ``tasks`` with its tags carrying a namespace as ``shape`` says."""
    if shape == "the MS Project namespace by default":
        return _doc(tasks, close=close)
    if shape == "no namespace at all":
        return _doc(tasks, root="<Project>", close=close)
    if shape == "another namespace by default":
        return _doc(tasks, root=f'<Project xmlns="{_ANOTHER}">', close=close)
    if shape == "a prefix on every tag":
        declaration, body = _doc(tasks, root="<Project>", close=close).split("?>")
        body = re.sub(r"<(/?)(?=\w)", r"<\1p:", body)  # every start tag and every end tag
        return f"{declaration}?>" + body.replace(
            "<p:Project>", f'<p:Project xmlns:p="{_MS_PROJECT}">'
        )
    document = _doc(tasks, root=f'<Project xmlns:p="{_MS_PROJECT}">', close=close)
    if shape == "a plain table of prefixed rows":
        for plain in ("<Task>", "</Task>", "<Task/>"):
            document = document.replace(plain, plain.replace("Task", "p:Task"))
        return document
    assert shape == "a prefixed table of plain rows"
    return document.replace("<Tasks>", "<p:Tasks>").replace("</Tasks>", "</p:Tasks>")


def _namespace(element: ET.Element) -> str:
    """The namespace of ``element``'s tag as the standard library's parser reads it; ``""`` for
    none."""
    return str(element.tag)[1:].partition("}")[0] if str(element.tag).startswith("{") else ""


@pytest.mark.parametrize("shape", list(_TAG_SHAPES))
def test_the_task_cap_counts_the_rows_whatever_namespace_the_tags_carry(
    shape: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The task cap counts the rows the reader walks — and the reader walks a ``<Project>`` whose
    tags carry the MS Project namespace, another one, or none at all, and a table and rows that
    differ in it: it drops every namespace from a tag. Each shape here is a document the product
    importer reads too (it has no cap); so, whatever the shape, a schedule at the cap is read, one
    row past it — a blank row counts — is refused by the cap's sentence, and a ``<Task>`` anywhere
    but the project's first task table is no row of it. The cap's first test writes the MS Project
    namespace on every document, as every tracked schedule does.

    The cap is patched down (to 3) for speed. Seen red (stage B10's verifier): a plain ``<Task>``
    no longer counted (V2: "no namespace at all" and "a prefixed table of plain rows" read their
    fourth row) and a plain ``<Tasks>`` that never opens the count (V2b: "no namespace at all" and
    "a plain table of prefixed rows") — every other test stayed green under both. And: a count
    that knows the MS Project namespace only (the other namespace's rows went uncounted); a plain
    ``<Task>`` counted wherever it stands, and a plain ``<Tasks>`` that opens the count again for
    a second table (the rows elsewhere were counted)."""
    four = _shaped(shape, _dated_tasks(4))
    # the shape is the one named — by the standard library's parser, which keeps the namespaces,
    # and by the rows' tags as they are written
    *names, written = _TAG_SHAPES[shape]
    root = ET.fromstring(four.encode())
    table = next(child for child in root if str(child.tag).rpartition("}")[2] == "Tasks")
    assert [_namespace(root), _namespace(table), _namespace(table[0])] == names
    assert {_namespace(row) for row in table} == {names[2]}
    assert four.count(written) == 4
    # a document the product reads, and the reader with it (G14)
    product = parse_mspdi_text(four, source_file="synthetic.xml")
    assert [task.unique_id for task in product.tasks] == [1, 2, 3, 4]
    assert [t.uid for t in _read(four).tasks] == [1, 2, 3, 4]
    monkeypatch.setattr(sr, "MAX_SCHEDULE_TASKS", 3)
    assert [t.uid for t in _read(_shaped(shape, _dated_tasks(3))).tasks] == [1, 2, 3]
    sentence = "The file holds more than 3 tasks, the most a schedule may have; it was not read."
    for document in (four, _shaped(shape, _dated_tasks(2, blank=2))):
        with pytest.raises(ScheduleError) as refused:
            _read(document)
        assert str(refused.value) == sentence
    # a second table's rows and an unknown element's are no rows of the project's task table
    elsewhere = "<Tasks>" + _dated_tasks(4) + "</Tasks><Extra>" + "<Task/>" * 9 + "</Extra>"
    crowded = _shaped(shape, _dated_tasks(3), close=elsewhere + "</Project>")
    assert [t.uid for t in _read(crowded).tasks] == [1, 2, 3]


@pytest.mark.parametrize(
    ("data", "sentence"),
    [
        (b"", "The file is empty."),
        (b"hello, this is not XML", "not well-formed XML (syntax error, line 1, column 0)"),
        (b"<Project><Title>cut off", "not well-formed XML (no element found"),
        (b"<Project/><Project/>", "not well-formed XML (junk after document element"),
        (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(64), "native MS Project file (.mpp)"),
        # PINS MOVED BY NAME (E-08-F2, lead rulings R-89 / R-177): refused earlier, by the true
        # reason — the declaration. The old lines, kept:
        #   (b'<?xml version="1.0" encoding="no-such-code"?><Project/>', "no usable project start"),
        #   (b'<?xml version="1.0" encoding="utf-7"?><Project/>', "no usable project start"),
        (b'<?xml version="1.0" encoding="no-such-code"?><Project/>', _OTHER_ENCODING),
        (b'<?xml version="1.0" encoding="utf-7"?><Project/>', _OTHER_ENCODING),
        (b"\xff\xfe<\x00P\x00/\x00>\x00", "UTF-16 or UTF-32 byte-order mark"),
        (b"<Project>&undefined;</Project>", "not well-formed XML (undefined entity"),
        (b"<Tasks/>", "outermost element is not <Project>"),
    ],
)
def test_bytes_that_are_not_a_schedule_are_refused_by_name(data: bytes, sentence: str) -> None:
    """Each refused by the product as well. Two pins MOVED BY NAME (G14): a declared encoding
    expat has no decoder for was refused as "a text encoding that cannot be read"; the product
    reads every file as UTF-8 whatever it declares, and so did this reader — those two were
    refused for what they lack, a project start, as the product refuses them. MOVED AGAIN BY NAME
    (E-08-F2, lead rulings R-89 / R-177): this reader refuses a declaration of any encoding but
    UTF-8 first, by its own sentence; the product still refuses both (for the project start).

    Seen red: the root check dropped (``<Tasks/>`` is then "no usable project start"); the
    empty-file, native-file and byte-order-mark sentences dropped (each is then expat's "not
    well-formed")."""
    with pytest.raises(ImporterError):
        _product_reads_bytes(data)
    with pytest.raises(ScheduleError) as refusal:
        sr.read_mspdi(data)
    assert sentence in str(refusal.value), str(refusal.value)


def test_a_declared_encoding_is_not_read_and_a_byte_that_is_not_utf_8_is_refused_by_name() -> None:
    """A PIN MOVED BY NAME (G14). Stage A's reader honoured a declared single-byte encoding and
    read ``Café façade`` from cp1252 bytes (``a_single_byte_encoding_expat_can_decode_is_read``).
    The product decodes every file as UTF-8 and replaces a byte that is not UTF-8
    (``importers/mspdi.py:138``) — what POLARIS² shows: ``Caf\\ufffd fa\\ufffdade``, the
    replacement character where each cp1252 byte stood. MOVED AGAIN BY NAME (E-08-F2, lead rulings
    R-89 / R-177; was ``..._is_replaced``): this reader no longer shows that garbling — it refuses
    the file by name. AND AGAIN BY NAME (ADR-0558, landed 2026-12-28): the product's garbled
    reading stood here as the stated contrast; the product refuses the file too now. The old line:
    ``assert product.tasks[0].name == sr.read_mspdi(data).tasks[0].name == "Caf� fa�ade"``.

    Seen red: against the reader as stage A left it (``Café façade``); against f197e16's reader
    (``Caf� fa�ade``, read)."""
    document = _doc(_task(1, name="Café façade")).replace("UTF-8", "windows-1252")
    data = document.encode("cp1252")
    with pytest.raises(ImporterError, match="declaring the encoding 'windows-1252' is refused"):
        _product_reads_bytes(data)
    with pytest.raises(ScheduleError) as refusal:
        sr.read_mspdi(data)
    assert str(refusal.value) == _NOT_UTF8
    assert "Caf" not in str(refusal.value)


# --- what a page asks: the catalogue, display, select, guess_mapping ------------------------

#: Shaped like the reference conversion of ``Large_Test_File.mpp`` (83 definitions; a summary
#: flagged "Plng Pkg" with four baselines) and ``Project5.mpp`` — invented names and dates.
_PAGE_DEFS = (
    _define(188743731, "Text1")
    + _define(188743732, "Start1", "Compare Start Temp")
    + _define(188743733, "Finish1", "Compare Finish Temp (Finish1)")
    + _define(188743749, "Text9", "IPT/ SUB")
    + _define(188743750, "Text10", "Critical Path (SSI Tools)")
    + _define(188743753, "Flag2", "Plng Pkg")
    + _define(188743767, "Number1", "VAR to Compare Finish")
    + _define(188743783, "Duration1", "Baseline Duration Variance")
    + _define(188743784, "Duration2", "Compare Duration")
    + _define(188743975, "Flag14", "Temp Flag")
    + _define(188744016, "Text30", "Work Package ID")
    + _define(188744096, "Outline Code1", "Position")
    + _define(188744354, "Enterprise Flag16")
    + _define(188744529, "Enterprise Project Cost1", "Contract Total")
    + _define(188744539, "Enterprise Project Date1", "Project Status Date")
    + _define(205521482, "Enterprise Outline Code1", "Employee Type")
    + _define(205521520, "Enterprise Outline Code20", "Skills")
)
_PAGE_TASKS = (
    # the project summary row
    _task(0, "2026-03-02T08:00:00", "2026-09-30T17:00:00", "<ID>0</ID><Summary>1</Summary>")
    # a flagged SUMMARY with four baselines, shaped like UID 806 of the reference file
    + _task(
        806,
        "2026-04-06T08:00:00",
        "2026-06-12T17:00:00",
        "<ID>12</ID><Active>1</Active><WBS>1.9.9.13</WBS><OutlineNumber>1.7.10.23</OutlineNumber>"
        "<OutlineLevel>4</OutlineLevel><Priority>500</Priority><Duration>PT400H0M0S</Duration>"
        "<DurationFormat>7</DurationFormat><Milestone>0</Milestone><Summary>1</Summary>"
        "<Critical>0</Critical><PercentComplete>26</PercentComplete>"
        "<PercentWorkComplete>27.50</PercentWorkComplete><TotalSlack>1228800</TotalSlack>"
        "<FreeSlack>-9600</FreeSlack><ConstraintType>4</ConstraintType>"
        "<ConstraintDate>2026-04-06T08:00:00</ConstraintDate><CreateDate>2025-10-31T15:39:00</CreateDate>"
        "<Cost>133400</Cost><ActualCost>14685941.6923</ActualCost><Work>PT96H0M0S</Work>",
        _value(188743732, "2026-02-12T08:00:00"),
        _value(188743733, "1984-01-01T00:00:00"),
        _value(188743749, "Structures"),
        _value(188743753, "1"),
        _value(188743767, "472.50"),
        _value(188743783, "PT-240H0M0S", "<DurationFormat>7</DurationFormat>"),
        _value(188743784, "PT3652H0M0S", "<DurationFormat>7</DurationFormat>"),
        _value(188744529, "25000000"),
        _value(188744539, "2026-03-27T17:00:00"),
        _baseline(
            0, "2026-03-30T08:00:00", "2026-06-05T17:00:00", "<Duration>PT392H0M0S</Duration>"
        ),
        _baseline(
            1, "2026-03-23T08:00:00", "2026-05-29T17:00:00", "<Duration>PT388H0M0S</Duration>"
        ),
        _baseline(9, "2026-03-16T08:00:00", "2026-05-22T17:00:00"),
        _baseline(
            10,
            "",
            "2026-05-15T17:00:00",
            "<Duration>PT48H0M0S</Duration><DurationFormat>8</DurationFormat>",
        ),
        name="Fabricate pump skids",
    )
    # a flagged activity on an elapsed duration
    + _task(
        807,
        "2026-04-07T08:00:00",
        "2026-04-10T08:00:00",
        "<ID>13</ID><Duration>PT72H0M0S</Duration><DurationFormat>8</DurationFormat>"
        "<RemainingDuration>PT36H0M0S</RemainingDuration><PercentComplete>50</PercentComplete>"
        "<Critical>1</Critical><Milestone>0</Milestone><Summary>0</Summary>",
        _value(188743749, "Structures"),
        _value(188743753, "1"),
        _value(188743783, "PT-5H36M0S"),
        _value(188743784, "PT0H-35M0S"),
        name="Cure grout",
    )
    # a flagged milestone in another swimlane
    + _task(
        808,
        "2026-05-01T17:00:00",
        "2026-05-01T17:00:00",
        "<ID>14</ID><Duration>PT0H0M0S</Duration><DurationFormat>7</DurationFormat>"
        "<Milestone>1</Milestone><Summary>0</Summary>",
        _value(188743749, "Controls"),
        _value(188743753, "1"),
        _value(188743784, "-PT8H0M0S"),
        name="Panels delivered",
    )
    # flagged, with no swimlane value
    + _task(
        809, "2026-05-04T08:00:00", "2026-05-08T17:00:00", _value(188743753, "1"), name="Pull cable"
    )
    # flagged, with no stored finish
    + _task(
        810,
        "2026-05-11T08:00:00",
        "",
        _value(188743749, "Controls"),
        _value(188743753, "1"),
        name="Terminate",
    )
    # flagged, inactive AND with no swimlane value
    + _task(
        811,
        "2026-05-12T08:00:00",
        "2026-05-12T17:00:00",
        "<Active>0</Active>",
        _value(188743753, "1"),
        name="Descoped test",
    )
    # not flagged: a stored 0, and no value at all
    + _task(
        812,
        "2026-05-13T08:00:00",
        "2026-05-13T17:00:00",
        _value(188743749, "Controls"),
        _value(188743753, "0"),
        name="Loop check",
    )
    + _task(
        813,
        "2026-05-14T08:00:00",
        "2026-05-14T17:00:00",
        _value(188743749, "Controls"),
        name="Punch list",
    )
    + "<Task><UID>814</UID><ID>20</ID><IsNull>1</IsNull></Task>"
)


@cache
def _page() -> sr.Schedule:
    return _read(_doc(_PAGE_TASKS, defs=_PAGE_DEFS, head="<Title>Pump Station Refit</Title>"))


def test_the_fields_offered_are_those_this_file_carries_then_those_it_defines_for_tasks() -> None:
    """Standard fields first, in catalogue order, only where a task carries one; each baseline's
    Start / Finish / Duration by number; then the file's own definitions in file order — without
    the two that sit in the RESOURCE block of field numbers and that no task carries.

    Seen red: offering every catalogue field; offering the resource-block definitions; leaving
    out a defined field no task carries; labelling baseline 0 "Baseline0"; appending the raw name
    to an alias that already ends with it; every custom field typed as text."""
    fields = _page().fields
    assert [f.label for f in fields if f.group == "standard"] == [
        "ID",
        "Unique ID",
        "Name",
        "WBS",
        "Outline Number",
        "Outline Level",
        "Duration",
        "Start",
        "Finish",
        "Total Slack",
        "Free Slack",
        "% Complete",
        "% Work Complete",
        "Remaining Duration",
        "Work",
        "Cost",
        "Actual Cost",
        "Constraint Type",
        "Constraint Date",
        "Priority",
        "Critical",
        "Milestone",
        "Summary",
        "Active",
        "Created",
        "Baseline Start",
        "Baseline Finish",
        "Baseline Duration",
        "Baseline1 Start",
        "Baseline1 Finish",
        "Baseline1 Duration",
        "Baseline9 Start",
        "Baseline9 Finish",
        "Baseline10 Finish",
        "Baseline10 Duration",
    ]
    assert [(f.key, f.label, f.kind, f.raw, f.alias) for f in fields if f.group == "custom"] == [
        ("ext:188743731", "Text1", "text", "Text1", ""),
        ("ext:188743732", "Compare Start Temp (Start1)", "date", "Start1", "Compare Start Temp"),
        (
            "ext:188743733",
            "Compare Finish Temp (Finish1)",
            "date",
            "Finish1",
            "Compare Finish Temp (Finish1)",
        ),
        ("ext:188743749", "IPT/ SUB (Text9)", "text", "Text9", "IPT/ SUB"),
        (
            "ext:188743750",
            "Critical Path (SSI Tools) (Text10)",
            "text",
            "Text10",
            "Critical Path (SSI Tools)",
        ),
        ("ext:188743753", "Plng Pkg (Flag2)", "flag", "Flag2", "Plng Pkg"),
        (
            "ext:188743767",
            "VAR to Compare Finish (Number1)",
            "number",
            "Number1",
            "VAR to Compare Finish",
        ),
        (
            "ext:188743783",
            "Baseline Duration Variance (Duration1)",
            "duration",
            "Duration1",
            "Baseline Duration Variance",
        ),
        (
            "ext:188743784",
            "Compare Duration (Duration2)",
            "duration",
            "Duration2",
            "Compare Duration",
        ),
        ("ext:188743975", "Temp Flag (Flag14)", "flag", "Flag14", "Temp Flag"),
        ("ext:188744016", "Work Package ID (Text30)", "text", "Text30", "Work Package ID"),
        ("ext:188744096", "Position (Outline Code1)", "text", "Outline Code1", "Position"),
        ("ext:188744354", "Enterprise Flag16", "flag", "Enterprise Flag16", ""),
        (
            "ext:188744529",
            "Contract Total (Enterprise Project Cost1)",
            "cost",
            "Enterprise Project Cost1",
            "Contract Total",
        ),
        (
            "ext:188744539",
            "Project Status Date (Enterprise Project Date1)",
            "date",
            "Enterprise Project Date1",
            "Project Status Date",
        ),
    ]
    by_key = {f.key: f for f in fields}
    assert (by_key["std:% Complete"].kind, by_key["std:Total Slack"].kind) == (
        "percent",
        "duration",
    )
    assert (by_key["bl:10:Duration"].kind, by_key["bl:9:Start"].kind) == ("duration", "date")
    assert {f.kind for f in fields} <= {
        "text",
        "flag",
        "date",
        "number",
        "duration",
        "percent",
        "cost",
        "bool",
    }
    assert [f.label for f in sr.text_fields(_page())] == [
        "Text1",
        "IPT/ SUB (Text9)",
        "Critical Path (SSI Tools) (Text10)",
        "Work Package ID (Text30)",
    ]
    assert [f.label for f in sr.flag_fields(_page())] == ["Plng Pkg (Flag2)", "Temp Flag (Flag14)"]


def test_the_text_and_flag_choices_are_text1_to_30_and_flag1_to_20_in_number_order() -> None:
    """Seen red: sorting the choices as text (``Text10`` before ``Text2``); admitting ``Text31``
    or an ``Enterprise Text`` field as a swimlane choice."""
    names = ["Text10", "Text2", "Text31", "Text0", "Enterprise Text1", "Text30", "Text1", "Text02"]
    names += ["Flag20", "Flag3", "Flag21", "Flag0", "Enterprise Flag1", "Flag1", "Number1"]
    schedule = _read(
        _doc(
            _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00"),
            defs="".join(_define(188743700 + n, name) for n, name in enumerate(names)),
        )
    )
    assert [f.raw for f in sr.text_fields(schedule)] == ["Text1", "Text2", "Text10", "Text30"]
    assert [f.raw for f in sr.flag_fields(schedule)] == ["Flag1", "Flag3", "Flag20"]


def test_display_shows_each_kind_as_a_slide_shows_it() -> None:
    """Expected values worked by hand from the stored text (the file's day is 480 minutes):

    * ``PT400H0M0S`` = 24,000 min / 480 = 50 d; ``PT96H0M0S`` of work = 5,760 / 480 = 12 d;
    * ``TotalSlack`` 1,228,800 tenths = 122,880 min / 480 = 256 d; ``FreeSlack`` -9,600 = -960
      min = -2 d;
    * ``PT72H0M0S`` in format 8 (elapsed days) = 4,320 min / 1,440 = 3 ed; the remaining
      ``PT36H0M0S`` shares the task's format: 2,160 / 1,440 = 1.5 ed;
    * baseline 10's ``PT48H0M0S`` carries its OWN format 8: 2,880 / 1,440 = 2 ed;
    * ``PT-240H0M0S`` = -14,400 / 480 = -30 d; ``PT-5H36M0S`` = -(336) / 480 = -0.7 d;
      ``PT0H-35M0S`` = -35 / 480 = -0.0729 -> -0.07 d; ``-PT8H0M0S`` = -480 / 480 = -1 d;
    * ``Cost`` 133,400 hundredths = 1,334.00; 14,685,941.6923 hundredths = 146,859.416923 ->
      146,859.42; the custom cost 25,000,000 = 250,000.00.

    Seen red: an elapsed duration shown in working days; a slack read as minutes instead of
    tenths; a cost shown unscaled; a value's own duration format ignored for the task's; a
    sentinel date shown as 1/1/84; an absent value shown as 0; a negative span losing its sign;
    a number keeping its trailing zeros; a constraint shown as its code."""
    page = _page()
    by_label = {f.label: f.key for f in page.fields}
    task = {t.uid: t for t in page.tasks}

    def shown(uid: int, label: str) -> str:
        return sr.display(page, task[uid], by_label[label])

    assert {label: shown(806, label) for label in by_label if shown(806, label)} == {
        "ID": "12",
        "Unique ID": "806",
        "Name": "Fabricate pump skids",
        "WBS": "1.9.9.13",
        "Outline Number": "1.7.10.23",
        "Outline Level": "4",
        "Duration": "50 d",
        "Start": "4/6/26",
        "Finish": "6/12/26",
        "Total Slack": "256 d",
        "Free Slack": "-2 d",
        "% Complete": "26%",
        "% Work Complete": "27.5%",
        "Work": "12 d",
        "Cost": "1,334.00",
        "Actual Cost": "146,859.42",
        "Constraint Type": "Start No Earlier Than",
        "Constraint Date": "4/6/26",
        "Priority": "500",
        "Critical": "No",
        "Milestone": "No",
        "Summary": "Yes",
        "Active": "Yes",
        "Created": "10/31/25",
        "Baseline Start": "3/30/26",
        "Baseline Finish": "6/5/26",
        "Baseline Duration": "49 d",
        "Baseline1 Start": "3/23/26",
        "Baseline1 Finish": "5/29/26",
        "Baseline1 Duration": "48.5 d",
        "Baseline9 Start": "3/16/26",
        "Baseline9 Finish": "5/22/26",
        "Baseline10 Finish": "5/15/26",
        "Baseline10 Duration": "2 ed",
        "Compare Start Temp (Start1)": "2/12/26",
        "IPT/ SUB (Text9)": "Structures",
        "Plng Pkg (Flag2)": "Yes",
        "VAR to Compare Finish (Number1)": "472.5",
        "Baseline Duration Variance (Duration1)": "-30 d",
        "Compare Duration (Duration2)": "456.5 d",
        "Contract Total (Enterprise Project Cost1)": "250,000.00",
        "Project Status Date (Enterprise Project Date1)": "3/27/26",
    }
    assert sr.value(task[806], by_label["Compare Finish Temp (Finish1)"]) == "1984-01-01T00:00:00"
    assert shown(806, "Compare Finish Temp (Finish1)") == ""  # the sources' "not set"
    assert (shown(807, "Duration"), shown(807, "Remaining Duration")) == ("3 ed", "1.5 ed")
    assert shown(807, "Baseline Duration Variance (Duration1)") == "-0.7 d"
    assert shown(807, "Compare Duration (Duration2)") == "-0.07 d"
    assert shown(808, "Compare Duration (Duration2)") == "-1 d"
    assert (shown(808, "Duration"), shown(808, "Milestone")) == ("0 d", "Yes")
    assert (shown(812, "Plng Pkg (Flag2)"), shown(813, "Plng Pkg (Flag2)")) == ("No", "")
    assert shown(807, "% Complete") == "50%"
    # absent is the empty string for every kind — never a zero the file does not hold
    for label in ("Total Slack", "% Complete", "Cost", "Duration", "Baseline Start", "Critical"):
        assert shown(809, label) == "", label
    assert sr.display(page, task[806], "std:Deadline") == ""
    assert sr.display(page, task[806], "ext:does-not-exist") == ""
    assert sr.display(page, task[806], "nonsense") == ""


def test_display_uses_the_files_own_day_and_falls_back_to_the_calendars() -> None:
    """A duration in days is the stored minutes over the file's ``MinutesPerDay`` — the option MS
    Project itself divides by — and over the project calendar's day when the file sets none.
    ``PT40H0M0S`` = 2,400 minutes: 4 d of 600, 5 d of 480.

    Seen red: always dividing by the calendar's day (the first document then shows 5 d)."""
    task = _task(
        1,
        "2026-03-02T08:00:00",
        "2026-03-06T17:00:00",
        "<Duration>PT40H0M0S</Duration><TotalSlack>12000</TotalSlack>",
    )
    declared = _read(_doc(task, head="<MinutesPerDay>600</MinutesPerDay>"))
    plain = _read(_doc(task))
    assert sr.display(declared, declared.tasks[0], "std:Duration") == "4 d"
    assert sr.display(declared, declared.tasks[0], "std:Total Slack") == "2 d"  # 1,200 min / 600
    assert sr.display(plain, plain.tasks[0], "std:Duration") == "5 d"
    assert sr.display(plain, plain.tasks[0], "std:Total Slack") == "2.5 d"


def test_a_day_figure_at_a_tie_is_shown_half_up_as_minutes_to_days_rounds_it() -> None:
    """G18: every day figure is rounded half up to 0.01 — the product's own rule,
    ``model/units.py::minutes_to_days`` (``ROUND_HALF_UP``), called here as the oracle. One hour of
    an eight-hour day is 60 / 480 = 0.125 d EXACTLY, so the rule decides it: half up 0.13, half to
    even 0.12; five hours is 0.625: 0.63 against 0.62. The tie is no corner case. Here a duration,
    a total slack of 600 tenths (60 minutes), a free slack of -3,000 tenths (-300 minutes) and two
    custom durations, one of them negative.

    Seen red: stage V's mutant D07, ``_trim`` rounding half to even ('0.12 d', '0.62 d', ...)."""
    document = _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T09:00:00",
            "<Duration>PT1H0M0S</Duration><TotalSlack>600</TotalSlack><FreeSlack>-3000</FreeSlack>",
            _value(188743783, "PT5H0M0S"),
            _value(188743784, "-PT1H0M0S"),
        ),
        defs=_define(188743783, "Duration1") + _define(188743784, "Duration2"),
    )
    schedule = _read(document)
    shown = {
        key: sr.display(schedule, schedule.tasks[0], key)
        for key in (
            "std:Duration",
            "std:Total Slack",
            "std:Free Slack",
            "ext:188743783",
            "ext:188743784",
        )
    }
    oracle = {
        key: f"{minutes_to_days(minutes, minutes_per_day=480)} d"
        for key, minutes in (
            ("std:Duration", 60),
            ("std:Total Slack", 60),
            ("std:Free Slack", -300),
            ("ext:188743783", 300),
            ("ext:188743784", -60),
        )
    }
    assert (
        shown
        == oracle
        == {
            "std:Duration": "0.13 d",
            "std:Total Slack": "0.13 d",
            "std:Free Slack": "-0.63 d",
            "ext:188743783": "0.63 d",
            "ext:188743784": "-0.13 d",
        }
    )


#: The product's own elapsed set — what ``Task.duration_is_elapsed`` is read by
#: (``importers/mspdi.py:78-80``). MPXJ 16.2.0's reader agrees: 4 / 36, 6 / 38, 8 / 40, 10 / 42 and
#: 12 / 44 are its elapsed units, 20 / 52 its elapsed percent.
_PRODUCT_ELAPSED = product_mspdi._ELAPSED_DURATION_FORMATS
_DURATION_FORMAT_CODES = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 19, 20, 21)
_DURATION_FORMAT_CODES += (35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 51, 52, 53, 0, 99, -1)


@pytest.mark.parametrize("code", _DURATION_FORMAT_CODES)
def test_a_duration_is_shown_in_elapsed_days_exactly_in_the_products_elapsed_formats(
    code: int,
) -> None:
    """``PT36H0M0S`` is 2,160 minutes: 1.5 ed of 1,440 in an elapsed format, 4.5 d of 480 in any
    other. Each code is its own case — the six ESTIMATED elapsed forms (36, 38, 40, 42, 44, 52)
    among them — and the task's duration, its baseline's and a custom duration each follow their
    OWN format. The product's reading of the task's format is the oracle.

    Seen red: stage V's mutant D15 (36, 38, 40, 42, 44 and 52 shown as working days, '4.5 d')."""
    assert frozenset({4, 6, 8, 10, 12, 20, 36, 38, 40, 42, 44, 52}) == _PRODUCT_ELAPSED
    elapsed = code in _PRODUCT_ELAPSED
    formatted = f"<Duration>PT36H0M0S</Duration><DurationFormat>{code}</DurationFormat>"
    document = _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-06T17:00:00",
            formatted,
            _baseline(0, extra=formatted),
            _value(188743783, "PT36H0M0S", f"<DurationFormat>{code}</DurationFormat>"),
        ),
        defs=_define(188743783, "Duration1"),
    )
    assert parse_mspdi_text(document).tasks[0].duration_is_elapsed is elapsed
    mine = _read(document)
    shown = [
        sr.display(mine, mine.tasks[0], key)
        for key in ("std:Duration", "bl:0:Duration", "ext:188743783")
    ]
    assert shown == ["1.5 ed" if elapsed else "4.5 d"] * 3


def test_a_cost_at_a_tie_of_the_hundredth_is_shown_half_up() -> None:
    """A cost is stored in hundredths of the currency unit: 12.5 is 0.125, 1,234,412.5 is
    12,344.125 — half up 0.13 and 12,344.13, half to even 0.12 and 12,344.12; -12.5 is -0.13 half
    up. Half up is the rule every day figure is shown by (G18), and a cost follows it.

    Seen red: stage V's mutant D14, ``_show_cost`` rounding half to even."""
    document = _doc(
        _task(
            1,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            "<Cost>12.5</Cost><ActualCost>1234412.5</ActualCost>",
            _value(188744529, "-12.5"),
        ),
        defs=_define(188744529, "Cost1"),
    )
    schedule = _read(document)
    assert [
        sr.display(schedule, schedule.tasks[0], key)
        for key in ("std:Cost", "std:Actual Cost", "ext:188744529")
    ] == ["0.13", "12,344.13", "-0.13"]


def test_a_percent_is_held_between_0_and_100_as_the_product_holds_it() -> None:
    """Seen red: the clamp dropped (150 is shown as 150%)."""
    task = _task(
        1,
        "2026-03-02T08:00:00",
        "2026-03-02T17:00:00",
        "<PercentComplete>150</PercentComplete><PercentWorkComplete>-5</PercentWorkComplete>"
        "<PhysicalPercentComplete>33.333</PhysicalPercentComplete>",
    )
    schedule = _read(_doc(task))
    shown = [sr.display(schedule, schedule.tasks[0], f.key) for f in schedule.fields][-3:]
    assert shown == ["100%", "0%", "33.33%"]
    assert schedule.tasks[0].percent == 100.0


def test_a_value_that_is_not_what_its_kind_expects_is_shown_as_stored() -> None:
    """Nothing is guessed: text in a date, number, percent, cost or duration field, a duration
    whose format code is unreadable, a span with two signs, is the text the file holds.

    Three values MOVED BY NAME (G14): a task's unreadable ``DurationFormat``, ``TotalSlack`` and
    ``Cost`` stood here; the product refuses a file that carries one, and so does this reader now
    (``test_every_file_the_product_refuses_is_refused_here_by_name``). The same three display
    rules are held here on fields the product does not read: a CUSTOM duration whose own format
    is unreadable, the ``FreeSlack`` (a slack in tenths, like the total), a second custom cost.

    Seen red: returning ``""`` for an unreadable date or duration (the operator's text
    vanishes); taking a minus sign anywhere in a span for a negative (``PT8H0M0S-`` then reads
    -1 d); an unreadable format code taken for working days; ``1E+40`` written out in full."""
    defs = (
        _define(188743767, "Number1")
        + _define(188743768, "Number2")
        + _define(188743770, "Number4")
        + _define(188743783, "Duration1")
        + _define(188743784, "Duration2")
        + _define(188743785, "Duration3")
        + _define(188743772, "Date1")
        + _define(188743774, "Cost1")
        + _define(188743775, "Cost2")
        + _define(188743752, "Flag1")
    )
    task = _task(
        1,
        "next spring",
        "2026-03-06T17:00:00",
        "<Duration>PT8H0M0S</Duration>"
        "<FreeSlack>lots</FreeSlack><PercentWorkComplete>most</PercentWorkComplete>"
        "<ConstraintType>12</ConstraintType><Priority>1e2</Priority>"
        "<Critical>maybe</Critical>",
        _value(188743767, "about 3"),
        _value(188743768, "1E+999999999"),
        _value(188743770, "1E+40"),
        _value(188743783, "PT-5H-36M0S"),
        _value(188743784, "PT8H0M0S-"),
        _value(188743785, "PT8H0M0S", "<DurationFormat>days</DurationFormat>"),
        _value(188743772, "TBD"),
        _value(188743774, "NaN"),
        _value(188743775, "n/a"),
        _value(188743752, "yes"),
    )
    document = _doc(task, defs=defs)
    parse_mspdi_text(document)  # the product reads this file: every value here is one it passes
    schedule = _read(document)
    shown = {f.label: sr.display(schedule, schedule.tasks[0], f.key) for f in schedule.fields}
    assert {k: v for k, v in shown.items() if k not in {"Unique ID", "Name", "Finish"}} == {
        "Duration": "1 d",
        "Start": "next spring",
        "Free Slack": "lots",
        "% Work Complete": "most",
        "Constraint Type": "12",
        "Priority": "100",
        "Critical": "No",
        "Number1": "about 3",
        "Number2": "1E+999999999",  # written out in full it is a gigabyte of zeros
        "Number4": "1E+40",
        "Duration1": "PT-5H-36M0S",
        "Duration2": "PT8H0M0S-",
        "Duration3": "PT8H0M0S",
        "Date1": "TBD",
        "Cost1": "NaN",
        "Cost2": "n/a",
        "Flag1": "Yes",
    }
    assert schedule.tasks[0].start is None


def test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out() -> None:
    """Six tasks carry a stored-true ``Flag2``; three are drawn (a summary among them), in file
    order, each with its swimlane; three are left out, each named under every reason that applies
    (one of them under two). A stored ``0`` and no value at all are both "not flagged".

    MOVED BY NAME (LODESTAR 2.5, stage B1, CONTRACT G35): ``left_out`` was three sentences, one
    per reason — "2 flagged tasks have no value in the swimlane field (IPT/ SUB (Text9)) and are
    not drawn: Unique ID 809 (Pull cable); Unique ID 811 (Descoped test).", "1 flagged task has no
    stored start or finish and is not drawn: Unique ID 810 (Terminate).", "1 flagged task has been
    made inactive in the schedule and is not drawn: Unique ID 811 (Descoped test)." — and is now
    the same entries in the same order as (Unique ID, name, reason): the page writes the words.

    Seen red: every task selected whatever its flag; a flagged summary dropped; an undated task
    drawn; a task named under one reason only; an entry for each reason's first task only."""
    lane, include = "ext:188743749", "ext:188743753"
    chosen = sr.select(_page(), FieldMapping(lane=lane, include=include))
    assert chosen.ready
    assert [t.uid for t in chosen.tasks] == [806, 807, 808]
    assert chosen.lanes == ("Structures", "Structures", "Controls")
    assert chosen.left_out == (
        (809, "Pull cable", "lane"),
        (811, "Descoped test", "lane"),
        (810, "Terminate", "undated"),
        (811, "Descoped test", "inactive"),
    )


def test_a_flag_is_stored_true_as_the_product_reads_a_custom_flag() -> None:
    """``1``, ``true`` and ``yes`` in any case are true (``msp_field_resolver.py:266``); ``0``,
    ``false``, ``no``, anything else and no value at all are not. A standard yes/no field is
    true only as ``1`` / ``true`` (``importers/mspdi.py:377``).

    Seen red: only ``1`` taken as true; ``yes`` taken as true for a standard field."""
    stored = ["1", "true", "TRUE", " Yes ", "yes", "0", "false", "no", "2", "x", ""]
    tasks = "".join(
        _task(
            uid,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            _value(188743749, "Lane"),
            _value(188743752, text) if text else "",
            f"<Milestone>{text.strip()}</Milestone>" if text else "",
        )
        for uid, text in enumerate(stored, start=1)
    )
    schedule = _read(_doc(tasks, defs=_define(188743749, "Text9") + _define(188743752, "Flag1")))
    custom = sr.select(schedule, FieldMapping("ext:188743749", "ext:188743752"))
    assert [t.uid for t in custom.tasks] == [1, 2, 3, 4, 5]
    standard = sr.select(schedule, FieldMapping("ext:188743749", "std:Milestone"))
    assert [t.uid for t in standard.tasks] == [1, 2, 3]
    assert [t.milestone for t in schedule.tasks] == [True] * 3 + [False] * 8
    assert [sr.display(schedule, t, "ext:188743752") for t in schedule.tasks] == (
        ["Yes"] * 5 + ["No"] * 5 + [""]
    )
    assert [sr.display(schedule, t, "std:Milestone") for t in schedule.tasks] == (
        ["Yes"] * 3 + ["No"] * 7 + [""]
    )


def test_an_inactive_flagged_task_is_left_out_for_that_alone() -> None:
    """Flagged, dated, in a swimlane — and inactive: MS Project takes an inactive task out of the
    schedule, so it is not drawn, and is named.

    Seen red: an inactive flagged task drawn."""
    tasks = "".join(
        _task(
            uid,
            "2026-03-02T08:00:00",
            "2026-03-02T17:00:00",
            _value(188743749, "Lane"),
            _value(188743752, "1"),
            active,
            name=name,
        )
        for uid, active, name in ((1, "", "Kept"), (2, "<Active>0</Active>", "Descoped"))
    )
    schedule = _read(_doc(tasks, defs=_define(188743749, "Text9") + _define(188743752, "Flag1")))
    chosen = sr.select(schedule, FieldMapping("ext:188743749", "ext:188743752"))
    assert [t.uid for t in chosen.tasks] == [1]
    # MOVED BY NAME (LODESTAR 2.5, stage B1, CONTRACT G35): ``left_out`` was the sentence "1
    # flagged task has been made inactive in the schedule and is not drawn: Unique ID 2
    # (Descoped)." and is now its structure, (Unique ID, name, reason).
    assert chosen.left_out == ((2, "Descoped", "inactive"),)


def test_nothing_is_selected_until_the_mapping_names_two_fields_of_this_file() -> None:
    """Seen red: any field accepted as the flag; every task selected whatever its flag; a
    defined flag no task carries left out of the fields (the mapping is then incomplete)."""
    page = _page()
    lane, include = "ext:188743749", "ext:188743753"
    empty = sr.Selection((), (), (), False)
    for mapping in (
        FieldMapping(),
        FieldMapping(lane=lane),
        FieldMapping(include=include),
        FieldMapping(lane=lane, include="ext:0"),
        FieldMapping(lane="ext:0", include=include),
        FieldMapping(lane=lane, include=lane),  # a text field is not a flag
        FieldMapping(lane=lane, include="std:Duration"),
    ):
        assert sr.select(page, mapping) == empty, mapping
    # a defined flag no task carries is a complete mapping that selects nothing
    unused = sr.select(page, FieldMapping(lane=lane, include="ext:188743975"))
    assert (unused.ready, unused.tasks, unused.left_out) == (True, (), ())
    # a standard yes/no field can be the flag: the milestones, here one, in its swimlane
    milestones = sr.select(page, FieldMapping(lane=lane, include="std:Milestone"))
    assert ([t.uid for t in milestones.tasks], milestones.lanes) == ([808], ("Controls",))


#: The swimlane (Text9) and include flag (Flag1) of the documents ``select`` is held to below.
_SELECT_DEFS = _define(188743749, "Text9") + _define(188743752, "Flag1")
_SELECT_MAPPING = FieldMapping("ext:188743749", "ext:188743752")
_ONE_DAY = ("2026-03-02T08:00:00", "2026-03-02T17:00:00")


def _flagged(
    uid: int, name: str | None, start: str, finish: str, *children: str, lane: str = "Lane"
) -> str:
    """A task whose include flag is stored true. ``name`` is the text of its ``<Name>`` exactly
    as written — ``None`` writes no ``<Name>`` at all; ``lane`` ``""`` writes no swimlane value."""
    parts = [f"<UID>{uid}</UID>"]
    if name is not None:
        parts.append(f"<Name>{name}</Name>")
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    values = (_value(188743749, lane) if lane else "") + _value(188743752, "1")
    return f"<Task>{''.join(parts)}{''.join(children)}{values}</Task>"


def test_select_leaves_out_a_nameless_task_and_one_that_finishes_before_it_starts() -> None:
    """A flagged task with no name — no ``<Name>``, an empty one, or white space alone, which
    the reader strips to nothing (its ``task.name`` is then the reader's own "Task N", which is
    no name) — is left out as ``nameless``, its name ``""``; one whose stored finish precedes its
    start — by days, or by hours within one day — as ``reversed`` (CONTRACT G29, G35). A name
    with white space at its edges IS a name (stripped by the reader); a finish equal to the start
    is a milestone, never a reversal; a nameless task that is not flagged is not listed at all.

    Seen red: the reader as it was (both kinds absent: tasks 2-4, 6 and 7 drawn); ``select``
    without ``nameless`` (2-4 drawn) or without ``reversed`` (6 and 7 drawn); ``task.name``
    taken for the name (no task nameless); the reversal read on the days alone (7 drawn)."""
    tasks = (
        _flagged(1, "Kept", *_ONE_DAY)
        + _flagged(2, None, *_ONE_DAY)
        + _flagged(3, "", *_ONE_DAY)
        + _flagged(4, "  \t ", *_ONE_DAY)
        + _flagged(5, "  Edge spaced  ", *_ONE_DAY)
        + _flagged(6, "Backwards", "2026-03-04T08:00:00", "2026-03-03T17:00:00")
        + _flagged(7, "Same day backwards", "2026-03-02T17:00:00", "2026-03-02T08:00:00")
        + _flagged(8, "One day", "2026-03-05T17:00:00", "2026-03-05T17:00:00")
        + f"<Task><UID>9</UID><Start>{_ONE_DAY[0]}</Start><Finish>{_ONE_DAY[1]}</Finish></Task>"
    )
    schedule = _read(_doc(tasks, defs=_SELECT_DEFS))
    chosen = sr.select(schedule, _SELECT_MAPPING)
    assert [t.uid for t in chosen.tasks] == [1, 5, 8]
    assert chosen.lanes == ("Lane", "Lane", "Lane")
    assert chosen.left_out == (
        (2, "", "nameless"),
        (3, "", "nameless"),
        (4, "", "nameless"),
        (6, "Backwards", "reversed"),
        (7, "Same day backwards", "reversed"),
    )
    named = {t.uid: (t.name, sr.value(t, "std:Name")) for t in schedule.tasks}
    assert [named[uid] for uid in (2, 3, 4, 5, 9)] == [
        ("Task 2", ""),
        ("Task 3", ""),
        ("Task 4", ""),
        ("Edge spaced", "Edge spaced"),
        ("Task 9", ""),
    ]


def test_a_task_left_out_for_two_reasons_is_named_under_both() -> None:
    """One entry per task AND reason (CONTRACT G45 c), as the sentences before LODESTAR 2.5 named
    a task under each that applied: the reasons in their order (``sr.LEFT_OUT_REASONS``), the
    tasks of each in file order — here an inactive task with no swimlane value, a nameless task
    that finishes before it starts, and one with no swimlane value, no finish and inactive (three
    reasons). Every task is listed; counted by task there are three.

    Seen red: one entry per TASK, under its first reason only; the reasons in file order of the
    tasks instead of the reasons' order."""
    tasks = (
        _flagged(1, "Kept", *_ONE_DAY)
        + _flagged(2, "Descoped", *_ONE_DAY, "<Active>0</Active>", lane="")
        + _flagged(3, None, "2026-03-04T08:00:00", "2026-03-03T17:00:00")
        + _flagged(4, "Unplanned", _ONE_DAY[0], "", "<Active>0</Active>", lane="")
    )
    chosen = sr.select(_read(_doc(tasks, defs=_SELECT_DEFS)), _SELECT_MAPPING)
    assert [t.uid for t in chosen.tasks] == [1]
    # MOVED BY NAME (LODESTAR 2.5, sub-stage G51, CONTRACT G51, the operator's ruling 13): the
    # reasons were the five ("lane", "undated", "inactive", "nameless", "reversed"); a sixth,
    # "project" — the project summary task, Unique ID 0 — is appended LAST, so every entry here
    # keeps its place (tests/reports/test_schedule_task0.py holds the sixth).
    assert sr.LEFT_OUT_REASONS == (
        "lane",
        "undated",
        "inactive",
        "nameless",
        "reversed",
        "project",
    )
    assert chosen.left_out == (
        (2, "Descoped", "lane"),
        (4, "Unplanned", "lane"),
        (4, "Unplanned", "undated"),
        (2, "Descoped", "inactive"),
        (4, "Unplanned", "inactive"),
        (3, "", "nameless"),
        (3, "", "reversed"),
    )
    assert sorted({uid for uid, _name, _reason in chosen.left_out}) == [2, 3, 4]


def test_a_seventh_extra_field_is_refused_by_name() -> None:
    """At most six extra fields at once (CONTRACT G7), refused where the mapping is built — by
    ``FieldMapping`` itself, so no path can make a mapping with seven (``dataclasses.replace``
    builds one too) — with a sentence that says so and quotes no field.

    Seen red: the reader as it was (no cap, no ``MAX_EXTRAS``); no cap (seven taken); the cap at
    seven (seven taken); at five (six refused)."""
    six = tuple(f"ext:{188743731 + n}" for n in range(6))
    assert sr.MAX_EXTRAS == 6
    mapping = FieldMapping("ext:188743749", "ext:188743752", six)
    assert mapping.extras == six
    seven = (*six, "ext:188743767")
    sentence = r"^At most 6 Excel columns can be added at once; 7 were chosen\.$"  # 2.7 item 10
    with pytest.raises(ValueError, match=sentence):
        FieldMapping("ext:188743749", "ext:188743752", seven)
    with pytest.raises(ValueError, match=sentence):
        dataclasses.replace(mapping, extras=seven)
    with pytest.raises(ValueError, match=r"; 12 were chosen\.$"):
        FieldMapping(extras=six + six)
    # a mapping with six extras selects what it selects without them
    tasks = _flagged(1, "Kept", *_ONE_DAY) + _flagged(2, "Unplaced", *_ONE_DAY, lane="")
    schedule = _read(_doc(tasks, defs=_SELECT_DEFS))
    assert sr.select(schedule, mapping) == sr.select(schedule, _SELECT_MAPPING)


def test_guess_mapping_takes_only_an_alias_that_says_so_and_never_one_of_two() -> None:
    """Seen red: the first of two matching aliases guessed; a field that is not Text1 to Text30
    guessed as the swimlane; the alias matched case-sensitively."""
    assert sr.guess_mapping(_page()) == FieldMapping()
    task = _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")

    def guess(*definitions: str) -> FieldMapping:
        return sr.guess_mapping(_read(_doc(task, defs="".join(definitions))))

    assert guess(
        _define(188743731, "Text1", "Notes"),
        _define(188743734, "Text2", "One-Pager SWIMLANE"),
        _define(188743752, "Flag1", "On the one pager?"),
        _define(188743753, "Flag2", "Critical"),
    ) == FieldMapping(lane="ext:188743734", include="ext:188743752")
    assert guess(_define(188743752, "Flag1", "OnePager")).include == "ext:188743752"
    assert guess(_define(188743752, "Flag1", "ONE-PAGER include")).include == "ext:188743752"
    assert (
        guess(_define(188743731, "Text1", "Swimlane"), _define(188743734, "Text2", "Old swimlane"))
        == FieldMapping()
    )
    assert (
        guess(
            _define(188743767, "Number1", "Swimlane"),  # not a Text field
            _define(188743752, "Flag1"),  # no alias
            _define(188744354, "Enterprise Flag16", "One Pager"),  # not Flag1..Flag20
        )
        == FieldMapping()
    )


def test_notes_are_sentences_with_counts_and_none_of_the_files_text() -> None:
    """Seen red: a task's name written into the undated note; the blank-row, undated and
    undefined-value notes dropped in turn."""
    notes = _page().notes
    assert notes == (
        "1 blank row of the file was skipped.",
        "1 task carries no stored start or finish (1 of them active and not a summary); such a "
        "task cannot be drawn, and driving slack is not shown for a path that crosses one.",
    )
    undefined = _read(
        _doc(_task(1, "", "", _value(1, "a"), _value(2, "b")) + _task(2, "", "", _value(1, "c")))
    )
    assert undefined.notes[-1] == (
        "3 custom values on 2 tasks name a field the file does not define and cannot be offered."
    )
    for name, document in _named_cases():
        product = parse_mspdi_text(document)
        names = {task.name for task in product.tasks} | {c.name for c in product.calendars}
        for note in _read(document).notes:
            assert note.endswith(".") and not [n for n in names if len(n) > 4 and n in note], name


# --- every tracked fixture ---------------------------------------------------------------------


def test_the_corpus_is_the_tracked_fixtures() -> None:
    """Seen red: the discovery narrowed to ``*.xml`` (the eleven ``.xml.gz`` goldens drop out and
    18 remain); and, while this module was written, a 4 KB sniff for the root that missed the
    fixture which opens with a long comment (28 found)."""
    assert len(CORPUS) >= 29, CORPUS
    assert sum(1 for name in CORPUS if name.endswith(".gz")) >= 11
    assert "mspdi/NEGFLOAT_SubDay_Probe.xml" in CORPUS
    assert "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz" in CORPUS


@pytest.mark.parametrize("relative", CORPUS)
def test_corpus_fixture_reads_as_the_product_reads_it(relative: str) -> None:
    """THE differential: population, names, dates, percent, the four flags, calendar, duration,
    primary baseline, every link, the anchored start, the calendars a task is scheduled on, and
    the custom fields — this reader against ``parse_mspdi`` on one tracked fixture.

    Seen red on the corpus itself: the lunch break dropped from the calendar (segments), the
    holidays dropped, link types 0 and 1 swapped, the lag rounding changed, ``Active`` defaulted
    to False, the custom label built without the alias."""
    product, mine = _pair(relative)
    compared, differs = _disagreements(product, mine)
    assert not differs, differs[:5]
    assert compared >= 9 + 15 * len(product.tasks) > 9


def test_corpus_measures_what_was_compared() -> None:
    """A floor under the differential, so it can never quietly compare nothing: 29 fixtures,
    10,140 tasks and 152,361 values on the day it was written (nine per file, fifteen per task).

    Seen red: ``_disagreements`` returning before the per-task loop (the count falls to 261)."""
    tasks = values = 0
    for relative in CORPUS:
        product, mine = _pair(relative)
        compared, differs = _disagreements(product, mine)
        assert not differs
        tasks += len(product.tasks)
        values += compared
    assert tasks >= 10_140 and values >= 152_361, (tasks, values)


def test_corpus_fields_are_only_those_a_task_carries_or_the_file_defines() -> None:
    """On every fixture: a standard or baseline field is offered exactly when a task carries it,
    every custom value a task carries is offered, and every field key is unique.

    Seen red: offering the whole catalogue; a carried custom field left out of ``fields``."""
    for relative in CORPUS:
        _product, mine = _pair(relative)
        keys = [f.key for f in mine.fields]
        carried = {key for task in mine.tasks for key, _ in task.values}
        assert len(keys) == len(set(keys)), relative
        assert {k for k in keys if not k.startswith("ext:")} == {
            k for k in carried if not k.startswith("ext:")
        }, relative
        assert {k for k in carried if k.startswith("ext:")} <= set(keys), relative
        for task in mine.tasks:
            assert len({key for key, _ in task.values}) == len(task.values), relative


# --- the modules stay standard-library and Python 3.10 ----------------------------------------

_BANNED = ("StrEnum", "Self", "tomllib", "ExceptionGroup", "fromisoformat", "pydantic", "UTC")


@pytest.mark.parametrize("path", MODULES, ids=[p.name for p in MODULES])
def test_the_module_is_standard_library_and_parses_as_python_3_10(path: Path) -> None:
    """Every import is the standard library or the sibling module; the source parses at the 3.10
    grammar; no 3.11-only name appears; and no built-in ``round`` (its ledger is not this
    module's to touch — the roundings here are exact ``Decimal`` ones).

    Seen red: ``from enum import StrEnum`` added; ``import pydantic`` added; a ``round(`` call."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, feature_version=(3, 10))
    modules: set[str] = set()
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            modules.add(node.module or "")
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.Name):
            names.add(node.id)
        elif isinstance(node, ast.Attribute):
            names.add(node.attr)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id != "round", f"{path.name}:{node.lineno} calls round()"
    outside = {
        name
        for name in modules
        if name.split(".")[0] not in sys.stdlib_module_names
        and name != "schedule_forensics.reports.schedule_read"
    }
    assert not outside, outside
    assert not names.intersection(_BANNED), names.intersection(_BANNED)
    assert not {name.split(".")[0] for name in modules}.intersection(_BANNED)


def test_the_modules_import_and_read_with_nothing_but_the_standard_library() -> None:
    """Under ``python -I -S`` — no site-packages at all — the two modules import, read a
    document and compute a slack table, and no module from outside the standard library is loaded.

    Seen red: a third-party import added to either module (the run fails to import)."""
    program = (
        "import sys\n"
        f"sys.path.insert(0, {str(Path(sr.__file__).parents[2])!r})\n"
        "from schedule_forensics.reports import schedule_read as sr, schedule_slack as ss\n"
        "s = sr.read_mspdi(sys.stdin.buffer.read(), 'x')\n"
        "t = ss.driving_slack(s, 2)\n"
        "loaded = sorted({m.split('.')[0] for m in sys.modules} - set(sys.stdlib_module_names)"
        " - {'schedule_forensics', '__main__'})\n"
        "print(t.minutes, ss.format_days(t.days(1)), loaded)\n"
    )
    document = _doc(
        _task(1, "2026-03-02T08:00:00", "2026-03-02T17:00:00")
        + _task(2, "2026-03-04T08:00:00", "2026-03-04T17:00:00", _link(1))
    )
    done = subprocess.run(
        [sys.executable, "-I", "-S", "-c", program],
        input=document.encode(),
        capture_output=True,
        check=False,
        timeout=120,
    )
    assert done.returncode == 0, done.stderr.decode()
    assert done.stdout.decode().strip() == "((1, 480), (2, 0)) 1.00 d []"


# --- where a task's recorded work stops (LODESTAR 2.5, the split-bars work; R-83, R-85) -------
#
# The rule itself is held to its oracles in ``test_schedule_splits.py`` (stage S0: MPXJ_W, MS
# Project's own screen, hand-written schedules). Held here, what that file does not hold: the
# WITHHELD channel (R-85); the calendar question the rule asks, against the PRODUCT's calendar;
# that reading the unassigned booking refuses nothing and leaves ``_refuse_unread_assignments`` as
# it was (R-83 L2); and the module's own sentences about the departure, each as behaviour.

#: sha256 of ``_refuse_unread_assignments``' CODE — its ``def`` line and every line after its
#: docstring — measured on the tree the split-bars work started from (e0a0c215, before stage S1
#: touched the module). R-83 L2: the refusals of an assignment do not move when the reader starts
#: reading the unassigned booking's blocks. Its DOCSTRING is corrected by the same ruling (it said
#: "none of it feeds a number here"), so the docstring is not under this pin: the code is.
_REFUSALS_OF_AN_ASSIGNMENT = "6a146113c34f66851006318a2e7a2f761d12620b05474b6c5d37fdc749cd882b"


def _code_without_docstring(source: str, name: str) -> str:
    """The source lines of the top-level function ``name``, its docstring's lines left out."""
    tree = ast.parse(source)
    (node,) = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    lines = source.splitlines()
    first = node.body[0]
    assert isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
    assert node.end_lineno is not None and first.end_lineno is not None
    kept = lines[node.lineno - 1 : first.lineno - 1] + lines[first.end_lineno : node.end_lineno]
    return "\n".join(kept)


def test_the_refusals_of_an_assignment_did_not_move_when_segments_came() -> None:
    """R-83 L2: reading the unassigned booking's work blocks, for segments, moves none of the
    refusals an assignment is held to — ``_refuse_unread_assignments`` is the same code, byte for
    byte, as before the split-bars work, and the G14 case that pins its skip of an assignment of no
    resource stands in :data:`_G14_READ_BY_BOTH`, unedited.

    Seen red: the skip of ``resource_uid < 0`` taken out (ATTACK-PA2's variant V, which refuses a
    file the product reads); one space added inside the body. A docstring-only edit stays green,
    by design (the ruling corrects that docstring)."""
    code = _code_without_docstring(
        Path(sr.__file__).read_text(encoding="utf-8"), "_refuse_unread_assignments"
    )
    assert hashlib.sha256(code.encode("utf-8")).hexdigest() == _REFUSALS_OF_AN_ASSIGNMENT
    assert "an assignment of no resource, whose work is not a span" in _G14_READ_BY_BOTH


def _worked_on(calendar: Any, after: dt.date, before: dt.date) -> bool:
    """The ORACLE of the rule's calendar question, from the product: a day strictly between
    ``after`` and ``before`` that the product's ``Calendar.is_worked`` calls worked, walked."""
    day = after + dt.timedelta(days=1)
    while day < before:
        if calendar.is_worked(day):
            return True
        day += dt.timedelta(days=1)
    return False


#: A calendar whose answer turns on every field the question reads: Monday to Friday; a holiday
#: Wednesday 2026-03-04 and a holiday week 2026-03-09 .. 03-13; a worked Saturday 2026-03-21; a
#: holiday Monday 2026-03-23 that an exception also works (worked wins, as the product reads it).
_ASKED = _calendar(
    "1",
    "<WeekDays>"
    + _week()
    + _dated("2026-03-04", "2026-03-04")
    + _dated("2026-03-09", "2026-03-13")
    + _dated("2026-03-21", "2026-03-21", working=True)
    + _dated("2026-03-23", "2026-03-23")
    + "</WeekDays>"
    + "<Exceptions>"
    + _exception("2026-03-23", "2026-03-23", working=True)
    + "</Exceptions>",
)


def test_a_working_day_between_two_dates_is_the_products_is_worked_counted() -> None:
    """The rule asks of the task's calendar "does a working day lie strictly between these two
    dates" (DESIGN-v2 §3). The reader answers by COUNTING (weekdays less holidays, plus the extra
    working days — bounded time however far apart two blocks lie); the oracle WALKS the days with
    the product's ``Calendar.is_worked`` on the same file. Every pair of dates within three weeks
    of each other over three months of a calendar built to turn on each field, and 4,000 random
    pairs on every calendar of every tracked fixture, both readings of each file.

    Seen red: the extra working days ignored; a holiday counted on a non-working weekday; the
    interval taken as closed at its end; the weekday of the first day taken from ``after``."""
    product = parse_mspdi_text(_doc(_task(1, _S, _F), calendars=_ASKED))
    mine = _read(_doc(_task(1, _S, _F), calendars=_ASKED))
    assert mine.calendar.working_days and mine.calendar.holidays  # the fields the case turns on
    origin = dt.date(2026, 2, 23)
    pairs = [
        (origin + dt.timedelta(days=a), origin + dt.timedelta(days=a + b))
        for a in range(90)
        for b in range(-1, 22)
    ]
    for after, before in pairs:
        want = _worked_on(product.calendar, after, before)
        assert sr._a_working_day_between(mine.calendar, after, before) == want, (after, before)
    rng = random.Random(20261210)
    asked = 0
    for relative in CORPUS:
        theirs, ours = _pair(relative)
        by_uid = {calendar.uid: calendar for calendar in (*theirs.calendars, theirs.calendar)}
        for calendar in (ours.calendar, *ours.calendars):
            oracle = by_uid[calendar.uid]
            centre = ours.project_start.date()
            for _ in range(150):
                after = centre + dt.timedelta(days=rng.randint(-800, 800))
                before = after + dt.timedelta(days=rng.randint(-2, 40))
                want = _worked_on(oracle, after, before)
                assert sr._a_working_day_between(calendar, after, before) == want, relative
                asked += 1
    assert asked >= 4000


def _holds_a_whole_working_day(calendar: Any, end: dt.datetime, after: dt.datetime) -> bool:
    """The ORACLE of a stop, from the PRODUCT's calendar, in R-83 L1's words as R-99 reads them:
    a day the product's ``Calendar.is_worked`` calls worked ALL of whose working time lies inside
    ``end`` .. ``after`` — its working window taken from the product's ``day_segments`` (the first
    minute of the first segment to the last of the last), or the whole calendar day where the
    product holds no segments. Walked day by day from ``end``'s date to ``after``'s, both
    included."""
    day = end.date()
    while day <= after.date():
        if calendar.is_worked(day):
            opened = dt.datetime.combine(day, dt.time())
            if calendar.day_segments:
                first = opened + dt.timedelta(minutes=calendar.day_segments[0][0])
                last = opened + dt.timedelta(minutes=max(e for _s, e in calendar.day_segments))
            else:
                first, last = opened, opened + dt.timedelta(days=1)
            if end <= first and last <= after:
                return True
        day += dt.timedelta(days=1)
    return False


def _withheld(schedule: sr.Schedule) -> dict[int, str]:
    return {task.uid: task.segments_withheld for task in schedule.tasks if task.segments_withheld}


#: The committed MSPDI conversion of the twin of the operator's file (``Large_Test_File.mpp``).
_TWIN_FIXTURE = "golden/ssi_uid152/Large_Test_File.mspdi.xml.gz"

#: The class names of the oracle table's ``W`` lines -> the reader's names; the reader names the
#: FIRST of :data:`schedule_read.SEGMENTS_WITHHELD` that applies.
_TABLE_CLASS = {"reversed": sr.SEGMENTS_REVERSED, "outside": sr.SEGMENTS_OUTSIDE}


def _named_first(classes: str) -> str:
    named = {_TABLE_CLASS[one] for one in classes.split(",")}
    return next(reason for reason in sr.SEGMENTS_WITHHELD if reason in named)


def test_the_twins_committed_xml_withholds_no_task() -> None:
    """The committed twin's conversion, read with no Java: the table withholds nothing there, so
    no task carries a withheld reason — and the split tasks' segments are the table's (the twin
    test of ``test_schedule_splits.py`` holds them to the minute)."""
    schedule = _pair(_TWIN_FIXTURE)[1]
    assert so.MPXJ_W[so.TWIN].withheld == {}
    assert _withheld(schedule) == {}
    assert sum(1 for task in schedule.tasks if task.segments) == 27


@splits.needs_java
@pytest.mark.parametrize("relative", sorted([*so.MPXJ_W, *so.NO_SPLIT]))
def test_a_task_is_withheld_exactly_where_the_table_withholds_it(relative: str) -> None:
    """R-85: on every committed ``.mpp`` the oracle table speaks for, through LODESTAR's real
    route, ``segments_withheld`` is non-empty for exactly the table's withheld Unique IDs — named
    by the first of the reader's reasons the table's classes hold — and empty for every other
    task; a withheld task carries no segments; a file the table finds no split in has no split
    and no withheld task.

    Seen red: a withheld task returned as unsplit (reason dropped); the reasons' order swapped;
    the "outside" test made inclusive of the minute's grace."""
    schedule = splits._through_the_bridge(relative)
    entry = so.MPXJ_W.get(relative)
    want = {} if entry is None else {uid: _named_first(why) for uid, why in entry.withheld.items()}
    assert _withheld(schedule) == want, relative
    for task in schedule.tasks:
        assert not (task.segments and task.segments_withheld), (relative, task.uid)
    if entry is None:
        assert not [task.uid for task in schedule.tasks if task.segments], relative


#: name -> (document, Unique ID -> the reason the reader must name; every other task names none)
_WITHHELD_CASES: dict[str, tuple[bytes, dict[int, str]]] = {
    **{
        name: (splits.CASES[name][0], {1: reason})
        for name, reason in (
            (
                "a reversed block withholds that task's segments, and only that task's",
                sr.SEGMENTS_REVERSED,
            ),
            (
                "a worked block outside the task's span withholds that task's segments",
                sr.SEGMENTS_OUTSIDE,
            ),
            (
                "an unreadable Value in an unassigned booking withholds the task and refuses "
                "no file",
                sr.SEGMENTS_UNREADABLE,
            ),
            # lead ruling R-121, T-B (SPL-FIX2): a Value the product's decimal context overflows on
            (
                "a Value with more digits than a span can mean withholds the task and refuses "
                "no file",
                sr.SEGMENTS_UNREADABLE,
            ),
        )
    },
    # the product's own G14 documents: it passes over a block it cannot date, so the file is read
    # — and the reader, which cannot place the block, withholds the task rather than guess
    "an undated block on an assigned booking": (
        _G14_READ_BY_BOTH["an undated block of remaining work that is not a span"].encode(),
        {1: sr.SEGMENTS_UNREADABLE},
    ),
    "a block whose start is no date at all": (
        _G14_READ_BY_BOTH["a block whose start is no date at all"].encode(),
        {1: sr.SEGMENTS_UNREADABLE},
    ),
    "a reversed block beside work outside the span: the reversed block is named": (
        _booked(
            _CREW,
            _assignment(
                1,
                -65535,
                _block(2, "PT8H0M0S", _S, _F),
                _block(1, "PT0H0M0S", _F, _S),
                _block(1, "PT8H0M0S", "2026-03-04T08:00:00", "2026-03-04T17:00:00"),
            ),
        ).encode(),
        {1: sr.SEGMENTS_REVERSED},
    ),
    "work a minute past the finish is inside the span; two minutes is outside": (
        _doc(
            _task(1, _S, _F) + _task(2, _S, _F),
            close=(
                "<Assignments>"
                + _assignment(1, -65535, _block(2, "PT8H1M0S", _S, "2026-03-02T17:01:00"))
                + _assignment(2, -65535, _block(2, "PT8H2M0S", _S, "2026-03-02T17:02:00"))
                + "</Assignments></Project>"
            ),
        ).encode(),
        {2: sr.SEGMENTS_OUTSIDE},
    ),
    "a block with no work outside the span withholds nothing": (
        _booked(
            _CREW,
            _assignment(
                1,
                -65535,
                _block(2, "PT8H0M0S", _S, _F),
                _block(1, "PT0H0M0S", "2026-03-09T08:00:00", "2026-03-09T17:00:00"),
            ),
        ).encode(),
        {},
    ),
    # lead ruling R-99 (iii): a pause whose verdict turns on a day whose hours are not read
    **{name: (data, want) for name, (data, want) in splits.HOURS_UNREAD.items()},
    # lead ruling R-111: a pause on a calendar the reader does not read faithfully
    **{name: (data, want) for name, (data, want) in splits.UNFAITHFUL.items()},
    # lead ruling R-114: a pause on a calendar of a shape not allowed, or in a file whose
    # calendars as a whole are not
    **{name: (data, want) for name, (data, want) in splits.NOT_ALLOWED.items()},
    **{name: (data, want) for name, (data, want) in splits.FILE_NOT_ALLOWED.items()},
    # lead ruling R-117: a pause where the calendars' check and their reading could part
    **{name: (data, want) for name, (data, want) in splits.READ_APART.items()},
    "a summary's and a milestone's blocks are not judged": (
        _doc(
            _task(1, _S, _F, "<Summary>1</Summary>") + _task(2, _S, _F, "<Milestone>1</Milestone>"),
            close=(
                "<Assignments>"
                + _assignment(1, -65535, _block(2, _MARK, _F, _S))
                + _assignment(2, -65535, _block(2, _MARK, _F, _S))
                + "</Assignments></Project>"
            ),
        ).encode(),
        {},
    ),
}


@pytest.mark.parametrize("name", list(_WITHHELD_CASES))
def test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused(name: str) -> None:
    """R-85, every hand-built withhold case: the reason the reader names is exactly the case's,
    on exactly the case's task; every other task names none; a withheld task's segments are
    ``()``; the file is read (L3: never the file refused); and the reader's notes COUNT the
    withheld tasks in a sentence that names none of them (LAW 1; R-86: naming a DRAWN task is the
    studio's, from this field).

    Seen red: a withheld task returned as unsplit; an unreadable block made a refusal of the
    file; the grace minute dropped; a summary judged; the note dropped, and the note given the
    task's Unique ID."""
    data, want = _WITHHELD_CASES[name]
    schedule = sr.read_mspdi(data, "synthetic.xml")
    assert _withheld(schedule) == want
    for task in schedule.tasks:
        if task.segments_withheld:
            assert task.segments == ()
    counted = [note for note in schedule.notes if "recorded work" in note]
    if not want:
        assert counted == []
        return
    tasks = "task has" if len(want) == 1 else "tasks have"
    # PIN MOVED (SPL-FIX1, lead ruling R-99 (iii)): the sentence names the fourth reason too —
    # it was "... or that lies outside the task's start and finish); where the work ...".
    # PIN MOVED again (SPL-FIX1, R-109): "beside a day" -> "over a day" — the withhold now
    # reaches a day strictly between a pause's ends, which no pause is "beside".
    # PIN MOVED a third time (SPL-FIX1, R-111): "over a day whose working hours are not read" ->
    # "on a calendar this program cannot read in full" — the withhold now reaches a pause on a
    # calendar not read FAITHFULLY (derived, not built, a mis-read recurrence), far from any day
    # whose hours are unread, where the old words were false.
    assert counted == [
        f"{len(want)} {tasks} recorded work this program cannot place (a block that cannot be "
        "read, that ends before it starts, or that lies outside the task's start and finish, or "
        "a pause in it on a calendar this program cannot read in full); "
        f"where the work on {'it' if len(want) == 1 else 'them'} stopped is not read."
    ]
    names = {task.name for task in schedule.tasks}
    assert not [n for n in names if n in counted[0]] and not re.search(r"\d{2,}", counted[0])


def test_the_product_still_skips_the_booking_the_segments_are_read_from() -> None:
    """The module's sentence "the product's importer reads none of this: it skips an assignment of
    no resource", as behaviour, on the committed twin: the operator's four split bars carry their
    ONLY booking on MS Project's unassigned placeholder, the product's reading of each holds no
    booking at all, and the reader's holds two or more segments for each."""
    product, mine = _pair(_TWIN_FIXTURE)
    root = ET.fromstring(_bytes(_TWIN_FIXTURE))
    ns = "{http://schemas.microsoft.com/project}"
    bookings: dict[int, list[int]] = {}
    for booking in root.iter(f"{ns}Assignment"):
        task_uid = int(booking.findtext(f"{ns}TaskUID") or "0")
        bookings.setdefault(task_uid, []).append(int(booking.findtext(f"{ns}ResourceUID") or "0"))
    theirs = {task.unique_id: task for task in product.tasks}
    ours = {task.uid: task for task in mine.tasks}
    for uid in (6997, 5541, 5540, 5543):
        assert bookings[uid] == [-65535], uid
        assert theirs[uid].resource_assignments == (), uid
        assert len(ours[uid].segments) >= 2, uid


def test_every_tracked_schedule_reads_with_no_new_refusal_and_well_formed_segments() -> None:
    """Every MSPDI in the tree (the suite's own enumerator, 43 files at the time of writing) is
    read — reading the work blocks of every booking, the unassigned one included, refuses NO
    file — and every task's segments keep the shape the module states: none on a summary or a
    milestone; else ``()`` or two or more ``(start, end)`` in order, each inside the task's
    start and finish (a minute's grace), never overlapping; a withheld task carries ``()`` and one
    of the closed reasons. On the fixtures the product also reads, every gap between two
    segments holds a WHOLE working day of the task's calendar as the PRODUCT reads it
    (:func:`_holds_a_whole_working_day`; PIN MOVED by SPL-FIX1 for lead ruling R-99: until then
    it asked for a working day strictly between the gap's two DATES, which a stop of one whole
    working day at a gap's end — Hard_File UID 187, the 08:00 to 17:00 of a Wednesday — does not
    have, and it still holds of every gap that has one).

    Seen red: a reversed block made a refusal of the file (Hard_File's fixtures hold one); the
    rule run without a calendar (a gap with no working day appears)."""
    read = 0
    for name, data in _tracked_schedules().items():
        schedule = sr.read_mspdi(data, name)
        read += 1
        relative = name.removeprefix("tests/fixtures/")
        product = _pair(relative)[0] if relative in CORPUS else None
        by_uid = {c.uid: c for c in (*product.calendars, product.calendar)} if product else {}
        built = {calendar.uid for calendar in schedule.calendars}
        for task in schedule.tasks:
            assert task.segments_withheld in ("", *sr.SEGMENTS_WITHHELD), (name, task.uid)
            if task.summary or task.milestone or task.segments_withheld:
                assert task.segments == (), (name, task.uid)
            if not task.segments:
                continue
            assert len(task.segments) >= 2 and task.start and task.finish, (name, task.uid)
            grace = dt.timedelta(minutes=1)
            assert task.start - grace <= task.segments[0][0], (name, task.uid)
            assert task.segments[-1][1] <= task.finish + grace, (name, task.uid)
            for (start, end), (after, _) in zip(task.segments, task.segments[1:], strict=False):
                assert start <= end < after, (name, task.uid)
                if product is not None:
                    # the calendar the reader judged the task on: its own where built
                    own = task.calendar_uid in built and task.calendar_uid is not None
                    uid = task.calendar_uid if own else schedule.calendar.uid
                    oracle = by_uid.get(uid, product.calendar)
                    assert _holds_a_whole_working_day(oracle, end, after), (name, task.uid)
    assert read >= 43
