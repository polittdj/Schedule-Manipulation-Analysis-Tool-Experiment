"""What PUSHED a slipped task (LODESTAR 2.7, item 2; ``reports/schedule_push.py``).

The operator: "For any task or milestone that slips I would like to know the UID of the driving
predecessor that caused the slip ... do logic traces and determine which predecessors were the
correct one or ones that pushed the task to the right. Don't assume." Rulings of 2026-12-20:
IMMEDIATE predecessors only; the rule is DRIVING NOW AND MOVED.

There is no direct oracle for the RULE (MSPDI stores no "driving" flag; the SSI exports give slack
to one focus task). What IS checked against an independent oracle is the per-link ARITHMETIC:

* **SSI per-link identity** — for every predecessor SSI traced to focus UID 155, SSI's own driving
  slack equals the least, over its links to tasks SSI also traced, of :func:`link_free` plus SSI's
  slack of that successor, to 0.01 d: 99 of 99 on each of the two SSI-matched Hard_File goldens;
* **the lift** — :func:`link_free` is the arithmetic :func:`driving_slack` itself adds successor
  slack to (``tests/reports/test_schedule_slack.py``, 127 tests, holds that to the engine).

The rule's CLASSES are pinned on hand cases built from ``TP4_DataCenter_v1..v5.xml`` — the file as
tracked where it already shows the class, edited in memory (one element, named in the test) where
it does not — and its POPULATION on LTF → LTF2 and the Hard_File chain, so any drift in the rule
goes red by count.

Red-first (2026-12-20, this branch): every test here was run against the mutants the brief names —
the threshold at 0 instead of under one working day, the "moved" test removed, a link type's
controlling end swapped, the started-task rule removed, the lag dropped from :func:`link_free` —
and against the module absent; each mutant turns the tests named in its docstring red.
"""

from __future__ import annotations

import datetime as dt
import gzip
import json
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pytest

from schedule_forensics.reports import schedule_push as sp
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.schedule_slack import Rulers, link_free

FIX = Path(__file__).resolve().parents[1] / "fixtures"
TP4 = FIX / "test_projects"
GOLDEN = FIX / "golden"


def _bytes(path: Path) -> bytes:
    data = path.read_bytes()
    return gzip.decompress(data) if path.suffix == ".gz" else data


def _read(path: Path) -> sr.Schedule:
    return sr.read_mspdi(_bytes(path), path.name)


def _tp4(version: int) -> str:
    return (TP4 / f"TP4_DataCenter_v{version}.xml").read_text(encoding="utf-8")


def _task_block(xml: str, uid: int) -> tuple[int, int]:
    match = re.search(rf"<Task>\s*<UID>{uid}</UID>.*?</Task>", xml, re.S)
    assert match is not None, f"TP4 has no task {uid}"
    return match.start(), match.end()


def _edit(xml: str, uid: int, fn: object) -> str:
    start, end = _task_block(xml, uid)
    block = fn(xml[start:end])  # type: ignore[operator]
    return xml[:start] + block + xml[end:]


def _set(xml: str, uid: int, tag: str, text: str) -> str:
    """Task ``uid``'s ``<tag>`` set to ``text`` (added before ``</Task>`` where it has none)."""

    def change(block: str) -> str:
        if f"<{tag}>" in block:
            return re.sub(rf"<{tag}>[^<]*</{tag}>", f"<{tag}>{text}</{tag}>", block, count=1)
        return block.replace("</Task>", f"  <{tag}>{text}</{tag}>\n    </Task>")

    return _edit(xml, uid, change)


def _drop(xml: str, uid: int, tag: str) -> str:
    return _edit(xml, uid, lambda block: re.sub(rf"\s*<{tag}>[^<]*</{tag}>", "", block))


def _link(xml: str, uid: int, pred: int, **values: str) -> str:
    """Task ``uid``'s link from ``pred`` with the given children (``Type``, ``LinkLag``,
    ``LagFormat``) set."""

    def change(block: str) -> str:
        found = re.search(
            rf"<PredecessorLink>\s*<PredecessorUID>{pred}</PredecessorUID>.*?</PredecessorLink>",
            block,
            re.S,
        )
        assert found is not None, f"task {uid} has no link from {pred}"
        link = found.group(0)
        for tag, text in values.items():
            link = re.sub(rf"<{tag}>[^<]*</{tag}>", f"<{tag}>{text}</{tag}>", link, count=1)
        return block[: found.start()] + link + block[found.end() :]

    return _edit(xml, uid, change)


def _unlink(xml: str, uid: int, pred: int) -> str:
    return _edit(
        xml,
        uid,
        lambda block: re.sub(
            rf"\s*<PredecessorLink>\s*<PredecessorUID>{pred}</PredecessorUID>.*?</PredecessorLink>",
            "",
            block,
            flags=re.S,
        ),
    )


def _add_link(xml: str, uid: int, pred: int) -> str:
    link = (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>\n    </Task>"
    )
    return _edit(xml, uid, lambda block: block.replace("</Task>", link))


def _push(prior: str, current: str, uid: int) -> sp.Push:
    found = sp.pushes(
        sr.read_mspdi(prior.encode(), "prior.xml"),
        sr.read_mspdi(current.encode(), "current.xml"),
        [uid],
    )
    return found[uid]


def _slipped(prior: sr.Schedule, current: sr.Schedule) -> list[int]:
    """The Compare's SLIPPED rule (``onepager_compare._status``: the finish's calendar date
    later) over every task both files hold that is not a summary nor the project task."""
    was = {t.uid: t for t in prior.tasks}
    return [
        t.uid
        for t in current.tasks
        if t.uid in was
        and t.uid != 0
        and not t.summary
        and t.finish is not None
        and was[t.uid].finish is not None
        and t.finish.date() > was[t.uid].finish.date()  # type: ignore[union-attr]
    ]


# ── the SSI per-link identity: the arithmetic, held to an independent oracle ────────────────────


@pytest.mark.parametrize("name", ["Hard_File_updated3", "Hard_File_updated4_24h"])
def test_ssi_slack_of_every_traced_predecessor_is_its_least_link_free_plus_successor_slack(
    name: str,
) -> None:
    """SSI's driving slack of each traced predecessor ``p`` of focus 155 equals ``min`` over
    ``p``'s links to SSI-traced successors of ``link_free + SSI's slack of the successor``, to
    0.01 d — 99 of 99. The oracle (SSI's export) is independent of this code; ``link_free`` is
    the ONE per-link function driving slack and the push rule share. The trace's 106 links are
    all FS with no lag, so this holds the FS ends and the calendar: red (both files) on an FS link
    measured from its predecessor's START, and on every link measured on the project calendar
    instead of its successor's (the lag and the other types are held by
    ``test_schedule_slack.py`` and the cases below)."""
    case = GOLDEN / "ssi_hardfile_24h_uid155"
    whole = json.loads((case / "case.json").read_text(encoding="utf-8"))
    focus, golden = whole["focus_task_uid"], whole[name]
    ssi = {
        int(uid): Decimal(str(days)) for uid, days in golden["driving_slack_days_by_uid"].items()
    }
    schedule = _read(case / f"{name}.mspdi.xml.gz")
    tasks = {t.uid: t for t in schedule.tasks}
    dated = {u: (t.start, t.finish) for u, t in tasks.items() if t.start and t.finish}
    rulers = Rulers(schedule)
    per_day = Decimal(schedule.calendar.minutes_per_day)
    agree = 0
    for pred, slack in ssi.items():
        if pred == focus:
            continue
        via = [
            Decimal(link_free(link, rulers.of(tasks[link.succ]), dated)) / per_day + ssi[link.succ]
            for link in schedule.links
            if link.pred == pred and link.succ in ssi
        ]
        assert via, f"SSI traced {pred} but no link of it reaches the trace"
        agree += abs(min(via) - slack) <= Decimal("0.01")
    assert (len(ssi) - 1, agree) == (99, 99)


