"""Driving slack to a target task, from the dates the file stores — standard library only.

**What.** For a chosen target Unique ID, how many working minutes each task that can drive it
could slip before the target moves: the target is at 0, and every task with a logic path to it
gets the least, over its successor links on that path, of the link's free time less its lag plus
the successor's own slack. LODESTAR shows it beside the tasks it draws, and the change between
two versions of a schedule.

**Why a second implementation.** The number is the product's
:func:`schedule_forensics.engine.driving_slack.compute_driving_slack` — matched to the SSI add-in's
exports — but the engine needs pydantic, Python 3.11 and the whole CPM solver, and LODESTAR runs on
Python 3.10 with the standard library alone. This module repeats the engine's default path
(predecessors, default options) rule for rule, and ``tests/reports/test_schedule_slack.py`` holds
the two together over every tracked fixture: the same tasks in the trace, the same minutes.

**The rules repeated** (``engine/driving_slack.py`` unless another file is named):

* the network is the active tasks that are not summaries; a link with either end outside it is
  not followed, so a link through a summary leads nowhere (``engine/path_trace.py:17-50``);
* each end of a link is the task's STORED start or finish (``:319-322``), measured in working
  minutes from the project start on the calendar of the link's SUCCESSOR — both ends on that one
  calendar (``:365-382``); a task that names a calendar the file does not define is measured on
  the project calendar (``:297-299``);
* on a calendar with intraday blocks a stored instant is rounded to the nearest minute, whole
  days count the calendar's extra working days, and the day's minutes are those worked through
  its blocks (``:61-71``); on a calendar with one block, or for an instant before the project
  start, the engine's contiguous ruler applies — the day's minutes are counted from the project
  start's time of day, seconds are dropped, and extra working days are not counted
  (``engine/cpm.py:492-532``). That asymmetry is the engine's; it is repeated, not corrected;
* free time by link type: FS successor start less predecessor finish, SS start less start, FF
  finish less finish, SF successor finish less predecessor start; the lag is subtracted as the
  minutes the reader gives, never re-measured (``:367-383``);
* days are minutes over the PROJECT calendar's day, to two decimals, half up
  (``model/units.py:66-86``).

**What is refused, by name** — :class:`SlackUnavailable`, whose ``reason`` is a sentence for the
page. A target that is not a task, is a summary, or is inactive (the engine raises there too). A
task of the trace with no stored start or finish: the engine would solve the whole network for
it, and this module carries no solver. A link of the trace whose lag is in a percent, an elapsed
or an unrecognised format: the product's reading of those is an open question, so the engine is
no oracle for them. Logic that loops within the trace (the engine raises).

**A task without dates that is NOT on the trace.** The engine reads only the trace's own dates,
so such a task changes no number — but it does make the engine solve the whole network before it
measures anything (``:137-150``), and where that solve fails (a loop anywhere, also one that only
appears once logic on a summary is carried down to its tasks: ``engine/summary_logic.py``) the
engine has no answer for ANY target. This module carries neither the solver nor that lowering, so
it answers there only where the solve cannot fail for either reason — no link of the file is on a
summary and nothing loops — and otherwise refuses, naming the undated tasks. That refuses some
files the engine does answer (logic on a summary that lowers cleanly). The same holds for a date
in the last half minute of the year 9999, where the engine's own arithmetic overflows: refused
wherever a scheduled task carries one. The seeded differential in the test module holds the rule
that matters: this module never answers where the engine does not.
"""

from __future__ import annotations

import datetime as dt
from bisect import bisect_left
from collections.abc import Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from schedule_forensics.reports.schedule_read import (
    SchedCalendar,
    SchedLink,
    SchedTask,
    Schedule,
)

_NAMED = 10  # the most Unique IDs one sentence spells out
#: The engine adds 30 seconds to a stored instant before it rounds it to the minute
#: (``driving_slack.py:64``); past this instant that addition has no date to land on.
_LAST_MEASURED = dt.datetime.max - dt.timedelta(seconds=30)


class SlackUnavailable(ValueError):
    """Driving slack cannot be shown. ``reason`` is a full sentence for the page; ``kind`` is
    the class (``unknown`` / ``summary`` / ``inactive`` / ``date`` / ``undated`` / ``lag`` /
    ``cycle`` / ``unsolved``) and ``uids`` every Unique ID the refusal is about."""

    def __init__(self, reason: str, kind: str = "", uids: tuple[int, ...] = ()) -> None:
        super().__init__(reason)
        self.reason = reason
        self.kind = kind
        self.uids = uids


