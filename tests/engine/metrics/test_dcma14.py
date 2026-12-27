"""DCMA-14 tests — the Acumen golden parity (P2/P5) + synthetic edge cases.

The golden test reproduces `PARITY-TARGETS.md §B` exactly for every check except
High Float, which carries a documented +1 residual (ADR-0012) and is asserted within 1.
"""

from __future__ import annotations

import datetime as dt
import json
from collections.abc import Callable
from pathlib import Path

import pytest

from schedule_forensics.engine.metrics import CheckStatus, compute_bei, compute_dcma14
from schedule_forensics.engine.metrics._common import forty_four_days_min
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship, RelationshipType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task

GOLDEN = Path(__file__).resolve().parents[2] / "fixtures" / "golden"
MON = dt.datetime(2025, 1, 6, 8, 0)
DAY = 480


def _sched(tasks: list[Task], rels: list[Relationship] | None = None, **kw: object) -> Schedule:
    return Schedule(
        name="s", project_start=MON, tasks=tuple(tasks), relationships=tuple(rels or []), **kw
    )


@pytest.mark.parametrize("project", ["Project2", "Project5"])
def test_golden_dcma14_parity(project: str, golden: Callable[[str], Schedule]) -> None:
    case = json.loads((GOLDEN / "project2_5" / "case.json").read_text())[project]
    d = compute_dcma14(golden(project))
    g = case["dcma14"]

    # exact, count-keyed (every check but High Float)
    for key in (
        "DCMA01",
        "DCMA02",
        "DCMA03",
        "DCMA04_SSFF",
        "DCMA04_SF",
        "DCMA05",
        "DCMA07",
        "DCMA08",
        "DCMA09",
        "DCMA10",
        "DCMA11",
    ):
        assert d[key].count == g[key], f"{project} {key}: {d[key].count} != {g[key]}"
    assert round(d["DCMA04_FS"].value) == g["DCMA04_FS_pct"]
    assert d["DCMA12"].status is CheckStatus.PASS  # golden "x" == pass
    assert d["DCMA13"].value == g["DCMA13"]  # CPLI 1.0
    assert d["DCMA14"].value == g["DCMA14"]  # BEI 0.74 / 0.59

    # High Float: documented +1 residual vs Acumen (ADR-0012) — assert within 1, fails either way
    assert abs(d["DCMA06"].count - g["DCMA06"]) <= 1
    assert d["DCMA06"].status is CheckStatus.FAIL


@pytest.mark.parametrize("project", ["Project2", "Project5"])
def test_compute_bei_matches_dcma14_entry(project: str, golden: Callable[[str], Schedule]) -> None:
    # compute_bei is the single source of truth — DCMA-14's entry must equal it exactly.
    sch = golden(project)
    standalone = compute_bei(sch)
    from_dcma = compute_dcma14(sch)["DCMA14"]
    assert standalone == from_dcma


def test_leads_detected() -> None:
    s = _sched(
        [
            Task(unique_id=1, name="A", duration_minutes=DAY),
            Task(unique_id=2, name="B", duration_minutes=DAY),
        ],
        [Relationship(predecessor_id=1, successor_id=2, lag_minutes=-DAY)],
    )
    d = compute_dcma14(s)
    assert d["DCMA02"].count == 1 and d["DCMA02"].status is CheckStatus.FAIL


def test_sf_and_ssff_relationships_incomplete_only() -> None:
    tasks = [Task(unique_id=i, name=f"T{i}", duration_minutes=DAY) for i in (1, 2, 3)]
    rels = [
        Relationship(predecessor_id=1, successor_id=2, type=RelationshipType.SF),
        Relationship(predecessor_id=1, successor_id=3, type=RelationshipType.SS),
    ]
    d = compute_dcma14(_sched(tasks, rels))
    assert d["DCMA04_SF"].count == 1
    assert d["DCMA04_SSFF"].count == 1


def test_negative_float_and_high_float() -> None:
    snlt = MON  # start no later than day 0, but a 3-day predecessor pushes it out -> negative float
    tasks = [
        Task(unique_id=1, name="A", duration_minutes=3 * DAY),
        Task(
            unique_id=2,
            name="B",
            duration_minutes=DAY,
            constraint_type=ConstraintType.SNLT,
            constraint_date=snlt,
        ),
    ]
    d = compute_dcma14(_sched(tasks, [Relationship(predecessor_id=1, successor_id=2)]))
    # the SNLT cap propagates backward, so both the constrained task and its driver go negative
    assert d["DCMA07"].count == 2 and d["DCMA07"].status is CheckStatus.FAIL


def test_high_duration_and_resources() -> None:
    tasks = [
        Task(
            unique_id=1, name="long", duration_minutes=50 * DAY, baseline_duration_minutes=50 * DAY
        ),
        Task(unique_id=2, name="short", duration_minutes=DAY),
    ]
    d = compute_dcma14(_sched(tasks))
    assert d["DCMA08"].count == 1  # task 1 baseline duration > 44d
    assert d["DCMA10"].count == 2  # neither has a resource assigned


def test_invalid_dates_actual_after_status() -> None:
    status = dt.datetime(2025, 1, 10, 17, 0)
    future = dt.datetime(2025, 1, 20, 17, 0)
    tasks = [
        Task(
            unique_id=1,
            name="A",
            duration_minutes=DAY,
            percent_complete=100.0,
            actual_finish=future,
        ),  # finished after status -> invalid
        Task(
            unique_id=2, name="B", duration_minutes=DAY, percent_complete=50.0, actual_start=future
        ),  # started after status -> invalid
    ]
    d = compute_dcma14(_sched(tasks, status_date=status))
    # both defects are ACTUAL dates in the future, so they land on that side alone (ADR-0520):
    # Fuse scores "9. Invalid Actual Dates" over the started-or-complete population, and
    # "9. Invalid Forecast Dates" — incomplete work forecast in the past — is clean here.
    assert d["DCMA09_ACTUAL"].count == 2 and d["DCMA09_ACTUAL"].status is CheckStatus.FAIL
    assert set(d["DCMA09_ACTUAL"].offender_uids) == {1, 2}
    assert d["DCMA09"].count == 0 and d["DCMA09"].status is CheckStatus.PASS


