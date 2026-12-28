"""Schedule-manipulation trend detection — cited forensic signals across versions (§6.D, M11).

Reads the UniqueID-keyed :func:`~schedule_forensics.engine.diff.diff_versions` plus the
prior CPM to flag the classic manipulation patterns a forensic scheduler looks for between
two snapshots — each as a cited :class:`~schedule_forensics.engine.recommendations.Finding`
(file + UID + task, never uncited):

* **deleted tasks** that were on the prior critical/driving path (work removed to keep the
  finish from slipping);
* **activities turned into summaries** — not a deletion, the row is still there; HIGH where the
  children of one that was on the prior critical path hold less time than it did (ADR-0591);
* **deleted logic** (relationships removed — breaking ties that would otherwise push dates);
* **shortened durations** on still-incomplete activities (compressing to hold a date);
* **date limits loosened** — a deadline or a hard constraint removed from, or moved later on, an
  incomplete activity (ADR-0593): negative float disappears with the date it was measured to;
* **progress rolled back** — less work performed than the prior version reported (ADR-0593);
* **constraint tightening** — a hard date constraint (MSO/MFO/SNLT/FNLT) added to an
  incomplete activity since the prior version (ADR-0130; a hard date can clamp negative
  float so a slip never surfaces as a late finish);
* **calendar loosening** — the project calendar gained working time between snapshots
  (longer work day, an added working weekday, removed holidays, or extra worked-day
  exceptions; ADR-0130 — added working time can absorb a slip without any activity reading
  late);
* **baseline-date changes** (DECM 29I401a — re-baselining to absorb/mask variance);
* **actual-date edits** (DECM 06A504a/b — a previously reported actual start/finish changed
  in the next snapshot).

The constraint/calendar signals are emitted as MEDIUM **review** items (confirm-authorized),
correlated with the slip they could mask where the data allows; they never gate parity.

A statement is only ever made with the underlying delta attached. :func:`trend_across_versions`
adds the multi-snapshot (≤10) CPM/finish/completion trend that feeds the §6.D story and the
dashboard charts.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from schedule_forensics.engine.cpm import (
    CPMResult,
    TaskTiming,
    compute_cpm,
    datetime_to_offset,
    offset_to_datetime,
    offset_to_start_datetime,
)
from schedule_forensics.engine.dcma_audit import Citation
from schedule_forensics.engine.diff import LinkKey, VersionDiff, diff_versions
from schedule_forensics.engine.metrics._common import (
    effective_critical_incomplete,
    minutes_worked_between,
    to_offset,
)
from schedule_forensics.engine.recommendations import (
    SEVERITY_ORDER,
    Category,
    Finding,
    Severity,
)
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task


def _cite(file: str | None, task: Task) -> Citation:
    return Citation(source_file=file, unique_id=task.unique_id, task_name=task.name)


def _critical_incomplete(schedule: Schedule, cpm: CPMResult) -> set[int]:
    """Critical-and-incomplete on the effective basis — the shared helper (MAN-01, ADR-0463)."""
    return effective_critical_incomplete(schedule, cpm)


def detect_manipulation(
    current: Schedule,
    prior: Schedule,
    *,
    current_cpm: CPMResult | None = None,
    prior_cpm: CPMResult | None = None,
) -> tuple[Finding, ...]:
    """Flag schedule-manipulation signals from ``prior`` → ``current`` (cited, severity-ordered)."""
    diff = diff_versions(prior, current)
    cpm_prior = prior_cpm if prior_cpm is not None else compute_cpm(prior)
    cpm_current = current_cpm if current_cpm is not None else compute_cpm(current)
    prior_critical = _critical_incomplete(prior, cpm_prior)
    prior_by_id = {t.unique_id: t for t in prior.tasks}
    cur_by_id = {t.unique_id: t for t in current.tasks}
    findings: list[Finding] = []

    per_day = current.calendar.working_minutes_per_day or 480
    findings.extend(_deleted_tasks(diff, prior_by_id, prior_critical, prior.source_file))
    findings.extend(
        _broken_down_tasks(
            diff, prior, current, cpm_prior, cpm_current, prior_critical, per_day=per_day
        )
    )
    findings.extend(_deactivated_tasks(diff, cur_by_id, prior_critical, current.source_file))
    findings.extend(_deleted_logic(diff, prior_by_id, prior.source_file, per_day=per_day))
    findings.extend(
        _shortened_durations(
            diff,
            prior_by_id,
            cur_by_id,
            current.source_file,
            cpm_prior,
            cpm_current,
            per_day=per_day,
        )
    )
    findings.extend(_loosened_date_limits(diff, prior, current, cpm_current))
    findings.extend(
        _progress_rolled_back(diff, prior_by_id, cur_by_id, current.source_file, per_day=per_day)
    )
    findings.extend(
        _constraint_tightening(diff, prior_by_id, current, cpm_current, current.source_file)
    )
    findings.extend(
        _calendar_loosening(prior, current, cpm_prior, cpm_current, current.source_file)
    )
    findings.extend(_task_calendars_loosened(prior, current, cpm_prior, cpm_current))
    findings.extend(_leveling_reduced(prior, current, per_day=per_day))
    findings.extend(_budget_changes(diff, prior_by_id, cur_by_id, current.source_file))
    findings.extend(_baseline_date_changes(diff, cur_by_id, current.source_file))
    findings.extend(_actual_date_changes(diff, cur_by_id, current.source_file))
    findings.extend(_added_logic(diff, cur_by_id, current.source_file, per_day=per_day))
    findings.extend(_cost_changes(diff, prior_by_id, cur_by_id, current.source_file))
    findings.extend(_work_changes(diff, prior_by_id, cur_by_id, current.source_file))
    findings.extend(_resource_assignment_edits(prior, current, current.source_file))

    findings.sort(key=lambda f: (SEVERITY_ORDER[f.severity], f.metric_id))
    return tuple(findings)


def _deleted_tasks(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    prior_critical: set[int],
    prior_file: str | None,
) -> list[Finding]:
    if not diff.deleted_tasks:
        return []
    on_path = tuple(u for u in diff.deleted_tasks if u in prior_critical)
    citations = tuple(_cite(prior_file, prior_by_id[u]) for u in diff.deleted_tasks)
    severity = Severity.HIGH if on_path else Severity.MEDIUM
    detail = f"{len(diff.deleted_tasks)} activities present in the prior version were removed"
    if on_path:
        detail += f"; {len(on_path)} were on the prior critical path (UIDs {list(on_path)})"
    return [
        Finding(
            category=Category.CONCERN,
            severity=severity,
            metric_id="MANIP_DELETED_TASK",
            title=f"{len(diff.deleted_tasks)} activities deleted since the prior version",
            detail=detail + ".",
            course_of_action="Confirm each deletion is authorized scope removal, not work "
            "removed to keep the critical path or a target date from slipping.",
            citations=citations,
        )
    ]


def _leaves_below(schedule: Schedule, uids: tuple[int, ...]) -> dict[int, list[Task]]:
    """The activities under each of the summary rows ``uids``. MS Project's outline number says who
    is under whom; the WBS column may be empty or hold a code of the project's own, so it is asked
    only where a file has no outline numbers (Primavera)."""
    by_id = schedule.tasks_by_id

    def path(task: Task, *, outline: bool) -> tuple[str, ...]:
        code = task.outline_number if outline else task.wbs
        if not code:
            return ()
        # MS Project's own row for the whole project is outline 0, above "1", "2" and all others
        return ("0",) if outline and code == "0" else ("0", *code.split("."))

    out: dict[int, list[Task]] = {}
    for uid in uids:
        outline = by_id[uid].outline_number is not None
        top = path(by_id[uid], outline=outline)
        out[uid] = [
            t
            for t in schedule.tasks
            if top
            and not t.is_summary
            and len(below := path(t, outline=outline)) > len(top)
            and below[: len(top)] == top
        ]
    return out


def _time_covered(spans: list[tuple[int, int]]) -> int:
    """Working minutes covered by at least one of the ``spans``: neither the gaps nor what two of
    them share is counted."""
    covered, reached = 0, None
    for start, finish in sorted(spans):
        if reached is None or start > reached:
            reached = start
        covered += max(finish - reached, 0)
        reached = max(reached, finish)
    return covered


def _broken_down_tasks(
    diff: VersionDiff,
    prior: Schedule,
    current: Schedule,
    prior_cpm: CPMResult,
    current_cpm: CPMResult,
    prior_critical: set[int],
    *,
    per_day: int,
) -> list[Finding]:
    """Activities that became summary rows: their work now lies in child activities (ADR-0591).

    Breaking work down is ordinary planning, so by itself it is a LOW review item. It is also a way
    to shorten an activity without a duration change to show for it, because a summary's duration is
    a roll-up. So the durations of its children are set beside the duration it had. Together less:
    time was taken out, MEDIUM, and HIGH when the activity was on the prior critical path. Together
    enough but side by side, so that they cover less time: MEDIUM, the critical path can shrink by
    it. An activity that was finished, or whose children all are, holds no time to take out; and
    where one child is finished its duration is what it took, so the item stays at MEDIUM.
    """
    from schedule_forensics.engine.change_effects import _wd_text  # deferred: import cycle

    if not diff.became_summary:
        return []

    prior_by_id = prior.tasks_by_id

    def held(task: Task, cpm: CPMResult) -> int:
        """Its duration; for an elapsed one the working time it occupies, to compare like units."""
        timing = cpm.timings.get(task.unique_id)
        if not task.duration_is_elapsed:
            return task.duration_minutes
        if timing is None:  # not scheduled (inactive): five working days to the elapsed week
            return round(task.duration_minutes / 1440 * 5 / 7 * per_day)
        return timing.early_finish - timing.early_start

    children = _leaves_below(current, diff.became_summary)
    linked = {uid for r in prior.relationships for uid in (r.predecessor_id, r.successor_id)}
    timings = current_cpm.timings
    told: list[str] = []
    shorter: list[int] = []
    overlapped: list[int] = []
    severe: list[int] = []
    for uid in diff.became_summary:
        task = prior_by_id[uid]
        below = children[uid]
        before = held(task, prior_cpm)
        line = f"UID {uid} '{task.name}' took {_wd_text(before, per_day)} wd"
        if not below:
            told.append(f"{line} → the file does not tell which activities are under it now")
            continue
        active = [t for t in below if t.is_active]
        together = sum(held(t, current_cpm) for t in active)
        # what a child already held as an activity of its own was never this one's
        brought = sum(
            min(held(prior_by_id[t.unique_id], prior_cpm), held(t, current_cpm))
            for t in active
            if t.unique_id in prior_by_id and prior_by_id[t.unique_id].is_active
        )
        idle = len(below) - len(active)
        told.append(
            f"{line} → its {len(below)} child activit{'y holds' if len(below) == 1 else 'ies hold'}"
            f" {_wd_text(together, per_day)} wd"
            + (f", {_wd_text(brought, per_day)} of them their own before" if brought else "")
            + (f" ({idle} inactive)" if idle else "")
        )
        done = task.is_complete or (active and all(t.is_complete for t in active))
        # an untouched row without a link, a crew, a budget or a place on the critical path was a
        # heading typed before its tasks: the ONE day that MS Project gives such a row was never
        # work. More than that day, or anything reported on it, was
        heading = before <= per_day and not (
            uid in linked
            or task.resource_assignments
            or uid in prior_critical
            or task.actual_start
            or task.percent_complete
            or task.budgeted_cost
        )
        if done or heading or not task.is_active:
            continue
        spans = [
            (timings[t.unique_id].early_start, timings[t.unique_id].early_finish)
            for t in active
            if t.unique_id in timings
        ]
        # a child on hours of its own has no true length on the project's axis: then only the sum
        same_clock = len(spans) == len(active) and all(
            finish - start == held(t, current_cpm)
            for t, (start, finish) in zip(active, spans, strict=True)
        )
        # durations are typed to a tenth of a day or shown to a hundredth: 3 x 3.33 are 10. Half a
        # day is no rounding any more, however many the children are
        rounding = min(len(active) * per_day // 20, per_day // 2)
        if together - brought < before - rounding:
            shorter.append(uid)
            if uid in prior_critical and not any(
                t.is_complete and t.duration_minutes for t in active
            ):
                severe.append(uid)
        elif same_clock and (covered := _time_covered(spans)) < before - rounding:
            overlapped.append(uid)
            told[-1] += f", side by side in {_wd_text(covered, per_day)} wd"
    count = len(diff.became_summary)
    rows = "activity" if count == 1 else "activities"
    detail = (
        f"{count} {rows} of the prior version {'is a summary row' if count == 1 else 'are summary'}"
        f"{'' if count == 1 else ' rows'} now: the work lies in child activities. "
        + "; ".join(told[:6])
    )
    if len(told) > 6:
        detail += f"; +{len(told) - 6} more, all cited"
    detail += "."
    if shorter:
        on_path = [u for u in shorter if u in prior_critical]
        detail += (
            f" Under {len(shorter)} of them less working time is planned than before (UIDs "
            f"{shorter[:12]}), and no shortened duration shows for it, because a summary's "
            "duration is a roll-up"
        )
        if on_path:
            detail += f"; {len(on_path)} on the prior critical path (UIDs {on_path[:12]})"
        detail += "."
    return [
        Finding(
            category=Category.CONCERN,
            severity=(
                Severity.HIGH
                if severe
                else Severity.MEDIUM
                if shorter or overlapped
                else Severity.LOW
            ),
            metric_id="MANIP_BROKEN_DOWN",
            title=f"{count} {rows} turned into {'a summary' if count == 1 else 'summaries'} since "
            "the prior version",
            detail=detail,
            course_of_action="Confirm that the child activities carry the whole scope of the "
            "activity they replace, and that any time taken out of it has a basis.",
            citations=tuple(
                _cite(current.source_file, current.tasks_by_id[u]) for u in diff.became_summary
            ),
        )
    ]


def _deactivated_tasks(
    diff: VersionDiff,
    cur_by_id: dict[int, Task],
    prior_critical: set[int],
    current_file: str | None,
) -> list[Finding]:
    """Tasks flipped active → inactive between snapshots (audit F-13, ADR-0143).

    Deactivation removes the task from the CPM network (ADR-0128) while the row stays visible —
    functionally a deletion that never shows in the deleted-task count. HIGH when a deactivated
    task was on the prior critical path (the classic finish-hold move), else MEDIUM.
    """
    offenders = [
        c.unique_id
        for c in diff.changed_tasks
        for d in c.deltas
        if d.field == "is_active"
        and d.before is True
        and d.after is False
        and c.unique_id in cur_by_id
    ]
    if not offenders:
        return []
    on_path = tuple(u for u in offenders if u in prior_critical)
    severity = Severity.HIGH if on_path else Severity.MEDIUM
    detail = f"{len(offenders)} activities were deactivated (removed from the schedule network)"
    if on_path:
        detail += f"; {len(on_path)} were on the prior critical path (UIDs {list(on_path)})"
    return [
        Finding(
            category=Category.CONCERN,
            severity=severity,
            metric_id="MANIP_DEACTIVATED_TASK",
            title=f"{len(offenders)} activities deactivated since the prior version",
            detail=detail + ".",
            course_of_action="Confirm each deactivation is an authorized de-scope, not work "
            "switched off to hold the finish while the row quietly remains in the file.",
            citations=tuple(_cite(current_file, cur_by_id[u]) for u in offenders),
        )
    ]


def _link_list(links: tuple[LinkKey, ...], per_day: int) -> str:
    """The first few links verbatim — ``FS 188→187`` (+ lag when nonzero), the rest counted —
    so a logic finding names WHICH relationships changed (operator 2026-08-08), the same
    first-6-then-count shape as the baseline/duration magnitude lists. Lag renders whole days
    bare and a sub-day lag as fractional days (the ADR-0366 rule: never collapse to +0d)."""
    from schedule_forensics.engine.change_effects import _wd_text  # deferred: import cycle

    parts: list[str] = []
    for pred, succ, ltype, lag in links[:6]:
        lag_txt = ""
        if lag:
            if lag % per_day == 0:
                lag_txt = f" (lag {lag // per_day:+d}d)"
            else:
                lag_txt = f" (lag {'+' if lag > 0 else '-'}{_wd_text(abs(lag), per_day)}d)"
        parts.append(f"{ltype.value} {pred}→{succ}{lag_txt}")
    shown = "; ".join(parts)
    more = f"; +{len(links) - 6} more, all cited" if len(links) > 6 else ""
    return f"{shown}{more}"


def _deleted_logic(
    diff: VersionDiff, prior_by_id: dict[int, Task], prior_file: str | None, *, per_day: int = 480
) -> list[Finding]:
    if not diff.removed_links:
        return []
    # cite the successor end of each removed link (the activity that lost a driver)
    seen: dict[int, Citation] = {}
    for pred, succ, _type, _lag in diff.removed_links:
        task = prior_by_id.get(succ) or prior_by_id.get(pred)
        if task is not None and task.unique_id not in seen:
            seen[task.unique_id] = _cite(prior_file, task)
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_DELETED_LOGIC",
            title=f"{len(diff.removed_links)} logic links removed since the prior version",
            detail=f"{len(diff.removed_links)} relationships present in the prior version are "
            "gone — removing logic can stop a delay from propagating to successors. Removed: "
            f"{_link_list(diff.removed_links, per_day)}.",
            course_of_action="Verify each removed relationship was genuinely incorrect, not "
            "deleted to break a chain that would otherwise push the finish.",
            citations=tuple(seen.values()),
        )
    ]


def _shortened_durations(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    cur_by_id: dict[int, Task],
    current_file: str | None,
    prior_cpm: CPMResult,
    current_cpm: CPMResult,
    *,
    per_day: int = 480,
) -> list[Finding]:
    """Incomplete activities that take less time than they did.

    Minutes are compared with minutes only on one clock. An activity that changed between working
    and elapsed time is compared by the working time it occupies in each version's own network
    (ADR-0593): 3 working days turned into 1 elapsed day are the same 1,440 minutes and two days
    less, and 5 elapsed days turned into 5 working days are a third of the minutes and no less."""
    # sub-day-safe working-day rendering — ONE definition (the ADR-0366 helper); deferred
    # import because change_effects → path_evolution → THIS module at import time (a top-level
    # import is a genuine cycle, proven before this landed)
    from schedule_forensics.engine.change_effects import _wd_text

    def days(minutes: int, elapsed: bool) -> str:
        text = _wd_text(minutes, 1440 if elapsed else per_day)
        return f"{text} {'elapsed day' + 's' * (text != '1') if elapsed else 'wd'}"

    offenders: list[Citation] = []
    cuts: list[str] = []  # per-activity magnitude (operator 2026-08-08): was → now + wd removed
    for td in diff.changed_tasks:
        if td.changed("duration_minutes") is None and td.changed("duration_is_elapsed") is None:
            continue
        cur = cur_by_id[td.unique_id]
        prior = prior_by_id[td.unique_id]
        was, now = prior.duration_minutes, cur.duration_minutes
        before_txt, now_txt = (
            days(was, prior.duration_is_elapsed),
            days(now, cur.duration_is_elapsed),
        )
        elapsed = prior.duration_is_elapsed
        if prior.duration_is_elapsed != cur.duration_is_elapsed:
            spans = [cpm.timings.get(td.unique_id) for cpm in (prior_cpm, current_cpm)]
            if spans[0] is None or spans[1] is None:
                continue
            was, now = (s.early_finish - s.early_start for s in spans if s is not None)
            elapsed = False  # both are working time on the project's axis now
        if now < was and cur.percent_complete < 100.0:
            offenders.append(_cite(current_file, cur))
            cuts.append(
                f"UID {td.unique_id} '{cur.name}' was {before_txt} → now {now_txt} "
                f"({days(was - now, elapsed)} removed; {cur.percent_complete:g}% complete)"
            )
    if not offenders:
        return []
    # the finding previously stated the pattern with NO magnitude (the operator's 2026-08-08
    # report: "I want to know what the duration was and what it is now, how many days were
    # removed") — the first few cuts verbatim, the rest counted; every activity cited either way
    # (the ADR-0369 _baseline_date_changes shape).
    shown = "; ".join(cuts[:6])
    more = f"; +{len(cuts) - 6} further cut(s), all cited" if len(cuts) > 6 else ""
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_SHORTENED_DURATION",
            title=f"{len(offenders)} incomplete activities had their duration shortened",
            detail="Total duration was reduced on still-incomplete work — a common way to "
            f"absorb a slip without moving the finish date. {shown}{more}.",
            course_of_action="Confirm the shorter durations reflect a real plan change with "
            "basis, not compression to mask a slip.",
            citations=tuple(offenders),
        )
    ]


@dataclass(frozen=True)
class _DateLimit:
    """A date an activity may not pass: its deadline, or its hard constraint."""

    label: str
    date: dt.datetime
    on_start: bool = False


def _date_limits(task: Task) -> list[_DateLimit]:
    out = [] if task.deadline is None else [_DateLimit("deadline", task.deadline)]
    if task.has_hard_constraint and task.constraint_date is not None and not task.is_summary:
        kind = task.constraint_type
        out.append(
            _DateLimit(
                f"{kind.value} constraint",
                task.constraint_date,
                kind in (ConstraintType.SNLT, ConstraintType.MSO),
            )
        )
    return out


def _dates_of(schedule: Schedule, timing: TaskTiming) -> tuple[dt.date, dt.date]:
    """The days on which an activity starts and finishes. One on hours of its own can do either on
    a day that the project's calendar does not work; one without a duration does both at once, on
    the evening of the work before it and not on the next morning."""
    # a Must-Finish-On date can put a start before the project's, which has no offset
    start, calendar = schedule.project_start, schedule.calendar
    begins = timing.early_start_wall or offset_to_start_datetime(
        start, max(timing.early_start, 0), calendar
    )
    ends = timing.early_finish_wall or offset_to_datetime(
        start, max(timing.early_finish, 0), calendar
    )
    if timing.early_start == timing.early_finish and timing.early_start_wall is None:
        begins = ends
    return begins.date(), ends.date()


def _loosened_date_limits(
    diff: VersionDiff,
    prior: Schedule,
    current: Schedule,
    current_cpm: CPMResult,
) -> list[Finding]:
    """Incomplete work whose deadline or hard constraint was removed or moved later.

    Float is measured to such a date, so with the date the negative float goes, and with it the
    sign that the activity is late (ADR-0593). HIGH where the activity would now miss the date it
    had: that is a slip taken out of sight. Else MEDIUM, a change to confirm.

    The question is whether the activity is still held to the date by ANY limit it carries: a hard
    constraint traded for a deadline on the same day (the usual advice) loosens nothing, nor does
    "start by the 13th" traded for "finish by the 17th" on five days' work. A limit on the start is
    spent once the activity has started in time. And where its float still says that it is late
    against the old date, by a deadline further down its path, nothing went out of sight. Dates are
    compared as days. Deadlines on summary rows count; the date of a summary, or of an activity
    that became one, is kept by the child that ends it."""
    # a Primavera file has no deadlines for this tool to read: their absence there says nothing
    unread = (current.source_file or "").lower().endswith(".xer")
    prior_by_id, cur_by_id = prior.tasks_by_id, current.tasks_by_id
    below = _leaves_below(
        current, tuple(u for u in prior_by_id if u in cur_by_id and cur_by_id[u].is_summary)
    )

    def work_ends(limit: _DateLimit, length: int) -> int:
        """Where ``length`` of work ends if it keeps the limit, on the project's axis: a start by
        a day may be any time of it, so may a finish."""
        time = dt.time(0, 0) if limit.on_start and length else dt.time(23, 59)
        when = dt.datetime.combine(limit.date.date(), time)
        at = datetime_to_offset(current.project_start, when, current.calendar)
        return at + length if limit.on_start else at

    told: list[str] = []
    missed: list[int] = []
    by_constraint = False
    citations: list[Citation] = []
    for uid, was in prior_by_id.items():
        cur = cur_by_id.get(uid)
        if cur is None or cur.is_complete or not cur.is_active or _date_limits(was) == []:
            continue
        rows = below.get(uid, []) if cur.is_summary else [cur]
        spans = [
            (current_cpm.timings[t.unique_id], t)
            for t in rows
            if t.unique_id in current_cpm.timings
        ]
        starts = min((s.early_start for s, _ in spans), default=None)
        ends = max((s.early_finish for s, _ in spans), default=None)
        length = ends - starts if starts is not None and ends is not None else 0
        kept = _date_limits(cur)
        held = list(kept)
        if cur.is_summary:  # the child that ends it can carry its date, no other one
            held += [x for s, t in spans if s.early_finish == ends for x in _date_limits(t)]
        late = False
        moves: list[str] = []
        for old in _date_limits(was):
            if old.label == "deadline" and unread:
                continue
            begun = cur.actual_start
            if old.on_start and begun is not None and begun.date() <= old.date.date():
                continue
            if any(
                new.date.date() <= old.date.date()
                if new.on_start == old.on_start
                # one limits the start, the other the finish: compared where the work would end
                else work_ends(new, length) <= work_ends(old, length)
                for new in held
            ):
                continue
            reached = None
            if spans:
                reached = (
                    min(_dates_of(current, s)[0] for s, _ in spans)
                    if old.on_start
                    else max(_dates_of(current, s)[1] for s, _ in spans)
                )
            passed = reached is not None and reached > old.date.date()
            floats = None if cur.is_summary or not spans else spans[0][0]
            if (
                passed
                and floats is not None
                and floats.total_float < 0
                and floats.late_finish <= work_ends(old, length)
            ):
                continue  # still late against that date, say by a deadline further on: it shows
            late = late or passed
            by_constraint = by_constraint or (passed and old.label != "deadline")
            deadline = old.label == "deadline"
            now = next((x for x in kept if (x.label == "deadline") is deadline), None)
            moves.append(
                f"{old.label} {old.date.date().isoformat()} "
                + (
                    "removed"
                    if now is None
                    else f"moved to {now.date.date().isoformat()}"
                    if now.label == old.label
                    else f"replaced by {now.label} {now.date.date().isoformat()}"
                )
                + (f", now reached {reached.isoformat()}" if passed and reached else "")
            )
        if not moves:
            continue
        citations.append(_cite(current.source_file, cur))
        told.append(f"UID {uid} '{cur.name}' {' and '.join(moves)}")
        if late:
            missed.append(uid)
    if not told:
        return []
    rows_txt = "activity" if len(told) == 1 else "activities"
    detail = (
        "Float is measured to these dates: without them an activity that is late no longer shows "
        f"it. {'; '.join(told[:6])}"
    )
    if len(told) > 6:
        detail += f"; +{len(told) - 6} more, all cited"
    detail += "."
    if missed:
        detail += f" {len(missed)} would now miss the date they had (UIDs {missed[:12]})."
    before, after = (sum(t.deadline is not None for t in s.tasks) for s in (prior, current))
    if before and not after and any("deadline " in line for line in told):
        detail += (
            " No deadline is left in the file"
            + (f", where the prior version had {before}" if before > 1 else "")
            + ": an export that leaves the column out looks the same, so look at the file first."
        )
    # a whole column gone is more likely the export's doing; one date, or a constraint, is not
    emptied = before > 1 and not after and not by_constraint
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.HIGH if missed and not emptied else Severity.MEDIUM,
            metric_id="MANIP_DATE_LIMIT_LOOSENED",
            title=f"{len(told)} incomplete {rows_txt} had a deadline or hard constraint loosened",
            detail=detail,
            course_of_action="Confirm that the date was released by whoever set it (a contract "
            "change, a customer agreement), not taken out to clear negative float.",
            citations=tuple(citations),
        )
    ]


def _progress_rolled_back(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    cur_by_id: dict[int, Task],
    current_file: str | None,
    *,
    per_day: int,
) -> list[Finding]:
    """Activities whose percent complete fell, with less work performed than before (ADR-0593).

    A lower percentage alone is ordinary: an activity re-estimated from 80 to 81 days at the same
    progress reads 93 % for 94 %. What cannot shrink is the performed part itself, percent complete
    x duration. A percentage is a whole number, so a fall of less than one point of the duration is
    rounding and not a finding. Between two clocks days are compared with days. A milestone has no
    duration to perform: turned into real work, it is judged only where nothing of it is done."""
    told: list[str] = []
    citations: list[Citation] = []
    for td in diff.changed_tasks:
        prior, cur = prior_by_id[td.unique_id], cur_by_id[td.unique_id]
        if cur.percent_complete >= prior.percent_complete:
            continue
        was, now = float(prior.duration_minutes), float(cur.duration_minutes)
        rounding = max(was, now)
        if prior.duration_is_elapsed != cur.duration_is_elapsed:
            # an elapsed day holds a working day at most and five sevenths of one over whole weeks:
            # each side is read in the way that says less, and less than a day is not told
            was, now = (
                t.duration_minutes / 1440 * share
                if t.duration_is_elapsed
                else t.duration_minutes / per_day
                for t, share in ((prior, 5 / 7), (cur, 1.0))
            )
            rounding = 100.0
        if not was:
            if now and cur.percent_complete > 0:
                continue
            was = now = rounding = 1.0
        performed = (prior.percent_complete * was, cur.percent_complete * now)
        if performed[0] - performed[1] <= rounding:
            continue
        citations.append(_cite(current_file, cur))
        told.append(
            f"UID {td.unique_id} '{cur.name}' was {prior.percent_complete:g}% → now "
            f"{cur.percent_complete:g}%"
        )
    if not told:
        return []
    more = f"; +{len(told) - 6} more, all cited" if len(told) > 6 else ""
    rows_txt = "activity reports" if len(told) == 1 else "activities report"
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.HIGH,
            metric_id="MANIP_PROGRESS_ROLLED_BACK",
            title=f"{len(told)} {rows_txt} less work performed than before",
            detail="Performed work (percent complete of the duration) went down since the prior "
            "version, by more than a new estimate of the duration explains — progress once "
            f"reported should only grow. {'; '.join(told[:6])}{more}.",
            course_of_action="Investigate each: a documented correction of a wrong status, or "
            "progress that was overstated and is being taken back.",
            citations=tuple(citations),
        )
    ]


def _has_room(schedule: Schedule, task: Task, timing: TaskTiming) -> bool:
    """Is there still working time between the activity and its no-later-than date? Then that date
    is not where its zero float comes from. A Must-Start-On / Must-Finish-On date never has room:
    it freezes the activity where it is, so that a later slip will not show in its dates."""
    if task.has_mandatory_constraint:
        return False
    limit = task.constraint_date
    if limit is None:
        return False
    starts = task.constraint_type is ConstraintType.SNLT
    # an activity on hours of its own has room on those hours: a round-the-clock crew done on
    # Tuesday at 17:00 is eleven hours early for Wednesday at 04:00, and on the project's day shift
    # the two are the same moment
    reached = timing.early_start_wall if starts else timing.early_finish_wall
    if reached is not None:
        calendar = None if task.duration_is_elapsed else _own_calendar(schedule, task)[0]
        if calendar is None:
            return limit > reached
        return minutes_worked_between(schedule, calendar, reached, limit) > 0
    at = to_offset(schedule, limit)
    return at is not None and at > (timing.early_start if starts else timing.early_finish)


def _constraint_tightening(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    current: Schedule,
    current_cpm: CPMResult,
    current_file: str | None,
) -> list[Finding]:
    """Incomplete activities where a newly-added HARD date constraint is **clamping** float.

    A hard constraint (MSO/MFO/SNLT/FNLT) can pin a date and clamp negative float so a slip never
    surfaces as a late finish — the constraint-abuse vector (audit F-05). To stay specific (real
    schedules add benign contractual constraints all the time), this fires ONLY when the new hard
    constraint coincides with ≤ 0 total float in the current network — i.e. the constraint is
    actually what is holding the date, the masking signature — not on every constraint edit.

    ≤ 0 total float alone is not proof of that: an activity on the critical path has it anyway, and
    a finish-no-later-than date a year away holds nothing. One that still has room is not told
    (ADR-0596).
    """
    tf = current_cpm.timings
    cur_by_id = current.tasks_by_id
    offenders: list[Citation] = []
    for td in diff.changed_tasks:
        if td.changed("constraint_type") is None:
            continue
        cur = cur_by_id[td.unique_id]
        prior = prior_by_id[td.unique_id]
        timing = tf.get(cur.unique_id)
        if (
            cur.has_hard_constraint
            and not prior.has_hard_constraint
            and cur.percent_complete < 100.0
            and timing is not None
            and timing.total_float <= 0  # the constraint is binding / clamping the date
            and not _has_room(current, cur, timing)
        ):
            offenders.append(_cite(current_file, cur))
    if not offenders:
        return []
    detail = (
        f"{len(offenders)} still-incomplete activities gained a hard date constraint "
        "(MSO/MFO/SNLT/FNLT) since the prior version AND now sit at ≤ 0 total float — the new "
        "constraint is what is holding the date, which can clamp negative float so a slip never "
        "shows as a late finish."
    )
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_CONSTRAINT_ADDED",
            title=f"{len(offenders)} incomplete activities gained a clamping hard constraint",
            detail=detail,
            course_of_action="Confirm each new hard constraint reflects a real external date "
            "driver, not a constraint added to pin a date and mask negative float / a slip.",
            citations=tuple(offenders),
        )
    ]


def _calendar_minutes(cal: Calendar, first: dt.date, last: dt.date) -> int:
    """Working minutes ``cal`` holds in the weeks that ``first`` to ``last`` touch: its week in
    whole weeks (:func:`_whole_weeks`), its holidays and extra worked dates only from ``first``
    through ``last`` themselves. Counted here and not with the solver's ruler, which leaves the
    extra worked dates (``Calendar.working_days``) out: an added Saturday shift is working time
    gained, whoever schedules on it."""
    holidays, worked = set(cal.holidays), set(cal.working_days)
    monday, sunday = _whole_weeks(first, last)
    days = 0
    for n in range((sunday - monday).days + 1):
        day = monday + dt.timedelta(days=n)
        dated = first <= day <= last
        days += (dated and day in worked) or (
            day.weekday() in cal.work_weekdays and not (dated and day in holidays)
        )
    return days * cal.working_minutes_per_day


def _whole_weeks(first: dt.date, last: dt.date) -> tuple[dt.date, dt.date]:
    """From the Monday of the first week to the Sunday of the last. A part of a week weighs a
    calendar by the days it happens to hold: Monday to Thursday are 40 hours of a four-day week of
    ten and 32 of a five-day week of eight, which are the same week."""
    return (
        first - dt.timedelta(days=first.weekday()),
        last + dt.timedelta(days=6 - last.weekday()),
    )


def _calendar_loosening(
    prior: Schedule,
    current: Schedule,
    prior_cpm: CPMResult,
    current_cpm: CPMResult,
    current_file: str | None,
) -> list[Finding]:
    """The project calendar gained working time between snapshots.

    Adding working time (a longer work day, an extra working weekday, removed holidays, or
    added worked-day exceptions) can absorb a slip so the finish holds without any activity
    reading late — calendar gaming (audit F-05). Project-level signal, cited to the project
    calendar (UID 0). Compares the project default calendar only (the schedule-wide axis).

    The question is whether the calendar holds MORE working time, not whether one of its settings
    went up (ADR-0592): a five-day week of 8 hours turned into four days of 10 is the same 40
    hours, 5 x 10 turned into 6 x 8 is fewer, and a holiday moved by a day is still one holiday.
    So both calendars are measured over the same whole weeks, from the data date (else the project
    start) to the later finish of the two versions. Time before the data date is spent: a past
    holiday cleared out at an update absorbs nothing, nor does one behind the finish. Time gained
    for a month or more and given back later counts too, since a milestone in between is met with
    it.
    """
    pc, cc = prior.calendar, current.calendar
    finish = max(
        # a Must-Finish-On date can put the finish before the project start, which has no offset
        offset_to_datetime(s.project_start, max(c.project_finish, 0), s.calendar).date()
        for s, c in ((prior, prior_cpm), (current, current_cpm))
    )
    begin = current.project_start.date()
    if current.status_date is not None:
        begin = max(begin, current.status_date.date())
    if all(t.is_complete or t.is_summary or not t.is_active for t in current.tasks):
        return []  # nothing is still to be done, so there is no slip to absorb
    finish = max(begin, finish)  # work left behind the data date is still to come
    start, end = _whole_weeks(begin, finish)
    # the balance at the end of each week: more time in the end, or for a month or longer on the
    # way there (a holiday moved behind the milestone it stood before is still one holiday)
    balance: list[int] = []
    for n in range(0, (end - start).days, 7):
        monday = start + dt.timedelta(days=n)
        week = max(monday, begin), min(monday + dt.timedelta(days=6), finish)
        more = _calendar_minutes(cc, *week) - _calendar_minutes(pc, *week)
        balance.append((balance[-1] if balance else 0) + more)
    gained, until = balance[-1], len(balance)
    if gained <= 0:
        ahead = [n for n, held in enumerate(balance) if held > 0]
        runs = [ahead[i : i + 4] for i in range(len(ahead) - 3) if ahead[i + 3] - ahead[i] == 3]
        if not runs:
            return []
        run = max(runs, key=lambda weeks: (min(balance[n] for n in weeks), weeks[-1]))
        gained, until = balance[run[-1]], run[-1] + 1
    signals: list[str] = []
    if cc.working_minutes_per_day > pc.working_minutes_per_day:
        signals.append(
            f"work day lengthened {pc.working_minutes_per_day}→{cc.working_minutes_per_day} min"
        )
    # NET working-week growth only: a net-zero swap (e.g. Mon-Fri -> Tue-Sat) adds a weekday but
    # loosens nothing, and flagging it as "gained working time" was a false positive (audit NEW-2)
    if len(cc.work_weekdays) > len(pc.work_weekdays):
        signals.append(f"working week grew {len(pc.work_weekdays)}→{len(cc.work_weekdays)} day(s)")
    removed_holidays = set(pc.holidays) - set(cc.holidays)
    if removed_holidays:
        signals.append(f"{len(removed_holidays)} holiday(s) removed")
    added_exceptions = set(cc.working_days) - set(pc.working_days)
    if added_exceptions:
        signals.append(f"{len(added_exceptions)} extra worked-day exception(s) added")
    if not signals:
        return []
    # what went the other way is said too: the reader is shown the trade, not half of it
    against: list[str] = []
    if cc.working_minutes_per_day < pc.working_minutes_per_day:
        against.append(
            f"work day shortened {pc.working_minutes_per_day}→{cc.working_minutes_per_day} min"
        )
    if len(cc.work_weekdays) < len(pc.work_weekdays):
        against.append(f"working week cut {len(pc.work_weekdays)}→{len(cc.work_weekdays)} day(s)")
    if added_holidays := set(cc.holidays) - set(pc.holidays):
        against.append(f"{len(added_holidays)} holiday(s) added")
    if against:
        signals.append("more than offsetting: " + ", ".join(against))
    cite = Citation(
        source_file=current_file, unique_id=0, task_name=f"project calendar '{cc.name}'"
    )
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_CALENDAR_LOOSENED",
            title="Project calendar gained working time since the prior version",
            detail="Available working time was increased ("
            + "; ".join(signals)
            + f"; {gained / 60:,.1f} more working hours in the weeks from {start.isoformat()} to "
            + (start + dt.timedelta(days=7 * until - 1)).isoformat()
            + (", taken back later" if until < len(balance) else "")
            + ") — adding working time can absorb a slip so the finish holds without any "
            "activity appearing late.",
            course_of_action="Confirm the calendar change reflects an authorized resourcing "
            "change (e.g. approved overtime), not working time added to mask a slip.",
            citations=(cite,),
        )
    ]


def _own_calendar(schedule: Schedule, task: Task) -> tuple[Calendar | None, bool]:
    """The calendar the activity is scheduled on, and whether that is the project's: most files
    name the project calendar on every activity. ``None`` where the activity names a calendar that
    the file does not hold: then nothing can be said about its hours."""
    uid = task.calendar_uid
    if uid is None or uid == schedule.calendar.uid:
        return schedule.calendar, True
    return next((c for c in schedule.calendars if c.uid == uid), None), False


def _task_calendars_loosened(
    prior: Schedule, current: Schedule, prior_cpm: CPMResult, current_cpm: CPMResult
) -> list[Finding]:
    """Incomplete activities whose OWN calendar holds more working time than before (ADR-0595).

    The twin of the project-calendar finding for one activity: on a round-the-clock calendar ten
    working days' work is done in a third of the days. It counts whether the activity was given
    another calendar or its calendar was given more hours. Activities on the project calendar in
    both versions are that finding's. The hours are counted over the weeks in which the activity is
    scheduled now, from the data date on: a holiday taken out in another year does nothing for it.
    An elapsed duration and a milestone use no working time at all."""
    prior_by_id = prior.tasks_by_id
    gains: dict[tuple[int, bool, int, bool, dt.date, dt.date], int] = {}
    told: list[str] = []
    citations: list[Citation] = []

    for cur in current.tasks:
        was = prior_by_id.get(cur.unique_id)
        if was is None or cur.is_complete:
            continue
        if any(
            t.is_summary or not t.is_active or t.duration_is_elapsed or not t.duration_minutes
            for t in (was, cur)
        ):
            continue
        (before, was_project), (after, is_project) = (
            _own_calendar(prior, was),
            _own_calendar(current, cur),
        )
        if before is None or after is None or (was_project and is_project):
            continue
        timing = current_cpm.timings.get(cur.unique_id)
        if timing is None:
            continue
        first, last = _dates_of(current, timing)
        if current.status_date is not None:
            first = max(first, current.status_date.date())
        behind = first > last  # unfinished, and left before the data date: when is not known
        key = (before.uid, was_project, after.uid, is_project, first, last)
        if key not in gains:
            hours = [
                len(c.work_weekdays) * c.working_minutes_per_day  # then a plain week has to do
                if behind
                else _calendar_minutes(c, first, last)
                for c in (before, after)
            ]
            gains[key] = hours[1] - hours[0]
        if gains[key] <= 0:
            continue
        citations.append(_cite(current.source_file, cur))
        names = [
            f"'{c.name}' ({c.working_minutes_per_day / 60:g} h x {len(c.work_weekdays)} days)"
            for c in (before, after)
        ]
        told.append(
            f"UID {cur.unique_id} '{cur.name}' "
            + (f"from {names[0]} to {names[1]}" if names[0] != names[1] else f"on {names[1]}")
            + f", {gains[key] / 60:,.1f} more working hours "
            + ("a week" if behind else "in the weeks it is scheduled in")
        )
    if not told:
        return []
    more = f"; +{len(told) - 6} more, all cited" if len(told) > 6 else ""
    rows_txt = "activity has" if len(told) == 1 else "activities have"
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_TASK_CALENDAR_LOOSENED",
            title=f"{len(told)} incomplete {rows_txt} more working time on their own calendar",
            detail="On longer hours the same duration takes fewer days. "
            f"{'; '.join(told[:6])}{more}.",
            course_of_action="Confirm that the crews really work the longer hours (approved "
            "overtime, a second shift), and that the calendar was not changed to hold a date.",
            citations=tuple(citations),
        )
    ]


def _leveling_reduced(prior: Schedule, current: Schedule, *, per_day: int) -> list[Finding]:
    """Incomplete activities with less leveling delay than before (ADR-0595).

    A leveling delay moves an activity without a link, a constraint or a duration to show for it.
    With less of it the activity starts earlier than it would have, which need not be earlier than
    before: of 62 on the operator's own files 31 start later, moved by something else. Leveling
    is run again at most updates (it changed on all 11 consecutive pairs of those files), so this
    is a LOW review item."""
    from schedule_forensics.engine.change_effects import _wd_text  # deferred: import cycle

    prior_by_id = prior.tasks_by_id
    told: list[str] = []
    citations: list[Citation] = []
    for cur in current.tasks:
        was = prior_by_id.get(cur.unique_id)
        if was is None or was.is_summary or cur.is_summary:
            continue
        # once it has started, a delay holds nothing back any more
        if cur.is_complete or cur.actual_start is not None or not (was.is_active and cur.is_active):
            continue
        # the task's own delay is elapsed time, a booking's is its crew's working time. A crew can
        # be booked twice on one activity and ids are dealt out anew, so the bookings are compared
        # as a whole, and only where there are as many as before
        own = was.leveling_delay_minutes - cur.leveling_delay_minutes
        booked = [sum(a.leveling_delay_minutes for a in t.resource_assignments) for t in (was, cur)]
        if len(was.resource_assignments) != len(cur.resource_assignments):
            booked = [0, 0]
        cut = booked[0] - booked[1]
        parts = []
        if own > 0 and cut >= 0:  # not where it only moved from the one to the other
            parts.append(
                f"{_wd_text(was.leveling_delay_minutes, 1440)} → "
                f"{_wd_text(cur.leveling_delay_minutes, 1440)} elapsed days"
            )
        if cut > 0 and own >= 0:
            parts.append(f"{_wd_text(cut, per_day)} wd less on its bookings")
        if parts:
            citations.append(_cite(current.source_file, cur))
            told.append(f"UID {cur.unique_id} '{cur.name}' {' and '.join(parts)}")
    if not told:
        return []
    more = f"; +{len(told) - 6} more, all cited" if len(told) > 6 else ""
    rows_txt = "activity had" if len(told) == 1 else "activities had"
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.LOW,
            metric_id="MANIP_LEVELING_REDUCED",
            title=f"{len(told)} incomplete {rows_txt} their leveling delay reduced",
            detail="A leveling delay holds an activity back without logic, so with less of it the "
            "activity can start earlier than its links, dates and duration explain. "
            f"{'; '.join(told[:6])}{more}.",
            course_of_action="Confirm that the schedule was leveled again and that the crews are "
            "free on the earlier dates, not that the delay was cleared to hold a finish.",
            citations=tuple(citations),
        )
    ]


def _budget_changes(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    cur_by_id: dict[int, Task],
    current_file: str | None,
) -> list[Finding]:
    """Activities whose BUDGET (baseline cost) changed (ADR-0595). Earned value is measured
    against it, so a budget raised on work that is done earns the difference on paper. 0 is what an
    activity without a budget holds, so a first budget, or one gone with its column, is no
    change of a budget."""
    told: list[str] = []
    citations: list[Citation] = []
    totals = [0.0, 0.0]
    for td in diff.changed_tasks:
        was = prior_by_id[td.unique_id].budgeted_cost
        now = cur_by_id[td.unique_id].budgeted_cost
        if not was or not now or round(was, 2) == round(now, 2):  # as printed, to the cent
            continue
        totals = [totals[0] + was, totals[1] + now]
        citations.append(_cite(current_file, cur_by_id[td.unique_id]))
        told.append(f"UID {td.unique_id} '{td.name}' {was:,.2f} → {now:,.2f}")
    if not told:
        return []
    more = f"; +{len(told) - 6} more, all cited" if len(told) > 6 else ""
    rows_txt = "activity had" if len(told) == 1 else "activities had"
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_BUDGET_CHANGE",
            title=f"{len(told)} {rows_txt} their budget (baseline cost) changed",
            detail=f"Together {totals[0]:,.2f} → {totals[1]:,.2f}. Earned value is measured "
            f"against the budget, so SPI, CPI and TCPI move with it. {'; '.join(told[:6])}{more}.",
            course_of_action="Confirm that each change follows an authorized re-baseline or budget "
            "transfer.",
            citations=tuple(citations),
        )
    ]


def _baseline_date_changes(
    diff: VersionDiff, cur_by_id: dict[int, Task], current_file: str | None
) -> list[Finding]:
    offenders: list[Citation] = []
    moves: list[str] = []  # per-activity magnitude (audit F4, ADR-0369): old → new + day delta
    for td in diff.changed_tasks:
        ds = td.changed("baseline_start")
        df = td.changed("baseline_finish")
        if ds is None and df is None:
            continue
        offenders.append(_cite(current_file, cur_by_id[td.unique_id]))
        for field_label, d in (("baseline start", ds), ("baseline finish", df)):
            if d is None:
                continue
            before, after = d.before, d.after
            if isinstance(before, dt.datetime) and isinstance(after, dt.datetime):
                delta = (after.date() - before.date()).days
                moves.append(
                    f"UID {td.unique_id} {field_label} {before.date().isoformat()} → "
                    f"{after.date().isoformat()} ({delta:+d} calendar days)"
                )
            elif isinstance(after, dt.datetime):
                moves.append(
                    f"UID {td.unique_id} {field_label} set to {after.date().isoformat()} "
                    "(was unset)"
                )
            elif isinstance(before, dt.datetime):
                moves.append(
                    f"UID {td.unique_id} {field_label} erased (was {before.date().isoformat()})"
                )
    if not offenders:
        return []
    # the finding previously stated the pattern with NO magnitude — FX-06's frozen finish named
    # UID 131 but showed neither the old/new dates nor the day delta (audit F4). Show the first
    # few movements verbatim; every affected activity is cited either way.
    shown = "; ".join(moves[:6])
    more = f"; +{len(moves) - 6} further movement(s), all cited" if len(moves) > 6 else ""
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.HIGH,
            metric_id="MANIP_BASELINE_CHANGE",
            title=f"{len(offenders)} activities had baseline dates changed (DECM 29I401a)",
            detail="Baseline start/finish dates moved between snapshots — re-baselining can "
            f"absorb variance so a slip never shows against the baseline. {shown}{more}.",
            course_of_action="Confirm each baseline change followed an authorized re-baseline, "
            "not an edit to mask schedule variance.",
            citations=tuple(offenders),
        )
    ]


def _actual_date_changes(
    diff: VersionDiff, cur_by_id: dict[int, Task], current_file: str | None
) -> list[Finding]:
    edited: list[Citation] = []
    erased: list[Citation] = []
    for td in diff.changed_tasks:
        for field in ("actual_start", "actual_finish"):
            delta = td.changed(field)
            if delta is None or delta.before is None:
                # a newly-set actual (None -> date) is normal progress, not manipulation
                continue
            # an EDITED actual (was a date, now a different date) is the 06A504* signal;
            # an ERASED actual (date -> None) un-statuses recorded progress — the classic
            # history rewrite — and is at least as suspect.
            bucket = edited if delta.after is not None else erased
            bucket.append(_cite(current_file, cur_by_id[td.unique_id]))
            break
    out: list[Finding] = []
    if edited:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.HIGH,
                metric_id="MANIP_ACTUAL_CHANGE",
                title=f"{len(edited)} activities had a previously-reported actual date changed",
                detail="An actual start/finish reported in the prior snapshot was changed in "
                "this one (DECM 06A504a/b) — recorded history should not move.",
                course_of_action="Investigate why a recorded actual date changed; confirm it "
                "was a correction with basis, not a rewrite of progress history.",
                citations=tuple(edited),
            )
        )
    if erased:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.HIGH,
                metric_id="MANIP_ACTUAL_ERASED",
                title=f"{len(erased)} activities had a previously-reported actual date erased",
                detail="An actual start/finish reported in the prior snapshot is gone in this "
                "one — progress was rolled back, which recorded history should never do.",
                course_of_action="Investigate why recorded progress was un-statused; confirm a "
                "legitimate correction (e.g. a mis-keyed actual), not a slip being hidden by "
                "re-opening completed work.",
                citations=tuple(erased),
            )
        )
    return out


def _added_logic(
    diff: VersionDiff, cur_by_id: dict[int, Task], current_file: str | None, *, per_day: int = 480
) -> list[Finding]:
    """New relationships added since the prior version (operator 2026-07-09, ADR-0176).

    Added logic is often a legitimate repair (closing an open end), but it can also
    re-sequence work — a new predecessor can push a competing chain off the critical path or
    re-route float. Emitted as a LOW review signal (the benign explanation is common), cited
    to the successor of each added link, so the analyst sees every network change."""
    if not diff.added_links:
        return []
    seen: dict[int, Citation] = {}
    for pred, succ, _type, _lag in diff.added_links:
        task = cur_by_id.get(succ) or cur_by_id.get(pred)
        if task is not None and task.unique_id not in seen:
            seen[task.unique_id] = _cite(current_file, task)
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.LOW,
            metric_id="MANIP_ADDED_LOGIC",
            title=f"{len(diff.added_links)} logic links added since the prior version",
            detail=f"{len(diff.added_links)} relationships exist now that were not in the prior "
            "version — added logic can re-sequence work, re-route float, or push a competing "
            f"chain off the critical path. Added: {_link_list(diff.added_links, per_day)}.",
            course_of_action="Confirm each added relationship models real execution logic "
            "(e.g. an open end being repaired), not a re-sequencing that manufactures float "
            "or moves criticality.",
            citations=tuple(seen.values()),
        )
    ]


def _cost_changes(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    cur_by_id: dict[int, Task],
    current_file: str | None,
) -> list[Finding]:
    """Cost-value changes between snapshots (operator 2026-07-09, ADR-0176).

    Two distinct signals: TOTAL cost changes (the plan's cost moved — MEDIUM review), and
    ACTUAL cost DECREASES (recorded expenditure was rolled back — HIGH, recorded history
    should not shrink). Actual-cost increases are normal statusing and are not flagged.
    Leaf sets verified UID-exact vs the Fuse Forensic Analysis Total-Cost / Actual-Cost
    sheets on the Hard_File_updated series."""
    total_changed: list[Citation] = []
    up = down = 0
    actual_down: list[Citation] = []
    for td in diff.changed_tasks:
        cur = cur_by_id.get(td.unique_id)
        prior = prior_by_id.get(td.unique_id)
        if cur is None or prior is None:
            continue
        # BOTH snapshots must carry the figure before a direction is asserted (audit 2026-07-29,
        # CC-02). ``cost`` / ``actual_cost`` are ``float | None`` where None means "the source did
        # not provide it" (model/task.py:134-135) — never 0. The previous ``or 0.0`` read an absent
        # value as zero, so an export that simply dropped its cost column produced a HIGH
        # "recorded actual cost reduced" finding, indistinguishable from a real rollback. A
        # present→absent transition is a data-availability change, not a cost movement, and this
        # module only ever speaks with the underlying delta attached.
        pc, cc = prior.cost, cur.cost
        if td.changed("cost") is not None and pc is not None and cc is not None:
            total_changed.append(_cite(current_file, cur))
            if cc > pc:
                up += 1
            else:
                down += 1
        pac, cac = prior.actual_cost, cur.actual_cost
        if (
            td.changed("actual_cost") is not None
            and pac is not None
            and cac is not None
            and cac < pac
        ):
            actual_down.append(_cite(current_file, cur))
    out: list[Finding] = []
    if total_changed:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.MEDIUM,
                metric_id="MANIP_COST_CHANGE",
                title=f"{len(total_changed)} activities had their total cost changed",
                detail=f"Total cost moved on {len(total_changed)} activities since the prior "
                f"version ({up} increased, {down} decreased) — cost shifted between activities "
                "can mask an overrun or re-profile budget without an authorized change.",
                course_of_action="Confirm each cost change traces to an authorized budget "
                "change (a BCR/PCR), not a re-profile to absorb an overrun.",
                citations=tuple(total_changed),
            )
        )
    if actual_down:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.HIGH,
                metric_id="MANIP_ACTUAL_COST_ERASED",
                title=f"{len(actual_down)} activities had recorded actual cost reduced",
                detail="Actual (recorded) cost DECREASED since the prior version — recorded "
                "expenditure should only grow as work is performed; a reduction rewrites the "
                "cost history.",
                course_of_action="Investigate each actual-cost reduction; confirm a documented "
                "accounting correction, not expenditure being hidden or moved.",
                citations=tuple(actual_down),
            )
        )
    return out


def _work_changes(
    diff: VersionDiff,
    prior_by_id: dict[int, Task],
    cur_by_id: dict[int, Task],
    current_file: str | None,
) -> list[Finding]:
    """Work (effort) changes between snapshots (operator 2026-07-09, ADR-0176).

    TOTAL work changes on incomplete activities are a MEDIUM review signal (scope/effort
    re-profiled); ACTUAL work DECREASES are HIGH (performed effort rolled back). Actual-work
    increases are normal statusing. Leaf sets verified UID-exact vs the Fuse Total-Work /
    Actual-Work forensic sheets."""
    plan_changed: list[Citation] = []
    up = down = 0
    actual_down: list[Citation] = []
    for td in diff.changed_tasks:
        cur = cur_by_id.get(td.unique_id)
        prior = prior_by_id.get(td.unique_id)
        if cur is None or prior is None:
            continue
        # Both-present rule, as in :func:`_cost_changes` (audit 2026-07-29, CC-02).
        # ``work_minutes`` / ``actual_work_minutes`` are ``int | None`` with None meaning "not
        # provided" (model/task.py:77-78); reading that as 0 turned a dropped export column into a
        # HIGH "recorded actual work reduced" accusation.
        pw, cw = prior.work_minutes, cur.work_minutes
        if (
            td.changed("work_minutes") is not None
            and cur.percent_complete < 100.0
            and pw is not None
            and cw is not None
        ):
            plan_changed.append(_cite(current_file, cur))
            if cw > pw:
                up += 1
            else:
                down += 1
        paw, caw = prior.actual_work_minutes, cur.actual_work_minutes
        if (
            td.changed("actual_work_minutes") is not None
            and paw is not None
            and caw is not None
            and caw < paw
        ):
            actual_down.append(_cite(current_file, cur))
    out: list[Finding] = []
    if plan_changed:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.MEDIUM,
                metric_id="MANIP_WORK_CHANGE",
                title=f"{len(plan_changed)} incomplete activities had their total work changed",
                detail=f"Planned work (effort) moved on {len(plan_changed)} still-incomplete "
                f"activities ({up} increased, {down} decreased) — cutting remaining effort is "
                "the work-side twin of duration compression: the finish holds while the "
                "content quietly shrinks.",
                course_of_action="Confirm each work change reflects an authorized scope/"
                "estimate change with basis, not effort trimmed to hold a date.",
                citations=tuple(plan_changed),
            )
        )
    if actual_down:
        out.append(
            Finding(
                category=Category.CONCERN,
                severity=Severity.HIGH,
                metric_id="MANIP_ACTUAL_WORK_ERASED",
                title=f"{len(actual_down)} activities had recorded actual work reduced",
                detail="Actual (performed) work DECREASED since the prior version — performed "
                "effort should only accumulate; a reduction un-records progress history.",
                course_of_action="Investigate each actual-work reduction; confirm a documented "
                "statusing correction, not progress being rolled back to re-open work.",
                citations=tuple(actual_down),
            )
        )
    return out


@dataclass(frozen=True)
class AssignmentChange:
    """One (task, resource) booking change between two snapshots (the Fuse 'Resources' row).

    ``kind`` is ``added`` / ``removed`` (membership) or ``remaining_work`` (the booking stayed
    but its remaining work moved — usually statusing). Work figures are working minutes."""

    task_uid: int
    resource: str
    kind: str
    before_minutes: int | None
    after_minutes: int | None
    #: True when the assignment's TOTAL booked work also changed — a plan edit, not statusing.
    total_work_changed: bool = False


def _resource_names(schedule: Schedule) -> dict[int, str]:
    return {r.unique_id: r.name.strip() for r in schedule.resources}


def _assignment_map(
    schedule: Schedule, who: Mapping[int, str]
) -> dict[tuple[int, str], tuple[int, int | None]]:
    """(task_uid, who is booked) → (total work, remaining work), leaf tasks only."""
    out: dict[tuple[int, str], tuple[int, int | None]] = {}
    for t in schedule.tasks:
        if t.is_summary:  # rollups (incl. the project summary) — Fuse excludes them too
            continue
        for a in t.resource_assignments:
            key = (t.unique_id, who.get(a.resource_id, f"UID {a.resource_id}"))
            prev_work, prev_rem = out.get(key, (0, None))
            rem = a.remaining_work_minutes
            merged_rem = prev_rem if rem is None else (rem if prev_rem is None else prev_rem + rem)
            out[key] = (prev_work + a.work_minutes, merged_rem)
    return out


def _booking_rows(
    prior: Schedule, current: Schedule, was: Mapping[int, str], now: Mapping[int, str]
) -> list[AssignmentChange]:
    pa, ca = _assignment_map(prior, was), _assignment_map(current, now)
    rows: list[AssignmentChange] = []
    for key in sorted(set(pa) | set(ca), key=lambda k: (k[0], k[1])):
        before = pa.get(key)
        after = ca.get(key)
        if before is None or after is None:
            rows.append(
                AssignmentChange(
                    task_uid=key[0],
                    resource=key[1],
                    kind="added" if before is None else "removed",
                    before_minutes=None if before is None else before[1],
                    after_minutes=None if after is None else after[1],
                    total_work_changed=True,
                )
            )
        elif (before[1] or 0) != (after[1] or 0):
            rows.append(
                AssignmentChange(
                    task_uid=key[0],
                    resource=key[1],
                    kind="remaining_work",
                    before_minutes=before[1],
                    after_minutes=after[1],
                    total_work_changed=before[0] != after[0],
                )
            )
    return rows


def _bookings_compared(
    prior: Schedule, current: Schedule
) -> tuple[tuple[AssignmentChange, ...], dict[int, tuple[str, str]]]:
    """The booking changes, and the resources that only changed their name: id → (was, is).

    What says that a booking is still the same crew's, the name or the resource's UniqueID?
    Fuse matches by name, and a file whose ids were dealt out anew can be matched no other way. But
    a crew that is renamed keeps its id, and by name it reads as one crew taken off and another put
    on. So both readings are made, and the one that leaves fewer bookings changed is taken, the
    name's where they agree (ADR-0596). Only where the ids can be trusted, though: once a name that
    both files know sits under another id, or an id has gone from a crew to a material, the ids were
    dealt out anew, and "nothing was edited" would cover two crews that changed places."""
    was, now = _resource_names(prior), _resource_names(current)
    by_name = _booking_rows(prior, current, was, now)
    holders: tuple[dict[str, set[int]], dict[str, set[int]]] = ({}, {})
    for ids, names in zip(holders, (was, now), strict=True):
        for uid, name in names.items():
            ids.setdefault(name.casefold(), set()).add(uid)
    moved = any(holders[0][n].isdisjoint(holders[1][n]) for n in set(holders[0]) & set(holders[1]))
    kinds = [{r.unique_id: r.type for r in s.resources} for s in (prior, current)]
    if moved or any(kinds[0][uid] is not kinds[1][uid] for uid in set(kinds[0]) & set(kinds[1])):
        return tuple(by_name), {}
    label = {uid: f"{(was | now)[uid]}\0{uid}" for uid in was | now}
    by_id = _booking_rows(prior, current, label, label)
    if len(by_id) >= len(by_name):
        return tuple(by_name), {}
    booked = {a.resource_id for t in current.tasks for a in t.resource_assignments}
    renamed = {
        uid: (was[uid], now[uid])
        for uid in sorted(set(was) & set(now) & booked)
        if was[uid].casefold() != now[uid].casefold()
    }
    return tuple(replace(r, resource=r.resource.split("\0")[0]) for r in by_id), renamed


def assignment_change_rows(prior: Schedule, current: Schedule) -> tuple[AssignmentChange, ...]:
    """Per-(task, resource) booking changes prior → current — the Fuse-parity tracker.

    A row exists when the assignment appeared/disappeared or its REMAINING work changed —
    verified row-exact vs the Fuse Forensic Analysis 'Resources' sheets on the operator's
    Hard_File_updated series (32 and 17 rows), which follow exactly this rule (Fuse likewise
    excludes the project summary's budget-resource rows). ``total_work_changed`` separates
    plan edits (re-booked effort / membership) from pure statusing (remaining work burned
    down by progress). A resource that was only renamed changed no booking (ADR-0596)."""
    return _bookings_compared(prior, current)[0]


def _renamed_resources(
    current: Schedule, renamed: dict[int, tuple[str, str]]
) -> tuple[str, tuple[Citation, ...]]:
    """The renames in words, and the activities the renamed resources are booked on."""
    told: list[str] = []
    seen: dict[int, Citation] = {}
    for uid, (was, now) in renamed.items():
        on = [
            t
            for t in current.tasks
            if not t.is_summary and any(a.resource_id == uid for a in t.resource_assignments)
        ]
        told.append(
            f"resource {uid} '{was}' is called '{now}' now, on {len(on)} "
            f"activit{'y' if len(on) == 1 else 'ies'}"
        )
        seen.update({t.unique_id: _cite(current.source_file, t) for t in on})
    more = f"; +{len(told) - 6} more" if len(told) > 6 else ""
    return "; ".join(told[:6]) + more, tuple(seen.values())


def _resource_assignment_edits(
    prior: Schedule, current: Schedule, current_file: str | None
) -> list[Finding]:
    """Resource-assignment PLAN edits between snapshots (operator 2026-07-09, ADR-0176).

    Fires on membership changes (a resource added to / removed from a task) and on bookings
    whose TOTAL work moved — the plan edits. Rows whose remaining work simply burned down
    with progress are statusing, disclosed in the detail but never flagged as manipulation."""
    rows, renamed = _bookings_compared(prior, current)
    plan_rows = [r for r in rows if r.kind in ("added", "removed") or r.total_work_changed]
    names, on_them = _renamed_resources(current, renamed)
    if not plan_rows and on_them:
        # a name typed over is also how one crew is put in another's place: said, not accused
        count = len(renamed)
        return [
            Finding(
                category=Category.CONCERN,
                severity=Severity.LOW,
                metric_id="MANIP_RESOURCE_CHANGE",
                title=f"{count} resource{'s' if count != 1 else ''} renamed, bookings unchanged",
                detail=f"No booking was edited: {names}.",
                course_of_action="Confirm that it is the same crew under another name, and not "
                "another crew typed over it.",
                citations=on_them,
            )
        ]
    if not plan_rows:
        return []
    # MAN-03 (ADR-0467): a remaining-work row with NO figure on one side is a column that
    # appeared or vanished between the two exports, not work burned down — the two are told apart
    plan_keys = {(r.task_uid, r.resource) for r in plan_rows}
    other = [r for r in rows if (r.task_uid, r.resource) not in plan_keys]
    burned = sum(1 for r in other if r.before_minutes is not None and r.after_minutes is not None)
    figure_moved = len(other) - burned
    added = sum(1 for r in plan_rows if r.kind == "added")
    removed = sum(1 for r in plan_rows if r.kind == "removed")
    rebooked = len(plan_rows) - added - removed
    cur_by_id = current.tasks_by_id
    prior_by_id = prior.tasks_by_id
    seen: dict[int, Citation] = {}
    gone = 0
    for r in plan_rows:
        if r.task_uid in seen:
            continue
        task = cur_by_id.get(r.task_uid)
        if task is not None:
            seen[r.task_uid] = _cite(current_file, task)
            continue
        # MAN-02 (ADR-0467): a booking whose activity exists only in the PRIOR version (deleted
        # since) is cited to the file the activity is IN, never to one it is absent from
        task = prior_by_id.get(r.task_uid)
        if task is not None:
            seen[r.task_uid] = _cite(prior.source_file, task)
            gone += 1
    detail = (
        f"{len(plan_rows)} resource bookings were edited since the prior version "
        f"({added} added, {removed} removed, {rebooked} re-booked effort) — moving resources "
        "off work, or cutting a booking's effort, holds the plan's shape while its capacity "
        "to execute quietly changes."
    )
    if gone:
        detail += (
            f" ({gone} of the edited activities are absent from the current version — their "
            "bookings are cited from the prior file.)"
        )
    if burned:
        detail += (
            f" (A further {burned} booking(s) only burned down remaining work with "
            "progress — normal statusing, not counted here.)"
        )
    if figure_moved:
        detail += (
            f" ({figure_moved} booking(s) gained or lost a remaining-work figure between the two "
            "exports — a column change, not a work change.)"
        )
    if names:
        detail += f" (Renamed, which is no edit of a booking: {names}.)"
    return [
        Finding(
            category=Category.CONCERN,
            severity=Severity.MEDIUM,
            metric_id="MANIP_RESOURCE_CHANGE",
            title=f"{len(plan_rows)} resource bookings edited since the prior version",
            detail=detail,
            course_of_action="Confirm each booking edit reflects an authorized resourcing "
            "decision, not capacity quietly removed from (or shuffled between) activities "
            "to make a date hold on paper.",
            citations=tuple(seen.values()),
        )
    ]


@dataclass(frozen=True)
class TrendPoint:
    """One snapshot's headline numbers for the multi-version CPM/progress trend (§6.D)."""

    version_index: int
    source_file: str | None
    status_date: dt.datetime | None
    project_finish: dt.datetime
    completed: int
    in_progress: int
    critical: int


def trend_across_versions(
    schedules: Sequence[Schedule], cpms: Sequence[CPMResult] | None = None
) -> tuple[TrendPoint, ...]:
    """Per-version CPM finish + completion/criticality counts across an ordered series (≤10).

    Versions are taken in the order given (chronological by status date is the caller's
    responsibility). ``cpms`` (parallel to ``schedules``) avoids re-solving networks the
    caller already has. Drives the §6.D CPM-trend story and the dashboard trend charts.
    """
    if cpms is not None and len(cpms) != len(schedules):
        raise ValueError("cpms must parallel schedules")
    points: list[TrendPoint] = []
    for idx, schedule in enumerate(schedules):
        cpm = cpms[idx] if cpms is not None else compute_cpm(schedule)
        finish = offset_to_datetime(schedule.project_start, cpm.project_finish, schedule.calendar)
        leaves = [t for t in schedule.tasks if not t.is_summary]
        completed = sum(1 for t in leaves if t.percent_complete >= 100.0)
        in_progress = sum(1 for t in leaves if 0.0 < t.percent_complete < 100.0)
        critical = len(_critical_incomplete(schedule, cpm))
        points.append(
            TrendPoint(
                version_index=idx,
                source_file=schedule.source_file,
                status_date=schedule.status_date,
                project_finish=finish,
                completed=completed,
                in_progress=in_progress,
                critical=critical,
            )
        )
    return tuple(points)
