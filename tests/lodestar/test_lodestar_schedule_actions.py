"""LODESTAR 2.5's schedule actions — ``mapping``, ``target``, ``slack`` — and the pair's state
through load, swap, clear and restore (stage B9; CONTRACT G23, G39, G49, G51, D5's actions).

Driven through ``lodestar_actions.perform`` and through ``POST /api/<name>`` on a live server, with
schedules dropped through the REAL upload route (MS Project XML: no converter needed):

* **mapping** — the swimlane field, the include flag and up to six extras, each a field KEY of the
  slot's own file, sent as strings (``lane``, ``include``, ``extra1`` …: what a plain form writes);
  the document is derived again from its schedule, its driving slack with it, in ONE undoable step.
  A key the file lacks, a label, a seventh extra, a slot with no schedule: refused by name.
* **target** (Compare only) — a typed Unique ID sets the pair's target in BOTH documents, each side
  derived from its own file; a side whose file lacks it keeps the refusal as its KIND. Only
  ``action=clear`` clears it (stage C: an empty value alone is refused), wherever a document
  holds the state; a SET needs a schedule held in both slots.
* **slack** (Compare only) — the two switches, each set alone, painting only: no value moves.
* **load / swap / clear / restore** — a schedule loaded beside another takes the pair's state and
  the other slot's fields where this file carries them; swap re-derives nothing (a pin); clear
  takes the state with the slots (a pin); after a restore a mapping or a target asks for the file
  again while the switches still work — and a pair loaded through the real route round-trips
  field for field through both of the record's doors (B4's fallen premise P3).

Every label, toast and sentence below is TYPED here, never read out of the modules under test.
The sentinels (``ZQX…QZX``) mark what may never reach a log label or an export: an alias, the
schedule's Title (which MPXJ also writes as task 0's name: G51) and a left-out task's name (G49).
"""

from __future__ import annotations

import datetime as dt
import json
import re
import socketserver
import threading
import zipfile
import zlib
from collections.abc import Iterator
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import cache
from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import HEAD, ROWS, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.schedule_slack import SlackUnavailable, driving_slack
from schedule_forensics.web import lodestar_actions, lodestar_history
from schedule_forensics.web import lodestar_schedule as ls

TODAY = dt.date(2026, 9, 1)
JSON_CT = ("Content-Type", "application/json")
FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
SSI_PAIR = (
    FIXTURES / "golden/ssi_uid152/Large_Test_File.mspdi.xml.gz",
    FIXTURES / "golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz",
)
#: MS Project's own field ids (PjField constants): the keys a custom field travels by.
TEXT1, TEXT2, TEXT3, FLAG1, FLAG2 = 188743731, 188743734, 188743737, 188743752, 188743753
LANE, PHASE, AREA, FLAG, WIDER = (f"ext:{n}" for n in (TEXT1, TEXT2, TEXT3, FLAG1, FLAG2))
#: What may never reach a log label (an alias), nor any export (the Title, a left-out name).
ALIAS, TITLE, LEFT_NAME = "ZQXALIASQZX", "ZQXTITLEQZX", "ZQXLEFTOUTQZX"

# --- the words, typed (the oracle) --------------------------------------------------------------

COMPARE_ONLY = (
    "Driving slack is the Compare page's: its target and switches need a PRIOR and a CURRENT "
    "schedule."
)
NOT_A_UID = (
    "The driving-slack target must be a task's Unique ID — a whole number such as 152. "
    "Nothing changed."
)
SWITCH_WORD = "A driving-slack switch is set on or off. Nothing changed."
SWITCH_NONE = (
    "Say which driving-slack switch to set — show or change — and on or off. Nothing changed."
)
UNKNOWN_SLOT = "Unknown slot — choose the fields of the PRIOR or the CURRENT schedule."
EXCEL_FIELDS = "An Excel list's swimlanes and tasks are its columns: it has no fields to map."
NOT_A_LANE = "The swimlane field chosen is not a field of this schedule."
NOT_A_FLAG = "The field chosen to mark the tasks to draw is not a Yes / No field of this schedule."
SEVENTH = "At most 6 Excel columns can be added at once; 7 were chosen."  # 2.7 item 10 words
CHOOSE = "Nothing is drawn yet: choose the swimlane field and the include field."


def no_schedule(slot: str) -> str:
    where = "The list slot" if slot == "list" else f"The {slot} slot"
    return (
        f"{where} holds no schedule: drop a .mpp or MS Project XML file on it to choose its fields."
    )


def mapping_needs_file(slot: str) -> str:
    if slot == "list":
        return (
            "The schedule on the list slot is not held: the slide was restored from its record. "
            "Drop its file on the list slot again to change its fields."
        )
    return (
        f"The {slot} schedule is not held: the slide was restored from its record. Drop its file "
        f"on the {slot} slot again to change its fields."
    )


def target_needs_file(*slots: str) -> str:
    if len(slots) == 2:
        return (
            "The PRIOR and CURRENT schedules are not held: the slide was restored from its record. "
            "Drop each one's file on its slot again to set a driving-slack target."
        )
    return (
        f"The {slots[0]} schedule is not held: the slide was restored from its record. Drop its "
        f"file on the {slots[0]} slot again to set a driving-slack target."
    )


def both_slots(what: str, holds: str) -> str:
    return f"{what} a schedule in both slots: {holds}."


TARGET_BOTH = "A driving-slack target needs"
SWITCH_BOTH = "The driving-slack switches need"

# --- the schedules (2026-03-02 is a Monday; 08-12 and 13-17 on weekdays) ------------------------

NS = 'xmlns="http://schemas.microsoft.com/project"'
_DAY = (
    "<WorkingTimes><WorkingTime><FromTime>08:00:00</FromTime><ToTime>12:00:00</ToTime>"
    "</WorkingTime><WorkingTime><FromTime>13:00:00</FromTime><ToTime>17:00:00</ToTime>"
    "</WorkingTime></WorkingTimes>"
)
_WEEK = "".join(
    f"<WeekDay><DayType>{d}</DayType><DayWorking>{int(2 <= d <= 6)}</DayWorking>"
    f"{_DAY if 2 <= d <= 6 else ''}</WeekDay>"
    for d in range(1, 8)
)
_CALENDAR = f"<Calendar><UID>1</UID><Name>Standard</Name><WeekDays>{_WEEK}</WeekDays></Calendar>"


def _on(day: int) -> tuple[str, str]:
    return f"2026-03-{day:02d}T08:00:00", f"2026-03-{day:02d}T17:00:00"


MON, TUE, WED, THU, FRI = (_on(d) for d in range(2, 7))
WEEK = (MON[0], FRI[1])


def _ext(field_id: int, stored: str) -> str:
    return (
        f"<ExtendedAttribute><FieldID>{field_id}</FieldID><Value>{stored}</Value>"
        "</ExtendedAttribute>"
    )


def _link(pred: int) -> str:
    return (
        f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>1</Type>"
        "<LinkLag>0</LinkLag><LagFormat>7</LagFormat></PredecessorLink>"
    )


def _task(uid: int, name: str, when: tuple[str, str], lane: str, *more: str, area: str = "") -> str:
    parts = [
        f"<UID>{uid}</UID><Name>{name}</Name><Start>{when[0]}</Start><Finish>{when[1]}</Finish>"
    ]
    if uid == 0:
        parts.append("<Summary>1</Summary>")
    if lane:
        parts.append(_ext(TEXT1, lane))
    if area:
        parts.append(_ext(TEXT3, area))
    parts.append(_ext(TEXT2, f"Phase {uid}"))
    parts.append(_ext(FLAG1, "1"))
    parts.append(_ext(FLAG2, "1"))
    return f"<Task>{''.join(parts)}{''.join(more)}</Task>"


def plan(*, slipped: bool = False, area: bool = True, deploy: bool = False) -> bytes:
    """A small project: 1 → 2 → 3 → 4 and 1 → 5 → 4, Finish-to-Start, every task flagged in Flag1
    and Flag2. Task 5 has no swimlane value — ``select()`` leaves it out (G35) — and a sentinel
    name; task 0, the project summary, is named the Title (as MPXJ writes it: G51). ``slipped``
    moves 2 from Tuesday to Wednesday; ``area`` defines and fills Text3; ``deploy`` adds 6 after 4.
    Text1's alias is a sentinel, Text2's is "Phase"."""
    defs = [(TEXT1, "Text1", ALIAS), (TEXT2, "Text2", "Phase"), (FLAG1, "Flag1", "One Pager")]
    defs.append((FLAG2, "Flag2", "Wider"))
    if area:
        defs.append((TEXT3, "Text3", "Area"))
    head = "".join(
        f"<ExtendedAttribute><FieldID>{fid}</FieldID><FieldName>{raw}</FieldName>"
        f"<Alias>{alias}</Alias></ExtendedAttribute>"
        for fid, raw, alias in defs
    )
    a = "North" if area else ""
    tasks = [
        _task(0, TITLE, WEEK, "Program"),
        _task(1, "Design", MON, "Engineering", area=a),
        _task(2, "Build", WED if slipped else TUE, "Engineering", _link(1), area=a),
        _task(3, "Test", THU, "Verification", _link(2), area=a),
        _task(4, "Ship", FRI, "Verification", _link(3), _link(5), area=a),
        _task(5, LEFT_NAME, WED, "", _link(1), area=a),
    ]
    if deploy:
        tasks.append(_task(6, "Deploy", FRI, "Operations", _link(4), area=a))
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Name>{TITLE}</Name>'
        f"<Title>{TITLE}</Title><StartDate>{MON[0]}</StartDate><CalendarUID>1</CalendarUID>"
        f"<ExtendedAttributes>{head}</ExtendedAttributes><Calendars>{_CALENDAR}</Calendars>"
        f"<Tasks>{''.join(tasks)}</Tasks></Project>"
    ).encode()


