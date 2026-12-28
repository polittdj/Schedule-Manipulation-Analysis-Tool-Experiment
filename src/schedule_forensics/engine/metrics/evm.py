"""EVM indices + baseline-compliance / Half-Step-Delay metrics (Acumen §C, M8).

Two single-schedule metric families that read the schedule's *baseline* and *actual*
dates against the status (data) date — the Acumen "Advanced / Industry Standards"
baseline-compliance panel (`docs/PLAN/PARITY-TARGETS.md §C`) and the EVM performance
indices (`docs/PLAN/METRICS-CATALOG.md §3`):

* :func:`compute_baseline_compliance` — *Forecast to be Finished/Started*, *Completed/
  Started On Time / Late*, *Not Completed / Not Started*, and *Baseline Finish/Start
  Compliance* (BFC / BSC). Validated against the golden P2/P5 exports: every **count**
  is exact and BFC (33% / 20%) is exact. BSC carries a documented +3pt residual
  (started-on-time ÷ forecast-to-be-started = 38% / 23% vs Acumen's 41% / 25% — a
  denominator quirk, ADR-0013) tracked to M9; the underlying counts are exact.
* :func:`compute_evm_indices` — SPI / CPI / TCPI (cost-based; **NOT_APPLICABLE** when
  the schedule carries no cost, never fabricated as a 0), CEI (Current Execution Index,
  finish & start = BFC / BSC), and SPI(t) (count-based Earned Schedule). BEI and CPLI
  are the DCMA-14 ribbon's #14 / #13 (see :mod:`.dcma14`) and are not duplicated here.

The forensic Net Finish Impact (-99 days, P2→P5) is a *version-pair* metric and lives
in :mod:`.change_metrics`, not here.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Sequence
from dataclasses import dataclass, replace

from schedule_forensics.engine.cpm import CPMResult, booking_calendar, working_minutes_between
from schedule_forensics.engine.metrics._common import (
    CheckStatus,
    Direction,
    MetricResult,
    evaluate,
    non_summary,
    percent,
    round_half_up,
    to_offset,
)
from schedule_forensics.model.assignment import Assignment, CostPiece
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.resource import ResourceType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import Task

# Industry on-time execution threshold (ADR-0161): the DCMA 14-Point Assessment sets the Baseline
# Execution Index (BEI) and Critical Path Length Index (CPLI) pass bar at 0.95, and the GAO Schedule
# Assessment Guide (GAO-16-89G, Best Practice 9) holds a credible schedule to high on-time baseline
# performance. The baseline-compliance / CEI execution indices are the same family (share of due
# work delivered on the baselined date), so they carry the same 95% pass bar; their LATE mirrors
# carry the complementary ≤ 5% bar. Pure counts (Forecast to be … / Not Started / Not Completed) and
# cost-dependent indices stay informational / NA — a threshold is only assigned where an industry
# benchmark genuinely applies (Law 2: never fabricate a pass/fail on an undefined quantity).
_ON_TIME_PCT = 95.0  # >= is favorable (GE)
_LATE_PCT = 5.0  # <= is favorable (LE)


def _ratio_result(
    metric_id: str,
    name: str,
    count: int,
    population: int,
    *,
    threshold: float | None = None,
    direction: Direction | None = None,
) -> MetricResult:
    """A percentage metric. Informational (NA) unless an industry ``threshold``/``direction`` is
    supplied, in which case it is scored PASS/FAIL against it (empty population stays NA)."""
    value = round_half_up(percent(count, population), 1)
    status = (
        CheckStatus.NOT_APPLICABLE
        if threshold is None or direction is None or population == 0
        else evaluate(value, threshold, direction)
    )
    return MetricResult(
        metric_id, name, count, population, value, "%", status, threshold, direction
    )


def compute_baseline_compliance(
    schedule: Schedule, cpm_result: CPMResult | None = None
) -> dict[str, MetricResult]:
    """Acumen §C baseline-compliance / Half-Step-Delay panel for one schedule.

    Population is the schedulable (non-summary) activities — the same denominator as the
    DCMA-14 ribbon and the Schedule-Quality summary. "Forecast to be Finished/Started"
    are the activities the **baseline** placed on/before the status date (the validated
    Acumen formula uses the baseline, not the live forecast — `PARITY-TARGETS.md §C`).
    """
    # Acumen measures baseline compliance over NORMAL activities only — milestones are excluded
    # (Bible inclusions: Milestone=false) — with strict "due" (baseline < now) and INT (date-only)
    # comparisons, validated against Acumen's report on the Large Test File (ADR-0083).
    tasks = [t for t in non_summary(schedule) if not t.is_milestone]
    n = len(tasks)
    status = schedule.status_date
    out: dict[str, MetricResult] = {}

    if status is None:
        # Without a data date the panel is undefined — never fabricate counts.
        for mid, nm in (
            ("forecast_to_be_finished", "Forecast to be Finished"),
            ("completed_on_time", "Completed On Time"),
            ("completed_late", "Completed Late"),
            ("not_completed", "Not Completed"),
            ("baseline_finish_compliance", "Baseline Finish Compliance"),
            ("forecast_to_be_started", "Forecast to be Started"),
            ("started_on_time", "Started On Time"),
            ("started_late", "Started Late"),
            ("not_started", "Not Started"),
            ("baseline_start_compliance", "Baseline Start Compliance"),
        ):
            out[mid] = MetricResult(mid, nm, 0, n, 0.0, "%", CheckStatus.NOT_APPLICABLE)
        return out

    def before(when: dt.datetime | None) -> bool:
        return when is not None and when < status

    def current_finish(t: Task) -> dt.datetime | None:
        # the Bible's Finish: the recorded actual finish once the activity has finished, else
        # the scheduled (forecast) finish — MS Project writes Finish == ActualFinish when done
        return t.actual_finish if t.actual_finish is not None else t.finish

    def current_start(t: Task) -> dt.datetime | None:
        return t.actual_start if t.actual_start is not None else t.start

    # ---- finish side (Finish basis; INT date comparisons per the Bible formulas) ----
    fin_due = [t for t in tasks if before(t.baseline_finish)]
    # "Finish < now" is the Bible's CURRENT finish — the actual finish once the activity has
    # finished, else the forecast (scheduled) finish. An unfinished activity whose forecast
    # finish already lies before the data date (an invalid forecast date) therefore counts as
    # finished here, exactly as Fuse counts it; scoring on ``actual_finish`` instead read 0 on
    # time where Fuse read 5/5 (EVM1) and 117 where Fuse read 159 (Large Test File2), and agreed
    # only on files with no stale forecasts (ADR-0473, ten Fuse oracles).
    finished = [t for t in fin_due if (cf := current_finish(t)) is not None and cf < status]
    on_time = [
        t
        for t in finished
        if (cf := current_finish(t)) is not None
        and t.baseline_finish is not None
        and cf.date() <= t.baseline_finish.date()
    ]
    late = [
        t
        for t in finished
        if (cf := current_finish(t)) is not None
        and t.baseline_finish is not None
        and cf.date() > t.baseline_finish.date()
    ]
    not_completed = [t for t in fin_due if t.percent_complete < 100.0]
    n_fin = len(fin_due)

    out["forecast_to_be_finished"] = _ratio_result(
        "forecast_to_be_finished", "Forecast to be Finished", n_fin, n
    )
    out["completed_on_time"] = _offender_ratio(
        "completed_on_time",
        "Completed On Time",
        on_time,
        n_fin,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )
    out["completed_late"] = _offender_ratio(
        "completed_late",
        "Completed Late",
        late,
        n_fin,
        threshold=_LATE_PCT,
        direction=Direction.LE,
    )
    out["not_completed"] = _offender_ratio("not_completed", "Not Completed", not_completed, n_fin)
    out["baseline_finish_compliance"] = _ratio_result(
        "baseline_finish_compliance",
        "Baseline Finish Compliance",
        len(on_time),
        n_fin,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )

    # ---- start side ----
    start_due = [t for t in tasks if before(t.baseline_start)]
    # "Start < now" — the Bible's CURRENT start (actual once started, else the forecast start),
    # the same basis as the finish side above. "Not Started" stays the recorded fact (no actual
    # start) — Fuse's own count on every oracle.
    started = [t for t in start_due if (cs := current_start(t)) is not None and cs < status]
    s_on_time = [
        t
        for t in started
        if (cs := current_start(t)) is not None
        and t.baseline_start is not None
        and cs.date() <= t.baseline_start.date()
    ]
    s_late = [
        t
        for t in started
        if (cs := current_start(t)) is not None
        and t.baseline_start is not None
        and cs.date() > t.baseline_start.date()
    ]
    not_started = [t for t in start_due if t.actual_start is None]
    n_start = len(start_due)
    # Baseline Start Compliance — Acumen's Half-Step-Delay definition compares the actual START to
    # the baseline FINISH (not baseline start): the activity started before the baseline said it
    # would finish. This is asymmetric with Baseline Finish Compliance and is why a naive
    # start≤baseline-start ratio under-reports (the ADR-0013 residual). Validated 41/25 on the
    # goldens (== Acumen, residual resolved) and 22% on the Large Test File (ADR-0083).
    bsc_compliant = [
        t
        for t in started
        if (cs := current_start(t)) is not None
        and t.baseline_finish is not None
        and cs.date() <= t.baseline_finish.date()
    ]

    out["forecast_to_be_started"] = _ratio_result(
        "forecast_to_be_started", "Forecast to be Started", n_start, n
    )
    out["started_on_time"] = _offender_ratio(
        "started_on_time",
        "Started On Time",
        s_on_time,
        n_start,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )
    out["started_late"] = _offender_ratio(
        "started_late",
        "Started Late",
        s_late,
        n_start,
        threshold=_LATE_PCT,
        direction=Direction.LE,
    )
    out["not_started"] = _offender_ratio("not_started", "Not Started", not_started, n_start)
    out["baseline_start_compliance"] = _ratio_result(
        "baseline_start_compliance",
        "Baseline Start Compliance",
        len(bsc_compliant),
        n_start,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )
    return out


def _offender_ratio(
    metric_id: str,
    name: str,
    tasks: list[Task],
    population: int,
    *,
    threshold: float | None = None,
    direction: Direction | None = None,
) -> MetricResult:
    """Percentage metric whose offenders are the citable activities behind the count. Informational
    (NA) unless an industry ``threshold``/``direction`` is supplied (empty population stays NA)."""
    uids = tuple(sorted(t.unique_id for t in tasks))
    value = round_half_up(percent(len(uids), population), 1)
    status = (
        CheckStatus.NOT_APPLICABLE
        if threshold is None or direction is None or population == 0
        else evaluate(value, threshold, direction)
    )
    return MetricResult(
        metric_id,
        name,
        len(uids),
        population,
        value,
        "%",
        status,
        threshold,
        direction,
        offender_uids=uids,
    )


def _na_index(metric_id: str, name: str) -> MetricResult:
    """A cost-based EVM index with no cost in the schedule — NA, never a fabricated 0."""
    return MetricResult(metric_id, name, 0, 0, 0.0, "ratio", CheckStatus.NOT_APPLICABLE)


def compute_evm_indices(
    schedule: Schedule, cpm_result: CPMResult | None = None
) -> dict[str, MetricResult]:
    """EVM performance indices for one schedule (`METRICS-CATALOG.md §3`).

    Cost-based indices (SPI, CPI, TCPI) are **NOT_APPLICABLE** unless the schedule is
    cost-loaded — the golden P2/P5 schedules are not, so they report NA rather than a
    fabricated value (Law 2). CEI(finish)/CEI(start) are the baseline-compliance ratios;
    SPI(t) is a count-based Earned-Schedule index derived from the baseline finish curve.
    """
    out: dict[str, MetricResult] = {}
    tasks = non_summary(schedule)
    total_budget = sum(t.budgeted_cost for t in tasks)

    if total_budget > 0:
        # BCWP = sum(BCWPEV): each booking earns its baseline cost in the share of its BOOKED
        # work its time-phased RECORD says was performed (ADR-0511, R-45) — the field MS Project
        # computes and Fuse imports; the budget no booking carries earns at the task's percent.
        bcwp, disagreeing = _earned_value(tasks)
        bcws = _planned_value(schedule, tasks)
        # ACWP = sum(ACWPAC), the Bible's formula: an activity with no recorded actual cost is a
        # 0 term — Acumen evaluates a blank field as 0 (proven on SPI(t), ADR-0176), and both
        # source tools compute actual cost from assignments, so a task with none has spent
        # nothing as far as the file knows. What the sum cannot know is disclosed instead of
        # guessed: ``actuals_missing`` names the STARTED, budgeted activities carrying no actual
        # cost — earned value with nothing spent against it, the case that flatters CPI/TCPI
        # (R-01, ADR-0473). Their count rides the CPI/TCPI results as count/population/offenders.
        # Where the file records every booking's own actual cost, a WORK booking's spend is its
        # performed record priced at the status-date rates (ADR-0511) — see the helper.
        acwp = _actual_cost_of_work_performed(schedule, tasks)
        started_budgeted = [t for t in tasks if t.budgeted_cost > 0 and t.percent_complete > 0]
        actuals_missing = tuple(t.unique_id for t in started_budgeted if not t.actual_cost)
        # the progress disagreement rides SPI (the EV-side index) the way the missing actuals
        # ride CPI: the started, budgeted activities whose bookings' records earn a different
        # value than the reported percent complete would — Hard_File_updated3's UID 290, 100 %
        # complete with 22 of 40 booked hours performed. The forensic signal, not a footnote.
        out["spi"] = _index(
            "spi",
            "SPI",
            bcwp / bcws if bcws else None,
            1.0,
            disclosed=disagreeing,
            population=len(started_budgeted),
        )
        out["cpi"] = _index(
            "cpi",
            "CPI",
            bcwp / acwp if acwp else None,
            1.0,
            disclosed=actuals_missing,
            population=len(started_budgeted),
        )
        # What is left of the budget, to the cent, as money is recorded: work priced at 33.3333 on
        # a budget of 33.33 is on its budget, and a sum of decimals which lands on the budget is
        # neither a hair above nor below it.
        budget_left = round(total_budget - acwp, 2)
        # TCPI is the efficiency the REMAINING work must achieve, so the pass bar runs the
        # other way from SPI/CPI: <= 1.0 means the programme has room, > 1.0 means it must
        # outperform its own plan to land on budget. Published that way in help.py; scored
        # GE until MF-01 (ADR-0410), which reported PASS on programmes that could not
        # afford to finish.
        tcpi = _index(
            "tcpi",
            "TCPI",
            (total_budget - bcwp) / budget_left if budget_left else None,
            1.0,
            Direction.LE,
            disclosed=actuals_missing,
            population=len(started_budgeted),
        )
        # Once more than the budget is spent the divisor is negative, and so is the index: the
        # reference library's own figure (-1.21 on the 24-hour Hard_File), and "<= 1.0" is true of
        # every negative number. The bar asks whether the rest can still land on budget, and
        # nothing can: the verdict is FAIL whatever the quotient reads (ADR-0587).
        # + 0.0: next to nothing over a negative rest rounds to "-0.0"
        out["tcpi"] = (
            tcpi
            if budget_left >= 0
            else replace(tcpi, value=tcpi.value + 0.0, status=CheckStatus.FAIL)
        )
    else:
        out["spi"] = _na_index("spi", "SPI")
        out["cpi"] = _na_index("cpi", "CPI")
        out["tcpi"] = _na_index("tcpi", "TCPI")

    compliance = compute_baseline_compliance(schedule, cpm_result)
    # CEI (Finish/Start) are on-time execution indices (share of due work delivered on the baselined
    # date) — the DCMA BEI family, so they carry the same 95% pass bar (ADR-0161).
    out["cei_finish"] = _ratio_result(
        "cei_finish",
        "CEI (Finish)",
        compliance["completed_on_time"].count,
        compliance["forecast_to_be_finished"].count,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )
    # CEI (Start) == Acumen's "Started On Time" % (actual start <= baseline START / forecast). This
    # is DISTINCT from Baseline Start Compliance, whose Half-Step-Delay numerator compares the start
    # to the baseline FINISH (ADR-0083) — so cei_start (38/23) and BSC (41/25) legitimately differ.
    out["cei_start"] = _ratio_result(
        "cei_start",
        "CEI (Start)",
        compliance["started_on_time"].count,
        compliance["forecast_to_be_started"].count,
        threshold=_ON_TIME_PCT,
        direction=Direction.GE,
    )
    out["spi_t"] = _spi_t(schedule, tasks)
    out["spi_t_acumen"] = _spi_t_acumen(schedule, tasks)
    return out


def _booking_weight(a: Assignment) -> float:
    """The baseline cost a booking earns against: its recorded baseline cost, else the sum of its
    baseline-cost series (a conversion or Save that carries the series but not the scalar)."""
    if a.baseline_cost is not None:
        return a.baseline_cost
    return sum(piece.cost for piece in a.baseline_cost_pieces)


def _earned_share(a: Assignment, task_percent: float) -> float:
    """The share of a booking's baseline cost that is EARNED: where the file time-phases the
    booking's actual work, the performed seconds (regular + overtime) over the booked work,
    capped at 1 the way MS Project caps % work complete; where it records no such thing, the
    task's own percent complete."""
    if a.performed_work_seconds is None or a.work_minutes <= 0:
        return task_percent / 100.0
    performed = a.performed_work_seconds + (a.performed_overtime_seconds or 0)
    return min(1.0, performed / (a.work_minutes * 60))


