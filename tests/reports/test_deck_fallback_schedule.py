"""LODESTAR 2.5, sub-stage B5: a schedule's deck that lost its record (CONTRACT G27), and what no
carrier of a schedule's slide may hold (G35, G36, G49, G51 — and G7's unselected fields).

A PowerPoint export carries its slide's record in a custom XML part; an app that re-saves the
deck may drop that part, and then the restore rebuilds the slide from the item shapes' alt text
(ADR-0544). For a schedule's slide that rebuild must keep what the shapes can carry — each drawn
task's shape and percent complete, written into its alt text from the DOCUMENTS by the export
action (the painter writes what it is handed: attack SK1-01) — and read it back through the
record's POSITIONAL reader, never the sheet parser (G29), and it must NAME what the deck lost with
its record. Nothing of the mapping, the target, a switch, an extra field's value or a slack value
goes into any alt text.

The oracles are never the code under test: the live documents are ``lodestar_schedule``'s (stage
B2), derived from schedules written here in memory; what the sheet parser makes of the same names
is what the fallback must NOT give; the file's properties, the left-out tasks' names, an unselected
field's value and the documents' digests are SENTINELS written into the file here, and every
carrier is searched for them inside its compressed members, with a positive control that the
search sees text.

Each test was seen red first — on the tree before this sub-stage (``build/B5/before/src``), or under
the mutant its docstring names; the commands and summary lines are in the stage's notes.
"""

from __future__ import annotations

import contextlib
import dataclasses
import datetime as dt
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections.abc import Callable
from typing import Any

import pytest

from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager import OnePagerDoc, SlackInfo
from schedule_forensics.reports.pptx import (
    render_onepager_compare_deck_pptx,
    render_onepager_deck_pptx,
)
from schedule_forensics.reports.pptx_read import read_pptx
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as actions
from schedule_forensics.web.onepager import onepager_layout
from schedule_forensics.web.onepager_compare import onepager_compare_layout
from web.onepager_twin import twin_xlsx

CAP = 64 * 1024 * 1024
TODAY = dt.date(2026, 3, 2)
GEN = "LODESTAR 2.5.0"

# --- a schedule, written in memory (2026-03-02 is a Monday; 08-12 and 13-17 on weekdays) ---------

NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, TEXT2, TEXT3, FLAG1 = 188743731, 188743734, 188743737, 188743752
LANE, PHASE, OTHER, FLAG = f"ext:{TEXT1}", f"ext:{TEXT2}", f"ext:{TEXT3}", f"ext:{FLAG1}"
EXTRAS = (PHASE, "std:Duration")
MAPPING = sr.FieldMapping(lane=LANE, include=FLAG, extras=EXTRAS)
_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{day}</DayType><DayWorking>{int(2 <= day <= 6)}</DayWorking>"
    f"{_DAY if 2 <= day <= 6 else ''}</WeekDay>"
    for day in range(1, 8)
)
_CALENDAR = f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{_WEEK}</WeekDays></Calendar>"
_DEFS = "".join(
    f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName><Alias>{alias}"
    "</Alias></ExtendedAttribute>"
    for fid, raw, alias in (
        (TEXT1, "Text1", "Swimlane"),
        (TEXT2, "Text2", "Phase"),
        (TEXT3, "Text3", "Not chosen"),
        (FLAG1, "Flag1", "One Pager"),
    )
)

#: The file's nine properties (G35 as amended, attack SK2-05), each a sentinel no carrier may hold.
#: The Title is also task 0's name, as MPXJ names the project summary task (G51).
PROPERTIES = {
    tag: f"SENTINEL{tag.upper()}QZ5"
    for tag in (
        "Title",
        "Subject",
        "Author",
        "Company",
        "Manager",
        "Category",
        "Keywords",
        "Comments",
        "Name",
    )
}
#: The names of the flagged tasks ``select()`` leaves out — the undrawn target's among them (G49).
LEFT_OUT = {
    10: "SENTINELLEFTLANEQZ5",
    11: "SENTINELLEFTUNDATEDQZ5",
    12: "SENTINELLEFTINACTIVEQZ5",
    13: "SENTINELLEFTREVERSEDQZ5",
    14: "SENTINELUNDRAWNTARGETQZ5",
}
#: A field the operator did not select (G7: no unselected field of the schedule ever leaves).
UNSELECTED = "SENTINELUNSELECTEDQZ5"
#: A selected extra field's values: in the record, never in an alt text (G27).
PHASES = ("PHASEVALUEONEQZ5", "PHASEVALUETWOQZ5")


def _at(day: int, hour: int = 8) -> str:
    return f"2026-03-{day:02d}T{hour:02d}:00:00"


def _ext(fid: int, stored: str) -> str:
    return f"<ExtendedAttribute><FieldID>{fid}</FieldID><Value>{stored}</Value></ExtendedAttribute>"


def _link(pred: int) -> str:
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
    )


def _task(
    uid: int,
    start: str = "",
    finish: str = "",
    *kids: str,
    name: str | None = None,
    lane: str = "Lane A",
    flagged: bool = True,
    phase: str = "",
    percent: float = 0,
) -> str:
    """One task, named ``Activity <uid>`` unless ``name`` says otherwise (``""``: no name)."""
    parts = [f"<UID>{uid}</UID>"]
    if name != "":
        parts.append(f"<Name>{f'Activity {uid}' if name is None else name}</Name>")
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    parts.append(f"<Duration>PT8H0M0S</Duration><PercentComplete>{percent:g}</PercentComplete>")
    if lane:
        parts.append(_ext(TEXT1, lane))
    if phase:
        parts.append(_ext(TEXT2, phase))
    if flagged:
        parts.append(_ext(FLAG1, "1"))
    return f"<Task>{''.join(parts)}{''.join(kids)}</Task>"


def _mspdi(tasks: str) -> bytes:
    head = "".join(f"<{tag}>{text}</{tag}>" for tag, text in PROPERTIES.items())
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}>{head}'
        f"<StartDate>{_at(2)}</StartDate><CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}"
        f"</ExtendedAttributes><Calendars>{_CALENDAR}</Calendars><Tasks>{tasks}</Tasks></Project>"
    ).encode()


