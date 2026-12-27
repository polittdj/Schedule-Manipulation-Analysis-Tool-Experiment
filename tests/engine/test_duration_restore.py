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

from schedule_forensics.engine.change_effects import ChangeEffectsReport, compute_change_effects
from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.path_counterfactual import compute_path_counterfactual
from schedule_forensics.importers.mspdi import parse_mspdi_text
from schedule_forensics.model.assignment import Assignment, WorkPiece
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship
from schedule_forensics.model.resource import Resource, ResourceType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import Task, TaskType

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
        row = _effects(_schedule(_a(5, crew=crew, started=False), 2), current, target=1)
        assert row.per_change[0].target_finish_delta_minutes == ends_at_stop - now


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
