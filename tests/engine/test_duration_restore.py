"""A changed duration that is put back moves the finish it hid (ADR-0586, stress item S1).

Both what-if surfaces used to rewrite ``duration_minutes`` alone. A crew-driven activity runs its
bookings, whose share of the activity is read from that very field, and a started activity finishes
at Resume + its remaining duration: on both the rewrite moved nothing, and /integrity printed "no
effect" about a cut that had hidden days. Every case here has a twin that must NOT move, so a rule
that simply always reports an effect fails too.

The oracle is the prior version's own CPM: in a pair where only durations changed, undoing the
change IS the prior version.
"""

from __future__ import annotations

import datetime as dt
import gzip
import random
from pathlib import Path

import pytest

from schedule_forensics.engine import change_effects
from schedule_forensics.engine.change_effects import ChangeEffectsReport, compute_change_effects
from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.path_counterfactual import compute_path_counterfactual
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.model.assignment import Assignment, WorkPiece
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship
from schedule_forensics.model.resource import Resource, ResourceType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task, TaskType

DAY = 480
MON = dt.datetime(2026, 1, 5, 8, 0)
THU = dt.datetime(2026, 1, 8, 17, 0)
FRI = dt.datetime(2026, 1, 9, 8, 0)
GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"
SIX_DAY = Calendar(uid=2, name="six-day", work_weekdays=(0, 1, 2, 3, 4, 5))
ROUND_THE_CLOCK = Calendar(
    uid=3, name="24 h", working_minutes_per_day=1440, work_weekdays=(0, 1, 2, 3, 4, 5, 6)
)
CREW = Resource(unique_id=1, name="Six-day crew", calendar_uid=2)
OTHER = Resource(unique_id=2, name="Night crew", calendar_uid=3)
CRANE = Resource(unique_id=9, name="Crane hire", type=ResourceType.MATERIAL)


def _schedule(a: Task, rival_days: int, *, status: dt.datetime | None = None) -> Schedule:
    """A (UID 1) and a rival B (UID 2) both drive C (UID 3), the target."""
    return Schedule(
        name="v",
        source_file="v.xml",
        project_start=MON,
        status_date=status,
        calendars=(Calendar(uid=1, name="std"), SIX_DAY, ROUND_THE_CLOCK),
        resources=(CREW, OTHER, CRANE),
        tasks=(
            a,
            Task(unique_id=2, name="B", duration_minutes=rival_days * DAY),
            Task(unique_id=3, name="C", duration_minutes=2 * DAY),
        ),
        relationships=(
            Relationship(predecessor_id=1, successor_id=3),
            Relationship(predecessor_id=2, successor_id=3),
        ),
    )


def _a(days: int, *, crew: bool, started: bool, crew_id: int = 1, units: float = 1.0) -> Task:
    """A lasts ``days``; a started A has 4 days of actual work behind it."""
    fields: dict[str, object] = {}
    if crew:
        work = round(days * DAY * units)
        fields["resource_assignments"] = (
            Assignment(resource_id=crew_id, work_minutes=work, units=units),
        )
    if started:
        fields |= {
            "actual_start": MON,
            "stop": THU,
            "resume": FRI,
            "remaining_duration_minutes": (days - 4) * DAY,
            "percent_complete": round(400 / days, 2),
        }
    return Task(unique_id=1, name="A", duration_minutes=days * DAY, **fields)


def _effects(prior: Schedule, current: Schedule, target: int = 3) -> ChangeEffectsReport:
    report = compute_change_effects(prior, current, target_uid=target)
    assert report is not None
    assert [e.kind for e in report.per_change] == ["duration_restored"]
    return report


def _hidden_minutes(prior: Schedule, current: Schedule, target: int = 3) -> int:
    was, now = compute_cpm(prior).timings[target], compute_cpm(current).timings[target]
    return was.early_finish - now.early_finish


STATES = [
    pytest.param(False, False, id="unstarted"),
    pytest.param(True, False, id="unstarted-crew"),
    pytest.param(False, True, id="started"),
    pytest.param(True, True, id="started-crew"),
]


@pytest.mark.parametrize(("crew", "started"), STATES)
def test_a_cut_on_the_driving_activity_shows_the_days_it_hid(crew: bool, started: bool) -> None:
    prior = _schedule(_a(12, crew=crew, started=started), 2)
    current = _schedule(_a(6, crew=crew, started=started), 2)
    hidden = _hidden_minutes(prior, current)
    assert hidden >= 5 * DAY  # the pair really hides a slip
    report = _effects(prior, current)
    assert report.per_change[0].target_finish_delta_minutes == hidden
    assert report.per_change[0].project_finish_delta_minutes == hidden
    assert report.aggregate_target_finish_delta_minutes == hidden


@pytest.mark.parametrize(("crew", "started"), STATES)
def test_the_same_cut_with_float_to_spare_still_reads_no_effect(crew: bool, started: bool) -> None:
    prior = _schedule(_a(12, crew=crew, started=started), 20)
    current = _schedule(_a(6, crew=crew, started=started), 20)
    assert _hidden_minutes(prior, current) == 0
    report = _effects(prior, current)
    assert report.per_change[0].target_finish_delta_minutes == 0
    assert report.aggregate_project_finish_delta_minutes == 0
    # ... although the activity itself did move
    own = _effects(prior, current, target=1).per_change[0].target_finish_delta_minutes
    assert own == _hidden_minutes(prior, current, target=1) > 0


@pytest.mark.parametrize(("crew", "started"), STATES)
def test_the_path_what_if_reads_the_same_days(crew: bool, started: bool) -> None:
    prior = _schedule(_a(12, crew=crew, started=started), 8)
    current = _schedule(_a(6, crew=crew, started=started), 8)
    before, after = compute_cpm(prior), compute_cpm(current)
    what_if = compute_path_counterfactual(prior, current, before, after, target_uid=3)
    assert what_if is not None and [r.uid for r in what_if.reverted] == [1]
    hidden = round(_hidden_minutes(prior, current) / DAY)
    assert hidden > 0
    assert (what_if.finish_delta_days, what_if.target_delta_days) == (hidden, hidden)