_MILESTONE = "<Milestone>1</Milestone>"


def _plan(current: bool) -> bytes:
    """The PRIOR (``current`` False) or the CURRENT file of one program.

    0 the project summary task, named the Title and flagged — left out as the project (G51);
    1 Design (100 %); 2 a ONE-DAY task the file does not mark Milestone (a bar, G41); 3 a task
    the file marks Milestone that STARTS a day earlier (drawn at its finish, its stored start
    kept: G28); 4 Frame (20 % in the PRIOR file, 60 % in the CURRENT: its dates do not move, so
    it is drawn ONCE); 5 Inspect, a one-day task the CURRENT file marks Milestone (drawn once: a
    type change); 6 Wire, which slips (a ghost and a solid shape, 30 % then 40 %); 7 a task only
    the PRIOR file has (REMOVED) and 8 one only the CURRENT file has (ADDED); 9 Ship, a target the
    slide draws. Then the flagged tasks ``select()`` leaves out, each named a sentinel: 10 with no
    swimlane, 11 with no dates, 12 inactive, 13 finishing before it starts, 14 with no swimlane
    and a logic path (a target the slide does NOT draw); 15 with no name. Task 1 carries a field
    no mapping selects."""
    wire = _at(13, 17) if current else _at(10, 17)
    tasks = [
        _task(0, _at(2), _at(16, 17), "<Summary>1</Summary>", name=PROPERTIES["Title"]),
        _task(
            1,
            _at(2),
            _at(3, 17),
            _ext(TEXT3, UNSELECTED),
            name="Design",
            phase=PHASES[0],
            percent=100,
        ),
        _task(2, _at(4), _at(4, 17), _link(1), name="Pour slab"),
        _task(3, _at(5), _at(6, 17), _link(2), _MILESTONE, name="Gate review", lane="Lane B"),
        _task(4, _at(9), _at(11, 17), _link(3), name="Frame", percent=60 if current else 20),
        _task(
            5,
            _at(12),
            _at(12, 17),
            _link(4),
            *((_MILESTONE,) if current else ()),
            name="Inspect",
            lane="Lane B",
        ),
        _task(6, _at(9), wire, name="Wire", phase=PHASES[1], percent=40 if current else 30),
        _task(9, _at(16), _at(16, 17), _link(5), _link(6), name="Ship", lane="Lane B"),
        _task(10, _at(2), _at(2, 17), name=LEFT_OUT[10], lane=""),
        _task(11, name=LEFT_OUT[11]),
        _task(12, _at(3), _at(3, 17), "<Active>0</Active>", name=LEFT_OUT[12]),
        _task(13, _at(5), _at(4, 17), name=LEFT_OUT[13]),
        _task(14, _at(12), _at(12, 17), _link(4), name=LEFT_OUT[14], lane=""),
        _task(15, _at(2), _at(2, 17), name=""),
    ]
    tasks.append(
        _task(8, _at(12), _at(13, 17), name="New task", percent=10)
        if current
        else _task(7, _at(10), _at(11, 17), name="Old task", percent=50)
    )
    return _mspdi("".join(tasks))


def _doc(data: bytes, source: str, mapping: sr.FieldMapping = MAPPING) -> OnePagerDoc:
    return ls.document(sr.read_mspdi(data, source), mapping, source=source, digest=ls.digest(data))


def _named(names: list[str]) -> bytes:
    """A schedule whose flagged tasks carry ``names`` — one a day from Monday 2027-01-04."""
    days = [dt.date(2027, 1, 4) + dt.timedelta(days=n) for n in range(len(names))]
    return _mspdi(
        "".join(
            _task(
                20 + n,
                f"{day.isoformat()}T08:00:00",
                f"{day.isoformat()}T17:00:00",
                name=name,
                percent=10 * n,
            )
            for n, (name, day) in enumerate(zip(names, days, strict=True))
        )
    )


# --- sessions, exports and restores ---------------------------------------------------------------


def _timeline(data: bytes | None = None, *, title: str = "") -> LodestarState:
    """The Timeline slide of the CURRENT file (or of ``data``), titled ``title`` — ``""`` is what
    loading a schedule leaves it (B8)."""
    st = LodestarState()
    st.onepager = _doc(_plan(True) if data is None else data, "plan.mpp")
    st.onepager_title = title
    st.onepager_today = TODAY
    return st


def _pair(
    target: int | None = 9,
    *,
    show: bool = True,
    change: bool = True,
    current_data: bytes | None = None,
) -> LodestarState:
    """The Compare slide of the two files, the pair's state set as the actions set it (B9) — the
    CURRENT file ``current_data`` when given (the CURRENT ``_plan`` otherwise)."""
    prior = ls.adopt(_doc(_plan(False), "March.mpp"), None)
    data = _plan(True) if current_data is None else current_data
    current = ls.adopt(_doc(data, "April.mpp"), prior)
    pair = ls.retarget(prior, current, target)
    p, c = ls.switch(*pair, show=show, change=change)
    st = LodestarState()
    st.onepager_prior, st.onepager_current = p, c
    st.onepager_today = TODAY
    return st


_HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
#: An Excel list with the Unique-ID column (ADR-0545) — the PRIOR of a mixed pair, and a slide of
#: its own: its ids are the schedule's, so the pair matches by Unique ID.
_SHEET: tuple[tuple[object, ...], ...] = (
    _HEAD,
    ("Lane A", 1, "Design", "3/2/2026", "3/3/2026", "Complete"),
    ("Lane A", 2, "Pour slab", "3/4/2026", "3/4/2026", ""),
    ("Lane A", 4, "Frame", "3/9/2026", "3/11/2026", ""),
    ("Lane A", 6, "Wire", "3/9/2026", "3/10/2026", ""),
)


def _excel(
    st: LodestarState, slot: str = "list", rows: tuple[tuple[object, ...], ...] = _SHEET
) -> None:
    data = twin_xlsx(rows, omit_blank=True)
    if slot == "list":
        actions.load_list(st, "Plan.xlsx", data, max_bytes=CAP)
    else:
        actions.load_compare(st, slot, f"{slot}.xlsx", data, max_bytes=CAP)