PRIOR_XML = plan()
CURRENT_XML = plan(slipped=True, deploy=True)
MAP = {"lane": LANE, "include": FLAG}
#: An Excel list of the plan's own tasks by swimlane (Text1: MAP's) and name. A logic link drawn
#: on it is keyed by swimlane and name; the plan's items, once its fields are chosen, by Unique
#: ID: choosing them RE-KEYS it (``key_aliases`` — even Build, a day later in CURRENT_XML).
LIST_ROWS: tuple[tuple[object, ...], ...] = (
    HEAD,
    ("Engineering", "Design", "3/2/2026", "3/2/2026", ""),
    ("Engineering", "Build", "3/3/2026", "3/3/2026", ""),
    ("Verification", "Test", "3/5/2026", "3/5/2026", ""),
)

# --- the live server ------------------------------------------------------------------------------


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState
    thread: threading.Thread

    @property
    def port(self) -> int:
        return int(self.server.server_port)


def _start() -> Live:
    st = LodestarState(onepager_today=None)
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    return Live(srv, st, thread)


@pytest.fixture
def live() -> Iterator[Live]:
    one = _start()
    try:
        yield one
    finally:
        socketserver.BaseServer.shutdown(one.server)
        one.server.server_close()
        one.thread.join(timeout=10)


def _call(live: Live, verb: str, /, *, timeout: float = 15.0, **fields: str) -> dict[str, Any]:
    """One ``/api/<verb>`` call. ``timeout`` is the CLIENT's patience, never a claim about speed:
    the calls on the 2,126-task SSI pair give it what their uploads already have."""
    got = request(
        live.port,
        "POST",
        f"/api/{verb}",
        body=json.dumps(fields).encode(),
        headers=[JSON_CT],
        timeout=timeout,
    )
    assert got.status == 200, (verb, got.status, got.body[:200])
    return dict(json.loads(got.body))


def _drop(
    live: Live, name: str, data: bytes, slot: str = "", *, timeout: float = 60
) -> dict[str, Any]:
    """A file dropped on a list slot through the REAL route: ``slot`` "prior" / "current" on the
    Compare page, "" on the Timeline. The studio's answer."""
    route = "/onepager-compare/upload" if slot else "/onepager/upload"
    body, ctype = multipart({"slot": slot} if slot else {}, name, data)
    got = request(
        live.port,
        "POST",
        route,
        body=body,
        headers=[("Content-Type", ctype), ("Accept", "application/json")],
        timeout=timeout,
    )
    assert got.status == 200, (name, got.status, got.body[:200])
    return dict(json.loads(got.body))


def _pair(live: Live, prior: bytes = PRIOR_XML, current: bytes = CURRENT_XML) -> None:
    _drop(live, "March.xml", prior, "prior")
    _drop(live, "April.xml", current, "current")


def _mapped_pair(live: Live) -> None:
    _pair(live)
    for slot in ("prior", "current"):
        got = _call(live, "mapping", page="compare", slot=slot, **MAP)
        assert got["label"] == f"{slot.upper()} schedule fields changed", got.get("toast")


def _export(live: Live, fmt: str, stem: str = "onepager-compare") -> bytes:
    got = request(live.port, "GET", f"/export/{fmt}/{stem}")
    assert got.status == 200 and got.body[:2] in (b"PK", b"%P"), (fmt, got.body[:200])
    return got.body


def _restore(live: Live, fmt: str, data: bytes, stem: str = "onepager-compare") -> dict[str, Any]:
    _call(live, "clear", page="compare" if stem == "onepager-compare" else "timeline")
    body, ctype = multipart({}, f"export.{fmt}", data)
    got = request(
        live.port,
        "POST",
        f"/{stem}/restore/upload",
        body=body,
        headers=[("Content-Type", ctype), ("Accept", "application/json")],
    )
    said = dict(json.loads(got.body))
    assert got.status == 200 and said["label"] == f"Restored from export.{fmt}", said.get("toast")
    return said


def _bare(doc: op.OnePagerDoc | None) -> op.OnePagerDoc | None:
    """A live document as a restore gives it back: no schedule, no digest (G24)."""
    return None if doc is None else replace(doc, schedule=None, schedule_digest="")


def _state(doc: op.OnePagerDoc | None) -> tuple[object, ...]:
    assert doc is not None and doc.slack is not None, doc
    s = doc.slack
    return (s.target, s.show_slack, s.show_change)


def _side(doc: op.OnePagerDoc | None) -> tuple[object, ...]:
    """Everything of the pair's state a document carries for its own side."""
    assert doc is not None and doc.slack is not None
    s = doc.slack
    values = tuple((it.uid, it.slack_days) for it in doc.items)
    return (
        s.target,
        s.show_slack,
        s.show_change,
        s.target_name,
        s.per_day,
        s.refusal,
        s.notes,
        values,
    )


@cache
def _read(data: bytes) -> sr.Schedule:
    """The file read HERE, on its own — never the schedule a document under test holds."""
    return sr.read_mspdi(data, "read-here.xml")


def _replica(data: bytes, target: int) -> dict[str, Decimal | None]:
    """Stage A's replica, computed HERE from the file's own bytes: each task's driving slack as
    shown, zero as 0.00 (G40); ``{}`` when the file refuses the target."""
    schedule = _read(data)
    try:
        table = driving_slack(schedule, target)
    except SlackUnavailable:
        return {}
    out: dict[str, Decimal | None] = {}
    for task in schedule.tasks:
        days = table.days(task.uid)
        out[str(task.uid)] = None if days is None else (Decimal("0.00") if days == 0 else days)
    return out


def _log(live: Live) -> list[str]:
    return [step.label for step in live.state.history.past]


def _owned(st: LodestarState) -> tuple[object, ...]:
    return lodestar_history.capture(st)


def _carried(data: bytes) -> bytes:
    """Every byte an export carries that a reader could find: the file, each zip member inflated,
    each PDF stream inflated."""
    found = [data]
    if data[:2] == b"PK":
        with zipfile.ZipFile(BytesIO(data)) as z:
            found += [z.read(name) for name in z.namelist()]
    for stream in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        try:
            found.append(zlib.decompress(stream))
        except zlib.error:
            found.append(stream)
    return b"\n".join(found)


def _leaks(data: bytes, *words: str) -> list[str]:
    """The sentinels ``data`` carries in any form a writer could use: UTF-8, UTF-16 either way,
    and hex (a PDF's text strings)."""
    text = _carried(data)
    out = []
    for word in words:
        forms = [word.encode(), word.encode("utf-16-be"), word.encode("utf-16-le")]
        forms += [f.hex().encode() for f in forms[:2]] + [
            f.hex().upper().encode() for f in forms[:2]
        ]
        if any(f in text for f in forms):
            out.append(word)
    return out


# --- mapping ----------------------------------------------------------------------------------


def test_a_mapping_change_redraws_from_the_schedule_and_is_undone_whole(live: Live) -> None:
    """``mapping`` derives the slot's document again from the schedule it holds — under the new
    swimlane field — and its driving slack with it (G23: new rows left underived would say "no
    path"); the logic links re-bound as a load re-binds them; ONE step, which one undo takes back
    whole and one redo puts back. Seen red under a mapping that does not derive the slack again
    (every ``slack_days`` None). NOT red under one that logs the document and the links as two
    steps (B9-verify's mutant V02): these links change only in their labels and stored identities,
    which a link's equality leaves out, so that second step records nothing — the re-keying test
    below is the one red under it."""
    _mapped_pair(live)
    got = _call(live, "target", page="compare", target="4")
    assert got["label"] == "Driving-slack target: Unique ID 4"
    keys = {x["label"].split(" · ")[1].split(" (")[0]: x["key"] for x in got["linkable"]}
    _call(live, "links", page="compare", action="add", pred=keys["Design"], succ=keys["Build"])
    current = live.state.onepager_current
    assert current is not None and current.schedule is not None
    links = live.state.onepager_compare_links
    assert [ln.pred_label.split(" (")[0] for ln in links] == ["Engineering · Design"]
    content, log = _owned(live.state), _log(live)
    got = _call(live, "mapping", page="compare", slot="current", lane=PHASE, include=WIDER)
    assert got["label"] == "CURRENT schedule fields changed"
    assert got["toast"] == {
        "text": "Fields chosen for the CURRENT schedule: 6 tasks selected, 1 flagged task left "
        "out.",
        "status": "pass",
    }
    now = live.state.onepager_current
    assert now is not None and now.mapping == sr.FieldMapping(PHASE, WIDER)
    # Text2 is every task's swimlane now: task 5 is drawn too, only the project summary left out
    assert [(it.uid, it.lane) for it in now.items] == [(str(n), f"Phase {n}") for n in range(1, 7)]
    assert now.left_out == ((0, "project"),)
    # the links take their items as they are NOW, as a load re-binds them
    moved = live.state.onepager_compare_links
    assert [ln.pred_label.split(" (")[0] for ln in moved] == ["Phase 1 · Design"]
    want = _replica(CURRENT_XML, 4)
    assert want and {it.uid: it.slack_days for it in now.items} == {
        it.uid: want[it.uid] for it in now.items
    }
    assert any(it.slack_days is not None for it in now.items)
    assert _state(now) == (4, False, False) and now.slack is not None and now.slack.target_name
    assert _log(live) == [*log, "CURRENT schedule fields changed"]
    # one undo: the document AND the links as they were, the same objects; one redo: back again
    assert _call(live, "undo", page="compare")["toast"]["text"] == (
        "Undid: CURRENT schedule fields changed"
    )
    assert _owned(live.state) == content and live.state.onepager_current is current
    assert live.state.onepager_compare_links is links and _log(live) == log
    _call(live, "redo", page="compare")
    assert live.state.onepager_current == now


