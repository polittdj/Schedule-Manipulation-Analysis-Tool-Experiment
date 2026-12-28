"""Manipulation-detection tests — golden (no false positives) + synthetic signal cases (§6.D)."""

from __future__ import annotations

import datetime as dt
import itertools
from itertools import pairwise
from typing import Any

import pytest

from schedule_forensics.engine.change_effects import compute_change_effects
from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.diff import diff_versions
from schedule_forensics.engine.manipulation import detect_manipulation, trend_across_versions
from schedule_forensics.engine.recommendations import Finding, Severity
from schedule_forensics.model.assignment import Assignment
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task

MON = dt.datetime(2025, 1, 6, 8, 0)
DAY = 480


def _s(tasks: list[Task], rels: list[Relationship] | None = None, **kw: object) -> Schedule:
    return Schedule(
        name="s", project_start=MON, tasks=tuple(tasks), relationships=tuple(rels or []), **kw
    )


def _chain(durations: dict[int, int], **task_kw: object) -> Schedule:
    tasks = [Task(unique_id=u, name=f"T{u}", duration_minutes=d) for u, d in durations.items()]
    uids = list(durations)
    rels = [Relationship(predecessor_id=a, successor_id=b) for a, b in itertools.pairwise(uids)]
    return _s(tasks, rels, **task_kw)


def test_golden_p2_to_p5_surfaces_only_the_real_tamper_signals(
    golden_project2: Schedule, golden_project5: Schedule
) -> None:
    # The authoritative (TAMPERED) Project5 vs Project2 (ADR-0112) — every fired signal is a
    # REAL, raw-verified file delta, and nothing else fires:
    #   1. MANIP_DELETED_LOGIC — 2 removed logic links (106→135, 113→138).
    #   2. MANIP_CONSTRAINT_ADDED — UID 131 "Set HVAC trim…" went ASAP→MSO (a hard constraint)
    #      on still-incomplete work that is now at 0 total float: the constraint-abuse vector the
    #      prior detector set missed (audit F-05 / ADR-0130). It fires ONLY because the new hard
    #      constraint is actually clamping (≤0 float), not on every constraint edit.
    #   3. MANIP_ADDED_LOGIC (ADR-0176) — 3 relationships exist in P5 that P2 lacks
    #      (48→41, 49→56, 131→142; verified against the raw MSPDI link sets).
    #   4. MANIP_WORK_CHANGE (ADR-0176) — 8 still-incomplete activities had planned work raised
    #      (e.g. UID 34 'Excavate elevator pit' 960→7200 min; raw-verified).
    #   5. MANIP_RESOURCE_CHANGE (ADR-0176) — 11 bookings re-booked effort (membership unchanged).
    #   6. MANIP_LEVELING_REDUCED (ADR-0595) — four activities that have not started have a smaller
    #      <LevelingDelay> in P5 (124: 35 → 21 elapsed days; read from the raw MSPDI). UID 34 went
    #      from 14 to 0 and is not one of them: it is under way in P5, where no delay holds it.
    # Baselines unchanged, no deleted tasks, no edited actuals, no shortened durations, calendar
    # unchanged, no cost data in the goldens — so nothing else fires.
    findings = detect_manipulation(golden_project5, golden_project2)
    by_id = {f.metric_id: f for f in findings}
    assert set(by_id) == {
        "MANIP_DELETED_LOGIC",
        "MANIP_CONSTRAINT_ADDED",
        "MANIP_ADDED_LOGIC",
        "MANIP_WORK_CHANGE",
        "MANIP_RESOURCE_CHANGE",
        "MANIP_LEVELING_REDUCED",
    }
    leveling = by_id["MANIP_LEVELING_REDUCED"]
    assert [c.unique_id for c in leveling.citations] == [41, 75, 76, 124]
    assert leveling.severity is Severity.LOW and "35 → 21 elapsed days" in leveling.detail
    constraint = by_id["MANIP_CONSTRAINT_ADDED"]
    assert [c.unique_id for c in constraint.citations] == [131]
    assert "3 logic links added" in by_id["MANIP_ADDED_LOGIC"].title
    work = by_id["MANIP_WORK_CHANGE"]
    assert "8 incomplete activities" in work.title and "8 increased, 0 decreased" in work.detail
    res = by_id["MANIP_RESOURCE_CHANGE"]
    assert "11 re-booked effort" in res.detail and res.severity is Severity.MEDIUM


def test_constraint_abuse_fires_only_when_a_new_hard_constraint_clamps_float() -> None:
    """ADR-0130 / F-05: a hard constraint added to incomplete work that is now at ≤0 float fires
    (the masking signature); a hard constraint on a task with positive float, or a soft-constraint
    edit, does NOT (so benign contractual constraints don't cry wolf)."""
    chain = [
        Task(unique_id=1, name="T1", duration_minutes=DAY),
        Task(unique_id=2, name="T2", duration_minutes=DAY),
    ]
    link = [Relationship(predecessor_id=1, successor_id=2)]
    prior = _s(chain, link)
    # task 2 is the last activity (float 0); pin it with an MSO at its natural start -> clamping
    pinned = Task(
        unique_id=2,
        name="T2",
        duration_minutes=DAY,
        constraint_type=ConstraintType.MSO,
        constraint_date=dt.datetime(2025, 1, 7, 8, 0),
    )
    current = _s([chain[0], pinned], link)
    ids = {f.metric_id for f in detect_manipulation(current, prior)}
    assert "MANIP_CONSTRAINT_ADDED" in ids

    # negative: a SOFT constraint edit (ASAP -> SNET) is not a hard constraint -> no fire
    soft = Task(
        unique_id=2,
        name="T2",
        duration_minutes=DAY,
        constraint_type=ConstraintType.SNET,
        constraint_date=dt.datetime(2025, 1, 7, 8, 0),
    )
    soft_ids = {f.metric_id for f in detect_manipulation(_s([chain[0], soft], link), prior)}
    assert "MANIP_CONSTRAINT_ADDED" not in soft_ids

    # negative: a hard constraint on a task with POSITIVE float (non-binding) -> no fire.
    # Diamond: 1->2->4 (long) and 1->3->4 (short) gives task 3 float; constrain 3 far in the future.
    diamond = [
        Task(unique_id=1, name="A", duration_minutes=DAY),
        Task(unique_id=2, name="B", duration_minutes=3 * DAY),
        Task(unique_id=3, name="C", duration_minutes=DAY),
        Task(unique_id=4, name="D", duration_minutes=DAY),
    ]
    dlinks = [
        Relationship(predecessor_id=1, successor_id=2),
        Relationship(predecessor_id=2, successor_id=4),
        Relationship(predecessor_id=1, successor_id=3),
        Relationship(predecessor_id=3, successor_id=4),
    ]
    d_prior = _s(diamond, dlinks)
    c3 = Task(
        unique_id=3,
        name="C",
        duration_minutes=DAY,
        constraint_type=ConstraintType.SNLT,
        constraint_date=dt.datetime(2025, 6, 1, 8, 0),  # far future -> does not bind float
    )
    d_current = _s([diamond[0], diamond[1], c3, diamond[3]], dlinks)
    d_ids = {f.metric_id for f in detect_manipulation(d_current, d_prior)}
    assert "MANIP_CONSTRAINT_ADDED" not in d_ids  # positive float -> not clamping -> no fire


def test_calendar_gaming_fires_only_on_loosening() -> None:
    """ADR-0130 / F-05: adding working time (here, a longer work day) fires, cited to the project
    calendar (UID 0); removing working time does not (only loosening can absorb a slip)."""
    task = [Task(unique_id=1, name="T", duration_minutes=DAY)]
    prior = _s(task, calendar=Calendar(working_minutes_per_day=480))
    looser = _s(task, calendar=Calendar(working_minutes_per_day=600))  # +2h/day
    findings = detect_manipulation(looser, prior)
    cal = next((f for f in findings if f.metric_id == "MANIP_CALENDAR_LOOSENED"), None)
    assert cal is not None
    assert [c.unique_id for c in cal.citations] == [0]  # cited to the project calendar

    # negative: a SHORTER work day (less working time) is not a masking signal -> no fire
    tighter = _s(task, calendar=Calendar(working_minutes_per_day=420))
    tighter_ids = {f.metric_id for f in detect_manipulation(tighter, prior)}
    assert "MANIP_CALENDAR_LOOSENED" not in tighter_ids


def test_detect_deleted_task_on_critical_path() -> None:
    prior = _chain({1: DAY, 2: 2 * DAY, 3: DAY})  # 1->2->3, all critical
    current = _s(
        [
            Task(unique_id=1, name="T1", duration_minutes=DAY),
            Task(unique_id=3, name="T3", duration_minutes=DAY),
        ]
    )  # task 2 (critical) removed, along with its links
    findings = detect_manipulation(current, prior)
    ids = {f.metric_id for f in findings}
    assert "MANIP_DELETED_TASK" in ids and "MANIP_DELETED_LOGIC" in ids
    deleted = next(f for f in findings if f.metric_id == "MANIP_DELETED_TASK")
    assert deleted.severity is Severity.HIGH  # the deleted task was on the prior critical path
    assert any(c.unique_id == 2 for c in deleted.citations)