def _earned_value(tasks: list[Task]) -> tuple[float, tuple[int, ...]]:
    """Cost-loaded BCWP (the Bible's ``sum(BCWPEV)``), per booking (ADR-0511, R-45).

    MS Project's BCWP is *"the cumulative value of the task's timephased percent complete
    multiplied by the task's timephased baseline cost"*, and its assignment BCWP *"the percentage
    of work complete multiplied by the baseline costs"* — computed from the assignment's
    TIME-PHASED actual work, not from the task's ``% Complete`` and not from the assignment's
    scalar ``ActualWork``. Fuse imports that field as EV. On Hard_File_updated3 UID 290 is written
    100 % complete, 31 h of actual work on a 40 h booking, but its record holds 16 h regular + 6 h
    overtime: ``22 / 40 x 12,500 = 6,875`` where ``BAC x %`` reads 12,500, and the ribbon's 53,715
    is the file's 59,340 less exactly that 5,625. updated and updated2, whose records agree with
    their scalars, are unchanged (16,800 / 49,700).

    Each booking with a baseline cost earns ``weight x share`` (:func:`_earned_share`); the budget
    no booking carries — the task's baseline cost less its bookings' (floored at 0; UID 257's 800
    whose booking was baselined and since removed) — earns at the task's percent, so a task with no
    record anywhere reads exactly ``BAC x %``. Returns the total and the UIDs of the started,
    budgeted activities whose earned value differs from ``BAC x %`` — the disagreement the EVM
    page discloses beside SPI."""
    total = 0.0
    disagreeing: list[int] = []
    for t in tasks:
        booked = 0.0
        earned = 0.0
        for a in t.resource_assignments:
            weight = _booking_weight(a)
            if weight <= 0.0:
                continue
            booked += weight
            earned += weight * _earned_share(a, t.percent_complete)
        earned += max(0.0, t.budgeted_cost - booked) * (t.percent_complete / 100.0)
        scalar = t.budgeted_cost * (t.percent_complete / 100.0)
        if t.budgeted_cost > 0 and t.percent_complete > 0 and abs(earned - scalar) > 0.005:
            disagreeing.append(t.unique_id)
        total += earned
    return total, tuple(disagreeing)