def test_a_cut_made_by_doubling_the_crew_goes_back_to_the_old_crew_size() -> None:
    prior = _schedule(_a(12, crew=True, started=False), 2)
    task = _a(6, crew=True, started=False, units=2.0)  # the same 96 hours, two people
    current = _schedule(task, 2)
    assert task.resource_assignments[0].work_minutes == 12 * DAY
    hidden = _hidden_minutes(prior, current)
    assert _effects(prior, current).per_change[0].target_finish_delta_minutes == hidden > 0


@pytest.mark.parametrize("started", [False, True])
def test_a_crew_swap_is_not_charged_to_the_duration(started: bool) -> None:
    """The present crew keeps its share of the activity: 24 days' work on ITS calendar, not
    on that of the crew that left. (The round-the-clock crew's day is 1,440 minutes long.)"""
    prior = _schedule(_a(24, crew=True, started=started), 2)
    current = _schedule(_a(6, crew=True, started=started, crew_id=2), 2)
    same_crew_uncut = _schedule(_a(24, crew=True, started=started, crew_id=2), 2)
    want = _hidden_minutes(same_crew_uncut, current)
    assert 0 < want < _hidden_minutes(prior, current)
    assert _effects(prior, current).per_change[0].target_finish_delta_minutes == want


def test_a_raise_that_was_worked_is_undone_only_down_to_the_work_done() -> None:
    """A was planned at 5 days, has worked 8 and has 4 left. Undoing the raise takes the 4 days
    that are left; the 8 that were worked are a record, and the row says that they stay."""
    prior = _schedule(Task(unique_id=1, name="A", duration_minutes=5 * DAY), 2)
    worked = Task(
        unique_id=1,
        name="A",
        duration_minutes=12 * DAY,
        actual_start=MON,
        stop=dt.datetime(2026, 1, 14, 17, 0),
        resume=dt.datetime(2026, 1, 15, 8, 0),
        remaining_duration_minutes=4 * DAY,
        percent_complete=66.0,
    )
    row = _effects(prior, _schedule(worked, 2)).per_change[0]
    assert row.target_finish_delta_minutes == -4 * DAY
    assert row.label == "restore UID 1 duration (raised 12→5 wd; 8 wd already worked are kept)"
    # planned at exactly the 8 days that were worked: the same end, and nothing to hold back
    eight = _schedule(Task(unique_id=1, name="A", duration_minutes=8 * DAY), 2)
    row = _effects(eight, _schedule(worked, 2)).per_change[0]
    assert row.target_finish_delta_minutes == -4 * DAY
    assert row.label == "restore UID 1 duration (raised 12→8 wd)"
    # planned at 9 days, the same 8 are done and one is left: nothing is held back, or claimed so
    nine = _schedule(Task(unique_id=1, name="A", duration_minutes=9 * DAY), 2)
    row = _effects(nine, _schedule(worked, 2)).per_change[0]
    assert row.target_finish_delta_minutes == -3 * DAY
    assert row.label == "restore UID 1 duration (raised 12→9 wd)"


def test_with_nothing_left_the_activity_ends_at_its_recorded_stop() -> None:
    """The 4 days that are left were put off to 26 January. Undoing the raise takes them away, and
    the activity ends where its work stopped (14 January), not where the rest would have resumed."""
    stop = dt.datetime(2026, 1, 14, 17, 0)
    for crew in (False, True):
        worked = _a(12, crew=crew, started=False).model_copy(
            update={
                "actual_start": MON,
                "stop": stop,
                "resume": dt.datetime(2026, 1, 26, 8, 0),
                "remaining_duration_minutes": 4 * DAY,
                "percent_complete": 66.0,
            }
        )
        current = _schedule(worked, 2)
        ends_at_stop = 8 * DAY  # Monday 5 to Wednesday 14 January is eight working days
        now = compute_cpm(current).timings[1].early_finish
        assert now == 19 * DAY if not crew else now > ends_at_stop
        for planned in (5, 8):  # less than the 8 days that were worked, and exactly them
            prior = _schedule(_a(planned, crew=crew, started=False), 2)
            assert _undone(prior, current, target=1) == ends_at_stop - now


@pytest.mark.parametrize("out_of_sequence", [False, True])
@pytest.mark.parametrize("recorded_left", [None, 0])
def test_a_cut_that_left_nothing_to_do_gives_its_days_back(
    recorded_left: int | None, out_of_sequence: bool
) -> None:
    """99 % complete with nothing recorded as left: 4 of 10 planned days, and the other 6 cut. The
    solver reads such an activity in two ways, by whether its logic start has passed its record."""
    at_99 = Task(
        unique_id=1,
        name="A",
        duration_minutes=4 * DAY,
        actual_start=MON,
        stop=THU,
        resume=THU,
        remaining_duration_minutes=recorded_left,
        percent_complete=99.0,
    )
    late = Relationship(predecessor_id=2, successor_id=1)
    versions = []
    for a in (Task(unique_id=1, name="A", duration_minutes=10 * DAY), at_99):
        version = _schedule(a, 7)
        if out_of_sequence:  # B, a week and two days long, was to come first
            version = version.model_copy(update={"relationships": (late,)})
        versions.append(version)
    row = _effects(versions[0], versions[1], target=1).per_change[0]
    assert row.target_finish_delta_minutes == 6 * DAY


def test_a_raise_that_was_worked_in_full_changes_nothing() -> None:
    worked = _a(12, crew=False, started=False).model_copy(
        update={"actual_start": MON, "stop": THU, "resume": THU, "percent_complete": 99.0}
    )
    row = _effects(_schedule(_a(5, crew=False, started=False), 2), _schedule(worked, 2))
    assert row.per_change[0].target_finish_delta_minutes == 0
    assert "12 wd already worked are kept" in row.per_change[0].label


