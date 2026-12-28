"""In-tool metric dictionary — plain-language definition + formula + citation per metric (§6.A).

Every metric/measure the engine emits has an entry here (id → :class:`MetricDoc`) so the UI
can explain it and the user can fact-check the number against the parent schedule. A test
(`tests/web/test_help.py`) asserts **coverage**: every metric id produced by the engine on
the golden schedules has a dictionary entry — the in-tool help can never show an unexplained
figure. Formulas are stated per the cited sources (`docs/PLAN/METRICS-CATALOG.md`,
`PARITY-TARGETS.md`, ADRs 0010-0017).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class MetricDoc:
    """One metric's help entry: what it is, how it's computed, and how to verify it."""

    metric_id: str
    name: str
    definition: str
    formula: str
    source: str  # citing reference / framework
    importance: str = ""  # why the check matters (tooltip "Why it matters")
    indicates: str = ""  # what a failing value tells the analyst (tooltip "Indicates")
    threshold: str = ""  # plain-language pass/fail threshold (tooltip "Threshold")
    example_ok: str = ""  # a concrete passing example (tooltip "Pass example")
    example_fail: str = ""  # a concrete failing example (tooltip "Fail example")
    use_case: str = ""  # a real-world example of how the metric is used (tooltip "Real-world use")
    citation_basis: str = "Every value cites file + UniqueID + task name (§6)."


def _doc(
    mid: str,
    name: str,
    definition: str,
    formula: str,
    source: str,
    importance: str = "",
    indicates: str = "",
    threshold: str = "",
    example_ok: str = "",
    example_fail: str = "",
) -> MetricDoc:
    return MetricDoc(
        metric_id=mid,
        name=name,
        definition=definition,
        formula=formula,
        source=source,
        importance=importance,
        indicates=indicates,
        threshold=threshold,
        example_ok=example_ok,
        example_fail=example_fail,
    )


_DCMA = "DCMA 14-Point Assessment / reference Analyst Report (PARITY-TARGETS §B, ADR-0012)."
_SQ = "Reference Schedule-Quality summary (PARITY-TARGETS §A, ADR-0012)."
_C = "Reference baseline-compliance / Half-Step-Delay (PARITY-TARGETS §C, ADR-0013)."
_EVM = "EVM performance indices (METRICS-CATALOG §3, ADR-0013)."
_E = "Reference Schedule-Network / PP & Change (PARITY-TARGETS §E, ADR-0013/0016)."
_SSI = "Reference MS Project driving-slack add-on (ADR-0011)."
_PBIX = (
    "Reference Power BI deck measure, reconstructed — the deck's DataModel DAX is "
    "XPress9-compressed and unreadable (M15, ADR-0030)."
)
_HMI = "NASA metric library ('Bible') — extracted formula, ADR-0087."
_PAS = "PerformanceAnalysisSummary reference workbook (operator intake, ADR-0182)."
# On-time execution threshold basis (ADR-0161): the DCMA 14-Point Assessment sets the Baseline
# Execution Index (BEI) and CPLI pass bar at 0.95, and GAO's Schedule Assessment Guide
# (GAO-16-89G, Best Practice 9) holds a credible schedule to high on-time baseline performance.
# The baseline-compliance / CEI execution indices are the same family, so they inherit the 95%
# pass bar; the LATE mirrors inherit the complementary 5% bar.
_ONTIME_SRC = (
    "Reference baseline-compliance (§C, ADR-0013); pass threshold derived from the DCMA "
    "14-Point BEI/CPLI 0.95 standard + GAO-16-89G Best Practice 9 (established ADR-0161)."
)
_ONTIME_THR = (
    "At least 95% of due activities must be delivered on their baselined date (the DCMA "
    "Baseline-Execution 0.95 pass bar applied to on-time execution; ADR-0161)."
)
_LATE_THR = (
    "No more than 5% of due activities may be delivered late (the complement of the 95% "
    "on-time pass bar; ADR-0161)."
)


METRIC_DICTIONARY: dict[str, MetricDoc] = {
    # --- DCMA-14 ribbon (DCMA-04 split into FS / SS-FF / SF rows) ---
    "DCMA01": _doc(
        "DCMA01",
        "Logic",
        "Incomplete activities missing a predecessor and/or successor.",
        "count(incomplete without pred or succ) / incomplete <= 5%",
        _DCMA,
        importance="Every activity must be tied into the network on both ends so a slip "
        "anywhere flows through to the finish. Dangling tasks break that chain.",
        indicates="Open ends mean the schedule cannot reliably predict the finish date; the "
        "missing links must be added before the critical path can be trusted.",
        threshold="No more than 5% of incomplete activities may be missing a predecessor or a "
        "successor.",
        example_ok="12 open-ended tasks on a 783-activity plan = 1.5% -> PASS (well under 5%).",
        example_fail="180 of 600 incomplete tasks (30%) have no successor -> FAIL; the finish "
        "date cannot be trusted.",
    ),
    "DCMA02": _doc(
        "DCMA02",
        "Leads",
        "Relationships with a negative lag (a lead) into incomplete work. In Acumen parity mode"
        " (the default) every such RELATIONSHIP into a baselined, incomplete activity counts, "
        "as the reference library's '2. Leads' does: a task with two lead predecessors is two "
        "leads, and the activities listed can be fewer than the count (ADR-0585). The pure-"
        "logic mode counts DISTINCT incomplete-successor activities (QC audit D22).",
        "parity: sum(lag < 0 links into baselined incomplete) == 0; pure logic: count(distinct "
        "incomplete successors of lag < 0 links) == 0",
        _DCMA,
        importance="Leads (negative lag) let a successor start before its predecessor finishes, "
        "compressing the plan in a way that hides true logic and can mask a slip.",
        indicates="Any lead is a red flag: the overlap should be modelled with an explicit "
        "SS/FF relationship and a positive lag so the logic is visible and statusable.",
        threshold="Zero relationships may carry a negative lag (a lead).",
        example_ok="No relationship has a negative lag -> PASS.",
        example_fail="A 'FS -5d' link pulls a successor 5 days early -> FAIL; remodel as an SS "
        "with a positive lag.",
    ),
    "DCMA03": _doc(
        "DCMA03",
        "Lags",
        "Relationships with a positive lag into an incomplete successor. In Acumen parity mode (the"
        " default) this is the reference library's DCMA tile '3. Lags': every lagged RELATIONSHIP"
        " into a baselined, incomplete activity, over all relationships into those activities — 8"
        " on the Large Test File, carried by the 5 activities listed (ADR-0585). Its Metric History"
        " row 'Total # Predecessor Lags' is planned-only and a different metric (ADR-0473). The"
        " pure-logic mode counts DISTINCT incomplete-successor activities over every relationship"
        " (QC audit D22).",
        "parity: sum(lag > 0 links into baselined incomplete) / links into baselined incomplete "
        "<= 5%; pure logic: count(distinct incomplete successors of lag > 0 links) / links <= 5%",
        _DCMA,
        importance="Lags bury real work (cure, delivery, review) inside a relationship where it "
        "cannot be progressed, resourced, or seen — over-use distorts the critical path.",
        indicates="Heavy lag use suggests work modelled as delay instead of activities; replace "
        "each material lag with a real, statusable task.",
        threshold="No more than 5% of relationships may carry a positive lag.",
        example_ok="8 lagged links out of 900 (0.9%) -> PASS.",
        example_fail="140 of 900 links (16%) bury cure/delivery time as lag -> FAIL; model the "
        "wait as a real task.",
    ),
    "DCMA04_FS": _doc(
        "DCMA04_FS",
        "FS Relationships",
        "Share of relationships that are Finish-to-Start. In Acumen parity mode (the default) the"
        " share is taken over the relationships into baselined, incomplete activities — the ones"
        " the SS/FF and SF shares use — so the three add up to 100%. The reference library has no"
        " tile of its own for it (ADR-0585).",
        "count(FS) / links >= 90% (parity: links into baselined incomplete activities)",
        _DCMA,
        importance="Finish-to-Start is the clearest, most defensible logic. A schedule built "
        "mostly from FS links is easier to analyse and behaves predictably under change.",
        indicates="A low FS share means heavy use of SS/FF/SF, which can overlap work "
        "artificially and obscure the true driving path.",
        threshold="At least 90% of relationships must be Finish-to-Start.",
        example_ok="92% of links are FS -> PASS.",
        example_fail="FS share is 71% (heavy SS/FF use) -> FAIL; the true driving path is "
        "obscured.",
    ),
    "DCMA04_SSFF": _doc(
        "DCMA04_SSFF",
        "SS/FF Relationships",
        "Start-Start / Finish-Finish links into incomplete work. In Acumen parity mode (the"
        " default) the percentage is the reference library's '4. SS/FF Relations': over the"
        " relationships into baselined, incomplete activities, not over every relationship in the"
        " file (ADR-0585).",
        "count(SS|FF into incomplete) / links (parity: both into baselined incomplete)",
        _DCMA,
        importance="SS/FF links model genuine overlap, but each one should reflect real "
        "concurrency rather than a workaround for missing detail.",
        indicates="A high count warrants review — some SS/FF links are often standing in for "
        "logic that should be broken into discrete FS-linked activities.",
        threshold="Informational: the count of SS/FF links into incomplete work should reflect "
        "real overlap, not missing detail.",
        example_ok="A handful of SS/FF links, each a genuine concurrency -> acceptable.",
        example_fail="Dozens of SS/FF links standing in for missing detail -> review and break "
        "them into FS-linked tasks.",
    ),
    "DCMA04_SF": _doc(
        "DCMA04_SF",
        "SF Relationships",
        "Start-to-Finish relationships (discouraged), as a share of the same relationships as the"
        " SS/FF share.",
        "count(SF into incomplete) / links (parity: both into baselined incomplete)",
        _DCMA,
        importance="Start-to-Finish logic is rarely correct and is almost never needed; it "
        "inverts the normal flow of work and confuses analysis.",
        indicates="Any SF relationship should be justified or removed — it usually signals a "
        "modelling error rather than a real dependency.",
        threshold="Zero Start-to-Finish relationships (they are almost never correct).",
        example_ok="No SF links in the network -> PASS.",
        example_fail="Any SF link -> review; it inverts the normal flow of work and usually "
        "signals a modelling error.",
    ),
    "DCMA05": _doc(
        "DCMA05",
        "Hard Constraints",
        "Activities with a hard/mandatory constraint (MSO/MFO/SNLT/FNLT).",
        "count(hard constraint) / activities <= 5%",
        _DCMA,
        importance="Hard constraints override network logic, freezing dates so the schedule no "
        "longer reacts to upstream slips. They mask true float and hide risk.",
        indicates="Excess hard constraints mean the dates are imposed rather than logic-driven; "
        "the plan may look on-track while the underlying network is already late.",
        threshold="No more than 5% of activities may carry a hard constraint (MSO/MFO/SNLT/FNLT).",
        example_ok="10 of 600 activities (1.7%) hard-constrained -> PASS.",
        example_fail="120 of 600 (20%) hard-constrained -> FAIL; dates are imposed, not "
        "logic-driven.",
    ),
    "DCMA06": _doc(
        "DCMA06",
        "High Float",
        "Incomplete activities with total float > 44 working days.",
        "count(total_float > 44d) / incomplete <= 5%",
        _DCMA,
        importance="Very high float usually means an activity is not properly tied to its "
        "successors, so it floats free of the network and understates risk.",
        indicates="A cluster of high-float tasks points to missing successor logic — tie them "
        "back in so their true float (and risk) is revealed.",
        threshold="No more than 5% of incomplete activities may have total float over 44 working "
        "days.",
        example_ok="15 of 600 incomplete tasks (2.5%) above 44 d -> PASS.",
        example_fail="200 of 600 (33%) float free of the network -> FAIL; successor logic is "
        "missing.",
    ),
    "DCMA07": _doc(
        "DCMA07",
        "Negative Float",
        "Incomplete activities with total float < 0.",
        "count(total_float < 0) == 0",
        _DCMA,
        importance="Negative float means the plan is already behind a constraint or deadline — "
        "work must be recovered for the schedule to be achievable.",
        indicates="Any negative float flags a path that cannot meet its imposed finish; the "
        "logic, durations, or the constraint driving it must be addressed.",
        threshold="Zero incomplete activities may have negative total float.",
        example_ok="No task carries negative float -> PASS; the plan is achievable as drawn.",
        example_fail="40 tasks at -12 d total float -> FAIL; a path cannot meet its imposed "
        "finish.",
    ),
    "DCMA08": _doc(
        "DCMA08",
        "High Duration",
        "Incomplete activities with baseline duration > 44 working days.",
        "count(baseline_dur > 44d) / incomplete <= 5%",
        _DCMA,
        importance="Long activities are hard to status accurately and hide progress and risk "
        "inside a single bar; they should be decomposed into measurable detail.",
        indicates="Many long-duration tasks reduce visibility — break them down so progress and "
        "emerging slip can be seen and managed.",
        threshold="No more than 5% of incomplete activities may have a baseline duration over 44 "
        "working days.",
        example_ok="12 of 600 (2%) run longer than 44 d -> PASS.",
        example_fail="150 of 600 (25%) exceed 44 d -> FAIL; decompose them so progress is visible.",
    ),
    "DCMA09": _doc(
        "DCMA09",
        "Invalid Forecast Dates",
        "Incomplete work whose stored forecast (early) start or finish already lies before the "
        "data date with no matching actual — the Bible's Invalid Forecast Dates conditions, "
        "scored on the file's OWN stored start/finish dates (Acumen basis, ADR-0176), with "
        "recomputed CPM only as a fallback for files carrying no stored dates. The population is "
        "the INCOMPLETE activities (the NASA library's IncludeComplete=false), baselined under "
        "Acumen parity. Under parity the numerator counts FIELDS, as Fuse's formula does (an "
        "activity with both dates in the past counts twice); the default counts activities "
        "(ADR-0520).",
        '((EarlyStart<Now)*(ActualStart="")) + ((EarlyFinish<Now)*(ActualFinish="")) == 0',
        _DCMA,
        importance="Forecast (incomplete) work scheduled in the past is logically impossible "
        "and corrupts every downstream date and float calculation.",
        indicates="Forecast dates behind the data date mean the schedule was not properly "
        "statused; they must be corrected before any metric can be trusted.",
        threshold="Zero incomplete (forecast) work scheduled before the data date.",
        example_ok="Every incomplete activity is forecast on or after the data date -> PASS.",
        example_fail="A dozen open activities still show last month's start -> FAIL; the "
        "schedule was not statused.",
    ),
    "DCMA09_ACTUAL": _doc(
        "DCMA09_ACTUAL",
        "Invalid Actual Dates",
        "Activities carrying an actual start or actual finish AFTER the data date — a schedule "
        "cannot be statused into the future. The population is the STARTED-OR-COMPLETE "
        "activities (the NASA library's IncludePlanned=false), baselined under Acumen parity; "
        "a file with no started or complete activity has an empty population and reports no "
        "figure, exactly as Fuse prints N/A. Under parity the numerator counts FIELDS "
        "(ADR-0520).",
        "(ActualStart>Now) + (ActualFinish>Now) == 0",
        _DCMA,
        importance="An actual date in the future is a recording error that silently inflates "
        "progress and distorts earned value.",
        indicates="Actuals beyond the data date mean the status was entered against the wrong "
        "date, or progress was claimed for work not yet performed.",
        threshold="Zero actual starts or finishes after the data date.",
        example_ok="Every recorded actual is on or before the data date -> PASS.",
        example_fail="An actual finish dated two weeks after the data date -> FAIL; the "
        "schedule was statused into the future.",
    ),
    "DCMA10": _doc(
        "DCMA10",
        "Resources",
        "Incomplete, real-duration activities with no resource assigned.",
        "count(no resource) / incomplete-with-duration <= 5%",
        _DCMA,
        importance="A resource-loaded schedule supports cost and earned-value analysis; "
        "unresourced real-duration work cannot be costed or levelled.",
        indicates="Gaps here mean the plan is not fully resource-loaded — confirm each open "
        "activity is either resourced or genuinely level-of-effort.",
        threshold="No more than 5% of incomplete, real-duration activities may have no resource "
        "assigned.",
        example_ok="Every open task is resourced or flagged level-of-effort -> PASS.",
        example_fail="300 of 600 open tasks carry no resource -> FAIL; the plan cannot be costed "
        "or levelled.",
    ),
    "DCMA11": _doc(
        "DCMA11",
        "Missed Activities",
        "Baselined-due-by-status activities not finished on time.",
        "count(due not finished on time) / due <= 5%",
        _DCMA,
        importance="Tasks baselined to finish by now that have not is the most direct measure "
        "of slip against the plan of record.",
        indicates="A high missed-activity rate shows the schedule is falling behind its "
        "baseline; the work needs re-planning or recovery.",
        threshold="No more than 5% of activities baselined to finish by the data date may still "
        "be unfinished.",
        example_ok="5 of 200 due tasks slipped (2.5%) -> PASS.",
        example_fail="60 of 200 due tasks (30%) not finished -> FAIL; the schedule is behind its "
        "baseline.",
    ),
    "DCMA12": _doc(
        "DCMA12",
        "Critical Path Test",
        "A delay on a critical activity must flow to the project finish. The tool adds 100 working"
        " days to the lowest-UID critical activity, or to what REMAINS of it once it has started,"
        " and re-solves the network. An activity the delay does not move has absorbed it and FAILS;"
        " nothing moving is never a PASS, nor is an open end that finishes last because its links"
        " were cut (ADR-0585). Acumen's own flag is not reproduced: its"
        " reports disagree with one another on the same file.",
        "inject delay on critical task -> its finish moves, and the project finish moves as far",
        _DCMA,
        importance="A schedule must have a continuous, controlling critical path; if a delay on "
        "a critical task does not move the finish, the network logic is broken.",
        indicates="Failure means a broken or discontinuous critical path — open ends or "
        "constraints are absorbing the delay instead of passing it to the finish.",
        threshold="A delay injected on a critical activity must move the project finish by the "
        "same amount.",
        example_ok="Inject +10 d on a critical task and the finish moves +10 d -> PASS.",
        example_fail="The finish does not move -> FAIL; a constraint or open end is absorbing the "
        "delay (broken critical path).",
    ),
    "DCMA13": _doc(
        "DCMA13",
        "CPLI",
        "Critical Path Length Index. In Acumen parity mode (the default) the project total float is"
        " the smallest stored Total Float among baselined, incomplete activities, each in days of"
        " its OWN calendar: ten days on a 24-hour calendar is 10, not 30 (ADR-0585). With no"
        " baseline there is no such activity and the check reads N/A.",
        "(remaining crit-path length + project total float) / remaining crit-path length >= 0.95",
        _DCMA,
        importance="CPLI measures how realistic the finish is: 1.0 means the critical path just "
        "fits, below ~0.95 means the path is already eroding into negative float.",
        indicates="A CPLI below 0.95 shows the controlling path is behind; recover its negative "
        "float to make the finish date credible.",
        threshold="Critical Path Length Index must be at least 0.95 (1.0 means the path just "
        "fits).",
        example_ok="CPLI of 1.02 -> PASS; the finish has a little slack.",
        example_fail="CPLI of 0.78 -> FAIL; the controlling path is eroding into negative float.",
    ),
    "DCMA14": _doc(
        "DCMA14",
        "BEI",
        "Baseline Execution Index (BEI - Value Tasks; Normal activities only). Cumulative: BOTH "
        "terms score the same baselined-due population — tasks completed ahead of a baseline "
        "finish that is not yet due do not inflate the numerator (ADR-0176; verified vs every "
        "Acumen oracle incl. Hard_File_updated 0.27).",
        "complete among baselined-due / Normal tasks baselined-to-finish-by-status >= 0.95",
        _DCMA,
        importance="BEI tracks throughput against the baseline: are activities being completed "
        "as fast as the plan said they would be?",
        indicates="A BEI below 0.95 means the team is finishing work slower than baselined — an "
        "early, leading indicator of overall slip.",
        threshold="Baseline Execution Index must be at least 0.95 (work completed / work "
        "baselined to be complete).",
        example_ok="BEI of 0.98 -> PASS; throughput is on plan.",
        example_fail="BEI of 0.62 -> FAIL; work is finishing far slower than baselined - an "
        "early slip signal.",
    ),
    # --- Schedule-Quality summary ---
    "missing_logic": _doc(
        "missing_logic",
        "Missing Logic",
        "Activities with an open start or finish (no pred/succ).",
        "count(open-ended) / activities <= 5%",
        _SQ,
    ),
    "logic_density": _doc(
        "logic_density",
        "Logic Density",
        "Average relationships per activity.",
        "2 x links / activities",
        _SQ,
    ),
    "critical": _doc(
        "critical",
        "Critical",
        "Incomplete activities on the critical path, on the source tool's own basis: the STORED "
        "Critical flag where the file carries one (Acumen's count), pure-logic CPM float only "
        "where it does not.",
        "count(incomplete activities the source flagged Critical; total_float <= 0 where no flag "
        "is stored)",
        _SQ,
    ),
    "hard_constraints": _doc(
        "hard_constraints",
        "Hard Constraints",
        "Activities pinned by a must/mandatory date constraint (Must Start On, Must Finish On, "
        "and P6's Mandatory Start/Finish), counted across ALL statuses. The no-later-than caps "
        "(SNLT/FNLT) are NOT counted here — the NASA library files those under DCMA-05 "
        "('5. Hard Constraint'), a different metric of the same name (ADR-0429).",
        'SUM(((ActivityConstraint="MandatoryStart")+("MandatoryFinish")+("MustStartOn")'
        '+("MustFinishOn")+("StartAndFinish")>0)*1)',
        _SQ,
    ),
    "negative_float": _doc(
        "negative_float",
        "Negative Float",
        "Incomplete activities whose STORED Total Slack (the source tool's own, progress-aware "
        "value) is negative. An activity the source wrote no slack for is absent from the count, "
        "never recomputed; a schedule carrying no stored slack at all falls back to the "
        "recomputed CPM float so the signal survives on pure-logic files (ADR-0430).",
        "count(stored TotalSlack < 0) / incomplete",
        _SQ,
    ),
    "insufficient_detail": _doc(
        "insufficient_detail",
        "Insufficient Detail",
        "Activities whose (current) duration exceeds 10% of the project's calendar span, every "
        "status — the reference library's ribbon tile. Its Metric History carries a same-named "
        "variant that leaves completed activities and milestones out: a DIFFERENT metric, "
        "published here as 'Insufficient Detail™ (incomplete, no milestones)' "
        "(ADR-0473, ADR-0499).",
        "count(OriginalDuration_workdays / (ProjectFinish - ProjectStart)_days > 0.1) <= 5%",
        _SQ,
    ),
    "number_of_lags": _doc(
        "number_of_lags",
        "Number of Lags",
        "Activities with a positive-lag predecessor link — DISTINCT successor activities (the "
        "Fuse activity scope: a task with two lagged predecessors is ONE), not lag links, and "
        "every status. The reference library's Metric History row 'Total # Predecessor Lags' "
        "counts LINKS into not-yet-started activities and is a DIFFERENT metric, published here "
        "as 'Total # Predecessor Lags (planned only)' (ADR-0499).",
        "count(distinct successor activities of lag > 0 links) / activities <= 5%",
        _SQ,
    ),
    "number_of_leads": _doc(
        "number_of_leads",
        "Number of Leads",
        "Activities with a negative-lag (lead) predecessor link — DISTINCT successor activities "
        "(the Fuse activity scope), not lead links.",
        "count(distinct successor activities of lag < 0 links) / activities",
        _SQ,
    ),
    "merge_hotspot": _doc(
        "merge_hotspot",
        "Merge Hotspot",
        "Activities with 3 or more predecessors (a merge point), every status — the reference "
        "library's ribbon tile. Its Metric History row 'Merge Hotspot (Predecessors >2)' counts "
        "not-yet-started activities only and is a DIFFERENT metric, published here as 'Merge "
        "Hotspot (Predecessors >2, planned only)' (ADR-0473, ADR-0499).",
        "count(predecessors >= 3) / activities",
        _SQ,
    ),
    # --- the reference library's same-named METRIC HISTORY variants (R-50, ADR-0499) ---
    # Each is a DIFFERENT metric from the same-stemmed tile above: the same formula under a
    # different library filter. The variant is named in the definition so a reader holding the
    # Metric History report can find the figure they are looking at, and never compare across.
    "insufficient_detail_history": _doc(
        "insufficient_detail_history",
        "Insufficient Detail™ (incomplete, no milestones)",
        "The reference library's METRIC HISTORY variant of Insufficient Detail (library GUID "
        "c71b82fe…, group 'Quality - Duration'): the same 10%-of-span formula as the ribbon tile, "
        "but scored over NOT-YET-COMPLETE, NON-MILESTONE activities only. It is a different "
        "metric from the tile, not a different rounding of it — 22 where the tile reads 43 on the "
        "reference Large Test File — so read each against its own report row.",
        "count(OriginalDuration_workdays / (ProjectFinish - ProjectStart)_days > 0.1 "
        "over incomplete non-milestone activities) <= 5%",
        _SQ,
    ),
    "merge_hotspot_predecessors_gt2": _doc(
        "merge_hotspot_predecessors_gt2",
        "Merge Hotspot (Predecessors >2, planned only)",
        "The reference library's METRIC HISTORY row 'Merge Hotspot (Predecessors >2)' (library "
        "GUID c5196e05…): the same 3-or-more-predecessors formula as the ribbon tile, but scored "
        "over PLANNED (not yet started) activities only. A different metric from the tile — 125 "
        "where the tile reads 156 on the reference Large Test File.",
        "count(predecessors >= 3 over not-started activities) / not-started activities",
        _SQ,
    ),
    "total_predecessor_lags": _doc(
        "total_predecessor_lags",
        "Total # Predecessor Lags (planned only)",
        "The reference library's METRIC HISTORY row 'Total # Predecessor Lags' (library GUID "
        "37c0df8f…): the number of predecessor RELATIONSHIPS carrying a positive lag into a "
        "PLANNED (not yet started) activity. Counted in LINKS, where the 'Number of Lags' tile "
        "counts distinct ACTIVITIES across every status — 2 links where that tile counts 8 "
        "activities on the reference Large Test File. The denominator shown is the reference "
        "tool's Record Count for a sum metric: the activities that actually carry a lag.",
        "sum(count of lag > 0 predecessor links) over not-started activities",
        _SQ,
    ),
    # --- Baseline compliance / Half-Step-Delay (§C) ---
    "forecast_to_be_finished": _doc(
        "forecast_to_be_finished",
        "Forecast to be Finished",
        "Activities the baseline placed on/before the status date.",
        "count(baseline_finish <= status) / activities",
        _C,
    ),
    "completed_on_time": _doc(
        "completed_on_time",
        "Completed On Time",
        "Due activities whose CURRENT finish (the actual finish once finished, else the forecast) "
        "lies before the status date and on/before their baseline finish — the reference "
        "library's Finish basis, so an unfinished activity with a stale forecast finish counts "
        "exactly as the reference tool counts it (ADR-0473, ten Fuse oracles).",
        "count(finish < status and INT(finish) <= INT(baseline_finish)) / due",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="19 of 20 due activities finished on their baseline date = 95% -> PASS.",
        example_fail="2 of 11 due activities on time (18%) -> FAIL; execution is far behind plan.",
    ),
    "completed_late": _doc(
        "completed_late",
        "Completed Late",
        "Due activities whose CURRENT finish lies before the status date and after their "
        "baseline finish (the reference library's Finish basis, ADR-0473).",
        "count(finish < status and INT(finish) > INT(baseline_finish)) / due",
        _ONTIME_SRC,
        threshold=_LATE_THR,
        example_ok="1 of 40 due activities finished late = 2.5% -> PASS (under 5%).",
        example_fail="1 of 11 due activities finished late (9%) -> FAIL (over 5%).",
    ),
    "not_completed": _doc(
        "not_completed",
        "Not Completed",
        "Due activities not yet complete.",
        "count(due and incomplete) / due",
        _C,
    ),
    "baseline_finish_compliance": _doc(
        "baseline_finish_compliance",
        "Baseline Finish Compliance",
        "Share of due activities finished on time (BFC) — the DCMA Baseline-Execution index on "
        "the finish side.",
        "completed_on_time / forecast_to_be_finished",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="BFC 96% -> PASS (>= 95%).",
        example_fail="BFC 18% -> FAIL; most due work is finishing late.",
    ),
    "logic_unsupported_dates": _doc(
        "logic_unsupported_dates",
        "Dates Not Supported by Logic",
        "Unstarted activities whose stored dates network logic does not produce: "
        "manually-scheduled tasks pinned where MS Project stored them, and unlinked "
        "auto tasks floored at their stored start (a pure CPM would pack them at the "
        "project start). The tool honors the file's dates and cites each divergence.",
        "count(unstarted tasks where honored stored start != pure logic early start)",
        "Stored-date CPM mandate (ADR-0034); MS Project manual-task semantics.",
    ),
    "actual_start_driven": _doc(
        "actual_start_driven",
        "Scheduled From Recorded Actual Start",
        "Started activities floored at their recorded actual start: predecessor logic "
        "alone would schedule them earlier, and the record wins. Execution evidence the "
        "engine honors — disclosed on its own channel (an INFO finding and the path "
        "grid's optional column), deliberately never counted among the 'dates not "
        "supported by logic', because the support here is the record itself.",
        "count(started tasks whose early start = recorded actual start > pure-logic early start)",
        "Actual-start scheduling floor (ADR-0391); disclosure wiring (ADR-0407).",
    ),
    "logic_on_summary_tasks": _doc(
        "logic_on_summary_tasks",
        "Logic on Summary Tasks",
        "Summary (roll-up) tasks carrying predecessor or successor relationships. MS "
        "Project applies that logic to the summary's children, so the tool lowers it onto "
        "the leaf descendants and schedules the children to match the file — but logic on "
        "a summary is a DCMA/PMI anti-pattern that hides the true driver and breaks when "
        "the summary's contents change. Each offending summary is cited.",
        "count(summary tasks that are a predecessor or successor in any relationship)",
        "Summary-logic handling (ADR-0043); MS Project summary-scheduling semantics.",
    ),
    "forecast_to_be_started": _doc(
        "forecast_to_be_started",
        "Forecast to be Started",
        "Activities the baseline placed to start on/before the status date.",
        "count(baseline_start <= status) / activities",
        _C,
    ),
    "started_on_time": _doc(
        "started_on_time",
        "Started On Time",
        "Start-due activities whose CURRENT start (actual once started, else the forecast) lies "
        "before the status date and on/before their baseline start (the reference library's "
        "Start basis, ADR-0473).",
        "count(start < status and INT(start) <= INT(baseline_start)) / start-due",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="47 of 49 start-due activities started on time = 96% -> PASS.",
        example_fail="4 of 12 start-due activities on time (33%) -> FAIL.",
    ),
    "started_late": _doc(
        "started_late",
        "Started Late",
        "Start-due activities whose CURRENT start lies before the status date and after their "
        "baseline start (the reference library's Start basis, ADR-0473).",
        "count(start < status and INT(start) > INT(baseline_start)) / start-due",
        _ONTIME_SRC,
        threshold=_LATE_THR,
        example_ok="0 of 12 start-due activities started late = 0% -> PASS.",
        example_fail="3 of 20 start-due activities started late (15%) -> FAIL.",
    ),
    "not_started": _doc(
        "not_started",
        "Not Started",
        "Start-due activities not yet started.",
        "count(start-due without actual_start) / start-due",
        _C,
    ),
    "baseline_start_compliance": _doc(
        "baseline_start_compliance",
        "Baseline Start Compliance",
        "Share of start-due activities that started before their baseline FINISH (the reference "
        "tool's Half-Step-Delay definition — distinct from Started On Time, which uses baseline "
        "start).",
        "count(start < status and INT(start) <= INT(baseline finish)) / forecast_to_be_started",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="BSC 95% -> PASS.",
        example_fail="BSC 33% -> FAIL; most work is starting behind its Half-Step-Delay window.",
    ),
    # --- EVM indices ---
    "spi": _doc(
        "spi",
        "SPI",
        "Schedule Performance Index (cost-based; N/A unless the schedule is cost-loaded — this "
        "is a data limitation of the file, not a missing threshold: without BCWP/BCWS the ratio "
        "is undefined and is never fabricated as 0).",
        "BCWP / BCWS  (pass >= 1.0 when cost-loaded); BCWP is each booking's baseline cost earned "
        "in the share of its booked work its time-phased record says was performed (regular + "
        "overtime, capped at 100 %), the budget no booking carries earning at the task's percent "
        "complete — the field MS Project computes and the reference tool imports (ADR-0511); BCWS "
        "is each activity's time-phased baseline cost through the status date as the file records "
        "it — its bookings' baseline-cost series, a block the status date falls inside prorated in "
        "working minutes of the booking's calendar (ADR-0492) — and, for the budget no series "
        "carries, accrued LINEARLY over the baseline span (ADR-0473); disclosed: started budgeted "
        "activities whose recorded work disagrees with their reported percent complete",
        _EVM,
        threshold="On a cost-loaded schedule, SPI >= 1.0 is on/ahead of the planned value; "
        "< 1.0 is behind. N/A when the file carries no cost.",
    ),
    "cpi": _doc(
        "cpi",
        "CPI",
        "Cost Performance Index (N/A unless cost-loaded — a data limitation, not a missing "
        "threshold). ACWP is the reference library's sum(ACWPAC): an activity with no recorded "
        "actual cost is a 0 term, and the started, budgeted activities carrying none are counted "
        "and named beside the figure (ADR-0473) — never silently assumed to have spent nothing.",
        "BCWP / ACWP  (pass >= 1.0 when cost-loaded); ACWP is each WORK booking's performed record "
        "priced at the status-date rates (regular at the standard rate, overtime at the overtime "
        "rate), a material / cost booking's or an unrecorded booking's own actual cost, and the "
        "task's actual cost no booking carries — the timephased actual cost MS Project computes "
        "(ADR-0511); a task whose bookings do not all record an actual cost spends its own; "
        "disclosed: started budgeted activities with no actual cost",
        _EVM,
        threshold="CPI >= 1.0 is on/under budget; < 1.0 is an overrun. N/A without cost.",
    ),
    "tcpi": _doc(
        "tcpi",
        "TCPI",
        "To-Complete Performance Index (N/A unless cost-loaded — a data limitation, not a "
        "missing threshold). ACWP as for CPI; the started, budgeted activities with no actual "
        "cost are counted and named beside the figure (ADR-0473).",
        "(BAC - BCWP) / (BAC - ACWP)  (pass <= 1.0 when cost-loaded, and never once ACWP is over "
        "BAC, where the index turns negative); BCWP and ACWP as for SPI "
        "and CPI (ADR-0511); disclosed: started budgeted activities with no actual cost",
        _EVM,
        threshold="TCPI <= 1.0 means the remaining work can complete within budget at the "
        "current efficiency; > 1.0 requires better-than-planned performance. A negative value "
        "means the budget is already overspent: FAIL. N/A without cost, or with exactly the budget "
        "spent (nothing to divide by).",
    ),
    "cei_finish": _doc(
        "cei_finish",
        "CEI (Finish)",
        "Current Execution Index, finish side — single-schedule, baseline-anchored (= BFC).",
        "completed_on_time / forecast_to_be_finished",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="CEI(Finish) 96% -> PASS.",
        example_fail="CEI(Finish) 18% -> FAIL; execution is far behind the baseline.",
    ),
    "cei_start": _doc(
        "cei_start",
        "CEI (Start)",
        "Current Execution Index, start side — single-schedule, baseline-anchored (= Started On "
        "Time %, distinct from Baseline Start Compliance's Half-Step-Delay numerator).",
        "started_on_time / forecast_to_be_started",
        _ONTIME_SRC,
        threshold=_ONTIME_THR,
        example_ok="CEI(Start) 95% -> PASS.",
        example_fail="CEI(Start) 33% -> FAIL; most work is starting late.",
    ),
    "cei_bow_wave": _doc(
        "cei_bow_wave",
        "CEI (Bow Wave)",
        "Current Execution Index of the /cei view — pairwise and forecast-anchored. Of the "
        "activities the prior snapshot's current schedule forecast to finish in the month "
        "after its data date, the share that actually finished by the end of that month. A "
        "distinct metric from the baseline-anchored CEI (Finish) above — they answer "
        "different questions and must not be conflated.",
        "finished_by_end_of_P / prior_forecast_for_P  (P = month after prior data date)",
        "Bow-wave / Current Execution Index (engine/bow_wave.py, §6.D; re-verified ADR-0052).",
    ),
    "spi_t": _doc(
        "spi_t",
        "SPI(t)",
        "Time-based Earned-Schedule index (count-based; informational). Answers 'how far along "
        "the baseline finish curve is the completed work vs the time actually elapsed' — it sees "
        "stalled work (AT keeps growing while ES freezes). Reported alongside the Acumen "
        "per-activity SPI(t) below; the two methods answer different questions and can "
        "legitimately disagree in direction (ADR-0176). Only baselined activities count: finished "
        "work that was never baselined earns nothing on the baseline curve (ADR-0588).",
        "Earned Schedule / Actual Time; Earned Schedule = the Nth baseline finish, N = completed "
        "activities that have a baseline finish",
        _EVM,
    ),
    "spi_t_acumen": _doc(
        "spi_t_acumen",
        "SPI(t) — Acumen",
        "Acumen Fuse's per-activity SPI(t): the average duration-efficiency of STARTED "
        "activities, baselined or not. Each completed activity contributes baselined span / "
        "actual span (calendar); an in-progress activity contributes 0 until it finishes (the "
        "Fuse formula's blank-ActualFinish term — faithfully reproduced); a started activity with "
        "no baseline contributes 0 too (a blank baseline span evaluates to 0 — a member, not an "
        "exclusion; the members scored this way are disclosed by UID); zero-span completions "
        "(milestones) are excluded. >1 = completed work ran faster than baselined. Verified "
        "EXACT vs the Fuse Metric History on Hard_File_updated/2/3 (0.80 / 1.14 / 1.25) and on "
        "Large Test File / File2 (8.22 / 8.14 over Fuse's own 717 / 726 contributors). Only sees "
        "started work — read it together with the Earned-Schedule SPI(t) (ADR-0176, ADR-0495).",
        'AVERAGE(IF(Status="Complete", (BaselineFinish-BaselineStart)/(ActualFinish-'
        "ActualStart), ((BaselineFinish-BaselineStart)-(Finish-ProjectTimeNow))/"
        "(ActualFinish-ActualStart)))",
        "NASA Acumen metric library (SPI(t)); Fuse v8.11.0 Metric History parity.",
        threshold=">= 1.00",
        example_ok="Two tasks ran to baseline (1.0, 1.0), average 1.0 -> on pace.",
        example_fail="A 10-day-baselined task took 20 days (0.5): average 0.83 -> completed "
        "work ran 17% slower than baselined.",
    ),
    # --- Schedule-Network change (§E) + HSD ---
    "SN01": _doc(
        "SN01",
        "Total Activities",
        "Count of schedulable activities in the version.",
        "count(non-summary activities)",
        _E,
    ),
    "SN02": _doc(
        "SN02",
        "Activities Added",
        "Activities present in the current version but not the prior (by UID).",
        "current UIDs - prior UIDs",
        _E,
    ),
    "SN03": _doc(
        "SN03",
        "New Critical",
        "Activities newly on the critical path vs the prior version.",
        "critical-incomplete now and not before (present in both)",
        _E,
    ),
    "SN04": _doc(
        "SN04",
        "No Longer Critical",
        "Activities that left the critical path while still incomplete.",
        "critical-incomplete before, not now, still incomplete",
        _E,
    ),
    "SN05": _doc(
        "SN05",
        "Finish Date Slips",
        "Activities the prior plan placed to finish by now, still incomplete.",
        "prior forecast_finish <= status and incomplete now",
        _E,
    ),
    "SN06": _doc(
        "SN06",
        "Start Date Slips",
        "Activities the prior plan placed to start by now, still not started.",
        "prior forecast_start <= status and not started now",
        _E,
    ),
    "SN07": _doc(
        "SN07",
        "Remaining Duration Increases",
        "Activities whose duration grew vs the prior version. Basis note (QC audit D14, CLOSED"
        " ADR-0151): the formula compares TOTAL duration (planned+actual), not the stored"
        " remaining_duration — and that basis is now Fuse-validated UID-EXACT against the Fuse"
        " Forensic 'Original Duration' change sheet for the golden pair (9/9 UIDs). The .aft"
        " Bible (1,443 metrics) carries no 'Remaining Duration Increases' metric, so the name is"
        " this tool's §E label, not a Bible formula; a remaining-duration basis would count the"
        " 7-UID subset that excludes progressed activities whose total grew (both sets recorded"
        " in fuse_exports_2026-06.json).",
        "count(duration_now > duration_prior)",
        _E,
    ),
    "SN09": _doc(
        "SN09",
        "Float Erosion",
        "Incomplete activities whose total float decreased vs the prior version. Fuse-validated"
        " UID-exact on the golden pair (ADR-0151): the Fuse Forensic 'Total Float' change sheet,"
        " scoped the same way (non-summary + incomplete), erodes exactly the same single"
        " activity (UID 131).",
        "count(total_float_now < total_float_prior and incomplete)",
        _E,
    ),
    "SN18": _doc(
        "SN18", "Completed", "Activities at 100% complete.", "count(percent_complete >= 100)", _E
    ),
    "SN19": _doc(
        "SN19",
        "In-Progress",
        "Activities between 0% and 100% complete.",
        "count(0 < percent_complete < 100)",
        _E,
    ),
    "HSD10": _doc(
        "HSD10",
        "Net Finish Impact",
        "Calendar-day move of the project finish vs the prior version.",
        "(prior CPM finish date) - (current CPM finish date), in days",
        _C,
    ),
    # --- Driving slack ---
    "driving_slack": _doc(
        "driving_slack",
        "Driving Slack",
        "Working days an activity may slip before it delays the focus (target UID), shown to "
        "two decimals as SSI's own trace log shows them (0.63, 7.88, -8.64) and never truncated "
        "or floored to whole days (ADR-0554). The 'Driving Slack <= x d' range keeps a row by its "
        "exact working minutes, as SSI's own run does; the DRIVING / SECONDARY / TERTIARY tiers "
        "still band whole working days (ADR-0032), so a row at 0.36 d is DRIVING. An exact "
        "half-hundredth rounds away from zero: -6.125 d shows -6.13 where SSI's log shows -6.12.",
        "anchored backward pass to the focus task in working minutes; days = minutes / the "
        "project calendar's minutes per day, rounded to 0.01 (halves away from zero)",
        _SSI,
    ),
    "driving_path": _doc(
        "driving_path",
        "Driving Path (between two UIDs)",
        "The chain of activities controlling target B's date that lie on a logic route from "
        "source A — the work that, if it slips, moves B. Traced across every loaded version.",
        "driving path to B (driving_slack < 1 working day) ∩ descendants(A), ordered A → … → B",
        _SSI,
    ),
    # --- M15: reference-deck measure families (ADR-0030) ---
    "float_total_0": _doc(
        "float_total_0",
        "Total Float 0 Days",
        "Incomplete activities with no total float left (critical or negative).",
        "count(incomplete, total_float <= 0) / incomplete",
        _PBIX,
    ),
    "float_total_lt5": _doc(
        "float_total_lt5",
        "Total Float < 5 Days",
        "Incomplete activities with under 5 working days of total float (cumulative band).",
        "count(incomplete, total_float < 5d) / incomplete",
        _PBIX,
    ),
    "float_total_lt10": _doc(
        "float_total_lt10",
        "Total Float < 10 Days",
        "Incomplete activities with under 10 working days of total float (cumulative band).",
        "count(incomplete, total_float < 10d) / incomplete",
        _PBIX,
    ),
    "float_free_0": _doc(
        "float_free_0",
        "Free Float 0 Days",
        "Incomplete activities with no free float left.",
        "count(incomplete, free_float <= 0) / incomplete",
        _PBIX,
    ),
    "float_free_lt5": _doc(
        "float_free_lt5",
        "Free Float < 5 Days",
        "Incomplete activities with under 5 working days of free float (cumulative band).",
        "count(incomplete, free_float < 5d) / incomplete",
        _PBIX,
    ),
    "float_free_lt10": _doc(
        "float_free_lt10",
        "Free Float < 10 Days",
        "Incomplete activities with under 10 working days of free float (cumulative band).",
        "count(incomplete, free_float < 10d) / incomplete",
        _PBIX,
    ),
    "completed_ahead": _doc(
        "completed_ahead",
        "Completed Ahead",
        "Completed activities that finished before their baseline finish.",
        "count(actual_finish < baseline_finish) / completed-with-both-dates",
        _PBIX,
    ),
    "completed_on_schedule": _doc(
        "completed_on_schedule",
        "Completed On Schedule",
        "Completed activities that finished exactly on their baseline finish date.",
        "count(actual_finish == baseline_finish) / completed-with-both-dates",
        _PBIX,
    ),
    "completed_behind": _doc(
        "completed_behind",
        "Completed Behind Baseline",
        "Completed activities that finished after their baseline finish.",
        "count(actual_finish > baseline_finish) / completed-with-both-dates",
        _PBIX,
    ),
    "avg_days_ahead": _doc(
        "avg_days_ahead",
        "Average Days Ahead",
        "Average calendar days gained, among the early finishers.",
        "mean(baseline_finish - actual_finish) over completed-ahead",
        _PBIX,
    ),
    "avg_days_late": _doc(
        "avg_days_late",
        "Average Days Late",
        "Average calendar days lost, among the late finishers.",
        "mean(actual_finish - baseline_finish) over completed-behind",
        _PBIX,
    ),
    "avg_completion_variance": _doc(
        "avg_completion_variance",
        "Average Completion Variance",
        "Signed average finish variance across all completed activities (+ = late).",
        "mean(actual_finish - baseline_finish) over completed",
        _PBIX,
    ),
    "longer_than_planned": _doc(
        "longer_than_planned",
        "Activities Longer Than Planned",
        "Completed activities whose duration exceeded their baseline duration.",
        "count(duration > baseline_duration) / completed-with-baseline-duration",
        _PBIX,
    ),
    "shorter_than_planned": _doc(
        "shorter_than_planned",
        "Activities Shorter Than Baseline",
        "Completed activities that took less than their baseline duration.",
        "count(duration < baseline_duration) / completed-with-baseline-duration",
        _PBIX,
    ),
    "duration_ratio_min": _doc(
        "duration_ratio_min",
        "Duration Ratio Min",
        "Smallest actual-to-baseline duration ratio among completed activities.",
        "min(duration / baseline_duration)",
        _PBIX,
    ),
    "duration_ratio_avg": _doc(
        "duration_ratio_avg",
        "Duration Ratio Average",
        "Average actual-to-baseline duration ratio among completed activities.",
        "mean(duration / baseline_duration)",
        _PBIX,
    ),
    "duration_ratio_max": _doc(
        "duration_ratio_max",
        "Duration Ratio Max",
        "Largest actual-to-baseline duration ratio among completed activities.",
        "max(duration / baseline_duration)",
        _PBIX,
    ),
    "mei": _doc(
        "mei",
        "MEI",
        "Milestone Execution Index — BEI restricted to milestones.",
        "milestones finished by status / milestones baselined-to-finish by status",
        _PBIX,
        indicates=(
            "Like BEI, MEI can read **above 1.0**: the numerator counts every milestone finished "
            "by the status date, while the denominator counts only those the baseline placed to "
            "finish by then — so a milestone finished ahead of its baseline lifts the ratio over "
            "100%. A value > 1.0 means milestones are being met faster than baselined, not an "
            "error (audit M8)."
        ),
    ),
    "duration_ratio": _doc(
        "duration_ratio",
        "Duration Ratio (DRM)",
        "Per COMPLETED normal task: actual duration divided by baseline duration (working "
        "time). Rendered on the Performance Summary page as the ascending S-curve (DRM vs "
        "cumulative probability) and a histogram of the middle 70% of values; tasks without a "
        "positive baseline duration cannot form a ratio and are disclosed, never imputed.",
        "ActualDuration / BaselineDuration, completed normal tasks (milestones excluded)",
        _PAS,
        importance="The realized duration-growth history: DRM 1.0 = the task took exactly as "
        "long as baselined; the distribution tells you what growth factor history supports "
        "when judging the remaining durations (and any SRA duration multipliers).",
        indicates="A long right tail or a mode above 1.0 is chronic duration under-estimation; "
        "a mode far below 1.0 can flag padded baselines or sloppy statusing (1-day actuals "
        "against long baselines).",
    ),
    "to_go_start_ratio": _doc(
        "to_go_start_ratio",
        "To-Go Starts Ratio",
        "Activities not yet started divided by the activities the BASELINE still had left to "
        "start after the data date — how the remaining start workload compares with what the "
        "plan said should remain. The finish twin is the To-Go Finishes Ratio.",
        "count(actual start missing) / count(baseline start > data date)",
        _PAS,
        importance="Quantifies the bow wave: 1.0 = carrying exactly the to-go work the "
        "baseline planned; above 1.0 = un-started work has piled up beyond the plan.",
        indicates="A ratio well above 1.0 (especially with the finish ratio higher still) is "
        "the classic bow-wave signature — work pushed ahead of the data date without "
        "re-baselining. Undefined (N/A) when the baseline had nothing left to start.",
    ),
    "to_go_finish_ratio": _doc(
        "to_go_finish_ratio",
        "To-Go Finishes Ratio",
        "Incomplete activities divided by the activities the BASELINE still had left to finish "
        "after the data date — the finish-side twin of the To-Go Starts Ratio, plotted "
        "together as the Performance Summary G6 quad (one dot per loaded version).",
        "count(percent complete < 100) / count(baseline finish > data date)",
        _PAS,
        importance="With the starts ratio it separates an initiation problem from a completion "
        "problem: starts on plan but finishes above 1.0 = in-progress work is accumulating.",
        indicates="Both ratios above 1.0 = more to-go work than the baseline planned at this "
        "point (the bow wave, quantified). Undefined (N/A) when the baseline had nothing left "
        "to finish.",
    ),
    "hmi_tasks": _doc(
        "hmi_tasks",
        "HMI (Tasks)",
        "Hit or Miss Index for tasks — period-over-period, not cumulative. A 'hit' is a task the "
        "baseline placed to finish in the current status period that actually completed in it.",
        "tasks baselined-due this period AND completed this period / tasks baselined-due in it",
        _HMI,
        importance="HMI measures whether the team is hitting the commitments it set for THIS "
        "period — a sharper, time-boxed read than the cumulative BEI/MEI.",
        indicates="A low HMI means activities baselined to finish this period are slipping out of "
        "it; the misses are the activities that were due but did not complete.",
    ),
    "hmi_milestones": _doc(
        "hmi_milestones",
        "HMI (Milestones)",
        "Hit or Miss Index for milestones — the milestone counterpart of HMI (Tasks): milestones "
        "the baseline placed in the current status period that actually completed in it.",
        "milestones baselined-due this period AND completed this period / milestones baselined-due "
        "the period",
        _HMI,
        importance="Milestone hits/misses per period are the contract-level heartbeat of the IMS.",
        indicates="A missed milestone baselined for this period is an immediate, citable slip.",
    ),
    "cei_tasks": _doc(
        "cei_tasks",
        "CEI (Tasks)",
        "Current Execution Index for tasks — period-over-period, forecast-anchored. Of the tasks "
        "the PRIOR schedule forecast to finish in the current status period, the share that "
        "actually completed by the data date. Needs two versions (N/A for a single schedule).",
        "tasks the prior schedule forecast to finish this period AND now complete / "
        "tasks the prior schedule forecast to finish this period",
        _HMI,
        importance="CEI reads whether the team executes the plan it most recently COMMITTED to "
        "(its own forecast) — the forecast-anchored sibling of the baseline-anchored HMI.",
        indicates="A low CEI means the latest forecast is not being met; the misses are the "
        "forecast-due activities that did not complete by the data date. Validated EXACT vs the "
        "reference tool (Large Test File v1→v2: 24/129 = 0.19).",
    ),
    "cei_milestones": _doc(
        "cei_milestones",
        "CEI (Milestones)",
        "Current Execution Index for milestones — the milestone counterpart of CEI (Tasks): "
        "milestones the prior schedule forecast to finish this period that completed by the data "
        "date.",
        "milestones the prior schedule forecast to finish this period AND now complete / "
        "milestones the prior schedule forecast to finish this period",
        _HMI,
        importance="Forecast milestone execution per period — whether committed milestone dates "
        "hold.",
        indicates="A forecast-due milestone that did not complete by the data date is a citable "
        "slip against the team's own latest plan (validated vs the reference tool: 1/6 = 0.17).",
    ),
    "cei_task_starts": _doc(
        "cei_task_starts",
        "CEI (Task Starts)",
        "CEI start cut — of the activities the prior schedule forecast to START in the period, the "
        "share that actually started by the data date.",
        "count(ActualStart > 0) / count(prior Start in (prev data date, data date])",
        _HMI,
        importance="The start-side companion to CEI — are the activities the team planned to kick "
        "off this period actually starting?",
        indicates="A low value means planned starts are slipping (validated vs the reference tool: "
        "12/117 = 0.10).",
    ),
    "cei_critical": _doc(
        "cei_critical",
        "Critical CEI",
        "CEI restricted to the critical-path activities — of the CRITICAL activities the prior "
        "schedule forecast to finish this period, the share that actually completed. Critical is "
        "the CURRENT schedule's stored Critical flag (Acumen's basis); a file whose source wrote "
        "no flag — a P6 XER — reads N/A rather than a recomputed stand-in.",
        "CEI (Tasks), population filtered to activities the current schedule flags Critical "
        "(N/A without a stored flag)",
        _HMI,
        importance="Execution on the critical path is what moves the finish; this isolates CEI to "
        "the activities that matter most.",
        indicates="A low Critical CEI means the driving work is not being executed to plan "
        "(validated vs the reference tool: 0/3).",
    ),
    "cei_tasks_adjusted": _doc(
        "cei_tasks_adjusted",
        "CEI (adjusted)",
        "CEI finish cut that credits early completions — same denominator as CEI (Tasks), but the "
        "numerator also counts activities the prior schedule forecast to finish later but done "
        "ahead of plan.",
        "count(complete AND prior Finish > prev data date) / count(prior Finish in (prev, now])",
        _HMI,
        importance="Rewards finishing ahead of the committed forecast, not just on time — a fuller "
        "picture of execution than the plain CEI.",
        indicates="Higher than the plain CEI when work is being pulled forward (validated vs the "
        "reference tool: 28/129 = 0.22).",
    ),
    "fei_starts": _doc(
        "fei_starts",
        "FEI (Starts)",
        "Forecast Execution Index, start cut — forward-looking (to-go). Of the remaining work, the "
        "count of activities still forecast to START in the remaining window over the count the "
        "baseline placed there.",
        "count(Start >= now) / count(BaselineStart >= now), over Normal value tasks",
        _HMI,
        importance="FEI reads the to-go plan vs the baseline; above 1.0 means more remaining work "
        "is forecast than baselined — a to-go bow wave being pushed into the future.",
        indicates="A rising FEI is work piling into the remaining window (validated vs the "
        "reference tool on the Large Test File: ~2.78; start numerator EXACT).",
    ),
    "fei_finish": _doc(
        "fei_finish",
        "FEI (Finish)",
        "Forecast Execution Index, finish cut — the remaining activities still forecast to FINISH "
        "in the to-go window over the count the baseline placed there.",
        "count(Finish >= now AND not finished early) / count(BaselineFinish >= now), value tasks",
        _HMI,
        importance="The finish-side companion to FEI (Starts) — to-go finish load vs baseline.",
        indicates="Above 1.0 = more finishes forecast in the remaining window than baselined "
        "(validated vs the reference tool: ~2.89).",
    ),
    "bri_cumulative": _doc(
        "bri_cumulative",
        "BRI",
        "Baseline Realism Index (cumulative) — of the activities the baseline placed to finish by "
        "now, how many actually finished by now. Backward-looking realism of the baseline.",
        "count(BaselineFinish <= now AND actually finished <= now) / count(BaselineFinish <= now)",
        _HMI,
        importance="BRI asks whether the baseline was realistic / the team is executing the plan; "
        "the baselined-due activities that did not finish are the misses.",
        indicates="A low BRI means the baseline placed work to finish by now that did not — slip "
        "against the plan (validated EXACT vs the reference tool: 0.51, denominator 1228 EXACT).",
    ),
    "sem_completed": _doc(
        "sem_completed",
        "Completed Activities (SEM)",
        "Count of activities with an actual finish on or before the data date — the SEM family's "
        "cumulative completion tally over the Normal (value-task) population.",
        "SUM(IF((ActualFinish <= ProjectTimeNow) * ISNUMBER(ActualFinish), 1, 0))",
        _HMI,
        indicates="The raw executed-scope count the other SEM ratios normalize; validated exact "
        "vs the reference exports (Project2 = 20, Project5_TAMPERED = 27).",
    ),
    "sem_workoff_burden": _doc(
        "sem_workoff_burden",
        "Workoff Burden (SEM01)",
        "Activities finished in the last 30 days that the baseline had placed BEFORE that window "
        "— late work being burned down this period (the workoff of accumulated debt).",
        "SUM(IF((ActualFinish >= now-30d) * (ActualFinish <= now) * ISNUMBER(ActualFinish), "
        "IF(BaselineFinish < now-30d, 1, 0), 0))",
        _HMI,
        indicates="A high burden means this period's completions are mostly overdue backlog, not "
        "the planned current work (validated exact: 5 / 2 on the reference pair).",
    ),
    "sem_bri_current": _doc(
        "sem_bri_current",
        "BRI Current (SEM02)",
        "Of the activities the baseline placed to finish in the last 30 days, the share that "
        "actually finished inside that window — the current-period baseline realism.",
        "ROUND(count(BaselineFinish in [now-30d, now] AND ActualFinish in window) / "
        "count(BaselineFinish in [now-30d, now]), 2)",
        _HMI,
        indicates="0 means none of this window's baselined finishes landed in the window.",
    ),
    "sem_bpi_current": _doc(
        "sem_bpi_current",
        "BPI Current (SEM04)",
        "Of the activities the baseline placed to finish in the last 30 days, the share finished "
        "AT ALL by the data date (whether inside the window or earlier).",
        "ROUND(count(BaselineFinish in [now-30d, now] AND ActualFinish <= now) / "
        "count(BaselineFinish in [now-30d, now]), 2)",
        _HMI,
        indicates="Higher than BRI Current when this window's baselined work finished early.",
    ),
    "sem_bei_current": _doc(
        "sem_bei_current",
        "BEI Current (SEM05)",
        "ALL actual finishes in the last 30 days over the count the baseline placed there — the "
        "numerator is NOT restricted to the baselined set, so completing unbaselined or overdue "
        "work pushes the index above 1.",
        "ROUND(count(ActualFinish in [now-30d, now]) / count(BaselineFinish in [now-30d, now]), 2)",
        _HMI,
        indicates="Throughput vs the plan's period demand (validated exact: 1.25 = 5/4 on "
        "Project2 — five finishes against four baselined).",
    ),
    "sem_bei_cumulative": _doc(
        "sem_bei_cumulative",
        "BEI Cumulative (SEM06)",
        "ALL actual finishes to date over the activities baselined to finish by now. The SEM "
        "actual-finish twin of the DCMA-14 BEI (which counts 100%-complete activities) — the two "
        "are different metrics and both ship, separately labeled (ADR-0176 precedent).",
        "ROUND(count(ActualFinish <= now) / count(BaselineFinish <= now), 2)",
        _HMI,
        indicates="Below 1: execution is running behind the baselined-due workload.",
    ),
    "sem_tc_bei": _doc(
        "sem_tc_bei",
        "TC-BEI (SEM07)",
        "To-Complete BEI: forecast finishes still ahead over the baselined-to-go work not already "
        "finished — the execution efficiency the remaining plan implies.",
        "count(Finish >= now) / count(BaselineFinish >= now AND not finished before now)",
        _HMI,
        indicates="Above 1: more finishes are forecast to-go than the baseline placed there — "
        "the bow wave the current plan must work off.",
    ),
    "sem_fri_current": _doc(
        "sem_fri_current",
        "FRI Current (SEM08)",
        "Forecast Realism Index: of the activities the PRIOR version forecast to finish in the "
        "last 30 days, the share that actually finished in it (PreviousFinish joined by UniqueID "
        "to the preceding loaded version; N/A with no prior version, as the reference tool "
        "prints).",
        "ROUND(count(PreviousFinish in [now-30d, now] AND ActualFinish in window) / "
        "count(PreviousFinish in [now-30d, now]), 2)",
        _HMI,
        indicates="Low FRI: even the LATEST forecast is not being executed — realism of the "
        "current plan, not just the baseline.",
    ),
    "sem_delta": _doc(
        "sem_delta",
        "Delta (BEI vs TC-BEI) (SEM09)",
        "Cumulative execution efficiency minus the simple to-complete term — how much efficiency "
        "must CHANGE to hold the current forecast. Computed from its own Bible formula (the "
        "to-complete term uses the simple baselined-to-go denominator, not TC-BEI's "
        "not-yet-finished one), never as the difference of the two rounded siblings.",
        "ROUND(count(ActualFinish <= now)/count(BaselineFinish <= now) - "
        "count(Finish >= now)/count(BaselineFinish >= now), 2)",
        _HMI,
        indicates="Strongly negative: to-go demands far more efficiency than delivered to date. "
        "(The reference export's Delta cells do not reproduce from the library formula on inputs "
        "matching every sibling exactly — a vendor export artifact; the tool follows the pinned "
        "formula.)",
    ),
    "float_ratio": _doc(
        "float_ratio",
        "Float Ratio™",
        "Average, across the live activities, of each activity's total float divided by its "
        "remaining duration — how much breathing room the remaining work has relative to how much "
        "work is left. Over Normal planned/in-progress activities (completed work excluded). Both "
        "terms are the reference tool's WHOLE-DAY fields on the activity's own calendar day, so "
        "the figure is the one its grid displays. Reads N/A for the whole schedule whenever any "
        "activity's Remaining Duration field rounds to 0 days — the reference tool's own "
        "divide-by-zero, not a finding about the schedule; the aggregate form below still prints. "
        "The cited offenders are the very-tight activities (per-activity ratio < 0.1).",
        "AVERAGE(TotalFloat / RemainingDuration), Normal planned/in-progress activities",
        _HMI,
        importance="Float Ratio reads how much slack the schedule carries per day of remaining "
        "work; bands (Bible): <0.1 very tight, 0.1-0.3 tight, 0.3-0.6 healthy, >0.6 generous.",
        indicates="A very low ratio is a schedule running out of room (delay risk); an excessively "
        "high ratio flags poor logic — missing links / out-of-sequence work inflating float. "
        "An em dash means N/A: at least one activity has under half a day of remaining duration, "
        "so the average is undefined (verified against the reference tool's own ribbons, which "
        "print N/A on exactly those schedules).",
    ),
    "float_ratio_aggregate": _doc(
        "float_ratio_aggregate",
        "Float Ratio (aggregate)",
        "The Bible's OTHER form of Float Ratio™, carried under the same name: total float over "
        "total remaining duration across the same population and the same whole-day fields. It "
        "has no per-activity division to fail, so it keeps near-finished activities in both sums "
        "and still prints where the mean-of-ratios reads N/A.",
        "AVERAGE(TotalFloat) / AVERAGE(RemainingDuration), Normal planned/in-progress activities",
        _HMI,
        importance="Reported alongside the canonical Float Ratio so a few near-zero-remaining "
        "activities can't skew the period-to-period read — and so a schedule that makes the "
        "canonical form N/A still carries a float-per-day figure.",
        indicates="Tracks the canonical Float Ratio; a divergence between the two means a handful "
        "of almost-finished activities carry outsized float. The reference tool prints this form "
        "under the Float Ratio™ tile in its Analyst-report metric group and the mean-of-ratios "
        "form in its Quick-Add group — one name, two metrics.",
    ),
    "epi": _doc(
        "epi",
        "EPI",
        "Execution Progress Index — the deck's DAX adopted verbatim (ADR-0033): the "
        "recorded execution events over the events the plan expected once started.",
        "(n actual starts + n actual finishes) / (n actual starts + n baseline finishes)",
        _PBIX,
    ),
    "start_finish_ratio": _doc(
        "start_finish_ratio",
        "Start-to-Finish Ratio",
        "The deck's DAX adopted verbatim (ADR-0033): scheduled start/finish pairs per "
        "actually-completed pair; falls toward 1.0 as the schedule finishes things.",
        "n(start & finish present) / n(actual start & actual finish present)",
        _PBIX,
    ),
    "elapsed_since_last_finish": _doc(
        "elapsed_since_last_finish",
        "% Schedule Elapsed Since Latest Actual Finish",
        "Share of the elapsed schedule that has passed since anything actually finished.",
        "(status - max(actual_finish)) / (status - project_start), at most 100 %",
        _PBIX,
    ),
    "forecast_cpm": _doc(
        "forecast_cpm",
        "Finish Forecast — Schedule Logic (CPM)",
        "The network's own computed finish, given its logic, durations, and calendar.",
        "CPM forward-pass project finish",
        _PBIX,
    ),
    "forecast_rate": _doc(
        "forecast_rate",
        "Finish Forecast — Completion Rate",
        "Throughput extrapolation: to-go activities at the historical completions-per-month pace.",
        "status + (remaining / (completed / elapsed_months)) months",
        _PBIX,
    ),
    "forecast_earned_schedule": _doc(
        "forecast_earned_schedule",
        "Finish Forecast — Earned Schedule",
        "The standard Earned-Schedule estimate-at-completion on the working-time axis.",
        "IEAC(t) = AT + (PD - ES) / SPI(t)",
        _PBIX,
    ),
    # --- Derived metrics (Layer A) — standard secondary figures computed deterministically from the
    # primary metrics above (engine, never the AI); see docs/PLAN/AI-DERIVED-METRICS-SCOPE.md. ---
    "dcma_pass_rate": _doc(
        "dcma_pass_rate",
        "DCMA Checks Passed (derived)",
        "Headline schedule-health figure: the share of APPLICABLE DCMA-14 checks that pass. "
        "Not-applicable checks are excluded from the denominator (DCMA convention), so it reads "
        "the same way an assessor tallies the 14-point card. Derived from the audit's own "
        "pass/fail tally — it cannot disagree with the per-check results.",
        "passing applicable checks / (passing + failing applicable checks) x 100",
        _DCMA,
        indicates=(
            "A low pass rate flags a schedule that breaks several DCMA construction rules at once; "
            "read it alongside WHICH checks fail (a single critical-path or BEI failure matters "
            "more than several cosmetic ones)."
        ),
    ),
    "population_share": _doc(
        "population_share",
        "Population Share (derived)",
        "The percentage of a metric's population that its count represents — the standard "
        "normalisation that turns a raw 'N of M' count into a comparable rate (e.g. 12 of 126 hard "
        "constraints = 9.5%). Computed from the primary metric's own count and population, to one "
        "decimal place; undefined (not a fabricated 0) when the population is empty.",
        "count / population x 100",
        "Standard ratio normalisation / the Acumen population-ratio metrics (NASA metric library).",
        indicates=(
            "Lets two schedules of different sizes be compared on the same axis; a rising share "
            "across versions is a normalised trend a raw count would obscure."
        ),
    ),
}


#: Real-world "how it's used" examples for the metrics that appear as report column headers, so the
#: hover call-out can show definition + how-it's-calculated + a concrete use. Merged into the docs
#: below (kept here rather than inline so the example wording lives in one auditable block).
_USE_CASES: dict[str, str] = {
    # --- Schedule-quality ribbon ---
    "missing_logic": (
        "On a plant-overhaul IMS an activity left with no successor (an open end) pushes nothing "
        "when it slips, so the finish looks safe when it isn't. Reviewers count open ends before "
        "accepting a baseline, and a jump between updates flags links quietly deleted to hide a "
        "driver."
    ),
    "logic_density": (
        "A 1,200-activity schedule with only ~1 link per activity was drawn as a bar chart, not "
        "networked, so its critical path can't be trusted. Estimators use logic density to tell a "
        "genuinely networked schedule from a padded one before relying on its forecast."
    ),
    "critical": (
        "Counts how many incomplete activities currently have zero float (drive the finish) — "
        "'today 8 tasks control the completion date' — so a recovery team spends effort on those, "
        "not on work that still has slack."
    ),
    "hard_constraints": (
        "A 'Must Finish On' date pinned to a milestone overrides the network logic. Forensic "
        "analysts count hard constraints to find dates hard-coded to mask a slip instead of being "
        "driven by predecessors."
    ),
    "negative_float": (
        "Negative float means the plan is already mathematically late against a deadline. A claims "
        "analyst uses the count to quantify how much of the schedule is impossible as drawn and to "
        "size the delay."
    ),
    "number_of_lags": (
        "A 20-day lag buried on a relationship hides waiting time as if it were nothing. Reviewers "
        "count lags to find float manufactured by inserting delay instead of real, statusable work."
    ),
    "number_of_leads": (
        "A negative lag (lead) lets a successor start before its predecessor finishes — often "
        "inserted to pull a finish date in artificially. DCMA flags leads because they distort the "
        "true critical path."
    ),
    "merge_hotspot": (
        "An activity with many predecessors is a merge point where parallel paths converge and "
        "risk concentrates (merge bias). A slip on ANY feeder delays the merge, so schedulers "
        "protect "
        "hotspots with extra contingency."
    ),
    # --- Completion performance ---
    "completed_ahead": (
        "If 70% of finished work came in ahead of baseline the durations were probably padded. "
        "Owners use completed-ahead to test whether a contractor's plan was realistic or "
        "sandbagged to bank float."
    ),
    "completed_on_schedule": (
        "A high share finishing EXACTLY on the baseline date is a red flag that actuals are being "
        "snapped to plan ('statusing to plan') rather than reported honestly — used to audit data "
        "quality."
    ),
    "completed_behind": (
        "A rising share of activities finishing behind baseline is the early warning a PM cites to "
        "justify a recovery plan before the slip reaches the critical path."
    ),
    "longer_than_planned": (
        "Counting activities that ran longer than baseline tells an estimator which work was "
        "systematically under-durationed, feeding more realistic durations into the next bid."
    ),
    "shorter_than_planned": (
        "Many activities finishing well short of baseline suggests durations were inflated; used "
        "with completed-ahead to argue the baseline carried hidden float."
    ),
    "duration_ratio_min": (
        "The smallest actual/baseline duration ratio surfaces the most over-estimated activity — "
        "the single task that finished in a fraction of its planned duration."
    ),
    "duration_ratio_avg": (
        "The average actual/baseline duration ratio is a one-number realism check — a 1.4 average "
        "says work is taking 40% longer than planned, which an analyst applies to forecast the "
        "remaining durations."
    ),
    "duration_ratio_max": (
        "The largest actual/baseline ratio flags the worst duration blow-out — the activity that "
        "most exceeded its plan, a starting point for a root-cause review."
    ),
    "avg_days_ahead": (
        "The average earliness of the early finishers shows how much margin the baseline carried — "
        "large values support an argument that durations were padded."
    ),
    "avg_days_late": (
        "The average lateness of the late finishers quantifies typical slip per activity ('late "
        "tasks ran 6 working days over'), used to set a realistic schedule-margin allowance."
    ),
    "avg_completion_variance": (
        "The mean finish variance (+ = late) across completed work is the single trend number a PM "
        "tracks update-to-update to see whether execution is improving or decaying."
    ),
    "mei": (
        "MEI (milestones met vs due) is the leadership 'are we keeping our commitments' number — a "
        "contract with 12 milestones due and 7 met reads MEI 0.58, a citable status-review fact."
    ),
    "epi": (
        "EPI compares execution events recorded to those expected this period — used to catch a "
        "schedule statused selectively (only the good news entered) so progress looks better than "
        "it is."
    ),
    "start_finish_ratio": (
        "Comparing scheduled start/finish pairs to actual pairs detects activities started or "
        "finished out of the planned order — a sign of out-of-sequence work that invalidates the "
        "logic."
    ),
    "elapsed_since_last_finish": (
        "The share of the elapsed calendar days since the most recent actual finish flags a "
        "stalled schedule — a long gap "
        "means no work has completed lately, prompting a check that status is current."
    ),
}
METRIC_DICTIONARY = {
    mid: (replace(doc, use_case=_USE_CASES[mid]) if mid in _USE_CASES else doc)
    for mid, doc in METRIC_DICTIONARY.items()
}


def metric_doc(metric_id: str) -> MetricDoc | None:
    """The help entry for ``metric_id`` (or ``None`` if undocumented)."""
    return METRIC_DICTIONARY.get(metric_id)


def _gloss(
    name: str, definition: str, formula: str, use_case: str, indicates: str = ""
) -> MetricDoc:
    return MetricDoc(
        metric_id="",
        name=name,
        definition=definition,
        formula=formula,
        source="Schedule-analysis concept (in-tool glossary).",
        indicates=indicates,
        use_case=use_case,
    )


#: A glossary for the DISPLAY columns that aren't engine-emitted DCMA/quality metrics (float bands,
#: the trend status counts, the legacy 3-point SRA inputs, and the SRA SSI run/sensitivity fields).
#: Kept OUT of METRIC_DICTIONARY (so coverage / reliability / dictionary-markdown tests see only the
#: real engine metrics) but fed to the SAME hover call-out so every report header can be
#: explained — definition, how it's calculated, and a real-world use.
_FIELD_GLOSSARY: dict[str, MetricDoc] = {
    "total_float": _gloss(
        "Total Float",
        "Working days an activity can slip without delaying the project finish.",
        "late_finish - early_finish (from the CPM pass); an activity on its own calendar "
        "(a task calendar or an elapsed duration) measures the same window in ITS calendar's "
        "working minutes, exactly as MS Project stores Total Slack",
        "An owner uses the 0-day band as the live critical path; a band of activities at 1-2 days "
        "of total float is the 'near-critical' work that becomes critical with one bad week.",
        "Zero or negative total float = the activity drives (or is past) the finish.",
    ),
    "free_float": _gloss(
        "Free Float",
        "Working days an activity can slip without delaying its OWN immediate successor.",
        "min(successor early_start) - activity early_finish",
        "Free float shows where a single activity can absorb a slip locally without renegotiating "
        "downstream dates — a foreman uses it to resequence crews without touching the schedule.",
        "Free float <= total float; a feeder with free float can slip silently up to that limit.",
    ),
    "completed": _gloss(
        "Completed",
        "Activities recorded as 100% complete as of the data date.",
        "count(percent_complete == 100) in the version",
        "Tracking the completed count per update is the simplest progress curve a PM shows "
        "leadership — a flat count between updates means no work finished that period.",
    ),
    "in_progress": _gloss(
        "In Progress",
        "Activities started but not finished as of the data date.",
        "count(0 < percent_complete < 100)",
        "A growing in-progress count with few completions is the classic 'everything open, nothing "
        "done' pattern reviewers flag as work being started to show motion without finishing it.",
    ),
    # --- legacy 3-point SRA inputs ---
    "optimistic_duration": _gloss(
        "Optimistic (Best Case) duration",
        "The shortest credible duration for an activity in the risk model.",
        "analyst-entered, or auto = remaining x low multiplier",
        "The optimistic leg is the upside an SME signs off as achievable only if everything goes "
        "right — it sets the left tail of the finish-date S-curve.",
    ),
    "most_likely_duration": _gloss(
        "Most Likely duration",
        "The single most probable duration — the peak of the activity's distribution.",
        "the current Remaining Duration (or analyst-entered)",
        "The Most Likely is what the deterministic schedule already uses; the simulation centres "
        "each activity here and spreads around it.",
    ),
    "pessimistic_duration": _gloss(
        "Pessimistic (Worst Case) duration",
        "The longest credible duration for an activity in the risk model.",
        "analyst-entered, or auto = remaining x high multiplier",
        "The pessimistic leg captures the realistic bad day (rework, weather, late material) and "
        "sets the right tail that drives the P80/P90 contingency dates.",
    ),
    # --- SRA SSI run / sensitivity fields ---
    "risk_ranking_factor": _gloss(
        "Risk Ranking Factor (0-5)",
        "A 0-5 rating that sets each task's Best/Worst-case spread from the factor table.",
        "0 = no uncertainty (BC=ML=WC); 1-5 widen the best%-of-ML / add% spread",
        "An estimator ranks the few driving tasks 1-5 by how uncertain their durations are and "
        "leaves stable work at 0, so the simulation only spreads the activities that actually "
        "carry risk.",
    ),
    "bc_duration": _gloss(
        "Best Case (BC) duration",
        "The low end of a task's sampled duration range, in working days.",
        "BC = ML x (best%/100) from the factor",
        "BC is the optimistic duration the Monte-Carlo can draw — collectively the BCs set how "
        "early the finish can realistically land (the acceleration opportunity).",
    ),
    "wc_duration": _gloss(
        "Worst Case (WC) duration",
        "The high end of a task's sampled duration range, in working days.",
        "WC = ML x (1 + add%/100) from the factor",
        "WC is the pessimistic duration the simulation can draw; the WCs of the driving tasks are "
        "what push the P80/P90 finish dates out and size the schedule contingency.",
    ),
    "ml_duration": _gloss(
        "Most Likely (ML) duration",
        "The centre of a task's distribution — its current Remaining Duration.",
        "ML = the task's current Remaining Duration",
        "Setting ML to remaining (not original) duration is what keeps the all-ML run equal to the "
        "deterministic CPM finish, so the simulation is anchored to the real schedule.",
    ),
    "opportunity_accelerate": _gloss(
        "Opportunity to Accelerate",
        "Working days the focus finish pulls IN when this one task is set to its Best Case.",
        "baseline_finish - finish_with_task_at_BC",
        "The opportunity column tells a recovery team which single task, if accelerated, buys the "
        "most finish-date back — the highest-leverage place to crash the schedule.",
    ),
    "risk_of_delay": _gloss(
        "Risk of Delay",
        "Working days the focus finish pushes OUT when this one task is set to its Worst Case.",
        "finish_with_task_at_WC - baseline_finish",
        "The risk column ranks which task most threatens the finish if it goes long — where to put "
        "management reserve or a mitigation plan first.",
    ),
    "total_sensitivity": _gloss(
        "Total Sensitivity",
        "The full swing in the focus finish from a task's Best to Worst case.",
        "Opportunity to Accelerate + Risk of Delay (working days)",
        "Total sensitivity is the tornado bar length — the one number that ranks every activity by "
        "how much it can move the completion date, focusing risk attention on the top few.",
    ),
    "deterministic_finish": _gloss(
        "Deterministic finish",
        "The logic-only (all-Most-Likely) focus finish — the current schedule's own date.",
        "the CPM finish of the focus event with every task at ML",
        "The gap between the deterministic finish and the P50 is the contingency the current logic "
        "does not yet carry — the headline 'how optimistic is this date' fact.",
    ),
    "mean_finish": _gloss(
        "Mean finish",
        "The average simulated finish date across all iterations.",
        "mean(simulated focus-finish dates)",
        "The mean vs the deterministic finish shows the directional bias the risk model adds; a "
        "mean well past the deterministic date says the plan is optimistic on average.",
    ),
    "std_dev_finish": _gloss(
        "Standard deviation",
        "The spread of the simulated finish dates around the mean.",
        "std(simulated finish dates); shown in working AND calendar days",
        "A large standard deviation means the finish is highly uncertain (wide P10-P90), so a "
        "schedule with a tight commitment needs more contingency or risk burn-down.",
    ),
    # --- JCL joint cost-&-schedule confidence (ADR-0269) ---------------------------------
    "eac": _gloss(
        "EAC (Estimate at Completion)",
        "The simulated total project cost at completion: completed tasks at their final "
        "cost, plus each incomplete task's spend to date and remaining budget — of which "
        "only the time-dependent share burns over the iteration's sampled duration.",
        "EAC_i = sum(completed finals) + sum(spent + ((1-tau) x rem + tau x rem x sampled/ML "
        "remaining duration) x cost multiplier), rem = budget x (1 - %complete); tau = the "
        "time-dependent share (default 1.0). All ratios & multipliers at 1 give the "
        "deterministic EAC, which equals AC + (BAC - EV) when actuals are recorded and "
        "EV = sum(budget x %complete) (clean EVM data)",
        "The EAC distribution is the cost half of a JCL: its P50/P80 against the budget says "
        "whether the cost commitment is realistic, exactly as the finish percentiles do for "
        "the date.",
    ),
    "scl": _gloss(
        "SCL (Schedule Confidence Level)",
        "The probability of finishing on or before the target date — the schedule marginal "
        "of the joint run.",
        "SCL = P(finish <= target date) = iterations meeting the date / iterations",
        "SCL is what a schedule-only SRA reports; NASA reserves the word JCL for the joint "
        "number (CEH App. J), so quoting an SCL as a JCL overstates confidence.",
    ),
    "ccl": _gloss(
        "CCL (Cost Confidence Level)",
        "The probability of the EAC landing at or below the target cost — the cost marginal "
        "of the joint run.",
        "CCL = P(EAC <= target cost) = iterations meeting the cost / iterations",
        "CCL vs SCL shows which commitment (cost or date) is the weaker promise; the joint "
        "JCL can never exceed the smaller of the two.",
    ),
    "jcl": _gloss(
        "JCL (Joint Confidence Level)",
        "The probability of finishing at or below the target cost AND on or before the "
        "target date in the same iteration (NASA NPR 7120.5F / CEH App. J; the policy "
        "anchor is ~70%).",
        "JCL = P(finish <= target date AND EAC <= target cost); JCL <= min(SCL, CCL)",
        "The number agencies commit to at decision points: it prices cost and schedule risk "
        "together, capturing the coupling a separate SCL and CCL miss (a slip burns money).",
    ),
}


def field_or_metric_doc(key: str) -> MetricDoc | None:
    """Help for a report column header: a real engine metric first, then the display glossary."""
    return METRIC_DICTIONARY.get(key) or _FIELD_GLOSSARY.get(key)


def field_help_payload(keys: Sequence[str]) -> dict[str, dict[str, str]]:
    """A JSON-able {key: {name, definition, formula, use, indicates}} for client-rendered tables
    (the SRA SSI run/sensitivity tables are built in JS) so they show the same hover call-out."""
    out: dict[str, dict[str, str]] = {}
    for k in keys:
        doc = field_or_metric_doc(k)
        if doc is not None:
            out[k] = {
                "name": doc.name,
                "definition": doc.definition,
                "formula": doc.formula,
                "use": doc.use_case or doc.importance,
                "indicates": doc.indicates,
            }
    return out


def documented_metric_ids() -> frozenset[str]:
    return frozenset(METRIC_DICTIONARY)


# --------------------------------------------------------------------------------------
# Reliability-Dimension framework (NASA Schedule Management Handbook §6, plan section C).
# Each metric is tagged with the schedule-reliability dimension it most informs, so the
# dictionary can present the handbook's four-dimension organizing lens. This is an
# ORGANIZATIONAL label over the existing metrics — presentation only; it changes no computed
# figure (so it does not engage the parity law). The mapping is family-level with the rationale
# below; an unmapped id falls through to "Realism" (the execution-performance bucket).
# --------------------------------------------------------------------------------------

RELIABILITY_DIMENSIONS = ("Comprehensiveness", "Construction", "Realism", "Affordability")

#: cost-based EVM indices — the only cost-feasibility (affordability) measures the tool carries
_DIM_AFFORDABILITY = frozenset({"spi", "cpi", "tcpi"})
#: "is everything captured and tied in?" — network/logic completeness, resource loading, census
_DIM_COMPREHENSIVENESS = frozenset(
    {"DCMA01", "DCMA10", "missing_logic", "SN01", "SN02", "SN18", "SN19"}
)
#: "is the network built per scheduling best practice?" — logic quality, constraints, float health
_DIM_CONSTRUCTION = frozenset(
    {
        "DCMA02",
        "DCMA03",
        "DCMA04_FS",
        "DCMA04_SSFF",
        "DCMA04_SF",
        "DCMA05",
        "DCMA06",
        "DCMA07",
        "DCMA08",
        "DCMA09",
        "DCMA09_ACTUAL",
        "DCMA12",
        "dcma_pass_rate",  # derived: the DCMA-14 construction-quality roll-up
        "logic_density",
        "critical",
        "hard_constraints",
        "negative_float",
        "insufficient_detail",
        "number_of_lags",
        "number_of_leads",
        "merge_hotspot",
        "logic_unsupported_dates",
        "logic_on_summary_tasks",
        "SN03",
        "SN04",
        "driving_slack",
        "driving_path",
        "float_total_0",
        "float_total_lt5",
        "float_total_lt10",
        "float_free_0",
        "float_free_lt5",
        "float_free_lt10",
        "float_ratio",
        "float_ratio_aggregate",
    }
)


def reliability_dimension(metric_id: str) -> str:
    """The NASA reliability dimension a metric most informs (organizational tag, not a figure).

    Affordability = cost EVM; Comprehensiveness = network/resource/census completeness; Construction
    = network-build quality (logic, constraints, float); everything else (execution performance,
    variance, forecasts, slips) is Realism — "is the plan achievable and matching reality?"
    """
    if metric_id in _DIM_AFFORDABILITY:
        return "Affordability"
    if metric_id in _DIM_COMPREHENSIVENESS:
        return "Comprehensiveness"
    if metric_id in _DIM_CONSTRUCTION:
        return "Construction"
    return "Realism"


def render_dictionary_markdown() -> str:
    """Render the metric dictionary as a Markdown table — the source of `docs/METRIC-DICTIONARY.md`.

    `docs/METRIC-DICTIONARY.md` is generated from this (a test asserts it stays in sync), so the
    in-tool `/help` page and the committed doc can never drift apart.
    """
    lines = [
        "# Metric dictionary",
        "",
        "> Generated from `schedule_forensics.web.help.METRIC_DICTIONARY`. To regenerate:",
        '> `python -c "from schedule_forensics.web.help import render_dictionary_markdown as r;'
        " open('docs/METRIC-DICTIONARY.md','w').write(r())\"`",
        "",
        "Every metric/measure the tool emits, with its formula and source. Each computed "
        "value also cites **file + UniqueID + task name** so it can be verified in the parent "
        "schedule (§6). The **Dimension** column tags each metric with the NASA Schedule "
        "Management Handbook reliability dimension it most informs (Comprehensiveness / "
        "Construction / Realism / Affordability) — an organizational lens, not a computed figure.",
        "",
        "| Metric | Dimension | Definition | Formula | Source |",
        "|--------|-----------|------------|---------|--------|",
    ]
    for doc in METRIC_DICTIONARY.values():
        dim = reliability_dimension(doc.metric_id)
        lines.append(f"| {doc.name} | {dim} | {doc.definition} | `{doc.formula}` | {doc.source} |")
    return "\n".join(lines) + "\n"