# ── LevelingDelay: a task's fact for one reason, never a field (premise P13) ───────────────────


def test_leveling_delay_is_read_as_stored_and_is_never_a_field() -> None:
    """Project2 UID 34 stores ``<LevelingDelay>201600`` (tenths of a minute: 14 elapsed days) in
    format 8; a TP4 file stores none (0, ``None``). No field and no value carries it."""
    project2 = _read(GOLDEN / "project2_5" / "Project2.mspdi.xml")
    task = {t.uid: t for t in project2.tasks}[34]
    assert (task.leveling_delay, task.leveling_delay_format) == (201600, 8)
    assert sum(1 for t in project2.tasks if t.leveling_delay) == 21
    tp4 = _read(TP4 / "TP4_DataCenter_v1.xml")
    assert {(t.leveling_delay, t.leveling_delay_format) for t in tp4.tasks} == {(0, None)}
    for schedule in (project2, tp4):
        assert not any("eveling" in f.key or "eveling" in f.label for f in schedule.fields)
        assert not any("eveling" in key for t in schedule.tasks for key, _ in t.values)


# ── the hand cases: TP4 as tracked ──────────────────────────────────────────────────────────────


def test_tp4_as_tracked_every_slip_by_class() -> None:
    """Every slipped task of the four TP4 steps, as the files are. v1→v2 UID 19 started (its own
    progress); v2→v3 UID 14 started, its driving predecessor 13 did not move; v2→v3 UID 18
    STARTED BETWEEN the files, the day after 14 finished later — pushed by 14; v2→v3 UID 21
    pushed by 18; v3→v4 UID 17 started between the files the working day after 15 finished later
    (03-13 → 04-03) — pushed by 15; 22 and 23 started between the files after 17 finished later
    — pushed by 17 (23's FS link from 15 leaves 15 days: it does not drive); v3→v4 UID 24 a TIE,
    pushed by 22 AND 23; v4→v5 UID 24 pushed by 21 only (22 and 23 did not move). These are the
    recon's own cites (v3→v4 UID 23: "pred 17 drives").

    LEAD NOTE (anti-weakening, A188's ruling of 2026-12-20): the builder pinned the literal
    started rule, under which 18, 17, 22 and 23 read "own". Each value was re-read by hand from
    the TP4 XML's Actual Start and Finish before it was re-pinned. Red on the literal-rule mutant
    (the four read "own" again)."""
    got: dict[str, dict[int, str]] = {}
    for version in range(1, 5):
        prior, current = (
            _read(TP4 / f"TP4_DataCenter_v{version}.xml"),
            _read(TP4 / f"TP4_DataCenter_v{version + 1}.xml"),
        )
        found = sp.pushes(prior, current, _slipped(prior, current))
        got[f"v{version}"] = {u: p.text or p.reason for u, p in sorted(found.items())}
    assert got == {
        "v1": {19: "own"},
        "v2": {14: "own", 18: "14", 21: "18"},
        "v3": {15: "own", 17: "15", 22: "17", 23: "17", 24: "22, 23", 25: "24", 26: "25"},
        "v4": {19: "own", 21: "19", 24: "21", 25: "24", 26: "25"},
    }


def test_a_moved_predecessor_that_does_not_drive_is_never_listed() -> None:
    """v3→v4 UID 23 with its Actual Start taken off (so its FS links are judged): pred 15 MOVED
    but leaves 15 working days; pred 17 drives and moved — 17 alone is listed."""
    current = _drop(_tp4(4), 23, "ActualStart")
    push = _push(_tp4(3), current, 23)
    assert (push.pushed, push.why) == ((17,), "")


def test_a_driving_predecessor_that_did_not_move_is_the_tasks_own_slip() -> None:
    """v4→v5 UID 24 with PRIOR's pred 21 finishing where CURRENT's does: 21 still drives, but did
    not move — so nothing pushed 24: its own duration or progress, naming the driver. Red on the
    moved-test-removed mutant (21 listed)."""
    prior = _set(_tp4(4), 21, "Finish", _finish_of(_tp4(5), 21))
    push = _push(prior, _tp4(5), 24)
    assert (push.pushed, push.reason, push.named) == ((), "own", (21,))
    assert push.why == (
        "Its own duration or progress: the predecessors that drive it (Unique ID 21) did not "
        "move later."
    )


def _finish_of(xml: str, uid: int) -> str:
    start, end = _task_block(xml, uid)
    found = re.search(r"<Finish>([^<]*)</Finish>", xml[start:end])
    assert found is not None
    return found.group(1)


def test_a_started_task_is_pushed_only_through_a_finish_link() -> None:
    """The started rule is judged on BOTH files (the lead's ruling of 2026-12-20, A188).

    v2→v3 UID 18, as tracked, STARTED BETWEEN the files (no Actual Start in v2; 2026-03-11 in v3,
    the day after its FS predecessor 14 finished, 03-06 → 03-10): its start was a forecast in
    PRIOR, so 14 drove it and moved — pushed by 14. Given v2 the same Actual Start, 18 was
    started at PRIOR: its FS link is history, not a push ("own", the started sentence). With that
    Actual Start in PRIOR only (CURRENT has none), it is not started now and is judged on all its
    links: 14 again. The same link made FF (in both files, started at PRIOR) bears on 18's finish
    and is judged: its least slack is then the FF link's. With a one-day LEAD on the FS link,
    nothing drives the task that started between the files: "own", the started-since sentence —
    not "undriven", whose sentence says it is not started.

    LEAD NOTE (anti-weakening): the builder's version asserted the literal rule (Actual Start in
    CURRENT alone; 18 as tracked read "own"). That line is REPLACED by the ruled reading, and the
    history case it stood for is kept, on 18 started in both files. Red on: the literal-rule
    mutant (18 as tracked reads "own"); the started-rule-removed mutant (14 listed through FS on
    the started-at-PRIOR case); the started-since branch removed ("undriven")."""
    as_tracked = _push(_tp4(2), _tp4(3), 18)
    assert (as_tracked.pushed, as_tracked.reason) == ((14,), "")
    began = "2026-03-11T08:00:00"
    prior = _set(_tp4(2), 18, "ActualStart", began)
    history = _push(prior, _tp4(3), 18)
    assert (history.pushed, history.reason) == ((), "own")
    assert history.why.startswith("Its own duration or progress: it had started by the earlier")
    unstarted_now = _push(prior, _drop(_tp4(3), 18, "ActualStart"), 18)
    assert (unstarted_now.pushed, unstarted_now.reason) == ((14,), "")
    xs = [_link(x, 18, 14, Type="0") for x in (prior, _tp4(3))]
    schedule = sr.read_mspdi(xs[1].encode())
    tasks = {t.uid: t for t in schedule.tasks}
    link = next(k for k in schedule.links if (k.pred, k.succ) == (14, 18))
    free = link_free(
        link, Rulers(schedule).of(tasks[18]), {18: _dates(tasks[18]), 14: _dates(tasks[14])}
    )
    # an FF lag that leaves exactly 0: the FF link then drives, and 14's FINISH moved
    lagged = [_link(x, 18, 14, LinkLag=str(free * 10)) for x in xs]
    push = _push(*lagged, 18)
    assert (push.pushed, push.reason) == ((14,), "")
    led = [_link(x, 18, 14, LinkLag="-4800") for x in (_tp4(2), _tp4(3))]
    since = _push(*led, 18)
    assert (since.pushed, since.reason) == ((), "own")
    assert since.why == (
        "Its own duration or progress: it started since the earlier file, and none of its "
        "predecessors drives it."
    )