def _mixed() -> LodestarState:
    """An Excel list as PRIOR beside the CURRENT schedule (the operator's own mixed case)."""
    st = LodestarState()
    _excel(st, "prior")
    st.onepager_current = ls.adopt(_doc(_plan(True), "April.mpp"), None)
    st.onepager_today = TODAY
    return st


def _mixed_the_other_way() -> LodestarState:
    """The PRIOR schedule beside a CURRENT Excel list — the mixed case the other way round."""
    st = LodestarState()
    st.onepager_prior = ls.adopt(_doc(_plan(False), "March.mpp"), None)
    _excel(st, "current")
    st.onepager_today = TODAY
    return st


def _export(st: LodestarState, page: str, kind: str) -> bytes:
    """``page``'s export of ``kind`` — the very bytes the program's download hands back."""
    if kind == "xlsx":
        make = actions.compare_workbook if page == "compare" else actions.onepager_workbook
        tables = make(st, TODAY, TODAY, GEN)
        assert not isinstance(tables, str), tables
        return render_xlsx(tables)
    table: dict[tuple[str, str], Callable[..., Any]] = {
        ("timeline", "pptx"): actions.onepager_pptx,
        ("timeline", "pdf"): actions.onepager_pdf,
        ("compare", "pptx"): actions.compare_pptx,
        ("compare", "pdf"): actions.compare_pdf,
    }
    got = table[(page, kind)](st, TODAY, "CUI", GEN, TODAY)
    assert not isinstance(got, str), got
    return bytes(got.content)


def _repacked(data: bytes, edit: Callable[[str, bytes], bytes | None]) -> bytes:
    out = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(data)) as src,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst,
    ):
        for info in src.infolist():
            blob = edit(info.filename, src.read(info.filename))
            if blob is not None:
                dst.writestr(info.filename, blob)
    return out.getvalue()


def _without_record(data: bytes) -> bytes:
    """The deck as an app that drops the custom XML part re-saves it: the part, its properties, its
    relationships and every pointer to it gone; every shape and its alt text kept."""

    def edit(name: str, blob: bytes) -> bytes | None:
        if name.startswith("customXml/"):
            return None
        if name == "[Content_Types].xml":
            return re.sub(rb'<Override PartName="/customXml/[^>]*/>', b"", blob)
        if name.endswith(".rels"):
            return re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
        return blob

    stripped = _repacked(data, edit)
    deck = read_pptx(stripped)
    assert deck.payload is None and deck.items, "the record was not taken out, or the shapes were"
    return stripped


def _restored(data: bytes, page: str) -> tuple[LodestarState, Any]:
    """``data`` dropped on "Restore a slide" of a FRESH session from ``page``, as LODESTAR's own
    door calls it (``lodestar_actions``: the schedule's sentences handed in)."""
    back = LodestarState()
    got = actions.restore_export(
        back, page, "deck.pptx", data, max_bytes=CAP, schedule_sentences=ls.schedule_sentences
    )
    return back, got


def _percent(value: float | None) -> str:
    """A percent as the alt text must carry it, typed here: a whole number without its ``.0``
    (``0`` is ``"0"``), any other in its shortest exact form."""
    assert value is not None
    return str(int(value)) if float(value).is_integer() else repr(float(value))


# --- what the restore says of a deck that lost its record (typed here, never read from the code) --

_REBUILT = (
    " Rebuilt from the deck's shapes — its record was gone — so what no shape carries is not "
    "restored: "
)
#: LODESTAR 2.5 (R-21, stage Px): a deck whose Title MARKS a schedule slot (``derived``) was written
#: by a program that reads schedules — none released before 2.5, which leaves no row off for
#: space — so it lacks only what lay outside its window; an Excel list's deck (no mark) may be a
#: released crowded one and keeps "past what one slide holds".
_TASKS_OFF = "tasks the slide left off (outside its window)"
_ROWS_OFF_MARKED = "rows the slide left off (skipped, outside its window)"
_ROWS_OFF = "rows the slide left off (skipped, outside its window, or past what one slide holds)"
#: D2a (LODESTAR 2.5): a deck that lost its record also lost each task's FINISHED PART (the
#: record's done part, which no alt text carries) — named on the Timeline, and on Compare only
#: when CURRENT is a schedule (a Compare slide shades CURRENT's bars only) [RA-09].
_FINISHED = "each task's finished part (where its shading ends)"
SAID_TIMELINE = (
    f"{_REBUILT}{_TASKS_OFF} and the risk register. Any extra fields and {_FINISHED} were in the "
    "record this deck has lost, with the schedule's swimlane field, include flag and left-out "
    "tasks."
)
SAID_COMPARE = (
    f"{_REBUILT}{_TASKS_OFF} and the risk register. Any extra fields, {_FINISHED} and the driving "
    "slack were in the record this deck has lost, with each schedule's swimlane field, include "
    "flag and left-out tasks."
)
_IDS_LOST = (
    "the PRIOR list's own Unique IDs — the prior row of every matched item was rebuilt with the "
    "Unique ID its CURRENT row carries, so a pair the lists matched by swimlane and name may read "
    "here as matched by Unique ID, and a Unique ID repeated in the PRIOR list may go unreported"
)
SAID_MIXED = (
    f"{_REBUILT}{_ROWS_OFF_MARKED}, the risk register, the PRIOR list's Complete column and "
    f"{_IDS_LOST}. "
    f"Any extra fields, {_FINISHED} and the driving slack were in the record this deck has lost, "
    "with the CURRENT schedule's swimlane field, include flag and left-out tasks."
)
SAID_MIXED_THE_OTHER_WAY = (
    f"{_REBUILT}{_ROWS_OFF_MARKED} and the risk register. Any extra fields and the driving slack "
    "were in the record this deck has lost, with the PRIOR schedule's swimlane field, include flag "
    "and left-out tasks."
)
#: Today's sentences for an Excel list's deck (ADR-0544, ADR-0545) — unchanged by this stage.
SAID_EXCEL = {
    "timeline": f"{_REBUILT}{_ROWS_OFF} and the risk register.",
    "compare": f"{_REBUILT}{_ROWS_OFF}, the risk register, the PRIOR list's Complete column and "
    f"{_IDS_LOST}.",
    "compare without ids": f"{_REBUILT}{_ROWS_OFF}, the risk register and the PRIOR list's "
    "Complete column.",
}