def _actual_cost_of_work_performed(schedule: Schedule, tasks: list[Task]) -> float:
    """Cost-loaded ACWP (the Bible's ``sum(ACWPAC)``), per booking where the file allows it
    (ADR-0511, R-45).

    MS Project's ACWP is the timephased actual cost — each WORK booking's performed regular work
    at the resource's standard rate plus its performed overtime at the overtime rate, the rates
    being the cost-rate table's row in force at the STATUS date (the row ADR-0506 resolves
    ``standard_rate`` to). Fuse imports that field as AC, and the ribbon proves the row: the
    Logistics Apprentice's table reads 10 / 15 until 2026-08-31 and 30 / 45 from it, UID 210's
    17.077 h were worked on 08-20 / 08-24 and its ``ActualCost`` scalar prices them at 10
    (170.77), but the ribbon's 64,105 on updated2 carries them at 30 (512.31) — pricing each block
    at its own date reads 63,763 and is refuted. UID 290 on updated3: 16 h x 200 + 6 h x 300 =
    5,000 where the scalar says 6,800. Together: 20,800 / 64,104.61 / 66,244.61 on the three
    snapshots, which the ribbon prints as 20,800 / 64,105 / 66,245.

    A MATERIAL / COST booking, or a WORK booking without a record or whose resource states no
    rate, spends its own recorded actual cost; the task's actual cost no booking carries (a fixed
    cost's actual) is added. A task whose bookings do not ALL record an actual cost — an XER, a Save
    written before this version, a task with no bookings — spends its own actual cost as before,
    a blank being the Bible's 0 term (ADR-0473); the disclosure beside CPI names those."""
    by_uid = {r.unique_id: r for r in schedule.resources}
    total = 0.0
    for t in tasks:
        bookings = t.resource_assignments
        recorded = [x for x in (a.actual_cost for a in bookings) if x is not None]
        if not bookings or len(recorded) != len(bookings):
            total += t.actual_cost or 0.0
            continue
        spent = 0.0
        for a, booking_actual in zip(bookings, recorded, strict=True):
            res = by_uid.get(a.resource_id)
            if (
                res is not None
                and res.type is ResourceType.WORK
                and res.standard_rate is not None
                and a.performed_work_seconds is not None
            ):
                overtime_rate = (
                    res.standard_rate if res.overtime_rate is None else res.overtime_rate
                )
                spent += a.performed_work_seconds / 3600.0 * res.standard_rate
                spent += (a.performed_overtime_seconds or 0) / 3600.0 * overtime_rate
            else:
                spent += booking_actual
        task_actual = t.actual_cost if t.actual_cost is not None else 0.0
        total += spent + max(0.0, task_actual - sum(recorded))
    return total