def test_missed_and_bei_with_baseline() -> None:
    status = dt.datetime(2025, 1, 20, 17, 0)
    bf_due = dt.datetime(2025, 1, 8, 17, 0)  # baselined to finish before status
    bs = dt.datetime(2025, 1, 6, 8, 0)  # a real baseline carries a start + duration (BEI: dur > 0)
    tasks = [
        # due, completed on time -> not missed, counts toward BEI numerator
        Task(
            unique_id=1,
            name="ontime",
            duration_minutes=DAY,
            percent_complete=100.0,
            baseline_start=bs,
            baseline_duration_minutes=DAY,
            baseline_finish=bf_due,
            actual_finish=dt.datetime(2025, 1, 7, 17, 0),
        ),
        # due, not finished -> missed
        Task(
            unique_id=2,
            name="late",
            duration_minutes=DAY,
            baseline_start=bs,
            baseline_duration_minutes=DAY,
            baseline_finish=bf_due,
        ),
    ]
    d = compute_dcma14(_sched(tasks, status_date=status))
    assert d["DCMA11"].count == 1 and d["DCMA11"].population == 2  # one missed of two due
    assert d["DCMA14"].count == 1 and d["DCMA14"].population == 2  # BEI 1/2 = 0.5
    assert d["DCMA14"].value == 0.5


def test_critical_path_test_fail() -> None:
    # An MSO-pinned low-UID critical task that is not on the longest forward path:
    # delaying it does not move the project finish by the full injected delay -> FAIL.
    tasks = [
        Task(
            unique_id=1,
            name="pinned",
            duration_minutes=DAY,
            constraint_type=ConstraintType.MSO,
            constraint_date=MON,
        ),
        Task(unique_id=2, name="driver", duration_minutes=20 * DAY),
    ]
    d = compute_dcma14(_sched(tasks))
    assert d["DCMA12"].status is CheckStatus.FAIL


def test_critical_path_test_not_applicable_all_milestones() -> None:
    tasks = [Task(unique_id=1, name="ms", duration_minutes=0, is_milestone=True)]
    d = compute_dcma14(_sched(tasks))
    assert d["DCMA12"].status is CheckStatus.NOT_APPLICABLE
    assert d["DCMA13"].status is CheckStatus.NOT_APPLICABLE  # project_finish 0 -> CPLI NA


def test_bei_not_applicable_without_baseline() -> None:
    d = compute_dcma14(_sched([Task(unique_id=1, name="A", duration_minutes=DAY)]))
    assert d["DCMA14"].status is CheckStatus.NOT_APPLICABLE


def test_high_float_uses_44_day_threshold_on_the_schedules_calendar() -> None:
    # the tripwire is defined in working DAYS; the minute value scales with the calendar
    standard = _sched([Task(unique_id=1, name="A", duration_minutes=DAY)])
    assert forty_four_days_min(standard) == 44 * 480
    tens = _sched(
        [Task(unique_id=1, name="A", duration_minutes=600)],
        calendar=Calendar(name="Tens", working_minutes_per_day=600),
    )
    assert forty_four_days_min(tens) == 44 * 600


def test_ten_hour_calendar_high_duration_compares_days_not_minutes() -> None:
    # 45 x 480 = 21600 minutes is 45 days on the standard calendar (an offender) but only
    # 36 days on a 10-hour calendar — the hardcoded 480-min threshold falsely flagged it.
    task = Task(unique_id=1, name="A", duration_minutes=600, baseline_duration_minutes=45 * 480)
    d10 = compute_dcma14(
        _sched([task], calendar=Calendar(name="Tens", working_minutes_per_day=600))
    )
    assert d10["DCMA08"].count == 0
    d8 = compute_dcma14(_sched([task]))
    assert d8["DCMA08"].count == 1


def test_ten_hour_calendar_high_float_compares_days_not_minutes() -> None:
    # Parallel to a 41-day driver, task 2 carries 40 working days of float = 24000 minutes
    # on the 600-min calendar. 24000 > 44x480 made it a false offender; 40 days is under
    # the 44-day tripwire on this schedule's own calendar.
    tasks = [
        Task(unique_id=1, name="driver", duration_minutes=41 * 600),
        Task(unique_id=2, name="floaty", duration_minutes=600),
    ]
    d = compute_dcma14(_sched(tasks, calendar=Calendar(name="Tens", working_minutes_per_day=600)))
    assert d["DCMA06"].count == 0


def test_no_links_is_na_not_fail() -> None:
    # zero logic links once read as FS-share 0/0 = 0% >= 90 -> FAIL with no offenders —
    # the §6 uncited-finding crash class. An empty population is NA across the board.
    d = compute_dcma14(_sched([Task(unique_id=1, name="A", duration_minutes=DAY)]))
    for key in ("DCMA04_FS", "DCMA02", "DCMA03"):
        assert d[key].status is CheckStatus.NOT_APPLICABLE, key


def test_no_status_date_makes_invalid_dates_na() -> None:
    # neither invalid-dates condition is assessable without a data date — NA, not PASS
    d = compute_dcma14(_sched([Task(unique_id=1, name="A", duration_minutes=DAY)]))
    assert d["DCMA09"].status is CheckStatus.NOT_APPLICABLE


def test_bei_numerator_is_cumulative_complete_among_the_due_set() -> None:
    # ADR-0176 (corrects ADR-0089): BOTH BEI terms score the SAME cumulative baselined-due
    # population. A task completed EARLY — ahead of a baseline finish that is not yet due —
    # does NOT inflate the numerator (Acumen oracle: engine 0.55 vs Fuse 0.27 on
    # Hard_File_updated came exactly from counting such tasks). One due-but-unfinished +
    # one finished-early-not-yet-due = 0/1, not 1/1.
    status = MON + dt.timedelta(days=10)
    tasks = [
        Task(
            unique_id=1,
            name="due",
            duration_minutes=DAY,
            baseline_start=MON,
            baseline_duration_minutes=DAY,
            baseline_finish=MON + dt.timedelta(days=5),
        ),
        Task(
            unique_id=2,
            name="early",
            duration_minutes=DAY,
            baseline_start=MON + dt.timedelta(days=29),
            baseline_duration_minutes=DAY,
            baseline_finish=MON + dt.timedelta(days=30),
            actual_start=MON + dt.timedelta(days=3),
            actual_finish=MON + dt.timedelta(days=4),
            percent_complete=100.0,
        ),
    ]
    bei = compute_dcma14(_sched(tasks, status_date=status))["DCMA14"]
    assert bei.count == 0 and bei.population == 1 and bei.value == 0.0
    assert bei.offender_uids == (1,)  # the due-but-unfinished activity stays citable
    # once the early completion's baseline finish comes DUE, it counts in both terms
    later = compute_dcma14(_sched(tasks, status_date=MON + dt.timedelta(days=31)))["DCMA14"]
    assert later.count == 1 and later.population == 2 and later.value == 0.5