def _dates(task: sr.SchedTask) -> tuple:  # type: ignore[type-arg]
    return (task.start, task.finish)


def test_an_ss_link_is_controlled_by_its_predecessors_start() -> None:
    """v2→v3 UID 18 (its Actual Start taken off, so its links are judged) with its link from 14
    made SS in both files and its lag set so it leaves 0: it drives. 14's START did not move
    (2026-02-09 in both), its FINISH did (03-06 to 03-10) — so 14 did NOT push 18 through an SS
    link. Red on the endpoint-swapped mutant (an SS link controlled by the finish lists 14)."""
    xs = [
        _link(_tp4(2), 18, 14, Type="3"),
        _link(_drop(_tp4(3), 18, "ActualStart"), 18, 14, Type="3"),
    ]
    schedule = sr.read_mspdi(xs[1].encode())
    tasks = {t.uid: t for t in schedule.tasks}
    link = next(k for k in schedule.links if (k.pred, k.succ) == (14, 18))
    assert link.kind == "SS"
    free = link_free(
        link, Rulers(schedule).of(tasks[18]), {18: _dates(tasks[18]), 14: _dates(tasks[14])}
    )
    xs = [_link(x, 18, 14, Type="3", LinkLag=str(free * 10)) for x in xs]
    push = _push(*xs, 18)
    assert (push.pushed, push.reason, push.named) == ((), "own", (14,))


def test_a_sub_day_relationship_slack_still_drives() -> None:
    """v4→v5 UID 21's link from 19 with a lead of half a day (LinkLag -2400 tenths = -240
    minutes): 240 minutes of slack, under one working day of 480 — DRIVING on the engine's axis
    (whole days floored at most 0), and 19 moved, so 19 pushed 21. With a lead of a day and a
    half (720 minutes) it does not drive: not driven. Red on the threshold mutant (``<= 0``)
    and on the lag-dropped mutant of ``link_free`` (the lead ignored, 19 drives at 0 in both)."""
    half = [_link(_tp4(v), 21, 19, LinkLag="-2400") for v in (4, 5)]
    assert _push(*half, 21).pushed == (19,)
    more = [_link(_tp4(v), 21, 19, LinkLag="-7200") for v in (4, 5)]
    push = _push(*more, 21)
    assert (push.pushed, push.reason) == ((), "undriven")


def test_new_logic_that_drives_is_listed_as_logic_added() -> None:
    """v4→v5 UID 21 whose link from 19 PRIOR does not hold: listed, marked."""
    push = _push(_unlink(_tp4(4), 21, 19), _tp4(5), 21)
    assert (push.pushed, push.added, push.text) == ((19,), (19,), "19 (logic added)")


# ── the hand cases: every reason class, and their order ─────────────────────────────────────────


def test_every_reason_class_on_a_tp4_edit() -> None:
    """One TP4 step edited in memory per reason (:data:`schedule_push.REASONS`), each with its
    sentence. v3→v4 UID 15 is started in both files with no FF/SF link ("own"); each edit adds ONE
    fact. LEAD NOTE: the "own" sentence now says "had started by the earlier file" (A188's
    started-at-PRIOR ruling); the value is the sentence the module writes, re-pinned whole.
    FIXER NOTE (verify F2 and F4, lead A189's rulings): two reasons are ADDED, each with its own
    case — "window" (Hard_File_updated2's UID 14 on its one-block 24-hour calendar, starting at
    00:00) and "inactive" (v4→v5 UID 24 made inactive); no existing case or sentence changed."""
    v3, v4 = _tp4(3), _tp4(4)
    start15 = re.search(r"<Start>([^<]*)</Start>", v4[slice(*_task_block(v4, 15))]).group(1)  # type: ignore[union-attr]
    cases = {
        "summary-task": (v3, _set(v4, 24, "Summary", "1"), 24),
        "lag": (v3, _link(v4, 24, 22, LinkLag="4800", LagFormat="8"), 24),
        "window": (*_hard_24h(7), 14),
        "inactive": (_tp4(4), _set(_tp4(5), 24, "Active", "0"), 24),
        "constraint": (
            v3,
            _set(_set(v4, 15, "ConstraintType", "4"), 15, "ConstraintDate", start15),
            15,
        ),
        "leveling": (v3, _set(v4, 15, "LevelingDelay", "4800"), 15),
        "summary": (v3, _add_link(v4, 15, 0), 15),
        "own": (v3, v4, 15),
        "none": (_tp4(4), _unlink(_unlink(_tp4(5), 21, 19), 21, 18), 21),
        "undriven": (*(_link(_tp4(v), 21, 19, LinkLag="-7200") for v in (4, 5)), 21),
    }
    # out of sequence: 24 starts before 21 finishes in CURRENT, and 21 did not move
    v5_seq = _set(_tp4(5), 24, "Start", "2026-06-01T08:00:00")
    cases["sequence"] = (_set(_tp4(4), 21, "Finish", _finish_of(_tp4(5), 21)), v5_seq, 24)
    got = {name: _push(*case) for name, case in cases.items()}  # type: ignore[arg-type]
    assert {name: p.reason for name, p in got.items()} == {name: name for name in cases}
    assert set(cases) == set(sp.REASONS)
    assert {name: p.why for name, p in got.items()} == {
        "summary-task": (
            "A summary task: its dates are its subtasks', so no predecessor link is traced to it."
        ),
        "lag": (
            "Not traced: the lag on 1 logic link into it is in a percent, an elapsed or an "
            "unrecognised format, which this program does not convert to working time."
        ),
        "window": (
            "Not traced: 1 logic link into it ends between midnight and the project start's time "
            "of day on a calendar with one working block (a 24-hour calendar, say), where this "
            "program cannot measure working time."
        ),
        "inactive": (
            "An inactive task: it is not part of the schedule's logic, so no predecessor link is "
            "traced to it."
        ),
        "constraint": (
            "A constraint: it carries a Start No Earlier Than constraint dated on its start."
        ),
        "leveling": "A leveling delay: the file delays it by leveling.",
        "summary": (
            "Logic through a summary: 1 logic link into it comes from a summary task "
            "(Unique ID 0), which no trace follows."
        ),
        "own": (
            "Its own duration or progress: it had started by the earlier file, and no "
            "finish-to-finish or start-to-finish predecessor pushed it (its start is history)."
        ),
        "none": "No predecessor: no task in the schedule's logic comes before it.",
        "undriven": (
            "Not driven by its predecessors: the nearest leaves it at least one working day, and "
            "the file records no constraint or leveling delay that holds it there."
        ),
        "sequence": (
            "Out of sequence: its predecessors' logic is already broken (a relationship below "
            "zero), and none of the predecessors that drive it (Unique ID 21) moved later."
        ),
    }


