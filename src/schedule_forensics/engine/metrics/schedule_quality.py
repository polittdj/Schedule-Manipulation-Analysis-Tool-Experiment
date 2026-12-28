"""Acumen "Schedule Quality" summary metrics (`PARITY-TARGETS.md §A`).

A separate framework from the DCMA-14 ribbon (different denominators — keep them
distinct, per the golden doc). Each metric is a :class:`MetricResult`. Validated
counts/percentages against the golden P2/P5 exports:

* Missing Logic 6/6, Logic Density 2.79/2.83 (= 2 x links / activities), Critical
  41/37 (incomplete & total float ≤ 0), Hard Constraints 0/0, Negative Float 0/0,
  Insufficient Detail 1/1 (baseline duration > 10% of the project working duration),
  Number of Lags 2/2 / Leads 0/0 (distinct ACTIVITIES, per the golden Fuse
  briefing), Merge Hotspot 10/10 (≥ 3 predecessors).

The composite Acumen "Score" (88) is a proprietary Bad/Neutral/Good weighting not
published in the exports or the Acumen metric guide; it is not reproduced here and is
tracked as an M9 calibration item (ADR-0012).
"""

from __future__ import annotations

from collections import Counter
from decimal import ROUND_HALF_UP, Decimal

from schedule_forensics.engine.cpm import CPMResult, compute_cpm
from schedule_forensics.engine.metrics._common import (
    CheckStatus,
    Direction,
    MetricResult,
    activity_day_minutes,
    acumen_total_float_field,
    effective_total_float,
    evaluate,
    is_effective_critical,
    is_incomplete,
    non_summary,
    percent,
    round_half_up,
)
from schedule_forensics.model.schedule import Schedule

#: Predecessor count at/above which an activity is a "merge hotspot" (validated = 3).
MERGE_HOTSPOT_MIN_PREDECESSORS = 3


