"""Six small false statements of the 2026-12-27 stress test, item S11 (ADR-0596).

Each has the case that was wrong and its twin, the case that must stay as it was, so that none of
them is "fixed" by falling silent.
"""

from __future__ import annotations

import datetime as dt
from typing import Any

import pytest

from schedule_forensics.engine.manipulation import detect_manipulation
from schedule_forensics.engine.metrics._common import CheckStatus
from schedule_forensics.engine.metrics.completion_performance import compute_completion_performance
from schedule_forensics.engine.metrics.logic_integrity import compute_logic_integrity
from schedule_forensics.engine.metrics.performance_summary import work_to_go_census
from schedule_forensics.engine.metrics.schedule_quality import compute_schedule_quality
from schedule_forensics.engine.recommendations import Finding, Severity
from schedule_forensics.model.assignment import Assignment
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship
from schedule_forensics.model.resource import Resource, ResourceType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task

DAY = 480
MON = dt.datetime(2025, 1, 6, 8, 0)


def _day(number: int, hour: int = 8) -> dt.datetime:
    """Working day ``number`` of the project, 0 being Monday 6 January 2025."""
    return MON + dt.timedelta(days=number // 5 * 7 + number % 5, hours=hour - 8)


def _task(uid: int, days: int, **fields: Any) -> Task:
    return Task(unique_id=uid, name=f"T{uid}", duration_minutes=days * DAY, **fields)


def _schedule(*tasks: Task, links: tuple[Relationship, ...] = (), **fields: Any) -> Schedule:
    return Schedule(name="s", project_start=MON, tasks=tasks, relationships=links, **fields)


def _finding(prior: Schedule, current: Schedule, metric_id: str) -> Finding | None:
    return next((f for f in detect_manipulation(current, prior) if f.metric_id == metric_id), None)


# ── a constraint that holds nothing is not "what is holding the date" ─────────────────────


@pytest.mark.parametrize(
    ("kind", "day", "told"),
    [
        (ConstraintType.FNLT, 250, False),  # a year past the finish, on a critical activity
        (ConstraintType.SNLT, 250, False),
        (ConstraintType.FNLT, 11, True),  # three days before it can finish: float is clamped
        (ConstraintType.MFO, 20, True),  # pinned later than its logic puts it
        (ConstraintType.MFO, 14, True),  # frozen where it is: the next slip will not show
        (ConstraintType.FNLT, 14, True),  # no room left
        (ConstraintType.FNLT, 15, False),  # a day of it
    ],
)
def test_only_a_constraint_that_changes_something_holds_the_date(
    kind: ConstraintType, day: int, told: bool
) -> None:
    link = (Relationship(predecessor_id=1, successor_id=2),)
    prior = _schedule(_task(1, 5), _task(2, 10), links=link)
    pinned = _task(2, 10, constraint_type=kind, constraint_date=_day(day, 17))
    current = _schedule(_task(1, 5), pinned, links=link)
    assert (_finding(prior, current, "MANIP_CONSTRAINT_ADDED") is not None) is told


def test_a_harmless_constraint_is_not_blamed_for_one_further_up_the_chain() -> None:
    link = (Relationship(predecessor_id=1, successor_id=2),)
    prior = _schedule(_task(1, 5), _task(2, 10), links=link)
    current = _schedule(
        _task(1, 5, constraint_type=ConstraintType.MFO, constraint_date=_day(20, 17)),
        _task(2, 10, constraint_type=ConstraintType.FNLT, constraint_date=_day(250, 17)),
        links=link,
    )
    finding = _finding(prior, current, "MANIP_CONSTRAINT_ADDED")
    assert finding is not None and [c.unique_id for c in finding.citations] == [1]


@pytest.mark.parametrize(
    ("kind", "date", "told"),
    [
        # critical, ten days from day 5: it starts on day 5 and ends on day 14
        (ConstraintType.SNLT, _day(5), True),
        (ConstraintType.SNLT, _day(6), False),  # a day of room on the start
        (ConstraintType.SNLT, _day(13), False),
    ],
)
def test_a_limit_on_the_start_is_measured_at_the_start(
    kind: ConstraintType, date: dt.datetime, told: bool
) -> None:
    link = (Relationship(predecessor_id=1, successor_id=2),)
    prior = _schedule(_task(1, 5), _task(2, 10), links=link)
    held = _task(2, 10, constraint_type=kind, constraint_date=date)
    current = _schedule(_task(1, 5), held, links=link)
    assert (_finding(prior, current, "MANIP_CONSTRAINT_ADDED") is not None) is told


@pytest.mark.parametrize("hour", [0, 4])
def test_a_crew_on_longer_hours_has_room_on_those_hours(hour: int) -> None:
    """Done on Tuesday at 17:00 round the clock, held to Wednesday 00:00 or 04:00: the same moment
    on the project's day shift, and hours of room for this crew."""
    clock = {"calendars": (_ROUND_THE_CLOCK,)}
    base = _task(1, 0, calendar_uid=9).model_copy(update={"duration_minutes": 33 * 60})
    held = {"constraint_type": ConstraintType.FNLT}
    prior = _schedule(base, **clock)
    current = _schedule(
        base.model_copy(update=held | {"constraint_date": dt.datetime(2025, 1, 8, hour, 0)}),
        **clock,
    )
    assert _finding(prior, current, "MANIP_CONSTRAINT_ADDED") is None
    exact = base.model_copy(update=held | {"constraint_date": dt.datetime(2025, 1, 7, 17, 0)})
    assert _finding(prior, _schedule(exact, **clock), "MANIP_CONSTRAINT_ADDED") is not None


# ── a start that the link's lead allows is in sequence ────────────────────────────────────

_ROUND_THE_CLOCK = Calendar(
    uid=9,
    name="24 h",
    working_minutes_per_day=1440,
    work_weekdays=(0, 1, 2, 3, 4, 5, 6),
    day_segments=((0, 1440),),
)


def _lead(
    days: int, starts: int, *, finished: bool = True, status: int | None = None, **succ: Any
) -> tuple[str, ...]:
    """T1 runs ten days (to Friday the 17th); T2 follows it FS with ``days`` of lead."""
    ran: dict[str, Any] = {"actual_start": MON, "finish": _day(9, 17)}
    if finished:
        ran |= {"actual_finish": _day(9, 17), "percent_complete": 100.0}
    schedule = _schedule(
        _task(1, 10, **ran),
        _task(2, 10, actual_start=_day(starts), percent_complete=10.0, **succ),
        links=(Relationship(predecessor_id=1, successor_id=2, lag_minutes=-days * DAY),),
        status_date=_day((12 if finished else 8) if status is None else status),
        calendars=(_ROUND_THE_CLOCK,),
    )
    checks = {c.key: c for c in compute_logic_integrity(schedule).checks}
    return checks["out_of_sequence"].offenders


@pytest.mark.parametrize("finished", [True, False])
def test_a_lead_is_part_of_the_logic(finished: bool) -> None:
    assert _lead(5, 5, finished=finished) == ()  # five days early, as the link says
    assert _lead(5, 7, finished=finished) == ()
    assert _lead(5, 4, finished=finished) == ("1→2",)  # a day more than the lead allows
    assert _lead(0, 5, finished=finished) == ("1→2",)  # no lead, no early start
    assert _lead(-5, 5, finished=finished) == ("1→2",)  # a lag allows none either


def test_a_forecast_left_behind_the_data_date_allows_nothing() -> None:
    """The predecessor is still running on day 30 and forecast for day 9: it finishes on day 30 at
    the earliest, and the lead of five days did not allow a start on day 5."""
    assert _lead(5, 5, finished=False, status=8) == ()
    assert _lead(5, 5, finished=False, status=30) == ("1→2",)
    assert _lead(5, 26, finished=False, status=30) == ()


def test_a_lead_is_counted_on_the_hours_of_the_crew_that_uses_it() -> None:
    """Round the clock, five days of eight hours are 40 hours and not a week."""
    around = {"calendar_uid": 9}
    assert _lead(5, 9, **around) == ()  # nine hours early
    assert _lead(5, 7, **around) == ("1→2",)  # 57 hours early
    assert _lead(5, 7) == ()


def test_where_nobody_works_the_clock_measures_the_lead() -> None:
    """Both on a Saturday that the project calendar does not work: no working time between them,
    and nine hours."""
    saturday = dt.datetime(2025, 1, 18, 8, 0)
    for lead, told in ((60, ("1→2",)), (600, ())):
        schedule = _schedule(
            _task(
                1,
                10,
                actual_start=MON,
                actual_finish=saturday.replace(hour=17),
                percent_complete=100.0,
            ),
            _task(2, 10, actual_start=saturday, percent_complete=10.0),
            links=(Relationship(predecessor_id=1, successor_id=2, lag_minutes=-lead),),
        )
        assert {c.key: c for c in compute_logic_integrity(schedule).checks}[
            "out_of_sequence"
        ].offenders == told


# ── inactive work is not work to go ───────────────────────────────────────────────────────


def test_the_census_leaves_inactive_work_out() -> None:
    dates: dict[str, Any] = {"start": MON, "finish": _day(4, 17)}
    active, dropped = _task(1, 5, **dates), _task(2, 5, **dates, is_active=False)
    both = _schedule(active, dropped, status_date=_day(1))
    (month,) = work_to_go_census(both, frozenset({1, 2})).months
    assert (month.tm_to_go, month.normal, month.tm_total, month.lp_tm) == (1, 1, 1, 1)
    kept = _schedule(active, dropped.model_copy(update={"is_active": True}), status_date=_day(1))
    assert work_to_go_census(kept, frozenset({1, 2})).months[0].tm_to_go == 2


# ── nobody tested, nothing passed ─────────────────────────────────────────────────────────


def test_an_empty_population_has_no_verdict() -> None:
    empty = compute_schedule_quality(_schedule())
    assert {
        k: r.status for k, r in empty.items() if r.status is not CheckStatus.NOT_APPLICABLE
    } == {}
    # with one activity to test there is one
    one = compute_schedule_quality(_schedule(_task(1, 5)))
    assert one["missing_logic"].status is CheckStatus.FAIL
    assert one["number_of_lags"].status is CheckStatus.PASS


# ── a share of the elapsed schedule is at most all of it ──────────────────────────────────


@pytest.mark.parametrize(
    ("finished", "share"),
    [
        (MON - dt.timedelta(days=50), 100.0),  # before the project start: it read 600 %
        (_day(0, 17), 100.0),
        (_day(5, 17), 50.0),  # the Monday after: 7 of the 14 days are quiet
        (_day(10, 17), 0.0),
    ],
)
def test_staleness_is_a_share_of_the_elapsed_schedule(finished: dt.datetime, share: float) -> None:
    done = _task(1, 1, percent_complete=100.0, actual_start=finished, actual_finish=finished)
    result = compute_completion_performance(_schedule(done, status_date=_day(10)))
    assert result["elapsed_since_last_finish"].value == share
    assert (
        result["elapsed_since_last_finish"].count <= result["elapsed_since_last_finish"].population
    )


# ── a renamed resource is the same crew ───────────────────────────────────────────────────


def _booked(resource_id: int, hours: int, *names: tuple[int, str]) -> Schedule:
    booking = Assignment(
        resource_id=resource_id, work_minutes=hours * 60, remaining_work_minutes=hours * 60
    )
    return _schedule(
        _task(1, 5, resource_assignments=(booking,)),
        resources=tuple(Resource(unique_id=uid, name=name) for uid, name in names),
    )


@pytest.mark.parametrize(
    ("prior", "current", "told"),
    [
        (
            _booked(1, 40, (1, "Crew")),
            _booked(1, 40, (1, "Crew A")),
            "No booking was edited: resource 1 'Crew' is called 'Crew A' now, on 1 activity",
        ),
        (_booked(1, 40, (1, "Crew")), _booked(1, 40, (1, "crew ")), None),
        # nobody is booked on the one that was renamed
        (_booked(1, 40, (1, "A"), (2, "B")), _booked(1, 40, (1, "A"), (2, "C")), None),
        # a file without its resource sheet
        (_booked(1, 40), _booked(1, 40, (1, "A")), None),
        (_booked(1, 40, (1, "A")), _booked(1, 40), None),
        (_booked(1, 40, (1, "Crew")), _booked(1, 20, (1, "Crew A")), "1 re-booked effort"),
        # another resource on the work, and ids dealt out anew: the name is what ties the two
        (
            _booked(1, 40, (1, "A"), (2, "B")),
            _booked(2, 40, (1, "A"), (2, "B")),
            "1 added, 1 removed",
        ),
        (_booked(1, 40, (1, "A"), (2, "B")), _booked(2, 40, (1, "B"), (2, "A")), None),
        (_booked(1, 40, (1, "A")), _booked(2, 40, (1, "B"), (2, "A")), None),
    ],
)
def test_a_renamed_resource_is_not_a_booking_edit(
    prior: Schedule, current: Schedule, told: str | None
) -> None:
    finding = _finding(prior, current, "MANIP_RESOURCE_CHANGE")
    assert (finding is None) if told is None else (finding is not None and told in finding.detail)
    if finding is not None:
        assert (finding.severity is Severity.LOW) is ("No booking was edited" in finding.detail)
        assert [c.unique_id for c in finding.citations] == [1]


def _crews(names: dict[int, str], *bookings: int) -> Schedule:
    return _schedule(
        *(
            _task(n, 5, resource_assignments=(Assignment(resource_id=uid, work_minutes=2400),))
            for n, uid in enumerate(bookings, start=1)
        ),
        resources=tuple(Resource(unique_id=uid, name=name) for uid, name in names.items()),
    )


def test_two_crews_that_changed_places_are_not_two_renamed_crews() -> None:
    """A on the first activity and B on the second become B and A, in a file rebuilt so that the
    ids follow the first use: by id nothing was edited, and it said so. A name that both files know
    under another id says that the ids were dealt out anew."""
    swapped = _finding(
        _crews({1: "A", 2: "B"}, 1, 2), _crews({1: "B", 2: "A"}, 1, 2), "MANIP_RESOURCE_CHANGE"
    )
    assert swapped is not None and swapped.severity is Severity.MEDIUM
    assert "2 added, 2 removed" in swapped.detail
    replaced = _finding(
        _crews({1: "A", 2: "B"}, 1, 1), _crews({1: "B"}, 1, 1), "MANIP_RESOURCE_CHANGE"
    )
    assert replaced is not None and "2 added, 2 removed" in replaced.detail
    # names handed on from crew to crew cannot be told from that, and are told as edits too
    handed_on = _finding(
        _crews({1: "A", 2: "B"}, 1, 2), _crews({1: "B", 2: "C"}, 1, 2), "MANIP_RESOURCE_CHANGE"
    )
    assert handed_on is not None and handed_on.severity is Severity.MEDIUM


def test_a_crew_that_became_a_material_is_not_a_renamed_crew() -> None:
    prior, current = _crews({1: "Welders"}, 1), _crews({1: "Paint"}, 1)
    renamed = _finding(prior, current, "MANIP_RESOURCE_CHANGE")
    assert renamed is not None and renamed.severity is Severity.LOW
    paint = Resource(unique_id=1, name="Paint", type=ResourceType.MATERIAL)
    current = current.model_copy(update={"resources": (paint,)})
    finding = _finding(prior, current, "MANIP_RESOURCE_CHANGE")
    assert finding is not None and "1 added, 1 removed" in finding.detail


def test_a_rename_beside_a_real_edit_is_said_in_the_same_finding() -> None:
    """One of two crews called "Crew" gets a name of its own; and a renamed crew's hours are cut."""
    apart = _finding(
        _crews({1: "Crew", 2: "Crew"}, 1, 2),
        _crews({1: "Crew", 2: "Night crew"}, 1, 2),
        "MANIP_RESOURCE_CHANGE",
    )
    assert apart is not None and apart.severity is Severity.LOW
    assert [c.unique_id for c in apart.citations] == [2]
    cut = _finding(_booked(1, 40, (1, "Crew")), _booked(1, 20, (1, "A")), "MANIP_RESOURCE_CHANGE")
    assert cut is not None and cut.severity is Severity.MEDIUM
    assert (
        "(Renamed, which is no edit of a booking: resource 1 'Crew' is called 'A' now" in cut.detail
    )
    # and a crew that really is moved from one activity to another still is
    moved = _finding(
        _crews({1: "A", 2: "B"}, 1, 2), _crews({1: "A", 2: "B"}, 2, 2), "MANIP_RESOURCE_CHANGE"
    )
    assert moved is not None and "1 added, 1 removed" in moved.detail


def test_the_scorecard_does_not_pass_a_network_without_links() -> None:
    from schedule_forensics.engine.cpm import compute_cpm
    from schedule_forensics.engine.dcma_audit import audit_schedule
    from schedule_forensics.engine.scorecards import compute_nasa_stat

    def verdict(*links: Relationship) -> tuple[Any, str]:
        schedule = _schedule(_task(1, 5), _task(2, 5), links=links)
        cpm = compute_cpm(schedule)
        card = compute_nasa_stat(schedule, cpm, audit_schedule(schedule, cpm))
        row = next(c for c in card.checks if c.key == "out_of_sequence")
        return row.status, row.detail

    nobody, somebody = verdict(), verdict(Relationship(predecessor_id=1, successor_id=2))
    assert nobody[0] is CheckStatus.NOT_APPLICABLE and somebody[0] is CheckStatus.PASS
