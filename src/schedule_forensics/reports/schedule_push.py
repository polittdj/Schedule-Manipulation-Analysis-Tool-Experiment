"""Which predecessors PUSHED a slipped task — from the two schedules' own logic, never a guess.

**What** (LODESTAR 2.7, item 2; the operator's request of 2026-12-18: "For any task or milestone
that slips I would like to know the UID of the driving predecessor that caused the slip ... do logic
traces and determine which predecessors were the correct one or ones that pushed the task to the
right. Don't assume."). For each task a Compare reads as SLIPPED (its finish later in CURRENT
than in PRIOR), the Unique IDs of the IMMEDIATE predecessors that are DRIVING it now AND MOVED
since PRIOR (the operator's rulings of 2026-12-20) — or, where none qualifies, a named reason
(:data:`REASONS`), never a guess. Unique IDs only: a predecessor that is not drawn has its name
nowhere (LAW 1, G49).

**The rule**, exactly:

* the predecessors are X's own links in CURRENT whose predecessor is in the network driving slack
  traces — an active task that is not a summary, with a stored start and finish
  (:func:`~.schedule_slack.driving_slack`'s rules) — and X itself in that network;
* each link's RELATIONSHIP SLACK is :func:`~.schedule_slack.link_free` — its free time on X's
  calendar between the ends its type names, less its lag — the per-link arithmetic of driving
  slack WITHOUT X's own slack added — less X's own LEVELING DELAY, in the delay's own format
  (verify F1, lead A189's ruling of 2026-12-20: MS Project places a leveled task at its
  logic's date plus the delay): an ELAPSED delay (formats 4, 6, 8, 10, 12 and their estimated
  twins 36-44) is added, as clock time, to the predecessor's controlling end before that end is
  measured; a WORKING delay (3, 5, 7, 9, 11; 35-43) is subtracted as the working minutes it
  stores (tenths of a minute, rounded half up). A delay in a percent or an unrecognised format
  is not counted (no tracked file stores one: every delay is format 7 or 8);
* DRIVING: the links at the minimum, when that minimum is under one working day of the PROJECT
  calendar's day (the engine's ``on_driving_path`` axis: whole days, floored, at most 0 —
  ``engine/driving_slack.py:396``); every link at the minimum is driving (ties are common);
* PUSHED: a driving link whose predecessor's CONTROLLING end — its finish for FS and FF, its start
  for SS and SF — is stored LATER in CURRENT than in PRIOR; a driving link that PRIOR does not
  hold (the same two tasks and type), or whose predecessor PRIOR does not hold, is listed too,
  marked ``(logic added)`` — new logic that drives X is a push the file states. Unless X's
  leveling delay GREW since PRIOR (none in PRIOR counts as 0; the stored tenths compared): then
  the delay is named (``leveling``) and no predecessor is (F1);
* a task with an Actual Start in BOTH files was already STARTED at PRIOR: its start is history,
  so its FS and SS links are never a push; its driving links are looked for among its FF and SF
  links alone. A task that started BETWEEN the two files is judged on all its links: its start
  was still a forecast in PRIOR, so a predecessor that finished later can have pushed it (the
  lead's ruling of 2026-12-20, A188 — the literal "Actual Start in CURRENT" read every such task
  as its own slip). A task whose Actual Start PRIOR holds and CURRENT does not is not started now,
  and is judged on all its links too.

**The reasons**, in the order they are decided (:data:`REASONS`; the first that applies is
given). Two REFUSALS come before any link is judged, for there is nothing true to judge:

1. ``summary-task`` — X is a summary: its dates are its subtasks' (driving slack refuses a summary
   target the same way);
2. ``lag`` — one of the links to be judged has a lag in a percent, an elapsed or an unrecognised
   format (:attr:`~.schedule_read.SchedLink.exact` false), which driving slack refuses to convert:
   no minimum can be stated;
3. ``window`` — on X's calendar, when it has ONE working block (a 24-hour calendar, say), an end
   one of the links to be judged is measured at falls between midnight and the project start's
   time of day: the ruler counts each day from that time (``schedule_slack._Ruler._contiguous``,
   the engine's own ruler, not changed here: verify F2, lead A189's ruling), so it cannot measure
   such an end — no minimum can be stated. Decided again, once no link has qualified and X is
   active, for a start constraint whose date or X's start falls there where rule 5 would measure
   the working time between them (re-verify N9, lead A189's round-3 ruling): refused, never
   measured — its sentence names the constraint, and no link;
4. ``inactive`` — X is inactive: it is not in the schedule's logic, so no link into it is judged
   (verify F4; decided once no link has qualified, which for an inactive X is always, since none
   is judged — so after the two refusals above, which judge no link of an inactive X either).

Then, if a link qualifies, its Unique ID is given and no reason. Else the facts the FILE states
about X itself come first, then what cannot be traced, then what the traced logic shows:

5. ``constraint`` — X carries a Start No Earlier Than or Must Start On constraint whose date is
   X's stored start, or before it with NO working time on X's calendar between the two (re-verify
   N1, lead A189's ruling: an SNET at the status date's 17:00 holds a start at the next working
   minute, never one weeks later; N8, the round-3 ruling: on ANY date, not only the status
   date's day, its sentence saying which; signed: a start before the date is never held), or a
   Finish No Earlier Than or Must Finish On whose date is X's stored finish (verify F4) — and the
   end it holds moved later since PRIOR, or PRIOR does not carry that constraint with that date
   (verify F3: a constraint that held the same end at the same date in both files is not why X
   slipped);
6. ``leveling`` — X carries a leveling delay (:attr:`~.schedule_read.SchedTask.leveling_delay`)
   and no moved driving link pushed it, or its delay grew since PRIOR (F1);
7. ``summary`` — logic links into X come from a summary task, which no trace follows (driving
   slack's own "summary" note): a push through one cannot be seen, so none is claimed;
8. ``sequence`` — OUT OF SEQUENCE: the minimum is below zero (X sits earlier than a predecessor's
   logic allows) and no driving link moved;
9. ``own`` — X's own duration or progress: driving links exist and none moved, or X was started
   at PRIOR and no FF / SF link pushed it;
10. ``none`` — no predecessor: no link into X comes from the traced network (or from a summary);
    (after ``none``) also ``own``: X started between the files and no link into it drives it;
    or (verify F3) no link into it drives it and a constraint holds it, the same in both files,
    at an end that did not move later — its sentence names the constraint;
11. ``undriven`` — not driven: X is not started, its nearest predecessor leaves it at least one
    working day, and the file records no constraint or leveling delay that holds it there.

Standard library only (LODESTAR carries it); no I/O. Linear in the links: one pass indexes each
schedule, and a slipped task costs its own links (never a driving-slack trace per slip).
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterable
from dataclasses import dataclass

from schedule_forensics.reports.schedule_read import (
    SchedLink,
    SchedTask,
    Schedule,
    _parse_datetime,
    value,
)
from schedule_forensics.reports.schedule_slack import _LAST_MEASURED, Rulers, _Ruler, link_free

#: Every reason a slipped task can be given instead of a Unique ID, in the order they are decided.
REASONS = (
    "summary-task",
    "lag",
    "window",
    "inactive",
    "constraint",
    "leveling",
    "summary",
    "sequence",
    "own",
    "none",
    "undriven",
)
#: The constraint codes that hold a task's START at a date: Must Start On (2), Start No Earlier
#: Than (4) — ``schedule_read._CONSTRAINT_NAMES``.
_START_CONSTRAINTS = {"2": "Must Start On", "4": "Start No Earlier Than"}
#: ...and its FINISH (verify F4): Must Finish On (3), Finish No Earlier Than (6).
_FINISH_CONSTRAINTS = {"3": "Must Finish On", "6": "Finish No Earlier Than"}
#: ``LevelingDelayFormat`` codes of an ELAPSED delay (clock time) and of a WORKING one (working
#: time), estimated twins included (MSPDI's duration formats).
_ELAPSED_FORMATS = frozenset({4, 6, 8, 10, 12, 36, 38, 40, 42, 44})
_WORKING_FORMATS = frozenset({3, 5, 7, 9, 11, 35, 37, 39, 41, 43})
#: A link type's controlling end on its PREDECESSOR: the finish for FS and FF, the start for SS
#: and SF (``schedule_slack.link_free``'s ``pred_at``).
_FROM_FINISH = frozenset({"FS", "FF"})
#: The link types that may push a STARTED task: the ones that bear on its finish.
_ON_FINISH = frozenset({"FF", "SF"})
#: ``Push.detail`` of an ``own`` task that started between the two files and nothing drives.
_STARTED_SINCE = "started since"
#: The marker beside a pushing predecessor whose link PRIOR does not hold.
ADDED = "logic added"
_NAMED = 10  # the most Unique IDs one sentence spells out (``schedule_slack._NAMED``)
#: Why a comparison of two SCHEDULES cannot be traced: it does not hold them (restored from its
#: record, rebuilt from a deck, or let go by the memory bound) — one sentence, every such row.
NOT_HELD = (
    "The two schedules' files are needed again to trace what pushed it: this comparison does "
    "not hold them (it was restored, rebuilt or let go)."
)
#: Why a comparison with an Excel list (or a slide's or PDF's list) on either side has no
#: driving predecessors: a list carries no logic.
NOT_SCHEDULES = (
    "The predecessors that pushed each slipped task need two schedules (.mpp or MS Project XML) "
    "loaded: a list carries no logic."
)


@dataclass(frozen=True)
class Push:
    """What pushed one slipped task: the Unique IDs of the predecessors that did (ascending), with
    those whose link PRIOR does not hold also in ``added`` — or, with none, ``reason`` (one of
    :data:`REASONS`) and the Unique IDs its sentence names (``named``: the driving predecessors
    that did not move; the summaries logic comes from) and ``count`` (links of a kind)."""

    uid: int
    pushed: tuple[int, ...] = ()
    added: tuple[int, ...] = ()
    reason: str = ""
    named: tuple[int, ...] = ()
    count: int = 0
    detail: str = ""

    @property
    def text(self) -> str:
        """The "Pushed by" cell: ``412, 418 (logic added)`` — ``""`` when nothing pushed."""
        return ", ".join(f"{u} ({ADDED})" if u in self.added else str(u) for u in self.pushed)

    @property
    def why(self) -> str:
        """The "Why" cell: the reason's sentence — ``""`` when a predecessor pushed it."""
        return reason_sentence(self.reason, self.named, self.count, self.detail)

    @property
    def short(self) -> str:
        """The reason in a few words (:func:`reason_short`) — ``""`` when one pushed it."""
        return reason_short(self.reason, self.count, self.detail)