def _planned_value(schedule: Schedule, tasks: list[Task]) -> float:
    """Cost-loaded BCWS (the Bible's ``sum(BCWSPV)``): each activity's BCWS as MS Project stores
    it — its bookings' time-phased baseline cost through the status date — which Fuse sums.

    **Where the file carries the series** (``Assignment.baseline_cost_pieces``, an MSPDI
    booking's Type-5 blocks; ADR-0492, R-46) the engine sums it: a block finishing on or before
    the status date counts whole, one starting at or after it counts nothing, and a block the
    status date falls inside (the writer merges equal days into one block) contributes the share
    of its working time — on the calendar the booking is scheduled on, ADR-0474's rule — that
    has elapsed. A crew on a 16-hour calendar front-loads its budget (Hard_File_updated UID 187:
    3,600 of 6,000 planned by the status date), which no proration of the task's budget on the
    project calendar can see (3,750 — the ribbon's 16,000 against the engine's former 16,150).

    **The budget no booking carries** — the task's baseline cost less its series, whole when the
    file records no series at all (an XER, an earlier Save, an earlier conversion; Hard_File
    UID 257's 800 whose booking was baselined and since removed) — accrues LINEARLY over the
    task's baseline span in working time of the project calendar (ADR-0473): whole once the
    baseline finish has passed, nothing before the baseline start, the elapsed share between.
    That rule alone reproduced 64,240 and 110,440 on updated2 / updated3; with the series the
    three ribbons are exact (16,000 / 64,240 / 110,440). A series exceeding the task's baseline
    cost stands as recorded — nothing is subtracted (the file's arithmetic, not the tool's)."""
    status = schedule.status_date
    status_off = to_offset(schedule, status)
    if status is None or status_off is None:
        return 0.0
    by_uid = {c.uid: c for c in schedule.calendars}
    total = 0.0
    for t in tasks:
        if not t.budgeted_cost:
            continue
        recorded = 0.0
        planned = 0.0
        for a in t.resource_assignments:
            if not a.baseline_cost_pieces:
                continue
            cal = booking_calendar(schedule, t, a, by_uid)
            for piece in a.baseline_cost_pieces:
                recorded += piece.cost
                planned += _piece_planned(piece, status, cal)
        remainder = t.budgeted_cost - recorded
        if remainder > 0.0:
            planned += _linear_share(schedule, t, remainder, status_off)
        total += planned
    return total


