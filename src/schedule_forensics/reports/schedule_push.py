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
  slack WITHOUT X's own slack added;
* DRIVING: the links at the minimum, when that minimum is under one working day of the PROJECT
  calendar's day (the engine's ``on_driving_path`` axis: whole days, floored, at most 0 —
  ``engine/driving_slack.py:396``); every link at the minimum is driving (ties are common);
* PUSHED: a driving link whose predecessor's CONTROLLING end — its finish for FS and FF, its start
  for SS and SF — is stored LATER in CURRENT than in PRIOR; a driving link that PRIOR does not
  hold (the same two tasks and type), or whose predecessor PRIOR does not hold, is listed too,
  marked ``(logic added)`` — new logic that drives X is a push the file states;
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
   no minimum can be stated.

Then, if a link qualifies, its Unique ID is given and no reason. Else the facts the FILE states
about X itself come first, then what cannot be traced, then what the traced logic shows:

3. ``constraint`` — X carries a Start No Earlier Than or Must Start On constraint whose date is
   X's stored start, or the status date's day;
4. ``leveling`` — X carries a leveling delay (:attr:`~.schedule_read.SchedTask.leveling_delay`);
5. ``summary`` — logic links into X come from a summary task, which no trace follows (driving
   slack's own "summary" note): a push through one cannot be seen, so none is claimed;
6. ``sequence`` — OUT OF SEQUENCE: the minimum is below zero (X sits earlier than a predecessor's
   logic allows) and no driving link moved;
7. ``own`` — X's own duration or progress: driving links exist and none moved, or X was started
   at PRIOR and no FF / SF link pushed it;
8. ``none`` — no predecessor: no link into X comes from the traced network (or from a summary);
   (after ``none``) also ``own``: X started between the files and no link into it drives it;
9. ``undriven`` — not driven: X is not started, its nearest predecessor leaves it at least one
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
from schedule_forensics.reports.schedule_slack import _LAST_MEASURED, Rulers, link_free

#: Every reason a slipped task can be given instead of a Unique ID, in the order they are decided.
REASONS = (
    "summary-task",
    "lag",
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
        "constraint": (
            f"A constraint: it carries a {detail} constraint dated on its start."
            if not detail.endswith("status date")
            else f"A constraint: it carries a {detail}."
        ),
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


def _constraint(task: SchedTask, status: dt.datetime | None) -> str:
    """The constraint that holds ``task``'s start, as a phrase — ``""`` when none does: a Must
    Start On or Start No Earlier Than whose date is the task's stored start, or on the status
    date's day."""
    name = _START_CONSTRAINTS.get(value(task, "std:Constraint Type").strip())
    when = _parse_datetime(value(task, "std:Constraint Date") or None)
    if name is None or when is None:
        return ""
    if when == task.start:
        return name
    if status is not None and when.date() == status.date():
        return f"{name} constraint dated on the status date"
    return ""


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
    dated: dict[int, tuple[dt.datetime, dt.datetime]] = {}
    for link in traced:
        for end in (link.pred, link.succ):
            if end not in dated:
                first, last = now.tasks[end].start, now.tasks[end].finish
                if first is not None and last is not None:  # always: both ends are in the network
                    dated[end] = (first, last)
    ruler = rulers.of(task)
    slack = {id(link): link_free(link, ruler, dated) for link in traced}
    least = min(slack.values(), default=None)
    driving = (
        [link for link in traced if slack[id(link)] == least]
        if least is not None and least // per_day <= 0
        else []
    )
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
    if pushed:
        return Push(uid, pushed=tuple(sorted(pushed)), added=tuple(sorted(added)))
    held = _constraint(task, status)
    if held:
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
    return Push(uid, reason="undriven")
