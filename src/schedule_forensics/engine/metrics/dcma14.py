"""DCMA 14-point assessment — the primary Acumen-parity schedule-health framework.

Reproduces Acumen Fuse's "Fuse® Analyst Report" ribbon for Project2/Project5
(`docs/PLAN/PARITY-TARGETS.md §B`). Each check returns a :class:`MetricResult`
(count / population / measured value / threshold / pass-fail / offender UIDs). Float
and critical-path inputs come from the CPM engine (ADR-0010); date checks use the
schedule's stored dates and ``status_date`` (the data date is metric-relevant: BEI,
Missed and the invalid-date checks change as it advances).

Definitions validated against the golden P2/P5 exports (counts/percentages match
exactly) with one documented residual (ADR-0012): **High Float** counts one fewer
incomplete activity than Acumen (43/40 vs 44/41) because Acumen reads MS Project's
progress-aware total float for a single near-status activity per project; the
pass/fail (≫5%) is unaffected. Tracked for M9.
"""

from __future__ import annotations

import datetime as dt
from collections import Counter

from schedule_forensics.engine.cpm import (
    CPMResult,
    _network,
    _offset_to_wall,
    compute_cpm,
    execution_calendar_of,
)
from schedule_forensics.engine.metrics._common import (
    CheckStatus,
    Direction,
    MetricResult,
    activity_calendar_day_minutes,
    activity_day_minutes,
    acumen_duration_field,
    acumen_total_float_field,
    effective_total_float,
    evaluate,
    forty_four_days_min,
    is_incomplete,
    non_summary,
    percent,
    round_half_up,
    to_offset,
)
from schedule_forensics.model.relationship import RelationshipType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task

#: MS Project hard/mandatory constraints (DCMA-05). SNET/FNET are soft (excluded).
_HARD_CONSTRAINTS = frozenset(
    {ConstraintType.MSO, ConstraintType.MFO, ConstraintType.SNLT, ConstraintType.FNLT}
)
#: Injected delay for the critical-path test (DCMA-12), in working DAYS — converted
#: on the schedule's own calendar at test time.
_CRITICAL_PATH_TEST_DELAY_DAYS = 100