# ── ADR-0280: the single Acumen-parity mode (supersedes the milestone/CPLI toggles) ──────


def test_acumen_parity_population_is_baseline_duration_in_whole_days() -> None:
    """The unifying parity rule: Acumen scopes the work checks to Baseline Duration > 0,
    whole days (a sub-day baseline reads as 0), and KEEPS milestones that carry a real baseline. A
    Normal task with a half-day baseline drops out under parity; a baselined milestone stays in."""
    tasks = [
        # normal, hard-constrained, but only a half-day baseline -> parity drops it (sub-day)
        Task(
            unique_id=1,
            name="half-day",
            duration_minutes=DAY,
            baseline_duration_minutes=DAY // 2,
            constraint_type=ConstraintType.MSO,
            constraint_date=MON,
        ),
        # milestone, hard-constrained, WITH a 2-day baseline -> parity KEEPS it (IncludeMilestone=1)
        Task(
            unique_id=2,
            name="ms-baselined",
            duration_minutes=0,
            is_milestone=True,
            baseline_duration_minutes=2 * DAY,
            constraint_type=ConstraintType.MSO,
            constraint_date=MON,
        ),
    ]
    sch = _sched(tasks)
    default = compute_dcma14(sch)["DCMA05"]
    parity = compute_dcma14(sch, acumen_parity=True)["DCMA05"]
    assert set(default.offender_uids) == {1, 2}  # pure logic: both hard-constrained
    assert set(parity.offender_uids) == {2}  # parity: sub-day baseline dropped, milestone kept


def test_acumen_parity_resources_uses_baseline_cost_and_work() -> None:
    """Parity flags Resources on Baseline Cost = 0 AND Baseline Work = 0 (not "no named resource"):
    a task with no resource but baseline work is NOT flagged; one with neither is."""
    tasks = [
        Task(
            unique_id=1, name="no-loading", duration_minutes=DAY, baseline_duration_minutes=2 * DAY
        ),
        Task(
            unique_id=2,
            name="has-baseline-work",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            baseline_work_minutes=3 * DAY,
        ),
    ]
    sch = _sched(tasks)
    default = compute_dcma14(sch)["DCMA10"]
    parity = compute_dcma14(sch, acumen_parity=True)["DCMA10"]
    assert set(default.offender_uids) == {1, 2}  # pure logic: neither has a named resource
    assert set(parity.offender_uids) == {1}  # parity: #2 carries baseline work, so Acumen keeps it


def test_acumen_parity_negative_float_is_day_grained() -> None:
    """Acumen displays Total Float in whole days, so a sub-day negative float (-0.29 day) is not
    flagged under parity; a whole-day-negative float is (default flags both)."""
    tasks = [
        Task(
            unique_id=1,
            name="tiny-neg",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            stored_total_float_minutes=-(DAY // 3),  # ≈ -0.33 day → rounds to 0
        ),
        Task(
            unique_id=2,
            name="real-neg",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            stored_total_float_minutes=-2 * DAY,
        ),
    ]
    sch = _sched(tasks)
    assert set(compute_dcma14(sch)["DCMA07"].offender_uids) == {1, 2}
    assert set(compute_dcma14(sch, acumen_parity=True)["DCMA07"].offender_uids) == {2}


def test_acumen_parity_bei_uses_two_term_denominator() -> None:
    """Parity BEI (ADR-0280) adds Acumen's second denominator term — activities carrying a duration
    but MISSING a baseline count as due — so an un-baselined in-progress task lowers BEI."""
    status = MON + dt.timedelta(days=30)
    due = MON  # baselined to finish before the data date
    tasks = [
        Task(
            unique_id=1,
            name="done",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            baseline_start=MON,
            baseline_finish=due,
            percent_complete=100.0,
            actual_finish=MON,
        ),
        # a real-duration task with NO baseline -> only the parity two-term denominator counts it
        Task(unique_id=2, name="no-baseline", duration_minutes=DAY),
    ]
    sch = _sched(tasks, status_date=status)
    assert compute_dcma14(sch)["DCMA14"].value == 1.0  # default: 1 complete / 1 due
    # parity: 1 complete / (1 baselined-due + 1 no-baseline) = 0.5
    assert compute_dcma14(sch, acumen_parity=True)["DCMA14"].value == 0.5


def test_acumen_parity_cpli_uses_stored_float() -> None:
    """Parity CPLI reads the STORED negative float + stored finish (folds in the CPLI toggle):
    default reads ~0 recomputed float → 1.0, parity reads the behind-schedule slip → < 1."""
    status = MON
    finish = MON + dt.timedelta(days=30)
    sch = _sched(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=5 * DAY,
                baseline_duration_minutes=2 * DAY,
                finish=finish,
                stored_total_float_minutes=-4 * DAY,
            ),
        ],
        status_date=status,
    )
    assert compute_dcma14(sch)["DCMA13"].value == 1.0
    parity = compute_dcma14(sch, acumen_parity=True)["DCMA13"]
    assert parity.value < 1.0 and parity.status is CheckStatus.FAIL


