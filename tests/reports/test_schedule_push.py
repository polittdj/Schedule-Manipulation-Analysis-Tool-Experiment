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
    started-at-PRIOR ruling); the value is the sentence the module writes, re-pinned whole."""
    v3, v4 = _tp4(3), _tp4(4)
    start15 = re.search(r"<Start>([^<]*)</Start>", v4[slice(*_task_block(v4, 15))]).group(1)  # type: ignore[union-attr]
    cases = {
        "summary-task": (v3, _set(v4, 24, "Summary", "1"), 24),
        "lag": (v3, _link(v4, 24, 22, LinkLag="4800", LagFormat="8"), 24),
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


def test_a_constraint_on_the_status_date_is_a_constraint() -> None:
    """v3→v4 UID 15 with a Must Start On dated on v4's status date (2026-04-30), not its start."""
    current = _set(
        _set(_tp4(4), 15, "ConstraintType", "2"), 15, "ConstraintDate", "2026-04-30T08:00:00"
    )
    push = _push(_tp4(3), current, 15)
    assert (
        push.why == "A constraint: it carries a Must Start On constraint dated on the status date."
    )


def test_the_order_of_the_reasons_is_pinned() -> None:
    """Where two reasons hold, the earlier of :data:`REASONS` is given: the order is the rule's.
    v3→v4 UID 15 with a constraint AND a leveling delay AND summary logic reads "constraint";
    without the constraint "leveling"; without both "summary"; with none "own"."""
    assert sp.REASONS == (
        "summary-task",
        "lag",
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
            (713, {"pushed": 619, "tie": 18, "logic added": 0, "own": 94}),
        ),
        (
            "fuse_hardfile/Hard_File.mspdi.xml.gz",
            "fuse_hardfile/Hard_File_updated.mspdi.xml.gz",
            (
                16,
                {
                    "pushed": 9,
                    "tie": 0,
                    "logic added": 0,
                    "constraint": 1,
                    "leveling": 4,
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
    count."""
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