def _piece_planned(piece: CostPiece, status: dt.datetime, cal: Calendar) -> float:
    """The share of one baseline-cost block planned by ``status``: whole, nothing, or — for a
    block the status date falls inside — its elapsed working minutes over the block's, on the
    booking's calendar. A block that calendar sees no working time in (the writer's calendar
    and the rule's differ) is measured by elapsed time, the only ruler left."""
    if piece.finish <= status:
        return piece.cost
    if piece.start >= status:
        return 0.0
    span = working_minutes_between(cal, piece.start, piece.finish)
    if span > 0:
        done = working_minutes_between(cal, piece.start, status)
        return piece.cost * min(1.0, done / span)
    whole = (piece.finish - piece.start).total_seconds()
    return piece.cost * (status - piece.start).total_seconds() / whole


def _linear_share(schedule: Schedule, t: Task, budget: float, status_off: int) -> float:
    """``budget`` accrued linearly over ``t``'s baseline span in working time of the project
    calendar up to the status date (ADR-0473's rule): whole once the baseline finish has passed,
    nothing before the baseline start or without a baseline finish, the elapsed share between."""
    bl_finish = to_offset(schedule, t.baseline_finish)
    if bl_finish is None:
        return 0.0
    if bl_finish <= status_off:
        return budget
    bl_start = to_offset(schedule, t.baseline_start)
    if bl_start is None or bl_start >= status_off or bl_finish <= bl_start:
        return 0.0
    return budget * (status_off - bl_start) / (bl_finish - bl_start)