def test_acumen_parity_default_is_identical_to_prior() -> None:
    """Default off (the arg absent) must equal ``acumen_parity=False`` on every check: pure-logic
    behaviour is byte-identical, protecting the P2/P5 golden gate."""
    tasks = [
        Task(
            unique_id=1,
            name="A",
            duration_minutes=DAY,
            baseline_duration_minutes=DAY,
            constraint_type=ConstraintType.MSO,
            constraint_date=MON,
        ),
    ]
    sch = _sched(tasks)
    a = {k: (v.count, v.population, v.value) for k, v in compute_dcma14(sch).items()}
    b = {
        k: (v.count, v.population, v.value)
        for k, v in compute_dcma14(sch, acumen_parity=False).items()
    }
    assert a == b


def test_acumen_parity_invalid_dates_scoped_to_baselined_population() -> None:
    """DCMA-09 parity scoping (ADR-0283). The NASA library's "9. Invalid Forecast/Actual Dates"
    metrics carry the SAME universal PrimaryFilter as the other work checks — Baseline Duration > 0
    (whole days) — which ADR-0280 applied everywhere EXCEPT DCMA-09. Default (pure-logic) still
    flags every non-summary activity with a stored date past the status date; parity drops the
    no-baseline placeholders/milestones Acumen never lists, reproducing Fuse's detail (Large Test
    File2: 182 → 173). R-79 / ADR-0520 then split the check: the two NASA metrics declare DIFFERENT
    completion-state populations (forecast IncludeComplete=false, actual IncludePlanned=false), and
    two populations cannot share one denominator, so this is now two MetricResults."""
    status = MON + dt.timedelta(days=30)
    past = MON  # a stored (forecast) date already behind the data date
    future = status + dt.timedelta(days=10)  # an actual after the data date
    tasks = [
        # baselined Normal with a forecast start in the past, not yet started -> invalid in BOTH
        Task(
            unique_id=1,
            name="baselined-past-forecast",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            start=past,
            finish=past + dt.timedelta(days=1),
        ),
        # NO-baseline milestone with a past forecast date -> Acumen never lists it (Baseline
        # Duration = 0); default flags it, parity drops it
        Task(
            unique_id=2,
            name="no-baseline-milestone",
            duration_minutes=0,
            is_milestone=True,
            start=past,
            finish=past,
        ),
        # NO-baseline completed task whose ACTUAL finish is in the future (the File2 dH18… case) ->
        # default flags the actual-in-future; parity drops it (no baseline duration)
        Task(
            unique_id=3,
            name="no-baseline-actual-future",
            duration_minutes=DAY,
            percent_complete=100.0,
            actual_start=past,
            actual_finish=future,
        ),
    ]
    sch = _sched(tasks, status_date=status)
    dflt = compute_dcma14(sch)
    par = compute_dcma14(sch, acumen_parity=True)
    # default (pure logic): every stored date past the DD, split by the side it offends
    assert set(dflt["DCMA09"].offender_uids) == {1, 2}  # forecast in the past
    assert set(dflt["DCMA09_ACTUAL"].offender_uids) == {3}  # actual in the future
    assert dflt["DCMA09"].population == dflt["DCMA09_ACTUAL"].population == 3
    # parity, forecast side: only the baselined INCOMPLETE activity survives, and the numerator
    # counts FIELDS — UID 1 has BOTH a stored start and a stored finish behind the data date, so
    # Fuse's SUM scores it twice over a population of one (a field count may exceed its
    # activity population; Fuse's own EVM1 tile is 8 fields over 8 activities = 1.00)
    assert set(par["DCMA09"].offender_uids) == {1}
    assert par["DCMA09"].population == 1  # population scoped to Baseline Duration > 0
    assert par["DCMA09"].count == 2  # FIELDS, not activities (ADR-0520)
    # parity, actual side: UID 3 is complete but carries NO baseline duration, so it leaves the
    # population entirely — which is then EMPTY, and an empty population reports no figure,
    # exactly as Fuse prints N/A for Hard_File's Invalid Actual Dates tile (ADR-0519's carrier)
    assert par["DCMA09_ACTUAL"].population == 0
    assert par["DCMA09_ACTUAL"].status is CheckStatus.NOT_APPLICABLE


def test_acumen_parity_float_ties_follow_fuses_half_even_field() -> None:
    """R-03 (ADR-0514): at an exact half-day tie the parity classifications read Fuse's Total
    Float FIELD, which is the stored slack rounded HALF-TO-EVEN to whole days — measured on 196
    half-day displays of the operator's Large Test File (513.5 → 514, 514.5 → 514, 24.5 → 24) and
    UID-exact on the "6. High Float" / "7. Negative Float" sets of both snapshots. So -0.5 d is 0
    (NOT negative) and 44.5 d is 44 (NOT high); -0.75 / 44.75 round to -1 / 45 (truncation would
    drop both); the quarter-day cases and the whole-day controls agree under every rule. The
    delta the audit row asked for is named here: ``round_half_up`` would flip BOTH ties away from
    Fuse. Default (pure-logic) mode keeps the minute grain, so it flags every sub-day negative and
    everything past 44 exact days — the contrast that makes the parity rule visible."""
    from schedule_forensics.engine.metrics._common import acumen_whole_day_float, round_half_up

    cases = {  # uid: stored total float in minutes (480/day)
        1: -120,  # -0.25 d
        2: -240,  # -0.50 d  the tie
        3: -360,  # -0.75 d
        4: -480,  # -1.00 d  control
        5: 44 * DAY + 120,  # 44.25 d
        6: 44 * DAY + 240,  # 44.50 d  the tie
        7: 44 * DAY + 360,  # 44.75 d
        8: 45 * DAY,  # 45.00 d  control
        9: 44 * DAY,  # 44.00 d  control
    }
    tasks = [
        Task(
            unique_id=uid,
            name=f"tf-{uid}",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            stored_total_float_minutes=minutes,
        )
        for uid, minutes in cases.items()
    ]
    sch = _sched(tasks)
    parity = compute_dcma14(sch, acumen_parity=True)
    assert set(parity["DCMA07"].offender_uids) == {3, 4}
    assert set(parity["DCMA06"].offender_uids) == {7, 8}
    pure = compute_dcma14(sch)
    assert set(pure["DCMA07"].offender_uids) == {1, 2, 3, 4}
    assert set(pure["DCMA06"].offender_uids) == {5, 6, 7, 8}
    # the field itself, at the two ties, and the alternative the row proposed
    assert acumen_whole_day_float(-240, DAY) == 0
    assert acumen_whole_day_float(44 * DAY + 240, DAY) == 44
    assert round_half_up(-240 / DAY) == -1.0  # would read negative
    assert round_half_up((44 * DAY + 240) / DAY) == 45.0  # would read high