#: The kinds of note a table carries (:attr:`SlackTable.note_kinds`), in the order it gives them:
#: tasks of the path that name a calendar the file does not define, and logic links into the path
#: from a summary task.
NOTE_KINDS = ("calendar", "summary")


def note_sentence(kind: str, count: int) -> str:
    """The sentence a ``(kind, count)`` note is shown as — the ONE function that writes it, for
    a table's :attr:`SlackTable.notes` and for a record's pairs alike, so a note restored from
    its pair reads as the page first said it. A kind that is none of :data:`NOTE_KINDS`, or a
    count below one, is refused: there is no true sentence for it."""
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("A driving-slack note counts at least one task or link.")
    if kind == "calendar":
        return (
            f"{count} {'task' if count == 1 else 'tasks'} on this path "
            f"{'names' if count == 1 else 'name'} a calendar the file does not define; "
            "the project calendar is used for them."
        )
    if kind == "summary":
        return (
            f"{count} logic {'link' if count == 1 else 'links'} into this path "
            f"{'comes' if count == 1 else 'come'} from a summary task and "
            f"{'is' if count == 1 else 'are'} not followed."
        )
    raise ValueError("A driving-slack note is of the kind calendar or summary.")


@dataclass(frozen=True)
class SlackTable:
    """Driving slack, in working minutes, of every task of the trace to ``target_uid`` (the
    target itself at 0), in Unique ID order. ``per_day`` is the project calendar's day.
    ``note_kinds`` holds the ``(kind, count)`` pairs (:data:`NOTE_KINDS`) the sentences of
    ``notes`` are written from, one sentence per pair (:func:`note_sentence`)."""

    target_uid: int
    minutes: tuple[tuple[int, int], ...]
    per_day: int
    notes: tuple[str, ...]
    note_kinds: tuple[tuple[str, int], ...] = ()

    def of(self, uid: int) -> int | None:
        """The task's driving slack in working minutes; ``None`` when it is not on the trace."""
        at = bisect_left(self.minutes, uid, key=lambda pair: pair[0])
        if at < len(self.minutes) and self.minutes[at][0] == uid:
            return self.minutes[at][1]
        return None

    def days(self, uid: int) -> Decimal | None:
        """:meth:`of` in days of ``per_day`` minutes — two decimals, half up."""
        minutes = self.of(uid)
        if minutes is None:
            return None
        return (Decimal(minutes) / Decimal(self.per_day)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )


def format_days(value: Decimal) -> str:
    """The one way a slack is written: two decimals and an ASCII minus (``12.00 d``,
    ``-3.50 d``); a value that rounds to zero is ``0.00 d``, never ``-0.00 d``."""
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{abs(rounded) if rounded == 0 else rounded:.2f} d"


#: The minus sign a CHANGE of slack is written with (U+2212), never the ASCII hyphen.
MINUS = "\u2212"


def format_signed_days(value: Decimal) -> str:
    """A CHANGE of slack as the slide and the tables show it: two decimals, half up, and always
    a sign — ``+3.00 d``, or :data:`MINUS` (U+2212, never the ASCII hyphen) before ``3.50 d``
    — and ``+0.00 d`` when it rounds to zero, never a minus zero (CONTRACT G34, G40).
    :func:`format_days` writes a VALUE and stays as it is."""
    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    sign = MINUS if rounded < 0 else "+"
    return f"{sign}{abs(rounded):.2f} d"


def format_value_days(value: Decimal) -> str:
    """A slack VALUE as the slide's driving-slack run writes it: :func:`format_days` with
    :data:`MINUS` (U+2212) for a negative value, as the drawer writes one — :func:`format_days`
    itself stays ASCII."""
    return format_days(value).replace("-", MINUS)


def delta_days(current: Decimal | None, prior: Decimal | None) -> Decimal | None:
    """``current - prior``; ``None`` when either is not available — never a zero."""
    return None if current is None or prior is None else current - prior