def test_deleted_logic_citations_carry_the_prior_file() -> None:
    # §6 contract: every citation names its source file — deleted-logic findings cite the prior.
    prior = _chain({1: DAY, 2: 2 * DAY, 3: DAY}, source_file="prior.mpp")
    current = _s(
        [
            Task(unique_id=1, name="T1", duration_minutes=DAY),
            Task(unique_id=3, name="T3", duration_minutes=DAY),
        ]
    )
    logic = next(
        f for f in detect_manipulation(current, prior) if f.metric_id == "MANIP_DELETED_LOGIC"
    )
    assert logic.citations and all(c.source_file == "prior.mpp" for c in logic.citations)


def test_detect_shortened_duration_on_incomplete() -> None:
    prior = _s([Task(unique_id=1, name="A", duration_minutes=10 * DAY)])
    current = _s([Task(unique_id=1, name="A", duration_minutes=4 * DAY, percent_complete=20.0)])
    findings = detect_manipulation(current, prior)
    f = next(f for f in findings if f.metric_id == "MANIP_SHORTENED_DURATION")
    assert f.citations[0].unique_id == 1 and f.severity is Severity.MEDIUM


def test_detect_baseline_date_change() -> None:
    prior = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                baseline_finish=dt.datetime(2025, 2, 1, 17, 0),
            )
        ]
    )
    current = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                baseline_finish=dt.datetime(2025, 4, 1, 17, 0),
            )
        ]
    )
    f = next(
        f for f in detect_manipulation(current, prior) if f.metric_id == "MANIP_BASELINE_CHANGE"
    )
    assert f.severity is Severity.HIGH and f.citations[0].unique_id == 1


def test_detect_edited_actual_but_not_newly_set() -> None:
    # newly-set actual (None -> date) is normal progress and must NOT flag
    prior_new = _s([Task(unique_id=1, name="A", duration_minutes=DAY, percent_complete=0.0)])
    current_new = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                percent_complete=100.0,
                actual_finish=dt.datetime(2025, 1, 7, 17, 0),
            )
        ]
    )
    assert not any(
        f.metric_id == "MANIP_ACTUAL_CHANGE" for f in detect_manipulation(current_new, prior_new)
    )
    # an EDITED actual (date -> different date) IS the 06A504* signal
    prior_edit = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                percent_complete=100.0,
                actual_finish=dt.datetime(2025, 1, 7, 17, 0),
            )
        ]
    )
    current_edit = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                percent_complete=100.0,
                actual_finish=dt.datetime(2025, 1, 14, 17, 0),
            )
        ]
    )
    f = next(
        f
        for f in detect_manipulation(current_edit, prior_edit)
        if f.metric_id == "MANIP_ACTUAL_CHANGE"
    )
    assert f.severity is Severity.HIGH and f.citations[0].unique_id == 1


def test_all_manipulation_findings_are_cited() -> None:
    prior = _chain({1: 5 * DAY, 2: 5 * DAY}, status_date=dt.datetime(2025, 1, 20, 17, 0))
    current = _s(
        [
            Task(
                unique_id=1,
                name="T1",
                duration_minutes=2 * DAY,
                percent_complete=10.0,
                baseline_finish=dt.datetime(2025, 4, 1, 17, 0),
            )
        ],
        status_date=dt.datetime(2025, 1, 20, 17, 0),
    )  # task 2 deleted, task 1 shortened + baseline moved
    findings = detect_manipulation(current, prior)
    assert findings and all(f.citations for f in findings)


def test_trend_across_versions_orders_and_counts(
    golden_project2: Schedule, golden_project5: Schedule
) -> None:
    trend = trend_across_versions([golden_project2, golden_project5])
    assert len(trend) == 2
    assert trend[0].version_index == 0 and trend[1].version_index == 1
    assert trend[0].completed == 20 and trend[1].completed == 27  # progress between snapshots
    assert trend[0].critical == 41 and trend[1].critical == 4
    assert trend[1].project_finish > trend[0].project_finish  # the finish slipped later


def test_detect_erased_actual_date() -> None:
    # date -> None (progress un-statused) is the classic history rewrite and must flag —
    # it used to read as normal statusing because only date -> date edits were checked
    prior = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                percent_complete=100.0,
                actual_start=dt.datetime(2025, 1, 6, 8, 0),
                actual_finish=dt.datetime(2025, 1, 7, 17, 0),
            )
        ]
    )
    current = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                percent_complete=50.0,
                actual_start=dt.datetime(2025, 1, 6, 8, 0),
            )
        ]
    )
    findings = [
        f for f in detect_manipulation(current, prior) if f.metric_id == "MANIP_ACTUAL_ERASED"
    ]
    assert len(findings) == 1
    assert findings[0].severity is Severity.HIGH
    assert findings[0].citations[0].unique_id == 1


# ── audit 2026-07-29 (CC-02): an ABSENT optional figure is not a movement ──────────────────
# ``cost`` / ``actual_cost`` / ``work_minutes`` / ``actual_work_minutes`` are ``| None`` where None
# means "the source did not provide it" (model/task.py), never 0. Reading an absent value as 0
# manufactured a direction, so an export that merely dropped its cost column produced HIGH
# "recorded actual cost/work reduced" findings — an accusation of concealment, indistinguishable
# from a real rollback. These pin BOTH halves: the false positive is gone AND the true one remains.


def _costed(uid: int, **kw: object) -> Task:
    return Task(unique_id=uid, name=f"T{uid}", duration_minutes=10 * DAY, **kw)


def test_dropped_cost_and_work_columns_are_not_reported_as_manipulation() -> None:
    """The prior export recorded cost/work; the current one omits those columns entirely.

    Nothing was rolled back — the fields are simply absent — so nothing may be alleged.
    """
    prior = _s(
        [_costed(1, cost=12000.0, actual_cost=5000.0, work_minutes=4800, actual_work_minutes=2400)]
    )
    current = _s([_costed(1)])  # same activity, no cost/work figures carried

    findings = detect_manipulation(current, prior)

    assert [f.metric_id for f in findings] == []


def test_a_real_cost_and_work_rollback_is_still_reported() -> None:
    """The control for the test above: when BOTH versions carry the figure and it shrank, the
    HIGH findings must still fire — the fix must not blind the detector."""
    prior = _s(
        [_costed(1, cost=12000.0, actual_cost=5000.0, work_minutes=4800, actual_work_minutes=2400)]
    )
    current = _s(
        [_costed(1, cost=9000.0, actual_cost=3000.0, work_minutes=2400, actual_work_minutes=1200)]
    )

    by_id = {f.metric_id: f for f in detect_manipulation(current, prior)}

    assert by_id["MANIP_ACTUAL_COST_ERASED"].severity is Severity.HIGH
    assert by_id["MANIP_ACTUAL_WORK_ERASED"].severity is Severity.HIGH
    assert "0 increased, 1 decreased" in by_id["MANIP_COST_CHANGE"].detail
    assert "0 increased, 1 decreased" in by_id["MANIP_WORK_CHANGE"].detail


def test_newly_recorded_cost_is_not_reported_as_an_increase() -> None:
    """The mirror case: absent → present is a figure becoming available, not a cost movement."""
    prior = _s([_costed(1)])
    current = _s([_costed(1, cost=12000.0, actual_cost=5000.0)])

    assert [f.metric_id for f in detect_manipulation(current, prior)] == []


def test_baseline_change_detail_states_magnitude_and_handles_set_and_erased() -> None:
    """Audit F4 (ADR-0369): the DECM-29I401a detail now names each movement — old → new dates
    with a signed calendar-day delta; a newly-SET baseline and an ERASED one are stated as
    such (never a fabricated delta against a date that does not exist)."""
    prior = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                baseline_finish=dt.datetime(2025, 2, 1, 17, 0),
            ),
            Task(unique_id=2, name="B", duration_minutes=DAY),
            Task(
                unique_id=3,
                name="C",
                duration_minutes=DAY,
                baseline_start=dt.datetime(2025, 1, 6, 8, 0),
            ),
        ]
    )
    current = _s(
        [
            Task(
                unique_id=1,
                name="A",
                duration_minutes=DAY,
                baseline_finish=dt.datetime(2025, 3, 3, 17, 0),
            ),
            Task(
                unique_id=2,
                name="B",
                duration_minutes=DAY,
                baseline_finish=dt.datetime(2025, 5, 1, 17, 0),
            ),
            Task(unique_id=3, name="C", duration_minutes=DAY),
        ]
    )
    f = next(
        f for f in detect_manipulation(current, prior) if f.metric_id == "MANIP_BASELINE_CHANGE"
    )
    # moved: 2025-02-01 → 2025-03-03 is exactly +30 calendar days (derived: 27 Feb days + 3)
    assert "UID 1 baseline finish 2025-02-01 → 2025-03-03 (+30 calendar days)" in f.detail
    assert "UID 2 baseline finish set to 2025-05-01 (was unset)" in f.detail
    assert "UID 3 baseline start erased (was 2025-01-06)" in f.detail


# ── ADR-0591 (S6): an activity that gained children was not deleted ───────────────────────