def test_acumen_parity_float_field_divides_by_the_activitys_own_day() -> None:
    """Fuse's Total Float FIELD divides the stored slack by the ACTIVITY's own day, not the
    project's (R-75, ADR-0516) — measured on every Total Float the operator's Hard_File
    workbooks display: a task on a 1,440-minute "24 Hours" calendar with 49,680 minutes of
    stored slack reads 34 (not 104) and is NOT high float; an elapsed activity's slack is raw
    elapsed days, so -19,200 minutes read -13.333… (UID 146) where the same minutes on a 24
    Hours task calendar read -13 (UID 14). Both parity sites move with it; the pure-logic mode
    keeps the minute grain on the project day, so the contrast stays visible. A task whose
    calendar the schedule does not carry, and a task with none, stay on the project day."""
    from schedule_forensics.engine.metrics._common import (
        activity_day_minutes,
        acumen_total_float_field,
    )

    cal24 = Calendar(
        uid=4, name="24 Hours", working_minutes_per_day=1440, work_weekdays=(0, 1, 2, 3, 4, 5, 6)
    )
    cases = {  # uid: (stored total float in minutes, calendar uid, elapsed?)
        1: (49_680, 4, False),  # 103.5 project-days, 34.5 own-days → 34: NOT high
        2: (44 * 1440 + 720, 4, False),  # 44.5 own-days → 44: NOT high (133.5 project-days)
        3: (45 * 1440, 4, False),  # 45 own-days → high under both readings
        4: (-600, 4, False),  # -1.25 project-days, -0.42 own-days → 0: NOT negative
        5: (-600, None, True),  # elapsed: RAW -0.4166… < 0 → negative (never rounded to 0)
        6: (44 * 1440 + 100, None, True),  # elapsed: RAW 44.07 > 44 → high (not rounded to 44)
        7: (-600, 99, False),  # a calendar uid the schedule does not carry → project day: -1
        8: (-600, None, False),  # no calendar of its own → project day: -1
    }
    tasks = [
        Task(
            unique_id=uid,
            name=f"own-day-{uid}",
            duration_minutes=DAY,
            baseline_duration_minutes=2 * DAY,
            stored_total_float_minutes=minutes,
            calendar_uid=cal_uid,
            duration_is_elapsed=elapsed,
        )
        for uid, (minutes, cal_uid, elapsed) in cases.items()
    ]
    sch = _sched(tasks, calendars=(cal24,))
    assert activity_day_minutes(sch, sch.tasks_by_id[1]) == 1440
    assert activity_day_minutes(sch, sch.tasks_by_id[5]) == 1440
    assert activity_day_minutes(sch, sch.tasks_by_id[7]) == 480
    assert activity_day_minutes(sch, sch.tasks_by_id[8]) == 480
    assert acumen_total_float_field(sch.tasks_by_id[1], 49_680, 1440) == 34
    assert acumen_total_float_field(sch.tasks_by_id[5], -600, 1440) == -600 / 1440
    parity = compute_dcma14(sch, acumen_parity=True)
    assert set(parity["DCMA06"].offender_uids) == {3, 6}
    assert set(parity["DCMA07"].offender_uids) == {5, 7, 8}
    # the project day would have read 1 / 2 / 4 the other way — the pure-logic mode still does
    pure = compute_dcma14(sch)
    assert set(pure["DCMA06"].offender_uids) == {1, 2, 3, 6}
    assert set(pure["DCMA07"].offender_uids) == {4, 5, 7, 8}