def _index(
    metric_id: str,
    name: str,
    value: float | None,
    threshold: float,
    direction: Direction = Direction.GE,
    *,
    disclosed: tuple[int, ...] = (),
    population: int = 0,
) -> MetricResult:
    """Build an EVM index result; NA when the denominator was absent.

    ``direction`` defaults to GE because SPI and CPI really are "higher is better", but it
    is NOT a shared property of the family: TCPI is inverted by definition (MF-01,
    ADR-0410), so the caller states it rather than inheriting a wrong default silently.

    ``disclosed`` / ``population`` ride the result as ``count`` / ``population`` /
    ``offender_uids``: for CPI and TCPI the started, budgeted activities carrying no actual cost
    (ADR-0473 — a figure whose ACWP term read those as 0); for SPI the started, budgeted
    activities whose bookings' performed record earns a different value than their reported
    percent complete would (ADR-0511).
    """
    if value is None:
        return _na_index(metric_id, name)
    return MetricResult(
        metric_id,
        name,
        len(disclosed),
        population if disclosed or population else 1,
        round_half_up(value, 2),
        "ratio",
        evaluate(value, threshold, direction),
        threshold,
        direction,
        offender_uids=disclosed,
    )


@dataclass(frozen=True)
class EarnedSchedule:
    """The numeric core of a count-based Earned-Schedule SPI(t) calculation.

    ``es_minutes`` is the working-time offset of the EV-th planned (baseline) finish;
    ``at_minutes`` is the working time from project start to the status date; ``ev`` is
    the count of complete activities among them; ``planned_count`` the activities with a usable
    baseline finish. SPI(t) = ES / AT (< 1 == behind schedule).
    """

    es_minutes: float
    at_minutes: float
    ev: int
    planned_count: int

    @property
    def spi_t(self) -> float:
        return self.es_minutes / self.at_minutes


def earned_schedule(schedule: Schedule, tasks: Sequence[Task]) -> EarnedSchedule | None:
    """Earned-Schedule inputs for ``tasks``, or ``None`` when undefined (never fabricated).

    Shared by the schedule-level SPI(t) (:func:`compute_evm_indices`) and the per-WBS
    Earned-Schedule breakdown (``metrics/wbs_breakdown.py``). ES is a step function over
    the sorted baseline-finish offsets (count-based — no fractional earned schedule),
    capped at the last planned finish. Undefined (returns ``None``) when there is no
    positive status offset, no completions, or no planned baseline finishes.

    Only an activity ON the curve can earn a step of it (ADR-0588). Finished work that was never
    baselined used to count toward EV while adding no planned finish, so each such activity walked
    ES one planned finish further: one of four due activities done read 0.25, and the same job
    with three finished extras read 1.00.
    """
    status_off = to_offset(schedule, schedule.status_date)
    if status_off is None or status_off <= 0:
        return None
    curve = [
        (off, t.percent_complete >= 100.0)
        for t in tasks
        if (off := to_offset(schedule, t.baseline_finish)) is not None and off >= 0
    ]
    planned = sorted(off for off, _done in curve)
    ev = sum(done for _off, done in curve)
    if ev <= 0 or not planned:
        return None
    # ES is the offset of the EV-th planned finish (1-indexed), capped at the last one.
    es = float(planned[min(ev, len(planned)) - 1])
    return EarnedSchedule(
        es_minutes=es, at_minutes=float(status_off), ev=ev, planned_count=len(planned)
    )


