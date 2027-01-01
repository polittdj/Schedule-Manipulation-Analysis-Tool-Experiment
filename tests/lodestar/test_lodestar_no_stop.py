"""LODESTAR 2.7, build 2, debt A (REVIEW-B N2; the operator's ruling of 2026-12-20: "name it, no
shading, no invented number"): a task IN PROGRESS — more than 0 % and less than 100 %, not a
summary, not a milestone — whose file stores no Stop date, or a Stop that is not after its
Start, is drawn WITHOUT SHADING (ruling 24: MS Project's progress bar ends at Stop, and LODESTAR
never guesses a span). Until 2.7 the page said nothing of it. Now the studio PAGE names it under
"Bars drawn without shading", with a sentence and a reason of its own
(``lodestar_schedule.NO_STOP``) — page only, like the stops: the slide, every export, the record
and the document's notes are unchanged (its done part stays ``None``; no Stop is derived).

The witness is a committed fixture, not one written here: ``TP1_Library_Progressed.xml`` stores no
Stop on any task; its Unique IDs 14, 21 and 22 are 60 %, 40 % and 30 % complete.

Seen red first on the tree before debt A (``abc21c37``): ``unshaded_why`` answered ``""`` for all
three and the page carried no "unshaded" notice (the probe and the ids below).
"""

from __future__ import annotations

import dataclasses
import html
import re
from pathlib import Path
from xml.sax.saxutils import escape

from schedule_page import Server
from test_lodestar_stopped_tasks import _members

from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls

REPO = Path(__file__).resolve().parents[2]
TP1 = REPO / "tests" / "fixtures" / "test_projects" / "TP1_Library_Progressed.xml"
#: TP1's in-progress tasks, by Unique ID, and their stored percent complete (read off the file).
IN_PROGRESS = {14: 60.0, 21: 40.0, 22: 30.0}
#: TP1 drawn under a mapping every task of it answers: the WBS as the swimlane, Active as the flag.
MAP = sr.FieldMapping(lane="std:WBS", include="std:Active")
#: The page's words (default words, the operator's to change).
#: lead note: 2.10 writes the % complete after the name, so "cannot tell how much of the bar is
#: done" was no longer so; the end of the sentence says what the number is.
NO_STOP_WORDS = (
    "bars are drawn without shading: each is in progress and the file records no Stop date for "
    "it, so there is no date to shade to. The number after each name is the file's own % complete."
)


def _schedule() -> sr.Schedule:
    return sr.read_mspdi(TP1.read_bytes(), TP1.name)


def test_the_fixture_is_the_premise() -> None:
    """The premise, read off the reader: TP1 stores no Stop on any task, and exactly 14, 21 and
    22 are in progress (non-summary, non-milestone, 0 < percent < 100)."""
    tasks = _schedule().tasks
    assert all(not ls.value(t, "std:Stop") for t in tasks)
    found = {
        t.uid: t.percent
        for t in tasks
        if not t.summary and not t.milestone and t.percent is not None and 0 < t.percent < 100
    }
    assert found == IN_PROGRESS


def test_an_in_progress_task_with_no_stop_is_named_and_nothing_else_moves() -> None:
    """``unshaded_why`` names exactly the three in-progress tasks with :data:`ls.NO_STOP`; every
    task's done part is what it was (``None`` for the three: no span is derived), and the drawn
    document names the three."""
    schedule = _schedule()
    why = {t.uid: ls.unshaded_why(t) for t in schedule.tasks if ls.unshaded_why(t)}
    assert why == {uid: ls.NO_STOP for uid in IN_PROGRESS}
    data = TP1.read_bytes()
    doc = ls.document(schedule, MAP, source=TP1.name, digest=ls.digest(data))
    parts = {int(it.uid): it.done_part for it in doc.items}
    assert {uid: parts[uid] for uid in IN_PROGRESS} == dict.fromkeys(IN_PROGRESS)
    named = ls.unshaded_named(doc, [it.key for it in doc.items])
    assert [(uid, w) for uid, _name, w in named] == [(uid, ls.NO_STOP) for uid in IN_PROGRESS]