def _status(xml: str, when: str) -> str:
    """``xml`` with the project's ``<StatusDate>`` set to ``when``."""
    return re.sub(
        r"<StatusDate>[^<]*</StatusDate>", f"<StatusDate>{when}</StatusDate>", xml, count=1
    )


def _undriven21(version: int) -> str:
    """TP4 ``version`` with UID 21's link from 19 given a day-and-a-half lead: nothing drives 21."""
    return _link(_tp4(version), 21, 19, LinkLag="-7200")


def _held21(xml: str, code: str, when: str) -> str:
    return _set(_set(xml, 21, "ConstraintType", code), 21, "ConstraintDate", when)


def test_a_constraint_on_the_status_date_is_a_constraint() -> None:
    """A start constraint dated on the status date's day holds the start only when NO working
    time lies between it and the start on the task's calendar (re-verify N1, lead A189's ruling).
    v4→v5 UID 21, not driven, starting Mon 2026-05-25 08:00, with CURRENT's status date set to
    Fri 05-22 17:00: a Must Start On (new in CURRENT) at Fri 17:00 holds the start (the next
    working minute) — "constraint"; the same at Fri 08:00, one working day before the start, holds
    nothing — "undriven" (it read "constraint" on ``4308620``).

    FIXER NOTE (round 2, the ruling): this case was v3→v4 UID 15 — started 02-09 — with a Must
    Start On at 04-30 08:00 (v4's status date), pinned "constraint". The ruled rule refutes it:
    the start lies 57 working days before that constraint, which holds nothing there. It is
    replaced by the case above and asserted the other way here ("own": started at PRIOR)."""
    prior, current = _undriven21(4), _status(_undriven21(5), "2026-05-22T17:00:00")
    evening = _push(prior, _held21(current, "2", "2026-05-22T17:00:00"), 21)
    assert evening.why == (
        "A constraint: it carries a Must Start On constraint dated on the status date."
    )
    morning = _push(prior, _held21(current, "2", "2026-05-22T08:00:00"), 21)
    assert (morning.pushed, morning.reason) == ((), "undriven")
    # the former case: a started task's start weeks before a constraint on the status date
    started = _set(
        _set(_tp4(4), 15, "ConstraintType", "2"), 15, "ConstraintDate", "2026-04-30T08:00:00"
    )
    assert _push(_tp4(3), started, 15).reason == "own"


def test_a_status_date_constraint_weeks_before_the_start_is_not_why_it_slipped() -> None:
    """Re-verify N1 on the files: Hard_File_updated2 → _updated3 UIDs 267 and 403 carry a Start No
    Earlier Than at the status date (2026-10-12 17:00) but start 6,960 and 2,280 working minutes
    after it (11-02 13:00, 10-19 15:00): the constraint holds nothing, and their leveling delays
    (262200 and 90600 tenths) are the file's reason — "leveling". 281, 278, 379 and 384 start at
    the first working minute after the same constraint (10-13 08:00) — "constraint". All six read
    "constraint" on ``4308620``."""
    got = _golden_push(
        "fuse_hardfile/Hard_File_updated2.mspdi.xml.gz",
        "fuse_hardfile/Hard_File_updated3.mspdi.xml.gz",
        [267, 278, 281, 379, 384, 403],
    )
    assert {u: p.reason for u, p in got.items()} == {
        267: "leveling",
        278: "constraint",
        281: "constraint",
        379: "constraint",
        384: "constraint",
        403: "leveling",
    }


def test_the_same_start_constraint_with_the_start_moved_later_is_a_constraint() -> None:
    """Re-verify N4. The SAME Start No Earlier Than in both files, the start moved later
    (v4→v5 UID 21, not driven: 03-25 → 05-25): the constraint is why it moved — "constraint" —
    whether it is dated on the start or (CURRENT's status date set to Fri 05-22 17:00) at the
    status date with no working time before the start. Red on the ``start_moved_only_changed``
    mutant (``moved = changed``: the start's move not counted), which reads both "own"."""
    prior, current = _undriven21(4), _status(_undriven21(5), "2026-05-22T17:00:00")
    for when, where in (
        ("2026-05-25T08:00:00", "its start"),
        ("2026-05-22T17:00:00", "the status date"),
    ):
        push = _push(_held21(prior, "4", when), _held21(current, "4", when), 21)
        assert (push.reason, push.why) == (
            "constraint",
            f"A constraint: it carries a Start No Earlier Than constraint dated on {where}.",
        )


def test_a_start_constraint_with_no_working_time_before_the_start_holds_it_on_any_date() -> None:
    """Re-verify N8 (lead A189's round-3 ruling): the zero-gap rule holds for ANY Start No Earlier
    Than / Must Start On date, not only the status date's day, with a sentence of its own. v4→v5
    UID 21 (not driven; start Mon 05-25 08:00) with CURRENT's status date set to Wed 05-20 17:00:
    a new SNET at Fri 05-22 17:00 — no working time before the start, not the status date — holds
    it: "constraint" (it read "undriven", whose sentence says no constraint holds it, on
    ``66ad7ce``). The same SNET at Fri 08:00 leaves a working day: "undriven". SIGNED: CURRENT's
    21 starting Fri 05-22 17:00 with the SNET at Sat 05-23 10:00 — no working time between, but
    the start is BEFORE the date, which holds nothing there: "undriven". Red on the
    ``n8_statusday`` mutant (the rule kept to the status date's day: the first reads "undriven"),
    on the ``n8_nogap`` mutant (the zero-gap check dropped: the second reads "constraint") and on
    the ``n8_unsigned`` mutant (``task.start > when`` dropped: the third reads "constraint")."""
    prior, current = _undriven21(4), _status(_undriven21(5), "2026-05-20T17:00:00")
    friday = _push(prior, _held21(current, "4", "2026-05-22T17:00:00"), 21)
    assert (friday.pushed, friday.reason, friday.why) == (
        (),
        "constraint",
        "A constraint: it carries a Start No Earlier Than constraint dated with no working time "
        "before its start.",
    )
    morning = _push(prior, _held21(current, "4", "2026-05-22T08:00:00"), 21)
    assert (morning.pushed, morning.reason) == ((), "undriven")
    early = _moved(current, 21, Start="2026-05-22T17:00:00")
    after = _push(prior, _held21(early, "4", "2026-05-23T10:00:00"), 21)
    assert (after.pushed, after.reason) == ((), "undriven")


def _undriven14(status: str, constraint: str, **when: str) -> tuple[str, str]:
    """Hard_File_updated → _updated2 with UID 14 (24-hour calendar 10, ONE block; the project
    starts at 08:00) given a 100 h lead on its link from 7 in both files, so nothing drives it,
    and in CURRENT the status date, a new Start No Earlier Than and 14's dates as given."""
    prior, current = (_link(x, 14, 7, LinkLag=str(-100 * 600), LagFormat="5") for x in _hard_24h(0))
    current = _moved(_status(current, status), 14, **when)
    current = _set(_set(current, 14, "ConstraintType", "4"), 14, "ConstraintDate", constraint)
    return prior, current


