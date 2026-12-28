"""Manipulation-detection tests — golden (no false positives) + synthetic signal cases (§6.D)."""

from __future__ import annotations

import datetime as dt
import itertools
from itertools import pairwise
from typing import Any

import pytest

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
    }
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