@pytest.mark.parametrize("page", ["compare", "timeline"])
def test_a_mapping_that_re_keys_a_logic_link_is_one_step_and_one_undo_takes_both_back(
    live: Live, page: str
) -> None:
    """B9-verify's D1. A logic link drawn on an Excel list is keyed by swimlane and name; a schedule
    dropped on that slot lands unmapped (nothing drawn, so the link is kept as it was); once its
    fields are chosen its items are keyed by Unique ID, and the mapping RE-KEYS the link — a change
    a link's equality sees (its keys are part of it, its labels are not: why the test above cannot
    tell one step from two). Still ONE step: exactly one new log entry; one undo puts back the very
    document and links OBJECTS the slot held (identity, not equality), one redo the mapping's own.
    On Compare's CURRENT slot (its links follow the CURRENT side) and on the Timeline. Seen red:
    [compare] under the document and the links logged as two steps (B9-verify's V02 — and by the
    identity asserts alone, the count's taken out) and under ONE step whose undo gives back only
    the links, or only the document; [timeline] under the Timeline's own two steps."""
    compare = page == "compare"
    st = live.state

    def held() -> tuple[op.OnePagerDoc | None, tuple[Link, ...]]:
        if compare:
            return st.onepager_current, st.onepager_compare_links
        return st.onepager, st.onepager_links

    if compare:
        for side in ("prior", "current"):
            sent = upload(
                live.port, "/onepager-compare/upload", LIST_ROWS, f"{side}.xlsx", slot=side
            )
            assert sent.status == 303, side
    else:
        assert upload(live.port, "/onepager/upload", LIST_ROWS, "list.xlsx").status == 303
    shown = request(live.port, "GET", f"/api/state?page={page}")
    assert shown.status == 200
    was = {
        x["label"].split(" · ")[1].split(" (")[0]: x["key"]
        for x in json.loads(shown.body)["linkable"]
    }
    _call(live, "links", page=page, action="add", pred=was["Design"], succ=was["Build"])
    said = _drop(live, "April.xml", CURRENT_XML, "current" if compare else "")
    assert said["toast"]["text"].endswith(CHOOSE)
    doc, links = held()
    assert doc is not None and doc.schedule is not None and doc.items == ()
    assert [(ln.pred, ln.succ) for ln in links] == [(was["Design"], was["Build"])]
    content, log = _owned(st), _log(live)
    label = "CURRENT schedule fields changed" if compare else "Schedule fields changed"
    got = _call(live, "mapping", page=page, **({"slot": "current"} if compare else {}), **MAP)
    assert got["label"] == label
    now, moved = held()
    keys = {x["label"].split(" · ")[1].split(" (")[0]: x["key"] for x in got["linkable"]}
    # re-keyed: the link's ends are the schedule's items now, under keys the list never had
    assert [(ln.pred, ln.succ) for ln in moved] == [(keys["Design"], keys["Build"])]
    assert {keys["Design"], keys["Build"]}.isdisjoint(was.values()) and moved != links
    # exactly ONE new entry in the log
    assert _log(live) == [*log, label]
    # one undo: the SAME document and links objects the slot held, and every other slot's too
    assert _call(live, "undo", page=page)["toast"]["text"] == f"Undid: {label}"
    back, back_links = held()
    assert back is doc and back_links is links
    assert all(a is b for a, b in zip(_owned(st), content, strict=True)) and _log(live) == log
    # one redo: the mapping's own objects again
    _call(live, "redo", page=page)
    again, again_links = held()
    assert again is now and again_links is moved and _log(live) == [*log, label]


def test_a_mapping_refuses_what_this_file_does_not_carry_a_label_and_a_seventh_extra(
    live: Live,
) -> None:
    """Each field is a KEY of the slot's own file. Refused by name, nothing changed, nothing
    logged: a key the file lacks, a field's LABEL or alias (never an operator's text read as a key),
    an include field that is no Yes / No field, a seventh extra (B1's refusal, passed through), a
    slot that holds no schedule (nothing, an Excel list) and a slot that is none."""
    _pair(live)
    upload(live.port, "/onepager/upload", ROWS, "Program list.xlsx")
    for page, fields, said in (
        ("compare", {"slot": "current", "lane": "ext:1", "include": FLAG}, NOT_A_LANE),
        ("compare", {"slot": "current", "lane": "Text1", "include": FLAG}, NOT_A_LANE),
        ("compare", {"slot": "current", "lane": ALIAS, "include": FLAG}, NOT_A_LANE),
        ("compare", {"slot": "current", "lane": f"{ALIAS} (Text1)", "include": FLAG}, NOT_A_LANE),
        ("compare", {"slot": "prior", "lane": LANE, "include": PHASE}, NOT_A_FLAG),
        ("compare", {"slot": "prior", "lane": LANE, "include": "One Pager"}, NOT_A_FLAG),
        (
            "compare",
            {
                "slot": "current",
                **MAP,
                **{
                    f"extra{n}": k
                    for n, k in enumerate(
                        ("std:Name", "std:Start", "std:Finish", "std:WBS", PHASE, AREA, WIDER), 1
                    )
                },
            },
            SEVENTH,
        ),
        ("compare", {"slot": "both", **MAP}, UNKNOWN_SLOT),
        ("timeline", MAP, EXCEL_FIELDS),
    ):
        before, log = _owned(live.state), _log(live)
        got = _call(live, "mapping", page=page, **fields)
        assert got["label"] is None and got["toast"] == {"text": said, "status": "warn"}, fields
        assert _owned(live.state) == before and _log(live) == log
    _call(live, "clear", page="compare")
    for slot in ("prior", "current"):
        got = _call(live, "mapping", page="compare", slot=slot, **MAP)
        assert got["toast"] == {"text": no_schedule(slot.upper()), "status": "warn"}
    _call(live, "clear", page="timeline")
    got = _call(live, "mapping", page="timeline", **MAP)
    assert got["toast"] == {"text": no_schedule("list"), "status": "warn"}


def test_a_mapping_of_the_same_fields_is_not_a_step(live: Live) -> None:
    """The fields chosen again as they are: answered, unlogged, the document the same OBJECT (a
    re-derivation that compares equal is no change — and replacing the slot's document would move
    its generation for nothing)."""
    _mapped_pair(live)
    held, log = live.state.onepager_current, _log(live)
    got = _call(live, "mapping", page="compare", slot="current", **MAP)
    assert got["label"] is None and _log(live) == log and live.state.onepager_current is held


# --- target -------------------------------------------------------------------------------------


def test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind(live: Live) -> None:
    """A typed Unique ID is the target of BOTH documents — identical copies (G23) — and each side
    is derived from its OWN file: Deploy (6) is in CURRENT only, so PRIOR keeps the refusal as its
    kind, ``unknown``, and draws nothing; ``action=clear`` clears it everywhere, the switches
    kept (G39). Text that is no Unique ID is refused by name. Seen red under a target written to ONE
    document, and under an undo that takes back half of it."""
    _mapped_pair(live)
    _call(live, "slack", page="compare", show="on")
    before = _owned(live.state)
    got = _call(live, "target", page="compare", target="6")
    assert got["label"] == "Driving-slack target: Unique ID 6"
    # set on both, and the toast says why PRIOR shows nothing (A5); one side refusing: "pass"
    assert got["toast"] == {
        "text": "Driving-slack target set: Unique ID 6. Unique ID 6 is not a task of the PRIOR "
        "schedule.",
        "status": "pass",
    }
    prior, current = live.state.onepager_prior, live.state.onepager_current
    assert _state(prior) == _state(current) == (6, True, False)
    assert prior is not None and prior.slack is not None and prior.slack.refusal == "unknown"
    assert all(it.slack_days is None for it in prior.items)
    assert current is not None and current.slack is not None and current.slack.refusal == ""
    assert current.slack.target_name == "Deploy" and prior.slack.target_name == ""
    want = _replica(CURRENT_XML, 6)
    assert {it.uid: it.slack_days for it in current.items} == {
        it.uid: want[it.uid] for it in current.items
    }
    # one undo takes back BOTH documents
    _call(live, "undo", page="compare")
    assert _owned(live.state) == before
    _call(live, "redo", page="compare")
    for typed in ("Ship", "4.0", "-4", "+4", "4 5", "١٤", "1_0", "1234567890123456789", "#4"):
        held, log = _owned(live.state), _log(live)
        got = _call(live, "target", page="compare", target=typed)
        assert got["label"] is None and got["toast"] == {"text": NOT_A_UID, "status": "warn"}, typed
        assert _owned(live.state) == held and _log(live) == log
    got = _call(live, "target", page="compare", target=" 0004 ")
    assert (
        got["label"] == "Driving-slack target: Unique ID 4"
        and _state(live.state.onepager_prior)[0] == 4
    )
    got = _call(live, "target", page="compare", target="", action="clear")
    assert got["label"] == "Driving-slack target cleared"
    for doc in (live.state.onepager_prior, live.state.onepager_current):
        assert _state(doc) == (None, True, False) and doc is not None
        assert all(it.slack_days is None for it in doc.items)
        assert doc.slack is not None and (doc.slack.per_day, doc.slack.refusal) == (0, "")
    log = _log(live)
    assert (
        _call(live, "target", page="compare", target="", action="clear")["label"] is None
        and _log(live) == log
    )