def _spelled(uids: tuple[int, ...]) -> str:
    shown = ", ".join(str(uid) for uid in uids[:_NAMED])
    more = len(uids) - _NAMED
    return shown + (f" and {more} more" if more > 0 else "")


def reason_sentence(
    reason: str, named: tuple[int, ...] = (), count: int = 0, detail: str = ""
) -> str:
    """The sentence a reason is shown as — the ONE function that writes it. ``""`` for no reason;
    a reason that is none of :data:`REASONS` is refused: there is no true sentence for it."""
    if not reason:
        return ""
    links = f"{count} logic link{'' if count == 1 else 's'}"
    sentences = {
        "summary-task": (
            "A summary task: its dates are its subtasks', so no predecessor link is traced to it."
        ),
        "lag": (
            f"Not traced: the lag on {links} into it is in a percent, an elapsed or an "
            "unrecognised format, which this program does not convert to working time."
        ),
        "window": (
            f"Not traced: the date of its {detail} constraint or its start falls between "
            "midnight and the project start's time of day on a calendar with one working block "
            "(a 24-hour calendar, say), where this program cannot measure the working time "
            "between them."
            if detail
            else f"Not traced: {links} into it {'ends' if count == 1 else 'end'} between midnight "
            "and the project start's time of day on a calendar with one working block (a "
            "24-hour calendar, say), where this program cannot measure working time."
        ),
        "inactive": (
            "An inactive task: it is not part of the schedule's logic, so no predecessor link is "
            "traced to it."
        ),
        "constraint": f"A constraint: it carries a {detail}.",
        "leveling": "A leveling delay: the file delays it by leveling.",
        "summary": (
            f"Logic through a summary: {links} into it "
            f"{'comes' if count == 1 else 'come'} from a summary task "
            f"(Unique ID {_spelled(named)}), which no trace follows."
        ),
        "sequence": (
            "Out of sequence: its predecessors' logic is already broken (a relationship below "
            "zero), and none of the predecessors that drive it "
            f"(Unique ID {_spelled(named)}) moved later."
        ),
        "own": (
            "Its own duration or progress: it started since the earlier file, and none of its "
            "predecessors drives it."
            if not named and detail == _STARTED_SINCE
            else f"Its own duration or progress: it carries the same {detail} in both files, "
            "the end it holds did not move later, and none of its predecessors drives it."
            if not named and detail
            else "Its own duration or progress: it had started by the earlier file, and no "
            "finish-to-finish or start-to-finish predecessor pushed it (its start is history)."
            if not named
            else "Its own duration or progress: the predecessors that drive it "
            f"(Unique ID {_spelled(named)}) did not move later."
        ),
        "none": "No predecessor: no task in the schedule's logic comes before it.",
        "undriven": (
            "Not driven by its predecessors: the nearest leaves it at least one working day, and "
            "the file records no constraint or leveling delay that holds it there."
        ),
    }
    if reason not in sentences:
        raise ValueError(f"A slipped task's reason is one of {', '.join(REASONS)}.")
    return sentences[reason]


