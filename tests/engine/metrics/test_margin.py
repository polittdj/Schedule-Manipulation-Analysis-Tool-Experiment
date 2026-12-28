"""Schedule-margin metrics — buffer activities identified by the operator naming convention.

Synthetic networks verify: effective margin == its duration when margin drives the finish; 0 when
margin sits on a path with slack (still counted in total); case-insensitive substring name match;
summary exclusion; the all-zeros empty case; and total == sum of durations.
"""

from __future__ import annotations

import datetime as dt
from typing import Any

import pytest

from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.margin_dashboard import compute_margin_dashboard
from schedule_forensics.engine.metrics.margin import (
    MARGIN_KEYWORD,
    MarginPoint,
    compute_margin,
    compute_margin_trend,
    is_margin_task,
    margin_candidates,
)
from schedule_forensics.engine.sra import deterministic_margin_bounds
from schedule_forensics.model.assignment import Assignment
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship
from schedule_forensics.model.resource import Resource
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import Task

MON = dt.datetime(2025, 1, 6, 8, 0)
DAY = 480  # working minutes in one 8-hour day


def _sched(tasks: tuple[Task, ...], rels: tuple[Relationship, ...] = ()) -> Schedule:
    return Schedule(name="s", project_start=MON, tasks=tasks, relationships=rels)


def test_keyword_is_lowercase_margin() -> None:
    assert MARGIN_KEYWORD == "margin"


def test_is_margin_task_substring_and_case_insensitive() -> None:
    assert is_margin_task(
        Task(unique_id=1, name="USA Schedule MARGIN: Pre-Ship", duration_minutes=0)
    )
    assert is_margin_task(Task(unique_id=2, name="margin", duration_minutes=0))
    assert is_margin_task(Task(unique_id=3, name="Reserve Margin Buffer", duration_minutes=0))
    assert not is_margin_task(Task(unique_id=4, name="Integration", duration_minutes=0))


def test_summary_task_named_margin_is_excluded() -> None:
    assert not is_margin_task(
        Task(unique_id=1, name="Margin Rollup", duration_minutes=480, is_summary=True)
    )


def test_margin_on_driving_chain_effective_equals_its_duration() -> None:
    # A (1d) -> MARGIN (2d) -> B (1d), serial: zeroing MARGIN pulls the finish in by 2 days.
    tasks = (
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="Schedule MARGIN", duration_minutes=2 * DAY),
        Task(unique_id=3, name="B", duration_minutes=DAY),
    )
    rels = (
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=2, successor_id=3),
    )
    sch = _sched(tasks, rels)
    m = compute_margin(sch, compute_cpm(sch))
    assert m.count == 1
    assert m.total_margin_days == 2.0
    assert m.effective_margin_days == 2.0  # zeroing it pulls the finish in by its full duration
    assert m.on_critical_count == 1
    assert m.tasks[0].unique_id == 2
    assert m.tasks[0].on_critical is True
    assert m.tasks[0].duration_days == 2.0


def test_margin_off_critical_path_effective_zero_but_counted() -> None:
    # Long driving chain A(5d)->B(5d) (finish 10d); a parallel short MARGIN(1d) branch off A has
    # slack, so zeroing it does not move the finish: effective == 0, but it counts toward total.
    tasks = (
        Task(unique_id=1, name="A", duration_minutes=5 * DAY),
        Task(unique_id=2, name="B", duration_minutes=5 * DAY),
        Task(unique_id=3, name="MARGIN reserve", duration_minutes=DAY),
    )
    rels = (
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=1, successor_id=3),
    )
    sch = _sched(tasks, rels)
    cpm = compute_cpm(sch)
    m = compute_margin(sch, cpm)
    assert m.count == 1
    assert m.total_margin_days == 1.0  # counted in total
    assert m.effective_margin_days == 0.0  # protects nothing — finish unchanged
    assert m.on_critical_count == 0
    assert m.tasks[0].on_critical is False