def test_acumen_parity_duration_fields_divide_by_the_activitys_own_calendar_day() -> None:
    """R-76 (ADR-0518): the parity population filter ("Baseline Duration > 0") and the "8. High
    Duration" tile read Fuse's *Baseline Duration* FIELD — the minutes over the task's own
    calendar's day (the project's when it names none), half-to-even to whole days, the ELAPSED
    flag IGNORED (UID 146's 2,880 elapsed minutes display 6 on the project's 480, not 2; measured
    on 1,382 displayed Baseline Durations and 10,706 Original Durations, 0 and 1 misses). So a
    103.5-project-day baseline on a "24 Hours" task calendar is 34.5 → 34 own-days and NOT high;
    a 30-calendar-day elapsed baseline is 90 project-days and IS high (the pristine engine
    compared it with 44 x 1440); a 480-minute baseline on the 24-hour calendar is a field of 0 and
    leaves EVERY parity population (the 24-hour Hard_File's 302 / 385: Negative Float 11 / 12 →
    the ribbon's 0.92, not 11 / 14 → 0.79); and the tile's denominator is that baselined-incomplete
    population, not every incomplete activity (Large Test File 87 / 927 → 0.09, not 87 / 1,024 →
    0.08). The 44.4-day case reads the ROUNDED field (44, not high) by analogy with ADR-0514's
    float classifications — no oracle activity sits in (44, 44.5): stated UNVERIFIED there. The
    pure-logic mode keeps the minute grain on the project day (1440 for an elapsed baseline) and
    every incomplete activity, so the contrast stays visible."""
    from schedule_forensics.engine.metrics._common import (
        activity_calendar_day_minutes,
        activity_day_minutes,
        acumen_duration_field,
    )

    cal24 = Calendar(
        uid=4, name="24 Hours", working_minutes_per_day=1440, work_weekdays=(0, 1, 2, 3, 4, 5, 6)
    )
    cases: dict[int, tuple[int | None, int | None, bool]] = {  # uid: (baseline, calendar, elapsed?)
        1: (49_680, 4, False),  # 103.5 project-days = 34.5 own-days → 34: NOT high
        2: (45 * 1440, 4, False),  # 45 own-days → high under both readings
        3: (43_200, None, True),  # elapsed: 30 calendar days = 90 project-days → HIGH
        4: (44 * DAY + 192, None, False),  # 44.4 project-days → the field reads 44: NOT high
        5: (45 * DAY, None, False),  # control: high under both
        6: (480, 4, False),  # a project-day baseline on the 24-hour calendar → field 0: OUT
        7: (None, None, False),  # no baseline: out of the parity population, in the default's
        8: (2 * DAY, None, False),  # control: in the population, not high
    }
    tasks = [
        Task(
            unique_id=uid,
            name=f"dur-{uid}",
            duration_minutes=DAY,
            baseline_duration_minutes=baseline,
            calendar_uid=cal_uid,
            duration_is_elapsed=elapsed,
            constraint_type=ConstraintType.MSO if uid in (6, 8) else ConstraintType.ASAP,
            constraint_date=MON if uid in (6, 8) else None,
        )
        for uid, (baseline, cal_uid, elapsed) in cases.items()
    ]
    sch = _sched(tasks, calendars=(cal24,))
    # the helpers: the calendar day never takes the elapsed axis; the float / remaining day does
    assert activity_calendar_day_minutes(sch, sch.tasks_by_id[1]) == 1440
    assert activity_calendar_day_minutes(sch, sch.tasks_by_id[3]) == 480
    assert activity_day_minutes(sch, sch.tasks_by_id[3]) == 1440
    assert acumen_duration_field(49_680, 1440) == 34
    assert acumen_duration_field(43_200, 480) == 90
    assert acumen_duration_field(44 * DAY + 192, 480) == 44
    assert acumen_duration_field(480, 1440) == 0
    assert acumen_duration_field(240, 480) == 0  # the half-even tie (UIDs 99 / 642 display 0)
    assert (acumen_duration_field(2880, 480), acumen_duration_field(2880, 1440)) == (6, 2)
    parity = compute_dcma14(sch, acumen_parity=True)
    assert set(parity["DCMA08"].offender_uids) == {2, 3, 5}
    assert parity["DCMA08"].population == 6  # 1-5 and 8: baselined incomplete, the field > 0
    assert set(parity["DCMA05"].offender_uids) == {8}  # 6 is hard-constrained but out
    assert parity["DCMA05"].population == parity["DCMA07"].population == 6
    # the pure-logic mode: raw minutes against 44 project-days (1440 for an elapsed baseline),
    # every incomplete activity in the denominator, every hard constraint an offender
    pure = compute_dcma14(sch)
    assert set(pure["DCMA08"].offender_uids) == {1, 2, 4, 5}
    assert pure["DCMA08"].population == 8
    assert set(pure["DCMA05"].offender_uids) == {6, 8}


# ── ADR-0585: the link checks, CPLI and BEI as Fuse reads them; DCMA-12 cannot pass unmoved ──


def _based(uid: int, days: int = 2, **kw: object) -> Task:
    """An activity with a whole-day baseline (in the parity population) unless told otherwise."""
    fields: dict[str, object] = {
        "unique_id": uid,
        "name": f"T{uid}",
        "duration_minutes": days * DAY,
        "baseline_duration_minutes": days * DAY,
    }
    return Task(**{**fields, **kw})


def _link(
    p: int, s: int, kind: RelationshipType = RelationshipType.FS, lag: int = 0
) -> Relationship:
    return Relationship(predecessor_id=p, successor_id=s, type=kind, lag_minutes=lag)


def test_acumen_parity_counts_links_over_the_links_into_the_population() -> None:
    """Two lags and a lead into one activity are two lags and a lead; a link into finished or
    un-baselined work is in neither the count nor the denominator."""
    tasks = [
        _based(1),
        _based(2),
        _based(3),
        _based(4, percent_complete=100.0, actual_start=MON, actual_finish=MON),
        _based(5, baseline_duration_minutes=0),
    ]
    rels = [
        _link(1, 3, lag=DAY),
        _link(2, 3, RelationshipType.SS, lag=DAY),
        _link(1, 2, RelationshipType.FF, lag=-DAY),
        _link(1, 4, RelationshipType.SF, lag=DAY),  # into finished work
        _link(1, 5, RelationshipType.SS, lag=DAY),  # into un-baselined work
    ]
    d = compute_dcma14(_sched(tasks, rels, status_date=MON), acumen_parity=True)
    assert (d["DCMA03"].count, d["DCMA03"].population) == (2, 3)
    assert d["DCMA03"].offender_uids == (3,)
    assert (d["DCMA02"].count, d["DCMA02"].population) == (1, 3)
    assert (d["DCMA04_SSFF"].count, d["DCMA04_SSFF"].population) == (2, 3)
    assert (d["DCMA04_SF"].count, d["DCMA04_SF"].population) == (0, 3)
    # the three relationship shares are shares of ONE population, so they add up
    assert (d["DCMA04_FS"].count, d["DCMA04_FS"].population) == (1, 3)


def test_acumen_parity_lags_follow_the_library_and_count_a_links_summary_ends() -> None:
    """``2. Leads`` / ``3. Lags`` are the two DCMA filters with ``IncludeSummary = true``, and
    ``NumberOfPredecessors`` counts a summary predecessor. From the library's text alone: no
    committed file links a summary, so Fuse has not confirmed it (ADR-0585, UNVERIFIED)."""
    tasks = [_based(1), _based(2), _based(9, is_summary=True)]
    rels = [_link(1, 2), _link(1, 9, lag=DAY), _link(9, 2)]
    d = compute_dcma14(_sched(tasks, rels, status_date=MON), acumen_parity=True)
    assert (d["DCMA03"].count, d["DCMA03"].population) == (1, 3)
    assert d["DCMA04_SSFF"].population == 2  # "4. SS/FF" excludes a summary SUCCESSOR


def test_acumen_parity_without_a_baseline_says_na_not_a_figure() -> None:
    """Fuse prints N/A for the link tiles and CPLI of an un-baselined file (Jacked Up Schedule 1
    and 2); the tool printed PASS, and a CPLI of 0.83 as a FAIL."""
    tasks = [
        Task(unique_id=1, name="A", duration_minutes=DAY, stored_total_float_minutes=-DAY),
        Task(unique_id=2, name="B", duration_minutes=DAY),
    ]
    d = compute_dcma14(_sched(tasks, [_link(1, 2, lag=DAY)], status_date=MON), acumen_parity=True)
    for key in ("DCMA02", "DCMA03", "DCMA04_FS", "DCMA04_SSFF", "DCMA04_SF", "DCMA13"):
        assert d[key].status is CheckStatus.NOT_APPLICABLE, key
        assert d[key].population == 0, key