def test_after_a_target_every_drawn_items_slack_is_the_replicas_on_the_ssi_pair(
    live: Live,
) -> None:
    """Law 2 on two REAL files of one project (the committed SSI pair, 2,126 tasks each), dropped
    through the real route: after ``target`` (152, SSI's own), every drawn item's ``slack_days``
    on each side equals stage A's replica computed HERE from that side's own file — zero as
    0.00, never -0.00 (G40) — and the second file starts from the first one's fields (D5: the
    same project carries the same keys). Seen red under a side derived from the OTHER file."""
    import gzip

    data = [gzip.decompress(p.read_bytes()) for p in SSI_PAIR]
    _drop(live, "Large_Test_File.xml", data[0], "prior", timeout=180)
    mapping = {"lane": "std:WBS", "include": "std:Active", "extra1": "std:Duration"}
    got = _call(live, "mapping", page="compare", slot="prior", **mapping)
    assert got["label"] == "PRIOR schedule fields changed"
    said = _drop(live, "Large_Test_File_Leveled.xml", data[1], "current", timeout=180)
    assert said["toast"]["text"] == (
        "Read Large_Test_File_Leveled.xml as the CURRENT schedule: 2,126 tasks. It starts from "
        "the PRIOR schedule's swimlane field and include flag and its 1 extra field."
    )
    current = live.state.onepager_current
    assert current is not None and current.mapping == sr.FieldMapping(
        "std:WBS", "std:Active", ("std:Duration",)
    )
    assert _call(live, "target", timeout=180, page="compare", target="152")["label"] == (
        "Driving-slack target: Unique ID 152"
    )
    valued = []
    for doc, raw in zip(
        (live.state.onepager_prior, live.state.onepager_current), data, strict=True
    ):
        assert doc is not None and doc.schedule is not None and len(doc.items) == 2125
        want = _replica(raw, 152)
        assert {it.uid: it.slack_days for it in doc.items} == {
            it.uid: want[it.uid] for it in doc.items
        }
        assert all(str(it.slack_days) != "-0.00" for it in doc.items)
        valued.append(sum(it.slack_days is not None for it in doc.items))
    assert valued == [783, 783]
    prior, current = live.state.onepager_prior, live.state.onepager_current
    assert prior is not None and current is not None
    assert [it.slack_days for it in prior.items] != [it.slack_days for it in current.items]


def test_task_0_as_a_target_is_shown_by_its_unique_id_only(live: Live) -> None:
    """G51 (ruling 13): task 0, the project summary — named the Title by the converter — is a
    Unique ID like any other, refused as a ``summary`` target on both sides; never drawn, so its
    name enters no document, label, toast or export (the target picker that lists tasks by name is
    stage C's: there it shows "Unique ID 0 — the project summary task")."""
    _mapped_pair(live)
    got = _call(live, "target", page="compare", target="0")
    assert got["label"] == "Driving-slack target: Unique ID 0"
    assert TITLE not in json.dumps([got["label"], got["toast"], got["history"]])
    for doc in (live.state.onepager_prior, live.state.onepager_current):
        assert doc is not None and doc.slack is not None
        assert (doc.slack.target, doc.slack.refusal, doc.slack.target_name) == (0, "summary", "")
        assert "0" not in {it.uid for it in doc.items} and TITLE not in repr(doc)
    for fmt in ("pptx", "pdf", "xlsx"):
        assert _leaks(_export(live, fmt), TITLE) == [], fmt


def test_a_left_out_target_leaves_no_name_and_its_name_follows_the_drawn_rows(live: Live) -> None:
    """G49 as ruled (ruling 12): the target's name is carried only while it is a DRAWN row of that
    document. Task 5 has no swimlane value, so ``select()`` leaves it out: a valid target, named
    nowhere — not in a document, a label, a toast or any export (B5's carrier census is not built
    yet: this grep stands in for it, for what B9 writes) — until a mapping draws it (Text2 is its
    swimlane then), when its name is on the slide already; drawn no more, it is "" again."""
    _mapped_pair(live)
    got = _call(live, "target", page="compare", target="5")
    assert LEFT_NAME not in json.dumps([got["label"], got["toast"], got["history"]])
    for doc in (live.state.onepager_prior, live.state.onepager_current):
        assert doc is not None and doc.slack is not None and doc.slack.target_name == ""
        assert doc.slack.refusal == "" and any(it.slack_days is not None for it in doc.items)
    for fmt in ("pptx", "pdf", "xlsx"):
        assert _leaks(_export(live, fmt), LEFT_NAME, TITLE) == [], fmt
    _call(live, "mapping", page="compare", slot="current", lane=PHASE, include=FLAG)
    current = live.state.onepager_current
    assert current is not None and current.slack is not None
    assert current.slack.target_name == LEFT_NAME and "5" in {it.uid for it in current.items}
    _call(live, "mapping", page="compare", slot="current", **MAP)
    current = live.state.onepager_current
    assert current is not None and current.slack is not None and current.slack.target_name == ""


# --- slack ----------------------------------------------------------------------------------------


def test_the_switches_are_set_each_alone_and_change_the_painting_only(live: Live) -> None:
    """Both switches are off until turned on, each set alone, stored with or without a target
    (G39), as identical copies in both documents; they change the painting only (G38): every
    ``slack_days`` stays as it was. A value that is not on / off, and a call that names neither
    switch, are refused by name. Seen red under a switch that drops the values."""
    _mapped_pair(live)
    assert (
        _state(live.state.onepager_prior)
        == _state(live.state.onepager_current)
        == (None, False, False)
    )
    got = _call(live, "slack", page="compare", change="on")
    assert (got["label"], got["toast"]) == (
        "Change from PRIOR shown",
        {"text": "Change from PRIOR shown.", "status": "pass"},
    )
    assert (
        _state(live.state.onepager_prior)
        == _state(live.state.onepager_current)
        == (None, False, True)
    )
    _call(live, "target", page="compare", target="4")
    values = [
        tuple(it.slack_days for it in doc.items)
        for doc in (live.state.onepager_prior, live.state.onepager_current)
        if doc is not None
    ]
    assert any(v is not None for v in values[1])
    got = _call(live, "slack", page="compare", show="ON", change="off")
    assert got["label"] == "Driving slack shown; change from PRIOR hidden"
    assert (
        _state(live.state.onepager_prior) == _state(live.state.onepager_current) == (4, True, False)
    )
    assert values == [
        tuple(it.slack_days for it in doc.items)
        for doc in (live.state.onepager_prior, live.state.onepager_current)
        if doc is not None
    ]
    assert _call(live, "slack", page="compare", show="off")["label"] == "Driving slack hidden"
    log = _log(live)
    assert _call(live, "slack", page="compare", show="off")["label"] is None and _log(live) == log
    for fields, said in (
        ({"show": "yes"}, SWITCH_WORD),
        ({"change": "1"}, SWITCH_WORD),
        ({}, SWITCH_NONE),
        ({"show": "", "change": ""}, SWITCH_NONE),
    ):
        held = _owned(live.state)
        got = _call(live, "slack", page="compare", **fields)
        assert got["label"] is None and got["toast"] == {"text": said, "status": "warn"}, fields
        assert _owned(live.state) == held and _log(live) == log


def test_on_the_timeline_a_target_and_the_switches_are_refused_and_a_mapping_works(
    live: Live,
) -> None:
    """Driving slack is Compare's (D6): on the Timeline ``target`` and ``slack`` are refused by
    name and change nothing; ``mapping`` draws the Timeline's schedule, which holds no state."""
    said = _drop(live, "plan.xml", PRIOR_XML)
    assert said["toast"]["text"] == f"Read plan.xml: 6 tasks. {CHOOSE}"
    for verb, fields in (("target", {"target": "4"}), ("slack", {"show": "on"})):
        before, log = _owned(live.state), _log(live)
        got = _call(live, verb, page="timeline", **fields)
        assert got["label"] is None and got["toast"] == {"text": COMPARE_ONLY, "status": "warn"}
        assert _owned(live.state) == before and _log(live) == log
    got = _call(live, "mapping", page="timeline", **MAP, extra1=PHASE)
    assert got["label"] == "Schedule fields changed"
    assert got["toast"]["text"] == (
        "Fields chosen for the schedule: 4 tasks selected, 2 flagged tasks left out."
    )
    doc = live.state.onepager
    assert doc is not None and doc.slack is None and len(doc.items) == 4
    assert doc.extra_fields == ((PHASE, "Phase (Text2)"),)
    # the Timeline's logic links take their items as they are after a remap, as a load re-binds
    keys = {x["label"].split(" · ")[1].split(" (")[0]: x["key"] for x in got["linkable"]}
    _call(live, "links", page="timeline", action="add", pred=keys["Design"], succ=keys["Build"])
    _call(live, "mapping", page="timeline", lane=PHASE, include=FLAG)
    labels = [ln.pred_label.split(" (")[0] for ln in live.state.onepager_links]
    assert labels == ["Phase 1 · Design"], labels


# --- the pair's state through load, swap, clear and restore ---------------------------------------