def reason_short(reason: str, count: int = 0, detail: str = "") -> str:
    """The reason in a few words (LODESTAR 2.8.1, "Pushed by / Why" on the slide), for a CHANGE
    SUMMARY box that does not hold the sentence — the ONE function that writes it, each form in
    :func:`reason_sentence`'s own words and nothing else: a constraint's is its ``detail``
    phrase. ``""`` for no reason; one that is none of :data:`REASONS` is refused, as there."""
    if not reason:
        return ""
    own = "its own duration or progress"
    forms = {
        "summary-task": "a summary task",
        "lag": f"not traced: the lag on {count} logic link{'' if count == 1 else 's'}",
        "window": (
            f"not traced: the date of its {detail} constraint or its start"
            if detail
            else "not traced: a calendar with one working block"
        ),
        "inactive": "an inactive task",
        "constraint": detail,
        "leveling": "a leveling delay",
        "summary": "logic through a summary",
        "sequence": "out of sequence",
        "own": (
            f"{own}: it started since the earlier file"
            if detail == _STARTED_SINCE
            else f"{own}: the same {detail} in both files"
            if detail
            else own
        ),
        "none": "no predecessor",
        "undriven": "not driven by its predecessors",
    }
    if reason not in forms:
        raise ValueError(f"A slipped task's reason is one of {', '.join(REASONS)}.")
    return forms[reason]