class _Ruler:
    """Working minutes from one project start on one calendar, with a memo of the instants
    already measured. The holidays and the extra working days are COUNTED from the calendar's
    own tuples and looked up in sets, as ``engine.cpm._Ruler`` does."""

    def __init__(self, calendar: SchedCalendar, start: dt.datetime) -> None:
        self.start = start
        self.per_day = calendar.minutes_per_day
        self.weekdays = frozenset(calendar.work_weekdays)
        self.holiday_days = calendar.holidays
        self.holidays = frozenset(calendar.holidays)
        self.extra_days_listed = calendar.working_days
        self.extra = frozenset(calendar.working_days)
        self.segments = calendar.day_segments
        self.offsets: dict[dt.datetime, int] = {}

    def is_working_day(self, day: dt.date) -> bool:
        return day.weekday() in self.weekdays and day not in self.holidays

    def working_days(self, first: dt.date, end: dt.date) -> int:
        """Working weekdays in ``[first, end)`` less the holidays among them."""
        total = (end - first).days
        if total <= 0:
            return 0
        weeks, rest = divmod(total, 7)
        weekday = first.weekday()
        count = weeks * len(self.weekdays)
        count += sum(1 for step in range(rest) if (weekday + step) % 7 in self.weekdays)
        return count - sum(
            1 for day in self.holiday_days if first <= day < end and day.weekday() in self.weekdays
        )

    def extra_days(self, first: dt.date, end: dt.date) -> int:
        """Extra working days in ``[first, end)`` that :meth:`working_days` does not count."""
        return sum(
            1
            for day in self.extra_days_listed
            if first <= day < end and (day.weekday() not in self.weekdays or day in self.holidays)
        )

    def worked_before(self, minute_of_day: int) -> int:
        """Minutes of the day's blocks worked before ``minute_of_day``."""
        worked = 0
        for start, end in self.segments:
            if minute_of_day >= end:
                worked += end - start
            elif minute_of_day > start:
                worked += minute_of_day - start
        return worked

    def _contiguous(self, target: dt.datetime) -> int:
        """``engine.cpm.datetime_to_offset``: the day's minutes counted from the project start's
        time of day, seconds dropped, no extra working days."""
        start = self.start
        start_minute = start.hour * 60 + start.minute
        target_minute = target.hour * 60 + target.minute
        day = target.date()
        if not self.is_working_day(day):
            intraday = 0
        elif self.segments:
            worked = self.worked_before(target_minute) - self.worked_before(start_minute)
            intraday = min(max(worked, 0), self.per_day)
        else:
            intraday = min(max(target_minute - start_minute, 0), self.per_day)
        if day >= start.date():
            return self.working_days(start.date(), day) * self.per_day + intraday
        return -self.working_days(day, start.date()) * self.per_day + intraday

    def offset(self, target: dt.datetime) -> int:
        """Working minutes from the project start to a stored instant
        (``driving_slack._stored_offset``)."""
        known = self.offsets.get(target)
        if known is not None:
            return known
        start = self.start
        if not self.segments or target < start:
            minutes = self._contiguous(target)
        else:
            # a source writes a day's end one second short (16:59:59 for 17:00)
            rounded = (target + dt.timedelta(seconds=30)).replace(second=0, microsecond=0)
            day = rounded.date()
            whole = self.working_days(start.date(), day) + self.extra_days(start.date(), day)
            minutes = whole * self.per_day
            if day in self.extra or self.is_working_day(day):
                minutes += self.worked_before(rounded.hour * 60 + rounded.minute)
        self.offsets[target] = minutes
        return minutes


class Rulers:
    """The ruler each task's working time is measured on — its own calendar's where the file
    defines that calendar, else the project calendar's (``engine/driving_slack.py:297-299``) — one
    :class:`_Ruler` per calendar, all from the one project start."""

    def __init__(self, schedule: Schedule) -> None:
        self.start = schedule.project_start
        self.by_uid = {calendar.uid: calendar for calendar in schedule.calendars}
        self.project = _Ruler(schedule.calendar, schedule.project_start)
        self.rulers: dict[int, _Ruler] = {}

    def of(self, task: SchedTask) -> _Ruler:
        calendar_uid = task.calendar_uid
        calendar = None if calendar_uid is None else self.by_uid.get(calendar_uid)
        if calendar is None:
            return self.project
        ruler = self.rulers.get(calendar.uid)
        if ruler is None:
            ruler = self.rulers[calendar.uid] = _Ruler(calendar, self.start)
        return ruler