def compute_dcma14(
    schedule: Schedule,
    cpm_result: CPMResult | None = None,
    *,
    acumen_parity: bool = False,
) -> dict[str, MetricResult]:
    """Compute all 14 DCMA checks, keyed by id (``"DCMA01"`` … ``"DCMA14"`` with
    ``DCMA04`` split into FS / SS-FF / SF rows and ``DCMA09`` into forecast / actual rows to
    mirror the Acumen ribbon).

    ``acumen_parity`` (default off) switches the checks to Acumen Fuse's exact definitions, taken
    verbatim from the NASA Acumen metric library (``NASA_Metrics_Complete_*.aft``) and verified
    UID-exact against Acumen's flagged-task detail on the operator's Large Test File / File2
    (ADR-0280). The unifying rule is Acumen's population filter **Baseline Duration > 0**, where its
    Baseline Duration is Fuse's WHOLE-DAY field — half-even on the ACTIVITY's own calendar day, so
    a baseline under half a day of its own calendar reads as 0 (R-76, ADR-0518: the 24-hour
    Hard_File's 480-minute baselines on a "24 Hours" calendar leave the population). Under parity
    the work checks (Logic 01, SS/FF 04, Hard 05, High/Neg float 06/07, High duration 08, Resources
    10, Missed 11) scope to baselined activities (a baseline field of at least one day) — and the
    "8. High Duration" tile reads that field against 44. Milestone-ness is neither an inclusion
    nor an exclusion (the library sets ``IncludeMilestone = 1``, so milestones are not filtered as
    a CLASS — the milestone-exclusion scope, ADR-0277/0278, was a coincidental proxy and is
    superseded) — but the baseline-duration predicate still applies to them, so an ordinary
    zero-baseline-duration milestone IS excluded by the filter and only a milestone carrying >= 1
    whole working day of baseline duration stays (audit F5 adjudication, ADR-0367: presence-of-
    baseline was tested as the alternative reading and fails the ADR-0280 pins; the library's
    non-DCMA "Missing Logic" family carries an EMPTY filter — all non-summary activities,
    milestones included — and is mirrored by ``schedule_quality``/``ribbon``, NOT by this check).
    It also compares Total Float in whole days; flags **Resources** on
    ``Baseline Cost = 0 AND Baseline Work = 0`` (not "no resource name"); scores **CPLI** on the
    stored float + stored finish (folds in ADR-0279); and scores **BEI** with Acumen's two-term
    denominator.

    Default off keeps the pure-logic / forensic behaviour and is **byte-identical** to before, so
    the P2/P5 golden parity gate is unaffected (they carry no sub-day baselines). The deployed tool
    exposes this as a single per-analysis "Acumen parity mode" toggle."""
    tasks = non_summary(schedule)
    real_ids = {t.unique_id for t in tasks}
    incomplete = [t for t in tasks if is_incomplete(t)]
    pct_by = {t.unique_id: t.percent_complete for t in tasks}
    n_inc = len(incomplete)

    # Acumen-parity population (ADR-0280): Acumen's DCMA metrics filter on Baseline Duration > 0,
    # in whole days (a sub-half-day baseline reads as 0). Parity scopes the work checks to
    # activities with a baseline field of at least one day. Milestones are not excluded as a class
    # (IncludeMilestone=1; the ADR-0277/0278 milestone scope was a proxy), but the duration
    # predicate applies to them too — a zero-baseline-duration milestone falls out HERE, by
    # design (ADR-0367). Default = the full non-summary population (byte-identical).
    by_uid = {c.uid: c for c in schedule.calendars}

    # …and "Baseline Duration > 0" is Fuse's Baseline Duration FIELD — whole days, half-even, of
    # the ACTIVITY's own CALENDAR day, the elapsed flag ignored (R-76, ADR-0518): a 480-minute
    # baseline on the 24-hour Hard_File's "24 Hours" calendar is 0.33 → 0, so its two activities
    # (302 / 385) leave every parity population — the ribbon's Negative Float ratio is 11 / 12
    # (0.92), not 11 / 14 (0.79), and its "9. Invalid Forecast Dates" detail lists UID 267 alone
    # where the unfiltered Quick-Add metric lists 267 / 302 / 385.
    def _baselined(t: Task) -> bool:
        day = activity_calendar_day_minutes(schedule, t, by_uid)
        # every tile's filter also says IncludeHammock = false: level-of-effort work is out
        return (t.is_summary or not t.is_level_of_effort) and acumen_duration_field(
            t.baseline_duration_minutes or 0, day
        ) > 0

    ap_tasks = [t for t in tasks if _baselined(t)] if acumen_parity else tasks
    ap_inc = [t for t in incomplete if _baselined(t)] if acumen_parity else incomplete
    ap_inc_uids = {t.unique_id for t in ap_inc}
    n_ap_inc = len(ap_inc)

    # logic links restricted to the activity network
    links = [
        r
        for r in schedule.relationships
        if r.predecessor_id in real_ids and r.successor_id in real_ids
    ]
    n_links = len(links)
    has_pred: set[int] = set()
    has_succ: set[int] = set()
    npred: Counter[int] = Counter()
    for r in links:
        has_succ.add(r.predecessor_id)
        has_pred.add(r.successor_id)
        npred[r.successor_id] += 1

    if acumen_parity:  # the library's NumberOf… fields count a summary at the other end (02-04)
        on = {t.unique_id for t in schedule.tasks if t.is_active}
        both = [
            r for r in schedule.relationships if r.predecessor_id in on and r.successor_id in on
        ]
        has_succ = {r.predecessor_id for r in both}
        has_pred = {r.successor_id for r in both}

    result = cpm_result if cpm_result is not None else compute_cpm(schedule)
    tf = {uid: t.total_float for uid, t in result.timings.items()}
    status_off = to_offset(schedule, schedule.status_date)

    # Total Float basis: minute-grain (pure logic, default) or Fuse's FIELD under parity — the
    # stored slack in whole days rounded HALF-TO-EVEN (ADR-0280's -0.29 → 0; ADR-0514's 196
    # half-day displays: -0.5 → 0 is not negative, 44.5 → 44 is not high) of the ACTIVITY's own
    # day — a task calendar's, 1440 for an elapsed slack (then raw), else the project's (R-75,
    # ADR-0516: the 24-hour Hard_File's 49,680-minute slack is 34 days of its 24 Hours calendar,
    # not 104 project-days, and Fuse's High Float reads 0 there).
    def _fuse_field(t: Task, eff: float) -> float:
        return acumen_total_float_field(t, eff, activity_day_minutes(schedule, t, by_uid))

    def _negative_float(t: Task) -> bool:
        eff = effective_total_float(t, tf.get(t.unique_id, 0))
        return _fuse_field(t, eff) < 0 if acumen_parity else eff < 0

    out: dict[str, MetricResult] = {}

    # DCMA-01 Logic — incomplete activities missing a predecessor and/or successor. A link to a
    # milestone still gives an activity an end (has_pred/has_succ are built from ALL links). Under
    # parity the population is baselined activities (Acumen's Logic filters Baseline Duration > 0).
    logic_off = tuple(
        t.unique_id for t in ap_inc if t.unique_id not in has_pred or t.unique_id not in has_succ
    )
    out["DCMA01"] = _r(
        "DCMA01", "Logic", len(logic_off), n_ap_inc, "%", 5.0, Direction.LE, logic_off
    )

    # DCMA-02 Leads / DCMA-03 Lags / DCMA-04 relationship types.
    #
    # Parity (ADR-0585) is the library's own arithmetic: ``SUM(NumberOfLeads)``,
    # ``SUM(NumberOfLags)`` and ``SUM(NumberofPredecessors - FS - SF)``, each over
    # ``SUM(NumberOfPredecessors)`` of the FILTERED activities (planned + in-progress, Baseline
    # Duration > 0). So a tile counts LINKS — Fuse prints 8 lags for the Large Test File over the
    # 5 activities its grid lists — and its denominator is the links INTO that population (1,463
    # there: 93 SS/FF is 0.06), not every link of the file (2,702: 0.03). ``offender_uids`` stays
    # the activities, as in DCMA-09. An un-baselined file has no such link, and Fuse prints N/A.
    #
    # Two clauses come from the library's text alone, because no committed file links a summary
    # (UNVERIFIED against Fuse): the Leads and Lags filters carry ``IncludeSummary = true``, and a
    # summary counts as a predecessor.
    #
    # Pure logic keeps the DCMA handbook's reading: distinct incomplete successors over all links.
    if acumen_parity:
        active = {t.unique_id: t for t in schedule.tasks if t.is_active}
        into = [r for r in schedule.relationships if r.predecessor_id in active]
        lag_uids = ap_inc_uids | {
            uid for uid, t in active.items() if t.is_summary and is_incomplete(t) and _baselined(t)
        }
        lag_links = [r for r in into if r.successor_id in lag_uids]
        type_links = [r for r in into if r.successor_id in ap_inc_uids]
        n_lag_links = len(lag_links)
        lead_marks = [r.successor_id for r in lag_links if r.lag_minutes < 0]
        lag_marks = [r.successor_id for r in lag_links if r.lag_minutes > 0]
        n_leads, n_lags = len(lead_marks), len(lag_marks)
        ssff_links = type_links
    else:
        type_links = links
        n_lag_links = n_links
        open_links = [r for r in links if pct_by.get(r.successor_id, 0.0) < 100.0]
        lead_marks = [r.successor_id for r in open_links if r.lag_minutes < 0]
        lag_marks = [r.successor_id for r in open_links if r.lag_minutes > 0]
        n_leads, n_lags = len(set(lead_marks)), len(set(lag_marks))
        ssff_links = open_links
    n_type_links = len(type_links)
    leads = tuple(dict.fromkeys(lead_marks))
    lags = tuple(dict.fromkeys(lag_marks))
    out["DCMA02"] = MetricResult(
        "DCMA02",
        "Leads",
        n_leads,
        n_lag_links,
        float(n_leads),
        "count",
        CheckStatus.NOT_APPLICABLE
        if n_lag_links == 0
        else evaluate(float(n_leads), 0.0, Direction.EQ),
        0.0,
        Direction.EQ,
        leads,
    )
    out["DCMA03"] = _r("DCMA03", "Lags", n_lags, n_lag_links, "%", 5.0, Direction.LE, lags)

    # The FS share has no tile of its own in the library ("4. SS/FF Relations" says "Should be
    # lower than 10%" of the same links); it is taken over the SAME links as the other two, so
    # that the three shares are shares of one population and add up.
    fs = sum(1 for r in type_links if r.type is RelationshipType.FS)
    ssff = tuple(
        r.successor_id for r in ssff_links if r.type in (RelationshipType.SS, RelationshipType.FF)
    )
    sf = tuple(r.successor_id for r in ssff_links if r.type is RelationshipType.SF)
    out["DCMA04_FS"] = _r(
        "DCMA04_FS", "FS Relationships", fs, n_type_links, "%", 90.0, Direction.GE, ()
    )
    out["DCMA04_SSFF"] = _r(
        "DCMA04_SSFF", "SS/FF Relationships", len(ssff), n_type_links, "%", None, None, ssff
    )
    out["DCMA04_SF"] = _r(
        "DCMA04_SF", "SF Relationships", len(sf), n_type_links, "%", None, None, sf
    )

    # DCMA-05 Hard constraints. Default scores over all non-summary activities; parity scopes to
    # baselined incomplete activities (Acumen's Hard filter is Baseline Duration > 0, Complete = 0).
    hard_pop = ap_inc if acumen_parity else tasks
    hard = tuple(t.unique_id for t in hard_pop if t.constraint_type in _HARD_CONSTRAINTS)
    out["DCMA05"] = _r(
        "DCMA05", "Hard Constraints", len(hard), len(hard_pop), "%", 5.0, Direction.LE, hard
    )

    # DCMA-06 High float — incomplete activities with total float > 44 working days
    # (the day threshold converts on this schedule's own calendar).
    forty_four = forty_four_days_min(schedule)
    # High Float — incomplete activities with total float > 44 working days. Scored on the source
    # tool's STORED Total Slack when present (matches Acumen on progressed files — verified 44/44 on
    # the authoritative Project2/Project5 exports, closing the former recomputed-float residual,
    # ADR-0012/ADR-0109), else the recomputed CPM float (ADR-0080). Under parity the baselined
    # population KEEPS milestones (Acumen's High-Float detail includes baselined milestones) and the
    # threshold is applied in whole days of the activity's own calendar (ADR-0280, ADR-0516).
    high_pop = ap_inc if acumen_parity else incomplete
    high_float = tuple(
        t.unique_id
        for t in high_pop
        if (
            _fuse_field(t, effective_total_float(t, tf.get(t.unique_id, 0))) > 44
            if acumen_parity
            else effective_total_float(t, tf.get(t.unique_id, 0)) > forty_four
        )
    )
    out["DCMA06"] = _r(
        "DCMA06", "High Float", len(high_float), len(high_pop), "%", 5.0, Direction.LE, high_float
    )

    # DCMA-07 Negative float — incomplete activities with total float < 0. Scored on the source
    # tool's STORED Total Slack when present (Acumen fidelity on progressed files), else the
    # recomputed CPM float (ADR-0080).
    neg_pop = ap_inc if acumen_parity else incomplete
    neg = tuple(t.unique_id for t in neg_pop if _negative_float(t))
    out["DCMA07"] = _r(
        "DCMA07", "Negative Float", len(neg), len(neg_pop), "%", 0.0, Direction.EQ, neg
    )

    # DCMA-08 High duration — incomplete activities with baseline duration > 44 days. Under parity
    # (R-76, ADR-0518) the tile is Fuse's Baseline Duration FIELD > 44 — whole days, half-even, of
    # the activity's own CALENDAR day with the elapsed flag ignored (a 30-calendar-day elapsed
    # baseline is 90 project-days and high; a 103.5-project-day baseline on a "24 Hours" calendar
    # is 34.5 → 34 and not) — over the baselined-incomplete population: Large Test File 87 / 927 →
    # the ribbon's 0.09 (every incomplete activity, 1,024, would print 0.08; File2 86 / 904 → 0.10,
    # not 0.09). Reading the whole-day field at 44 < d < 44.5 follows ADR-0514's float
    # classifications — no oracle activity sits there (UNVERIFIED at the tie). The pure-logic mode
    # keeps raw minutes against 44 project-days (44 x 1440 for an elapsed baseline) over every
    # incomplete activity.
    if acumen_parity:
        high_dur = tuple(
            t.unique_id
            for t in ap_inc
            if acumen_duration_field(
                t.baseline_duration_minutes or 0, activity_calendar_day_minutes(schedule, t, by_uid)
            )
            > 44
        )
        high_dur_pop = n_ap_inc
    else:
        high_dur = tuple(
            t.unique_id
            for t in incomplete
            if t.baseline_duration_minutes is not None
            and t.baseline_duration_minutes > (44 * 1440 if t.duration_is_elapsed else forty_four)
        )
        high_dur_pop = n_inc
    out["DCMA08"] = _r(
        "DCMA08", "High Duration", len(high_dur), high_dur_pop, "%", 5.0, Direction.LE, high_dur
    )

    # DCMA-09 Invalid dates — Acumen Fuse computes **two** metrics here, not one, and the NASA
    # library declares a DIFFERENT population for each (R-79, ADR-0520). Both are scored on the
    # source tool's STORED start/finish fields, which carry progress/reschedule state, NOT the
    # pure-logic recomputed CPM early dates (ADR-0176) — recomputed CPM stays the fallback for a
    # file that carries no stored dates.
    #
    #   "9. Invalid Forecast Dates"  SUM((((EarlyStart<ProjectTimeNow) * (ActualStart="")) +
    #                                    ((EarlyFinish<ProjectTimeNow) * (ActualFinish=""))) * 1)
    #       PrimaryFilter: IncludePlanned=true, IncludeInProgress=true, IncludeComplete=FALSE
    #       → the **incomplete** population ("planned or in-progress", says its own Remarks).
    #   "9. Invalid Actual Dates"    SUM(((ActualStart>ProjectTimeNow) +
    #                                     (ActualFinish>ProjectTimeNow)) * 1)
    #       PrimaryFilter: IncludePlanned=FALSE, IncludeInProgress=true, IncludeComplete=true
    #       → the **started-or-complete** population ("in-progress or complete").
    #
    # Both formulas SUM two terms per activity, so the numerator counts **FIELDS**: an activity
    # whose stored start AND stored finish both precede the data date with no actuals contributes
    # 2. That is ADR-0283's documented "Fuse counts fields, we count activities" divergence, and
    # Fuse is right — Large Test File2 displays 322 fields over 170 activities. Under parity we
    # count fields; the default (pure-logic DCMA) keeps the handbook's activity count, and
    # ``offender_uids`` stays the activity list in both modes (the UI labels it "N activities").
    #
    # Two populations cannot share one denominator, so the check is TWO MetricResults — exactly
    # as DCMA-04 is already three (``DCMA04_FS`` / ``_SF`` / ``_SSFF``). Both keys are present in
    # BOTH modes: a key set that varied by mode would break every consumer that enumerates it.
    # Under parity each is additionally scoped to the baselined population (ADR-0280/0367/0518).
    # Measured against Fuse's own ribbon cells: Large Test File2 322 / 904 → 0.36 (every baselined
    # 1,568 → 0.21, every incomplete 998 → 0.32) and 4 / 752 → 0.01 (the unfiltered
    # started-or-complete 816 cannot print 0.01); Hard_File_updated2 30 / 58 → 0.52 (84 → 0.36);
    # the 24-hour Hard_File 1 / 12 → 0.08 (82 → 0.01); EVM1 8 / 8 → 1.00. ``Hard_File`` carries no
    # started-or-complete activity at all and Fuse prints **N/A** for its Invalid Actual Dates
    # tile — the empty population carrying "no figure", as ADR-0519 established.
    #
    # UNVERIFIED (ADR-0520): the corpus does not determine the completion-state boundary. Three
    # forecast-side rules and six actual-side rules all reproduce 16 of 16 Fuse tiles and
    # disagree on 0 of the 8,190 activities in the 24 committed fixtures, so ``is_incomplete``
    # (the repo's DCMA convention) is a choice the evidence cannot yet refute or confirm.
    started_or_complete = [t for t in tasks if t.actual_start is not None or not is_incomplete(t)]
    fore_pop = ap_inc if acumen_parity else tasks
    act_pop = [t for t in started_or_complete if _baselined(t)] if acumen_parity else tasks
    status_dt = schedule.status_date

    def _forecast_fields(t: Task) -> int:
        """Fuse's two forecast terms, counted separately (the Formula SUMs them)."""
        if status_dt is None:
            return 0
        n = 0
        if t.actual_start is None and t.start is not None and t.start < status_dt:
            n += 1
        if t.actual_finish is None and t.finish is not None and t.finish < status_dt:
            n += 1
        # no stored dates at all — fall back to the recomputed CPM early start (ADR-0176)
        if (
            n == 0
            and t.start is None
            and t.finish is None
            and is_incomplete(t)
            and t.actual_start is None
            and status_off is not None
            and t.unique_id in result.timings
            and result.timings[t.unique_id].early_start < status_off
        ):
            n = 1
        return n

    def _actual_fields(t: Task) -> int:
        """Fuse's two actual-date terms, counted separately."""
        if status_dt is None:
            return 0
        n = 0
        if t.actual_start is not None and t.actual_start > status_dt:
            n += 1
        if t.actual_finish is not None and t.actual_finish > status_dt:
            n += 1
        return n

    for key, name, pop, fields in (
        ("DCMA09", "Invalid Forecast Dates", fore_pop, _forecast_fields),
        ("DCMA09_ACTUAL", "Invalid Actual Dates", act_pop, _actual_fields),
    ):
        marks = [(t.unique_id, fields(t)) for t in pop]
        offenders = tuple(uid for uid, n in marks if n)
        count = sum(n for _uid, n in marks) if acumen_parity else len(offenders)
        if status_dt is None:
            # without a data date neither condition can be assessed — NA, not a fabricated PASS
            out[key] = MetricResult(
                key, name, 0, len(pop), 0.0, "%", CheckStatus.NOT_APPLICABLE, 0.0, Direction.EQ
            )
        else:
            out[key] = _r(key, name, count, len(pop), "%", 0.0, Direction.EQ, offenders)

    # DCMA-10 Resources — activities carrying no resource loading. Default (pure logic): incomplete,
    # real-duration activities with no named resource. Parity: Acumen flags on Baseline Cost = 0 AND
    # Baseline Work = 0 over baselined incomplete Normal activities (ADR-0280) — a task can have no
    # named resource yet still carry baseline work/cost (the MSP unassigned-work placeholder),
    # which Acumen does NOT flag; the baseline figures, not the name, are the discriminator.
    if acumen_parity:
        res_pop = [t for t in ap_inc if not t.is_milestone]
        no_res = tuple(
            t.unique_id
            for t in res_pop
            if (t.budgeted_cost or 0) == 0 and (t.baseline_work_minutes or 0) == 0
        )
        res_den = len(res_pop)
    else:
        candidates = [t for t in incomplete if t.duration_minutes > 0]
        no_res = tuple(t.unique_id for t in candidates if not t.resource_names)
        res_den = len(candidates)
    out["DCMA10"] = _r("DCMA10", "Resources", len(no_res), res_den, "%", 5.0, Direction.LE, no_res)

    # DCMA-11 Missed: baselined-due-by-status activities not finished on time. Parity uses
    # Acumen's exact predicate (Finish > Baseline Finish over baselined, baseline-finish ≤ data-date
    # activities, ADR-0280); default keeps the on-time-actual-finish form (both keep milestones).
    missed_due = [
        t
        for t in (ap_tasks if acumen_parity else tasks)
        if t.baseline_finish is not None
        and status_dt is not None
        and t.baseline_finish <= status_dt
    ]
    if acumen_parity:
        missed = tuple(
            t.unique_id
            for t in missed_due
            if t.finish is not None
            and t.baseline_finish is not None
            and t.finish > t.baseline_finish
        )
    else:
        missed = tuple(
            t.unique_id
            for t in missed_due
            if not (
                t.percent_complete >= 100.0
                and t.actual_finish is not None
                and t.baseline_finish is not None
                and t.actual_finish <= t.baseline_finish
            )
        )
    out["DCMA11"] = _r(
        "DCMA11", "Missed Activities", len(missed), len(missed_due), "%", 5.0, Direction.LE, missed
    )

    # DCMA-12 Critical path test — a delay on a critical activity must flow to the finish.
    out["DCMA12"] = _critical_path_test(schedule, result)

    # DCMA-13 CPLI: (crit-path length + project total float) / crit-path length. Under parity
    # the STORED progress-aware float + STORED remaining duration (ADR-0279, folded into the
    # single parity mode by ADR-0280), the float being Fuse's Total Float FIELD — days of each
    # activity's own day — over the tile's own filter (ADR-0585).
    float_field = (
        {
            t.unique_id: _fuse_field(t, effective_total_float(t, tf.get(t.unique_id, 0)))
            for t in ap_inc
        }
        if acumen_parity
        else None
    )
    out["DCMA13"] = _cpli(result, status_off, schedule, float_field)

    # DCMA-14 BEI — see compute_bei (ADR-0089). Factored out so the grouping/breakdown UI can
    # score BEI per group without a CPM re-solve (pure counts), one source of truth. Parity uses
    # Acumen's two-term denominator (ADR-0280).
    out["DCMA14"] = compute_bei(schedule, acumen_parity=acumen_parity)

    return out