def _in_network(task: SchedTask) -> bool:
    """Driving slack's network: active, not a summary, with a stored start and finish it can
    measure (``schedule_slack._LAST_MEASURED``)."""
    return (
        task.active
        and not task.summary
        and task.start is not None
        and task.finish is not None
        and task.start <= _LAST_MEASURED
        and task.finish <= _LAST_MEASURED
    )


def _controlling(task: SchedTask, kind: str) -> dt.datetime | None:
    return task.finish if kind in _FROM_FINISH else task.start


def _held(task: SchedTask) -> tuple[str, str]:
    """``task``'s constraint as the file stores it: ``(type code, date text)``."""
    return (
        value(task, "std:Constraint Type").strip(),
        value(task, "std:Constraint Date").strip(),
    )


def _later(now: dt.datetime | None, then: dt.datetime | None) -> bool:
    """Whether an end stored ``now`` in CURRENT moved later than ``then`` in PRIOR — or PRIOR
    stores none to compare with."""
    return then is None or (now is not None and now > then)


def _constraint(
    task: SchedTask, earlier: SchedTask | None, status: dt.datetime | None, ruler: _Ruler
) -> tuple[str, bool, str]:
    """The constraint that holds ``task``, as the phrase its sentence carries — ``""`` when none
    does: a Must Start On or Start No Earlier Than whose date is the task's stored start, or
    before it with no working time on ``ruler`` (the task's calendar) between the two (re-verify
    N1 and N8: signed, so a start before the date is never held); a Must Finish On or Finish No
    Earlier Than (verify F4) whose date is its stored finish — and whether it can be why the task
    moved (verify F3): the end it holds moved later since ``earlier`` (PRIOR's task), or PRIOR
    does not carry the same constraint at the same date (or does not hold the task). A constraint
    that cannot is the task's own reason's fact, never a "constraint". The third value names a
    start constraint whose working time cannot be measured (re-verify N9): its date or the start
    falls in ``ruler``'s one-block window (:func:`_in_window`) — refused, never measured."""
    code, _date = _held(task)
    when = _parse_datetime(value(task, "std:Constraint Date") or None)
    if when is None:
        return "", False, ""
    changed = earlier is None or _held(earlier) != _held(task)
    start, finish = _START_CONSTRAINTS.get(code), _FINISH_CONSTRAINTS.get(code)
    if start is not None:
        moved = changed or _later(task.start, earlier.start if earlier else None)
        if when == task.start:
            return f"{start} constraint dated on its start", moved, ""
        if task.start is not None and task.start > when:
            if _in_window(ruler, when) or _in_window(ruler, task.start):
                return "", False, start
            if ruler.offset(task.start) - ruler.offset(when) == 0:
                if status is not None and when.date() == status.date():
                    return f"{start} constraint dated on the status date", moved, ""
                return f"{start} constraint dated with no working time before its start", moved, ""
    if finish is not None and when == task.finish:
        return (
            f"{finish} constraint dated on its finish",
            changed or _later(task.finish, earlier.finish if earlier else None),
            "",
        )
    return "", False, ""