def test_a_file_without_stop_and_resume_holds_the_work_done_on_a_crew_too() -> None:
    """A Primavera file records the remaining duration and no Stop: 8 of 12 days are done, 5 were
    planned. The activity ends after its 8 days, on its crew's calendar."""
    worked = _a(12, crew=True, started=False).model_copy(
        update={
            "actual_start": MON,
            "remaining_duration_minutes": 4 * DAY,
            "percent_complete": 66.0,
        }
    )
    eight = _schedule(_a(8, crew=True, started=False), 2)
    current = _schedule(worked, 2)
    row = _effects(_schedule(_a(5, crew=True, started=False), 2), current, target=1)
    want = _hidden_minutes(eight, current, target=1)
    assert row.per_change[0].target_finish_delta_minutes == want < 0


@pytest.mark.parametrize("same_crew", [True, False])
def test_a_pause_that_is_over_is_not_waited_out_again(same_crew: bool) -> None:
    """A worked two days, paused a week and has gone on since. Its rest was cut from 8 days to 2;
    giving the 6 days back must not bring the week's pause back with them."""
    pieces = (
        WorkPiece(start=MON, finish=dt.datetime(2026, 1, 6, 17, 0), work_minutes=2 * DAY),
        WorkPiece(
            start=dt.datetime(2026, 1, 14, 8, 0),
            finish=dt.datetime(2026, 1, 17, 17, 0),
            work_minutes=4 * DAY,
        ),
    )

    def version(days: int, crew_id: int) -> Schedule:
        task = _a(days, crew=True, started=True, crew_id=crew_id)
        booking = task.resource_assignments[0].model_copy(update={"work_pieces": pieces})
        paused = {
            "resource_assignments": (booking,),
            "stop": dt.datetime(2026, 1, 15, 17, 0),
            "resume": dt.datetime(2026, 1, 16, 8, 0),
        }
        return _schedule(task.model_copy(update=paused), 2)

    prior, current = version(12, 1 if same_crew else 2), version(6, 1)
    # the crew works Friday and Saturday now (to 17 January); six more of its days end on the 24th
    ends = compute_cpm(current).timings[1].early_finish
    row = _effects(prior, current, target=1).per_change[0]
    assert ends == 10 * DAY and row.target_finish_delta_minutes == 5 * DAY


def test_a_finished_activity_is_never_reopened() -> None:
    done: dict[str, object] = {
        "percent_complete": 100.0,
        "actual_start": MON,
        "actual_finish": THU,
        "stop": THU,
        "resume": THU,
        "remaining_duration_minutes": 0,
    }
    prior = _schedule(_a(12, crew=True, started=False), 2)
    current = _schedule(Task(unique_id=1, name="A", duration_minutes=4 * DAY, **done), 2)
    assert _effects(prior, current).per_change[0].target_finish_delta_minutes == 0


def test_a_material_booking_keeps_the_window_the_file_recorded_for_it() -> None:
    """The crane stands for ten working days in both versions, so cutting the crew's work from nine
    days to five moved nothing, and undoing it moves nothing (Large_Test_File UID 5311's shape)."""

    def crew_and_crane(days: int, crane_until: dt.datetime) -> Schedule:
        crane = Assignment(resource_id=9, work_minutes=60, start=MON, finish=crane_until)
        task = _a(days, crew=True, started=False)
        bookings = (*task.resource_assignments, crane)
        return _schedule(task.model_copy(update={"resource_assignments": bookings}), 2)

    ten_days, six_days = dt.datetime(2026, 1, 16, 17, 0), dt.datetime(2026, 1, 12, 17, 0)
    prior, current = crew_and_crane(9, ten_days), crew_and_crane(5, ten_days)
    assert _hidden_minutes(prior, current) == 0
    assert _effects(prior, current).per_change[0].target_finish_delta_minutes == 0
    # sent home with the crew, it hid days, and they come back
    current = crew_and_crane(5, six_days)
    hidden = _hidden_minutes(prior, current)
    assert _effects(prior, current).per_change[0].target_finish_delta_minutes == hidden > 0


def test_a_restored_crew_does_not_turn_another_crews_shift_into_a_split() -> None:
    """One crew pauses while the other works through: that is no split of the activity. The windows
    that say so belong to the current version (Large_Test_File2 UID 5308: with the prior's windows
    put back, undoing a RAISE moved the finish out)."""

    def two_crews(days: int, week: int) -> Schedule:
        at = lambda day, hour: MON + dt.timedelta(days=7 * week + day, hours=hour - 8)  # noqa: E731
        paused = Assignment(
            resource_id=1,
            work_minutes=days * DAY,
            start=at(0, 8),
            finish=at(9, 17),
            work_pieces=(
                WorkPiece(start=at(0, 8), finish=at(0, 17), work_minutes=DAY),
                WorkPiece(start=at(8, 8), finish=at(9, 17), work_minutes=2 * DAY),
            ),
        )
        steady = Assignment(
            resource_id=2, work_minutes=days * DAY, start=at(0, 8), finish=at(9, 17)
        )
        return _schedule(
            Task(
                unique_id=1,
                name="A",
                duration_minutes=days * DAY,
                task_type=TaskType.FIXED_WORK,
                resource_assignments=(paused, steady),
            ),
            2,
        )

    prior, current = two_crews(8, 0), two_crews(12, 6)
    undone = _effects(prior, current).per_change[0].target_finish_delta_minutes
    assert undone == _hidden_minutes(prior, current) < 0


def _undone(prior: Schedule, current: Schedule, target: int = 3) -> int:
    return _effects(prior, current, target).per_change[0].target_finish_delta_minutes