def compute_bei(schedule: Schedule, *, acumen_parity: bool = False) -> MetricResult:
    """DCMA-14 Baseline Execution Index — Acumen "BEI - Value Tasks" (ADR-0176; corrects
    ADR-0089/ADR-0085):

        countif(PercentComplete,"=100%") / SUM(IF(BaselineFinish<=ProjectTimeNow,1))

    over the Normal-activity filter (Normal=true, Milestone=false, Summary=false), where BOTH
    terms are scored on the SAME cumulative population — Normal tasks baselined to finish by
    the data date. Numerator = complete among the baselined-due; denominator = the
    baselined-due. ADR-0089 scored the numerator over ALL Normal tasks (complete-anywhere),
    which coincidentally matched the goldens (no early out-of-window completions there) but
    diverged on the operator's Hard_File_updated series (engine 0.55 vs Acumen 0.27): tasks
    completed AHEAD of a not-yet-due baseline inflated the numerator. Complete-among-due
    matches EVERY Acumen oracle: Project2 0.74, Project5 0.59, Hard_File_updated 0.27,
    updated2 0.59, updated3 0.47 (and the Large-File ribbon). No baseline-duration filter and
    no missing-baseline term (ADR-0085 added both; disproved). Pure counts — no CPM — so the
    grouping UI can score it per group cheaply.

    ``acumen_parity`` (ADR-0280) instead evaluates the NASA-library ``14. BEI`` formula over
    the Normal+Milestone population: numerator = complete activities with ``BaselineDuration > 0``;
    denominator = (baseline-finish ≤ data-date AND ``BaselineDuration > 0``) PLUS activities that
    carry a duration but are MISSING a baseline (no baseline start or finish). ``BaselineDuration``
    is Fuse's FIELD — whole days, half-even, of the activity's own calendar day (R-76, ADR-0518) —
    as in every other parity population: a full PROJECT day of minutes admitted the 24-hour
    Hard_File's 480-minute baselines and read 0.83 for Fuse's 0.85 (ADR-0585). Verified UID-exact on
    the operator's Large Test File (0.52) / File2 (0.53). The default form above stays validated
    against Project2/5 and the Hard_File series.
    """
    status_dt = schedule.status_date
    if acumen_parity:
        by_uid = {c.uid: c for c in schedule.calendars}
        # Normal + Milestone, IncludeHammock = false (level-of-effort work is out)
        pop = [t for t in non_summary(schedule) if not t.is_level_of_effort]

        def _days(t: Task, minutes: int | None) -> int:
            """Fuse's *Original* / *Baseline Duration* field: whole days of the own calendar."""
            day = activity_calendar_day_minutes(schedule, t, by_uid)
            return acumen_duration_field(minutes or 0, day)

        def _bd_day(t: Task) -> bool:
            return _days(t, t.baseline_duration_minutes) > 0

        bei_complete = sum(1 for t in pop if _bd_day(t) and t.percent_complete >= 100.0)
        den_due = sum(
            1
            for t in pop
            if _bd_day(t)
            and t.baseline_finish is not None
            and status_dt is not None
            and t.baseline_finish <= status_dt
        )
        den_nobaseline = sum(
            1
            for t in pop
            if (_days(t, t.duration_minutes) or _days(t, t.baseline_duration_minutes))
            and (t.baseline_start is None or t.baseline_finish is None)
        )
        bei_den = den_due + den_nobaseline
        bei_offenders = tuple(
            t.unique_id
            for t in pop
            if _bd_day(t)
            and t.baseline_finish is not None
            and status_dt is not None
            and t.baseline_finish <= status_dt
            and t.actual_finish is None
        )
    else:
        bei_normal = [t for t in non_summary(schedule) if not t.is_milestone]
        bei_due = [
            t
            for t in bei_normal
            if t.baseline_finish is not None
            and status_dt is not None
            and t.baseline_finish <= status_dt
        ]
        bei_complete = sum(1 for t in bei_due if t.percent_complete >= 100.0)
        bei_den = len(bei_due)
        # the activities dragging BEI below 1.0 — baselined-due Normal tasks not finished (citable)
        bei_offenders = tuple(t.unique_id for t in bei_due if t.actual_finish is None)
    if bei_den and status_dt is not None:
        bei = bei_complete / bei_den
        return MetricResult(
            "DCMA14",
            "BEI",
            bei_complete,
            bei_den,
            round_half_up(bei, 2),
            "ratio",
            evaluate(bei, 0.95, Direction.GE),
            0.95,
            Direction.GE,
            bei_offenders,
        )
    return MetricResult(
        "DCMA14",
        "BEI",
        bei_complete,
        bei_den,
        0.0,
        "ratio",
        CheckStatus.NOT_APPLICABLE,
        0.95,
        Direction.GE,
    )