def _facts_of(doc: OnePagerDoc | None) -> dict[str, tuple[bool, str, float | None, str, str]]:
    """Per Unique ID, what a restored item must say: milestone, shape, percent, stored dates."""
    assert doc is not None
    return {
        it.uid: (it.milestone, it.shape, it.percent, it.start.isoformat(), it.finish.isoformat())
        for it in doc.items
    }


def _as_rebuilt(doc: OnePagerDoc | None) -> dict[str, tuple[str, str, str, str]]:
    assert doc is not None
    return {
        it.uid: (it.lane, it.name, it.start.isoformat(), it.finish.isoformat()) for it in doc.items
    }


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_deck_that_lost_its_record_keeps_shape_and_percent_and_says_what_it_lost(
    page: str,
) -> None:
    """A schedule's deck whose record is gone comes back through the shapes' alt text: every drawn
    task's shape and percent complete as the DOCUMENT said them — a one-day task the file does not
    mark Milestone is a BAR again (G41), a file-marked Milestone that starts earlier a DIAMOND with
    its stored start (G28), 0 % is 0, never "says nothing" (an Excel list's ``None``) — on Compare
    each side's own, the PRIOR side of a task drawn ONCE (no ghost) included: Frame was 20 %, now
    60 %; Inspect was a task, now a Milestone. It is rebuilt as a list derived from a schedule
    (format 4) by the positional reader, landed on the page it came from, and the restore NAMES
    what the deck lost with its record — the extra fields, the driving slack, the swimlane field,
    the include flag and the left-out tasks — none of which it fabricates.

    Seen red: on the tree before B5 (the slide came back as an Excel list, every percent ``None``,
    a generic sentence); under ``shape`` dropped from the alt text, ``percent`` written only when
    truthy (the 0 % tasks), the prior side of a row drawn once not carried, and the schedule's
    clause dropped from the sentence."""
    st = _pair() if page == "compare" else _timeline()
    written = _export(st, page, "pptx")
    elsewhere = "timeline" if page == "compare" else "compare"
    back, got = _restored(_without_record(written), elsewhere)
    assert not isinstance(got, str), got
    assert got.page == page
    assert got.message.endswith(SAID_COMPARE if page == "compare" else SAID_TIMELINE), got.message
    slots = ("onepager_prior", "onepager_current") if page == "compare" else ("onepager",)
    for slot in slots:
        live, rebuilt = getattr(st, slot), getattr(back, slot)
        assert rebuilt is not None and live is not None
        assert (rebuilt.derived, rebuilt.uid_column, rebuilt.sheet) == ("schedule", "B", ls.SHEET)
        assert rebuilt.source == live.source
        # every task the slide draws comes back as the document had it — shape, percent, dates
        assert _facts_of(rebuilt) == _facts_of(live), slot
        assert _as_rebuilt(rebuilt) == _as_rebuilt(live), slot
        # what the deck lost is not fabricated: no field keys, no extras, no left-out tasks
        assert rebuilt.mapping == sr.FieldMapping("", "", ())
        assert (rebuilt.extra_fields, rebuilt.left_out, rebuilt.problems) == ((), (), ())
        assert all(it.extras == () and it.slack_days is None for it in rebuilt.items)
        assert (rebuilt.schedule, rebuilt.schedule_digest) == (None, "")
    current = back.onepager_current if page == "compare" else back.onepager
    assert current is not None
    by_uid = {it.uid: it for it in current.items}
    assert by_uid["2"].shape == "task" and not by_uid["2"].milestone  # a one-day bar stays a bar
    assert by_uid["3"].milestone and by_uid["3"].start == dt.date(2026, 3, 5)  # its stored start
    assert by_uid["2"].percent == 0.0 and by_uid["1"].percent == 100.0
    if page == "compare":
        prior = back.onepager_prior
        assert prior is not None
        was = {it.uid: it for it in prior.items}
        assert (was["4"].percent, by_uid["4"].percent) == (20.0, 60.0)  # drawn once, both sides
        assert (was["5"].shape, by_uid["5"].shape) == ("task", "milestone")
        assert (was["6"].percent, by_uid["6"].percent) == (30.0, 40.0)  # a ghost and its shape
        assert "7" in was and "8" not in was and "8" in by_uid  # REMOVED and ADDED
        # the pair's state was in the record: no target, both switches off — never a guess
        for doc in (prior, current):
            assert doc.slack == SlackInfo(None, False, False, "", 0, "", ())
    # the slide drawn from what came back: the one-day task a bar, the Milestone at its finish
    if page == "timeline":
        lay = onepager_layout(back, TODAY, TODAY)
        assert lay is not None
        drawn = {p.uid: p for p in lay.items}
        assert not drawn["2"].milestone and drawn["3"].milestone
        assert drawn["3"].start == "2026-03-05" and drawn["3"].finish == "2026-03-06"


def _stopped(data: bytes) -> bytes:
    """``data`` (a ``_plan`` file) with Frame (UID 4, 3/9 08:00 to 3/11 17:00) storing a Stop at
    17:00 on 3/10 — its finished part worked by hand (A176's L-15): 118800 s of 205200 s, times
    its 2 drawn days, is 1.16, so k is 1 of 2: 0.5."""
    out = data.replace(
        b"<Name>Frame</Name>", b"<Name>Frame</Name><Stop>2026-03-10T17:00:00</Stop>", 1
    )
    assert out != data
    return out


def _frame(st: LodestarState, page: str) -> tuple[Any, Any]:
    """``(the CURRENT document's Frame item, Frame as the slide places it)``."""
    if page == "timeline":
        doc, lay = st.onepager, onepager_layout(st, TODAY, TODAY)
    else:
        doc, lay = st.onepager_current, onepager_compare_layout(st, TODAY, TODAY)
    assert doc is not None and lay is not None
    (item,) = [it for it in doc.items if it.uid == "4"]
    (placed,) = [p for p in lay.items if p.uid == "4"]
    return item, placed