def test_a_status_day_constraint_is_measured_on_the_tasks_own_calendar() -> None:
    """Re-verify N7. The working time between a start constraint and the start is measured on the
    TASK's calendar. UID 14 on its 24-hour calendar (:func:`_undriven14`), the status date Thu
    10-29 17:00, an SNET at Thu 17:00 and a start at Fri 08:00: 15 working hours lie between them
    on 14's calendar (none on the project's) — "undriven". Red on the ``n1_projruler`` mutant
    (the gap measured on ``rulers.project``), which reads "constraint ... dated on the status
    date"."""
    push = _push(
        *_undriven14(
            "2026-10-29T17:00:00",
            "2026-10-29T17:00:00",
            Start="2026-10-30T08:00:00",
            Finish="2026-11-02T08:00:00",
        ),
        14,
    )
    assert (push.pushed, push.reason) == ((), "undriven")


def test_a_start_constraint_in_the_one_block_window_is_refused_by_name() -> None:
    """Re-verify N9 (lead A189's round-3 ruling): a start constraint's date, or the task's start,
    between midnight and the project start's time of day on a one-block calendar is refused by
    name — "window" — as F2's link ends are, never measured. UID 14 (:func:`_undriven14`), the
    status date Fri 10-30 17:00, an SNET at Fri 02:00 and a start at Fri 08:00: 6 working hours
    lie between them, but the ruler reads 02:00 as 08:00 and the gap as 0 — it read "constraint
    ... dated on the status date" on ``66ad7ce``. And the START in the window: 7 → 14 made
    finish-to-finish (so no link end is in it), an SNET at Thu 17:00 and a start at Fri 02:00 —
    the ruler reads 15 hours where 9 lie: "window", never "undriven". Red on the ``n9_nowindow``
    mutant (the check removed: "constraint", then "undriven"), and each half on its own on
    ``n9_dateonly`` / ``n9_startonly``. The sentence names the constraint, never a link: no link
    is counted."""
    date = _push(
        *_undriven14(
            "2026-10-30T17:00:00",
            "2026-10-30T02:00:00",
            Start="2026-10-30T08:00:00",
            Finish="2026-11-02T08:00:00",
        ),
        14,
    )
    assert (date.pushed, date.reason, date.count, date.why) == (
        (),
        "window",
        0,
        "Not traced: the date of its Start No Earlier Than constraint or its start falls between "
        "midnight and the project start's time of day on a calendar with one working block (a "
        "24-hour calendar, say), where this program cannot measure the working time between "
        "them.",
    )
    prior, current = _undriven14(
        "2026-10-29T17:00:00",
        "2026-10-29T17:00:00",
        Start="2026-10-30T02:00:00",
        Finish="2026-11-02T08:00:00",
    )
    start = _push(_link(prior, 14, 7, Type="0"), _link(current, 14, 7, Type="0"), 14)
    assert (start.pushed, start.reason, start.count) == ((), "window", 0)
    # the short form (LODESTAR 2.8.1) is true of BOTH: here the constraint's date is measurable
    # and the start is not, so a form that named the date alone was untrue (verifier A192, F5)
    assert (
        start.short
        == date.short
        == ("not traced: the date of its Start No Earlier Than constraint or its start")
    )


def test_the_order_of_the_reasons_is_pinned() -> None:
    """Where two reasons hold, the earlier of :data:`REASONS` is given: the order is the rule's.
    v3→v4 UID 15 with a constraint AND a leveling delay AND summary logic reads "constraint";
    without the constraint "leveling"; without both "summary"; with none "own".

    FIXER NOTE (verify F2 / F4, lead A189's rulings): "window" (a refusal, like "lag") and
    "inactive" are inserted after "lag"; every other reason keeps its order."""
    assert sp.REASONS == (
        "summary-task",
        "lag",
        "window",
        "inactive",
        "constraint",
        "leveling",
        "summary",
        "sequence",
        "own",
        "none",
        "undriven",
    )
    v3, v4 = _tp4(3), _add_link(_tp4(4), 15, 0)
    leveled = _set(v4, 15, "LevelingDelay", "4800")
    start15 = re.search(r"<Start>([^<]*)</Start>", v4[slice(*_task_block(v4, 15))]).group(1)  # type: ignore[union-attr]
    held = _set(_set(leveled, 15, "ConstraintType", "4"), 15, "ConstraintDate", start15)
    assert [_push(v3, x, 15).reason for x in (held, leveled, v4, _tp4(4))] == [
        "constraint",
        "leveling",
        "summary",
        "own",
    ]
    # a refusal comes before a push: an unmeasurable lag on one link refuses the task
    lagged = _link(_tp4(4), 24, 16, LinkLag="4800", LagFormat="8")
    assert _push(_tp4(3), lagged, 24).reason == "lag"


def test_a_reason_outside_the_list_has_no_sentence() -> None:
    with pytest.raises(ValueError):
        sp.reason_sentence("guess")
    assert sp.reason_sentence("") == ""


# ── the population: any drift in the rule goes red by count ─────────────────────────────────────


def _census(prior: str, current: str) -> tuple[int, dict[str, int]]:
    was, now = _read(GOLDEN / prior), _read(GOLDEN / current)
    slipped = _slipped(was, now)
    counts: Counter[str] = Counter()
    for push in sp.pushes(was, now, slipped).values():
        if push.pushed:
            counts["pushed"] += 1
            counts["tie"] += len(push.pushed) > 1
            counts["logic added"] += bool(push.added)
        else:
            counts[push.reason] += 1
    return len(slipped), dict(counts)