def test_a_schedule_loaded_beside_one_that_holds_a_target_takes_the_pairs_state(
    live: Live,
) -> None:
    """A pair that stops being two schedules — an Excel list dropped on CURRENT beside a PRIOR
    holding target 4 and a switch — keeps the state in PRIOR, its own values with it (G39); a
    schedule dropped on CURRENT again TAKES it up (G23, B2's ``adopt``): the same target and
    switches, its own side derived from its own file, through the real route. A schedule loaded
    beside an empty slot or an Excel list starts with no target, both switches off — the state a
    Compare schedule always holds (so its record round-trips: B4's P3)."""
    _mapped_pair(live)
    _call(live, "target", page="compare", target="4")
    _call(live, "slack", page="compare", show="on")
    kept = _side(live.state.onepager_prior)
    assert (
        upload(live.port, "/onepager-compare/upload", ROWS, "April.xlsx", slot="current").status
        == 303
    )
    assert _side(live.state.onepager_prior) == kept
    said = _drop(live, "April.xml", CURRENT_XML, "current")
    assert said["toast"]["text"] == (
        "Read April.xml as the CURRENT schedule: 7 tasks. It starts from the PRIOR schedule's "
        "swimlane field and include flag. It takes the pair's driving-slack target, Unique ID 4."
    )
    current = live.state.onepager_current
    assert (
        current is not None and current.schedule is not None and _state(current) == (4, True, False)
    )
    want = _replica(CURRENT_XML, 4)
    assert {it.uid: it.slack_days for it in current.items} == {
        it.uid: want[it.uid] for it in current.items
    }
    assert current.slack is not None and current.slack.target_name == "Ship"
    _call(live, "clear", page="compare")
    said = _drop(live, "April.xml", CURRENT_XML, "current")
    assert said["toast"]["text"] == f"Read April.xml as the CURRENT schedule: 7 tasks. {CHOOSE}"
    current = live.state.onepager_current
    assert current is not None and current.slack == op.SlackInfo(None, False, False, "", 0, "", ())


def test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist(
    live: Live,
) -> None:
    """D5: a schedule loaded into a Compare slot starts from the OTHER slot's fields, matched by
    KEY (a custom field's key is MS Project's own field id), as far as this file carries them —
    the narrowest reading (the contract is silent): reused only when this file carries the
    swimlane field and the include flag (as a Yes / No field), the extras it carries kept in their
    order, the rest dropped; else unmapped, and the page says why."""
    _drop(live, "March.xml", PRIOR_XML, "prior")
    extras = {"extra1": AREA, "extra2": PHASE}
    _call(live, "mapping", page="compare", slot="prior", **MAP, **extras)
    said = _drop(live, "April.xml", plan(slipped=True, area=False), "current")
    assert said["toast"]["text"] == (
        "Read April.xml as the CURRENT schedule: 6 tasks. It starts from the PRIOR schedule's "
        "swimlane field and include flag and 1 of its 2 extra fields — this file does not carry "
        "the rest."
    )
    current = live.state.onepager_current
    assert current is not None and current.mapping == sr.FieldMapping(LANE, FLAG, (PHASE,))
    assert len(current.items) == 4
    # a PRIOR whose swimlane field this file does not carry: nothing is reused — a FIRST drop
    # on CURRENT (the slots emptied: a CURRENT that holds a mapped schedule passes on its own
    # fields, A1 — attack SKC3-17)
    _call(live, "clear", page="compare")
    _drop(live, "March.xml", PRIOR_XML, "prior")
    _call(live, "mapping", page="compare", slot="prior", lane=AREA, include=FLAG)
    said = _drop(live, "May.xml", plan(area=False), "current")
    assert said["toast"]["text"] == (
        "Read May.xml as the CURRENT schedule: 6 tasks. The PRIOR schedule's swimlane field or "
        f"include flag is not a field of this file. {CHOOSE}"
    )
    current = live.state.onepager_current
    assert current is not None and current.mapping == sr.FieldMapping() and current.items == ()
    assert current.schedule is not None
    # an include field this file carries but not as a Yes / No field is no include flag here
    assert ls.reuse_mapping(current.schedule, sr.FieldMapping(LANE, PHASE)) == sr.FieldMapping()


def test_swap_on_a_restored_pair_keeps_the_target_and_both_switches(live: Live) -> None:
    """G23: swap exchanges the documents and re-derives NOTHING — on a live pair and on a RESTORED
    one (no schedule held: a re-derivation could not even run) — each side's own target name,
    day, refusal and values travelling with its document. A PIN: swap is unchanged by this stage
    and was already right (the state here is set with B2's functions, not this stage's actions);
    seen red under a swap that derives the pair again and under one that drops the state."""
    _pair(live)
    st = live.state
    mapping = sr.FieldMapping(LANE, FLAG)
    assert st.onepager_prior is not None and st.onepager_current is not None
    prior = ls.adopt(ls.remap(st.onepager_prior, mapping), None)
    current = ls.adopt(ls.remap(st.onepager_current, mapping), None)
    prior, current = ls.retarget(prior, current, 6)
    prior, current = ls.switch(prior, current, show=True, change=True)
    st.onepager_prior, st.onepager_current = prior, current
    for restored in (False, True):
        if restored:
            _restore(live, "pptx", _export(live, "pptx"))
        p, c = st.onepager_prior, st.onepager_current
        sides = (_side(p), _side(c))
        assert sides[0][5] == "unknown" and sides[1][5] == ""
        got = _call(live, "swap", page="compare")
        assert got["label"] == "Prior and current swapped"
        assert st.onepager_prior is c and st.onepager_current is p
        assert (_side(st.onepager_prior), _side(st.onepager_current)) == (sides[1], sides[0])
        st.onepager_prior, st.onepager_current = p, c
    # through perform too
    p, c = st.onepager_prior, st.onepager_current
    out = lodestar_actions.perform(st, st.history, "swap", {"page": "compare"}, max_bytes=1 << 20)
    assert out.label == "Prior and current swapped"
    assert st.onepager_prior is c and st.onepager_current is p


def test_clear_empties_both_slots_and_the_state_goes_with_them(live: Live) -> None:
    """Compare's clear empties both slots, and the pair's state, held only in the documents, goes
    with them; the Timeline's clear likewise empties its slot. A PIN: clear is unchanged by this
    stage and was already right (the state is set here with B2's functions) — but for its
    words: a schedule is not "a list" (V3), so its labels are "Both schedules cleared" and
    "Schedule cleared"."""
    _pair(live)
    st = live.state
    mapping = sr.FieldMapping(LANE, FLAG)
    assert st.onepager_prior is not None and st.onepager_current is not None
    prior = ls.adopt(ls.remap(st.onepager_prior, mapping), None)
    current = ls.adopt(ls.remap(st.onepager_current, mapping), None)
    st.onepager_prior, st.onepager_current = ls.switch(
        *ls.retarget(prior, current, 4), show=True, change=True
    )
    assert _state(st.onepager_prior) == _state(st.onepager_current) == (4, True, True)
    assert _call(live, "clear", page="compare")["label"] == "Both schedules cleared"
    assert st.onepager_prior is None and st.onepager_current is None
    _drop(live, "plan.xml", PRIOR_XML)
    assert st.onepager is not None
    st.onepager = ls.remap(st.onepager, mapping)
    assert _call(live, "clear", page="timeline")["label"] == "Schedule cleared"
    assert st.onepager is None


def test_with_an_excel_list_on_either_slot_a_target_is_refused_with_the_reason_and_a_clear_is_accepted(  # noqa: E501
    live: Live,
) -> None:
    """G39 as amended (attack SK2-07): with an Excel list on either slot, or a slot empty, SETTING
    a target is refused with the reason and changes nothing — and a state set earlier STAYS in the
    remaining schedule document, its own values with it — while CLEARING is accepted wherever a
    document holds the state (refusing it too left a state no control could empty). The switches
    are the disabled section's too (D5): refused with the reason. Seen red under a clear refused
    like a set."""
    _mapped_pair(live)
    _call(live, "target", page="compare", target="4")
    _call(live, "slack", page="compare", change="on")
    assert (
        upload(live.port, "/onepager-compare/upload", ROWS, "April.xlsx", slot="current").status
        == 303
    )
    kept = _side(live.state.onepager_prior)
    values = live.state.onepager_prior.items if live.state.onepager_prior else ()
    assert kept[0] == 4 and any(it.slack_days is not None for it in values)
    for verb, fields, said in (
        (
            "target",
            {"target": "3"},
            both_slots(TARGET_BOTH, "the CURRENT slot holds an Excel list"),
        ),
        ("slack", {"show": "on"}, both_slots(SWITCH_BOTH, "the CURRENT slot holds an Excel list")),
    ):
        before, log = _owned(live.state), _log(live)
        got = _call(live, verb, page="compare", **fields)
        assert got["label"] is None and got["toast"] == {"text": said, "status": "warn"}, verb
        assert _owned(live.state) == before and _log(live) == log
    assert _side(live.state.onepager_prior) == kept
    got = _call(live, "target", page="compare", target="", action="clear")
    assert got["label"] == "Driving-slack target cleared"
    prior = live.state.onepager_prior
    assert _state(prior) == (None, False, True) and prior is not None
    assert all(it.slack_days is None for it in prior.items)
    assert live.state.onepager_current is not None and live.state.onepager_current.slack is None
    # PRIOR empty and CURRENT an Excel list: both slots named
    _call(live, "clear", page="compare")
    upload(live.port, "/onepager-compare/upload", ROWS, "April.xlsx", slot="current")
    got = _call(live, "target", page="compare", target="4")
    assert got["toast"]["text"] == both_slots(
        TARGET_BOTH, "the PRIOR slot holds nothing and the CURRENT slot holds an Excel list"
    )
    log = _log(live)
    assert (
        _call(live, "target", page="compare", target="", action="clear")["label"] is None
        and _log(live) == log
    )