@pytest.mark.parametrize("page", ["timeline", "compare", "prior schedule alone"])
def test_a_deck_that_lost_its_record_names_the_finished_parts_it_lost(page: str) -> None:
    """A task in progress whose file stores a Stop is shaded live — its finished part rides in the
    record, never in the shapes' alt text — so a deck that lost its record restores it with NO
    finished part and draws no shading, and the restore NAMES the finished parts among what the
    deck lost (L-6: no sentence of its own). A Compare pair whose PRIOR alone is a schedule
    [RA-09] — its PRIOR's Frame carrying a Stop too — draws no shading (only CURRENT's bars are
    shaded), so its sentence does NOT name the finished parts.

    Seen red on the tree before D2a (no finished part, no such clause)."""
    if page == "prior schedule alone":
        st = LodestarState()
        st.onepager_prior = ls.adopt(_doc(_stopped(_plan(False)), "March.mpp"), None)
        _excel(st, "current")
        st.onepager_today = TODAY
        assert st.onepager_prior is not None
        (frame,) = [it for it in st.onepager_prior.items if it.uid == "4"]
        assert frame.done_part == 0.5  # PRIOR's Frame is 20 % with its Stop: carried, not drawn
        written = _export(st, "compare", "pptx")
        _back, got = _restored(_without_record(written), "timeline")
        assert not isinstance(got, str), got
        assert got.message.endswith(SAID_MIXED_THE_OTHER_WAY), got.message
        assert _FINISHED not in got.message
        return
    data = _stopped(_plan(True))
    st = _pair(current_data=data) if page == "compare" else _timeline(data)
    item, placed = _frame(st, page)
    assert item.done_part == 0.5 and placed.done_part == 0.5
    assert placed.progress_x is not None and placed.progress == 60.0  # shaded live: the teeth
    written = _export(st, page, "pptx")
    elsewhere = "timeline" if page == "compare" else "compare"
    back, got = _restored(_without_record(written), elsewhere)
    assert not isinstance(got, str), got
    assert got.page == page
    said = SAID_COMPARE if page == "compare" else SAID_TIMELINE
    assert got.message.endswith(said) and _FINISHED in got.message, got.message
    item, placed = _frame(back, page)
    assert item.percent == 60.0  # the percent comes back through the alt text
    assert item.done_part is None and placed.done_part is None
    assert placed.progress_x is None and placed.progress is None


@pytest.mark.parametrize("schedule_is", ["current", "prior"])
def test_a_mixed_pairs_deck_rebuilds_its_schedule_by_position_and_its_list_as_before(
    schedule_is: str,
) -> None:
    """An Excel list beside a schedule (the operator's own mixed case): the deck's Title marks only
    the schedule's slot, so the Excel list is rebuilt from its shapes exactly as before (ADR-0545's
    six-column template, the sheet parser) and the schedule by position, with its shapes and
    percents — a PRIOR schedule's too, on the rows drawn once, whose one shape is the Excel
    list's. The sentence names the Excel PRIOR list's own losses (its Complete column, its Unique
    IDs) only where the PRIOR is the Excel list, and adds the schedule's.

    Seen red: under the PRIOR side of a row drawn once not carried (the PRIOR schedule)."""
    st = _mixed() if schedule_is == "current" else _mixed_the_other_way()
    written = _export(st, "compare", "pptx")
    back, got = _restored(_without_record(written), "compare")
    assert not isinstance(got, str), got
    said = SAID_MIXED if schedule_is == "current" else SAID_MIXED_THE_OTHER_WAY
    assert got.message.endswith(said), got.message
    rebuilt = {"prior": back.onepager_prior, "current": back.onepager_current}
    live = {"prior": st.onepager_prior, "current": st.onepager_current}
    excel = "prior" if schedule_is == "current" else "current"
    assert rebuilt[excel] is not None and rebuilt[schedule_is] is not None
    assert (rebuilt[excel].derived, rebuilt[schedule_is].derived) == ("", "schedule")
    assert all(it.percent is None and it.shape == "" for it in rebuilt[excel].items)
    assert _facts_of(rebuilt[schedule_is]) == _facts_of(live[schedule_is])


@pytest.mark.parametrize(
    "names",
    [
        ["January 2027", "March 2027", "June 2027", "Kickoff"],
        ["45000", "45001", "45002", "Kickoff"],
    ],
    ids=["date-like names", "five-digit names"],
)
def test_a_deck_that_lost_its_record_never_reads_a_schedule_through_the_sheet_parser(
    names: list[str],
) -> None:
    """The rebuilt schedule is read by POSITION (G29): names the sheet parser takes for dates or
    for Unique IDs on most rows come back as the tasks' own names, each with its dates and percent.

    Seen red: under a fallback that rebuilds a marked slot as an Excel list (the sheet parser):
    the date-like names come back as fabricated items."""
    st = _timeline(_named(names))
    back, got = _restored(_without_record(_export(st, "timeline", "pptx")), "timeline")
    assert not isinstance(got, str), got
    assert _as_rebuilt(back.onepager) == _as_rebuilt(st.onepager)
    assert _facts_of(back.onepager) == _facts_of(st.onepager)


def _excel_timeline() -> LodestarState:
    st = LodestarState()
    _excel(st)
    st.onepager_today = TODAY
    return st


def _excel_pair(ids: bool = True) -> LodestarState:
    """Two Excel lists — with the Unique-ID column, or the five columns of a list without it; Wire
    finishes two days later in the CURRENT one."""
    st = LodestarState()
    rows = _SHEET if ids else tuple((r[0], *r[2:]) for r in _SHEET)
    moved = tuple((*r[:-2], "3/12/2026", r[-1]) if r[-4] == "Wire" else r for r in rows)
    _excel(st, "prior", rows)
    _excel(st, "current", moved)
    st.onepager_today = TODAY
    return st


#: What an Excel list's item shapes have said since ADR-0545 (Compare adds ``side`` and ``status``;
#: a list with the Unique-ID column adds ``uid``, and a renamed or moved pair ``prior_name`` /
#: ``prior_lane``). Nothing of a schedule's.
_EXCEL_ITEM_KEYS = frozenset(
    {"lane", "name", "start", "finish", "complete", "key", "kind", "prob", "impact", "uid"}
    | {"side", "status", "prior_name", "prior_lane"}
)
_SETTINGS_KEYS = frozenset(
    {"page", "title", "window", "today", "marking", "program", "links", "sources"}
)


