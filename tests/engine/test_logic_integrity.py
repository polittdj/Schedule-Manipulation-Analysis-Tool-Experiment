"""Logic-integrity engine tests — out-of-sequence progress and redundant logic.

Hand-verified synthetic networks. Both checks are parity-isolated (lightweight dataclasses, never
``MetricResult``) and need no CPM — out-of-sequence reads actuals, redundant logic reads the graph.
"""

from __future__ import annotations

import datetime as dt
import random
import time

import pytest

from schedule_forensics.engine.cpm import compute_cpm
from schedule_forensics.engine.metrics import logic_integrity
from schedule_forensics.engine.metrics.logic_integrity import compute_logic_integrity
from schedule_forensics.model.relationship import Relationship, RelationshipType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import ConstraintType, Task

MON = dt.datetime(2025, 1, 6, 8, 0)
DAY = 480


def _task(uid: int, dur_days: float = 1, **kw: object) -> Task:
    return Task(unique_id=uid, name=f"T{uid}", duration_minutes=int(dur_days * DAY), **kw)


def _rel(p: int, s: int, rtype: RelationshipType = RelationshipType.FS) -> Relationship:
    return Relationship(predecessor_id=p, successor_id=s, type=rtype)


def _sched(tasks: list[Task], rels: list[Relationship] | None = None) -> Schedule:
    return Schedule(
        name="S", project_start=MON, tasks=tuple(tasks), relationships=tuple(rels or [])
    )


def _check(schedule: Schedule, key: str) -> logic_integrity.LogicCheck:
    by_key = {c.key: c for c in compute_logic_integrity(schedule).checks}
    return by_key[key]


# ── out-of-sequence ──────────────────────────────────────────────────────────────────────


def test_out_of_sequence_flags_successor_started_before_predecessor_finished() -> None:
    pred = _task(1, actual_start=MON, actual_finish=dt.datetime(2025, 1, 10, 8, 0))
    # successor started on the 8th — two days BEFORE the predecessor finished on the 10th
    succ = _task(2, actual_start=dt.datetime(2025, 1, 8, 8, 0))
    c = _check(_sched([pred, succ], [_rel(1, 2)]), "out_of_sequence")
    assert c.count == 1
    assert c.offenders == ("1→2",)
    assert c.population == 1
    assert c.offender_uids == (1, 2)  # both endpoints, for the scorecard drill-down


def test_in_sequence_progress_is_not_flagged() -> None:
    pred = _task(1, actual_start=MON, actual_finish=dt.datetime(2025, 1, 8, 8, 0))
    succ = _task(2, actual_start=dt.datetime(2025, 1, 9, 8, 0))  # started AFTER pred finished
    c = _check(_sched([pred, succ], [_rel(1, 2)]), "out_of_sequence")
    assert c.count == 0


def test_unstarted_successor_is_not_flagged() -> None:
    pred = _task(1, actual_start=MON)  # in progress, no finish
    succ = _task(2)  # not started
    c = _check(_sched([pred, succ], [_rel(1, 2)]), "out_of_sequence")
    assert c.count == 0


def test_successor_started_while_predecessor_unfinished_is_flagged() -> None:
    pred = _task(1, actual_start=MON)  # started, never finished
    succ = _task(2, actual_start=dt.datetime(2025, 1, 7, 8, 0))  # already started
    c = _check(_sched([pred, succ], [_rel(1, 2)]), "out_of_sequence")
    assert c.count == 1


def test_non_fs_links_are_excluded_from_out_of_sequence() -> None:
    pred = _task(1, actual_start=MON, actual_finish=dt.datetime(2025, 1, 10, 8, 0))
    succ = _task(2, actual_start=dt.datetime(2025, 1, 8, 8, 0))
    c = _check(_sched([pred, succ], [_rel(1, 2, RelationshipType.SS)]), "out_of_sequence")
    assert c.count == 0
    assert c.population == 0  # no FS links in the network