def test_the_aggregate_and_the_path_what_if_carry_a_changed_crews_duration() -> None:
    """A changed crew's duration goes back through the solver's override and not through a task
    field, so "all changes together" and the path what-if have to carry the override as well."""
    link = Relationship(predecessor_id=4, successor_id=3)

    def version(days: int, crew_id: int, *, linked: bool) -> Schedule:
        base = _schedule(_a(days, crew=True, started=False, crew_id=crew_id), 2)
        return base.model_copy(
            update={
                "tasks": (*base.tasks, Task(unique_id=4, name="D", duration_minutes=30 * DAY)),
                "relationships": (*base.relationships, *((link,) if linked else ())),
            }
        )

    current = version(6, 2, linked=False)
    before, after = version(60, 1, linked=False), version(60, 1, linked=True)
    alone = version(60, 2, linked=False)  # the oracle: the present crew, the old duration
    want = _hidden_minutes(alone, current)
    assert want > 10 * DAY
    report = _effects(before, current)
    assert report.per_change[0].target_finish_delta_minutes == want
    assert report.aggregate_target_finish_delta_minutes == want
    # with a removed link beside it, the aggregate is both: here the link's 30 days drive C
    both = compute_change_effects(after, current, target_uid=3)
    assert both is not None and {e.kind for e in both.per_change} == {
        "duration_restored",
        "logic_restored",
    }
    together = _hidden_minutes(version(60, 2, linked=True), current)
    assert both.aggregate_target_finish_delta_minutes == together > want
    what_if = compute_path_counterfactual(
        before, current, compute_cpm(before), compute_cpm(current), target_uid=3
    )
    assert what_if is not None and what_if.target_delta_days == round(want / DAY)


