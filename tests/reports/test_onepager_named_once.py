"""The Compare CHANGE SUMMARY names each task ONCE, its start before its finish (LODESTAR 2.6).

The operator's request of 2026-12-18 (``docs/STATE/lodestar-2.4-build/wip/notes/session20/
NEXT-BUILD-REQUEST.md``, verbatim there): "When there is only one task in a swimlane there is no
reason to note 'worst slip' and the task name and the delta for the start and finish twice. Just
list it once. Also, when there is more than one task in a swimlane you can list worst slip and
the task name and the delta for the start and finish but don't list the same task again. [...]
I also want for all tasks the Start date delta to be listed before the finish date delta."

Lead ruling (build 1): "only one task" is one CHANGED task in that swimlane's box.

* **One changed task:** no ``worst slip`` at all; the task's line once.
* **Several changed tasks:** ``worst slip: <the task's own change line>`` — its name AND its start
  and finish moves, start first — and the task is NOT listed again below.
* **Start first, everywhere:** the change log's sentences (``ChangeEntry.text``: the Excel
  "Change log" sheet, the DATA drawer, the Polaris² page) and the box's lines.

Red-first (2026-12-19, against ``origin/main`` 4dc85376's ``src``, this file unchanged): all
four tests fail BY VALUE — the one-task box reads ``worst slip: Solo burn (+10 cal d)`` beside
the task's own line; the three-task box names ``Alpha deploy`` twice (``worst slip: Alpha deploy
(+30 cal d)``, then its line); the change log reads ``finish … ; start …``; and the small box
ends ``+3 more`` where it shows the worst slip's entry (``+2``).
"""

from __future__ import annotations

import datetime as dt

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import onepager_compare as oc
from schedule_forensics.reports.onepager import OnePagerDoc, OnePagerItem

D = dt.date
TODAY = D(2027, 4, 15)


def _doc(items: list[OnePagerItem], source: str) -> OnePagerDoc:
    return OnePagerDoc(source, "S", tuple(op.keyed(items)), (), ())


def _pair() -> oc.CompareDoc:
    """Swimlane ``One``: a single CHANGED task (it slipped: start +3, finish +10) beside an
    unchanged one. Swimlane ``Three``: three changed tasks — the worst slip (start +5, finish +30),
    a smaller slip (finish +10) and a pull-in (finish -5)."""
    prior = [
        OnePagerItem("One", "Solo burn", D(2027, 3, 1), D(2027, 3, 20), 2),
        OnePagerItem("One", "Steady task", D(2027, 3, 1), D(2027, 3, 20), 3),
        OnePagerItem("Three", "Alpha deploy", D(2027, 5, 1), D(2027, 6, 1), 4),
        OnePagerItem("Three", "Bravo check", D(2027, 5, 1), D(2027, 6, 1), 5),
        OnePagerItem("Three", "Charlie test", D(2027, 5, 1), D(2027, 6, 1), 6),
    ]
    current = [
        OnePagerItem("One", "Solo burn", D(2027, 3, 4), D(2027, 3, 30), 2),
        OnePagerItem("One", "Steady task", D(2027, 3, 1), D(2027, 3, 20), 3),
        OnePagerItem("Three", "Alpha deploy", D(2027, 5, 6), D(2027, 7, 1), 4),
        OnePagerItem("Three", "Bravo check", D(2027, 5, 1), D(2027, 6, 11), 5),
        OnePagerItem("Three", "Charlie test", D(2027, 5, 1), D(2027, 5, 27), 6),
    ]
    return oc.compare_onepager_docs(_doc(prior, "Oct.xlsx"), _doc(current, "Nov.xlsx"))


def _box_text(lane: str) -> str:
    pair = _pair()
    lay = oc.build_compare_layout(pair, TODAY, "Named once", oc.compare_subtitle(pair, TODAY))
    box = next(b for b in lay.summaries if lay.lanes[b.lane].name == lane)
    return " ".join(box.lines)


def test_one_changed_task_has_no_worst_slip_and_its_line_once() -> None:
    text = _box_text("One")
    assert "worst slip" not in text.lower(), text
    assert text.count("Solo burn") == 1, text
    assert "Solo burn: start +3 cal d, finish +10 cal d" in text, text
    # the counts line is the box's as before
    assert text.startswith("slipped 1 · unchanged 1"), text


def test_several_changed_tasks_name_the_worst_slip_once_with_its_start_and_finish() -> None:
    text = _box_text("Three")
    assert "worst slip: Alpha deploy: start +5 cal d, finish +30 cal d" in text, text
    for name in ("Alpha deploy", "Bravo check", "Charlie test"):
        assert text.count(name) == 1, (name, text)
    assert "Bravo check: finish +10 cal d" in text and "Charlie test: finish \u22125 cal d" in text


def test_a_row_whose_start_and_finish_both_moved_reads_start_then_finish() -> None:
    log = {e.name: e for e in oc.change_log(_pair())}
    assert log["Alpha deploy"].changes == (
        "start +5 cal d (5/1/27 to 5/6/27)",
        "finish +30 cal d (6/1/27 to 7/1/27)",
    )
    assert log["Alpha deploy"].text == (
        "start +5 cal d (5/1/27 to 5/6/27); finish +30 cal d (6/1/27 to 7/1/27)"
    )
    alpha = next(r for r in _pair().rows if r.name == "Alpha deploy")
    assert oc.summary_line(alpha) == "Alpha deploy: start +5 cal d, finish +30 cal d"


def test_a_box_too_small_for_every_line_still_names_each_task_once() -> None:
    """The fitting path that cannot show every line (the box's ``+N more`` form): the worst slip
    is still named once, in the head line, and ``N`` counts it as SHOWN — log entries minus the
    entries the box shows, the worst slip's included."""
    pair = _pair()
    rows = [r for r in pair.rows if r.lane == "Three"]
    summary = next(s for s in pair.lanes if s.lane == "Three")
    # a box 14 pt tall holds three lines at the smallest size: the head (two) and the pointer
    box = oc._summary_box(summary, rows, 0, 0.0, 14.0, logged=3)
    assert box.pt == oc.SUMMARY_MIN and len(box.lines) == 3, box.lines
    text = " ".join(box.lines)
    assert text.count("Alpha deploy") == 1, box.lines
    assert box.lines[-1] == "+2 more in the change log", box.lines