def test_after_a_restore_a_mapping_or_target_change_asks_for_the_file_again(live: Live) -> None:
    """A restored document holds no schedule (G10): ``mapping`` and a target SET are refused by
    name — the sentence says which slot needs its file dropped again — and nothing changes; the
    switches still work (the values are in the documents), and so does a clear. Once the file is
    dropped again, the refused action works. Seen red under a refusal removed (an error or a
    silent no-op in its place)."""
    _mapped_pair(live)
    _call(live, "target", page="compare", target="4")
    _restore(live, "xlsx", _export(live, "xlsx"))
    assert live.state.onepager_prior is not None and live.state.onepager_prior.schedule is None
    for verb, fields, said in (
        (
            "mapping",
            {"slot": "current", "lane": PHASE, "include": FLAG},
            mapping_needs_file("CURRENT"),
        ),
        ("mapping", {"slot": "prior", **MAP, "extra1": PHASE}, mapping_needs_file("PRIOR")),
        ("target", {"target": "3"}, target_needs_file("PRIOR", "CURRENT")),
    ):
        before, log = _owned(live.state), _log(live)
        got = _call(live, verb, page="compare", **fields)
        assert got["label"] is None and got["toast"] == {"text": said, "status": "warn"}, verb
        assert _owned(live.state) == before and _log(live) == log
    values = tuple(it.slack_days for it in live.state.onepager_prior.items)
    got = _call(live, "slack", page="compare", show="on")
    assert got["label"] == "Driving slack shown"
    assert (
        _state(live.state.onepager_prior) == _state(live.state.onepager_current) == (4, True, False)
    )
    assert tuple(it.slack_days for it in live.state.onepager_prior.items) == values
    # the CURRENT file dropped again: it takes the pair's state; PRIOR still needs its file
    _drop(live, "April.xml", CURRENT_XML, "current")
    assert _state(live.state.onepager_current) == (4, True, False)
    got = _call(live, "target", page="compare", target="3")
    assert got["toast"]["text"] == target_needs_file("PRIOR")
    _drop(live, "March.xml", PRIOR_XML, "prior")
    assert (
        _call(live, "target", page="compare", target="3")["label"]
        == "Driving-slack target: Unique ID 3"
    )
    got = _call(live, "mapping", page="compare", slot="current", lane=PHASE, include=FLAG)
    assert got["label"] == "CURRENT: swimlane field chosen"  # one part changed: its kind (A10)
    # the Timeline: restored, its mapping asks for the file on the list slot
    _drop(live, "plan.xml", PRIOR_XML)
    _call(live, "mapping", page="timeline", **MAP)
    _restore(live, "pptx", _export(live, "pptx", "onepager"), "onepager")
    got = _call(live, "mapping", page="timeline", lane=PHASE, include=FLAG)
    assert got["toast"] == {"text": mapping_needs_file("list"), "status": "warn"}


def test_a_compare_pair_loaded_through_the_real_route_round_trips_field_equal_through_both_doors(
    live: Live,
) -> None:
    """B4's fallen premise P3: a pair dropped through the REAL route held no driving-slack state,
    so its record — which always writes ``{target: null, show: false, change: false}`` for a
    Compare schedule — came back NOT field-equal. Each load now takes the pair's state, so the
    pair round-trips field for field (but the schedule and its digest, G24) through the record's
    JSON door (the PowerPoint) and its Excel carrier: unmapped (only a workbook can be exported
    then), mapped, and with a target and both switches. Seen red on the tree before this stage."""
    _pair(live)
    for stage in ("unmapped", "mapped", "targeted"):
        if stage == "mapped":
            for slot in ("prior", "current"):
                _call(live, "mapping", page="compare", slot=slot, **MAP, extra1=PHASE)
        elif stage == "targeted":
            _call(live, "target", page="compare", target="4")
            _call(live, "slack", page="compare", show="on", change="on")
        live_pair = (live.state.onepager_prior, live.state.onepager_current)
        for fmt in ("xlsx",) if stage == "unmapped" else ("pptx", "xlsx"):
            _restore(live, fmt, _export(live, fmt))
            back = (live.state.onepager_prior, live.state.onepager_current)
            assert back == tuple(_bare(d) for d in live_pair), (stage, fmt)
            live.state.onepager_prior, live.state.onepager_current = live_pair


def test_every_new_action_is_in_the_session_log_and_answers_its_api_route(live: Live) -> None:
    """Each new action answers ``POST /api/<name>`` with the page's state and is logged under a
    label that carries the action, the slot and at most a Unique ID — never a field's alias, a
    task's name or a value (Law 1; G35) — the same through ``perform``; undone and redone one
    step at a time. A change that changes nothing records nothing."""
    _pair(live)
    steps = [
        ("mapping", {"slot": "prior", **MAP, "extra1": PHASE}, "PRIOR schedule fields changed"),
        ("mapping", {"slot": "current", **MAP}, "CURRENT schedule fields changed"),
        ("target", {"target": "5"}, "Driving-slack target: Unique ID 5"),
        ("slack", {"show": "on"}, "Driving slack shown"),
        ("slack", {"change": "on"}, "Change from PRIOR shown"),
        ("target", {"target": "", "action": "clear"}, "Driving-slack target cleared"),
    ]
    seen = []
    for verb, fields, label in steps:
        got = _call(live, verb, page="compare", **fields)
        assert got["label"] == label and got["history"][0] == label and got["canUndo"] is True
        assert "regions" in got and got["page"] == "compare"
        seen.append(label)
        said = json.dumps([got["label"], got["toast"], got["history"]])
        assert not [w for w in (ALIAS, TITLE, LEFT_NAME, "Phase", "Ship", "Design") if w in said]
    assert _log(live)[-len(seen) :] == seen
    for label in reversed(seen):
        assert _call(live, "undo", page="compare")["toast"]["text"] == f"Undid: {label}"
    for label in seen:
        assert _call(live, "redo", page="compare")["toast"]["text"] == f"Redid: {label}"
    st = live.state
    out = lodestar_actions.perform(
        st, st.history, "target", {"page": "compare", "target": "3"}, max_bytes=1 << 20
    )
    assert (out.label, out.status) == ("Driving-slack target: Unique ID 3", "pass")
    assert {"mapping", "target", "slack"} <= lodestar_actions.ACTIONS


# --- the rest of stage C, sub-stage A: the actions (B9 items; CONTRACT D5, G13, G23, G39) -------

#: CURRENT_XML on a 10-hour day (08-12, 13-19): its project calendar counts 600 minutes a day
#: where PRIOR_XML's counts 480 — the planner's probe p1's pair (two day lengths).
CURRENT_600 = CURRENT_XML.replace(b"<ToTime>17:00:00</ToTime>", b"<ToTime>19:00:00</ToTime>")
EIGHTEEN, NINETEEN = "123456789012345678", "1234567890123456789"
#: The words a replacing load says, typed (A1).
KEEPS = "It keeps the replaced schedule's swimlane field and include flag"
LACKS = "The replaced schedule's swimlane field or include flag is not a field of this file."
DAY_LENGTHS = (
    "The change from PRIOR cannot be shown: the PRIOR and CURRENT schedules' project calendars "
    "count a working day differently, and driving slack in two day lengths is never subtracted. "
    "Nothing changed."
)
#: A task with no stored start or finish (7) and an inactive one (8), both flagged in a lane:
#: sentinel names, so a toast that named either is caught.
UNDATED_NAME, DORMANT_NAME = "ZQXUNDATEDQZX", "ZQXDORMANTQZX"
_ODD = (
    f"<Task><UID>7</UID><Name>{UNDATED_NAME}</Name>{_ext(TEXT1, 'Engineering')}"
    f"{_ext(FLAG1, '1')}</Task>" + _task(8, DORMANT_NAME, MON, "Engineering", "<Active>0</Active>")
).encode()
#: Why a target shows nothing, per G13 kind, typed: ``{t}`` the target, ``{side}`` the slot.
WHY = {
    "unknown": "Unique ID {t} is not a task of the {side} schedule.",
    "summary": (
        "In the {side} schedule Unique ID {t} is a summary task; driving slack is measured to a "
        "task or a milestone, not to a summary."
    ),
    "inactive": (
        "In the {side} schedule Unique ID {t} is an inactive task; it is not part of the "
        "schedule's logic."
    ),
    "undated": (
        "Driving slack to Unique ID {t} cannot be shown for the {side} schedule: a task on its "
        "path carries no stored start or finish, and this program does not calculate a date the "
        "file leaves out."
    ),
}


def _odd(data: bytes) -> bytes:
    return data.replace(b"</Tasks>", _ODD + b"</Tasks>")


def _do(st: LodestarState, verb: str, **fields: str) -> lodestar_actions.Outcome:
    """The action through ``perform`` itself — the door the form routes and ``/api`` share."""
    return lodestar_actions.perform(st, st.history, verb, fields, max_bytes=1 << 20)


def _replacing_sentence(source: str, slot: str, tasks: int, said: str) -> str:
    where = f" as the {slot} schedule" if slot else ""
    return f"Read {source}{where}: {tasks} tasks. {said}"