@pytest.mark.parametrize(
    ("prior", "current", "expected"),
    [
        (
            "fuse_ltf/Large_Test_File.mspdi.xml.gz",
            "fuse_ltf/Large_Test_File2.mspdi.xml.gz",
            (713, {"pushed": 618, "tie": 18, "logic added": 0, "leveling": 1, "own": 94}),
        ),
        (
            "fuse_hardfile/Hard_File.mspdi.xml.gz",
            "fuse_hardfile/Hard_File_updated.mspdi.xml.gz",
            (
                16,
                {
                    "pushed": 11,
                    "tie": 0,
                    "logic added": 0,
                    "constraint": 1,
                    "leveling": 2,
                    "own": 1,
                    "none": 1,
                },
            ),
        ),
        (
            "fuse_hardfile/Hard_File_updated.mspdi.xml.gz",
            "fuse_hardfile/Hard_File_updated2.mspdi.xml.gz",
            (
                88,
                {
                    "pushed": 83,
                    "tie": 0,
                    "logic added": 0,
                    "constraint": 1,
                    "leveling": 1,
                    "sequence": 1,
                    "own": 2,
                },
            ),
        ),
        (
            "fuse_hardfile/Hard_File_updated2.mspdi.xml.gz",
            "fuse_hardfile/Hard_File_updated3.mspdi.xml.gz",
            (
                69,
                {
                    "pushed": 58,
                    "tie": 1,
                    "logic added": 0,
                    "constraint": 8,
                    "leveling": 2,
                    "own": 1,
                },
            ),
        ),
        (
            "project2_5/Project2.mspdi.xml",
            "project2_5/Project5.mspdi.xml",
            (
                101,
                {
                    "pushed": 91,
                    "tie": 3,
                    "logic added": 3,
                    "constraint": 3,
                    "leveling": 6,
                    "own": 1,
                },
            ),
        ),
        (
            "ssi_uid152/Large_Test_File.mspdi.xml.gz",
            "ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
            (492, {"pushed": 372, "tie": 13, "logic added": 0, "leveling": 7, "own": 113}),
        ),
    ],
)
def test_population_counts_by_class(prior: str, current: str, expected: object) -> None:
    """Every slipped task (not a summary) of LTF → LTF2 and the Hard_File chain, by class.

    LTF → LTF2 (713 slipped): 619 pushed = 608 started in neither file + 1 started between the
    files + 2 whose Actual Start PRIOR holds and CURRENT does not (not started now, so judged on
    every link) + 8 started in both pushed through an FF/SF link; 94 "own" = 79 started in both
    that no FF/SF link pushed + 15 whose driving links did not move; 18 of the pushed are ties.
    Hard_File → _updated: UID 187 started between the files and has NO link into it — "none"
    (the literal rule read it "own ... its start is history"). Hard_File_updated → _updated2: 19
    of the 83 pushed started between the files.

    LEAD NOTE (A188's started-at-PRIOR ruling, 2026-12-20): the builder pinned the literal rule
    (Actual Start in CURRENT): 618 / 95; 9 / own 2; 64 / own 22. Every move was reconciled by
    started-state class (scratchpad ``reconcile.py``) before it was re-pinned: each is a task that
    started between the files or lost its Actual Start, and no other count moved.
    The recon of 2026-12-20 counted 617
    driving-and-moved, 41 driving-not-moved, 55 with a positive minimum and 20 ties — over EVERY
    link (no started rule) and with "driving" at a minimum of AT MOST 0. Under one working day
    (this rule, the engine's axis) UIDs 3849 (440 minutes) and 5324 (153) drive too: 619 / 41 /
    53; of the 20 ties at the minimum one is at a day or more, so 19 drive. The started rule then
    takes every started task's FS/SS links out of the judging: 6956, the one minimum below zero,
    is started and reads "own". Red on the threshold, moved-test and started-rule mutants by
    count.

    FIXER NOTE (verify F1-F4, lead A189's rulings of 2026-12-20; re-pinned ONCE, every move
    reconciled task by task against 2c8b219 and against the verifier's independent parser and
    calendar arithmetic, extended to the ruled rule: 0 per-task differences on all five pairs):
    * LTF → LTF2: pushed 619 → 618, leveling 0 → 1 — UID 5324 (pushed by 5323 before) now names
      its leveling delay, which GREW; tie 18, own 94 unchanged;
    * Hard_File → _updated: pushed 9 → 11, leveling 4 → 2 — UIDs 178 and 179, whose delays shrank,
      are pushed by 147 once the delay is counted (F1); 157 and 386 (delays grown from none) stay
      "leveling"; constraint 1, own 1, none 1 unchanged;
    * Hard_File_updated → _updated2: unchanged (88: pushed 83, constraint 1, leveling 1, sequence
      1, own 2);
    * Project2 → Project5 (NEW pin; on 2c8b219: pushed 77, tie 3, logic added 3, constraint 3,
      leveling 20, own 1): pushed 91, leveling 6 — 14 leveled tasks whose delay did not grow are
      pushed by the predecessor that moved (59, 64, 71, 72, 83, 96, 97, 105, 121, 122, 124, 129,
      130, 144);
    * LTF → LTF_Leveled (NEW pin; on 2c8b219: pushed 375, tie 14, constraint 25, leveling 4, own
      88): pushed 372, tie 13, constraint 0, leveling 7, own 113 — the 25 "constraint" rows held
      their start at the same SNET in both files (F3: "own"); 5269, 5278 (a tie), 5284 and 5320
      name their GROWN delay instead of a predecessor; 5282 (delay shrank) is pushed by 6465.
    No pair moves by "window" (F2) or "inactive" (F4).

    FIXER NOTE (re-verify N1, lead A189's round-2 ruling): Hard_File_updated2 → _updated3 is
    pinned NEW. On ``4308620``: 69 slipped — pushed 58, tie 1, logic added 0, constraint 10, own 1;
    now constraint 8, leveling 2 — UIDs 267 and 403, whose Start No Earlier Than at the status
    date lies 6,960 and 2,280 working minutes before their start, name their leveling delay. A
    per-task census of all 13 pairs (these six, _updated3 → _updated4_24h and → _updated3_24hr,
    TP4 v1..v5) against ``4308620`` differs on those two rows and no other; no other pin moves."""
    assert _census(prior, current) == expected


def test_one_pass_over_the_links_not_a_trace_per_slip() -> None:
    """LTF2's 713 slips over its 2,698 links: each slipped task costs its OWN links — the module
    never calls ``driving_slack`` (a whole trace per target)."""
    source = Path(sp.__file__).read_text(encoding="utf-8")
    assert "driving_slack(" not in source and "_driving_slip" not in source


# ── SF links and the network filter (verify F5, 2026-12-20: four mutants survived) ─────────────


def _sf_lagged(xml: str, uid: int, pred: int, schedule_xml: str) -> str:
    """``xml`` with task ``uid``'s link from ``pred`` made SF (Type 2) and its lag set so the
    link leaves exactly 0 in ``schedule_xml`` (CURRENT): its free time, measured as the module
    measures it, as the lag."""
    current = sr.read_mspdi(_link(schedule_xml, uid, pred, Type="2").encode())
    tasks = {t.uid: t for t in current.tasks}
    link = next(k for k in current.links if (k.pred, k.succ) == (pred, uid))
    assert link.kind == "SF"
    free = link_free(
        link, Rulers(current).of(tasks[uid]), {uid: _dates(tasks[uid]), pred: _dates(tasks[pred])}
    )
    return _link(xml, uid, pred, Type="2", LinkLag=str(free * 10))


def test_an_sf_link_is_controlled_by_its_predecessors_start() -> None:
    """v4→v5 UID 24 with its link from 21 taken off (in both files) and its link from 22 made SF,
    lagged to leave 0 in CURRENT — so 22 drives it (16 and 23 leave days). An SF link is
    controlled by its predecessor's START: with PRIOR's 22 starting a week earlier and finishing
    where CURRENT's does, 22 pushed 24; with PRIOR's 22 finishing a week earlier and starting
    where CURRENT's does, it did not (its own slip, naming 22). Red on the ``sfend`` mutant (SF
    controlled by the finish): both answers swap."""
    v4, v5 = (_unlink(_tp4(v), 24, 21) for v in (4, 5))
    current = _sf_lagged(v5, 24, 22, v5)
    prior = _sf_lagged(v4, 24, 22, v5)
    start_moved = _set(prior, 22, "Start", "2026-04-20T08:00:00")
    push = _push(start_moved, current, 24)
    assert (push.pushed, push.reason) == ((22,), "")
    finish_moved = _set(prior, 22, "Finish", "2026-05-15T17:00:00")
    push = _push(finish_moved, current, 24)
    assert (push.pushed, push.reason, push.named) == ((), "own", (22,))


def test_a_task_started_in_both_files_is_pushed_through_an_sf_link() -> None:
    """v3→v4 UID 15, started in BOTH files (Actual Start 02-09), its one link (from 13) made SF in
    both and lagged to leave 0 in CURRENT, with PRIOR's 13 starting a week earlier: an SF link
    bears on 15's FINISH, so it is judged though 15's start is history — 13 pushed 15. Red on the
    ``onfinish`` mutant (SF left out of the links a started task is judged on: "own") and on the
    ``sfend`` mutant (13's finish did not move)."""
    v4 = _tp4(4)
    current = _sf_lagged(v4, 15, 13, v4)
    prior = _set(_sf_lagged(_tp4(3), 15, 13, v4), 13, "Start", "2026-01-19T08:00:00")
    push = _push(prior, current, 15)
    assert (push.pushed, push.reason) == ((13,), "")