@pytest.mark.parametrize(
    "build, said",
    [
        (_excel_timeline, "timeline"),
        (_excel_pair, "compare"),
        (lambda: _excel_pair(ids=False), "compare without ids"),
    ],
    ids=["timeline", "compare", "compare without ids"],
)
def test_an_excel_lists_deck_gains_no_key(build: Callable[[], LodestarState], said: str) -> None:
    """An Excel list's deck is what it was (G27: ``_ids``' precedent): its item shapes' alt text
    holds only the keys it held, its Title no ``derived`` marker — the released 2.4.0's bytes, which
    B0's six export pins (``test_record_2_2.py``, the stage's tripwire) hold byte for byte. And with
    its record gone it is rebuilt as before, by the sheet parser, with today's sentence.

    Seen red: under facts written for every document (an Excel item's shape from its dates)."""
    page = "timeline" if said == "timeline" else "compare"
    st = build()
    written = _export(st, page, "pptx")
    deck = read_pptx(written)
    assert deck.items and deck.settings is not None
    keys = set().union(*(set(it) for it in deck.items))
    assert keys <= _EXCEL_ITEM_KEYS, sorted(keys - _EXCEL_ITEM_KEYS)
    assert set(deck.settings) == _SETTINGS_KEYS
    back, got = _restored(_without_record(written), page)
    assert not isinstance(got, str), got
    assert got.message.endswith(SAID_EXCEL[said]), got.message
    docs = (back.onepager,) if page == "timeline" else (back.onepager_prior, back.onepager_current)
    assert all(d is not None and d.derived == "" for d in docs)


# --- G27: nothing of slack, the target, the mapping, a switch or an extra's value in an alt text -

#: Every key an item shape's alt text may hold for a schedule: the Excel list's, then the facts.
_SCHEDULE_ITEM_KEYS = _EXCEL_ITEM_KEYS | {"shape", "percent", "prior_shape", "prior_percent"}


def _alt_texts(data: bytes) -> list[str]:
    """Every ``descr`` (alt text) in every slide part, as the slide's XML holds it."""
    out = []
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for name in zf.namelist():
            if re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                root = ET.fromstring(zf.read(name))
                out += [el.get("descr", "") for el in root.iter() if el.get("descr")]
    return out


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_no_alt_text_carries_slack_target_mapping_or_an_extras_value(page: str) -> None:
    """With a target the slide draws, both switches ON and two extra fields selected, the item
    shapes' alt text holds only the Excel list's keys plus ``shape`` and ``percent`` (and on a row
    drawn once the PRIOR side's), and the Title only its settings and the schedule marker — never a
    slack value, the target, a switch, a field's key or an extra field's value (law1's limit, G27,
    G38: ruling 8's slack data travels in the RECORD). The record itself DOES carry them: the
    positive control that the deck was exported with all of them set.

    Seen red: under the slack value written into an item's facts."""
    st = _pair(9, show=True, change=True) if page == "compare" else _timeline()
    written = _export(st, page, "pptx")
    deck = read_pptx(written)
    record = (deck.payload or b"").decode("utf-8")
    docs = [d for d in (st.onepager, st.onepager_prior, st.onepager_current) if d is not None]
    shown = {f"{it.slack_days:.2f}" for d in docs for it in d.items if it.slack_days is not None}
    extras = {v for d in docs for it in d.items for _k, v in it.extras if v}
    values = set(PHASES)  # the extra field's own values, too distinct to occur by chance
    keys = {LANE, PHASE, FLAG, OTHER, "std:Duration"}
    assert values <= extras and all(v in record for v in values)  # the record carries them
    assert all(k in record for k in (LANE, FLAG, PHASE))
    if page == "compare":
        assert shown and '"target":9' in record and '"show":true' in record
    for it in deck.items:
        assert set(it) <= _SCHEDULE_ITEM_KEYS, sorted(set(it) - _SCHEDULE_ITEM_KEYS)
        assert {str(v) for v in it.values()}.isdisjoint(shown), it
    assert deck.settings is not None
    assert set(deck.settings) <= _SETTINGS_KEYS | {"derived"}
    for text in _alt_texts(written):
        found = [n for n in (*values, *keys, "slack", "target", '"show"', '"change"') if n in text]
        assert found == [], (found, text[:200])


# --- G35, G36, G49, G51 (and G7): every carrier's bytes, searched inside --------------------------


def _layers(data: bytes) -> list[tuple[str, bytes]]:
    """Every layer of bytes an export holds: the file, each ZIP member (inflated by the reader),
    and each PDF stream as written and inflated (the record is a Flate-coded attachment)."""
    out = [("file", data)]
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            out += [(f"zip:{name}", zf.read(name)) for name in zf.namelist()]
    if data[:5] == b"%PDF-":
        for found in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
            out.append(("pdf-stream", found.group(1)))
            with contextlib.suppress(zlib.error):
                out.append(("pdf-inflated", zlib.decompress(found.group(1))))
    return out


def _spellings(text: str) -> set[bytes]:
    """The ways a carrier can spell ``text``: UTF-8 (XML, JSON and a PDF literal spell these
    sentinels so too), UTF-16 in either byte order, and each as hex in either case."""
    out = {text.encode()}
    for codec in ("utf-16-be", "utf-16-le"):
        raw = text.encode(codec)
        out |= {raw, raw.hex().encode(), raw.hex().upper().encode()}
    out |= {text.encode().hex().encode(), text.encode().hex().upper().encode()}
    return out


def _where(data: bytes, text: str) -> list[str]:
    forms = _spellings(text)
    return sorted({name for name, layer in _layers(data) if any(f in layer for f in forms)})