def _r(
    metric_id: str,
    name: str,
    count: int,
    population: int,
    unit: str,
    threshold: float | None,
    direction: Direction | None,
    offenders: tuple[int, ...],
) -> MetricResult:
    """Build a percentage-valued :class:`MetricResult` and evaluate it.

    An empty population is NOT_APPLICABLE, never a fabricated ``0%`` — a GE-direction
    check (FS Relationships ≥ 90%) would otherwise FAIL with zero offenders on a
    schedule with no logic links at all (an offender-less finding then violates the §6
    citation contract downstream).
    """
    value = percent(count, population)
    status = (
        CheckStatus.NOT_APPLICABLE if population == 0 else evaluate(value, threshold, direction)
    )
    return MetricResult(
        metric_id,
        name,
        count,
        population,
        value,
        unit,
        status,
        threshold,
        direction,
        offenders,
    )


def _critical_path_test(schedule: Schedule, result: CPMResult) -> MetricResult:
    """Inject a delay on the lowest-UID critical activity; the project finish must move
    by exactly as much as that activity's own finish does (a continuous, controlling critical
    path). 0 == pass.

    The delay goes in through the solver's own ``duration_overrides`` hook (ADR-0585), never by
    rewriting the stored duration: a resource-driven activity's legs are sized as work ÷ units ÷
    STORED duration, so a longer stored duration shrank the ratio and the legs kept their length;
    and a started activity's finish is placed by its REMAINING duration. Either way nothing moved,
    and "the project moved as far as the activity did" was answered 0 = 0, a PASS, on ten of the
    thirty schedules the operator ran through Fuse. So a PASS also requires that the activity moved:
    one that a finish pin holds still has absorbed the delay, which is the failure this check
    exists to find."""
    by_id = {t.unique_id: t for t in schedule.tasks}
    targets = [
        tid
        for tid in result.critical_path
        if tid in by_id
        and by_id[tid].duration_minutes > 0
        and not by_id[tid].is_summary
        and by_id[tid].is_active  # inactive tasks are off the network (ADR-0128)
        # ADR-0476 kept a recorded-complete activity out of the targets here: it is IMMOVABLE, so
        # an injected delay cannot move the finish, and DCMA-12 asks whether the REMAINING path is
        # continuous. Since R-71 (ADR-0527) ``critical_path`` itself never holds one — MS Project
        # stores Critical = No on every finished activity — so the rule lives in the engine and
        # this list needs no second copy of it (a copy no product path could reach).
    ]
    if not targets:
        return MetricResult(
            "DCMA12",
            "Critical Path Test",
            0,
            0,
            0.0,
            "count",
            CheckStatus.NOT_APPLICABLE,
            0.0,
            Direction.EQ,
        )
    target = by_id[min(targets)]
    uid = target.unique_id
    # 100 days on the activity's OWN axis: an off-calendar activity's duration minutes are its own
    # calendar's (wall-clock for an elapsed one), so project minutes would re-interpret the delay
    # (QC audit D3).
    axis = execution_calendar_of(schedule, target) or schedule.calendar
    delay = _CRITICAL_PATH_TEST_DELAY_DAYS * axis.working_minutes_per_day
    # The override of a started activity whose file records where its work resumes IS a remaining
    # duration (``cpm._resume_bounds``); every other activity runs its whole duration.
    remaining = target.remaining_duration_minutes
    resumes = target.actual_start is not None and (target.resume or target.stop) is not None
    current = remaining if resumes and remaining else target.duration_minutes
    # `result` already proved the network schedulable; only a duration grew, so this
    # recompute cannot newly cycle/refuse — any CPMError propagates (fail loud).
    slipped = compute_cpm(schedule, duration_overrides={uid: current + delay})

    def _wall(offset: int, wall: dt.datetime | None) -> dt.datetime:
        return wall or _offset_to_wall(
            schedule.project_start, offset, schedule.calendar, role="finish"
        )

    old, new = result.timings[uid], slipped.timings[uid]
    own = new.early_finish - old.early_finish
    own_wall = _wall(new.early_finish, new.early_finish_wall) - _wall(
        old.early_finish, old.early_finish_wall
    )
    # An activity with nothing unfinished behind it drives nothing: the "project finish" follows it
    # only because it is itself the last to finish. That is the project's end when it is the ONLY
    # unfinished open end, and cut logic when there is another (Project5 FX05: the links into the
    # completion chain were deleted, and the check read PASS where Fuse reads x). The links are the
    # solver's own, so one into a summary counts for the children it is carried to.
    unfinished = {t.unique_id for t in non_summary(schedule) if is_incomplete(t)}
    succs = _network(schedule).succs
    drivers = {u for u in unfinished if any(link[0] in unfinished for link in succs.get(u, ()))}
    cut_loose = uid not in drivers and bool(unfinished - drivers - {uid})

    # The finish has to follow as far as the activity went: an activity that did not move has
    # swallowed the delay (a finish pin holds it), and a finish that fell short had room to absorb
    # it. On one calendar that is exact in working minutes. Where activities run on calendars of
    # their own the same slip lands on other weekends and holidays down the chain, so there the
    # INSTANTS are compared and less than a week of a 100-day slip is that re-landing, not room
    # (the library asks for a finish delayed "in proportion").
    finish_moved = slipped.project_finish - result.project_finish
    finish_moved_wall = _wall(slipped.project_finish, slipped.project_finish_wall) - _wall(
        result.project_finish, result.project_finish_wall
    )
    mixed = any(t.early_finish_wall is not None for t in slipped.timings.values())
    moved = (
        (own > 0 or own_wall > dt.timedelta(0))
        and not cut_loose
        and (finish_moved >= own or (mixed and own_wall - finish_moved_wall < dt.timedelta(days=7)))
    )
    measured = 0.0 if moved else 1.0
    return MetricResult(
        "DCMA12",
        "Critical Path Test",
        int(measured),
        1,
        measured,
        "count",
        evaluate(measured, 0.0, Direction.EQ),
        0.0,
        Direction.EQ,
        # on FAIL, cite the tested activity: its injected delay did not flow to the finish —
        # the verifiable starting point for repairing the broken controlling logic (§6).
        offender_uids=() if moved else (uid,),
    )