def _delay(task: SchedTask) -> tuple[dt.timedelta, int]:
    """``task``'s leveling delay as the relationship slack counts it (verify F1): ``(clock time
    added to a predecessor's controlling end, working minutes subtracted)`` — one of them, by its
    format; ``(0, 0)`` for none, or a format neither elapsed nor working."""
    tenths, fmt = task.leveling_delay, task.leveling_delay_format
    if not tenths or fmt is None:
        return dt.timedelta(0), 0
    if fmt in _ELAPSED_FORMATS:
        return dt.timedelta(minutes=tenths / 10), 0
    if fmt in _WORKING_FORMATS:
        return dt.timedelta(0), (tenths + 5) // 10
    return dt.timedelta(0), 0


def _in_window(ruler: _Ruler, when: dt.datetime) -> bool:
    """Whether ``when`` falls where ``ruler`` cannot measure it (verify F2): on a calendar with ONE
    working block (``day_segments`` empty: the contiguous ruler) between midnight and the project
    start's time of day."""
    if ruler.segments:
        return False
    return when.hour * 60 + when.minute < ruler.start.hour * 60 + ruler.start.minute


class _Index:
    """One schedule, indexed once: its tasks by Unique ID, and each task's incoming links."""

    def __init__(self, schedule: Schedule) -> None:
        self.tasks = {task.uid: task for task in schedule.tasks}
        self.incoming: dict[int, list[SchedLink]] = {}
        for link in schedule.links:
            self.incoming.setdefault(link.succ, []).append(link)
        self.links = {(link.pred, link.succ, link.kind) for link in schedule.links}


def pushes(prior: Schedule, current: Schedule, uids: Iterable[int]) -> dict[int, Push]:
    """What pushed each of ``uids`` — the Unique IDs of slipped tasks, each a task of ``current``
    (one that is not is skipped) — from ``prior`` to ``current`` (the module's rule)."""
    was, now = _Index(prior), _Index(current)
    rulers = Rulers(current)
    per_day = current.calendar.minutes_per_day
    out: dict[int, Push] = {}
    for uid in uids:
        task = now.tasks.get(uid)
        if task is not None:
            out[uid] = _push(task, was, now, rulers, per_day, current.status_date)
    return out