def _dig_pour_roof(*children: int, linked: bool = True) -> Schedule:
    """Dig (UID 1, 5 d) → Pour (UID 2, 10 d) → Roof (UID 3, 5 d), all critical. With ``children``
    Pour is a summary over activities of that many days each, in a row."""
    pour = Task(unique_id=2, name="Pour", duration_minutes=10 * DAY, wbs="2")
    tasks = [
        Task(unique_id=1, name="Dig", duration_minutes=5 * DAY, wbs="1"),
        pour.model_copy(update={"is_summary": bool(children)}),
        Task(unique_id=3, name="Roof", duration_minutes=5 * DAY, wbs="3"),
    ]
    below = [
        Task(unique_id=20 + i, name=f"Pour {i}", duration_minutes=days * DAY, wbs=f"2.{i + 1}")
        for i, days in enumerate(children)
    ]
    links = [Relationship(predecessor_id=1, successor_id=2)]
    if linked:
        links.append(Relationship(predecessor_id=2, successor_id=3))
    links += [
        Relationship(predecessor_id=a.unique_id, successor_id=b.unique_id)
        for a, b in pairwise(below)
    ]
    return _s([*tasks, *below], links)


@pytest.mark.parametrize(
    ("children", "severity", "says"),
    [
        ((4, 6), Severity.LOW, "took 10 wd → its 2 child activities hold 10 wd"),
        ((4, 9), Severity.LOW, "hold 13 wd"),
        # the trap: a critical ten-day activity whose work is one day now
        ((1,), Severity.HIGH, "took 10 wd → its 1 child activity holds 1 wd"),
    ],
)
def test_an_activity_turned_into_a_summary_is_not_a_deletion(
    children: tuple[int, ...], severity: Severity, says: str
) -> None:
    prior, current = _dig_pour_roof(), _dig_pour_roof(*children)
    found = {f.metric_id: f for f in detect_manipulation(current, prior)}
    assert "MANIP_DELETED_TASK" not in found and "MANIP_DELETED_LOGIC" not in found
    finding = found["MANIP_BROKEN_DOWN"]
    assert finding.severity is severity
    assert says in finding.detail
    assert ("prior critical path (UIDs [2])" in finding.detail) is (severity is Severity.HIGH)
    assert [c.unique_id for c in finding.citations] == [2]


def test_a_shorter_breakdown_off_the_critical_path_is_medium() -> None:
    rival = Task(unique_id=9, name="Long", duration_minutes=90 * DAY, wbs="9")
    prior, current = (
        s.model_copy(update={"tasks": (*s.tasks, rival)})
        for s in (_dig_pour_roof(), _dig_pour_roof(1))
    )
    found = {f.metric_id: f for f in detect_manipulation(current, prior)}
    assert found["MANIP_BROKEN_DOWN"].severity is Severity.MEDIUM


def test_a_deleted_activity_and_a_deleted_link_beside_a_breakdown_are_still_told() -> None:
    prior = _dig_pour_roof()
    cut = _dig_pour_roof(10, linked=False)  # Pour broken down AND its link to Roof gone
    current = cut.model_copy(update={"tasks": tuple(t for t in cut.tasks if t.unique_id != 1)})
    found = {f.metric_id: f for f in detect_manipulation(current, prior)}
    assert found["MANIP_DELETED_TASK"].severity is Severity.HIGH
    assert [c.unique_id for c in found["MANIP_DELETED_TASK"].citations] == [1]
    assert "FS 2→3" in found["MANIP_DELETED_LOGIC"].detail


def test_a_summary_turned_back_into_an_activity_added_nothing_but_lost_its_children() -> None:
    diff = diff_versions(_dig_pour_roof(4, 6), _dig_pour_roof())
    assert diff.added_tasks == () and diff.added_links == () and diff.became_summary == ()
    assert diff.deleted_tasks == (20, 21) and diff.became_activity == (2,)
    ahead = diff_versions(_dig_pour_roof(), _dig_pour_roof(4, 6))
    assert ahead.became_summary == (2,) and ahead.became_activity == ()


def _with(schedule: Schedule, **by_uid: dict[str, Any]) -> Schedule:
    """``schedule`` with fields of single rows changed: ``_with(s, u20={"is_active": False})``."""
    return schedule.model_copy(
        update={
            "tasks": tuple(
                t.model_copy(update=by_uid.get(f"u{t.unique_id}", {})) for t in schedule.tasks
            )
        }
    )


def _broken_down(prior: Schedule, current: Schedule) -> Finding:
    found = {f.metric_id: f for f in detect_manipulation(current, prior)}
    return found["MANIP_BROKEN_DOWN"]


_DONE = {"percent_complete": 100.0, "actual_start": MON, "actual_finish": MON}


def _outlined(schedule: Schedule, wbs: str | None) -> Schedule:
    """As MS Project writes it: outline numbers, and a WBS column that says nothing or its own."""
    return schedule.model_copy(
        update={
            "tasks": tuple(
                t.model_copy(
                    update={"outline_number": t.wbs, "wbs": wbs and f"{wbs}-{t.unique_id}"}
                )
                for t in schedule.tasks
            )
        }
    )


@pytest.mark.parametrize("wbs", [None, "CIV"])
def test_the_outline_says_who_is_under_a_summary_not_the_wbs_column(wbs: str | None) -> None:
    """A real summary with 21 children read "its 0 child activities take 0 wd", HIGH."""
    prior = _outlined(_dig_pour_roof(), wbs)
    same = _broken_down(prior, _outlined(_dig_pour_roof(4, 6), wbs))
    assert same.severity is Severity.LOW and "its 2 child activities hold 10 wd" in same.detail
    less = _broken_down(prior, _outlined(_dig_pour_roof(4, 1), wbs))
    assert less.severity is Severity.HIGH and "its 2 child activities hold 5 wd" in less.detail


def test_everything_is_under_the_row_of_the_whole_project() -> None:
    from schedule_forensics.engine.manipulation import _leaves_below

    current = _outlined(_dig_pour_roof(4, 6), None)
    whole = Task(unique_id=0, name="All", duration_minutes=0, is_summary=True, outline_number="0")
    current = current.model_copy(update={"tasks": (whole, *current.tasks)})
    below = _leaves_below(current, (0, 2))
    assert [t.unique_id for t in below[0]] == [1, 3, 20, 21]
    assert [t.unique_id for t in below[2]] == [20, 21]


def test_children_the_file_does_not_tell_are_not_called_zero_days() -> None:
    current = _with(_dig_pour_roof(4, 1), u2={"wbs": None})
    finding = _broken_down(_dig_pour_roof(), current)
    assert finding.severity is Severity.LOW
    assert "the file does not tell which activities are under it" in finding.detail
    assert "less working time" not in finding.detail


@pytest.mark.parametrize(
    ("before", "after", "severity"),
    [
        ({"u2": _DONE}, {"u20": _DONE, "u21": _DONE}, Severity.LOW),  # it was finished
        ({}, {"u20": _DONE, "u21": _DONE}, Severity.LOW),  # it finished early in between
        ({}, {"u20": _DONE}, Severity.MEDIUM),  # one child is what it took, the other a plan
        ({"u2": {"is_active": False}}, {}, Severity.MEDIUM),
        ({}, {}, Severity.HIGH),
    ],
)
def test_time_that_was_worked_is_not_time_taken_out(
    before: dict[str, Any], after: dict[str, Any], severity: Severity
) -> None:
    prior, current = _with(_dig_pour_roof(), **before), _with(_dig_pour_roof(4, 3), **after)
    if before.get("u2") == {"is_active": False}:
        severity = Severity.LOW  # an inactive activity held no planned time
    assert _broken_down(prior, current).severity is severity


def test_a_gap_between_the_children_hides_no_cut() -> None:
    """Four and one days with a week between them span ten days and hold five."""
    current = _dig_pour_roof(4, 1)
    links = tuple(
        r.model_copy(update={"lag_minutes": 5 * DAY}) if r.successor_id == 21 else r
        for r in current.relationships
    )
    current = current.model_copy(update={"relationships": links})
    finding = _broken_down(_dig_pour_roof(), current)
    assert finding.severity is Severity.HIGH and "hold 5 wd" in finding.detail


def test_children_side_by_side_are_told_as_that_and_not_as_less_work() -> None:
    current = _dig_pour_roof(6, 6)
    side_by_side = current.model_copy(
        update={"relationships": tuple(r for r in current.relationships if r.successor_id != 21)}
    )
    finding = _broken_down(_dig_pour_roof(), side_by_side)
    assert finding.severity is Severity.MEDIUM
    assert "hold 12 wd, side by side in 6 wd" in finding.detail
    assert "less working time" not in finding.detail
    in_a_row = _broken_down(_dig_pour_roof(), current)
    assert in_a_row.severity is Severity.LOW and "side by side" not in in_a_row.detail


def test_work_that_a_child_brought_along_is_not_the_parents() -> None:
    """Roof (5 days) is moved under Pour (10 days), whose own ten days are gone with it. "Its 1
    child activity holds 5 wd" hid that, and would have called 10 days of Roof enough."""
    for days, own in ((5, 5), (30, 30)):
        prior = _with(_dig_pour_roof(), u3={"duration_minutes": days * DAY})
        current = _with(prior, u2={"is_summary": True}, u3={"wbs": "2.1"})
        finding = _broken_down(prior, current)
        assert finding.severity is Severity.HIGH
        assert f"holds {days} wd, {own} of them their own before" in finding.detail
        assert "less working time" in finding.detail
    # the twin: Roof grew by the ten days of Pour
    grown = _with(current, u3={"wbs": "2.1", "duration_minutes": 40 * DAY})
    assert _broken_down(prior, grown).severity is Severity.LOW