def test_a_change_past_the_cap_stays_out_of_the_aggregate(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(change_effects, "_MAX_CHANGE_EFFECTS", 0)
    prior = _schedule(_a(60, crew=True, started=False), 2)
    current = _schedule(_a(6, crew=True, started=False, crew_id=2), 2)
    report = compute_change_effects(prior, current, target_uid=3)
    assert report is not None and report.skipped_capped == 1
    assert report.aggregate_target_finish_delta_minutes == 0


ELAPSED_DAY = 1440


@pytest.mark.parametrize("crew", [False, True])
@pytest.mark.parametrize("started", [False, True])
@pytest.mark.parametrize("was_elapsed", [False, True])
def test_a_duration_changed_between_clocks_goes_back_on_its_own_clock(
    was_elapsed: bool, started: bool, crew: bool
) -> None:
    """12 working days became 3 elapsed ones, or 12 elapsed days became 3 working ones; a third of
    the activity was done in either."""

    def version(days: int, elapsed: bool) -> Schedule:
        minutes = days * (ELAPSED_DAY if elapsed else DAY)
        task = _a(days, crew=crew, started=False)
        fields: dict[str, object] = {"duration_minutes": minutes, "duration_is_elapsed": elapsed}
        if started:
            fields |= {
                "actual_start": MON,
                "stop": THU,
                "resume": FRI,
                "remaining_duration_minutes": minutes * 2 // 3,
                "percent_complete": 33.0,
            }
        return _schedule(task.model_copy(update=fields), 2)

    prior, current = version(12, was_elapsed), version(3, not was_elapsed)
    assert _undone(prior, current) == _hidden_minutes(prior, current) != 0


def test_a_milestone_that_was_an_activity_gets_its_days_back_on_its_new_crew() -> None:
    prior = _schedule(_a(12, crew=False, started=False), 2)
    booked = Assignment(resource_id=1, work_minutes=DAY)
    now = Task(unique_id=1, name="A", duration_minutes=0, resource_assignments=(booked,))
    same_length = _schedule(_a(12, crew=True, started=False), 2)
    current = _schedule(now, 2)
    assert _undone(prior, current) == _hidden_minutes(same_length, current) > 5 * DAY
    # so does one whose crew stood there without any hours, as an owner's name does
    owner = booked.model_copy(update={"work_minutes": 0, "units": 0.0})
    named = _schedule(now.model_copy(update={"resource_assignments": (owner,)}), 2)
    assert _undone(prior, named) == _hidden_minutes(same_length, named)
    # and from a duration on another clock, where a share of nothing cannot be taken
    elapsed = Task(
        unique_id=1, name="A", duration_minutes=12 * ELAPSED_DAY, duration_is_elapsed=True
    )
    prior = _schedule(elapsed, 2)
    assert _undone(prior, current) == _hidden_minutes(prior, current) > 5 * DAY


@pytest.mark.parametrize("crew", [False, True])
def test_an_activity_reported_complete_without_a_finish_is_left_alone_too(crew: bool) -> None:
    done = _a(6, crew=crew, started=False).model_copy(
        update={"percent_complete": 100.0, "actual_start": MON}
    )
    for days in (12, 3):
        prior = _schedule(_a(days, crew=False, started=False), 2)
        assert _undone(prior, _schedule(done, 2), target=1) == 0


@pytest.mark.parametrize("kept", ["stop", "resume"])
def test_one_of_stop_and_resume_is_enough_to_place_the_work_that_is_left(kept: str) -> None:
    def version(days: int) -> Schedule:
        task = _a(days, crew=True, started=True)
        return _schedule(task.model_copy(update={"stop": None, "resume": None, kept: FRI}), 2)

    assert _undone(version(12), version(6)) == _hidden_minutes(version(12), version(6)) > 0
    # planned at less than the four days done, it ends at that one recorded instant
    three = _schedule(_a(3, crew=True, started=False), 2)
    current = version(6)
    ended = compute_cpm(current).timings[1].early_finish - 4 * DAY
    assert _undone(three, current, target=1) == -ended


def test_a_file_that_states_no_remaining_is_read_by_its_percentage() -> None:
    """6 days, half done, no Stop and no remaining on record: the 3 days done stay."""
    half = Task(
        unique_id=1, name="A", duration_minutes=6 * DAY, actual_start=MON, percent_complete=50.0
    )
    prior = _schedule(Task(unique_id=1, name="A", duration_minutes=2 * DAY), 2)
    row = _effects(prior, _schedule(half, 2), target=1).per_change[0]
    assert row.target_finish_delta_minutes == -3 * DAY
    assert "; 3 wd already worked are kept)" in row.label


def test_a_restored_booking_delay_is_measured_and_said() -> None:
    """Hard_File UID 398's shape: a second crew, on for part of the activity, used to start late.
    By MS Project's own dates the earlier version ran longer although its duration is the smaller
    number, so undoing the RAISE moves the finish out, and the row says why."""

    def version(duration: int, delay: int) -> Schedule:
        crews = (
            Assignment(resource_id=1, work_minutes=2 * DAY),
            Assignment(resource_id=2, work_minutes=2 * DAY, leveling_delay_minutes=delay),
        )
        task = Task(unique_id=1, name="A", duration_minutes=duration, resource_assignments=crews)
        return _schedule(task, 1)

    prior, current = version(3 * DAY, 3 * ELAPSED_DAY), version(4 * DAY, 0)
    row = _effects(prior, current).per_change[0]
    assert row.target_finish_delta_minutes == _hidden_minutes(prior, current) > 0
    assert row.label.endswith("; with its crew's leveling delay as it was)")
    # with nothing left the whole activity is run again, its delay included, and it is said too
    (task, *others) = current.tasks
    ran = {"actual_start": MON, "stop": THU, "resume": THU, "percent_complete": 99.0}
    done = current.model_copy(update={"tasks": (task.model_copy(update=ran), *others)})
    assert "leveling" in _effects(version(5 * DAY, 3 * ELAPSED_DAY), done).per_change[0].label
    # no delay changed: nothing to say
    unchanged = _effects(version(3 * DAY, 0), current).per_change[0]
    assert "leveling" not in unchanged.label


def test_a_booking_the_prior_file_cannot_size_keeps_its_present_share() -> None:
    """Another way of planning the activity, or the same crew booked twice: the earlier hours are
    not this booking's, so the twelve days are the present crew's twelve days."""
    current = _schedule(_a(6, crew=True, started=False), 2)
    want = _hidden_minutes(_schedule(_a(12, crew=True, started=False), 2), current)
    booking = Assignment(resource_id=1, work_minutes=2 * DAY)
    for other in (
        {"task_type": TaskType.FIXED_DURATION, "resource_assignments": (booking,)},
        {"resource_assignments": (booking, booking)},
    ):
        prior = _schedule(_a(12, crew=False, started=False).model_copy(update=other), 2)
        assert _undone(prior, current) == want > 0


def test_a_resource_is_told_from_a_crew_by_the_current_versions_list() -> None:
    crane = Assignment(resource_id=9, work_minutes=60, start=MON, finish=THU)
    long_crane = crane.model_copy(update={"finish": dt.datetime(2026, 1, 23, 17, 0)})

    def version(days: int, booking: Assignment) -> Schedule:
        task = Task(
            unique_id=1, name="A", duration_minutes=days * DAY, resource_assignments=(booking,)
        )
        return _schedule(task, 1)

    prior, current = version(5, long_crane), version(3, crane)
    want = _hidden_minutes(prior, current)
    unlisted = prior.model_copy(update={"resources": ()})
    assert _undone(prior, current) == _undone(unlisted, current) == want > 10 * DAY
    rival = Task(unique_id=2, name="B", duration_minutes=6 * DAY)
    unlisted, current = (
        v.model_copy(update={"tasks": (v.tasks[0], rival, v.tasks[2])}) for v in (unlisted, current)
    )
    what_if = compute_path_counterfactual(
        unlisted, current, compute_cpm(prior), compute_cpm(current), target_uid=3
    )
    assert what_if is not None and what_if.target_delta_days == round(
        _hidden_minutes(prior, current) / DAY
    )


def test_a_pause_that_is_still_ahead_is_kept() -> None:
    """The crew stops from the 17th to the 25th, after the restart: that pause is part of the plan
    in both versions and stays in the restored one."""
    pieces = (
        WorkPiece(start=MON, finish=dt.datetime(2026, 1, 16, 17, 0), work_minutes=5 * DAY),
        WorkPiece(
            start=dt.datetime(2026, 1, 26, 8, 0),
            finish=dt.datetime(2026, 1, 28, 17, 0),
            work_minutes=3 * DAY,
        ),
    )

    def version(days: int, *, paused: bool = True) -> Schedule:
        task = _a(days, crew=True, started=True)
        booking = task.resource_assignments[0]
        if paused:
            booking = booking.model_copy(update={"work_pieces": pieces})
        return _schedule(task.model_copy(update={"resource_assignments": (booking,)}), 2)

    prior, current = version(16), version(8)
    paused = compute_cpm(prior).timings[1].early_finish
    assert paused > compute_cpm(version(16, paused=False)).timings[1].early_finish
    assert _undone(prior, current, target=1) == _hidden_minutes(prior, current, target=1) > 0


def _paused(
    days: int, crew_id: int, pieces: tuple[WorkPiece, ...], *, left: int, restart: dt.datetime
) -> Schedule:
    task = _a(days, crew=True, started=False, crew_id=crew_id)
    booking = task.resource_assignments[0].model_copy(update={"work_pieces": pieces})
    progress = {
        "resource_assignments": (booking,),
        "actual_start": MON,
        "stop": restart,
        "resume": restart,
        "remaining_duration_minutes": left * DAY,
        "percent_complete": min(99.0, 100.0 * (days - left) / days),
    }
    return _schedule(task.model_copy(update=progress), 1)


def _run(first: dt.datetime, days: int) -> WorkPiece:
    return WorkPiece(
        start=first,
        finish=(first + dt.timedelta(days=days - 1)).replace(hour=17),
        work_minutes=days * DAY,
    )


@pytest.mark.parametrize("prior_crew", [1, 2])
def test_a_pause_stays_where_the_work_before_it_ends(prior_crew: int) -> None:
    """Two days' work, a week's pause, then the rest. The solver tells a pause that is over from
    one ahead by the work done, and so does the restored activity: it is neither waited out twice
    nor lost."""
    second = dt.datetime(2026, 1, 14, 8, 0)  # a Wednesday; the crew works Monday to Saturday
    # over: two days done, and the work resumes with the second piece. 4 days were 12
    over = (_run(MON, 2), _run(second, 2))
    prior = _schedule(_a(12, crew=True, started=False, crew_id=prior_crew), 1)
    current = _paused(4, 1, over, left=2, restart=second)
    assert compute_cpm(current).timings[1].early_finish == 9 * DAY  # Thursday the 15th
    assert _undone(prior, current, target=1) == 6 * DAY  # Friday the 23rd
    # ahead: one day done of 8, the pause still to come. Undone to 6 days, 4 follow the pause
    ahead = (_run(MON, 2), _run(second, 6))
    prior = _schedule(_a(6, crew=True, started=False, crew_id=prior_crew), 1)
    current = _paused(8, 1, ahead, left=7, restart=dt.datetime(2026, 1, 6, 8, 0))
    now = compute_cpm(current).timings[1].early_finish
    assert now > 10 * DAY  # the pause is in it
    assert _undone(prior, current, target=1) == -2 * DAY
    # undone to the two days before it, the pause is gone with the work behind it
    prior = _schedule(_a(2, crew=True, started=False, crew_id=prior_crew), 1)
    assert _undone(prior, current, target=1) == 2 * DAY - now


@pytest.mark.parametrize("prior_crew", [1, 2])
def test_a_pause_in_an_activity_with_nothing_left_is_counted_in_both_versions(
    prior_crew: int,
) -> None:
    second = dt.datetime(2026, 1, 14, 8, 0)
    current = _paused(4, 1, (_run(MON, 2), _run(second, 2)), left=0, restart=THU)
    prior = _schedule(_a(6, crew=True, started=False, crew_id=prior_crew), 1)
    assert compute_cpm(current).timings[1].early_finish == 10 * DAY  # Friday the 16th
    # two more days of the crew, Saturday and Monday: one on the project's five-day axis
    assert _undone(prior, current, target=1) == DAY


@pytest.mark.parametrize("started", [False, True])
@pytest.mark.parametrize("was_elapsed", [False, True])
def test_a_new_crew_works_through_a_duration_that_was_on_another_clock(
    was_elapsed: bool, started: bool
) -> None:
    def version(days: int, elapsed: bool, crew_id: int) -> Schedule:
        minutes = days * (ELAPSED_DAY if elapsed else DAY)
        progress: dict[str, object] = {}
        if started:  # a quarter of it is done
            progress = {
                "actual_start": MON,
                "stop": THU,
                "resume": FRI,
                "remaining_duration_minutes": minutes * 3 // 4,
                "percent_complete": 25.0,
            }
        task = Task(
            unique_id=1,
            name="A",
            duration_minutes=minutes,
            duration_is_elapsed=elapsed,
            resource_assignments=(Assignment(resource_id=crew_id, work_minutes=minutes),),
            **progress,
        )
        return _schedule(task, 2)

    current = version(4, not was_elapsed, 2)
    for days in (20, 2):  # a cut and a raise
        want = _hidden_minutes(version(days, was_elapsed, 2), current)
        assert _undone(version(days, was_elapsed, 1), current) == want
        assert want > 0 or days == 2  # a short raise can end under the rival activity


@pytest.mark.parametrize("kind", [ConstraintType.MFO, ConstraintType.MSO])
def test_a_pinned_activity_with_nothing_left_gets_its_days_after_its_predecessor(
    kind: ConstraintType,
) -> None:
    """A Must date places the start by the duration. A was cut from 9 days to the one it has worked,
    and its predecessor B is still running: the 8 days are work to do after B."""

    def version(days: int, left: int) -> Schedule:
        task = Task(
            unique_id=1,
            name="A",
            duration_minutes=days * DAY,
            actual_start=MON,
            stop=MON.replace(hour=17),
            resume=MON.replace(hour=17),
            remaining_duration_minutes=left * DAY,
            percent_complete=99.0,
            constraint_type=kind,
            constraint_date=dt.datetime(2026, 1, 9, 17, 0),
        )
        late = Relationship(predecessor_id=2, successor_id=1)
        return _schedule(task, 6).model_copy(update={"relationships": (late,)})

    current = version(1, 0)
    assert _undone(version(9, 8), current, target=1) == 8 * DAY
    assert _hidden_minutes(version(1, 8), current, target=1) == 8 * DAY  # by the solver itself


def test_a_must_date_taken_off_with_the_days_comes_back_with_them() -> None:
    """The cut from 9 days to the one worked, and the Must-Finish-On date taken off with it. All
    changes together are the prior version again, whose 8 days left follow B."""
    late = (Relationship(predecessor_id=2, successor_id=1),)
    pin = {
        "constraint_type": ConstraintType.MFO,
        "constraint_date": dt.datetime(2026, 1, 9, 17, 0),
    }
    record = {
        "actual_start": MON,
        "stop": MON.replace(hour=17),
        "resume": MON.replace(hour=17),
        "percent_complete": 99.0,
    }
    nine, one = (
        Task(unique_id=1, name="A", duration_minutes=days * DAY, **record) for days in (9, 1)
    )
    left = {"remaining_duration_minutes": 8 * DAY, **pin}
    prior, current = (
        _schedule(task, 6).model_copy(update={"relationships": late})
        for task in (
            nine.model_copy(update=left),
            one.model_copy(update={"remaining_duration_minutes": 0}),
        )
    )
    report = compute_change_effects(prior, current, target_uid=1)
    assert report is not None and len(report.per_change) == 2
    assert report.aggregate_target_finish_delta_minutes == _hidden_minutes(prior, current, target=1)


def test_a_pinned_activity_that_changed_clocks_is_run_whole() -> None:
    """Nothing left of 9 elapsed days, planned at 4 working ones and pinned to finish on 9
    January: all of the 4 days are done, and they end earlier than the 9 did."""
    pin = {
        "constraint_type": ConstraintType.MFO,
        "constraint_date": dt.datetime(2026, 1, 9, 17, 0),
    }
    record = {"actual_start": MON, "stop": THU, "resume": THU, "percent_complete": 99.0}

    def version(minutes: int, elapsed: bool) -> Schedule:
        return _schedule(
            Task(
                unique_id=1,
                name="A",
                duration_minutes=minutes,
                duration_is_elapsed=elapsed,
                remaining_duration_minutes=0,
                **record,
                **pin,
            ),
            1,
        )

    prior, current = version(4 * DAY, False), version(9 * ELAPSED_DAY, True)
    assert _undone(prior, current, target=1) == _hidden_minutes(prior, current, target=1) < 0


def test_elapsed_work_that_is_kept_is_counted_in_elapsed_days() -> None:
    worked = Task(
        unique_id=1,
        name="A",
        duration_minutes=4 * ELAPSED_DAY,
        duration_is_elapsed=True,
        actual_start=MON,
        stop=MON + dt.timedelta(days=2),
        resume=MON + dt.timedelta(days=2),
        remaining_duration_minutes=2 * ELAPSED_DAY,
        percent_complete=50.0,
    )
    planned = Task(unique_id=1, name="A", duration_minutes=ELAPSED_DAY, duration_is_elapsed=True)
    row = _effects(_schedule(planned, 1), _schedule(worked, 1), target=1).per_change[0]
    assert row.target_finish_delta_minutes == -2 * DAY
    assert row.label.endswith("; 2 elapsed days already worked are kept)")


def test_work_in_place_of_a_milestone_on_another_clock_has_no_share_to_keep() -> None:
    """The prior version had a zero-day elapsed row there: nothing is a share of nothing."""
    planned = Task(unique_id=1, name="A", duration_minutes=0, duration_is_elapsed=True)
    done = _a(4, crew=True, started=False).model_copy(
        update={"actual_start": MON, "stop": THU, "resume": THU, "percent_complete": 99.0}
    )
    assert _undone(_schedule(planned, 1), _schedule(done, 1), target=1) == -4 * DAY


def test_a_new_crew_with_nothing_left_keeps_its_share_of_the_restored_days() -> None:
    """99 % complete, nothing left, on a crew that took over: the days cut are that crew's days."""

    def version(days: int, crew_id: int) -> Schedule:
        progress = {
            "actual_start": MON,
            "stop": THU,
            "resume": THU,
            "remaining_duration_minutes": 0,
            "percent_complete": 99.0,
        }
        task = _a(days, crew=True, started=False, crew_id=crew_id)
        return _schedule(task.model_copy(update=progress), 1)

    uncut, current = version(16, 1), version(4, 1)
    want = _hidden_minutes(uncut, current)
    assert _undone(version(16, 2), current) == want > 5 * DAY


def test_work_done_on_another_clock_is_held_by_its_share() -> None:
    """6 elapsed days, 4 of them done, no Stop: planned at 2 working days. Elapsed and working days
    cannot be compared, so the share done is: two thirds of the 2 days, and nothing is held back."""
    current = _schedule(
        Task(
            unique_id=1,
            name="A",
            duration_minutes=6 * ELAPSED_DAY,
            duration_is_elapsed=True,
            actual_start=MON,
            remaining_duration_minutes=2 * ELAPSED_DAY,
            percent_complete=66.0,
        ),
        1,
    )
    prior = _schedule(Task(unique_id=1, name="A", duration_minutes=2 * DAY), 1)
    row = _effects(prior, current, target=1).per_change[0]
    assert row.target_finish_delta_minutes == _hidden_minutes(prior, current, target=1) < 0
    assert "already worked" not in row.label


def test_the_path_what_if_says_what_it_left_standing() -> None:
    """8 days worked of an activity once planned at 5: raised to 12, then off the critical path."""
    a = Task(
        unique_id=1,
        name="A",
        duration_minutes=9 * DAY,
        actual_start=MON,
        stop=dt.datetime(2026, 1, 14, 17, 0),
        resume=dt.datetime(2026, 1, 15, 8, 0),
        remaining_duration_minutes=DAY,
        percent_complete=88.0,
    )
    prior, current = _schedule(_a(5, crew=False, started=False), 2), _schedule(a, 20)
    what_if = compute_path_counterfactual(
        prior, current, compute_cpm(prior), compute_cpm(current), target_uid=3
    )
    assert what_if is not None
    (reverted,) = what_if.reverted
    assert reverted.note == "8 wd already worked are kept"
    assert reverted.changes == (f"duration raised 9wd → restored 5wd ({reverted.note})",)


@pytest.mark.parametrize("name", ["Hard_File", "Hard_File_updated"])
def test_every_crew_driven_cut_on_the_operators_file_is_measured(name: str) -> None:
    """The stress test's own case: on these two files 36 of the 36 cuts by half that a crew on
    another calendar carries read "no effect". Every booked, unstarted activity is measured."""
    text = gzip.decompress((GOLDEN / "fuse_hardfile" / f"{name}.mspdi.xml.gz").read_bytes())
    prior = parse_mspdi_text(text.decode("utf-8-sig"))
    before = compute_cpm(prior)
    hidden = measured = 0
    for task in prior.tasks:
        uid = task.unique_id
        if task.is_summary or task.actual_start or not task.resource_assignments:
            continue
        if uid not in before.timings or task.duration_minutes < DAY:
            continue
        half = task.model_copy(
            update={
                "duration_minutes": task.duration_minutes // 2,
                "resource_assignments": tuple(
                    a.model_copy(update={"work_minutes": a.work_minutes // 2})
                    for a in task.resource_assignments
                ),
            }
        )
        current = prior.model_copy(
            update={"tasks": tuple(half if t is task else t for t in prior.tasks)}
        )
        after = compute_cpm(current)
        want = before.timings[uid].early_finish - after.timings[uid].early_finish
        report = compute_change_effects(prior, current, after, target_uid=uid)
        assert report is not None
        assert report.per_change[0].target_finish_delta_minutes == want, f"UID {uid}"
        hidden += want >= DAY // 2
        measured += 1
    assert measured > hidden > 50  # cuts that hid half a day or more, and cuts that hid less


def _random_pair(rng: random.Random) -> tuple[Schedule, Schedule]:
    """A version pair in which only durations changed, the way a scheduler changes them: a crew's
    work moves with the duration, a started activity's remaining does, its actual work does not."""
    prior: list[Task] = []
    current: list[Task] = []
    count = rng.randint(4, 8)
    for uid in range(1, count + 1):
        days, crew = rng.randint(3, 15), rng.sample((1, 2), rng.choice((0, 1, 1, 2)))
        done = rng.randint(1, days - 1) if rng.random() < 0.35 else 0
        new = max(1, done + 1, round(days * rng.choice((1, 1, 0.25, 0.5, 0.75, 1.5, 2))))
        units = [rng.choice((0.5, 1.0, 2.0)) for _ in crew]
        delays = [0, rng.choice((0, 240, 960))]
        shares = [1.0, rng.choice((0.25, 0.5))]
        crane_days = rng.randint(1, 12) if rng.random() < 0.2 else 0
        kind = rng.choice((TaskType.FIXED_UNITS, TaskType.FIXED_UNITS, TaskType.FIXED_WORK))
        calendar = rng.choice((None, None, 2))
        records_resume = rng.random() < 0.8
        for total, out in ((days, prior), (new, current)):
            bookings = [
                Assignment(
                    resource_id=resource,
                    work_minutes=round(total * DAY * shares[i] * units[i]),
                    units=units[i],
                    leveling_delay_minutes=delays[i],
                )
                for i, resource in enumerate(crew)
            ]
            if crane_days:
                until = MON + dt.timedelta(days=crane_days)
                bookings.append(Assignment(resource_id=9, work_minutes=60, start=MON, finish=until))
            progress: dict[str, object] = {}
            if done:
                stop = MON + dt.timedelta(days=done // 5 * 7 + done % 5)
                progress = {
                    "actual_start": MON,
                    "remaining_duration_minutes": (total - done) * DAY,
                    "percent_complete": min(99.0, round(100 * done / total, 2)),
                }
                if records_resume:
                    progress |= {"stop": stop, "resume": stop}
            out.append(
                Task(
                    unique_id=uid,
                    name=f"T{uid}",
                    duration_minutes=total * DAY,
                    task_type=kind,
                    calendar_uid=calendar,
                    resource_assignments=tuple(bookings),
                    **progress,
                )
            )
    links = tuple(
        Relationship(
            predecessor_id=rng.randint(1, uid - 1),
            successor_id=uid,
            lag_minutes=rng.choice((0, 0, DAY, -DAY)),
        )
        for uid in range(2, count + 1)
    )
    shell = _schedule(prior[0], 1)
    return (
        shell.model_copy(update={"tasks": tuple(prior), "relationships": links}),
        shell.model_copy(update={"tasks": tuple(current), "relationships": links}),
    )


def test_undoing_every_duration_change_is_the_prior_version_to_the_minute() -> None:
    changed = 0
    for seed in range(300):
        prior, current = _random_pair(random.Random(seed))
        before, after = compute_cpm(prior), compute_cpm(current)
        target = len(prior.tasks)
        report = compute_change_effects(prior, current, after, target_uid=target)
        if report is None:
            continue
        changed += 1
        want = before.timings[target].early_finish - after.timings[target].early_finish
        assert report.aggregate_target_finish_delta_minutes == want, f"seed {seed}"
        project = before.project_finish - after.project_finish
        assert report.aggregate_project_finish_delta_minutes == project, f"seed {seed}"
    assert changed > 250


# ── ADR-0593 (S8): three working days and one elapsed day are the same 1,440 minutes ──────


def _clocked(days: int, *, elapsed: bool) -> Task:
    return Task(
        unique_id=1,
        name="A",
        duration_minutes=days * (1440 if elapsed else DAY),
        duration_is_elapsed=elapsed,
    )


@pytest.mark.parametrize(
    ("was", "now", "hidden", "label", "cell"),
    [
        (
            (3, False),
            (1, True),
            2 * DAY,
            "restore UID 1 duration (changed 1 elapsed day → 3 wd)",
            "was 3 wd → now 1 elapsed day (another clock; 0% complete)",
        ),
        (
            (10, True),
            (3, True),
            5 * DAY,
            "restore UID 1 duration (cut 3 elapsed days → 10 elapsed days)",
            "was 10 elapsed days → now 3 elapsed days (-7 elapsed days removed; 0% complete)",
        ),
        (
            (10, False),
            (4, False),
            6 * DAY,
            "restore UID 1 duration (cut 4→10 wd)",
            "was 10 wd → now 4 wd (-6 wd removed; 0% complete)",
        ),
    ],
)
def test_a_duration_moved_to_another_clock_is_undone_and_told_in_its_own_days(
    was: tuple[int, bool], now: tuple[int, bool], hidden: int, label: str, cell: str
) -> None:
    """Monday 5 January, 08:00. The row was missing where the minutes were equal, and one elapsed
    day read as 3 wd."""
    from schedule_forensics.web.integrity import _ledger_was_now, _was_now

    prior, current = (_schedule(_clocked(d, elapsed=e), 0) for d, e in (was, now))
    truth = compute_cpm(prior).project_finish - compute_cpm(current).project_finish
    assert truth == hidden
    (row,) = [e for e in _effects(prior, current).per_change if e.kind == "duration_restored"]
    assert row.project_finish_delta_minutes == truth
    assert row.label == label and _was_now(row, DAY) == cell
    before, after, _delta, _percent = _ledger_was_now(row, DAY)
    assert f"was {before} → now {after} (" in cell


def test_the_what_if_undoes_a_changed_clock_too() -> None:
    prior, current = (_schedule(_clocked(d, elapsed=e), 2) for d, e in ((3, False), (1, True)))
    result = compute_path_counterfactual(
        prior, current, compute_cpm(prior), compute_cpm(current), target_uid=3
    )
    assert result is not None
    (row,) = [r for r in result.reverted if r.uid == 1]
    assert row.reason == "duration_cut"
    assert row.changes == ("duration changed 1 elapsed day → restored 3wd",)