def link_free(
    link: SchedLink, ruler: _Ruler, dated: Mapping[int, tuple[dt.datetime, dt.datetime]]
) -> int:
    """A link's FREE TIME in working minutes less its lag — the ONE per-link arithmetic of
    driving slack, which adds the successor's own slack to it (:func:`driving_slack`), and of a
    task's driving predecessors (:mod:`.schedule_push`), which add nothing. ``ruler`` is the
    calendar of the link's SUCCESSOR, both ends measured on it (``:365-382``); ``dated`` each
    task's stored ``(start, finish)``. By link type: FS successor start less predecessor finish,
    SS start less start, FF finish less finish, SF successor finish less predecessor start; the
    lag subtracted as the minutes the reader gives (``:367-383``)."""
    succ_at = dated[link.succ][1 if link.kind in {"FF", "SF"} else 0]
    pred_at = dated[link.pred][1 if link.kind in {"FS", "FF"} else 0]
    free = ruler.offset(succ_at) - ruler.offset(pred_at)
    return free - link.lag_minutes


def _spelled(uids: list[int]) -> str:
    shown = ", ".join(str(uid) for uid in uids[:_NAMED])
    more = len(uids) - _NAMED
    return f"Unique ID {shown}" + (f" and {more} more" if more > 0 else "")


def _in_order(
    nodes: set[int], links: tuple[SchedLink, ...]
) -> tuple[list[int], dict[int, list[SchedLink]]]:
    """``nodes`` with every predecessor before its successors, and the links that join two of
    them, by predecessor. The order is shorter than ``nodes`` exactly when the logic loops."""
    successors: dict[int, list[SchedLink]] = {uid: [] for uid in nodes}
    waiting = dict.fromkeys(nodes, 0)
    for link in links:
        if link.pred in waiting and link.succ in waiting:
            successors[link.pred].append(link)
            waiting[link.succ] += 1
    order: list[int] = []
    ready = sorted(uid for uid in nodes if waiting[uid] == 0)
    while ready:
        uid = ready.pop()
        order.append(uid)
        for link in successors[uid]:
            waiting[link.succ] -= 1
            if waiting[link.succ] == 0:
                ready.append(link.succ)
    return order, successors


def _looping(
    nodes: set[int], order: list[int], successors: dict[int, list[SchedLink]]
) -> list[int]:
    """The tasks that loop: what no order reaches, less what only FOLLOWS a loop."""
    left = nodes.difference(order)
    followers = [uid for uid in left if not any(k.succ in left for k in successors[uid])]
    while followers:
        left.difference_update(followers)
        followers = [uid for uid in left if not any(k.succ in left for k in successors[uid])]
    return sorted(left)