def _cpli(
    result: CPMResult,
    status_offset: int | None,
    schedule: Schedule,
    float_field: dict[int, float] | None = None,
) -> MetricResult:
    """Critical Path Length Index = (remaining critical-path length + project total float) ÷
    remaining critical-path length. The denominator is the **remaining** length — from the
    data date (status) to the project finish — matching the Bible's ``ProjectRemainingDuration``
    and the DCMA standard (ADR-0086), not the full project span. With no imposed deadline the
    controlling path's float is 0, so CPLI = 1; a negative project float (behind an imposed
    finish) drives it < 1, and the remaining denominator makes that deviation correctly sharp.

    ``float_field`` (default ``None``) selects the **Acumen-parity** inputs (ADR-0279, corrected
    by ADR-0585): UniqueID → Fuse's *Total Float* field, in whole days of the ACTIVITY's own day,
    of every activity the tile's filter admits (planned + in-progress, Baseline Duration > 0),
    against the STORED project finish (the latest stored activity finish) in project days. The
    first parity form took the minimum of raw MINUTES over every activity: ten days of slack on a
    24-hour calendar is 14,400 minutes, which it read as thirty project days, so
    Hard_File_updated3 showed -1.66 where Fuse shows 0.11. With nothing admitted there is no
    project float, and Fuse prints N/A. Default keeps the recomputed behaviour (P2/P5 golden
    untouched)."""
    start = max(status_offset or 0, 0)
    floats: dict[int, float]
    if float_field is not None:
        finishes = [
            off
            for t in non_summary(schedule)
            if t.finish is not None
            for off in (to_offset(schedule, t.finish),)
            if off is not None
        ]
        end = max(finishes) if finishes else result.project_finish
        length = (end - start) / schedule.calendar.working_minutes_per_day
        floats = float_field
    else:
        # remaining critical-path length: data date -> project finish (working minutes); falls back
        # to the full network length when the schedule carries no status date.
        length = float(result.project_finish - start)
        floats = {uid: float(t.total_float) for uid, t in result.timings.items()}
    if length <= 0 or (float_field is not None and not floats):
        return MetricResult(
            "DCMA13", "CPLI", 0, 0, 0.0, "ratio", CheckStatus.NOT_APPLICABLE, 0.95, Direction.GE
        )
    project_float = min(floats.values(), default=0.0)
    cpli = (length + project_float) / length
    status_flag = evaluate(cpli, 0.95, Direction.GE)
    # on FAIL, cite the most-negative-float activities — the chain that is consuming the
    # project's float and dragging CPLI under threshold (verifiable, §6).
    offenders: tuple[int, ...] = ()
    if status_flag is CheckStatus.FAIL:
        offenders = tuple(sorted(uid for uid, v in floats.items() if v == project_float))
    return MetricResult(
        "DCMA13",
        "CPLI",
        0,
        1,
        round_half_up(cpli, 2),
        "ratio",
        status_flag,
        0.95,
        Direction.GE,
        offenders,
    )
