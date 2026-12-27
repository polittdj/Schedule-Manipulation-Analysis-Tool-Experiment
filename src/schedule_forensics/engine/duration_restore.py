"""What has to go back into the solver for a changed duration to be put back (ADR-0586).

Both what-if surfaces — the per-change effects (:mod:`change_effects`) and the critical-path
counterfactual (:mod:`path_counterfactual`) — answer "where would the finish be if this duration
had not been changed?" by giving the activity its prior duration back and running the network
again. Rewriting ``duration_minutes`` alone does that only for an unstarted activity with no crew
of its own. Everywhere else the solver takes the activity's length from something else, the rewrite
moved nothing, and the page said "no effect" about a cut that had hidden days:

* **a crew-driven activity** runs its bookings, and a booking's leg is sized work ÷ units ÷ STORED
  duration of the activity (ADR-0474). Doubling the stored duration halves that share, so the leg
  keeps the length the cut gave it;
* **a started activity** whose file records where its work resumes finishes at Resume + REMAINING
  duration (ADR-0517). The stored total is never read.

The one rule, used by both surfaces, is :func:`restored_duration`.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass, field

from schedule_forensics.model.assignment import Assignment, WorkPiece
from schedule_forensics.model.resource import Resource, ResourceType
from schedule_forensics.model.task import Task, TaskType


@dataclass(frozen=True)
class DurationRestore:
    """How a prior duration re-enters the solver: rewritten task fields, or an override."""

    #: fields to rewrite on the CURRENT version's task
    fields: dict[str, object] = field(default_factory=dict)
    #: ``compute_cpm(duration_overrides=...)`` entries: every booking keeps its present share of
    #: the activity and the activity lasts the given minutes
    overrides: dict[int, int] = field(default_factory=dict)
    #: working minutes already performed, where the prior duration is less than that; ``None`` when
    #: the prior duration goes back whole. Work that was done is a record, so the restore stops
    #: there, and the surfaces say so.
    held_at_minutes: int | None = None
    #: ``held_at_minutes`` counts elapsed (round-the-clock) time
    held_elapsed: bool = False
    #: a booking's own leveling delay differs between the versions and went back with its size
    leveling_delay_back: bool = False

    def note(self, per_day: int) -> str:
        """What the restore did besides putting the number back, or "" — for the reader of the
        figure, which cannot be understood without it."""
        if self.held_at_minutes is not None:
            days = f"{round(self.held_at_minutes / (1440 if self.held_elapsed else per_day), 2):g}"
            return f"{days} {'elapsed days' if self.held_elapsed else 'wd'} already worked are kept"
        if self.leveling_delay_back:
            return "with its crew's leveling delay as it was"
        return ""


#: what sizes a MATERIAL / COST booking's leg: its recorded window (ADR-0487)
_WINDOW = ("work_minutes", "units", "start", "finish")


def _bookings_as_they_were(
    prior: Task, current: Task, resources: Mapping[int, Resource]
) -> tuple[Assignment, ...] | None:
    """The present crew's bookings with the size the PRIOR version recorded for each — a crew's
    work, units and own leveling delay, a material or cost booking's recorded window: the things
    that set an activity's duration — or ``None`` when the two versions do not book the same crew
    the same way, so that the prior file cannot say how THIS crew would have filled the old
    duration.

    A crew's leveling SPLIT, and the worked window the split is told from, stay the current
    version's: MS Project's duration excludes a split (ADR-0491), so putting an old one back would
    charge a leveling change to the duration."""
    was = {a.resource_id: a for a in prior.resource_assignments}
    now = {a.resource_id for a in current.resource_assignments}
    if (
        not now
        or was.keys() != now
        or len(now) != len(current.resource_assignments)
        or len(was) != len(prior.resource_assignments)
        or prior.task_type is not current.task_type
    ):
        return None
    out: list[Assignment] = []
    for a in current.resource_assignments:
        res, old = resources.get(a.resource_id), was[a.resource_id]
        crew = res is None or res.type is ResourceType.WORK
        sized_by = ("work_minutes", "units", "leveling_delay_minutes") if crew else _WINDOW
        out.append(a.model_copy(update={f: getattr(old, f) for f in sized_by}))
    return tuple(out)


def _spanning(bookings: tuple[Assignment, ...], minutes: int) -> tuple[Assignment, ...]:
    """The bookings with every crew working through all of ``minutes``: what is left to say of a
    crew the prior version did not book, where the present duration gives no share to keep (it is
    zero, or counted on another clock)."""
    return tuple(
        a.model_copy(update={"units": a.work_minutes / minutes}) if a.work_minutes else a
        for a in bookings
    )


def _splits_behind_closed(
    bookings: tuple[Assignment, ...], restart: dt.datetime
) -> tuple[Assignment, ...]:
    """The bookings with every split that lies BEFORE the restart closed. The solver tells a split
    behind the restart from one still ahead by its share of the activity, and the restored duration
    moves the shares: a pause that is over would be waited out a second time."""
    out: list[Assignment] = []
    for a in bookings:
        behind = [p for p in a.work_pieces if p.start < restart]
        if len(behind) > 1:
            work = sum(p.work_minutes for p in behind)
            worked = WorkPiece(start=behind[0].start, finish=behind[-1].finish, work_minutes=work)
            a = a.model_copy(update={"work_pieces": (worked, *a.work_pieces[len(behind) :])})
        out.append(a)
    return tuple(out)


def restored_duration(
    prior: Task, current: Task, resources: Mapping[int, Resource]
) -> DurationRestore:
    """What gives ``current`` the duration ``prior`` had, everything else as it is now.

    ``resources`` is the CURRENT version's (``Schedule.resources_by_id``)."""
    was, now = prior.duration_minutes, current.duration_minutes
    if current.is_complete:
        return DurationRestore()  # finished work is a record: undoing a plan does not reopen it
    left = current.remaining_duration_minutes
    restart = None if current.actual_start is None else current.resume or current.stop
    done = 0
    if current.actual_start is not None:
        if left is None:
            # with a recorded restart an absent remaining is the converter's dropped zero; without
            # one it is unknown, and the percentage is all the file says about it
            unknown = round(now * (100.0 - current.percent_complete) / 100.0)
            left = 0 if restart is not None else unknown
        done = max(now - left, 0)
    unit: dict[str, object] = {}
    if prior.duration_is_elapsed != current.duration_is_elapsed:
        unit["duration_is_elapsed"] = prior.duration_is_elapsed
        done = round(was * done / now) if now else 0  # two clocks: hold the SHARE that was done

    held = done if done > was else None  # never across two clocks: a share is at most the whole

    def _made(
        fields: dict[str, object] | None = None, overrides: dict[int, int] | None = None
    ) -> DurationRestore:
        return DurationRestore(
            fields or {}, overrides or {}, held, prior.duration_is_elapsed and held is not None
        )

    if restart is not None and left and done >= was:
        # nothing is left to do: the activity ends where its performed work ended, by its record
        ended = {"percent_complete": 100.0, "actual_finish": current.stop or current.resume}
        return _made({**ended, "remaining_duration_minutes": 0})
    if held is not None:
        if restart is not None:
            return _made()  # all of the raise was worked
        # no Stop on record: the length of the performed work, on the present crew
        return _made(None, {current.unique_id: held})

    whole: dict[str, object] = {"duration_minutes": was, **unit}
    crew = current.resource_assignments
    sized = _bookings_as_they_were(prior, current, resources)
    if sized is not None:
        crew = whole["resource_assignments"] = sized
    elif crew and was and (unit or now == 0):
        crew = whole["resource_assignments"] = _spanning(crew, was)
    if restart is not None and was > 0:
        crew = _splits_behind_closed(crew, restart)
        if left:
            # Resume + remaining places the finish. Without the prior sizes the stored duration
            # stays: each booking's present share of the activity is read from it.
            fields = whole if sized is not None or unit else {}
            return _made(
                {
                    **fields,
                    "resource_assignments": crew,
                    "remaining_duration_minutes": was - done,
                }
            )
        # The file records nothing as left, so the solver runs the whole duration from the actual
        # start, or the percentage's remainder where the logic start is later. An override would be
        # read as remaining work, so a new crew's shares are kept through its units.
        # The percentage is what was done of the restored duration; where the file leaves the
        # remaining out, the solver reads the present percentage as the share that was done.
        share = 100.0 if current.remaining_duration_minutes == 0 else current.percent_complete
        if sized is None and not unit:
            crew = tuple(a.model_copy(update={"units": a.units * now / was}) for a in crew)
        return _made(
            {
                **whole,
                "resource_assignments": crew,
                "remaining_duration_minutes": None,
                "percent_complete": share * done / was,
            }
        )
    if sized is None and crew and not unit and now:
        return _made(None, {current.unique_id: was})
    delays = [
        tuple(a.leveling_delay_minutes for a in bookings)
        for bookings in (sized or (), current.resource_assignments)
    ]
    levels = current.task_type is TaskType.FIXED_UNITS and sized is not None
    return DurationRestore(whole, leveling_delay_back=levels and delays[0] != delays[1])