def test_an_inactive_slipped_task_is_never_pushed() -> None:
    """v4→v5 UID 24 made inactive in CURRENT, its four links kept (21 still drives it at 0 and
    moved): an inactive task is not in the schedule's logic, so no link into it is judged and no
    predecessor is claimed. Red on the ``notinnet`` mutant (the network filter on the slipped
    task removed: 21 listed)."""
    push = _push(_tp4(4), _set(_tp4(5), 24, "Active", "0"), 24)
    assert push.pushed == ()


# ── verify F1-F4 (lead A189's rulings, 2026-12-20) ──────────────────────────────────────────────


def _golden_push(prior: str, current: str, uids: list[int]) -> dict[int, sp.Push]:
    return sp.pushes(_read(GOLDEN / prior), _read(GOLDEN / current), uids)


def test_a_leveling_delay_counts_in_the_relationship_slack() -> None:
    """F1. A leveled task's start is its predecessor's controlling end plus the link's lag PLUS
    its own leveling delay, in the delay's own format (MS Project's placement of a leveled start).
    Hard_File → _updated UIDs 178 and 179: the only predecessor 147 moved 17 days and, with the
    elapsed delay (format 8) counted, leaves them 0 — pushed by 147; their delays SHRANK (43200 →
    23400, 37800 → 14400 tenths of a minute), so the delay is not why they slipped. 157 and 386:
    a delay that GREW from none — "leveling", though their predecessor moved and drives. Project2
    → Project5 UID 59: its delay unchanged (100800), predecessor 58 moved 99 days — pushed by 58;
    UID 124 (delay 504000 → 302400) pushed by 122. Each was "leveling" before (red on 2c8b219)."""
    hard = _golden_push(
        "fuse_hardfile/Hard_File.mspdi.xml.gz",
        "fuse_hardfile/Hard_File_updated.mspdi.xml.gz",
        [157, 178, 179, 386],
    )
    assert {u: p.text or p.reason for u, p in hard.items()} == {
        157: "leveling",
        178: "147",
        179: "147",
        386: "leveling",
    }
    p5 = _golden_push("project2_5/Project2.mspdi.xml", "project2_5/Project5.mspdi.xml", [59, 124])
    assert {u: p.text or p.reason for u, p in p5.items()} == {59: "58", 124: "122"}


def _leveled(xml: str, uid: int, tenths: int, fmt: int) -> str:
    return _set(_set(xml, uid, "LevelingDelay", str(tenths)), uid, "LevelingDelayFormat", str(fmt))


def test_a_leveling_delay_is_counted_in_its_own_format() -> None:
    """F1, the formats. v4→v5 UID 21 (FS from 19, which moved; FS from 18, which leaves weeks)
    with CURRENT's 21 starting two working days later (Wed 05-27, its finish two later too).
    A WORKING delay of two days (9600 tenths, format 7) in both files fills the gap: 19 drives at
    0 and moved — pushed by 19. An ELAPSED delay of two days (28800, format 8) in both files ends
    on Sunday 05-24 17:00 (19 finishes Friday 17:00) and leaves the two working days: nothing
    moved drives it — "leveling". The working delay GROWN from none in PRIOR: "leveling", though
    19 drives and moved. Red on 2c8b219 (the first read "leveling": no delay was counted)."""
    current = _set(
        _set(_tp4(5), 21, "Start", "2026-05-27T08:00:00"), 21, "Finish", "2026-06-16T17:00:00"
    )
    working = _push(_leveled(_tp4(4), 21, 9600, 7), _leveled(current, 21, 9600, 7), 21)
    assert (working.pushed, working.reason) == ((19,), "")
    elapsed = _push(_leveled(_tp4(4), 21, 28800, 8), _leveled(current, 21, 28800, 8), 21)
    assert (elapsed.pushed, elapsed.reason) == ((), "leveling")
    grown = _push(_tp4(4), _leveled(current, 21, 9600, 7), 21)
    assert (grown.pushed, grown.reason) == ((), "leveling")
    assert grown.why == "A leveling delay: the file delays it by leveling."


def test_a_working_delays_half_minute_is_rounded_up() -> None:
    """Re-verify N5. A WORKING delay is stored in tenths of a minute and counted rounded half up.
    The case of :func:`test_a_leveling_delay_is_counted_in_its_own_format` (CURRENT's 21 two
    working days, 960 minutes, after 19's finish) with 4805 tenths (480.5 minutes, format 7) in
    both files: 481 minutes counted leave 479 — under one working day, so 19 drives, and it moved:
    pushed by 19. Rounded down (480) the link would leave exactly a day and 21 read "leveling".
    Red on the ``workround`` mutant (``tenths // 10``). The year-9999 guard beside it is not
    reachable from a file MS Project writes (its dates end in 2149): recorded, not tested."""
    current = _set(
        _set(_tp4(5), 21, "Start", "2026-05-27T08:00:00"), 21, "Finish", "2026-06-16T17:00:00"
    )
    push = _push(_leveled(_tp4(4), 21, 4805, 7), _leveled(current, 21, 4805, 7), 21)
    assert (push.pushed, push.reason) == ((19,), "")


def _hard_24h(lag_hours: int) -> tuple[str, str]:
    """Hard_File_updated → _updated2 with UID 14 (24-hour calendar 10, one block) given an FS
    lag of ``lag_hours`` working hours (format 5) from UID 7 in both files, and CURRENT's 14
    shifted later by that lag: 14 then starts exactly at 7's finish (Thu 17:00) plus the lag."""
    folder = GOLDEN / "fuse_hardfile"
    prior, current = (
        _bytes(folder / f"Hard_File_updated{n}.mspdi.xml.gz").decode("utf-8") for n in ("", "2")
    )

    def lagged(xml: str, shift: bool) -> str:
        xml = _link(xml, 14, 7, LinkLag=str(lag_hours * 600), LagFormat="5")
        if not shift:
            return xml
        block = xml[slice(*_task_block(xml, 14))]
        for tag in ("Start", "Finish"):
            stored = re.search(rf"<{tag}>([^<]*)</{tag}>", block).group(1)  # type: ignore[union-attr]
            moved = dt.datetime.fromisoformat(stored) + dt.timedelta(hours=lag_hours)
            xml = _set(xml, 14, tag, moved.isoformat())
        return xml

    return lagged(prior, False), lagged(current, True)


def test_a_link_end_in_the_one_block_calendars_early_window_is_refused_by_name() -> None:
    """F2 (the lead's ruling: the engine's ruler is not changed in build 2). On a calendar with
    ONE block the ruler counts a day's minutes from the project start's time of day (08:00), so
    an instant between 00:00 and 08:00 is measured wrongly: 14 starting at Fri 00:00 (7's finish
    Thu 17:00 plus 7 h) has 0 real slack and measured 900 minutes, which read "undriven" on
    2c8b219. Such a link is now refused by name — "window" — never called undriven. With a 3 h
    lag (14 at Thu 20:00) nothing falls in the window and 7 pushed 14 as before."""
    push = _push(*_hard_24h(7), 14)
    assert (push.pushed, push.reason, push.count) == ((), "window", 1)
    assert push.why == (
        "Not traced: 1 logic link into it ends between midnight and the project start's time of "
        "day on a calendar with one working block (a 24-hour calendar, say), where this program "
        "cannot measure working time."
    )
    assert _push(*_hard_24h(3), 14).pushed == (7,)