def _carriers(st: LodestarState, page: str) -> dict[str, bytes]:
    return {kind: _export(st, page, kind) for kind in ("pptx", "pdf", "xlsx")}


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_no_carrier_holds_a_left_out_name_an_undrawn_targets_name_a_files_property_or_a_digest(
    page: str,
) -> None:
    """G35's grep over EVERY carrier's bytes — the PowerPoint's members (its notes and alt text
    included), the PDF (its streams inflated, the record's attachment among them) and the
    workbook's sheets — for what must never leave: the file's Title, Subject, Author, Company,
    Manager, Category, Keywords, Comments and project-level Name (G35, attack SK2-05); task 0's
    name, which is the Title (G51, ruling 13: left out as the project summary task, by Unique ID
    and reason only); the names of the flagged tasks the selection left out (G35) and of a target
    the slide does not draw (G49); a field no mapping selected (G7); and both documents' digests
    (G36). The slide's title is left EMPTY, as loading a schedule leaves it, so a title filled
    from the file's would show (B4's verifier, V06).

    The search is held to seeing: a drawn task's name is found in every carrier, and an extra
    field's value in the record of each (a search that sees nothing finds nothing).

    Seen red: under the left-out names written into ``doc.problems``; the target's name taken
    whatever the target; a digest written into the record; the slide's title prefilled with the
    schedule's Title."""
    st = _pair(14, show=False, change=True) if page == "compare" else _timeline(title="")
    docs = [d for d in (st.onepager, st.onepager_prior, st.onepager_current) if d is not None]
    assert all(d.schedule_digest for d in docs)
    # the population is what the test says it is: task 0 left out as the project, the five
    # sentinel tasks left out, the target one of them
    for doc in docs:
        assert (0, "project") in doc.left_out
        assert {uid for uid, _kind in doc.left_out} >= set(LEFT_OUT) | {15}
    if page == "compare":
        assert all(d.slack is not None and d.slack.target == 14 for d in docs)
    never = {
        **{f"property {tag}": text for tag, text in PROPERTIES.items()},
        **{f"left out {uid}": name for uid, name in LEFT_OUT.items()},
        "an unselected field": UNSELECTED,
        **{f"digest {n}": d.schedule_digest for n, d in enumerate(docs)},
    }
    for kind, data in _carriers(st, page).items():
        assert _where(data, "Pour slab"), f"the search sees no text in the {kind}"
        assert _where(data, PHASES[0]), f"the search sees no record in the {kind}"
        leaked = {what: _where(data, text) for what, text in never.items()}
        assert {k: v for k, v in leaked.items() if v} == {}, kind
    # and the deck that lost its record says nothing of them either, rebuilt or re-exported
    back, got = _restored(_without_record(_export(st, page, "pptx")), page)
    assert not isinstance(got, str), got
    for text in never.values():
        assert text not in got.message
    for kind, data in _carriers(back, page).items():
        leaked = {what: _where(data, text) for what, text in never.items()}
        assert {k: v for k, v in leaked.items() if v} == {}, f"re-exported {kind}"


# --- where the facts come from --------------------------------------------------------------------


_FACTS = frozenset({"shape", "percent", "prior_shape", "prior_percent"})


def _without_facts(fields: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in fields.items() if k not in _FACTS}


def _parts(data: bytes) -> dict[str, bytes]:
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        return {name: zf.read(name) for name in zf.namelist()}