def driving_slack(schedule: Schedule, target_uid: int) -> SlackTable:
    """Driving slack of every task that can drive ``target_uid``, equal to the product engine's
    on the same file — or :class:`SlackUnavailable`, saying why."""
    tasks = {task.uid: task for task in schedule.tasks}
    target = tasks.get(target_uid)
    if target is None:
        raise SlackUnavailable(
            f"Unique ID {target_uid} is not a task of this schedule.", "unknown", (target_uid,)
        )
    if target.summary:
        raise SlackUnavailable(
            f"Unique ID {target_uid} is a summary task; driving slack is measured to a task or "
            "a milestone, not to a summary.",
            "summary",
            (target_uid,),
        )
    if not target.active:
        raise SlackUnavailable(
            f"Unique ID {target_uid} is an inactive task; it is not part of the schedule's logic.",
            "inactive",
            (target_uid,),
        )

    scheduled = {uid for uid, task in tasks.items() if task.active and not task.summary}
    beyond = sorted(
        uid
        for uid in scheduled
        if any(
            when is not None and when > _LAST_MEASURED
            for when in (tasks[uid].start, tasks[uid].finish)
        )
    )
    if beyond:  # the engine measures EVERY scheduled task's dates first (``:137-144``)
        raise SlackUnavailable(
            f"Driving slack to Unique ID {target_uid} cannot be shown: {_spelled(beyond)} "
            f"{'carries' if len(beyond) == 1 else 'carry'} a date in the last half minute of the "
            "year 9999, past which working time cannot be counted.",
            "date",
            tuple(beyond),
        )
    incoming: dict[int, list[int]] = {uid: [] for uid in scheduled}
    for link in schedule.links:
        if link.pred in scheduled and link.succ in scheduled:
            incoming[link.succ].append(link.pred)
    trace = {target_uid}
    stack = [target_uid]
    while stack:
        for pred in incoming[stack.pop()]:
            if pred not in trace:
                trace.add(pred)
                stack.append(pred)

    dated: dict[int, tuple[dt.datetime, dt.datetime]] = {}
    undated: list[int] = []
    for uid in sorted(trace):
        start, finish = tasks[uid].start, tasks[uid].finish
        if start is None or finish is None:
            undated.append(uid)
        else:
            dated[uid] = (start, finish)
    if undated:
        raise SlackUnavailable(
            f"Driving slack to Unique ID {target_uid} cannot be shown: "
            f"{_spelled(undated)} on its path "
            f"{'carries' if len(undated) == 1 else 'carry'} no stored start or finish, and this "
            "program does not calculate a date the file leaves out.",
            "undated",
            tuple(undated),
        )

    inexact = [
        (link.pred, link.succ)
        for link in schedule.links
        if not link.exact and link.pred in trace and link.succ in trace
    ]
    if inexact:
        pairs = ", ".join(f"{pred} to {succ}" for pred, succ in inexact[:_NAMED])
        more = len(inexact) - _NAMED
        raise SlackUnavailable(
            f"Driving slack to Unique ID {target_uid} cannot be shown: the lag on the link from "
            f"Unique ID {pairs}{f' and {more} more' if more > 0 else ''} is in a percent, an "
            "elapsed or an unrecognised format, which this program does not convert to working "
            "time.",
            "lag",
            tuple(dict.fromkeys(uid for pair in inexact for uid in pair)),
        )

    order, successors = _in_order(trace, schedule.links)
    if len(order) != len(trace):
        looped = _looping(trace, order, successors)
        raise SlackUnavailable(
            f"Driving slack to Unique ID {target_uid} cannot be shown: the logic on its path "
            f"loops back on itself ({_spelled(looped)}).",
            "cycle",
            tuple(looped),
        )

    summaries = {uid for uid, task in tasks.items() if task.summary}
    # the undated tasks left in the network are none of the trace's: that was refused above
    elsewhere = sorted(
        uid for uid in scheduled if tasks[uid].start is None or tasks[uid].finish is None
    )
    if elsewhere:
        # ONE undated task anywhere makes the engine solve the whole network before it measures
        # a path (driving_slack.py:137-150), and where that solve fails it has no answer for any
        # target. For a file read from MSPDI the solver refuses a loop and an explosion of
        # summary logic (engine/cpm.py:2041-2042, 2306-2309), and logic is carried down from a
        # summary only where a link is on one (engine/summary_logic.py:104-109): with no such
        # link and no loop neither can happen. Anywhere else, refuse.
        on_summaries = sum(
            1 for link in schedule.links if link.pred in summaries or link.succ in summaries
        )
        whole_order, whole_successors = _in_order(scheduled, schedule.links)
        looped = _looping(scheduled, whole_order, whole_successors)
        if looped or on_summaries:
            if looped:
                why = (
                    "the dates the file leaves out cannot be calculated because the schedule's "
                    f"logic loops back on itself ({_spelled(looped)})"
                )
            else:
                why = (
                    "this program cannot tell whether the dates the file leaves out can be "
                    f"calculated while logic sits on summary tasks ({on_summaries} "
                    f"{'link' if on_summaries == 1 else 'links'})"
                )
            raise SlackUnavailable(
                f"Driving slack to Unique ID {target_uid} cannot be shown: {_spelled(elsewhere)}, "
                f"which {'is' if len(elsewhere) == 1 else 'are'} not on its path, "
                f"{'carries' if len(elsewhere) == 1 else 'carry'} no stored start or finish, "
                f"and {why}.",
                "unsolved",
                tuple(elsewhere) + tuple(looped),
            )

    by_uid = {calendar.uid: calendar for calendar in schedule.calendars}
    rulers = Rulers(schedule)
    slack: dict[int, int] = {}

    def via(link: SchedLink) -> int:
        """The link's free time (:func:`link_free`) plus what the successor itself can slip."""
        return link_free(link, rulers.of(tasks[link.succ]), dated) + slack[link.succ]

    for uid in reversed(order):
        # every task of the trace but the target has a link on it: that is how it got there
        slack[uid] = 0 if uid == target_uid else min(via(link) for link in successors[uid])

    kinds: list[tuple[str, int]] = []
    unresolved = sum(
        1
        for uid in trace
        if tasks[uid].calendar_uid is not None and tasks[uid].calendar_uid not in by_uid
    )
    if unresolved:
        kinds.append(("calendar", unresolved))
    through = sum(1 for link in schedule.links if link.succ in trace and link.pred in summaries)
    if through:
        kinds.append(("summary", through))
    return SlackTable(
        target_uid=target_uid,
        minutes=tuple(sorted(slack.items())),
        per_day=schedule.calendar.minutes_per_day,
        notes=tuple(note_sentence(kind, count) for kind, count in kinds),
        note_kinds=tuple(kinds),
    )