def test_total_is_sum_of_margin_durations() -> None:
    # Two parallel margin activities (2d + 3d) both feeding a 1d sink; total == 5d.
    tasks = (
        Task(unique_id=1, name="MARGIN one", duration_minutes=2 * DAY),
        Task(unique_id=2, name="schedule margin two", duration_minutes=3 * DAY),
        Task(unique_id=3, name="Sink", duration_minutes=DAY),
    )
    rels = (
        Relationship(predecessor_id=1, successor_id=3),
        Relationship(predecessor_id=2, successor_id=3),
    )
    sch = _sched(tasks, rels)
    m = compute_margin(sch, compute_cpm(sch))
    assert m.count == 2
    assert m.total_margin_days == 5.0
    # sorted by duration desc: the 3-day margin (UID 2) comes first
    assert [t.unique_id for t in m.tasks] == [2, 1]
    assert [t.duration_days for t in m.tasks] == [3.0, 2.0]


def test_no_margin_schedule_is_all_zeros() -> None:
    tasks = (
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="B", duration_minutes=DAY),
    )
    rels = (Relationship(predecessor_id=1, successor_id=2),)
    sch = _sched(tasks, rels)
    m = compute_margin(sch, compute_cpm(sch))
    assert m.count == 0
    assert m.total_margin_days == 0.0
    assert m.effective_margin_days == 0.0
    assert m.on_critical_count == 0
    assert m.tasks == ()


def test_margin_trend_packs_a_point_per_version_in_order() -> None:
    # v1: A(1d) -> MARGIN(3d) -> B(1d) — 3 days of margin, all on the driving chain.
    v1_tasks = (
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="Schedule MARGIN", duration_minutes=3 * DAY),
        Task(unique_id=3, name="B", duration_minutes=DAY),
    )
    serial = (
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=2, successor_id=3),
    )
    v1 = _sched(v1_tasks, serial)
    # v2: the margin has been spent down to 1 day (the burndown the chart shows).
    v2_tasks = (
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="Schedule MARGIN", duration_minutes=DAY),
        Task(unique_id=3, name="B", duration_minutes=DAY),
    )
    v2 = _sched(v2_tasks, serial)

    points = compute_margin_trend(
        (
            ("v1.xml", "2025-01-31", v1, compute_cpm(v1)),
            ("v2.xml", "2025-02-28", v2, compute_cpm(v2)),
        )
    )
    assert len(points) == 2
    assert all(isinstance(p, MarginPoint) for p in points)
    # order preserved (oldest first), labels + data dates carried through
    assert [p.label for p in points] == ["v1.xml", "v2.xml"]
    assert [p.status_date for p in points] == ["2025-01-31", "2025-02-28"]
    # the buffer eroded from 3 wd to 1 wd; both total and effective track it (margin drives finish)
    assert (points[0].total_margin_days, points[0].effective_margin_days) == (3.0, 3.0)
    assert (points[1].total_margin_days, points[1].effective_margin_days) == (1.0, 1.0)


def test_margin_trend_empty_input_is_empty() -> None:
    assert compute_margin_trend(()) == ()


def test_margin_candidates_lists_primary_then_near_miss_with_context() -> None:
    # UID 2 is a PRIMARY match (name has "margin"); UID 3 is a NEAR-MISS (handbook alias
    # "contingency"); UID 4 is neither; UID 5 is a summary named "margin" (excluded).
    tasks = (
        Task(unique_id=1, name="A", duration_minutes=5 * DAY),
        Task(unique_id=2, name="Schedule MARGIN", duration_minutes=3 * DAY),
        Task(unique_id=3, name="Contingency block", duration_minutes=2 * DAY),
        Task(unique_id=4, name="ordinary work", duration_minutes=DAY),
        Task(unique_id=5, name="Margin Rollup", duration_minutes=DAY, is_summary=True),
    )
    rels = (
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=2, successor_id=3),
    )
    cands = margin_candidates(_sched(tasks, rels), compute_cpm(_sched(tasks, rels)))
    # UID 4 (no keyword) and UID 5 (summary) excluded; primaries first, then near-misses
    assert [c.unique_id for c in cands] == [2, 3]
    assert [c.tier for c in cands] == ["primary", "near-miss"]
    assert [c.duration_days for c in cands] == [3.0, 2.0]
    # context the operator decides on: total float + criticality are present per row
    assert cands[0].on_critical is True  # UID 2 sits on the only chain to the sink
    assert all(isinstance(c.total_float_days, float) for c in cands)