def test_a_heading_typed_before_its_tasks_was_no_work() -> None:
    """A one-day row "Phase 1" without a link or a crew; then the activities are put under it."""
    base = _dig_pour_roof()
    heading = Task(unique_id=9, name="Phase 1", duration_minutes=DAY, wbs="9")
    prior = base.model_copy(update={"tasks": (heading, *base.tasks)})
    under = {f"u{n}": {"wbs": f"9.{n}"} for n in (1, 2, 3)}
    current = _with(prior, u9={"is_summary": True}, **under)
    finding = _broken_down(prior, current)
    assert finding.severity is Severity.LOW and "less working time" not in finding.detail
    # the same row with a crew on it was work
    crew = {"resource_assignments": (Assignment(resource_id=1, work_minutes=DAY),)}
    booked = _broken_down(_with(prior, u9=crew), current)
    assert booked.severity is Severity.MEDIUM


@pytest.mark.parametrize(
    "work",
    [
        {"duration_minutes": 5 * DAY},
        {"duration_minutes": DAY + 1},
        {"actual_start": MON},
        {"percent_complete": 40.0},
        {"budgeted_cost": 50_000.0},
    ],
    ids=["five days", "more than a day", "started", "progress", "budget"],
)
def test_a_row_that_holds_work_is_no_heading_though_nothing_is_linked_to_it(
    work: dict[str, Any],
) -> None:
    """Only the untouched day of a row that was just typed is no work. Five days without a link
    or a crew, cut to half a day under children, read LOW and "less working time" was not said."""
    base = _dig_pour_roof()

    def typed(**fields: Any) -> Schedule:
        row = Task(
            **{"unique_id": 9, "name": "Survey", "duration_minutes": DAY, "wbs": "9"} | fields
        )
        return base.model_copy(update={"tasks": (row, *base.tasks)})

    child = Task(unique_id=10, name="Survey north", duration_minutes=DAY // 4, wbs="9.1")
    now = _with(typed(), u9={"is_summary": True})
    now = now.model_copy(update={"tasks": (*now.tasks, child)})
    finding = _broken_down(typed(**work), now)
    assert finding.severity is Severity.MEDIUM and "less working time" in finding.detail
    # its twin: the row as it was typed
    assert _broken_down(typed(), now).severity is Severity.LOW


def test_a_child_that_grew_carries_the_growth_and_one_cut_short_carries_nothing_more() -> None:
    """Roof had 5 days. Under Pour it has 2: it brought two of its own and none of Pour's ten."""
    prior = _dig_pour_roof()
    current = _with(prior, u2={"is_summary": True}, u3={"wbs": "2.1", "duration_minutes": 2 * DAY})
    finding = _broken_down(prior, current)
    assert "holds 2 wd, 2 of them their own before" in finding.detail
    # one that was inactive before held nothing of its own
    idle = _with(prior, u3={"is_active": False, "duration_minutes": 10 * DAY})
    woken = _with(idle, u2={"is_summary": True}, u3={"wbs": "2.1", "is_active": True})
    assert _broken_down(idle, woken).severity is Severity.LOW


@pytest.mark.parametrize(
    ("parts", "severity"),
    [
        ((3.33, 3.33, 3.33), Severity.LOW),  # ten days in thirds, as MS Project shows them
        ((3.3, 3.3, 3.3), Severity.LOW),  # as they are typed
        ((3.0, 3.0, 3.0), Severity.HIGH),
        ((9.9,), Severity.HIGH),
        ((0.2,) * 40, Severity.HIGH),  # two days of ten gone, in forty small parts
        ((0.24,) * 40, Severity.LOW),
    ],
)
def test_a_breakdown_that_only_rounds_takes_no_time_out(
    parts: tuple[float, ...], severity: Severity
) -> None:
    current = _dig_pour_roof(*(1 for _ in parts))
    children = {f"u{20 + n}": {"duration_minutes": round(d * DAY)} for n, d in enumerate(parts)}
    assert _broken_down(_dig_pour_roof(), _with(current, **children)).severity is severity


def test_a_finished_milestone_among_the_children_excuses_nothing() -> None:
    done = _DONE | {"duration_minutes": 0}
    current = _with(_dig_pour_roof(1, 4), u20=done)
    assert _broken_down(_dig_pour_roof(), current).severity is Severity.HIGH


def test_an_inactive_child_holds_no_time_and_is_named() -> None:
    finding = _broken_down(_dig_pour_roof(), _with(_dig_pour_roof(4, 6), u21={"is_active": False}))
    assert finding.severity is Severity.HIGH
    assert "its 2 child activities hold 4 wd (1 inactive)" in finding.detail


def test_an_elapsed_activity_is_compared_by_the_working_time_it_occupies() -> None:
    """14 elapsed days are 42 working days' minutes and ten working days."""
    elapsed = {"duration_minutes": 14 * 1440, "duration_is_elapsed": True}
    prior = _with(_dig_pour_roof(), u2=elapsed)
    same, less = (_broken_down(prior, _dig_pour_roof(4, n)) for n in (6, 5))
    assert "took 10 wd" in same.detail and same.severity is Severity.LOW
    assert "less working time" in less.detail and less.severity is not Severity.LOW


def test_a_child_on_hours_of_its_own_is_not_measured_on_the_projects_axis() -> None:
    """A night crew's day is no time at all on the day shift's axis: only the durations count."""
    nights = Calendar(
        uid=7, name="Nights", working_minutes_per_day=DAY, day_segments=((0, 240), (1200, 1440))
    )
    current = _with(_dig_pour_roof(4, 6), u20={"calendar_uid": 7})
    current = current.model_copy(update={"calendars": (current.calendar, nights)})
    finding = _broken_down(_dig_pour_roof(), current)
    assert finding.severity is Severity.LOW and "side by side" not in finding.detail


# ── ADR-0593 (S8): dates taken off, progress taken back, days hidden in another clock ─────


def _found(prior: Schedule, current: Schedule, metric_id: str) -> Finding | None:
    return next((f for f in detect_manipulation(current, prior) if f.metric_id == metric_id), None)


def _one(days: int = 10, *, elapsed: bool = False, **fields: Any) -> Schedule:
    """One activity of ``days`` from Monday 6 January 2025: ten days end on Friday the 17th."""
    minutes = days * (1440 if elapsed else DAY)
    task = Task(
        unique_id=1, name="A", duration_minutes=minutes, duration_is_elapsed=elapsed, **fields
    )
    return _s([task])


def _hard(kind: ConstraintType, day: int) -> dict[str, Any]:
    return {"constraint_type": kind, "constraint_date": dt.datetime(2025, 1, day, 17, 0)}


_FNLT, _MFO, _SNET = ConstraintType.FNLT, ConstraintType.MFO, ConstraintType.SNET
_SNLT, _MSO = ConstraintType.SNLT, ConstraintType.MSO
_BEGUN = {"percent_complete": 10.0, "actual_start": MON}
_ON_THE_15TH, _ON_THE_31ST = ({"deadline": dt.datetime(2025, 1, d, 17, 0)} for d in (15, 31))


@pytest.mark.parametrize(
    ("was", "now", "severity", "says"),
    [
        # the ten days end on the 17th: a limit on the 15th is missed, one on the 31st is not
        (_ON_THE_15TH, {}, Severity.HIGH, "deadline 2025-01-15 removed, now reached 2025-01-17"),
        (_ON_THE_15TH, _ON_THE_31ST, Severity.HIGH, "deadline 2025-01-15 moved to 2025-01-31"),
        (_ON_THE_31ST, {}, Severity.MEDIUM, "deadline 2025-01-31 removed"),
        (_hard(_FNLT, 15), {}, Severity.HIGH, "FNLT constraint 2025-01-15 removed, now reached"),
        (_hard(_FNLT, 15), _hard(_FNLT, 31), Severity.HIGH, "FNLT constraint 2025-01-15 moved to"),
        (_hard(_FNLT, 31), _hard(_SNET, 6), Severity.MEDIUM, "FNLT constraint 2025-01-31 removed"),
        # "start by the 30th" lets ten days run to 12 February
        (
            _hard(_FNLT, 31),
            _hard(_SNLT, 30),
            Severity.MEDIUM,
            "FNLT constraint 2025-01-31 replaced by SNLT constraint 2025-01-30",
        ),
        (_hard(_SNLT, 7), _hard(_FNLT, 31), Severity.MEDIUM, "SNLT constraint 2025-01-07 replaced"),
        (_hard(_MSO, 7), {}, Severity.MEDIUM, "MSO constraint 2025-01-07 removed"),
    ],
)
def test_a_date_limit_taken_off_or_moved_later_is_told(
    was: dict[str, Any], now: dict[str, Any], severity: Severity, says: str
) -> None:
    finding = _found(_one(**was), _one(**now), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is severity
    assert says in finding.detail
    assert ("would now miss" in finding.detail) is (severity is Severity.HIGH)


@pytest.mark.parametrize(
    ("was", "now"),
    [
        (_ON_THE_15TH, _ON_THE_15TH),
        (_ON_THE_31ST, _ON_THE_15TH),  # tightened
        ({}, _ON_THE_15TH),  # set for the first time
        (_hard(_FNLT, 15), _hard(_MFO, 15)),  # as hard, on the same day
        (_hard(_SNET, 6), {}),  # not a limit on the finish
        (_ON_THE_15TH, {"percent_complete": 100.0}),  # finished: nothing left to be late
        (_ON_THE_15TH, {"is_active": False}),
        # held to the same day by the other kind of limit, the usual advice and the way back
        (_hard(_FNLT, 15), _ON_THE_15TH),
        (_ON_THE_15TH, _hard(_FNLT, 15)),
        (_ON_THE_31ST | _hard(_FNLT, 15), _hard(_FNLT, 15)),
        # ten days that start by Monday the 6th finish by Friday the 17th
        (_hard(_SNLT, 6), _hard(_FNLT, 17)),
        (_hard(_FNLT, 17), _hard(_SNLT, 6)),
        (_hard(_SNLT, 13), _hard(_FNLT, 17)),  # tighter by five days
        (_hard(_SNLT, 6), _BEGUN),  # it did start by the 6th: the limit is spent
        (_ON_THE_15TH, {"deadline": dt.datetime(2025, 1, 15, 23, 59)}),  # the same day
    ],
)
def test_a_date_limit_kept_tightened_or_no_longer_needed_is_not_told(
    was: dict[str, Any], now: dict[str, Any]
) -> None:
    assert _found(_one(**was), _one(**now), "MANIP_DATE_LIMIT_LOOSENED") is None


def test_a_start_is_told_on_the_morning_it_starts() -> None:
    """Five days of work before it: it starts on Monday the 13th. The page said "now reached
    2025-01-10", the Friday on which the work before it ends, and so missed a Friday limit."""
    before = Task(unique_id=9, name="Before", duration_minutes=5 * DAY)
    link = Relationship(predecessor_id=9, successor_id=1)
    prior, current = (
        _s([before, *_one(**fields).tasks], [link]) for fields in (_hard(_SNLT, 10), {})
    )
    finding = _found(prior, current, "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH
    assert "SNLT constraint 2025-01-10 removed, now reached 2025-01-13" in finding.detail


def test_a_limit_on_the_start_missed_by_an_activity_that_has_started_is_still_told() -> None:
    late = {"percent_complete": 10.0, "actual_start": dt.datetime(2025, 1, 8, 8, 0)}
    finding = _found(_one(**_hard(_SNLT, 7)), _one(**late), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and "now reached 2025-01-08" in finding.detail


def test_a_deadline_lost_with_the_activity_that_became_a_summary_is_told() -> None:
    due = {"deadline": dt.datetime(2025, 1, 15, 17, 0)}
    prior = _with(_dig_pour_roof(), u2=due)
    lost = _found(prior, _dig_pour_roof(4, 6), "MANIP_DATE_LIMIT_LOOSENED")
    assert lost is not None and lost.severity is Severity.HIGH
    assert "UID 2 'Pour' deadline 2025-01-15 removed, now reached 2025-01-24" in lost.detail
    for row in ("u2", "u21"):  # kept on the summary, or given to its last child
        kept = _with(_dig_pour_roof(4, 6), **{row: due})
        assert _found(prior, kept, "MANIP_DATE_LIMIT_LOOSENED") is None


def test_a_deadline_taken_off_a_summary_is_told() -> None:
    due = {"deadline": dt.datetime(2025, 1, 15, 17, 0)}
    prior, current = _with(_dig_pour_roof(4, 6), u2=due), _dig_pour_roof(4, 6)
    assert _found(prior, current, "MANIP_DATE_LIMIT_LOOSENED") is not None
    assert _found(prior, prior, "MANIP_DATE_LIMIT_LOOSENED") is None


def test_deadlines_that_all_went_at_once_may_be_a_column_left_out() -> None:
    prior = _with(_dig_pour_roof(), u1=_ON_THE_15TH, u2=_ON_THE_15TH)
    finding = _found(prior, _dig_pour_roof(), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.MEDIUM
    assert "No deadline is left in the file, where the prior version had 2" in finding.detail
    one_kept = _found(prior, _with(prior, u2={"deadline": None}), "MANIP_DATE_LIMIT_LOOSENED")
    assert one_kept is not None and one_kept.severity is Severity.HIGH
    assert "No deadline is left" not in one_kept.detail
    # the only deadline of a file can be a column too: said, and as grave as it is
    only = _found(_one(**_ON_THE_15TH), _one(), "MANIP_DATE_LIMIT_LOOSENED")
    assert only is not None and only.severity is Severity.HIGH
    assert "No deadline is left in the file: an export" in only.detail


def test_a_lost_column_explains_no_lost_constraint() -> None:
    held = _with(_dig_pour_roof(), u1=_ON_THE_31ST, u3=_ON_THE_31ST, u2=_hard(_FNLT, 15))
    finding = _found(held, _dig_pour_roof(), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH
    soft = _found(
        _with(held, u2={"constraint_type": ConstraintType.ASAP, "constraint_date": None}),
        _dig_pour_roof(),
        "MANIP_DATE_LIMIT_LOOSENED",
    )
    assert soft is not None and soft.severity is Severity.MEDIUM


@pytest.mark.parametrize("kind", [_MSO, _SNLT, _MFO, _FNLT])
@pytest.mark.parametrize("due", [9, 10, 13])  # the day before, that day, the next working day
def test_a_milestone_is_reached_on_the_evening_of_the_work_before_it(
    kind: ConstraintType, due: int
) -> None:
    """Five days end on Friday the 10th at 17:00, and the milestone behind them falls then. With
    its must date traded for a deadline on the same day it read HIGH, "now reached 2025-01-13"."""
    before = Task(unique_id=9, name="Before", duration_minutes=5 * DAY)
    link = Relationship(predecessor_id=9, successor_id=1)

    def version(**fields: Any) -> Schedule:
        gate = Task(unique_id=1, name="Gate", duration_minutes=0, is_milestone=True, **fields)
        return _s([before, gate], [link])

    held, traded = version(**_hard(kind, due)), version(deadline=dt.datetime(2025, 1, due, 17, 0))
    assert _found(held, traded, "MANIP_DATE_LIMIT_LOOSENED") is None
    assert _found(traded, held, "MANIP_DATE_LIMIT_LOOSENED") is None
    gone = _found(held, version(), "MANIP_DATE_LIMIT_LOOSENED")
    assert gone is not None
    assert gone.severity is (Severity.HIGH if due == 9 else Severity.MEDIUM)
    assert ("now reached 2025-01-10" in gone.detail) is (due == 9)


def test_only_a_missed_constraint_outweighs_a_lost_column() -> None:
    """Two deadlines gone, one of them missed, and a constraint gone that was kept with room."""
    prior = _with(_dig_pour_roof(), u1=_ON_THE_31ST, u2=_ON_THE_15TH, u3=_hard(_FNLT, 31))
    prior = _with(prior, u3={"constraint_date": dt.datetime(2025, 3, 31, 17, 0)})
    finding = _found(prior, _dig_pour_roof(), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.MEDIUM
    # a constraint alone, in a file whose deadlines were gone or kept before: no word of a column
    only = _found(_one(**_hard(_FNLT, 15)), _one(), "MANIP_DATE_LIMIT_LOOSENED")
    assert only is not None and "No deadline is left" not in only.detail


def test_a_lateness_that_shrank_with_the_date_is_not_still_showing() -> None:
    """Pour is late by seven days against the 15th; with the milestone's date on the 22nd it is
    late by two. Its float is negative still, and five days of it went out of sight."""
    gate = Task(unique_id=4, name="Poured", duration_minutes=0, is_milestone=True, wbs="4")
    base = _dig_pour_roof()
    base = base.model_copy(
        update={
            "tasks": (*base.tasks, gate),
            "relationships": (
                *base.relationships,
                Relationship(predecessor_id=2, successor_id=4),
            ),
        }
    )
    prior = _with(base, u2=_ON_THE_15TH)
    softer = _with(base, u4={"deadline": dt.datetime(2025, 1, 22, 17, 0)})
    assert compute_cpm(softer).timings[2].total_float < 0
    finding = _found(prior, softer, "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH


def test_a_date_that_moved_down_the_path_still_shows_the_activity_late() -> None:
    """Pour ends on the 24th against a deadline of the 15th; the deadline goes to the milestone
    behind it. Pour's float is as negative as it was: nothing went out of sight."""
    done = Task(unique_id=4, name="Poured", duration_minutes=0, is_milestone=True, wbs="4")
    base = _dig_pour_roof()
    base = base.model_copy(
        update={
            "tasks": (*base.tasks, done),
            "relationships": (
                *base.relationships,
                Relationship(predecessor_id=2, successor_id=4),
            ),
        }
    )
    prior, moved = _with(base, u2=_ON_THE_15TH), _with(base, u4=_ON_THE_15TH)
    before, after = (compute_cpm(s).timings[2].total_float for s in (prior, moved))
    assert before == after < 0
    assert _found(prior, moved, "MANIP_DATE_LIMIT_LOOSENED") is None
    # the twin: on the milestone, and two weeks later
    later = _with(base, u4=_ON_THE_31ST)
    finding = _found(prior, later, "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH


def test_a_summarys_date_is_kept_only_by_the_child_that_ends_it() -> None:
    due, early = _ON_THE_15TH, {"deadline": dt.datetime(2025, 1, 10, 17, 0)}
    prior = _with(_dig_pour_roof(4, 6), u2=due, u20=early)
    current = _with(prior, u2={"deadline": None})
    finding = _found(prior, current, "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH
    assert "UID 2 'Pour' deadline 2025-01-15 removed, now reached 2025-01-24" in finding.detail
    assert _found(prior, _with(current, u21=due), "MANIP_DATE_LIMIT_LOOSENED") is None


@pytest.mark.parametrize("how", ["calendar", "elapsed"])
def test_a_finish_on_a_sunday_is_after_the_friday(how: str) -> None:
    """Fourteen days without a weekend end on Sunday the 19th. On the project's calendar that is
    Friday at 17:00, and the deadline of that Friday read as kept."""
    daily = Calendar(uid=5, name="7 days", work_weekdays=(0, 1, 2, 3, 4, 5, 6))
    minutes, own = (
        (14 * DAY, {"calendar_uid": 5})
        if how == "calendar"
        else (
            13 * 1440 + 540,
            {"duration_is_elapsed": True},
        )
    )

    def version(**fields: Any) -> Schedule:
        task = Task(unique_id=1, name="A", duration_minutes=minutes, **own, **fields)
        return _s([task], calendars=(daily,))

    friday = {"deadline": dt.datetime(2025, 1, 17, 17, 0)}
    finding = _found(version(**friday), version(), "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and finding.severity is Severity.HIGH
    assert "now reached 2025-01-19" in finding.detail


def test_a_primavera_file_has_no_deadlines_to_lose() -> None:
    prior, current = _one(**_ON_THE_15TH, **_hard(_FNLT, 10)), _one()
    as_xer = current.model_copy(update={"source_file": "update.XER"})
    finding = _found(prior, as_xer, "MANIP_DATE_LIMIT_LOOSENED")
    assert finding is not None and "deadline 2025" not in finding.detail  # the constraint is read
    assert _found(_one(**_ON_THE_15TH), as_xer, "MANIP_DATE_LIMIT_LOOSENED") is None


@pytest.mark.parametrize(
    ("was", "now", "told"),
    [
        ((0, 100.0, False), (0, 0.0, False), True),  # a milestone reopened
        ((0, 100.0, False), (10, 50.0, False), False),  # turned into work, five days of it done
        ((0, 100.0, False), (10, 0.0, False), True),  # turned into work, none of it done
        ((3, 67.0, False), (6, 33.0, True), False),  # two days done, then two elapsed days
        ((3, 67.0, False), (6, 10.0, True), True),
        ((10, 50.0, True), (7, 48.0, False), False),  # ten elapsed days hold seven working days
        ((10, 50.0, True), (7, 20.0, False), True),
        ((6, 50.0, True), (6, 10.0, True), True),
    ],
)
def test_milestones_and_other_clocks_are_compared_by_what_was_performed(
    was: tuple[int, float, bool], now: tuple[int, float, bool], told: bool
) -> None:
    prior, current = (_one(d, elapsed=e, percent_complete=p) for d, p, e in (was, now))
    assert (_found(prior, current, "MANIP_PROGRESS_ROLLED_BACK") is not None) is told


@pytest.mark.parametrize(
    ("was", "now", "told"),
    [
        ((10, 90.0), (10, 10.0), True),
        ((10, 50.0), (10, 48.0), True),  # two points
        ((10, 50.0), (10, 49.0), False),  # one point is rounding
        ((10, 100.0), (10, 0.0), True),
        ((10, 50.0), (6, 40.0), True),  # 5 days performed, then 2.4
        ((80, 94.0), (81, 93.0), False),  # a new estimate: 75.2 days performed, then 75.3
        ((10, 50.0), (20, 25.0), False),  # twice the work, the same five days done
        ((10, 50.0), (10, 49.5), False),  # rounding
        ((10, 10.0), (10, 90.0), False),
    ],
)
def test_performed_work_that_shrinks_is_told_and_a_new_estimate_is_not(
    was: tuple[int, float], now: tuple[int, float], told: bool
) -> None:
    (d0, p0), (d1, p1) = was, now
    finding = _found(
        _one(d0, percent_complete=p0), _one(d1, percent_complete=p1), "MANIP_PROGRESS_ROLLED_BACK"
    )
    assert (finding is not None) is told
    if finding is not None:
        assert finding.severity is Severity.HIGH
        assert f"was {p0:g}% → now {p1:g}%" in finding.detail


@pytest.mark.parametrize(
    ("was", "now", "says"),
    [
        # the same 1,440 minutes, two working days less
        ((3, False), (1, True), "was 3 wd → now 1 elapsed day (2 wd removed"),
        ((5, True), (3, True), "was 5 elapsed days → now 3 elapsed days (2 elapsed days removed"),
        ((10, False), (5, False), "was 10 wd → now 5 wd (5 wd removed"),
        ((5, True), (5, False), None),  # a third of the minutes, the same five days
        ((1, True), (3, False), None),  # longer
        ((3, True), (5, True), None),
    ],
)
def test_a_shorter_duration_is_told_on_either_clock(
    was: tuple[int, bool], now: tuple[int, bool], says: str | None
) -> None:
    finding = _found(
        _one(was[0], elapsed=was[1]), _one(now[0], elapsed=now[1]), "MANIP_SHORTENED_DURATION"
    )
    assert (finding.detail if finding else None) is None if says is None else says in str(finding)


# ── ADR-0592 (S7): the calendar finding measures working time, not settings ───────────────

_SATURDAYS: dict[str, Any] = {"work_weekdays": (0, 1, 2, 3, 4, 5)}
_FOUR_TENS: dict[str, Any] = {"working_minutes_per_day": 600, "work_weekdays": (0, 1, 2, 3)}
_JAN_20, _JAN_21 = dt.date(2025, 1, 20), dt.date(2025, 1, 21)  # a Monday and a Tuesday


def _calendar_finding(
    was: Calendar, now: Calendar, days: int = 30, status: dt.datetime | None = None
) -> Finding | None:
    def version(calendar: Calendar) -> Schedule:
        return Schedule(
            name="v",
            project_start=dt.datetime(2025, 1, 6, 8, 0),
            calendar=calendar,
            status_date=status,
            tasks=(Task(unique_id=1, name="A", duration_minutes=days * 480),),
        )

    found = detect_manipulation(version(now), version(was))
    return next((f for f in found if f.metric_id == "MANIP_CALENDAR_LOOSENED"), None)


@pytest.mark.parametrize(
    ("was", "now"),
    [
        pytest.param(
            {}, {"working_minutes_per_day": 600, "work_weekdays": (0, 1, 2, 3)}, id="4x10"
        ),
        pytest.param(
            {"working_minutes_per_day": 600},
            {"work_weekdays": (0, 1, 2, 3, 4, 5)},
            id="5x10-to-6x8",
        ),
        pytest.param({"holidays": (_JAN_20,)}, {"holidays": (_JAN_21,)}, id="holiday-moved"),
        pytest.param({"holidays": (dt.date(2025, 1, 25),)}, {}, id="saturday-holiday-dropped"),
        pytest.param(_SATURDAYS, {}, id="tightened"),
    ],
)
def test_a_calendar_with_no_more_working_time_did_not_gain_any(
    was: dict[str, Any], now: dict[str, Any]
) -> None:
    assert _calendar_finding(Calendar(**was), Calendar(**now)) is None


@pytest.mark.parametrize(
    ("was", "now", "says"),
    [
        pytest.param({}, _SATURDAYS, "week grew 5→6", id="saturdays"),
        pytest.param({}, {"working_minutes_per_day": 600}, "lengthened 480→600", id="5x10"),
        pytest.param({"holidays": (_JAN_20,)}, {}, "1 holiday(s) removed", id="holiday-dropped"),
        pytest.param({}, {"working_days": (dt.date(2025, 1, 11),)}, "1 extra worked-day", id="one"),
        pytest.param(
            {},
            {"working_minutes_per_day": 660, "work_weekdays": (0, 1, 2, 3)},
            "cut 5→4",
            id="4x11",
        ),
        # moved past the finish of the work it stood in the way of: gone, as far as it goes
        pytest.param(
            {"holidays": (_JAN_20,)}, {"holidays": (dt.date(2025, 12, 1),)}, "removed", id="out"
        ),
    ],
)
def test_a_calendar_with_more_working_time_is_flagged_with_the_hours(
    was: dict[str, Any], now: dict[str, Any], says: str
) -> None:
    finding = _calendar_finding(Calendar(**was), Calendar(**now))
    assert finding is not None
    assert says in finding.detail
    assert "more working hours in the weeks from 2025-01-06 to" in finding.detail


def test_a_project_shorter_than_the_added_weekday_is_still_told() -> None:
    """Four working days contain no Saturday; the week did grow."""
    base = Schedule(
        name="v",
        project_start=dt.datetime(2025, 1, 6, 8, 0),
        tasks=(Task(unique_id=1, name="A", duration_minutes=4 * 480),),
    )
    six = base.model_copy(update={"calendar": Calendar(**_SATURDAYS)})
    found = detect_manipulation(six, base)
    assert "MANIP_CALENDAR_LOOSENED" in {f.metric_id for f in found}


@pytest.mark.parametrize("days", range(1, 26))
def test_the_day_on_which_the_project_ends_does_not_decide(days: int) -> None:
    """Four tens for five eights fired on 20 of these 25 finish days, for the part of the last
    week that the project still uses. The twin with one hour more fires on all of them."""
    assert _calendar_finding(Calendar(), Calendar(**_FOUR_TENS), days) is None
    eleven = Calendar(**(_FOUR_TENS | {"working_minutes_per_day": 660}))
    assert _calendar_finding(Calendar(), eleven, days) is not None


def test_a_sixth_day_offset_by_a_shutdown_is_not_more_working_time() -> None:
    """It read "increased ... more than offsetting: 19 holiday(s) added" about hours lost."""
    shutdown = tuple(dt.date(2025, 1, 13) + dt.timedelta(days=n) for n in range(19))
    longer = Calendar(**_SATURDAYS, holidays=shutdown)
    assert _calendar_finding(Calendar(), longer) is None
    short = _calendar_finding(Calendar(), Calendar(**_SATURDAYS, holidays=shutdown[:1]))
    assert short is not None and "more than offsetting: 1 holiday(s) added" in short.detail


def test_only_the_time_still_to_come_can_absorb_a_slip() -> None:
    """A past holiday cleared out at an update is housekeeping; one ahead is time gained."""
    ahead = dt.date(2025, 2, 3)
    was, status = Calendar(holidays=(_JAN_20, ahead)), dt.datetime(2025, 1, 29, 17, 0)
    assert _calendar_finding(was, Calendar(holidays=(ahead,)), status=status) is None
    found = _calendar_finding(was, Calendar(holidays=(_JAN_20,)), status=status)
    assert found is not None
    assert "8.0 more working hours in the weeks from 2025-01-27" in found.detail


def test_a_finish_before_the_project_start_does_not_end_the_page() -> None:
    """Its only activity must finish before the project starts: the solver's finish is negative,
    and the finding raised, so the page and Ask-the-AI had no findings at all."""
    must = Task(
        unique_id=1,
        name="A",
        duration_minutes=480,
        constraint_type=ConstraintType.MFO,
        constraint_date=dt.datetime(2024, 12, 20, 17, 0),
    )
    was = _s([must])
    now = was.model_copy(update={"calendar": Calendar(**_SATURDAYS)})
    assert detect_manipulation(was, was) == ()
    assert "MANIP_CALENDAR_LOOSENED" in {f.metric_id for f in detect_manipulation(now, was)}


def test_work_left_behind_the_data_date_is_still_to_come_and_finished_work_is_not() -> None:
    """Five days of January, statused in June and not done: a longer week helps them. Done, it
    helps nobody."""
    june = dt.datetime(2025, 6, 2, 8, 0)
    longer = Calendar(**_SATURDAYS)
    found = _calendar_finding(Calendar(), longer, 5, june)
    assert (
        found is not None and "8.0 more working hours in the weeks from 2025-06-02" in found.detail
    )
    done = Task(unique_id=1, name="A", duration_minutes=480, percent_complete=100.0)
    was = _s([done]).model_copy(update={"status_date": june})
    assert detect_manipulation(was.model_copy(update={"calendar": longer}), was) == ()


def test_an_extra_worked_date_counts_only_in_the_time_still_to_come() -> None:
    status = dt.datetime(2025, 1, 22, 8, 0)  # a Wednesday; thirty days of work end in February
    for day, told in ((dt.date(2025, 1, 18), False), (dt.date(2025, 1, 25), True)):
        found = _calendar_finding(Calendar(), Calendar(working_days=(day,)), status=status)
        assert (found is not None) is told


@pytest.mark.parametrize(
    ("moved_to", "told"),
    [
        (dt.date(2025, 1, 24), False),  # to the Friday of its week
        (dt.date(2025, 1, 27), False),  # by a week
        (dt.date(2025, 2, 10), False),  # by three
        (dt.date(2025, 2, 17), True),  # by four: a month with a day more in it
        (dt.date(2025, 5, 12), True),
    ],
)
def test_a_holiday_moved_far_behind_a_milestone_is_told(moved_to: dt.date, told: bool) -> None:
    found = _calendar_finding(Calendar(holidays=(_JAN_20,)), Calendar(holidays=(moved_to,)), 100)
    assert (found is not None) is told
    if found is not None:
        back = moved_to - dt.timedelta(days=moved_to.weekday() + 1)
        assert f"8.0 more working hours in the weeks from 2025-01-06 to {back}" in found.detail
        assert "taken back later" in found.detail


@pytest.mark.parametrize(
    ("holiday", "told"),
    [
        (dt.date(2025, 1, 20), False),  # the Monday of the data date's week, five days gone
        (dt.date(2025, 1, 24), True),  # the data date itself
        (dt.date(2025, 1, 27), True),
        (dt.date(2025, 2, 18), True),  # the day on which the 32 days of work end
        (dt.date(2025, 2, 19), False),  # the day after, in the same week
    ],
)
def test_a_holiday_counts_between_the_data_date_and_the_finish_to_the_day(
    holiday: dt.date, told: bool
) -> None:
    status = dt.datetime(2025, 1, 24, 8, 0)
    found = _calendar_finding(Calendar(holidays=(holiday,)), Calendar(), 32, status)
    assert (found is not None) is told


def test_a_project_start_moved_later_leaves_nothing_to_gain_before_it() -> None:
    was = Schedule(
        name="v",
        project_start=dt.datetime(2025, 1, 6, 8, 0),
        calendar=Calendar(holidays=(_JAN_20,)),
        tasks=(Task(unique_id=1, name="A", duration_minutes=30 * 480),),
    )
    now = was.model_copy(
        update={"calendar": Calendar(), "project_start": dt.datetime(2025, 3, 3, 8, 0)}
    )
    assert "MANIP_CALENDAR_LOOSENED" not in {f.metric_id for f in detect_manipulation(now, was)}


def test_hours_taken_back_later_are_those_that_stand_on_the_day_named() -> None:
    """Five holidays gone in January, four put back in the week of 10 February and two in May: one
    day more until May, and not the five of the first weeks."""
    january = tuple(dt.date(2025, 1, 13) + dt.timedelta(days=n) for n in range(5))
    back = tuple(dt.date(2025, 2, 10) + dt.timedelta(days=n) for n in range(4))
    may = (dt.date(2025, 5, 12), dt.date(2025, 5, 13))
    found = _calendar_finding(Calendar(holidays=january), Calendar(holidays=back + may), 120)
    assert found is not None
    told = found.detail.split("; ")[-1]
    # January 13 to February 9 is four weeks with 40 hours more
    assert "40.0 more working hours in the weeks from 2025-01-06 to 2025-02-09" in told


def test_a_balance_that_grew_is_told_as_it_stands_and_not_at_its_lowest() -> None:
    """One holiday gone in the first week and one in the fifth, both put back in the sixth."""
    gone = (dt.date(2025, 1, 8), dt.date(2025, 2, 5))
    back = (dt.date(2025, 2, 11), dt.date(2025, 2, 12))
    found = _calendar_finding(Calendar(holidays=gone), Calendar(holidays=back), 60)
    assert found is not None
    assert "16.0 more working hours in the weeks from 2025-01-06 to 2025-02-09" in found.detail


# ── ADR-0595 (S9): a calendar, a leveling delay, a budget, a link on a summary ───────────

_TWENTY_FOUR = Calendar(
    uid=9, name="24 h", working_minutes_per_day=1440, work_weekdays=(0, 1, 2, 3, 4, 5, 6)
)
_SHORT_WEEK = Calendar(uid=8, name="Mon-Thu", work_weekdays=(0, 1, 2, 3))
_FOUR_TENS_OWN = Calendar(uid=7, name="4x10", **_FOUR_TENS)


def _on(calendar_uid: int | None, *calendars: Calendar, **fields: Any) -> Schedule:
    task = Task(
        **{"unique_id": 1, "name": "A", "duration_minutes": 30 * DAY, "calendar_uid": calendar_uid}
        | fields
    )
    return _s([task], calendars=calendars or (_TWENTY_FOUR, _SHORT_WEEK))


@pytest.mark.parametrize(
    ("was", "now", "told"),
    [
        (_on(None), _on(9), True),
        (_on(8), _on(None), True),  # back from a four-day week to the project's five
        (_on(8), _on(8, _SHORT_WEEK.model_copy(update={"work_weekdays": (0, 1, 2, 3, 4)})), True),
        (_on(9), _on(None), False),
        (_on(None), _on(8), False),
        (_on(9), _on(9), False),
        (_on(None), _on(9, percent_complete=100.0), False),
        # no working time is used, or nobody works
        (_on(None, duration_is_elapsed=True), _on(9, duration_is_elapsed=True), False),
        (_on(None, duration_minutes=0), _on(9, duration_minutes=0), False),
        (_on(None, is_active=False), _on(9, is_active=False), False),
        # four tens for five eights; a calendar that one of the files does not hold
        (_on(None), _on(7, _FOUR_TENS_OWN), False),
        (_on(5), _on(9), False),
        (_on(8), _on(5), False),
    ],
)
def test_an_activity_put_on_a_calendar_with_more_working_time_is_told(
    was: Schedule, now: Schedule, told: bool
) -> None:
    finding = _found(was, now, "MANIP_TASK_CALENDAR_LOOSENED")
    assert (finding is not None) is told
    if finding is not None:
        assert [c.unique_id for c in finding.citations] == [1]
        assert "(8 h x " in finding.detail
        assert "more working hours in the weeks it is scheduled in" in finding.detail
    # it is that activity's finding: the project's calendar did not change
    assert _found(was, now, "MANIP_CALENDAR_LOOSENED") is None


def test_an_activity_that_names_the_project_calendar_is_on_the_project_calendar() -> None:
    """Most files name it on every activity. One holiday taken out of it made 880 accusations."""

    def version(*holidays: dt.date) -> Schedule:
        own = Calendar(uid=3, name="Site", holidays=holidays)
        return _on(3, own).model_copy(update={"calendar": own})

    was, now = version(_JAN_20), version()
    assert _found(was, now, "MANIP_CALENDAR_LOOSENED") is not None
    assert _found(was, now, "MANIP_TASK_CALENDAR_LOOSENED") is None
    # the twin: the same holiday out of a calendar that is only the activity's
    apart = [v.model_copy(update={"calendar": Calendar()}) for v in (was, now)]
    finding = _found(apart[0], apart[1], "MANIP_TASK_CALENDAR_LOOSENED")
    assert finding is not None
    assert "on 'Site' (8 h x 5 days), 8.0 more working hours" in finding.detail  # not "from … to"
    assert _found(apart[0], apart[1], "MANIP_CALENDAR_LOOSENED") is None


def test_a_holiday_outside_the_weeks_of_the_activity_gives_it_nothing() -> None:
    def version(*holidays: dt.date, status: dt.datetime | None = None) -> Schedule:
        own = Calendar(uid=3, name="Site", holidays=holidays)
        return _on(3, own).model_copy(update={"status_date": status})

    later = dt.date(2025, 9, 1)  # thirty days from 6 January end in February
    assert _found(version(later), version(), "MANIP_TASK_CALENDAR_LOOSENED") is None
    assert _found(version(_JAN_20), version(), "MANIP_TASK_CALENDAR_LOOSENED") is not None
    past = version(status=dt.datetime(2025, 1, 29, 17, 0))
    assert _found(version(_JAN_20), past, "MANIP_TASK_CALENDAR_LOOSENED") is None


def test_the_hours_are_those_of_the_weeks_it_is_scheduled_in_now() -> None:
    """Five days from Tuesday 14 January, after six days of other work. The week before is not its
    own, nor is the way there from where it once stood; the hours read 16 and 176."""
    six = _SHORT_WEEK.model_copy(update={"work_weekdays": (0, 1, 2, 3, 4, 5)})
    five = _SHORT_WEEK.model_copy(update={"work_weekdays": (0, 1, 2, 3, 4)})

    def version(own: Calendar, before: int, status: dt.datetime | None = None) -> Schedule:
        return _s(
            [
                Task(unique_id=9, name="Before", duration_minutes=before * DAY),
                Task(unique_id=1, name="A", duration_minutes=5 * DAY, calendar_uid=8),
            ],
            [Relationship(predecessor_id=9, successor_id=1)],
            calendars=(own,),
            status_date=status,
        )

    for was, now in ((6, 6), (6, 106), (106, 6)):
        finding = _found(version(five, was), version(six, now), "MANIP_TASK_CALENDAR_LOOSENED")
        assert finding is not None and ", 8.0 more working hours" in finding.detail
    # a holiday in the week before, taken out; and an activity that lies behind the data date
    held = five.model_copy(update={"holidays": (dt.date(2025, 1, 8),)})
    assert _found(version(held, 6), version(five, 6), "MANIP_TASK_CALENDAR_LOOSENED") is None
    late = version(six, 5, dt.datetime(2025, 3, 3, 8, 0))
    behind = _found(version(five, 5), late, "MANIP_TASK_CALENDAR_LOOSENED")
    assert behind is not None and ", 8.0 more working hours a week" in behind.detail
    # there a holiday says nothing, wherever it was
    odd = five.model_copy(update={"holidays": (dt.date(2025, 3, 3), dt.date(2025, 1, 14))})
    late = version(five, 5, dt.datetime(2025, 3, 3, 8, 0))
    assert _found(version(odd, 5), late, "MANIP_TASK_CALENDAR_LOOSENED") is None


def test_a_delay_that_moved_or_was_renumbered_is_not_reduced() -> None:
    def version(task_days: int, *booked: tuple[int, int]) -> Schedule:
        return _one(
            leveling_delay_minutes=task_days * 1440,
            resource_assignments=tuple(
                Assignment(resource_id=uid, work_minutes=DAY, leveling_delay_minutes=days * DAY)
                for uid, days in booked
            ),
        )

    # the ids were dealt out anew; the delay went from the booking to the task, and back
    assert _found(version(0, (1, 5)), version(0, (7, 5)), "MANIP_LEVELING_REDUCED") is None
    assert _found(version(0, (1, 5)), version(9, (1, 0)), "MANIP_LEVELING_REDUCED") is None
    assert _found(version(9, (1, 0)), version(0, (1, 9)), "MANIP_LEVELING_REDUCED") is None
    assert _found(version(0, (1, 5)), version(0, (7, 2)), "MANIP_LEVELING_REDUCED") is not None


def test_a_leveling_delay_counts_until_the_activity_starts_and_per_crew() -> None:
    def version(*delays: int, **fields: Any) -> Schedule:
        booked = tuple(
            Assignment(resource_id=1, work_minutes=DAY, leveling_delay_minutes=d * DAY)
            for d in delays
        )
        return _one(resource_assignments=booked, **fields)

    told = _found(version(2, 5), version(2, 1), "MANIP_LEVELING_REDUCED")
    assert told is not None and "4 wd less on its bookings" in told.detail
    # booked twice and unchanged, or only written in the other order
    assert _found(version(2, 5), version(2, 5), "MANIP_LEVELING_REDUCED") is None
    assert _found(version(2, 5), version(5, 2), "MANIP_LEVELING_REDUCED") is None
    # under way, or nobody works on it
    assert _found(version(5), version(0, **_BEGUN), "MANIP_LEVELING_REDUCED") is None
    idle = {"is_active": False}
    assert _found(version(5, **idle), version(0, **idle), "MANIP_LEVELING_REDUCED") is None
    # a booking that is gone altogether is the resource finding's
    assert _found(version(5), version(), "MANIP_LEVELING_REDUCED") is None


def test_a_reduced_leveling_delay_is_told_for_the_activity_and_for_its_bookings() -> None:
    def version(task_days: int, booking_days: int) -> Schedule:
        booking = Assignment(
            resource_id=1, work_minutes=5 * DAY, leveling_delay_minutes=booking_days * DAY
        )
        return _one(leveling_delay_minutes=task_days * 1440, resource_assignments=(booking,))

    finding = _found(version(10, 0), version(3, 0), "MANIP_LEVELING_REDUCED")
    assert finding is not None and finding.severity is Severity.LOW
    assert "10 → 3 elapsed days" in finding.detail and "bookings" not in finding.detail
    finding = _found(version(3, 4), version(3, 0), "MANIP_LEVELING_REDUCED")
    assert finding is not None and "4 wd less on its bookings" in finding.detail
    for was, now in ((version(3, 1), version(10, 4)), (version(3, 1), version(3, 1))):
        assert _found(was, now, "MANIP_LEVELING_REDUCED") is None


@pytest.mark.parametrize(
    ("was", "now", "told"),
    [
        (100.0, 1000.0, True),
        (1000.0, 100.0, True),
        (100.0, 100.0, False),
        (0.0, 100.0, False),
        (100.0, 0.0, False),
        (100.0, 100.0000001, False),  # "100.00 → 100.00"
    ],
)
def test_a_changed_budget_is_told_and_a_first_one_is_not(
    was: float, now: float, told: bool
) -> None:
    finding = _found(_one(budgeted_cost=was), _one(budgeted_cost=now), "MANIP_BUDGET_CHANGE")
    assert (finding is not None) is told
    if finding is not None:
        assert f"UID 1 'A' {was:,.2f} → {now:,.2f}" in finding.detail


def test_a_link_deleted_from_a_summary_is_deleted_logic() -> None:
    """Dig → the summary "Pour": the solver carries the link to Pour's children, so without it
    they start five days earlier."""
    prior = _dig_pour_roof(4, 6)
    free = tuple(r for r in prior.relationships if r.predecessor_id != 1)
    current = prior.model_copy(update={"relationships": free})
    assert compute_cpm(prior).project_finish - compute_cpm(current).project_finish == 5 * DAY
    finding = _found(prior, current, "MANIP_DELETED_LOGIC")
    assert finding is not None and "FS 1→2" in finding.detail
    assert _found(prior, prior, "MANIP_DELETED_LOGIC") is None
    assert _found(current, prior, "MANIP_ADDED_LOGIC") is not None
    # and what it hid is measured, like any other link
    report = compute_change_effects(prior, current)
    assert report is not None
    assert report.per_change[0].project_finish_delta_minutes == 5 * DAY
