"""Item 2's per-link relationship slack against an independent oracle: SSI's all-predecessors
Directional Path export for focus UID 152 on ``Large_Test_File`` (ADR-0579).

SSI's Driving Slack of a predecessor P is, by definition, the least over P's successors S on the
trace of ``DS(S) + relationship slack(P -> S)``. This module rebuilds each link's slack with
item 2's own arithmetic (``schedule_slack.link_free`` on the successor's ruler, the successor's
leveling delay counted per lead ruling F1, ADR-0578) and asks the export whether it agrees.

The mirror below repeats the four lines of ``schedule_push._push`` that measure one link — the
predecessor's ends shifted by the successor's ELAPSED delay, the successor's WORKING delay
subtracted. A mutant of ``schedule_push._delay`` turns these tests red; a change to how ``_push``
itself applies the delay is caught by ``test_schedule_push.py``'s population pins, not here.
"""

from __future__ import annotations

import datetime as dt
import gzip
import json
from pathlib import Path

from schedule_forensics.reports import schedule_push as sp
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.schedule_slack import Rulers, link_free

GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"
CASE = json.loads((GOLDEN / "ssi_uid152_allpreds" / "case.json").read_text(encoding="utf-8"))
FOCUS = CASE["focus_task_uid"]
#: The two leveled tasks on the trace. SSI shows each at its stored dates minus its elapsed
#: leveling delay, so its OWN driving slack exceeds the stored-date value by that delay, in
#: working days (14 and 7 elapsed days). Item 2 reports no such number (ADR-0579).
OWN_DELAY_DAYS = {5267: 10.0, 5272: 5.0}


def _schedule() -> sr.Schedule:
    data = gzip.decompress((GOLDEN / "ssi_uid152" / "Large_Test_File.mspdi.xml.gz").read_bytes())
    return sr.read_mspdi(data, "Large_Test_File.xml")


def _days(text: str) -> float:
    return float(text.split()[0])  # "0 days", "1 day", "144.5 days" as SSI writes them


def _ssi() -> dict[int, float]:
    slack = {
        r["uid"]: _days(r["driving_slack"]) for r in CASE["rows"] if r["trace"].startswith("Pred")
    }
    slack[FOCUS] = 0.0
    return slack


def _through(schedule: sr.Schedule, *, delay: bool = True) -> dict[int, float]:
    """Each predecessor's least ``SSI(S) + slack(P -> S)`` over its links to a task on the trace,
    in project-calendar days — item 2's link arithmetic, with or without F1's delay."""
    ssi = _ssi()
    tasks = {t.uid: t for t in schedule.tasks}
    rulers = Rulers(schedule)
    per_day = schedule.calendar.minutes_per_day
    best: dict[int, float] = {}
    for link in schedule.links:
        if link.pred == FOCUS or link.pred not in ssi or link.succ not in ssi:
            continue
        succ = tasks[link.succ]
        clock, working = sp._delay(succ) if delay else (dt.timedelta(0), 0)
        dated = {}
        for end in (link.pred, link.succ):
            shift = clock if end != link.succ else dt.timedelta(0)
            start, finish = tasks[end].start, tasks[end].finish
            assert start is not None and finish is not None
            dated[end] = (start + shift, finish + shift)
        free = link_free(link, rulers.of(succ), dated) - working
        value = ssi[link.succ] + free / per_day
        best[link.pred] = min(value, best.get(link.pred, value))
    return best


def test_the_export_is_large_test_files_own_dates() -> None:
    """The oracle is paired with the right file: 784 of 787 rows carry the fixture's stored start
    and finish; the other three are the two leveled tasks (shown un-delayed) and one successor."""
    tasks = {t.uid: t for t in _schedule().tasks}
    off = {
        r["uid"]
        for r in CASE["rows"]
        if (tasks[r["uid"]].start, tasks[r["uid"]].finish)
        != (dt.datetime.fromisoformat(r["start"]), dt.datetime.fromisoformat(r["finish"]))
    }
    assert len(CASE["rows"]) == 787
    assert off == {5267, 5272, 7015}


def test_item_2s_link_slack_reproduces_ssis_driving_slack() -> None:
    """Every one of the 782 predecessors with a link on the trace: SSI's driving slack is exactly
    the least of (successor's SSI slack + item 2's relationship slack) — except the two leveled
    tasks, which SSI reads higher by exactly their own leveling delay (its convention, pinned)."""
    ssi, ours = _ssi(), _through(_schedule())
    assert len(ours) == 782
    wrong = {uid: (ssi[uid], ours[uid]) for uid in ours if abs(ssi[uid] - ours[uid]) > 1e-9}
    assert set(wrong) == set(OWN_DELAY_DAYS)
    assert {uid: ssi[uid] - ours[uid] for uid in wrong} == OWN_DELAY_DAYS


def test_the_link_into_a_leveled_task_agrees_only_with_its_delay_counted() -> None:
    """Lead ruling F1 (ADR-0578), checked against an outside tool: 5271 -> 5272 runs into a task
    leveled 7 elapsed days. With 5272's delay counted, 5271 matches SSI exactly; without it, it
    is off by exactly those 5 working days — so the oracle can tell the two rules apart."""
    ssi, schedule = _ssi(), _schedule()
    assert abs(_through(schedule)[5271] - ssi[5271]) < 1e-9
    assert _through(schedule, delay=False)[5271] - ssi[5271] == 5.0