def _spi_t(schedule: Schedule, tasks: list[Task]) -> MetricResult:
    """Count-based Earned-Schedule SPI(t) = Earned Schedule / Actual Time.

    Earned value (EV) = activities complete by the status date. Earned Schedule (ES) =
    the working-time offset of the EV-th planned (baseline) finish — a step function over
    the sorted baseline-finish offsets, not interpolated (this is a count-based index with
    no fractional earned schedule). SPI(t) = ES / AT, with AT = working time from project
    start to the status date. < 1 == behind schedule. No Acumen golden target exists for
    this index (informational; the golden schedules are not cost-loaded so the cost SPI is
    NA) — it is unit-tested on synthetic data.
    """
    es = earned_schedule(schedule, tasks)
    if es is None:
        return _na_index("spi_t", "SPI(t)")
    return MetricResult(
        "spi_t",
        "SPI(t)",
        es.ev,
        es.planned_count,
        round_half_up(es.spi_t, 2),
        "ratio",
        evaluate(es.spi_t, 1.0, Direction.GE),
        1.0,
        Direction.GE,
    )


def _spi_t_acumen(schedule: Schedule, tasks: list[Task]) -> MetricResult:
    """Acumen Fuse's per-activity SPI(t) — the Bible formula (ADR-0176):

        AVERAGE(IF(ActivityStatus="Complete",
                   (BaselineFinish-BaselineStart)/(ActualFinish-ActualStart),
                   ((BaselineFinish-BaselineStart)-(Finish-ProjectTimeNow))
                       /(ActualFinish-ActualStart)))

    Reverse-engineered against the Fuse Metric History on the operator's Hard_File series
    and EXACT on all three snapshots (0.80 / 1.14 / 1.25), and on the Large Test File pair
    (8.22 / 8.14 — R-47, ADR-0495, where the population rule was the whole residual):

    - population: every STARTED activity (an actual start), baselined or not; never-started
      tasks contribute nothing (their IF term references blank actuals). Fuse's own Record
      Count under SPI(t) — 717 / 726 on the Large Test File pair — is this population.
    - complete: the baseline-vs-actual elapsed CALENDAR ratio (BF-BS)/(AF-AS); an activity
      whose actual span is zero (instantaneous, e.g. a completed milestone) is excluded —
      proven by updated2/updated3, whose 8/10 zero-span completions would otherwise drag
      the average to 0.87/0.95 (Fuse says 1.14/1.25, the zero-span-excluded value).
    - no baseline: (BaselineFinish-BaselineStart) is (blank-blank) = 0 over the positive
      actual span — a 0 TERM, not an exclusion (Acumen evaluates a blank as 0, the same
      rule as the in-progress term below). Large Test File2's UIDs 7262 / 7551 (completed,
      never baselined) and both files' UID 7260 (in progress, never baselined) are the one
      and three contributors a baseline-gated population was missing: 8.24 → 8.22 and
      8.17 → 8.14. The members scored this way are disclosed on ``offender_uids``.
    - in progress: the denominator (ActualFinish-ActualStart) has a BLANK ActualFinish, which
      Acumen's engine evaluates to a 0 term — the activity dilutes the average but adds no
      earned ratio. Proven by `updated`: 6 completions average 0.93, Fuse says 0.80
      = the same sum over 7 (6 completions + 1 in-progress). Faithfully reproduced.

    A per-activity duration-efficiency average, NOT an Earned-Schedule index: it answers
    "how efficiently do started activities burn their baselined span" (>1 = faster than
    baselined), while :func:`_spi_t` answers "how far along the baseline curve is the work
    front vs elapsed time". They can legitimately disagree in DIRECTION on the same file.
    """
    status_dt = schedule.status_date
    ratios: list[float] = []
    contributing: list[int] = []
    unbaselined: list[int] = []
    for t in tasks:
        if t.actual_start is None:
            continue  # never started: the IF term references blank actuals — nothing to average
        if t.percent_complete >= 100.0 and t.actual_finish is not None:
            actual_span = (t.actual_finish - t.actual_start).total_seconds()
            if actual_span <= 0:
                continue  # zero-span completion (milestone) — excluded, proven vs Fuse
            if t.baseline_start is not None and t.baseline_finish is not None:
                baseline_span = (t.baseline_finish - t.baseline_start).total_seconds()
                ratios.append(baseline_span / actual_span)
            else:
                # no baseline: (blank - blank) = 0 over a positive actual span — a 0 term, not
                # an exclusion (R-47: Large Test File2's UIDs 7262 / 7551 are two of Fuse's 726)
                ratios.append(0.0)
                unbaselined.append(t.unique_id)
            contributing.append(t.unique_id)
        elif status_dt is not None:
            # started but incomplete: blank ActualFinish → Acumen evaluates the term to 0,
            # baseline or not (R-47: Large Test File's UID 7260 is Fuse's 717th contributor)
            ratios.append(0.0)
            contributing.append(t.unique_id)
            if t.baseline_start is None or t.baseline_finish is None:
                unbaselined.append(t.unique_id)
    if not ratios:
        return _na_index("spi_t_acumen", "SPI(t) — Acumen")
    value = sum(ratios) / len(ratios)
    return MetricResult(
        "spi_t_acumen",
        "SPI(t) — Acumen",
        len(contributing),
        len(ratios),
        round_half_up(value, 2),
        "ratio",
        evaluate(value, 1.0, Direction.GE),
        1.0,
        Direction.GE,
        offender_uids=tuple(unbaselined),
    )