def test_summary_endpoints_excluded_from_out_of_sequence() -> None:
    pred = _task(1, is_summary=True, actual_finish=dt.datetime(2025, 1, 10, 8, 0))
    succ = _task(2, actual_start=dt.datetime(2025, 1, 8, 8, 0))
    c = _check(_sched([pred, succ], [_rel(1, 2)]), "out_of_sequence")
    assert c.count == 0
    assert c.population == 0


# ── redundant logic ──────────────────────────────────────────────────────────────────────


def test_redundant_link_over_a_chain_is_flagged() -> None:
    # 1→2→3 plus a direct 1→3 that the chain already implies
    sched = _sched([_task(1), _task(2), _task(3)], [_rel(1, 2), _rel(2, 3), _rel(1, 3)])
    c = _check(sched, "redundant_logic")
    assert c.count == 1
    assert c.offenders == ("1→3",)
    assert c.population == 3


def test_chain_without_shortcut_has_no_redundancy() -> None:
    sched = _sched([_task(1), _task(2), _task(3)], [_rel(1, 2), _rel(2, 3)])
    c = _check(sched, "redundant_logic")
    assert c.count == 0
    assert c.evaluated is True


def test_redundant_link_over_a_diamond_is_flagged() -> None:
    # 1→2→4, 1→3→4 (a diamond), plus a direct 1→4 implied by both legs
    sched = _sched(
        [_task(1), _task(2), _task(3), _task(4)],
        [_rel(1, 2), _rel(1, 3), _rel(2, 4), _rel(3, 4), _rel(1, 4)],
    )
    c = _check(sched, "redundant_logic")
    assert c.offenders == ("1→4",)


def test_parallel_independent_links_are_not_redundant() -> None:
    # a fan-out 1→2, 1→3, 1→4 with no path between the leaves is all necessary logic
    sched = _sched([_task(1), _task(2), _task(3), _task(4)], [_rel(1, 2), _rel(1, 3), _rel(1, 4)])
    c = _check(sched, "redundant_logic")
    assert c.count == 0