def _moved(xml: str, uid: int, **when: str) -> str:
    """``xml`` with task ``uid``'s ``Start`` / ``Finish`` set as given (ISO text)."""
    for tag, text in when.items():
        xml = _set(xml, uid, tag, text)
    return xml


def test_an_end_at_exactly_the_project_starts_time_is_measured_not_refused() -> None:
    """Re-verify N2 (a). The window is [00:00, the project start's time) — 08:00 itself is where
    the ruler's day begins, so it measures it. Hard_File_updated → _updated2's UID 14 (24-hour
    calendar, one block) with a 15 h lag from 7 (Thu 17:00) starts at Fri 08:00 exactly: 7 pushed
    14, never "window". Red on the ``window_le`` mutant (``<`` → ``<=``)."""
    push = _push(*_hard_24h(15), 14)
    assert (push.pushed, push.reason) == ((7,), "")


def test_a_predecessor_end_in_the_window_is_refused_by_name() -> None:
    """Re-verify N2 (b). The PREDECESSOR's controlling end in the window is refused too, though
    the successor's end is not. The 7 h case of :func:`_hard_24h` with CURRENT's 7 finishing at
    Fri 02:00 (9 h later) and 14 shifted 9 h with it (Fri 09:00): "window", 1 link. Red on the
    ``window_succonly`` mutant (the predecessor's end not checked), which answers 7."""
    prior, current = _hard_24h(7)
    current = _moved(current, 7, Finish="2026-10-30T02:00:00")  # 7 still starts Thu 08:00
    current = _moved(current, 14, Start="2026-10-30T09:00:00", Finish="2026-11-03T00:00:00")
    push = _push(prior, current, 14)
    assert (push.pushed, push.reason, push.count) == ((), "window", 1)


def test_an_ff_links_successor_finish_in_the_window_is_refused_by_name() -> None:
    """Re-verify N2 (c). For an FF (or SF) link the successor end measured is its FINISH. The 7 h
    case of :func:`_hard_24h` with 7 → 14 made finish-to-finish (Type 0) in both files and
    CURRENT's 14 starting Fri 10:00 (outside the window) and finishing Sat 02:00 (inside it):
    "window", 1 link. Red on the ``window_succstart`` mutant (the successor's START measured for
    every type)."""
    prior, current = (_link(x, 14, 7, Type="0") for x in _hard_24h(7))
    current = _moved(current, 14, Start="2026-10-30T10:00:00", Finish="2026-10-31T02:00:00")
    push = _push(prior, current, 14)
    assert (push.pushed, push.reason, push.count) == ((), "window", 1)


def test_an_fnet_earlier_on_the_finish_day_holds_nothing() -> None:
    """Re-verify N3. A finish constraint is dated on the finish when its date IS the stored
    finish, not the same day: v4→v5 UID 21 (not driven; finish Fri 06-12 17:00) with a new
    Finish No Earlier Than at 06-12 08:00 stays "undriven". Red on the ``fin_datecmp`` mutant
    (a date-only comparison), which reads "constraint"."""
    prior, current = _undriven21(4), _undriven21(5)
    assert _finish_of(current, 21) == "2026-06-12T17:00:00"
    push = _push(prior, _held21(current, "6", "2026-06-12T08:00:00"), 21)
    assert (push.pushed, push.reason) == ((), "undriven")


def test_a_start_constraint_that_did_not_change_is_not_why_a_task_slipped() -> None:
    """F3. "constraint" only when the start moved later or the constraint is new or moved, and
    its date is the new start. LTF → LTF_Leveled UID 1457: start 2025-02-14 08:00 in both files,
    the same Start No Earlier Than in both, only the finish moved — "own" (it read "constraint"
    on 2c8b219). v3→v4 UID 15 (started, start unchanged) with the same SNET dated on its start in
    BOTH files: "own"; the SNET in v4 only (new): "constraint"."""
    leveled = _golden_push(
        "ssi_uid152/Large_Test_File.mspdi.xml.gz",
        "ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
        [1457],
    )
    assert leveled[1457].reason == "own"
    assert leveled[1457].why == (
        "Its own duration or progress: it carries the same Start No Earlier Than constraint "
        "dated on its start in both files, the end it holds did not move later, and none of its "
        "predecessors drives it."
    )
    v4 = _tp4(4)
    start15 = re.search(r"<Start>([^<]*)</Start>", v4[slice(*_task_block(v4, 15))]).group(1)  # type: ignore[union-attr]

    def held(xml: str) -> str:
        return _set(_set(xml, 15, "ConstraintType", "4"), 15, "ConstraintDate", start15)

    assert _push(held(_tp4(3)), held(v4), 15).reason == "own"
    assert _push(_tp4(3), held(v4), 15).reason == "constraint"
    # dated on its start means AT its start: the same day at 13:00 holds nothing (red on a
    # date-only comparison, the verifier's fourth surviving mutant)
    noon = _set(_set(v4, 15, "ConstraintType", "4"), 15, "ConstraintDate", "2026-02-09T13:00:00")
    assert _push(_tp4(3), noon, 15).reason == "own"


def test_a_finish_constraint_dated_on_the_finish_is_a_constraint() -> None:
    """F4. v4→v5 UID 21 not driven (its link from 19 given a day-and-a-half lead) carrying a
    Finish No Earlier Than or a Must Finish On dated on its stored finish: "constraint", with a
    sentence of its own; a Finish No Later Than holds nothing there and it stays "undriven".
    Each read "undriven" on 2c8b219, whose sentence says the file records no constraint."""
    prior, current = (_link(_tp4(v), 21, 19, LinkLag="-7200") for v in (4, 5))
    finish21 = _finish_of(_tp4(5), 21)
    got = {}
    for code in ("6", "3", "7"):
        held = _set(_set(current, 21, "ConstraintType", code), 21, "ConstraintDate", finish21)
        got[code] = _push(prior, held, 21)
    assert {code: p.reason for code, p in got.items()} == {
        "6": "constraint",
        "3": "constraint",
        "7": "undriven",
    }
    assert got["6"].why == (
        "A constraint: it carries a Finish No Earlier Than constraint dated on its finish."
    )
    assert (
        got["3"].why == "A constraint: it carries a Must Finish On constraint dated on its finish."
    )


def test_an_inactive_slipped_task_is_refused_by_name() -> None:
    """F4. v4→v5 UID 24 made inactive in CURRENT (its four links kept): never "none" ("no task in
    the schedule's logic comes before it" is false — four do), but a refusal of its own. It read
    "none" on 2c8b219."""
    inactive = _set(_tp4(5), 24, "Active", "0")
    push = _push(_tp4(4), inactive, 24)
    assert (push.pushed, push.reason) == ((), "inactive")
    # before any fact of the task's own: with a new Start No Earlier Than on its start, too
    start24 = re.search(r"<Start>([^<]*)</Start>", inactive[slice(*_task_block(inactive, 24))])
    held = _set(_set(inactive, 24, "ConstraintType", "4"), 24, "ConstraintDate", start24.group(1))  # type: ignore[union-attr]
    assert _push(_tp4(4), held, 24).reason == "inactive"
    assert push.why == (
        "An inactive task: it is not part of the schedule's logic, so no predecessor link is "
        "traced to it."
    )