def test_a_stop_not_after_its_start_has_a_reason_of_its_own() -> None:
    """A Stop the file stores ON the task's Start (or before it) gives no span either — never a
    guess — but the file DOES record a Stop, so the reason is :data:`ls.STOP_NOT_AFTER`, not
    :data:`ls.NO_STOP`.

    FIXER NOTE (verify F6, lead A189's ruling): this was
    ``test_a_stop_not_after_its_start_is_no_stop_too``, asserting ``NO_STOP`` — whose words
    ("the file records no Stop date") are false of such a file. The cases are kept; the
    expected reason is the ruled one."""
    (task,) = [t for t in _schedule().tasks if t.uid == 14]
    assert task.start is not None
    for stop in (task.start, task.start.replace(year=task.start.year - 1)):
        held = {**dict(task.values), "std:Stop": stop.isoformat()}
        moved = dataclasses.replace(task, values=tuple(held.items()))
        assert ls.unshaded_why(moved) == ls.STOP_NOT_AFTER


def _notice(markup: str) -> str:
    found = re.search(
        r'<div class="aismat-caveat[^"]*" role=alert data-notice="unshaded">.*?</ul>', markup, re.S
    )
    return found.group(0) if found else ""


def test_the_timeline_page_names_the_three_bars_and_no_export_says_so() -> None:
    """Through the real routes: the page says, once, that three bars are drawn without shading
    because the file records no Stop, and lists each by Unique ID and name with its reason; no
    export carries a word of it; a restore of the deck (no schedule) draws them unshaded as
    before and says nothing."""
    s = Server.start()
    try:
        s.drop("TP1.xml", TP1.read_bytes())
        s.press("/onepager/mapping", {"slot": "list", "lane": MAP.lane, "include": MAP.include})
        live = s.state.onepager
        assert live is not None and {14, 21, 22} <= {int(it.uid) for it in live.items}
        notice = html.unescape(_notice(s.page("timeline").text))
        assert f"3 {NO_STOP_WORDS}" in notice, notice
        names = {t.uid: t.name for t in _schedule().tasks}
        items = re.findall(r"<li>(.*?)</li>", notice, re.S)
        assert items == [
            f"Unique ID {uid} — {names[uid]} — in progress, the file records no Stop date"
            for uid in IN_PROGRESS
        ]
        assert "could not be read" not in notice and "work stoppages" not in notice
        for fmt in ("pptx", "pdf", "xlsx"):
            text = _members(s.export(fmt, "timeline"))
            # the grep sees the slide's words (a name as written, or XML-escaped)
            assert any(f.encode() in text for f in (names[14], escape(names[14]))), fmt
            assert b"no Stop date" not in text and b"without shading" not in text, fmt
        assert not [n for n in live.notes if "Stop" in n or "shading" in n]
        exported = s.export("pptx", "timeline")
        s.press("/onepager/clear", {})
        s.drop("export.pptx", exported, kind="restore")
        assert s.state.onepager is not None and s.state.onepager.schedule is None
        assert _notice(s.page("timeline").text) == ""
    finally:
        s.close()


EVM1 = REPO / "tests" / "fixtures" / "golden" / "evm" / "EVM1.mspdi.xml"
#: The page's words for a Stop the file DOES record, on or before the Start (verify F6).
#: lead note: its end, as above (LODESTAR 2.10).
STOP_NOT_AFTER_WORDS = (
    "bar is drawn without shading: it is in progress and the Stop date the file records for it "
    "is not after its Start, so there is nothing to shade. The number after its name is the "
    "file's own % complete."
)


def test_a_stored_stop_not_after_its_start_is_said_as_such() -> None:
    """Verify F6: EVM1.mspdi.xml — written by MS Project (SaveVersion 14) — stores UID 17's Stop
    ON its Start (2012-08-14 08:00) at 99 %. Through the real routes the page names the bar, but
    never says the file records no Stop date (it records one): its own sentence and reason. Red
    on 2c8b219 ("the file records no Stop date for it").

    Lead note (2026-12-28, ADR-0598): the list WAS that line alone; the summary over the task, 16,
    has no finished part for the same reason, and since 3.1.0 is named after it."""
    s = Server.start()
    try:
        s.drop("EVM1.xml", EVM1.read_bytes())
        s.press(
            "/onepager/mapping",
            {"slot": "list", "lane": "std:Outline Level", "include": "std:Active"},
        )
        notice = html.unescape(_notice(s.page("timeline").text))
        assert "records no Stop date" not in notice, notice
        assert f"1 {STOP_NOT_AFTER_WORDS}" in notice, notice
        items = re.findall(r"<li>(.*?)</li>", notice, re.S)
        assert items == [
            "Unique ID 17 — Task 1 — in progress, the file's Stop date is not after its Start",
            "Unique ID 16 — Phase #1 — summary task in progress, the status date or work left "
            "undone under it is not after its Start",
        ]
    finally:
        s.close()