@pytest.mark.parametrize(
    "beside", ["timeline", "beside-nothing", "beside-an-excel-list", "beside-a-schedule"]
)
def test_a_schedule_that_replaces_one_starts_from_its_fields_and_keeps_the_pairs_state(
    live: Live, beside: str
) -> None:
    """A1 (B9 item 1; plan L4): every monthly update is a schedule dropped on a slot that holds
    last month's. It starts from THAT document's fields where this file carries them — on the
    Timeline from the replaced document's alone, on Compare before the other slot's — and the
    pair's driving-slack state comes from the other slot's document when it holds one, else from
    the replaced document's. The load's sentence says which it started from by counts alone,
    never a field's label; one step, one undo puts the replaced document back. Red before: every
    replacing load started unmapped ("mapping = ('', '') items 0")."""
    st = live.state
    fields = {**MAP, "extra1": PHASE, "extra2": AREA}
    kept = sr.FieldMapping(LANE, FLAG, (PHASE, AREA))
    if beside == "timeline":
        _drop(live, "March.xml", PRIOR_XML)
        _call(live, "mapping", page="timeline", **fields)
        replaced, log = st.onepager, _log(live)
        said = _drop(live, "April.xml", CURRENT_XML)
        assert said["label"] == "Schedule loaded: April.xml"
        assert said["toast"]["text"] == _replacing_sentence(
            "April.xml", "", 7, f"{KEEPS} and its 2 extra fields."
        )
        doc = st.onepager
        assert doc is not None and doc.mapping == kept and len(doc.items) == 5
        assert doc.slack is None  # a Timeline document holds no state
        assert _log(live) == [*log, "Schedule loaded: April.xml"]
        _call(live, "undo", page="timeline")
        assert st.onepager is replaced
        return
    _pair(live)
    _call(live, "mapping", page="compare", slot="prior", lane=PHASE, include=FLAG)
    _call(live, "mapping", page="compare", slot="current", **fields)
    _call(live, "target", page="compare", target="4")
    _call(live, "slack", page="compare", show="on")
    if beside == "beside-nothing":
        st.onepager_prior = None  # the state set directly: no route empties one slot alone
    elif beside == "beside-an-excel-list":
        sent = upload(live.port, "/onepager-compare/upload", ROWS, "March.xlsx", slot="prior")
        assert sent.status == 303
    assert _state(st.onepager_current) == (4, True, False)
    replaced, log = st.onepager_current, _log(live)
    said = _drop(live, "April.xml", CURRENT_XML, "current")
    assert said["label"] == "CURRENT schedule loaded"
    assert said["toast"]["text"] == _replacing_sentence(
        "April.xml",
        "CURRENT",
        7,
        f"{KEEPS} and its 2 extra fields. It takes the pair's driving-slack target, Unique ID 4.",
    )
    doc = st.onepager_current
    # the replaced document's fields — never PRIOR's (Text2 as the swimlane)
    assert doc is not None and doc.mapping == kept and len(doc.items) == 5
    assert _state(doc) == (4, True, False)
    want = _replica(CURRENT_XML, 4)
    assert {it.uid: it.slack_days for it in doc.items} == {it.uid: want[it.uid] for it in doc.items}
    assert ALIAS not in said["toast"]["text"] and "Phase" not in said["toast"]["text"]
    assert _log(live) == [*log, "CURRENT schedule loaded"]
    _call(live, "undo", page="compare")
    assert st.onepager_current is replaced


def test_a_replacing_schedule_that_lacks_the_fields_starts_unmapped_and_says_so(
    live: Live,
) -> None:
    """A1: a replaced schedule whose swimlane field this file does not carry passes on nothing —
    the narrowest reading, D5's — and the load says so; on Compare the other slot's fields are
    then the ones offered (today's rule), and through ``perform`` the same. Red before: the
    sentence said only "Nothing is drawn yet"."""
    st = live.state
    _drop(live, "March.xml", PRIOR_XML)
    _call(live, "mapping", page="timeline", lane=AREA, include=FLAG)
    said = _drop(live, "May.xml", plan(area=False))
    assert said["toast"]["text"] == _replacing_sentence("May.xml", "", 6, f"{LACKS} {CHOOSE}")
    assert st.onepager is not None and st.onepager.mapping == sr.FieldMapping()
    # Compare: the replaced CURRENT lacks here, so PRIOR's fields are the ones taken
    _pair(live)
    _call(live, "mapping", page="compare", slot="prior", **MAP)
    _call(live, "mapping", page="compare", slot="current", lane=AREA, include=FLAG)
    said = _drop(live, "May.xml", plan(area=False), "current")
    assert said["toast"]["text"] == _replacing_sentence(
        "May.xml",
        "CURRENT",
        6,
        "It starts from the PRIOR schedule's swimlane field and include flag.",
    )
    assert st.onepager_current is not None and st.onepager_current.mapping == sr.FieldMapping(
        LANE, FLAG
    )
    # through perform: a Timeline schedule whose replaced one lacks its fields
    data = plan(area=False)
    out = lodestar_actions.perform(
        st,
        st.history,
        "upload",
        {"page": "timeline"},
        max_bytes=1 << 20,
        upload=("June.xml", data),
        schedule=(sr.read_mspdi(data, "June.xml"), ls.digest(data)),
    )
    assert out.label == "Schedule loaded: June.xml"
    assert out.toast == _replacing_sentence("June.xml", "", 6, CHOOSE)  # May was unmapped


def test_a_replaced_schedule_that_is_not_held_still_passes_on_its_fields(live: Live) -> None:
    """A1: a document restored from its record holds no schedule, but its field KEYS: the file
    dropped on it starts from them — on the Timeline, and on Compare from the REPLACED
    document's (Text2) before the other slot's (Text1). Red before: PRIOR's fields, or none."""
    st = live.state
    _drop(live, "plan.xml", PRIOR_XML)
    _call(live, "mapping", page="timeline", **MAP, extra1=PHASE)
    _restore(live, "pptx", _export(live, "pptx", "onepager"), "onepager")
    assert st.onepager is not None and st.onepager.schedule is None
    said = _drop(live, "plan.xml", PRIOR_XML)
    assert said["toast"]["text"] == _replacing_sentence(
        "plan.xml", "", 6, f"{KEEPS} and its 1 extra field."
    )
    assert st.onepager is not None and st.onepager.mapping == sr.FieldMapping(LANE, FLAG, (PHASE,))
    _pair(live)
    _call(live, "mapping", page="compare", slot="prior", **MAP)
    _call(live, "mapping", page="compare", slot="current", lane=PHASE, include=FLAG)
    _call(live, "target", page="compare", target="4")
    _restore(live, "xlsx", _export(live, "xlsx"))
    assert st.onepager_current is not None and st.onepager_current.schedule is None
    said = _drop(live, "April.xml", CURRENT_XML, "current")
    assert said["toast"]["text"] == _replacing_sentence(
        "April.xml",
        "CURRENT",
        7,
        f"{KEEPS}. It takes the pair's driving-slack target, Unique ID 4.",
    )
    current = st.onepager_current
    assert current is not None and current.mapping == sr.FieldMapping(PHASE, FLAG)
    assert _state(current) == (4, False, False)


def test_a_unique_id_of_eighteen_digits_is_a_target_and_one_of_nineteen_is_not(
    live: Live,
) -> None:
    """A3 (ruling L-e): a Unique ID of 1 to 18 ASCII digits is a target — a file no schedule
    holds is still SET (G13) — and 19 digits, a sign, a space inside or another script's digits
    are refused by name, changing nothing; through ``/api`` and through ``perform``. Red before:
    eleven digits were refused."""
    _pair(live)
    st = live.state
    got = _call(live, "target", page="compare", target=EIGHTEEN)
    assert got["label"] == f"Driving-slack target: Unique ID {EIGHTEEN}"
    assert _state(st.onepager_prior)[0] == _state(st.onepager_current)[0] == int(EIGHTEEN)
    for typed in (NINETEEN, "-" + EIGHTEEN[1:], "12345 678", "١٢٣", "0" + EIGHTEEN):
        held, log = _owned(st), _log(live)
        got = _call(live, "target", page="compare", target=typed)
        assert got["label"] is None and got["toast"] == {"text": NOT_A_UID, "status": "warn"}, typed
        assert _owned(st) == held and _log(live) == log
        out = _do(st, "target", page="compare", target=typed)
        assert (out.label, out.toast) == (None, NOT_A_UID) and _owned(st) == held
    out = _do(st, "target", page="compare", target="999999999999999999")
    assert out.label == "Driving-slack target: Unique ID 999999999999999999"


def test_an_eighteen_digit_target_survives_every_export_and_its_restore(live: Live) -> None:
    """Law 2: an 18-digit target round-trips — the record's settings text is ``str(target)`` and
    its reader takes 18 digits — through the PowerPoint, the PDF and the workbook: each restored
    pair holds the SAME target, field for field (but the schedule and its digest, G24). Red
    before: the target could not be set."""
    _mapped_pair(live)
    _call(live, "slack", page="compare", show="on")
    assert _call(live, "target", page="compare", target=EIGHTEEN)["label"] is not None
    st = live.state
    live_pair = (st.onepager_prior, st.onepager_current)
    for fmt in ("pptx", "pdf", "xlsx"):
        _restore(live, fmt, _export(live, fmt))
        back = (st.onepager_prior, st.onepager_current)
        assert [_state(d) for d in back] == [(int(EIGHTEEN), True, False)] * 2, fmt
        assert back == tuple(_bare(d) for d in live_pair), fmt
        st.onepager_prior, st.onepager_current = live_pair


def test_the_change_is_refused_on_where_the_two_files_count_a_day_differently_and_off_always_works(
    live: Live,
) -> None:
    """A4 (i): while both documents hold a target and their files count a working day
    differently (480 and 600 minutes), "show the change" turned ON is refused by name — alone,
    or with "show" in one body (refused WHOLE) — changing nothing; "show" alone is accepted, and
    OFF is always accepted. With no target the switch may be turned on (nothing is subtracted
    then). Red before: "Change from PRIOR shown" passed."""
    st = live.state
    _pair(live, PRIOR_XML, CURRENT_600)
    for slot in ("prior", "current"):
        _call(live, "mapping", page="compare", slot=slot, **MAP)
    assert _call(live, "slack", page="compare", change="on")["label"] == "Change from PRIOR shown"
    _call(live, "target", page="compare", target="4")
    prior, current = st.onepager_prior, st.onepager_current
    assert prior is not None and prior.slack is not None and prior.slack.per_day == 480
    assert current is not None and current.slack is not None and current.slack.per_day == 600
    got = _call(live, "slack", page="compare", change="off")
    assert got["label"] == "Change from PRIOR hidden"
    for fields in ({"change": "on"}, {"show": "on", "change": "on"}, {"change": "ON"}):
        held, log = _owned(st), _log(live)
        got = _call(live, "slack", page="compare", **fields)
        assert got["label"] is None and got["toast"] == {"text": DAY_LENGTHS, "status": "warn"}
        assert _owned(st) == held and _log(live) == log, fields
        out = _do(st, "slack", page="compare", **fields)
        assert (out.label, out.toast, out.status) == (None, DAY_LENGTHS, "warn")
    assert _state(st.onepager_prior) == (4, False, False)
    assert _call(live, "slack", page="compare", show="on")["label"] == "Driving slack shown"
    assert _call(live, "slack", page="compare", show="off", change="off")["label"] == (
        "Driving slack hidden"
    )
    # the same pair on ONE day length: the change is a number, and may be shown
    _drop(live, "April.xml", CURRENT_XML, "current")
    assert _call(live, "slack", page="compare", change="on")["label"] == "Change from PRIOR shown"