def compute_schedule_quality(
    schedule: Schedule, cpm_result: CPMResult | None = None
) -> dict[str, MetricResult]:
    """Compute the Acumen Schedule-Quality summary metrics, keyed by name."""
    tasks = non_summary(schedule)
    real_ids = {t.unique_id for t in tasks}
    incomplete = [t for t in tasks if is_incomplete(t)]
    n_tasks, n_inc = len(tasks), len(incomplete)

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

    result = cpm_result if cpm_result is not None else compute_cpm(schedule)
    tf = {uid: t.total_float for uid, t in result.timings.items()}

    out: dict[str, MetricResult] = {}

    missing = tuple(
        t.unique_id for t in tasks if t.unique_id not in has_pred or t.unique_id not in has_succ
    )
    out["missing_logic"] = _pct_result(
        "missing_logic", "Missing Logic", len(missing), n_tasks, 5.0, Direction.LE, missing
    )

    # half-up to 2 dp, matching ribbon.py's Fuse-validated convention (2.625 -> 2.63) — plain
    # round() is banker's and disagreed with the ribbon by 0.01 at exact halves (QC audit D19)
    density = (
        float(Decimal(str(2 * n_links / n_tasks)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        if n_tasks
        else 0.0
    )
    out["logic_density"] = MetricResult(
        "logic_density",
        "Logic Density",
        n_links,
        n_tasks,
        density,
        "ratio",
        CheckStatus.NOT_APPLICABLE,
    )

    crit = tuple(
        t.unique_id for t in incomplete if is_effective_critical(t, tf.get(t.unique_id, 0))
    )
    out["critical"] = MetricResult(
        "critical",
        "Critical",
        len(crit),
        n_inc,
        round_half_up(percent(len(crit), n_inc), 0),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=crit,
    )

    # The Fuse Ribbon "Hard Constraints" metric (NASA library, verbatim): must/mandatory
    # constraint types only, over ALL statuses — no completion or baseline filter. NOT the DCMA
    # 4-type set: the library's "5. Hard Constraint" (DCMA-05) additionally counts the
    # StartOnOrBefore/FinishOnOrBefore caps, and sourcing this figure from DCMA05 made the ribbon
    # show 1 where Fuse showed 4 on a workbook whose mandatory reviews were complete (ADR-0429).
    hard = tuple(t.unique_id for t in tasks if t.has_mandatory_constraint)
    out["hard_constraints"] = MetricResult(
        "hard_constraints",
        "Hard Constraints",
        len(hard),
        n_tasks,
        percent(len(hard), n_tasks),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=hard,
    )

    # Fuse's ribbon "Negative Float" is arithmetic on the source tool's STORED Total Slack: an
    # incomplete activity counts iff its stored slack is negative; a task the source wrote no
    # slack for is ABSENT, never recomputed (ADR-0430 — on the operator's Starlight workbook
    # this reproduces Fuse 6/6 where the effective/recompute mix missed in both directions).
    # A file whose incomplete work carries no stored slack ANYWHERE keeps the recomputed-CPM
    # count — the signal must not become a fabricated clean bill on the tool's own formats.
    # Fuse classifies the stored slack in WHOLE days: a -139-minute (-0.29 d) slack on the
    # operator's Large Test File2 is Fuse's "Zero Days Float", not negative (ADR-0473, the
    # Detailed Metric Report's activity marks: 122 negative, 66 zero). The field rounds
    # HALF-TO-EVEN — measured on 196 half-day displays (ADR-0514, R-03), so -0.5 d reads 0 and
    # is not negative — in days of the ACTIVITY's own calendar, an elapsed slack raw over 1440
    # (ADR-0516, R-75); ``acumen_total_float_field`` names that rule for every caller.
    by_uid = {c.uid: c for c in schedule.calendars}
    if any(t.stored_total_float_minutes is not None for t in incomplete):
        neg = tuple(
            t.unique_id
            for t in incomplete
            if t.stored_total_float_minutes is not None
            and acumen_total_float_field(
                t, t.stored_total_float_minutes, activity_day_minutes(schedule, t, by_uid)
            )
            < 0
        )
    else:
        neg = tuple(
            t.unique_id for t in incomplete if effective_total_float(t, tf.get(t.unique_id, 0)) < 0
        )
    out["negative_float"] = MetricResult(
        "negative_float",
        "Negative Float",
        len(neg),
        n_inc,
        percent(len(neg), n_inc),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=neg,
    )

    # Insufficient Detail™ (Acumen Bible formula, ADR-0084):
    #   SUM((OriginalDuration / (ProjectFinish - ProjectStart) > 0.1) * 1)
    # the activity's CURRENT (Original) duration in working days over the project's CALENDAR span
    # (ProjectFinish - ProjectStart in days — the date subtraction; Acumen does not convert the
    # denominator to working time). Current duration, not baseline; 0-duration milestones never
    # qualify. Every status counts: this is the RIBBON tile (IncludeComplete=true), 2/2/2 on the
    # operator's Hard_File / updated / updated2 ribbons where an incomplete-only rule reads 2/1/0.
    # The Bible carries a same-named Metric History variant with IncludeComplete=false and
    # IncludeMilestone=false (22 where this tile reads 43 on the Large Test File) — a different
    # metric; each Fuse figure is an oracle only for the tile its own workbook section carries
    # (ADR-0473).
    per_day = schedule.calendar.working_minutes_per_day
    finishes = [t.finish for t in tasks if t.finish is not None]
    span_days = max((max(finishes) - schedule.project_start).days, 1) if finishes else 1
    insuff = tuple(
        t.unique_id
        for t in tasks
        if (t.duration_minutes / (1440 if t.duration_is_elapsed else per_day)) / span_days > 0.10
    )
    out["insufficient_detail"] = _pct_result(
        "insufficient_detail",
        "Insufficient Detail",
        len(insuff),
        n_tasks,
        5.0,
        Direction.LE,
        insuff,
    )

    # Fuse counts ACTIVITIES with lags/leads, not lag/lead links ("2 activities (1%)
    # have 3. Lags" — the golden Fuse briefing): distinct successors, order-preserving, every
    # status — the Project5 golden's ribbon counts a COMPLETED successor's lag (2, where an
    # incomplete scope reads 1), so the library entries carrying IncludeComplete=false are not
    # the tile the ribbon shows (ADR-0473: same name, different inclusion sets per section).
    lags = tuple(dict.fromkeys(r.successor_id for r in links if r.lag_minutes > 0))
    out["number_of_lags"] = _pct_result(
        "number_of_lags", "Number of Lags", len(lags), n_tasks, 5.0, Direction.LE, lags
    )

    leads = tuple(dict.fromkeys(r.successor_id for r in links if r.lag_minutes < 0))
    out["number_of_leads"] = MetricResult(
        "number_of_leads",
        "Number of Leads",
        len(leads),
        n_tasks,
        percent(len(leads), n_tasks),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=leads,
    )

    # The ribbon tile "Merge Hotspot" is the Bible's all-statuses variant (IncludePlanned +
    # IncludeInProgress + IncludeComplete), matched 10/10 on Project2/5 and on every Hard_File
    # snapshot. The Metric History row "Merge Hotspot (Predecessors >2)" is a DIFFERENT metric —
    # planned (not yet started) activities only — and reads 125 where this tile reads 156 on the
    # operator's Large Test File (ADR-0473): compare each to its own row, never across.
    merge = tuple(uid for uid, c in npred.items() if c >= MERGE_HOTSPOT_MIN_PREDECESSORS)
    out["merge_hotspot"] = MetricResult(
        "merge_hotspot",
        "Merge Hotspot",
        len(merge),
        n_tasks,
        percent(len(merge), n_tasks),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=tuple(sorted(merge)),
    )

    # ── The Bible's same-named METRIC HISTORY variants (R-50, ADR-0499) ──────────────────────
    # Three library metrics share a stem with a tile above and are a DIFFERENT metric: the same
    # formula under a different ``PrimaryFilter``. A reader holding the Metric History report
    # could not find their figures in the tool at all, because the tool only exposed the tile
    # (ADR-0473 named the problem; this exposes the variants). Each is published under the
    # library's own row label with its filter IN the name, so the two are never compared across.
    # Pinned UID-exact against Fuse's own per-activity X marks in the Detailed Metric Report
    # (tests/parity/test_fuse_history_variants_oracle.py): Large Test File / File2 read 22 / 21,
    # 125 / 123 and 2 / 2, with Fuse's own **Record Count** as each population (945 / 919,
    # 916 / 906, 2 / 2) — the count of rows that contribute a term to the aggregate.

    # "Insufficient Detail™", Bible GUID c71b82fe-006e-42b1-a817-4b8a2cfcf1c4, group
    # "Quality - Duration": the tile's formula filtered IncludeMilestone=false +
    # IncludeComplete=false. MEASURED CORRECTION to the ADR-0473 wording repeated above: the
    # TILE's own entry (GUID a80debf6…) is ALSO IncludeMilestone=false in its PrimaryFilter, so
    # the discriminator between the two is IncludeComplete alone; only the tile's unused
    # TripwireFilter carries IncludeMilestone=true. Milestones are excluded here explicitly all
    # the same — a 0-duration milestone can never clear the 10% bar, but a milestone carrying a
    # duration could, and the filter is the library's, not an accident of the data.
    detail_pop = [t for t in tasks if not t.is_milestone and not t.is_complete]
    detail_hist = tuple(
        sorted(
            t.unique_id
            for t in detail_pop
            if (t.duration_minutes / (1440 if t.duration_is_elapsed else per_day)) / span_days
            > 0.10
        )
    )
    out["insufficient_detail_history"] = _pct_result(
        "insufficient_detail_history",
        "Insufficient Detail™ (incomplete, no milestones)",
        len(detail_hist),
        len(detail_pop),
        5.0,
        Direction.LE,
        detail_hist,
    )

    # "Merge Hotspot (Predecessors >2)", Bible GUID c5196e05-2c1d-463b-835b-fedcce1c9f86: the
    # tile's formula filtered IncludeInProgress=false + IncludeComplete=false — PLANNED (not yet
    # started) activities only. Same >2 threshold, same external-predecessor term; only the
    # population differs. The Bible's thresholds are colour bands with Fail=false on every one,
    # exactly like the tile's, so this stays NOT_APPLICABLE rather than inventing a pass/fail.
    planned = [t for t in tasks if t.is_not_started]
    merge_planned = tuple(
        sorted(t.unique_id for t in planned if npred[t.unique_id] >= MERGE_HOTSPOT_MIN_PREDECESSORS)
    )
    out["merge_hotspot_predecessors_gt2"] = MetricResult(
        "merge_hotspot_predecessors_gt2",
        "Merge Hotspot (Predecessors >2, planned only)",
        len(merge_planned),
        len(planned),
        percent(len(merge_planned), len(planned)),
        "%",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=merge_planned,
    )

    # "Total # Predecessor Lags", Bible GUID 37c0df8f-17b8-4a1d-913c-e86fd3a8cc54,
    # ``sum(numberoflags)`` over the planned-only filter. Its Description settles the unit:
    # "Total number of predecessor relationships with lags in the schedule" — LINKS, where the
    # ``number_of_lags`` tile above counts distinct ACTIVITIES (8 to this metric's 2 on the Large
    # Test File). ``population`` is Fuse's Record Count for a SUM metric: the activities that
    # actually contribute a term, i.e. the offenders themselves — so it is a raw count, never a
    # percentage of them.
    planned_ids = {t.unique_id for t in planned}
    lag_links: Counter[int] = Counter(
        r.successor_id for r in links if r.lag_minutes > 0 and r.successor_id in planned_ids
    )
    lag_carriers = tuple(sorted(lag_links))
    out["total_predecessor_lags"] = MetricResult(
        "total_predecessor_lags",
        "Total # Predecessor Lags (planned only)",
        sum(lag_links.values()),
        len(lag_carriers),
        float(sum(lag_links.values())),
        "count",
        CheckStatus.NOT_APPLICABLE,
        offender_uids=lag_carriers,
    )

    return out


def _pct_result(
    metric_id: str,
    name: str,
    count: int,
    population: int,
    threshold: float | None,
    direction: Direction | None,
    offenders: tuple[int, ...],
) -> MetricResult:
    value = percent(count, population)
    return MetricResult(
        metric_id,
        name,
        count,
        population,
        value,
        "%",
        # 0 of 0 has passed nothing (ADR-0596): with nobody to test there is no verdict
        evaluate(value, threshold, direction) if population else CheckStatus.NOT_APPLICABLE,
        threshold,
        direction,
        offenders,
    )