def _slide_without_alt_text(xml: bytes) -> bytes:
    return re.sub(rb' descr="[^"]*"', b"", xml)


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_facts_come_from_the_documents_and_without_them_the_bytes_are_todays(
    page: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The export action hands the painter each drawn task's facts FROM THE DOCUMENTS — by Unique
    ID, and on Compare by side: a ghost the PRIOR document's, a solid shape the CURRENT's, and a
    row drawn once also the PRIOR side's where it differs — and the painter writes exactly what it
    is handed. Without them (``facts`` ``None``, the keyword's default) the painter writes every
    byte as before: the two decks differ in the item shapes' alt text alone, by those keys alone.

    A document's percent the layout cannot know (37.5 %) reaches the alt text: the facts are the
    document's, never re-derived from what the slide draws.

    Seen red: under the CURRENT document's facts written on the ghosts; and under facts taken from
    the layout (the shape from whether it draws a diamond, the percent from its check)."""
    st = _pair() if page == "compare" else _timeline()
    slot = "onepager_current" if page == "compare" else "onepager"
    doc = getattr(st, slot)
    items = tuple(
        dataclasses.replace(it, percent=37.5) if it.uid == "4" else it for it in doc.items
    )
    setattr(st, slot, dataclasses.replace(doc, items=items))
    handed: dict[str, Any] = {}
    # the action paints through the DECK renderer (LODESTAR 2.5, stage Px): the spy is aimed at the
    # name the action calls, and ``layout`` holds the deck it hands over
    name = "render_onepager_compare_deck_pptx" if page == "compare" else "render_onepager_deck_pptx"
    real = getattr(actions, name)

    def spy(layout: Any, **kw: Any) -> bytes:
        handed.update(kw, layout=layout)
        return bytes(real(layout, **kw))

    monkeypatch.setattr(actions, name, spy)
    written = _export(st, page, "pptx")
    facts = handed["facts"]
    want: dict[Any, dict[str, str]] = {}
    sides = (("prior", st.onepager_prior), ("current", st.onepager_current))
    for side, d in sides if page == "compare" else (("", st.onepager),):
        assert d is not None
        for it in d.items:
            fact = {"shape": it.shape, "percent": _percent(it.percent)}
            want[(side, it.uid) if side else it.uid] = fact
    if page == "compare":
        assert st.onepager_prior is not None
        prior = {it.uid: it for it in st.onepager_prior.items}
        for uid in ("4", "5"):  # drawn once: the PRIOR side's facts, where they differ
            was = {"shape": prior[uid].shape, "percent": _percent(prior[uid].percent)}
            now = want[("current", uid)]
            differ = {f"prior_{k}": v for k, v in was.items() if now[k] != v}
            want[("current", uid)] = {**now, **differ}
        assert want[("current", "4")]["prior_percent"] == "20"
        assert want[("current", "5")]["prior_shape"] == "task"
    assert facts == want
    deck = read_pptx(written)
    said = {(it.get("side", ""), it["uid"]): it for it in deck.items}
    assert said[("current" if page == "compare" else "", "4")]["percent"] == "37.5"
    # and the painter wrote each shape's own: a ghost the PRIOR side's, a solid shape the CURRENT's
    for (side, uid), record in said.items():
        mine = {k: v for k, v in record.items() if k in _FACTS}
        assert mine == want[(side, uid) if side else uid], (side, uid)
    # the painter without the facts: every member as before but the slide's alt text, and that
    # differs by the facts' keys alone
    paint: Callable[..., bytes] = (
        render_onepager_compare_deck_pptx if page == "compare" else render_onepager_deck_pptx
    )
    rest = {k: v for k, v in handed.items() if k not in {"layout", "facts"}}
    plain = paint(handed["layout"], **rest)
    assert plain == paint(handed["layout"], **rest, facts=None)
    with_facts, without = _parts(written), _parts(plain)
    assert with_facts.keys() == without.keys()
    differ = [n for n in with_facts if with_facts[n] != without[n]]
    assert differ == ["ppt/slides/slide1.xml"]
    slide = differ[0]
    assert _slide_without_alt_text(with_facts[slide]) == _slide_without_alt_text(without[slide])
    assert [_without_facts(it) for it in read_pptx(written).items] == read_pptx(plain).items


# --- the Title marker, written by B4's ``_record``, seen through the deck -------------------------


@pytest.mark.parametrize(
    "build, page, marker",
    [
        (_timeline, "timeline", {"list": "schedule"}),
        (_pair, "compare", {"prior": "schedule", "current": "schedule"}),
        (_mixed, "compare", {"current": "schedule"}),
        (_excel_timeline, "timeline", None),
        (_excel_pair, "compare", None),
    ],
    ids=["schedule timeline", "schedule pair", "mixed pair", "excel timeline", "excel pair"],
)
def test_the_title_marker_is_in_a_schedule_decks_title_and_not_in_an_excel_lists(
    build: Callable[[], LodestarState], page: str, marker: dict[str, str] | None
) -> None:
    """The deck's Title shape says which of its slots was a schedule — ``derived: {slot:
    "schedule"}``, written by ``_record`` (attack SK1-03) for a schedule's slot ONLY — so a deck
    that loses its record still knows what to rebuild by position. An Excel list's Title has no
    such key (its bytes are B0's pins).

    Seen red: under the marker written for an Excel list's slot too."""
    deck = read_pptx(_export(build(), page, "pptx"))
    assert deck.settings is not None
    assert deck.settings.get("derived") == marker
    assert ("derived" in deck.settings) == (marker is not None)


def test_the_record_and_the_alt_text_spell_a_percent_the_same() -> None:
    """A percent's text in an item's alt text is the record's own (``"0"``, ``"60"``, ``"37.5"``):
    a deck restored from either reads back the same number."""
    st = _timeline()
    doc = st.onepager
    assert doc is not None
    st.onepager = dataclasses.replace(
        doc,
        items=tuple(
            dataclasses.replace(it, percent=37.5) if it.uid == "4" else it for it in doc.items
        ),
    )
    written = _export(st, "timeline", "pptx")
    record = json.loads((read_pptx(written).payload or b"{}").decode("utf-8"))
    values = {row[1]: row[2] for row in record["lodestar"]["lists"]["list"]["values"]}
    said = {it["uid"]: it["percent"] for it in read_pptx(written).items}
    assert said == values
    assert said["2"] == "0" and said["4"] == "37.5" and said["1"] == "100"
    back, got = _restored(_without_record(written), "timeline")
    assert not isinstance(got, str), got
    assert _facts_of(back.onepager) == _facts_of(st.onepager)


def test_an_excel_lists_item_never_reads_as_a_schedules() -> None:
    """The fallback's two kinds of item stay apart: an Excel list's has no percent (``None``) and
    no shape (its dates decide), a schedule's always both — 0 % is 0."""
    excel = _excel_timeline()
    back, got = _restored(_without_record(_export(excel, "timeline", "pptx")), "timeline")
    assert not isinstance(got, str), got
    assert back.onepager is not None
    assert all(it.percent is None and it.shape == "" for it in back.onepager.items)
    st = _timeline()
    back, got = _restored(_without_record(_export(st, "timeline", "pptx")), "timeline")
    assert not isinstance(got, str), got
    assert back.onepager is not None
    zero = [it for it in back.onepager.items if it.percent == 0.0]
    assert zero and all(isinstance(it.percent, float) and it.shape for it in back.onepager.items)


def test_a_deck_whose_marked_slot_lacks_the_facts_is_refused_by_name() -> None:
    """A deck whose Title marks a schedule but whose shapes carry no percent (an app that rewrote
    the alt text, or a hand-made deck) is never drawn with a guessed percent: the positional reader
    refuses it by name and the session is left as it was."""
    written = _export(_timeline(), "timeline", "pptx")
    stripped = _without_record(written)

    def edit(name: str, blob: bytes) -> bytes | None:
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
            return re.sub(rb", &quot;percent&quot;: &quot;[^&]*&quot;", b"", blob)
        return blob

    bare = _repacked(stripped, edit)
    assert all("percent" not in it for it in read_pptx(bare).items)
    back, got = _restored(bare, "timeline")
    assert isinstance(got, str), got
    assert "carry no percent complete" in got
    assert back.onepager is None


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_schedule_rebuilt_from_its_deck_says_its_fields_are_not_known(page: str) -> None:
    """A schedule rebuilt from a deck that lost its record draws its rows with no field named
    (none is in an alt text: G27) — its ONE sentences function says the fields are not known,
    never "Nothing is drawn yet: choose …" beside a drawn slide (G30: no false sentence), and a
    second export of it, restored through its record, says the same.

    Seen red: on the sentences function before this patch (it said "Nothing is drawn yet")."""
    st = _pair() if page == "compare" else _timeline()
    back, got = _restored(_without_record(_export(st, page, "pptx")), page)
    assert not isinstance(got, str), got
    docs = (back.onepager_prior, back.onepager_current) if page == "compare" else (back.onepager,)
    said = (
        "The fields this slide was drawn with are not known: they were in the record its deck "
        "lost. Drop the schedule's file again to choose them.",
    )
    for doc in docs:
        assert doc is not None and doc.items
        assert doc.notes == said
    again, got = _restored(_export(back, page, "pptx"), page)
    assert not isinstance(got, str), got
    for doc in (
        (again.onepager_prior, again.onepager_current) if page == "compare" else (again.onepager,)
    ):
        assert doc is not None and doc.notes == said