@pytest.mark.parametrize("kind", ["unknown", "summary", "undated", "inactive"])
def test_a_target_no_file_holds_is_set_and_the_toast_says_why_nothing_shows(
    live: Live, kind: str
) -> None:
    """A5 (G13): a target no file holds, a summary, an undated or an inactive task is still SET
    — one step, the label unchanged — and the toast says why nothing shows, each refusing side's
    sentence after "Driving-slack target set", ``warn`` when both sides refuse; it names no task
    (Law 1: the sentinel names are nowhere in the answer). Red before: the toast said only that
    the target was set."""
    target = {"unknown": 999, "summary": 0, "undated": 7, "inactive": 8}[kind]
    _pair(live, _odd(PRIOR_XML), _odd(CURRENT_XML))
    for slot in ("prior", "current"):
        _call(live, "mapping", page="compare", slot=slot, **MAP)
    got = _call(live, "target", page="compare", target=str(target))
    assert got["label"] == f"Driving-slack target: Unique ID {target}"
    why = [WHY[kind].format(t=target, side=side) for side in ("PRIOR", "CURRENT")]
    assert got["toast"] == {
        "text": f"Driving-slack target set: Unique ID {target}. {why[0]} {why[1]}",
        "status": "warn",
    }
    said = json.dumps([got["label"], got["toast"], got["history"]])
    assert not [w for w in (UNDATED_NAME, DORMANT_NAME, TITLE, LEFT_NAME) if w in said]
    for doc in (live.state.onepager_prior, live.state.onepager_current):
        assert doc is not None and doc.slack is not None and doc.slack.refusal == kind


def test_the_fields_sentence_says_selected(live: Live) -> None:
    """A9: the fields' toast counts the tasks SELECTED — the card's word — not "drawn": the slide
    may still leave some off. Red before: "4 tasks drawn"."""
    _drop(live, "plan.xml", PRIOR_XML)
    got = _call(live, "mapping", page="timeline", **MAP)
    assert got["toast"]["text"] == (
        "Fields chosen for the schedule: 4 tasks selected, 2 flagged tasks left out."
    )
    _pair(live)
    got = _call(live, "mapping", page="compare", slot="current", lane=PHASE, include=FLAG)
    assert got["toast"]["text"] == (
        "Fields chosen for the CURRENT schedule: 6 tasks selected, 1 flagged task left out."
    )


#: A10's kinds: what one body changes, from MAP + Phase as extras, and the label it is logged
#: under (Compare's CURRENT; the Timeline's is the same without "CURRENT: ", capitalised).
_KINDS = {
    "lane": ({"lane": AREA}, "swimlane field chosen"),
    "include": ({"include": WIDER}, "include flag chosen"),
    "add": ({"add": AREA}, "a field added"),
    "remove": ({"remove": PHASE}, "a field removed"),
}


@pytest.mark.parametrize("kind", list(_KINDS))
def test_the_log_names_the_kind_of_a_single_field_change_and_never_a_label(
    live: Live, kind: str
) -> None:
    """A10: a body that changes exactly ONE part of the mapping is logged by its KIND — on
    Compare "<SLOT>: …", on the Timeline the same capitalised — and never by a field's label,
    alias or key (Law 1). The whole list of extras sent with one more is "a field added" too.
    Red before: every change was "… fields changed"."""
    body, said = _KINDS[kind]
    _drop(live, "plan.xml", PRIOR_XML)
    _call(live, "mapping", page="timeline", **MAP, extra1=PHASE)
    _pair(live)
    _call(live, "mapping", page="compare", slot="current", **MAP, extra1=PHASE)
    for page, label in (("compare", f"CURRENT: {said}"), ("timeline", said[:1].upper() + said[1:])):
        got = _call(live, "mapping", page=page, slot="current", **body)
        assert got["label"] == label and got["history"][0] == label, (page, got.get("toast"))
        shown = json.dumps([got["label"], got["history"]])
        assert not [w for w in (ALIAS, "Phase", "Area", "Wider", "Text", "ext:") if w in shown]
    if kind == "add":  # the whole list of extras, one more than before
        out = _do(live.state, "mapping", page="compare", slot="current", extra1=PHASE, extra2=AREA)
        assert out.label is None  # Area is there already: no change, no step
        out = _do(live.state, "mapping", page="compare", slot="current", extra1=AREA)
        assert out.label == "CURRENT: a field removed"
        out = _do(live.state, "mapping", page="compare", slot="current", extra1=AREA, extra2=WIDER)
        assert out.label == "CURRENT: a field added"


def test_a_body_that_changes_several_parts_keeps_the_fields_changed_label(live: Live) -> None:
    """A10: a body that changes more than one part — the swimlane and the flag, two extras — or
    one that chooses no field — a swimlane cleared, the extras re-ordered — keeps "<SLOT> schedule
    fields changed" / "Schedule fields changed". A HOLD: green before (every change had this
    label) but for the swimlane chosen again. The last two bodies add — then remove — ONE extra
    field AND re-order the ones kept: two parts, so not "a field added" / "a field removed"
    (the re-order is a part of its own: AV-2, red when ``_kind`` does not see it)."""
    _pair(live)
    _call(live, "mapping", page="compare", slot="current", **MAP)
    for body in (
        {"lane": PHASE, "include": WIDER},
        {"extra1": AREA, "extra2": WIDER},
        {"extra1": WIDER, "extra2": AREA},
        {"lane": ""},
        {"lane": LANE},
        {"extra1": AREA, "extra2": WIDER, "extra3": PHASE},  # (WIDER, AREA) + PHASE, re-ordered
        {"extra1": PHASE, "extra2": AREA},  # WIDER removed, AREA and PHASE re-ordered
    ):
        got = _call(live, "mapping", page="compare", slot="current", **body)
        if body == {"lane": LANE}:
            assert got["label"] == "CURRENT: swimlane field chosen"
            continue
        assert got["label"] == "CURRENT schedule fields changed", body
    _drop(live, "plan.xml", PRIOR_XML)
    out = _do(live.state, "mapping", page="timeline", **MAP, extra1=PHASE)
    assert out.label == "Schedule fields changed"


def _cleared(live: Live, page: str) -> tuple[str | None, str | None]:
    """The clear through ``/api`` — its label — then undone, and the same clear through
    ``perform`` — the page's sentence, read before a page view takes it (it is said once)."""
    label = _call(live, "clear", page=page)["label"]
    _call(live, "undo", page=page)
    st = live.state
    out = _do(st, "clear", page=page)
    assert out.label == label
    return label, st.onepager_compare_msg if page == "compare" else st.onepager_msg


@pytest.mark.parametrize(
    "case", ["timeline", "one-slot", "both-schedules", "mixed", "both-lists", "one-list"]
)
def test_clearing_a_schedule_says_schedule_and_an_excel_list_keeps_its_words(
    live: Live, case: str
) -> None:
    """V3 (the lead's ruling on B11): a schedule is not "a list". Clearing a slot that holds a
    schedule is "Schedule cleared"; Compare's clear says "Both schedules cleared" when both
    slots hold schedules and "Both slots cleared" when a schedule is beside an Excel list or an
    empty slot — the label and the page's sentence alike. An Excel list keeps its words, byte for
    byte: "List cleared", "Both lists cleared" (a HOLD: green before)."""
    st = live.state
    if case == "timeline":
        _drop(live, "plan.xml", PRIOR_XML)
        assert _cleared(live, "timeline") == ("Schedule cleared", "Schedule cleared.")
        assert st.onepager is None
        return
    if case == "both-lists":
        for side in ("prior", "current"):
            upload(live.port, "/onepager-compare/upload", ROWS, f"{side}.xlsx", slot=side)
        upload(live.port, "/onepager/upload", ROWS, "list.xlsx")
        assert _cleared(live, "compare") == ("Both lists cleared", "Both lists cleared.")
        assert _cleared(live, "timeline") == ("List cleared", "List cleared.")
        return
    if case == "one-list":
        # the lead's ruling on AV-3: an Excel list beside an EMPTY slot keeps its words too —
        # no schedule is on the page, so nothing of an Excel list's world moves (a HOLD)
        upload(live.port, "/onepager-compare/upload", ROWS, "prior.xlsx", slot="prior")
        assert _cleared(live, "compare") == ("Both lists cleared", "Both lists cleared.")
        return
    if case == "one-slot":
        _drop(live, "April.xml", CURRENT_XML, "current")
        want = "Both slots cleared"
    elif case == "both-schedules":
        _pair(live)
        want = "Both schedules cleared"
    else:
        upload(live.port, "/onepager-compare/upload", ROWS, "March.xlsx", slot="prior")
        _drop(live, "April.xml", CURRENT_XML, "current")
        want = "Both slots cleared"
    assert _cleared(live, "compare") == (want, f"{want}.")
    assert st.onepager_prior is None and st.onepager_current is None
    assert _log(live)[-1] == want