def _push(
    task: SchedTask,
    was: _Index,
    now: _Index,
    rulers: Rulers,
    per_day: int,
    status: dt.datetime | None,
) -> Push:
    uid = task.uid
    if task.summary:
        return Push(uid, reason="summary-task")
    links = now.incoming.get(uid, [])
    earlier = was.tasks.get(uid)
    started_now = bool(value(task, "std:Actual Start"))
    started = started_now and earlier is not None and bool(value(earlier, "std:Actual Start"))
    traced = [
        link
        for link in links
        if _in_network(task)
        and link.pred in now.tasks
        and _in_network(now.tasks[link.pred])
        and (not started or link.kind in _ON_FINISH)
    ]
    inexact = [link for link in traced if not link.exact]
    if inexact:
        return Push(uid, reason="lag", count=len(inexact))
    clock, working = _delay(task)
    if clock and any(
        _LAST_MEASURED - clock < now.tasks[link.pred].finish  # type: ignore[operator]
        for link in traced
    ):
        clock = dt.timedelta(0)  # past the year 9999 no clock time is left to add: not counted
    dated: dict[int, tuple[dt.datetime, dt.datetime]] = {}
    for link in traced:
        for end in (link.pred, link.succ):
            if end not in dated:
                first, last = now.tasks[end].start, now.tasks[end].finish
                if first is not None and last is not None:  # always: both ends are in the network
                    # a predecessor's ends carry X's elapsed delay (F1); X's own are as stored
                    shift = clock if end != uid else dt.timedelta(0)
                    dated[end] = (first + shift, last + shift)
    ruler = rulers.of(task)
    unmeasured = [
        link
        for link in traced
        if _in_window(ruler, dated[link.succ][1 if link.kind in _ON_FINISH else 0])
        or _in_window(ruler, dated[link.pred][1 if link.kind in _FROM_FINISH else 0])
    ]
    if unmeasured:
        return Push(uid, reason="window", count=len(unmeasured))
    slack = {id(link): link_free(link, ruler, dated) - working for link in traced}
    least = min(slack.values(), default=None)
    driving = (
        [link for link in traced if slack[id(link)] == least]
        if least is not None and least // per_day <= 0
        else []
    )
    grew = task.leveling_delay > (earlier.leveling_delay if earlier is not None else 0)
    pushed: set[int] = set()
    added: set[int] = set()
    for link in driving:
        before = was.tasks.get(link.pred)
        if before is None or (link.pred, link.succ, link.kind) not in was.links:
            pushed.add(link.pred)
            added.add(link.pred)
            continue
        then, later = _controlling(before, link.kind), _controlling(now.tasks[link.pred], link.kind)
        if then is not None and later is not None and later > then:
            pushed.add(link.pred)
    if pushed and not grew:
        return Push(uid, pushed=tuple(sorted(pushed)), added=tuple(sorted(added)))
    if not task.active:
        return Push(uid, reason="inactive")
    held, why, unmeasured_start = _constraint(task, earlier, status, ruler)
    if unmeasured_start:
        return Push(uid, reason="window", detail=unmeasured_start)
    if held and why:
        return Push(uid, reason="constraint", detail=held)
    if task.leveling_delay:
        return Push(uid, reason="leveling")
    summaries = sorted(
        {link.pred for link in links if link.pred in now.tasks and now.tasks[link.pred].summary}
    )
    if summaries:
        through = sum(1 for link in links if link.pred in summaries)
        return Push(uid, reason="summary", named=tuple(summaries), count=through)
    drivers = tuple(sorted({link.pred for link in driving}))
    if least is not None and least < 0:
        return Push(uid, reason="sequence", named=drivers)
    if drivers:
        return Push(uid, reason="own", named=drivers)
    if started:
        return Push(uid, reason="own")
    if not traced:
        return Push(uid, reason="none")
    if started_now:
        return Push(uid, reason="own", detail=_STARTED_SINCE)
    if held:  # F3: a constraint holds it where PRIOR's did — not why it moved, and not undriven
        return Push(uid, reason="own", detail=held)
    return Push(uid, reason="undriven")