def test_acumen_parity_cpli_reads_float_in_the_activitys_own_day() -> None:
    """Ten days behind on a 24-hour calendar is 14,400 minutes: 10 days, not 30 project-days."""
    round_the_clock = Calendar(
        uid=7, name="24 Hours", working_minutes_per_day=1440, work_weekdays=(0, 1, 2, 3, 4, 5, 6)
    )
    finish = MON + dt.timedelta(days=140, hours=9)  # 100 working days and one more
    tasks = [_based(1, calendar_uid=7, finish=finish, stored_total_float_minutes=-14_400)]
    d = compute_dcma14(
        _sched(tasks, status_date=MON, calendars=(round_the_clock,)), acumen_parity=True
    )
    assert d["DCMA13"].value == round(1 - 10 / 101, 2)


def test_acumen_parity_cpli_ignores_the_float_of_finished_and_unbaselined_work() -> None:
    finish = MON + dt.timedelta(days=28)
    tasks = [
        _based(1, finish=finish, stored_total_float_minutes=0),
        _based(2, percent_complete=100.0, stored_total_float_minutes=-9 * DAY),
        _based(3, baseline_duration_minutes=0, stored_total_float_minutes=-9 * DAY),
    ]
    d = compute_dcma14(_sched(tasks, status_date=MON), acumen_parity=True)
    assert d["DCMA13"].value == 1.0 and d["DCMA13"].status is CheckStatus.PASS


def test_critical_path_test_lengthens_what_is_left_of_a_started_activity() -> None:
    """The engine places a started activity by its REMAINING duration, so a delay added to its
    duration alone moved nothing and a perfect chain FAILED (EVM1; TP4 FX01-FX03)."""
    tasks = [
        Task(
            unique_id=1,
            name="under way",
            duration_minutes=4 * DAY,
            remaining_duration_minutes=2 * DAY,
            percent_complete=50.0,
            actual_start=MON,
            stop=MON + dt.timedelta(days=1, hours=9),
            resume=MON + dt.timedelta(days=2),
        ),
        Task(unique_id=2, name="next", duration_minutes=DAY),
    ]
    d = compute_dcma14(_sched(tasks, [_link(1, 2)], status_date=MON + dt.timedelta(days=2)))
    assert d["DCMA12"].status is CheckStatus.PASS


def test_critical_path_test_fails_when_a_finish_pin_swallows_the_delay() -> None:
    """A Must-Finish-On holds the activity's finish, so neither it nor the project moves. That is
    0 = 0, and it must read FAIL: the pin absorbs the slip the check is looking for."""
    pinned = Task(
        unique_id=1,
        name="pinned finish",
        duration_minutes=2 * DAY,
        constraint_type=ConstraintType.MFO,
        constraint_date=MON + dt.timedelta(days=1, hours=9),
    )
    d = compute_dcma14(_sched([pinned]))
    assert (d["DCMA12"].status, d["DCMA12"].offender_uids) == (CheckStatus.FAIL, (1,))


def test_critical_path_test_fails_an_open_end_that_is_the_finish_only_because_logic_was_cut() -> (
    None
):
    """Project5 FX05: the links out of the last work activity were deleted, so it became
    the last to finish and "the finish moved" whenever IT moved, while the completion chain it used
    to drive fell back to the project start. Nothing flowed anywhere, and it read PASS (Fuse: x)."""
    tasks = [
        Task(unique_id=1, name="last work", duration_minutes=20 * DAY),
        Task(unique_id=2, name="punch list", duration_minutes=5 * DAY),
        Task(unique_id=3, name="complete", duration_minutes=0, is_milestone=True),
    ]
    whole = compute_dcma14(_sched(tasks, [_link(1, 2), _link(2, 3)]))["DCMA12"]
    cut = compute_dcma14(_sched(tasks, [_link(2, 3)]))["DCMA12"]
    assert whole.status is CheckStatus.PASS
    assert (cut.status, cut.offender_uids) == (CheckStatus.FAIL, (1,))


def test_critical_path_test_passes_the_one_activity_a_project_ends_on() -> None:
    """The control: with no other unfinished open end, one without a successor IS the end."""
    done = Task(
        unique_id=1,
        name="done",
        duration_minutes=DAY,
        percent_complete=100.0,
        actual_start=MON,
        actual_finish=MON + dt.timedelta(hours=9),
    )
    last = Task(unique_id=2, name="last", duration_minutes=5 * DAY)
    assert compute_dcma14(_sched([done, last]))["DCMA12"].status is CheckStatus.PASS


@pytest.mark.parametrize(
    ("key", "good", "bad"),
    [
        # (check, a schedule that must PASS, the same schedule with one thing wrong that must FAIL)
        ("DCMA02", [_link(1, 2)], [_link(1, 2, lag=-1)]),
        ("DCMA03", [_link(1, 2)], [_link(1, 2, lag=1)]),
        ("DCMA04_FS", [_link(1, 2)], [_link(1, 2, RelationshipType.SS)]),
    ],
)
@pytest.mark.parametrize("parity", [False, True])
def test_each_link_check_passes_the_clean_file_and_fails_the_spoiled_one(
    key: str, good: list[Relationship], bad: list[Relationship], parity: bool
) -> None:
    tasks = [_based(1), _based(2)]
    ok = compute_dcma14(_sched(tasks, good, status_date=MON), acumen_parity=parity)[key]
    ko = compute_dcma14(_sched(tasks, bad, status_date=MON), acumen_parity=parity)[key]
    assert (ok.status, ko.status) == (CheckStatus.PASS, CheckStatus.FAIL)