def test_compute_margin_overlay_overrides_the_name_based_default() -> None:
    # UID 3 ("Buffer", NOT named margin) is confirmed by the operator; UID 2 ("MARGIN") is not.
    tasks = (
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="Schedule MARGIN", duration_minutes=2 * DAY),
        Task(unique_id=3, name="Buffer", duration_minutes=3 * DAY),
        Task(unique_id=4, name="B", duration_minutes=DAY),
    )
    rels = (
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=2, successor_id=3),
        Relationship(predecessor_id=3, successor_id=4),
    )
    sch = _sched(tasks, rels)
    cpm = compute_cpm(sch)
    # name-based default → only the "MARGIN"-named UID 2 (2 wd)
    assert compute_margin(sch, cpm).total_margin_days == 2.0
    # overlay {3} → only UID 3 (3 wd); the name match is ignored in favor of the confirmed set
    over = compute_margin(sch, cpm, margin_uids=frozenset({3}))
    assert over.count == 1
    assert over.tasks[0].unique_id == 3
    assert over.total_margin_days == 3.0
    # an explicitly EMPTY overlay is a deliberate "no margin", not a fallback to names
    assert compute_margin(sch, cpm, margin_uids=frozenset()).count == 0


# ── ADR-0589 (S4): margin that has been used is not margin ────────────────────────────────

_MONDAY = dt.datetime(2027, 1, 4, 8, 0)