# --------------------------------------------------------------------------------------
# Schedule variance in TIME (handbook §7.3.3.1 — SVt; Figs 7-12/7-13) — parity-isolated.
# Lightweight dataclasses (NOT MetricResult), kept out of the metric-dictionary coverage
# test and the Fuse ribbon, exactly like health_extra / logic_integrity / margin.
# --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class ActivityVariance:
    """One completed activity's schedule variance in working days (actual - baseline finish)."""

    unique_id: int
    variance_days: float  # positive == finished LATER than the baseline (unfavorable)


@dataclass(frozen=True)
class ScheduleVariance:
    """Schedule variance in **time** (working days) — the handbook §7.3.3.1 view.

    ``svt_days`` is the project-level Earned-Schedule time variance ``(ES - AT)`` in working
    days (``>= 0`` ahead of plan / favorable, ``< 0`` behind / unfavorable); ``None`` when ES is
    undefined (no status date, no completions, or no baseline finishes). ``es_days`` / ``at_days``
    are its components. The per-activity block is the count of completed activities carrying both
    an actual and a baseline finish, their mean finish variance, and the latest finishers.
    """

    svt_days: float | None
    es_days: float | None
    at_days: float | None
    completed: int
    mean_activity_variance_days: float | None
    worst: tuple[ActivityVariance, ...]
    #: Per-activity START variance (actual_start minus baseline_start, working days) for every task
    #: that has STARTED and carries a baseline start — surfaces in-progress slippage on a file
    #: that has been statused but has few completions (operator 2026-07-08). Same sign convention
    #: (positive = started later than planned / unfavorable).
    started: int = 0
    mean_start_variance_days: float | None = None
    worst_start: tuple[ActivityVariance, ...] = ()
    #: How many non-summary tasks carry a baseline finish (so the panel can distinguish "no
    #: baseline at all" from "baselined plan, no progress statused yet").
    baselined: int = 0


def compute_schedule_variance(
    schedule: Schedule, tasks: Sequence[Task], *, worst_cap: int = 15
) -> ScheduleVariance:
    """Schedule variance in time for ``tasks`` (project SVt = ES - AT; per-activity finish slip).

    SVt reuses the canonical :func:`earned_schedule` (so it can never diverge from SPI(t)).
    Per-activity variance is the working-time difference between an activity's actual and baseline
    finish on the schedule calendar, in working days; positive means it finished later than planned.
    Both are parity-isolated (returned as plain dataclasses, never a ``MetricResult``).
    """
    wmpd = schedule.calendar.working_minutes_per_day or 480
    es = earned_schedule(schedule, tasks)
    if es is None:
        svt_days = es_days = at_days = None
    else:
        svt_days = round_half_up((es.es_minutes - es.at_minutes) / wmpd, 1)
        es_days = round_half_up(es.es_minutes / wmpd, 1)
        at_days = round_half_up(es.at_minutes / wmpd, 1)

    variances: list[ActivityVariance] = []
    start_variances: list[ActivityVariance] = []
    baselined = 0
    for t in tasks:
        if to_offset(schedule, t.baseline_finish) is not None:
            baselined += 1
        actual = to_offset(schedule, t.actual_finish)
        baseline = to_offset(schedule, t.baseline_finish)
        if actual is not None and baseline is not None:
            var_days = round_half_up((actual - baseline) / wmpd, 1)
            variances.append(ActivityVariance(unique_id=t.unique_id, variance_days=var_days))
        # START variance: any activity that has actually started + carries a baseline start —
        # so a statused-but-mostly-unfinished schedule still shows its in-progress slippage.
        a_start = to_offset(schedule, t.actual_start)
        b_start = to_offset(schedule, t.baseline_start)
        if a_start is not None and b_start is not None:
            sv_days = round_half_up((a_start - b_start) / wmpd, 1)
            start_variances.append(ActivityVariance(unique_id=t.unique_id, variance_days=sv_days))
    completed = len(variances)
    started = len(start_variances)
    mean_var = (
        round_half_up(sum(v.variance_days for v in variances) / completed, 1) if completed else None
    )
    mean_start = (
        round_half_up(sum(v.variance_days for v in start_variances) / started, 1)
        if started
        else None
    )
    # the latest finishers / starters first (largest positive variance), capped for the UI
    worst = tuple(sorted(variances, key=lambda v: v.variance_days, reverse=True)[:worst_cap])
    worst_start = tuple(
        sorted(start_variances, key=lambda v: v.variance_days, reverse=True)[:worst_cap]
    )
    return ScheduleVariance(
        svt_days=svt_days,
        es_days=es_days,
        at_days=at_days,
        completed=completed,
        mean_activity_variance_days=mean_var,
        worst=worst,
        started=started,
        mean_start_variance_days=mean_start,
        worst_start=worst_start,
        baselined=baselined,
    )
