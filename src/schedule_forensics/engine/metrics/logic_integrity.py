"""Logic-integrity checks — out-of-sequence progress and redundant logic links.

Two deterministic, forensically central schedule-construction checks the tool did not already
carry, computed from fields the model already has (relationships + actuals). Parity-isolated
lightweight dataclasses (NOT ``MetricResult``) — kept out of the Fuse-parity ribbon and the
gate-locked DCMA audit so they can never disturb either, exactly like ``health_extra``.

* **Out-of-sequence logic** — a finish-to-start successor that *recorded progress* before its
  predecessor finished: ``successor.actual_start`` precedes ``predecessor.actual_finish`` (or the
  predecessor has no recorded finish at all while the successor has already started). A LEAD on the
  link is part of the logic: a successor that started no earlier than its lead allows did what the
  link says (ADR-0596). Restricted to
  FS links, where the rule is unambiguous (the dominant link type). This is the classic "broken
  logic / status override" signature: the team worked the network in an order the logic forbids.
* **Redundant logic** — a direct link ``A → C`` when a longer path ``A → … → C`` (length ≥ 2)
  already guarantees at least what the link asks for, whatever the durations turn out to be, so the
  direct link constrains nothing the network did not already imply. A path that merely EXISTS is
  not enough (ADR-0594): beside ``A → B → C`` a direct FS + 20 days can be what drives C, and a
  path of start-to-start links says nothing about A's finish. Nor does a path through an activity
  that stands on a date of its own, or that started without waiting, hold anything back. Redundant
  links clutter the logic, mask the true driving path, and are a common padding artifact. Only
  well-defined on an acyclic network, so it is reported as *not evaluated* on a cyclic graph (CPM
  would already refuse such a schedule) or on a network too large to close transitively in bounded
  time.

Sources: NASA Schedule Management Handbook Fig. 6-9 (improper / redundant logic, pp.170-172);
assessment Deck-1 slides 58-72 (Acumen metric-library names / definitions).
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Iterator
from dataclasses import dataclass

from schedule_forensics.engine.cpm import datetime_to_offset, is_recorded_complete
from schedule_forensics.engine.metrics._common import minutes_worked_between, non_summary
from schedule_forensics.model.calendar import Calendar
from schedule_forensics.model.relationship import Relationship, RelationshipType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import Task

#: cap the offender list carried to the UI (the activity / relationship grid is the full record)
_OFFENDER_CAP = 50
#: redundant-logic needs the transitive closure (O(V·E)); skip beyond these to bound runtime
_REDUNDANT_MAX_TASKS = 4000
_REDUNDANT_MAX_EDGES = 12000
#: and beyond this many activities visited while links are weighed against other paths (about three
#: seconds; the Large Test Files take under 10,000)
_WEIGHING_BUDGET = 400_000


@dataclass(frozen=True)
class LogicCheck:
    """One logic-integrity check: how many offend, which links (capped), and why it matters.

    ``offenders`` are human-readable directed-edge descriptors (``"pred→succ"``), already sorted.
    ``evaluated`` is ``False`` when the check was deliberately skipped (e.g. redundant logic on a
    cyclic or oversize network); ``count`` / ``population`` are then ``0`` and ``description`` says
    why. ``offender_uids`` are the raw activity UniqueIDs behind the offenders (for a UID-keyed
    drill-down, e.g. the Assessment-Scorecard ribbon); default empty for checks that don't surface
    them.
    """

    key: str
    label: str
    count: int
    population: int
    offenders: tuple[str, ...]
    description: str
    evaluated: bool = True
    offender_uids: tuple[int, ...] = ()
    #: What ``population`` counts — the UI's "of N <unit>" suffix must not call an
    #: activity-scoped population "links" (the dangling checks count activities).
    population_unit: str = "link(s)"


@dataclass(frozen=True)
class LogicIntegrity:
    """The full set of logic-integrity checks for one schedule."""

    checks: tuple[LogicCheck, ...]


def _topo_order(nodes: set[int], adj: dict[int, set[int]]) -> tuple[list[int], bool]:
    """Kahn topological order over ``adj`` (pred → succ). Returns ``(order, has_cycle)``.

    ``order`` lists every node with predecessors before successors; ``has_cycle`` is ``True`` when
    the network cannot be fully ordered (a cycle remains), in which case ``order`` is partial.
    """
    indeg: dict[int, int] = dict.fromkeys(nodes, 0)
    for src in adj:
        for dst in adj[src]:
            indeg[dst] += 1
    queue = sorted(n for n in nodes if indeg[n] == 0)
    order: list[int] = []
    while queue:
        node = queue.pop()
        order.append(node)
        new_ready: list[int] = []
        for dst in adj.get(node, ()):
            indeg[dst] -= 1
            if indeg[dst] == 0:
                new_ready.append(dst)
        if new_ready:
            queue.extend(sorted(new_ready))
            queue.sort()
    return order, len(order) != len(nodes)


def _within_lead(
    schedule: Schedule, lag: int, pred: Task, started: dt.datetime, own: Calendar | None
) -> bool:
    """Did the successor start no earlier than the link's lead allows? The lead is working time of
    the successor's calendar. Where the predecessor is still running it is counted to the finish
    the file forecasts, and that is never before the data date: a forecast left behind says that
    nobody moved it, not that the work was done. Between two instants on which that calendar does
    not work at all, the clock decides."""
    finish = pred.actual_finish
    if finish is None:
        if pred.finish is None:
            return False
        finish = max(pred.finish, schedule.status_date or pred.finish)
    if started >= finish:
        return True
    ahead = minutes_worked_between(schedule, own or schedule.calendar, started, finish)
    return (ahead or (finish - started).total_seconds() / 60) <= -lag


def _out_of_sequence(schedule: Schedule, ns_ids: set[int]) -> LogicCheck:
    """FS successors that started before their predecessor finished (out-of-sequence progress)."""
    by_id = schedule.tasks_by_id
    calendars = {c.uid: c for c in schedule.calendars}
    fs_links = 0
    offenders: list[tuple[int, int]] = []
    for r in schedule.relationships:
        if r.type != RelationshipType.FS:
            continue
        if r.predecessor_id not in ns_ids or r.successor_id not in ns_ids:
            continue
        fs_links += 1
        pred = by_id[r.predecessor_id]
        succ = by_id[r.successor_id]
        own = calendars.get(succ.calendar_uid) if succ.calendar_uid is not None else None
        # only progressed work can be out of sequence: the successor must have actually started
        if succ.actual_start is None:
            continue
        lead = r.lag_minutes < 0
        if lead and _within_lead(schedule, r.lag_minutes, pred, succ.actual_start, own):
            continue
        # violated if the predecessor has no recorded finish, or finished after the successor began
        if pred.actual_finish is None or succ.actual_start < pred.actual_finish:
            offenders.append((r.predecessor_id, r.successor_id))
    offenders.sort()
    # the raw activity UIDs behind the offending edges (both endpoints), sorted + deduplicated +
    # capped — so a scorecard/ribbon can drill from an out-of-sequence FAIL into the activities.
    offender_uids = tuple(sorted({u for pair in offenders for u in pair})[:_OFFENDER_CAP])
    return LogicCheck(
        key="out_of_sequence",
        label="Out-of-sequence logic (FS)",
        count=len(offenders),
        population=fs_links,
        offenders=tuple(f"{p}→{s}" for p, s in offenders[:_OFFENDER_CAP]),
        description=(
            "Finish-to-start successors that recorded progress before their predecessor finished "
            "(the successor's actual start precedes the predecessor's actual finish, or the "
            "predecessor has no recorded finish while the successor has already started) — work "
            "done in an order the logic forbids, a status-override / broken-logic signature. A "
            "start that the link's own lead allows is in sequence."
        ),
        offender_uids=offender_uids,
    )


#: a bound that no path provides
_NO_BOUND = float("-inf")
_NOTHING = (_NO_BOUND, _NO_BOUND)


def _bits(mask: int) -> Iterator[int]:
    """The positions set in ``mask``, lowest first."""
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


class _Paths:
    """Who can be reached from whom over ``links``, as bit masks over the topological ``order`` (no
    recursion, so a long chain can't overflow the stack)."""

    def __init__(self, order: list[int], links: list[Relationship]) -> None:
        self.order = order
        self.at = {node: n for n, node in enumerate(order)}
        self.preds: dict[int, list[Relationship]] = {}
        nexts: tuple[list[int], list[int]] = ([0] * len(order), [0] * len(order))
        for r in links:
            self.preds.setdefault(r.successor_id, []).append(r)
            bit = 1 << self.at[r.successor_id]
            nexts[0][self.at[r.predecessor_id]] |= bit
            if r.type is RelationshipType.FS and r.lag_minutes >= 0:
                nexts[1][self.at[r.predecessor_id]] |= bit
        #: per activity: everything after it, over all links and over plain finish-to-start ones,
        #: and what of it is reached in two steps or more
        self.after: tuple[list[int], list[int]] = ([0] * len(order), [0] * len(order))
        self.beyond: tuple[list[int], list[int]] = ([0] * len(order), [0] * len(order))
        for after, beyond, step in zip(self.after, self.beyond, nexts, strict=True):
            for n in reversed(range(len(order))):
                for m in _bits(step[n]):
                    beyond[n] |= after[m]
                after[n] = beyond[n] | step[n]
        self.before = [0] * len(order)
        for n in range(len(order)):
            for m in _bits(nexts[0][n]):
                self.before[m] |= self.before[n] | 1 << n

    def another(self, a: int, c: int, *, plain: bool = False) -> bool:
        """Is there a path from ``a`` to ``c`` beside the direct one?"""
        return bool(self.beyond[plain][self.at[a]] >> self.at[c] & 1)

    def between(self, a: int, ends: list[int]) -> list[int]:
        """The activities on any path from ``a`` to one of the ``ends``, and these, in order."""
        mask = 0
        for c in ends:
            mask |= self.before[self.at[c]] | 1 << self.at[c]
        return [self.order[n] for n in _bits(self.after[0][self.at[a]] & mask)]


def _implied_without(
    source: int,
    between: list[int],
    preds: dict[int, list[Relationship]],
    *,
    from_finish: bool,
) -> dict[int, tuple[float, float]]:
    """For the activities ``between``, in topological order: how long after ``source``'s start (or
    its finish) each must start and finish, in lag minutes, by the logic WITHOUT the direct links
    ``source → C``. Durations count as 0, the least they can be, so what is implied here is implied
    for every duration; a lead (a negative lag) takes away from it."""
    reach: dict[int, tuple[float, float]] = {source: (_NO_BOUND if from_finish else 0.0, 0.0)}
    bound: dict[int, tuple[float, float]] = {}
    for node in between:
        # [through the direct links, through every other]: start and finish
        starts, finishes = [_NO_BOUND, _NO_BOUND], [_NO_BOUND, _NO_BOUND]
        for r in preds.get(node, ()):
            if r.predecessor_id not in reach:
                continue
            start, finish = reach[r.predecessor_id]
            from_start = r.type in (RelationshipType.SS, RelationshipType.SF)
            ends = starts if r.type in (RelationshipType.FS, RelationshipType.SS) else finishes
            other = int(r.predecessor_id != source)
            ends[other] = max(ends[other], (start if from_start else finish) + r.lag_minutes)
        start, finish = max(starts), max(*finishes, *starts)
        if finish > _NO_BOUND:
            reach[node] = (start, finish)
        if max(starts[1], finishes[1]) > _NO_BOUND:
            bound[node] = (starts[1], max(finishes[1], starts[1]))
    return bound


def _is_implied(
    link: Relationship, from_start: tuple[float, float], from_finish: tuple[float, float]
) -> bool:
    """Do the other paths hold the successor back at least as far as ``link`` does? The two pairs
    are :func:`_implied_without`'s bounds on it, counted from the predecessor's start and finish."""
    leaves_start = link.type in (RelationshipType.SS, RelationshipType.SF)
    start, finish = from_start if leaves_start else from_finish
    enters_start = link.type in (RelationshipType.FS, RelationshipType.SS)
    return (start if enters_start else finish) >= link.lag_minutes


def _under_way(task: Task) -> bool:
    return bool(task.actual_start or task.actual_finish or task.percent_complete > 0)


def _as_they_hold(schedule: Schedule, links: list[Relationship]) -> list[Relationship]:
    """The links that really place their successor, as they do it.

    An activity that is scheduled by hand or must start or finish on a date stands there, whatever
    comes before it. One that is finished stands where the record says: only a predecessor that it
    did wait for, by the recorded dates, is where the link says. One that is under way and started
    without waiting is not held at its start any more, but its rest still waits: such a link holds
    its FINISH, unless a must date does."""
    by_id, start, calendar = schedule.tasks_by_id, schedule.project_start, schedule.calendar

    def waited(link: Relationship, pred: Task, succ: Task) -> bool:
        leaves_start = link.type in (RelationshipType.SS, RelationshipType.SF)
        enters_start = link.type in (RelationshipType.FS, RelationshipType.SS)
        came = pred.actual_start if leaves_start else pred.actual_finish
        went = succ.actual_start if enters_start else succ.actual_finish
        if came is None or went is None:
            return False
        if link.lag_minutes == 0:
            return went >= came
        gap = datetime_to_offset(start, went, calendar) - datetime_to_offset(start, came, calendar)
        return gap >= link.lag_minutes

    out: list[Relationship] = []
    for link in links:
        pred, succ = by_id[link.predecessor_id], by_id[link.successor_id]
        if not _under_way(succ):
            if not (succ.is_manual or succ.has_mandatory_constraint):
                out.append(link)
        elif waited(link, pred, succ):
            out.append(link)
        elif not (is_recorded_complete(succ) or succ.has_mandatory_constraint):
            at_finish = _AT_THE_FINISH.get(link.type, link.type)
            out.append(link.model_copy(update={"type": at_finish}))
    return out


#: a link into the start, holding the finish instead
_AT_THE_FINISH = {
    RelationshipType.FS: RelationshipType.FF,
    RelationshipType.SS: RelationshipType.SF,
}


def _redundant_logic(
    ns_ids: set[int], links: list[Relationship], holding_links: list[Relationship], moved: set[int]
) -> LogicCheck:
    """Direct links ``A→C`` made superfluous by a longer path ``A→…→C`` (length ≥ 2) that already
    guarantees at least as much. Two activities tied by several direct links count once, and only
    when every one of those links is superfluous. Such a path runs over the ``holding_links``
    (:func:`_as_they_hold`), but for a successor whose dates no link moves any more (not in
    ``moved``) the logic is read as drawn."""
    edges = [(r.predecessor_id, r.successor_id) for r in links]
    desc_text = (
        "Direct links made superfluous because a longer path between the same two activities "
        "already guarantees at least the same dates, by its link types and lags and whatever the "
        "durations are, so the link constrains nothing the network did not already imply. A path "
        "through an activity that stands on a date of its own (a must date, scheduled by hand, or "
        "finished without waiting for its predecessor) guarantees nothing and does not count. "
        "Redundant logic clutters the model and masks the true driving path (Handbook Fig. 6-9)."
    )

    def _skipped(reason: str) -> LogicCheck:
        return LogicCheck(
            key="redundant_logic",
            label="Redundant logic links",
            count=0,
            population=0,
            offenders=(),
            description=f"{desc_text} Not evaluated: {reason}.",
            evaluated=False,
        )

    # distinct directed edges (parallel duplicates collapse to one for reachability)
    adj: dict[int, set[int]] = {}
    for a, c in edges:
        adj.setdefault(a, set()).add(c)
    distinct_edges = sum(len(s) for s in adj.values())

    if len(ns_ids) > _REDUNDANT_MAX_TASKS or distinct_edges > _REDUNDANT_MAX_EDGES:
        return _skipped("network too large to close transitively in bounded time")

    order, has_cycle = _topo_order(ns_ids, adj)
    if has_cycle:
        return _skipped("the network contains a logic cycle; resolve it first")

    drawn = _Paths(order, links)
    holding = _Paths(order, holding_links)
    direct: dict[tuple[int, int], list[Relationship]] = {}
    for r in links:
        direct.setdefault((r.predecessor_id, r.successor_id), []).append(r)

    offenders: list[tuple[int, int]] = []
    spent = 0
    for a, succs in adj.items():
        for paths, ends in (
            (holding, [c for c in succs if c in moved]),
            (drawn, [c for c in succs if c not in moved]),
        ):
            # most links are settled without weighing: no other path at all, or one of plain
            # finish-to-start links, which guarantees every link that has no lag of its own
            weighed: list[int] = []
            for c in ends:
                if not paths.another(a, c):
                    continue
                if paths.another(a, c, plain=True) and all(
                    r.lag_minutes <= 0 for r in direct[(a, c)]
                ):
                    offenders.append((a, c))
                else:
                    weighed.append(c)
            if not weighed:
                continue
            between = paths.between(a, weighed)
            spent += len(between)
            if spent > _WEIGHING_BUDGET:
                return _skipped(
                    "too many of its links have a lag, a lead or a type of their own to be weighed "
                    "against every other path in bounded time"
                )
            by_start, by_finish = (
                _implied_without(a, between, paths.preds, from_finish=from_finish)
                for from_finish in (False, True)
            )
            for c in weighed:
                starts, finishes = by_start.get(c, _NOTHING), by_finish.get(c, _NOTHING)
                if all(_is_implied(r, starts, finishes) for r in direct[(a, c)]):
                    offenders.append((a, c))
    offenders.sort()
    return LogicCheck(
        key="redundant_logic",
        label="Redundant logic links",
        count=len(offenders),
        population=distinct_edges,
        offenders=tuple(f"{a}→{c}" for a, c in offenders[:_OFFENDER_CAP]),
        description=desc_text,
    )


def _dangling(schedule: Schedule, ns_ids: set[int]) -> tuple[LogicCheck, LogicCheck]:
    """Open Start / Open Finish — "Dangling Activities" per the NASA Acumen metric library.

    The Bible's definitions (``NASA Metrics_Complete_*.aft``, verbatim): **Open Start** —
    "Activities where only the predecessor(s) are either Finish-to-Finish or Start-to-Finish
    resulting in an open start to the activity"; **Open Finish** — "Activities where the only
    successor(s) are either Start-to-Finish or Start-to-Start resulting in an open finish to
    the activity". These catch what a blank-endpoint count (DCMA-01) is structurally blind
    to: a task can have a non-blank Predecessor AND Successor column and still dangle — an
    FF-only predecessor drives its finish but nothing drives its START; an SS-only successor
    hangs on its start while its FINISH drives nothing. Scoped to incomplete activities (the
    library's ribbon variant — "Remaining activities"; a finished activity's dangling end is
    no forward-schedule risk). A task with no links at all on that side is DCMA-01's
    missing-logic case, not a dangler.
    """
    by_id = schedule.tasks_by_id

    def _drives(other_uid: int) -> bool:
        # A link still ties this activity when its OTHER endpoint is a SUMMARY task —
        # summary logic lowers onto the summary's leaves (ADR-0043), so the tie is real.
        # An INACTIVE endpoint is off the network and ties nothing.
        other = by_id.get(other_uid)
        return other is not None and other.is_active

    pred_types: dict[int, set[RelationshipType]] = {}
    succ_types: dict[int, set[RelationshipType]] = {}
    for r in schedule.relationships:
        if r.successor_id in ns_ids and _drives(r.predecessor_id):
            pred_types.setdefault(r.successor_id, set()).add(r.type)
        if r.predecessor_id in ns_ids and _drives(r.successor_id):
            succ_types.setdefault(r.predecessor_id, set()).add(r.type)
    incomplete = sorted(uid for uid in ns_ids if by_id[uid].percent_complete < 100.0)
    open_start = tuple(
        uid
        for uid in incomplete
        if uid in pred_types and pred_types[uid] <= {RelationshipType.FF, RelationshipType.SF}
    )
    open_finish = tuple(
        uid
        for uid in incomplete
        if uid in succ_types and succ_types[uid] <= {RelationshipType.SS, RelationshipType.SF}
    )

    def _label(uid: int) -> str:
        return f"UID {uid} · {by_id[uid].name}"

    return (
        LogicCheck(
            key="open_start",
            label="Open start (dangling)",
            count=len(open_start),
            population=len(incomplete),
            offenders=tuple(_label(u) for u in open_start[:_OFFENDER_CAP]),
            description=(
                "Incomplete activities whose only predecessors are finish-to-finish or "
                "start-to-finish links — nothing drives the activity's START, so it hangs "
                "without a proper logical tie ('dangling activities', Acumen Open Start). "
                "Dangling logic distorts float and masks schedule risk even though the "
                "Predecessor column is not blank."
            ),
            offender_uids=open_start[:_OFFENDER_CAP],
            population_unit="incomplete activities",
        ),
        LogicCheck(
            key="open_finish",
            label="Open finish (dangling)",
            count=len(open_finish),
            population=len(incomplete),
            offenders=tuple(_label(u) for u in open_finish[:_OFFENDER_CAP]),
            description=(
                "Incomplete activities whose only successors are start-to-start or "
                "start-to-finish links — the activity's FINISH drives nothing downstream, so "
                "it can slip without consequence ('dangling activities', Acumen Open Finish). "
                "Dangling logic distorts float and masks schedule risk even though the "
                "Successor column is not blank."
            ),
            offender_uids=open_finish[:_OFFENDER_CAP],
            population_unit="incomplete activities",
        ),
    )


def out_of_sequence_check(schedule: Schedule) -> LogicCheck:
    """The out-of-sequence check alone, for a caller that shows only that."""
    return _out_of_sequence(schedule, {t.unique_id for t in non_summary(schedule)})


def compute_logic_integrity(schedule: Schedule) -> LogicIntegrity:
    """Compute the logic-integrity checks for ``schedule`` (relationships + actuals; no CPM)."""
    ns_ids = {t.unique_id for t in non_summary(schedule)}
    links = [
        r for r in schedule.relationships if r.predecessor_id in ns_ids and r.successor_id in ns_ids
    ]
    moved = {
        t.unique_id
        for t in schedule.tasks
        # the rest of one under way still waits for its predecessors, whatever placed its start
        if not is_recorded_complete(t)
        and (_under_way(t) or not (t.is_manual or t.has_mandatory_constraint))
    }
    open_start, open_finish = _dangling(schedule, ns_ids)
    return LogicIntegrity(
        checks=(
            _out_of_sequence(schedule, ns_ids),
            _redundant_logic(ns_ids, links, _as_they_hold(schedule, links), moved),
            open_start,
            open_finish,
        )
    )