def _at(day: int, hour: int = 8) -> dt.datetime:
    """Working day ``day`` of the project, 0 being Monday 4 January 2027."""
    return _MONDAY + dt.timedelta(days=day // 5 * 7 + day % 5, hours=hour - 8)


def _buffered(*, recorded: bool = True, rival: int = 0, **margin: Any) -> Schedule:
    """Work of 10 days, 20 days of margin, delivery of 5: the finish is day 35."""
    if not recorded:
        margin = {k: v for k, v in margin.items() if k not in ("stop", "resume")}
    tasks = [
        Task(
            unique_id=1,
            name="Work",
            duration_minutes=10 * 480,
            percent_complete=100.0,
            actual_start=_MONDAY,
            actual_finish=_at(9, 17),
        ),
        Task(unique_id=2, name="Schedule Margin", duration_minutes=20 * 480, **margin),
        Task(unique_id=3, name="Deliver", duration_minutes=5 * 480),
        Task(unique_id=4, name="Rival", duration_minutes=rival * 480),
    ]
    links = tuple(
        Relationship(predecessor_id=a, successor_id=b) for a, b in ((1, 2), (2, 3), (4, 3))
    )
    return Schedule(
        name="s",
        project_start=_MONDAY,
        tasks=tuple(tasks),
        relationships=links,
        status_date=_at(28),
    )


_USED: dict[str, Any] = {  # 18 of the 20 days
    "actual_start": _at(10),
    "stop": _at(27, 17),
    "resume": _at(28),
    "remaining_duration_minutes": 2 * 480,
    "percent_complete": 90.0,
}

_SPENT: dict[str, Any] = {
    "percent_complete": 100.0,
    "actual_start": _at(10),
    "actual_finish": _at(29, 17),
}


@pytest.mark.parametrize("recorded", [True, False])
@pytest.mark.parametrize(
    ("margin", "rival", "total", "effective"),
    [
        ({}, 0, 20.0, 20.0),  # untouched
        (_USED, 0, 2.0, 2.0),  # it read 20 and 20
        (_USED, 29, 2.0, 1.0),  # another chain holds the finish a day later than the used part
        (_USED | {"remaining_duration_minutes": 0, "percent_complete": 99.0}, 0, 0.0, 0.0),
        (
            {"percent_complete": 100.0, "actual_start": _at(10), "actual_finish": _at(29, 17)},
            0,
            0,
            0,
        ),
    ],
)
def test_only_the_margin_that_is_left_counts(
    margin: dict[str, Any], rival: int, total: float, effective: float, recorded: bool
) -> None:
    schedule = _buffered(recorded=recorded, rival=rival, **margin)
    cpm = compute_cpm(schedule)
    found = compute_margin(schedule, cpm)
    assert (found.total_margin_days, found.effective_margin_days) == (total, effective)
    assert found.tasks[0].duration_days == 20.0 and found.tasks[0].remaining_days == total
    # the dashboard and the risk page's zero-margin line say the same
    month = compute_margin_dashboard([("v", schedule, cpm)]).months[0]
    assert (month.total_margin_wd, month.effective_margin_wd) == (total, effective)
    with_it, without = deterministic_margin_bounds(schedule, None, frozenset({2}))
    if (
        recorded or not margin
    ):  # without a Stop the risk engine runs a started activity's rest alone
        assert with_it - without == effective * 480


def test_a_margin_that_ran_ahead_of_its_predecessor_protects_only_what_is_left() -> None:
    """The margin was started while the work before it still had ten days to go. With its last two
    days taken out, delivery still waits for that work."""
    schedule = _buffered(**_USED)
    late = schedule.tasks[0].model_copy(
        update={
            "duration_minutes": 38 * 480,
            "percent_complete": 74.0,
            "actual_finish": None,
            "stop": _at(27, 17),
            "resume": _at(28),
            "remaining_duration_minutes": 10 * 480,
        }
    )
    schedule = schedule.model_copy(update={"tasks": (late, *schedule.tasks[1:])})
    cpm = compute_cpm(schedule)
    assert cpm.project_finish == (38 + 2 + 5) * 480
    found = compute_margin(schedule, cpm)
    assert (found.total_margin_days, found.effective_margin_days) == (2.0, 2.0)


def test_a_margin_put_off_to_the_data_date_is_not_given_the_gap() -> None:
    """Ten days used, then the rest put off by eight days to the data date: ten are left, and
    delivery cannot start before the data date without them."""
    put_off = {
        "actual_start": _at(10),
        "stop": _at(19, 17),
        "resume": _at(28),
        "remaining_duration_minutes": 10 * 480,
        "percent_complete": 50.0,
    }
    schedule = _buffered(**put_off)
    found = compute_margin(schedule, compute_cpm(schedule))
    assert (found.total_margin_days, found.effective_margin_days) == (10.0, 10.0)


@pytest.mark.parametrize(
    ("margin", "left"),
    [
        ({"percent_complete": 50.0}, 10.0),  # half used, and no start on record
        ({"percent_complete": 50.0, "actual_start": _at(10)}, 10.0),  # no remaining, no Stop
        (
            {"percent_complete": 99.0, "actual_start": _at(10), "stop": _at(29, 17)},
            0.0,
        ),  # Stop only
        ({"percent_complete": 99.0, "actual_start": _at(10), "resume": _at(30)}, 0.0),
        ({"percent_complete": 100.0}, 0.0),  # reported finished, without dates
    ],
)
def test_what_is_left_is_read_from_whatever_the_file_records(
    margin: dict[str, Any], left: float
) -> None:
    schedule = _buffered(**margin)
    found = compute_margin(schedule, compute_cpm(schedule))
    assert (found.total_margin_days, found.effective_margin_days) == (left, left)


@pytest.mark.parametrize("without", [("stop",), ("resume",), ()])
def test_a_stop_or_a_resume_alone_says_where_the_rest_begins(without: tuple[str, ...]) -> None:
    schedule = _buffered(**{k: v for k, v in _USED.items() if k not in without})
    found = compute_margin(schedule, compute_cpm(schedule))
    assert (found.total_margin_days, found.effective_margin_days) == (2.0, 2.0)
    with_it, bare = deterministic_margin_bounds(schedule, None, frozenset({2}))
    assert with_it - bare == 2 * 480


def test_a_margin_that_overran_protects_no_more_than_the_plan_holds() -> None:
    """Primavera, no Stop: 25 days remaining on a duration of 20. The solver runs the duration, so
    that is what goes, and not five days more."""
    schedule = _buffered(
        actual_start=_at(10), remaining_duration_minutes=25 * 480, percent_complete=10.0
    )
    found = compute_margin(schedule, compute_cpm(schedule))
    assert (found.total_margin_days, found.effective_margin_days) == (25.0, 20.0)


def test_a_finished_margin_without_dates_is_nothing_to_the_risk_bounds_either() -> None:
    schedule = _buffered(percent_complete=100.0)
    with_it, bare = deterministic_margin_bounds(schedule, None, frozenset({2}))
    assert with_it == bare


@pytest.mark.parametrize("how", ["crew", "task calendar", "elapsed"])
def test_a_margin_worked_round_the_clock_ends_on_those_hours(how: str) -> None:
    """Two of four round-the-clock days are left on Saturday at 12:00. Without them the same crew
    delivers from that moment, five days on: Thursday at 12:00, and not Wednesday at 17:00, the end
    of a day shift that nobody here works."""
    clock = Calendar(
        uid=2,
        name="24 h",
        working_minutes_per_day=1440,
        work_weekdays=(0, 1, 2, 3, 4, 5, 6),
        day_segments=((0, 1440),),
    )
    crew = Resource(unique_id=2, name="Crew", calendar_uid=2)

    def around(minutes: int) -> dict[str, Any]:
        if how == "crew":
            return {"resource_assignments": (Assignment(resource_id=2, work_minutes=minutes),)}
        return {"calendar_uid": 2} if how == "task calendar" else {"duration_is_elapsed": True}

    noon = dt.datetime(2027, 1, 16, 12, 0)
    margin = Task(
        unique_id=2,
        name="Schedule Margin",
        duration_minutes=4 * 1440,
        actual_start=noon - dt.timedelta(days=2),
        stop=noon,
        resume=noon,
        remaining_duration_minutes=2 * 1440,
        percent_complete=50.0,
        **around(4 * 1440),
    )
    deliver = Task(unique_id=3, name="Deliver", duration_minutes=5 * 1440, **around(5 * 1440))
    schedule = Schedule(
        name="s",
        project_start=_MONDAY,
        status_date=noon,
        calendars=(Calendar(uid=1), clock),
        resources=(crew,),
        tasks=(margin, deliver),
        relationships=(Relationship(predecessor_id=2, successor_id=3),),
    )
    assert compute_cpm(schedule).timings[3].early_finish_wall == noon + dt.timedelta(days=7)
    spent = compute_cpm(schedule, duration_overrides={2: 0})
    assert spent.timings[2].early_finish_wall == noon
    assert spent.timings[3].early_finish_wall == noon + dt.timedelta(days=5)


def test_an_elapsed_margin_is_counted_in_elapsed_days() -> None:
    schedule = _buffered()
    elapsed = schedule.tasks[1].model_copy(
        update={
            "duration_minutes": 10 * 1440,
            "duration_is_elapsed": True,
            "actual_start": _at(10),
            "stop": _at(10) + dt.timedelta(days=4),
            "resume": _at(10) + dt.timedelta(days=4),
            "remaining_duration_minutes": 6 * 1440,
            "percent_complete": 40.0,
        }
    )
    schedule = schedule.model_copy(
        update={"tasks": (schedule.tasks[0], elapsed, *schedule.tasks[2:])}
    )
    cpm = compute_cpm(schedule)
    assert compute_margin(schedule, cpm).total_margin_days == 6.0
    assert compute_margin_dashboard([("v", schedule, cpm)]).months[0].total_margin_wd == 6.0


def test_a_used_margin_keeps_the_finish_after_the_data_date() -> None:
    """The finish without margin was put back to where the margin had STARTED, two weeks before the
    data date, and the days to go with it."""
    schedule = _buffered(**_USED)
    month = compute_margin_dashboard([("v", schedule, compute_cpm(schedule))]).months[0]
    assert month.zero_margin_finish == _at(32).date().isoformat()  # five days after the 18
    assert month.target_finish == _at(34).date().isoformat()
    assert month.days_to_go > 0