def test_redundant_skipped_on_oversize_network(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(logic_integrity, "_REDUNDANT_MAX_TASKS", 2)
    sched = _sched([_task(1), _task(2), _task(3)], [_rel(1, 2), _rel(2, 3), _rel(1, 3)])
    c = _check(sched, "redundant_logic")
    assert c.evaluated is False
    assert c.count == 0
    assert "too large" in c.description


def test_redundant_skipped_on_cyclic_network(monkeypatch: pytest.MonkeyPatch) -> None:
    # raise the edge cap so the cycle (not size) is the reason it is skipped
    sched = _sched([_task(1), _task(2), _task(3)], [_rel(1, 2), _rel(2, 3), _rel(3, 1)])
    c = _check(sched, "redundant_logic")
    assert c.evaluated is False
    assert "cycle" in c.description


def test_long_chain_does_not_overflow_recursion() -> None:
    # a 1500-deep chain (well past Python's recursion limit) must close iteratively without error,
    # and the long-range shortcut 1→N is correctly flagged redundant
    n = 1500
    tasks = [_task(i) for i in range(1, n + 1)]
    rels = [_rel(i, i + 1) for i in range(1, n)]
    rels.append(_rel(1, n))
    c = _check(_sched(tasks, rels), "redundant_logic")
    assert c.count == 1
    assert c.offenders == (f"1→{n}",)


# ── ADR-0594 (S10): a link is redundant only where the other path guarantees as much ─────

FS, SS, FF, SF = (
    RelationshipType.FS,
    RelationshipType.SS,
    RelationshipType.FF,
    RelationshipType.SF,
)


def _link(p: int, s: int, kind: RelationshipType = FS, days: int = 0) -> Relationship:
    return Relationship(predecessor_id=p, successor_id=s, type=kind, lag_minutes=days * DAY)


@pytest.mark.parametrize(
    ("direct", "path", "redundant"),
    [
        pytest.param([_link(1, 3)], [_link(1, 2), _link(2, 3)], True, id="plain"),
        # the link that drives the finish: 20 days' wait beside a chain of one day's work
        pytest.param([_link(1, 3, FS, 20)], [_link(1, 2), _link(2, 3)], False, id="lag-drives"),
        pytest.param([_link(1, 3, FS, 3)], [_link(1, 2, FS, 2), _link(2, 3)], False, id="lag-3-2"),
        pytest.param([_link(1, 3, FS, 3)], [_link(1, 2, FS, 2), _link(2, 3, FS, 1)], True, id="33"),
        pytest.param([_link(1, 3)], [_link(1, 2, FS, -1), _link(2, 3)], False, id="lead"),
        pytest.param([_link(1, 3, FS, -1)], [_link(1, 2, FS, -1), _link(2, 3)], True, id="leads"),
        # start-to-start all the way says nothing about when 1 has finished
        pytest.param([_link(1, 3)], [_link(1, 2, SS), _link(2, 3, SS)], False, id="ss-path"),
        pytest.param([_link(1, 3, SS)], [_link(1, 2, SS), _link(2, 3, SS)], True, id="ss-by-ss"),
        pytest.param([_link(1, 3, SS)], [_link(1, 2), _link(2, 3)], True, id="ss-by-fs"),
        pytest.param([_link(1, 3, FF)], [_link(1, 2), _link(2, 3)], True, id="ff-by-fs"),
        pytest.param([_link(1, 3)], [_link(1, 2, FF), _link(2, 3, FF)], False, id="ff-path"),
        pytest.param([_link(1, 3, SF)], [_link(1, 2, SS), _link(2, 3, FF)], True, id="sf"),
        # tied twice: superfluous only when both ties are
        pytest.param(
            [_link(1, 3, SS), _link(1, 3, FF, 9)], [_link(1, 2), _link(2, 3)], False, id="one"
        ),
        pytest.param(
            [_link(1, 3, SS), _link(1, 3, FF)], [_link(1, 2), _link(2, 3)], True, id="both"
        ),
    ],
)
def test_a_link_is_redundant_only_where_the_other_path_guarantees_as_much(
    direct: list[Relationship], path: list[Relationship], redundant: bool
) -> None:
    check = _check(_sched([_task(1), _task(2), _task(3)], [*path, *direct]), "redundant_logic")
    assert check.offenders == (("1→3",) if redundant else ())


def test_deleting_a_link_called_redundant_never_moves_a_date() -> None:
    """The definition, tried out: random logic, and for every link called redundant the network is
    solved with and without it under eight sets of random durations."""
    called = 0
    for seed in range(160):
        rng = random.Random(seed)
        count = rng.randint(3, 6)
        links = [
            _link(a, b, rng.choice((FS, FS, SS, FF, SF)), rng.choice((0, 0, 0, 1, 3, -1)))
            for b in range(2, count + 1)
            for a in range(1, b)
            if rng.random() < 0.5
        ]
        tasks = [_task(uid) for uid in range(1, count + 1)]
        for offender in _check(_sched(tasks, links), "redundant_logic").offenders:
            called += 1
            pair = tuple(int(uid) for uid in offender.split("→"))
            others = [r for r in links if (r.predecessor_id, r.successor_id) != pair]
            for _ in range(8):
                drawn = [_task(t.unique_id, rng.choice((0, 1, 2, 5, 9))) for t in tasks]
                with_it = compute_cpm(_sched(drawn, links)).timings
                without = compute_cpm(_sched(drawn, others)).timings
                assert {u: (t.early_start, t.early_finish) for u, t in with_it.items()} == {
                    u: (t.early_start, t.early_finish) for u, t in without.items()
                }, f"seed {seed}, link {offender}"
    assert called > 60


def _at(day: int, hour: int = 8) -> dt.datetime:
    """Working day ``day`` of the project, 0 being Monday 6 January 2025."""
    return MON + dt.timedelta(days=day // 5 * 7 + day % 5, hours=hour - 8)


def _on_own_dates(uid: int, rng: random.Random) -> Task:
    """An activity that its logic may not place: must-dated, scheduled by hand, finished or under
    way since a random day, or none of it."""
    days, day = rng.choice((1, 2, 5, 9)), rng.randint(0, 12)
    kind = rng.choice(("free", "free", "free", "must", "manual", "finished", "started", "begun"))
    fields: dict[str, object] = {}
    if kind == "must":
        fields = {"constraint_type": ConstraintType.MSO, "constraint_date": _at(day)}
    elif kind == "manual":
        fields = {"is_manual": True, "start": _at(day), "finish": _at(day + days - 1, 17)}
    elif kind == "finished":
        fields = {
            "percent_complete": 100.0,
            "actual_start": _at(day),
            "actual_finish": _at(day + days - 1, 17),
        }
    elif kind == "started":
        fields = {
            "percent_complete": 50.0,
            "actual_start": _at(day),
            "stop": _at(day, 17),
            "resume": _at(day + 1),
            "remaining_duration_minutes": days * DAY,
        }
        days += 1
    elif kind == "begun":  # Primavera: no Stop, no Resume, sometimes not even a remaining
        fields = {"percent_complete": rng.choice((50.0, 100.0)), "actual_start": _at(day)}
        if rng.random() < 0.5:
            fields["remaining_duration_minutes"] = days * DAY // 2
        if rng.random() < 0.2:  # by hand, or on a must date, and under way
            fields |= rng.choice(
                (
                    {"is_manual": True, "start": _at(day), "finish": _at(day + days - 1, 17)},
                    {"constraint_type": ConstraintType.MSO, "constraint_date": _at(day)},
                )
            )
    return _task(uid, days, **fields)


def test_nor_does_it_where_activities_stand_on_dates_of_their_own() -> None:
    """A path through an activity that no link places holds nothing back. A Must-Start-On in the
    middle let the last activity start seven days earlier once the "redundant" link was gone."""
    called = 0
    for seed in range(6000):
        rng = random.Random(seed)
        count = rng.randint(3, 5)
        links = [
            _link(a, b, rng.choice((FS, FS, FS, SS, FF)), rng.choice((0, 0, 0, 1, -1)))
            for b in range(2, count + 1)
            for a in range(1, b)
            if rng.random() < 0.6
        ]
        tasks = [_on_own_dates(uid, rng) for uid in range(1, count + 1)]
        for offender in _check(_sched(tasks, links), "redundant_logic").offenders:
            called += 1
            pair = tuple(int(uid) for uid in offender.split("→"))
            others = [r for r in links if (r.predecessor_id, r.successor_id) != pair]
            with_it = compute_cpm(_sched(tasks, links)).timings
            without = compute_cpm(_sched(tasks, others)).timings
            assert {u: (t.early_start, t.early_finish) for u, t in with_it.items()} == {
                u: (t.early_start, t.early_finish) for u, t in without.items()
            }, f"seed {seed}, link {offender}"
    assert called > 1200


@pytest.mark.parametrize(
    ("middle", "redundant"),
    [
        ({}, True),
        ({"constraint_type": ConstraintType.MSO, "constraint_date": _at(1)}, False),
        ({"constraint_type": ConstraintType.MFO, "constraint_date": _at(1, 17)}, False),
        ({"constraint_type": ConstraintType.SNET, "constraint_date": _at(1)}, True),
        ({"is_manual": True, "start": _at(1), "finish": _at(1, 17)}, False),
        # finished after the first was: it did wait. Finished before it: it did not
        (
            {"percent_complete": 100.0, "actual_start": _at(10), "actual_finish": _at(10, 17)},
            True,
        ),
        ({"percent_complete": 100.0, "actual_start": _at(0), "actual_finish": _at(0, 17)}, False),
        ({"percent_complete": 50.0, "actual_start": _at(10)}, True),
        # under way without having waited: its rest waits, so its finish does
        ({"percent_complete": 50.0, "actual_start": _at(9)}, True),
    ],
)
def test_the_activity_in_the_middle_has_to_wait_for_the_first(
    middle: dict[str, object], redundant: bool
) -> None:
    """1 → 2 → 3 beside 1 → 3, the first finished on the evening of day 9."""
    first = _task(1, 10, percent_complete=100.0, actual_start=_at(0), actual_finish=_at(9, 17))
    network = _sched([first, _task(2, 1, **middle), _task(3)], [_rel(1, 2), _rel(2, 3), _rel(1, 3)])
    assert _check(network, "redundant_logic").offenders == (("1→3",) if redundant else ())


@pytest.mark.parametrize(
    ("kind", "days", "middle", "redundant"),
    [
        # the first ran from day 0 to day 9; what the record says of the one in the middle
        (SS, 0, {"actual_start": _at(0), "actual_finish": _at(0, 17)}, True),
        (SS, 2, {"actual_start": _at(1), "actual_finish": _at(1, 17)}, False),
        (SS, 2, {"actual_start": _at(2), "actual_finish": _at(2, 17)}, True),
        (FF, 0, {"actual_start": _at(0), "actual_finish": _at(8, 17)}, False),
        (FF, 0, {"actual_start": _at(0), "actual_finish": _at(9, 17)}, True),
        (FF, 1, {"actual_start": _at(0), "actual_finish": _at(9, 17)}, False),
        (FF, 1, {"actual_start": _at(0), "actual_finish": _at(10, 17)}, True),
    ],
)
def test_what_a_finished_activity_waited_for_is_read_at_the_end_the_link_ties(
    kind: RelationshipType, days: int, middle: dict[str, object], redundant: bool
) -> None:
    first = _task(1, 10, percent_complete=100.0, actual_start=_at(0), actual_finish=_at(9, 17))
    held = _task(2, 1, percent_complete=100.0, **middle)
    direct = _link(1, 3, SS if kind is SS else FS, days)
    network = _sched([first, held, _task(3)], [_link(1, 2, kind, days), _rel(2, 3), direct])
    assert _check(network, "redundant_logic").offenders == (("1→3",) if redundant else ())


def test_between_dates_that_are_history_the_logic_is_read_as_drawn() -> None:
    """All three are finished, out of sequence: no link moves anything any more."""
    done = [
        _task(u, 1, percent_complete=100.0, actual_start=_at(d), actual_finish=_at(d, 17))
        for u, d in ((1, 5), (2, 0), (3, 1))
    ]
    network = _sched(done, [_rel(1, 2), _rel(2, 3), _rel(1, 3)])
    assert _check(network, "redundant_logic").offenders == ("1→3",)


def test_a_dense_network_at_the_limit_is_weighed_while_a_page_loads() -> None:
    """4,000 activities and 12,000 links: 24 seconds in the first version of ADR-0594's rule, half
    a second now. The bound leaves a slow machine ten times that."""
    rng = random.Random(5)
    pairs: set[tuple[int, int]] = set()
    while len(pairs) < 12_000:
        a = rng.randint(1, 4_000)
        b = a + rng.randint(1, 20)
        if b <= 4_000:
            pairs.add((a, b))
    network = _sched([_task(u) for u in range(1, 4_001)], [_rel(a, b) for a, b in sorted(pairs)])
    began = time.perf_counter()
    check = _check(network, "redundant_logic")
    assert check.evaluated and check.count > 1_000
    # one chain, and from every activity a link far down it: 40 seconds in the second version
    far = {(a, a + 1) for a in range(1, 4_000)}
    while len(far) < 12_000:
        a = rng.randint(1, 3_998)
        far.add((a, rng.randint(a + 2, 4_000)))
    chain = _sched([_task(u) for u in range(1, 4_001)], [_rel(a, b) for a, b in sorted(far)])
    check = _check(chain, "redundant_logic")
    assert check.evaluated and check.count == 12_000 - 3_999  # every link beside the chain
    assert time.perf_counter() - began < 8.0


def test_weighing_that_would_not_end_is_said_and_not_done(monkeypatch: pytest.MonkeyPatch) -> None:
    """Leads and lags on every link leave nothing to settle at a glance."""
    links = [_link(a, b, SS, 1) for b in range(2, 40) for a in range(max(1, b - 5), b)]
    network = _sched([_task(u) for u in range(1, 40)], links)
    assert _check(network, "redundant_logic").evaluated
    monkeypatch.setattr(logic_integrity, "_WEIGHING_BUDGET", 50)
    check = _check(network, "redundant_logic")
    assert not check.evaluated and check.count == 0
    assert "Not evaluated: too many of its links have a lag" in check.description