def test_lags_turn_at_exactly_five_percent_of_the_links_into_the_population() -> None:
    """1 lag in 20 links (5 %) PASSES, 1 in 19 FAILS; links into finished work do not dilute."""
    tasks = [_based(u) for u in range(1, 22)] + [
        _based(99, percent_complete=100.0, actual_start=MON, actual_finish=MON)
    ]
    chain = [_link(u, u + 1, lag=DAY if u == 1 else 0) for u in range(1, 21)]
    padding = [_link(u, 99) for u in range(1, 15)]
    for links, want in ((chain, CheckStatus.PASS), (chain[:-1], CheckStatus.FAIL)):
        d = compute_dcma14(_sched(tasks, links + padding, status_date=MON), acumen_parity=True)
        assert (d["DCMA03"].population, d["DCMA03"].status) == (len(links), want)


def test_cpli_and_bei_turn_at_their_thresholds() -> None:
    """CPLI over 100 remaining days: 5 days behind is 0.95 (PASS), 6 is 0.94 (FAIL). BEI: 19 of 20
    due is 0.95 (PASS), 18 is 0.90 (FAIL)."""
    finish = MON + dt.timedelta(days=137, hours=9)  # 100 working days on
    for behind, want in ((5, CheckStatus.PASS), (6, CheckStatus.FAIL)):
        t = _based(1, finish=finish, stored_total_float_minutes=-behind * DAY)
        r = compute_dcma14(_sched([t], status_date=MON), acumen_parity=True)["DCMA13"]
        assert r.status is want, (behind, r.value)
    for done, want in ((19, CheckStatus.PASS), (18, CheckStatus.FAIL)):
        tasks = [
            _based(
                u,
                baseline_start=MON,
                baseline_finish=MON,
                percent_complete=100.0 if u <= done else 0.0,
            )
            for u in range(1, 21)
        ]
        r = compute_dcma14(_sched(tasks, status_date=MON), acumen_parity=True)["DCMA14"]
        assert (r.count, r.population, r.status) == (done, 20, want)


# ── found by the independent stress test of 2026-12-27 (ADR-0585, "The stress test") ──


def test_acumen_parity_bei_reads_whole_days_in_its_missing_baseline_term_too() -> None:
    """``(OriginalDuration<>0)+(BaselineDuration<>0)`` reads Fuse's whole-day fields: a half-day
    activity without a baseline shows 0 there and is not owed one. A whole day is."""
    done = _based(
        1, percent_complete=100.0, actual_start=MON, baseline_start=MON, baseline_finish=MON
    )
    for minutes, want in ((DAY // 2, (1, 1)), (DAY, (1, 2))):
        extra = Task(unique_id=2, name="no baseline", duration_minutes=minutes)
        r = compute_dcma14(_sched([done, extra], status_date=MON), acumen_parity=True)["DCMA14"]
        assert (r.count, r.population) == want, minutes


def test_critical_path_test_passes_a_sound_chain_on_another_calendar() -> None:
    """Two activities on a six-day calendar in a five-day project: the finish slips a day MORE than
    the activity (the weekends fall differently). Nothing was absorbed, and it read FAIL."""
    six = Calendar(
        uid=6, name="six days", working_minutes_per_day=DAY, work_weekdays=(0, 1, 2, 3, 4, 5)
    )
    tasks = [
        Task(unique_id=1, name="A", duration_minutes=DAY, calendar_uid=6),
        Task(unique_id=2, name="B", duration_minutes=2 * DAY, calendar_uid=6),
    ]
    d = compute_dcma14(_sched(tasks, [_link(1, 2)], calendars=(six,)))
    assert d["DCMA12"].status is CheckStatus.PASS


def test_critical_path_test_follows_a_link_into_a_summary() -> None:
    """The solver carries a link into a summary to its children, so the activity drives them."""
    tasks = [
        Task(unique_id=1, name="A", duration_minutes=5 * DAY, wbs="1", outline_level=1),
        Task(unique_id=2, name="phase", duration_minutes=0, is_summary=True, wbs="2"),
        Task(unique_id=3, name="child", duration_minutes=5 * DAY, wbs="2.1", outline_level=2),
    ]
    d = compute_dcma14(_sched(tasks, [_link(1, 2)]))
    assert d["DCMA12"].status is CheckStatus.PASS


def test_critical_path_test_is_not_fooled_by_a_finished_successor() -> None:
    """A successor that is already finished takes no delay: beside another unfinished open end the
    activity drives nothing, exactly as if the link had been cut."""
    tasks = [
        Task(unique_id=1, name="A", duration_minutes=20 * DAY),
        Task(
            unique_id=2,
            name="finished",
            duration_minutes=DAY,
            percent_complete=100.0,
            actual_start=MON,
            actual_finish=MON + dt.timedelta(hours=9),
        ),
        Task(unique_id=3, name="other end", duration_minutes=DAY),
    ]
    d = compute_dcma14(_sched(tasks, [_link(1, 2)]))
    assert (d["DCMA12"].status, d["DCMA12"].offender_uids) == (CheckStatus.FAIL, (1,))


def test_acumen_parity_leaves_level_of_effort_work_out_of_every_tile() -> None:
    """Every tile's filter says ``IncludeHammock = false``. No committed file marks one with a
    baseline, so this is the library's text, not a Fuse figure (ADR-0585, UNVERIFIED)."""
    fields = {"baseline_start": MON, "baseline_finish": MON, "stored_total_float_minutes": -DAY}
    loe = _based(1, is_level_of_effort=True, finish=MON + dt.timedelta(days=3), **fields)
    d = compute_dcma14(_sched([loe], status_date=MON), acumen_parity=True)
    for key in ("DCMA01", "DCMA05", "DCMA06", "DCMA07", "DCMA08", "DCMA10", "DCMA11", "DCMA14"):
        assert d[key].population == 0, key


def test_acumen_parity_logic_counts_a_summary_at_the_other_end() -> None:
    """``NumberOfPredecessors`` is one field: a summary predecessor counts in "1. Logic" as it does
    in the link tiles (library text; UNVERIFIED against Fuse). Pure logic is unchanged."""
    tasks = [_based(1), _based(2), _based(9, is_summary=True)]
    sch = _sched(tasks, [_link(9, 1), _link(1, 2), _link(2, 9)], status_date=MON)
    assert compute_dcma14(sch, acumen_parity=True)["DCMA01"].count == 0
    assert compute_dcma14(sch)["DCMA01"].count == 2
