"""LODESTAR 2.9: where a task's work STOPS travels as data, and record format 8 (lead A193's
rulings R-A193-5, 12, 13, 14 and 23). Nothing on a slide draws a piece in this stage.

* **``OnePagerItem.pieces``**: the dates a split task was worked between, from the schedule's own
  work records, held to the task's start and finish.
* **Format 8** is written whenever ANY selected task of ANY list of the record has pieces: outside
  the date window, in the second schedule of a Timeline, in Compare's PRIOR alone. 2.8.1 refuses it
  by name; handed the pieces under a smaller number it would drop them and draw a solid bar.
* **``parents``**, the flagged summary over a task, travels beside it and raises no number; nor does
  **``unread``**, the Unique IDs of the tasks whose work records could not be read (R-A193-24).
* **Every way in refuses a record no export writes**, by name, with the session untouched — and an
  Excel sheet with a line deleted, doubled, moved or misnamed.

THE ORACLES. Where work stopped: ``splits_oracle`` (MPXJ's reading of the ``.mpp``, and for four
bars MS Project's own screen). Whose summary is whose: the file's ``OutlineNumber``
(``deck_population.outline_of``). What 2.8.1 says and writes: the RELEASED archive (``git show
efa90cea:lodestar/LODESTAR.pyz``, sha256 1f469392bbfe6fe0…, FORMATS (1, 2, 4, 5, 6, 7)), run on
this tree's exports on 2026-12-23 (:data:`REFUSED_BY_2_8_1`, :data:`RECORDS_OF_2_8_1`). Each
refusal is typed here. Every guard was seen red on the mutant its docstring names, or by its own
control.
"""

from __future__ import annotations

import copy
import datetime as dt
import gzip
import hashlib
import io
import re
import zipfile
from collections.abc import Callable
from dataclasses import replace
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest
import test_lodestar_hand_items as hand
from test_lodestar_join_restore_marking import _pdf_shown, _pdf_streams
from test_lodestar_lane_colours import _restore
from test_lodestar_lane_grounds import carried
from test_lodestar_options_marking import CUI, UNC, _exports, _strips
from test_lodestar_stopped_tasks import FLAG, LANE, _at, _block, plan_xml

from reports import splits_oracle as so
from reports.deck_population import outline_of
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.lodestar_history import capture
from schedule_forensics.web.onepager import onepager_deck
from schedule_forensics.web.onepager_compare import onepager_compare_deck

GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"
#: name -> (the committed conversion, its ``.mpp`` in the MPXJ table)
FILES = {
    "twin": ("ssi_uid152/Large_Test_File", so.TWIN),
    "ltf": ("fuse_ltf/Large_Test_File", "00_REFERENCE_INTAKE/mpp/Large Test File.mpp"),
    "ltf2": ("fuse_ltf/Large_Test_File2", "00_REFERENCE_INTAKE/mpp/Large Test File2.mpp"),
    "leveled": (
        "ssi_uid152_leveled/Large_Test_File_Leveled",
        "00_REFERENCE_INTAKE/mpp/Large Test File Leveled.mpp",
    ),
    "hard1": (
        "fuse_hardfile/Hard_File_updated",
        "00_REFERENCE_INTAKE/mpp/Hard_File_updated.mpp",
    ),
    "hard2": (
        "fuse_hardfile/Hard_File_updated2",
        "00_REFERENCE_INTAKE/mpp/Hard_File_updated2.mpp",
    ),
}
#: The operator's swimlane field and include flag on the Large Test File ("UCP-9", 16 tasks), and
#: a longer list of it ("Handoff", 113 tasks: slides past the first).
TEXT30, UCP9, HANDOFF = "ext:188744016", "ext:188743979", "ext:188743760"
#: ...and of the Hard File, which has neither: every active task, by whether it is critical. Its
#: second update holds two split tasks (187, 269) and one, complete, whose work records cannot be
#: read (210): the first verifier's V1-1.
HARD_FIELDS = {"lane": "std:Critical", "include": "std:Active"}
#: The four bars MS Project's own screen shows split among the twin's sixteen.
SHOWN = ("6997", "5541", "5540", "5543")
KINDS = ("pptx", "pdf", "xlsx", "stripped")
WHOLE = ("pptx", "pdf", "xlsx")
GEN = "LODESTAR 2.8.1"  # the archive's own generator, so its records compare
Pieces = tuple[tuple[dt.date, dt.date], ...]


@cache
def _data(name: str) -> bytes:
    return gzip.decompress((GOLDEN / f"{FILES[name][0]}.mspdi.xml.gz").read_bytes())


@cache
def _schedule(name: str) -> sr.Schedule:
    return sr.read_mspdi(_data(name), f"{name}.xml")


def drop(st: LodestarState, name: str, page: str = "timeline", /, **params: str) -> None:
    """A committed schedule dropped on ``page`` as the server hands it on."""
    got = la.perform(
        st,
        st.history,
        "upload",
        {"page": page, "kind": "list", **params},
        max_bytes=20 << 20,
        upload=(f"{name}.xml", b""),
        schedule=(_schedule(name), ls.digest(_data(name))),
    )
    assert got.label, got.toast


def timeline(*names: str, include: str = UCP9) -> LodestarState:
    st = LodestarState()
    drop(st, names[0])
    hand.act(st, "mapping", lane=TEXT30, include=include)
    for name in names[1:]:
        drop(st, name, add="1")
    return st


def pair(prior: str, current: str, include: str = UCP9) -> LodestarState:
    st = LodestarState()
    for slot, name in (("prior", prior), ("current", current)):
        drop(st, name, "compare", slot=slot)
        hand.act(st, "mapping", "compare", slot=slot, lane=TEXT30, include=include)
    return st


def _windowed() -> LodestarState:
    """The date window holds no split bar: 2024-07-01 to 07-21, before the first of them."""
    st = timeline("twin")
    hand.act(st, "window", start="2024-06-01", end="2024-07-21")
    deck = onepager_deck(st, hand.TODAY)
    assert deck is not None
    on = {p.uid for page in deck.pages for p in page.items}
    assert on and not on & set(SHOWN), "the control: every split bar is off the slide"
    return st


def _quiet(st: LodestarState, slot: str) -> LodestarState:
    """``slot``'s schedule with none of its split tasks: a list that has no pieces."""
    setattr(st, slot, _without_splits(getattr(st, slot)))
    return st


def _without_splits(doc: Any) -> Any:
    items = tuple(it for it in doc.items if not it.pieces)
    assert 0 < len(items) < len(doc.items)
    gone = {str(it.row) for it in doc.items if it.pieces}
    rows = [cells for n, cells in doc.rows if str(n) not in gone]
    kept = [replace(it, row=n) for n, it in enumerate(items, start=2)]
    return replace(doc, items=tuple(kept), rows=tuple(enumerate(rows, start=1)))


def _second_only() -> LodestarState:
    """Two schedules on one Timeline, split tasks in the SECOND alone."""
    st = timeline("twin", "ltf2")
    first, second = ls.timeline_parts(st)
    pairs = [(first.ordinal, _without_splits(first.doc)), (second.ordinal, second.doc)]
    st.onepager_parts, st.onepager = ls.assemble(pairs)
    return st


def hard() -> LodestarState:
    st = LodestarState()
    drop(st, "hard2")
    hand.act(st, "mapping", **HARD_FIELDS)
    return st


def hard_pair() -> LodestarState:
    """The Hard File's second update as PRIOR, its first as CURRENT: split tasks on both sides,
    unread work in PRIOR alone."""
    st = LodestarState()
    for slot, name in (("prior", "hard2"), ("current", "hard1")):
        drop(st, name, "compare", slot=slot)
        hand.act(st, "mapping", "compare", slot=slot, **HARD_FIELDS)
    return st


def _swapped() -> LodestarState:
    """Pieces in PRIOR alone, then Swap: they are the CURRENT bar's now."""
    st = _quiet(pair("ltf2", "twin"), "onepager_current")
    hand.act(st, "swap", "compare")
    return st


def _dressed_timeline() -> LodestarState:
    st = timeline("twin", "ltf2")
    deck = onepager_deck(st, hand.TODAY)
    assert deck is not None
    lane = deck.pages[0].lanes[0].name
    assert hand.act(st, "colours", lane1=lane, colour1="Rose").label
    assert hand.act(st, "grounds", lane1=lane, ground1="Grey").label
    assert hand.add(st).label
    return st


def _dressed_pair() -> LodestarState:
    st = pair("twin", "ltf2")
    deck = onepager_compare_deck(st, hand.TODAY)
    assert deck is not None
    lane = deck.pages[0].lanes[0].name
    assert hand.act(st, "colours", "compare", lane1=lane, colour1="Rose").label
    assert hand.act(st, "grounds", "compare", lane1=lane, ground1="White").label
    assert hand.act(st, "push", "compare", push="on").label
    return st


#: session -> (its page, its maker, the lists' own format, the slots that hold pieces)
SESSIONS: dict[str, tuple[str, Callable[[], LodestarState], int, tuple[str, ...]]] = {
    "timeline": ("timeline", lambda: timeline("twin"), 4, ("list",)),
    "windowed": ("timeline", _windowed, 4, ("list",)),
    "several": ("timeline", lambda: timeline("twin", "ltf2"), 5, ("list", "list 2")),
    "second-only": ("timeline", _second_only, 5, ("list 2",)),
    "compare": ("compare", lambda: pair("twin", "ltf2"), 4, ("prior", "current")),
    "prior-only": (
        "compare",
        lambda: _quiet(pair("ltf2", "twin"), "onepager_current"),
        4,
        ("prior",),
    ),
    "swapped": ("compare", _swapped, 4, ("current",)),
    "dressed": ("timeline", _dressed_timeline, 5, ("list", "list 2")),
    "dressed-pair": ("compare", _dressed_pair, 4, ("prior", "current")),
    "unread": ("timeline", hard, 4, ("list",)),
    "unread-prior": ("compare", hard_pair, 4, ("prior", "current")),
}
#: The Unique IDs of the tasks whose work could not be read, by slot: MPXJ's own table says so too.
UNREAD: dict[str, dict[str, list[str]]] = {
    "unread": {"list": ["210"]},
    "unread-prior": {"prior": ["210"]},
}


@cache
def _made(name: str) -> tuple[LodestarState, dict[str, bytes]]:
    """A session of :data:`SESSIONS` and its exports: read by the tests, never changed."""
    page, make, _base, _slots = SESSIONS[name]
    st = make()
    return st, _exports(st, page)


def _record(st: LodestarState, page: str) -> dict[str, Any]:
    rec: dict[str, Any] = sp.build_payload(st, page, program=GEN)["lodestar"]
    return rec


def _docs(st: LodestarState, page: str) -> dict[str, Any]:
    """The documents a record of ``page`` is written from, by its slots."""
    if page == "compare":
        return {"prior": st.onepager_prior, "current": st.onepager_current}
    if ls.holds_parts(st):
        parts = ls.timeline_parts(st)
        return dict(zip(sp.PART_SLOTS, (p.doc for p in parts), strict=False))
    return {"list": st.onepager}


def _told(doc: Any) -> list[tuple[Any, ...]]:
    """What a schedule's items, and its list of the tasks whose work could not be read, must bring
    back through every door."""
    told: list[tuple[Any, ...]] = [
        (it.row, it.uid, it.start, it.finish, it.shape, it.done_part, it.parent, it.pieces)
        for it in doc.items
    ]
    return [*told, doc.unread]


# ── the data ──────────────────────────────────────────────────────────────────────────────────


def _days(text: str) -> tuple[dt.date, dt.date]:
    a, b = text.split("/")
    return dt.date.fromisoformat(a[:10]), dt.date.fromisoformat(b[:10])


@pytest.mark.parametrize("name", list(FILES))
def test_a_tasks_pieces_are_the_days_mpxj_says_it_was_worked(name: str) -> None:
    """Every task of six committed schedules against MPXJ's reading of the ``.mpp``: a split
    task's pieces are its worked stretches as dates, the first from the task's own start and the
    last to its own finish; every other task — one run, a summary, a milestone, one the reader
    withholds — has none. Red with ``_pieces`` returning ``()``, and with a day taken off a stop."""
    table = so.MPXJ_W[FILES[name][1]]
    seen = touching = 0
    for task in _schedule(name).tasks:
        got = ls._pieces(task)
        if task.uid not in table.segments or task.uid in table.withheld:
            assert got == (), task.uid
            continue
        assert task.start is not None and task.finish is not None
        want = [list(_days(s)) for s in table.segments[task.uid]]
        want[0][0], want[-1][1] = task.start.date(), task.finish.date()
        assert [list(p) for p in got] == want, task.uid
        seen += 1
        touching += any(a[1] == b[0] for a, b in pairwise(got))
    assert seen == len(set(table.segments) - set(table.withheld)) and seen >= 1
    if name in ("hard1", "hard2"):
        assert touching, "UID 187 stops from 08:00 to 17:00 of one day: two pieces on one date"


def test_the_operators_four_bars_stop_where_ms_projects_screen_shows_it() -> None:
    """The only oracle that is not MPXJ's: the operator's screenshot, read to a day either way."""
    items = {it.uid: it for it in _made("timeline")[0].onepager.items}  # type: ignore[union-attr]
    assert {uid for uid, it in items.items() if it.pieces} == set(SHOWN)
    for uid in SHOWN:
        drawn = [tuple(map(dt.date.fromisoformat, ends)) for ends in so.SCREEN[int(uid)]]
        got = items[uid].pieces
        assert len(got) == len(drawn)
        for mine, theirs in zip(got, drawn, strict=True):
            for a, b in zip(mine, theirs, strict=True):
                assert abs((a - b).days) <= so.SCREEN_DAYS, (uid, got)


def test_the_pieces_are_held_to_the_tasks_own_dates() -> None:
    """By hand. The reader takes work a minute outside a task: task 1's first block starts at 23:59
    of the day BEFORE its start, task 2's last ends a minute past midnight of the day AFTER its
    finish; task 3's work starts two days late and ends two days early; and task 4's first stretch
    is over half a minute before its start. Each row's pieces still
    start and end with the row — unheld, the record would be refused by its own reader. The task
    runs 2025-03-03 to 03-21, stopped from 03-07 to 03-17."""
    first, last = (_at(3), _at(7, "17:00")), (_at(17), _at(21, "17:00"))
    blocks = {
        1: (_block(2, _at(2, "23:59"), first[1]), _block(1, *last)),
        2: (_block(2, *first), _block(1, _at(17), _at(22, "00:01"))),
        3: (_block(2, _at(5), first[1]), _block(1, _at(17), _at(19, "17:00"))),
        4: (_block(2, _at(2, "23:59"), f"{_at(2, '23:59')[:-2]}30", "PT0H0M30S"), _block(1, *last)),
    }
    plan = {uid: (f"T{uid}", 0, "", found, True) for uid, found in blocks.items()}
    data = plan_xml(plan)
    for uid in (b"<UID>1</UID>", b"<UID>4</UID>"):  # tasks 1 and 4 start at midnight
        at = data.index(uid, data.index(b"<Tasks>"))
        data = data[:at] + data[at:].replace(b"T08:00:00</Start>", b"T00:00:00</Start>", 1)
    late = f"<Finish>{_at(21, '17:00')}</Finish>".encode()
    at = data.index(b"<UID>2</UID>")
    data = data[:at] + data[at:].replace(late, f"<Finish>{_at(22, '00:00')}</Finish>".encode(), 1)
    schedule = sr.read_mspdi(data, "plan.xml")
    raw = {t.uid: t.segments for t in schedule.tasks}
    assert all(len(found) == 2 for found in raw.values()), raw
    march = lambda n: dt.date(2025, 3, n)  # noqa: E731
    assert raw[1][0][0].date() == march(2), "the control: the work itself starts the day before"
    assert raw[4][0][1].date() == march(2), "...and task 4's first stretch ends there too"
    doc = ls.document(schedule, sr.FieldMapping(LANE, FLAG), source="p", digest="d")
    assert {it.uid: it.pieces for it in doc.items} == {
        "1": ((march(3), march(7)), (march(17), march(21))),
        "2": ((march(3), march(7)), (march(17), march(22))),
        "3": ((march(3), march(7)), (march(17), march(21))),
        "4": ((march(3), march(3)), (march(17), march(21))),
    }
    st = LodestarState(onepager=doc)
    back, got = _restore(_exports(st, "timeline")["pptx"], "pptx")
    assert got.label and _told(back.onepager) == _told(doc)


def test_a_document_that_differs_in_its_pieces_alone_is_another_document() -> None:
    """The layout cache's key and undo both compare documents: were ``pieces`` left out of the
    comparison, a slide laid out before a stop moved would be served after it."""
    doc = _made("timeline")[0].onepager
    assert doc is not None
    at = next(n for n, it in enumerate(doc.items) if it.pieces)
    items = list(doc.items)
    items[at] = replace(items[at], pieces=())
    other = replace(doc, items=tuple(items))
    assert other != doc and hash(items[at]) != hash(doc.items[at])
    assert "pieces=" in repr(doc.items[at]) and "pieces=" not in repr(items[at])
    a, b = LodestarState(onepager=doc), LodestarState(onepager=other)
    assert capture(a) != capture(b)


# ── the record: when it is format 8, and what is in it ────────────────────────────────────────


@pytest.mark.parametrize("name", list(SESSIONS))
def test_any_selected_split_task_makes_the_record_format_8(name: str) -> None:
    """In ANY list, drawn or not: the date window hides every split bar of "windowed",
    "prior-only" has them in Compare's PRIOR alone and "second-only" in the second schedule of a
    Timeline alone. Red on ``pieced`` asking the first list, or no second schedule, or Compare's
    CURRENT, and on a record written from the slide's items."""
    page, _make, base, slots = SESSIONS[name]
    st, _files = _made(name)
    rec = _record(st, page)
    assert (rec["format"], rec["base"]) == (8, base)
    assert tuple(slot for slot, item in rec["lists"].items() if "pieces" in item) == slots
    for slot, doc in _docs(st, page).items():
        want = [
            [str(it.row), it.uid, [[a.isoformat(), b.isoformat()] for a, b in it.pieces]]
            for it in doc.items
            if it.pieces
        ]
        assert rec["lists"][slot].get("pieces", []) == want
        assert bool(want) == (slot in slots)
    # what a 6 and a 7 carry stands beside it
    keys = {"dressed": ("colours", "backgrounds", "manual"), "dressed-pair": ("push",)}
    assert all(key in rec for key in keys.get(name, ()))
    settings = oa._record(st, page, GEN)
    assert not isinstance(settings, str) and settings[1]["format"] == 8  # the deck's Title too


def test_the_record_says_6997_stopped_from_november_to_january() -> None:
    """The shape on the wire, typed: strings, and dates with no time of day."""
    rec = _record(_made("timeline")[0], "timeline")
    (line,) = [e for e in rec["lists"]["list"]["pieces"] if e[1] == "6997"]
    row = next(n for n, cells in rec["lists"]["list"]["rows"] if cells[1] == "6997")
    assert line == [
        str(row),
        "6997",
        [["2024-11-01", "2024-11-01"], ["2025-01-06", "2025-03-14"]],
    ]


def test_a_tasks_flagged_summary_travels_by_the_files_own_outline() -> None:
    """``parents`` against the file's OutlineNumber, and it raises no number: the same list with no
    split task is a format 4."""
    st = timeline("twin", include=HANDOFF)
    doc = st.onepager
    assert doc is not None
    selected = {it.uid for it in doc.items}
    over = outline_of(_data("twin"))
    want = [
        [str(it.row), it.uid, nearest]
        for it in doc.items
        if (nearest := next((u for u in over[it.uid] if u in selected), ""))
    ]
    assert len(want) == 8 and _record(st, "timeline")["lists"]["list"]["parents"] == want
    rec = _record(_quiet(st, "onepager"), "timeline")
    assert rec["format"] == 4 and rec["lists"]["list"]["parents"] and "base" not in rec
    assert "pieces" not in rec["lists"]["list"]


@pytest.mark.parametrize("name", list(SESSIONS))
def test_the_tasks_whose_work_could_not_be_read_travel_by_unique_id(name: str) -> None:
    """R-A193-24: a list names them, by Unique ID alone, only where it has any. By MPXJ's table the
    file has one more run of work there than its task's dates hold. Red with the key not written."""
    page = SESSIONS[name][0]
    lists = _record(_made(name)[0], page)["lists"]
    got = {slot: item["unread"] for slot, item in lists.items() if "unread" in item}
    assert got == UNREAD.get(name, {})
    if got:
        assert {str(uid) for uid in so.MPXJ_W[FILES["hard2"][1]].withheld} == {"210"}


def test_unread_work_raises_no_number() -> None:
    """The same list with no split task: format 4, with the key; every door brings it back, and
    the record it writes again is the same."""
    st = _quiet(hard(), "onepager")
    rec = _record(st, "timeline")
    assert rec["format"] == 4 and "base" not in rec
    assert rec["lists"]["list"]["unread"] == ["210"] and "pieces" not in rec["lists"]["list"]
    files = _exports(st, "timeline")
    for kind in WHOLE:
        back, got = _restore(files[kind], kind)
        assert got.label and _told(back.onepager) == _told(st.onepager), kind
        assert _record(back, "timeline") == rec, kind


#: The record the RELEASED 2.8.1 writes of these sessions (sha256, 16 hex; the module docstring).
RECORDS_OF_2_8_1 = {
    "timeline": "eede8a1c5fd4144a",
    "windowed": "5d7451d313a59d3e",
    "several": "d9450d97d876daed",
    "compare": "c41571d8a9069a3a",
    "prior-only": "7b1ce9b5faa347a2",
    "swapped": "7fc484457e206ff3",
    "dressed": "e403c54a7b04dca2",
    "dressed-pair": "fa5d8dea6e868c07",
    "second-only": "7a306b7139d72625",
    "unread": "008e3ce8d418c434",
    "unread-prior": "a7fc1c5e331cc97f",
}


@pytest.mark.parametrize("name", list(SESSIONS))
def test_beside_the_three_keys_the_record_is_2_8_1s(name: str, old_rules: Any) -> None:
    """With the three keys put back the record is 2.8.1's, byte for byte — and what the keys add
    is themselves and the number, nothing else (LAW 1: no name, no time of day, no task left
    out) — but, on the row of a task whose work stopped before its done point, the done part.

    Lead note: LODESTAR 2.9's drawing stage gives such a task its done part again (2.8.1: none),
    and Marco 3.1.0 a summary (2026-12-28, ADR-0598: WAS a split task's row alone), so the session
    itself is made a second time with 2.8.1's rules."""
    page, make, base, _slots = SESSIONS[name]
    st, _files = _made(name)
    now = _record(st, page)
    with old_rules():
        was = _record(make(), page)
    digest = hashlib.sha256(sp.payload_bytes({"lodestar": was})).hexdigest()[:16]
    assert digest == RECORDS_OF_2_8_1[name]
    stripped = copy.deepcopy(now)
    docs = _docs(st, page)
    news: list[Any] = []
    for slot, item in stripped["lists"].items():
        split = {uid for _row, uid, _runs in item.get("pieces", [])}
        tasks = docs[slot].schedule.tasks
        summaries = {str(t.uid) for t in tasks if t.summary}  # lead note: ADR-0598 (2026-12-28)
        for at, (mine, old) in enumerate(
            zip(item["values"], was["lists"][slot]["values"], strict=True)
        ):
            if mine != old:  # one cell more, the last, on a split task's row or a summary's
                assert mine[:-1] == old and item["rows"][at + 1][1][1] in split | summaries
                assert 0 < float(mine[-1]) <= 1
                item["values"][at] = old
        rows = {(str(n), cells[1]) for n, cells in item["rows"][1:]}
        for key in ("pieces", "parents"):
            for row, uid, said in item.pop(key, []):
                assert (row, uid) in rows  # a selected task's, and no other's
                news += [said] if key == "parents" else [day for run in said for day in run]
        unread = item.pop("unread", [])
        assert {uid for _row, uid in rows}.issuperset(unread)
        news += unread
    assert news and all(re.fullmatch(r"\d+|\d{4}-\d\d-\d\d", said) for said in news)
    if "base" in was:
        stripped["format"] = was["format"]
    else:
        assert stripped.pop("base") == base
        stripped["format"] = base
    assert stripped == was


# ── every way out and in ──────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("kind", WHOLE)
@pytest.mark.parametrize("name", list(SESSIONS))
def test_every_door_brings_the_pieces_and_the_summaries_back(name: str, kind: str) -> None:
    """Through the PowerPoint, the PDF and the workbook: every task's pieces, summary, done part
    and dates, in every list; and the slide exported again writes the very same record."""
    page, _make, _base, _slots = SESSIONS[name]
    st, files = _made(name)
    back, got = _restore(files[kind], kind)
    assert got.label, got.toast
    mine, theirs = _docs(st, page), _docs(back, page)
    assert list(mine) == list(theirs)
    for slot in mine:
        assert _told(theirs[slot]) == _told(mine[slot]), slot
    assert any(it.pieces for doc in theirs.values() for it in doc.items)
    assert any(it.parent for doc in theirs.values() for it in doc.items)
    assert {s: list(d.unread) for s, d in theirs.items() if d.unread} == UNREAD.get(name, {})
    assert sp.payload_bytes(sp.build_payload(back, page, program=GEN)) == sp.payload_bytes(
        sp.build_payload(st, page, program=GEN)
    )
    assert oa.PIECES_LOST not in got.toast


def test_a_stopped_tasks_done_part_can_travel() -> None:
    """The record carries a stopped task's share, beside the pieces, through every door: 98 of the
    133 days of 6997. Lead note: the share was planted here until 2.9's own rule gave it."""
    st = timeline("twin")
    doc = st.onepager
    assert doc is not None
    assert {it.uid: it.done_part for it in doc.items if it.uid in SHOWN} == {
        "6997": 0.736842,  # 98 / 133, 2024-11-01 .. 2025-02-07 of 2025-03-14
        "5541": 0.767857,  # 172 / 224, 2024-07-22 .. 2025-01-10 of 2025-03-03
        "5540": 0.767857,
        "5543": 0.892857,  # 200 / 224, .. 2025-02-07
    }
    files = _exports(st, "timeline")
    for kind in WHOLE:
        back, got = _restore(files[kind], kind)
        assert got.label and _told(back.onepager) == _told(st.onepager), kind


def test_swap_then_export_then_restore_keeps_each_sides_own() -> None:
    st, _files = _made("compare")
    back, _got = _restore(_files["pdf"], "pdf")
    hand.act(back, "swap", "compare")
    again, got = _restore(_exports(back, "compare")["xlsx"], "xlsx")
    assert got.label
    assert _told(again.onepager_prior) == _told(st.onepager_current)
    assert _told(again.onepager_current) == _told(st.onepager_prior)


# ── a deck that lost its record ───────────────────────────────────────────────────────────────

LOST = (
    " Where work stopped was in the record this deck has lost, so a split task comes back as one "
    "solid bar."
)


@pytest.mark.parametrize("name", list(SESSIONS))
def test_a_deck_that_lost_its_record_is_rebuilt_and_says_the_stops_are_gone(name: str) -> None:
    """2.9's own PowerPoint, re-saved by a program that drops the hidden record, whose Title says
    8: rebuilt with solid bars, never refused, and the restore says what it lost — a Timeline, one
    of several schedules (which comes back as an Excel list) and Compare. Red with the Title held
    to its own keys, as a 7's is: every one of these refused."""
    page, _make, _base, _slots = SESSIONS[name]
    _st, files = _made(name)
    back, got = _restore(*carried(files, "stripped"))
    assert got.label, got.toast
    assert got.toast.endswith(LOST) and got.toast.count(LOST) == 1
    docs = [d for d in _docs(back, page).values() if d is not None]
    assert docs and not any(it.pieces or it.parent for d in docs for it in d.items)
    # ...and a deck with no split task says nothing of it
    if name == "timeline":
        quiet = _exports(_quiet(timeline("twin"), "onepager"), "timeline")
        _back, fine = _restore(*carried(quiet, "stripped"))
        assert fine.label and "Where work stopped" not in fine.toast


# ── what the released 2.8.1 does with them ────────────────────────────────────────────────────

#: What LODESTAR 2.8.1 says of a format-8 export, whole or stripped (the module docstring): 32 of
#: 32 files of :data:`SESSIONS` refused by this sentence, its session untouched.
REFUSED_BY_2_8_1 = (
    "Nothing restored from export.{kind}: the record is format 8; this program reads formats 1, 2, "
    "4, 5, 6 and 7."
)


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("name", ["timeline", "dressed", "prior-only"])
def test_lodestar_2_8_1_refuses_a_format_8_export_by_name(
    name: str, kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A SIMULATION of 2.8.1's reader — this tree's with 2.8.1's formats — says the sentence the
    released archive was measured to say. The Title of a deck of SEVERAL schedules names 8 as well
    ("dressed", stripped): its settings end early, and an 8 written after that point is lost."""
    data, ctype = carried(_made(name)[1], kind)
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4, 5, 6, 7))
    into = hand.example()
    before = capture(into)
    back, got = _restore(data, ctype, into)
    assert got.label is None and got.toast == REFUSED_BY_2_8_1.format(kind=ctype)
    assert capture(back) == before


# ── refused ───────────────────────────────────────────────────────────────────────────────────


def _bent(change: Callable[[dict[str, Any]], None], name: str = "timeline") -> dict[str, Any]:
    rec = copy.deepcopy(_record(_made(name)[0], SESSIONS[name][0]))
    change(rec)
    return rec


def _runs(rec: dict[str, Any], uid: str = "5541", slot: str = "list") -> list[Any]:
    """``uid``'s pieces in the record: 5541 has three."""
    return next(e[2] for e in rec["lists"][slot]["pieces"] if e[1] == uid)


def _entry(rec: dict[str, Any], uid: str = "5541") -> list[Any]:
    return next(e for e in rec["lists"]["list"]["pieces"] if e[1] == uid)


def _set(at: tuple[int, int], day: Any) -> Callable[[dict[str, Any]], None]:
    def change(rec: dict[str, Any]) -> None:
        _runs(rec)[at[0]][at[1]] = day

    return change


def _to_milestone(rec: dict[str, Any]) -> None:
    row = _entry(rec)[0]
    values = next(v for v in rec["lists"]["list"]["values"] if v[0] == row)
    values[3] = "milestone"
    del values[11:]


def _parent(at: int, said: Any) -> Callable[[dict[str, Any]], None]:
    def change(rec: dict[str, Any]) -> None:
        rec["lists"]["list"]["parents"][0][at] = said

    return change


def _unscheduled(rec: dict[str, Any]) -> None:
    """The pieces under an Excel list, on a Compare whose other list is a schedule."""
    item = rec["lists"]["prior"]
    rec["lists"]["prior"] = {k: item[k] for k in ("source", "sheet", "layout", "rows", "pieces")}


def _unread(said: Any) -> Callable[[dict[str, Any]], None]:
    def change(rec: dict[str, Any]) -> None:
        rec["lists"]["list"]["unread"] = said

    return change


def _split_and_unread(rec: dict[str, Any]) -> None:
    """187, split, with its done part taken off: the pieces alone say its work was read."""
    item = rec["lists"]["list"]
    del next(row for row in item["values"] if row[1] == "187")[11:]
    item["unread"] = ["187"]


def _only(slot: str, key: str) -> Callable[[dict[str, Any]], None]:
    """``slot``'s list an Excel one, but for ``key``."""

    def change(rec: dict[str, Any]) -> None:
        item = rec["lists"][slot]
        rec["lists"][slot] = {k: item[k] for k in ("source", "sheet", "layout", "rows", key)}

    return change


OF = "of the record's list schedule"
HELD = "a task whose work could not be read"
WAS_READ = f" is {HELD}, but it is a milestone or carries work that was"
#: name -> (session, what is done to its record, the refusal)
BENT: dict[str, tuple[str, Callable[[dict[str, Any]], None], str]] = {
    "one-piece": (
        "timeline",
        lambda r: _entry(r).__setitem__(2, [_runs(r)[0]]),
        "the pieces of row {row} " + OF + " are fewer than two",
    ),
    "no-pieces-of-one": (
        "timeline",
        lambda r: _entry(r).__setitem__(2, []),
        "the pieces of row {row} " + OF + " are fewer than two",
    ),
    "reversed": (
        "timeline",
        lambda r: _runs(r).reverse(),
        "the pieces of row {row} " + OF + " are out of order",
    ),
    "overlapping": (
        "timeline",
        _set((1, 0), "2024-10-31"),
        "the pieces of row {row} " + OF + " are out of order",
    ),
    "a-piece-backwards": (
        "timeline",
        _set((1, 1), "2024-12-04"),
        "the pieces of row {row} " + OF + " are out of order",
    ),
    "before-the-row": (
        "timeline",
        _set((0, 0), "2024-07-21"),
        "the pieces of row {row} " + OF + " are outside the row's dates",
    ),
    "after-the-row": (
        "timeline",
        _set((2, 1), "2025-03-04"),
        "the pieces of row {row} " + OF + " are outside the row's dates",
    ),
    "late-first": (
        "timeline",
        _set((0, 0), "2024-07-23"),
        "the pieces of row {row} " + OF + " do not start and finish with the row",
    ),
    "early-last": (
        "timeline",
        _set((2, 1), "2025-03-02"),
        "the pieces of row {row} " + OF + " do not start and finish with the row",
    ),
    "the-last-piece-gone": (
        "timeline",
        lambda r: _runs(r).pop() and None,
        "the pieces of row {row} " + OF + " do not start and finish with the row",
    ),
    "not-a-string": (
        "timeline",
        _set((1, 0), 20241205),
        "the pieces of row {row} " + OF + " carry a date that is not yyyy-mm-dd",
    ),
    "another-date-form": (
        "timeline",
        _set((1, 0), "20241205"),
        "the pieces of row {row} " + OF + " carry a date that is not yyyy-mm-dd",
    ),
    "a-time-of-day": (
        "timeline",
        _set((1, 0), "2024-12-05T08:00"),
        "the pieces of row {row} " + OF + " carry a date that is not yyyy-mm-dd",
    ),
    "a-piece-of-three": (
        "timeline",
        lambda r: _runs(r)[1].append("2025-01-10"),
        "the pieces of row {row} " + OF + " carry a date that is not yyyy-mm-dd",
    ),
    "a-milestone": (
        "timeline",
        _to_milestone,
        "the pieces of row {row} " + OF + " stand on a milestone",
    ),
    "another-unique-id": (
        "timeline",
        lambda r: _entry(r).__setitem__(1, "5540"),
        "the split task at row {row} " + OF + " carries another Unique ID than the row",
    ),
    "no-such-row": (
        "timeline",
        lambda r: _entry(r).__setitem__(0, "99"),
        "a split task " + OF + " names no row of its list",
    ),
    "a-row-number": (
        "timeline",
        lambda r: _entry(r).__setitem__(0, int(_entry(r)[0])),
        "the record's list schedule carries a split task that is not one an export writes",
    ),
    "twice": (
        "timeline",
        lambda r: r["lists"]["list"]["pieces"].append(copy.deepcopy(_entry(r))),
        "row {row} " + OF + " is a split task twice",
    ),
    "no-list-of-them": (
        "timeline",
        lambda r: r["lists"]["list"].__setitem__("pieces", {"5541": []}),
        "the record's list schedule holds an empty list where a split task should be",
    ),
    "under-4": (
        "timeline",
        lambda r: r.update(format=r.pop("base")),
        "the record is format 4 but carries where work stopped, which only formats 8 and 9 "
        "carry",  # lead note: 9 too since LODESTAR 2.10; WAS "which only format 8 carries"
    ),
    "under-7": (
        "dressed",
        lambda r: r.__setitem__("format", 7),
        "the record is format 7 but carries where work stopped, which only formats 8 and 9 "
        "carry",  # lead note: 9 too since LODESTAR 2.10; WAS "which only format 8 carries"
    ),
    "8-without-pieces": (
        "timeline",
        lambda r: r["lists"]["list"].pop("pieces") and None,
        "the record is format 8 but carries nothing only format 8 carries",
    ),
    "8-with-an-empty-list": (
        "timeline",
        lambda r: r["lists"]["list"].__setitem__("pieces", []),
        "the record is format 8 but carries nothing only format 8 carries",
    ),
    "one-list-empty": (
        "several",
        lambda r: r["lists"]["list 2"].__setitem__("pieces", []),
        "the record's list 2 schedule holds an empty list where a split task should be",
    ),
    "on-an-excel-list": (
        "compare",
        _unscheduled,
        "the record's prior slot carries where work stopped, but its list was not derived from a "
        "schedule",
    ),
    "under-itself": (
        "timeline",
        lambda r: _parent(2, r["lists"]["list"]["parents"][0][1])(r),
        "row {first} " + OF + " stands under a summary that is no task above it",
    ),
    "under-a-stranger": (
        "timeline",
        _parent(2, "424242"),
        "row {first} " + OF + " stands under a summary that is no task above it",
    ),
    "under-a-task-below": (
        "timeline",
        lambda r: _parent(2, r["lists"]["list"]["rows"][-1][1][1])(r),
        "row {first} " + OF + " stands under a summary that is no task above it",
    ),
    "a-parent-that-is-no-text": (
        "timeline",
        _parent(2, 5538),
        "row {first} " + OF + " stands under a summary that is no task above it",
    ),
    "a-parent-of-another-row": (
        "timeline",
        _parent(1, "5538"),
        "the task under a summary at row {first} " + OF + " carries another Unique ID than the row",
    ),
    "parents-on-an-excel-list": (
        "compare",
        _only("prior", "parents"),
        "the record's prior slot carries its tasks' summaries, but its list was not derived from a "
        "schedule",
    ),
    "unread-on-an-excel-list": (
        "unread-prior",
        _only("prior", "unread"),
        "the record's prior slot carries tasks whose work could not be read, but its list was not "
        "derived from a schedule",
    ),
    "unread-of-nobody": (
        "unread",
        _unread([]),
        f"the record's list schedule holds an empty list where {HELD} should be",
    ),
    "unread-no-list": (
        "unread",
        _unread("210"),
        f"the record's list schedule holds an empty list where {HELD} should be",
    ),
    "unread-a-stranger": (
        "unread",
        _unread(["210", "424242"]),
        f"the record's list schedule names {HELD} that is no row of its list",
    ),
    "unread-a-number": (
        "unread",
        _unread([210]),
        f"the record's list schedule names {HELD} that is no row of its list",
    ),
    "unread-twice": (
        "unread",
        _unread(["210", "210"]),
        f"row {{held}} {OF} is {HELD} twice",
    ),
    "unread-and-split": ("unread", _split_and_unread, f"row {{split}} {OF}{WAS_READ}"),
    "unread-and-shaded": ("unread", _unread(["{shaded}"]), f"row {{shaded}} {OF}{WAS_READ}"),
    "unread-a-milestone": ("unread", _unread(["{diamond}"]), f"row {{diamond}} {OF}{WAS_READ}"),
}


def _of_hard() -> dict[str, tuple[str, str]]:
    """Some tasks of "unread", ``{what: (row, Unique ID)}``."""
    doc = _made("unread")[0].onepager
    assert doc is not None
    rows = {it.uid: str(it.row) for it in doc.items}
    shaded = next(it for it in doc.items if it.done_part and not it.pieces)
    diamond = next(it for it in doc.items if it.shape == "milestone")
    return {
        "held": (rows["210"], "210"),
        "split": (rows["187"], "187"),
        "shaded": (str(shaded.row), shaded.uid),
        "diamond": (str(diamond.row), diamond.uid),
    }


@pytest.mark.parametrize("name", list(BENT))
def test_a_record_no_export_writes_is_refused_by_name(name: str) -> None:
    """Both at the record's own door (a PowerPoint's or a PDF's bytes) and by the restore that is
    handed one without passing it — a deck's Title comes that way — with the session untouched."""
    session, change, said = BENT[name]
    rec = _bent(change, session)
    hard_rows = _of_hard()
    for item in rec["lists"].values():
        if isinstance(item.get("unread"), list):
            item["unread"] = [
                uid.format(**{k: v[1] for k, v in hard_rows.items()}) if "{" in str(uid) else uid
                for uid in item["unread"]
            ]
    good = _record(_made("timeline")[0], "timeline")["lists"]["list"]
    row = next(e[0] for e in good["pieces"] if e[1] == "5541")
    said = said.format(
        row=row, first=good["parents"][0][0], **{k: v[0] for k, v in hard_rows.items()}
    )
    into = hand.example()
    before = capture(into)
    with pytest.raises(sp.PayloadError) as refused:
        sp.restore_payload(
            into,
            {"lodestar": rec},
            schedule_sentences=ls.schedule_sentences,
            merge_parts=ls.assemble,
        )
    assert str(refused.value) == said
    assert capture(into) == before
    raw = sp.payload_bytes({"lodestar": rec})
    back, got = _restore(_deck_with(raw), "pptx", into)
    assert got.label is None and got.toast == f"Nothing restored from export.pptx: {said}."
    assert capture(back) == before


def _deck_with(raw: bytes) -> bytes:
    """The Timeline's PowerPoint with another record in it."""
    out, hits = io.BytesIO(), 0
    with (
        zipfile.ZipFile(io.BytesIO(_made("timeline")[1]["pptx"])) as src,
        zipfile.ZipFile(out, "w") as dst,
    ):
        for info in src.infolist():
            blob = src.read(info.filename)
            if re.fullmatch(r"customXml/item\d+\.xml", info.filename) and b'"lodestar"' in blob:
                at, end = blob.index(b"{"), blob.rindex(b"}") + 1
                text = raw.decode("utf-8")
                for char, name in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;")):
                    text = text.replace(char, name)
                blob, hits = blob[:at] + text.encode("utf-8") + blob[end:], hits + 1
            dst.writestr(info, blob)
    assert hits == 1
    return out.getvalue()


def test_the_control_a_whole_record_put_into_the_deck_restores() -> None:
    rec = _record(_made("compare")[0], "compare")
    back, got = _restore(_deck_with(sp.payload_bytes({"lodestar": rec})), "pptx")
    assert got.label and back.onepager_prior is not None and back.onepager is None


# ── the cap ───────────────────────────────────────────────────────────────────────────────────


def _splintered(pieces: int) -> LodestarState:
    """The twin's slide with one bar worked in as many pieces, a day each, as makes the record hold
    ``pieces`` of them."""
    st = timeline("twin")
    doc = st.onepager
    assert doc is not None
    others = sum(len(it.pieces) for it in doc.items if it.uid != "6997")
    start = dt.date(1990, 1, 1)
    days = [start + dt.timedelta(days=2 * n) for n in range(pieces - others)]
    items = tuple(
        replace(it, start=days[0], finish=days[-1], pieces=tuple((d, d) for d in days))
        if it.uid == "6997"
        else it
        for it in doc.items
    )
    rows = tuple(
        (n, (*c[:3], days[0].isoformat(), days[-1].isoformat(), c[5])) if c[1] == "6997" else (n, c)
        for n, c in doc.rows
    )
    st.onepager = replace(doc, items=items, rows=rows)
    return st


def test_a_record_holds_at_most_five_thousand_pieces_at_both_ends() -> None:
    """5,000 leave and come back, through the sheet of the workbook too; one more is refused at
    export, by every export, and by the reader of a record that has them anyway. (Real schedules:
    242 in the largest file measured.)"""
    assert sp.MAX_PIECES == 5_000
    st = _splintered(5_000)
    files = _exports(st, "timeline")
    for kind in WHOLE:
        back, got = _restore(files[kind], kind)
        assert got.label and _told(back.onepager) == _told(st.onepager), kind
    over = _splintered(5_001)
    refusal = (
        "the slide's split tasks were worked in 5,001 pieces, more than the 5,000 a record may "
        "carry — draw fewer tasks to export it"
    )
    today = hand.TODAY
    assert oa.onepager_pptx(over, today, CUI, GEN) == refusal
    assert oa.onepager_pdf(over, today, CUI, GEN) == refusal
    assert oa.onepager_workbook(over, today, today, GEN) == refusal
    raw = sp.payload_bytes(sp.build_payload(over, "timeline", program=GEN))
    with pytest.raises(sp.PayloadError, match=r"^the record carries more than 5,000 pieces of w"):
        sp.parse_payload(raw)


def test_the_cap_is_the_records_not_a_lists() -> None:
    """2,600 pieces in each of two schedules, which no one list's count forbids: refused by the
    reader and at export. MUTANT: the most pieces of any ONE list held to the cap."""
    rec = copy.deepcopy(_record(_made("several")[0], "timeline"))
    days = [(dt.date(1990, 1, 1) + dt.timedelta(days=2 * n)).isoformat() for n in range(2_600)]
    for item in rec["lists"].values():
        item["pieces"][0][2] = [[day, day] for day in days]
    with pytest.raises(sp.PayloadError, match=r"^the record carries more than 5,000 pieces of w"):
        sp.check_format(rec)
    assert sp.export_refusal({"lodestar": rec}).startswith("the slide's split tasks were worked in")


# ── the workbook's sheets ─────────────────────────────────────────────────────────────────────

PIECES_SHEET, PARENTS_SHEET = "Work pieces (restore)", "Summaries (restore)"
UNREAD_SHEET = "Work not read (restore)"


def _sheets(name: str) -> dict[str, list[tuple[int, list[str]]]]:
    return read_xlsx_numbered(_made(name)[1]["xlsx"], max_columns=13)


def test_the_workbook_says_where_work_stopped_one_line_a_piece() -> None:
    """Read by eye: the list, the row, the Unique ID, which piece of how many, its two dates — and
    a count beside the list's other settings. A slide with neither key has neither sheet."""
    sheets = _sheets("timeline")
    head, *lines = [cells for _n, cells in sheets[PIECES_SHEET]]
    assert head == ["List", "Row", "Unique ID", "Piece", "Piece start", "Piece finish"]
    mine = [line for line in lines if line[2] == "6997"]
    row = mine[0][1]
    assert mine == [
        ["list", row, "6997", "1 of 2", "2024-11-01", "2024-11-01"],
        ["list", row, "6997", "2 of 2", "2025-01-06", "2025-03-14"],
    ]
    settings = dict(cells[:2] for _n, cells in sheets["LODESTAR"] if len(cells) >= 2)
    assert settings["list split tasks"] == "4" and settings["list tasks under a summary"] == "6"
    assert sheets[PARENTS_SHEET][0][1] == ["List", "Row", "Unique ID", "Under Unique ID"]
    assert len(sheets[PARENTS_SHEET]) == 7
    plain = _exports(hand.example(), "timeline")["xlsx"]
    names = read_xlsx_numbered(plain, max_columns=13)
    assert not {PIECES_SHEET, PARENTS_SHEET, UNREAD_SHEET} & set(names)
    assert UNREAD_SHEET not in sheets
    sheets = _sheets("unread-prior")
    assert [cells for _n, cells in sheets[UNREAD_SHEET]] == [
        ["List", "Unique ID"],
        ["prior", "210"],
    ]
    settings = dict(cells[:2] for _n, cells in sheets["LODESTAR"] if len(cells) >= 2)
    assert settings["prior tasks whose work could not be read"] == "1"
    assert "current tasks whose work could not be read" not in settings


Lines = list[tuple[int, list[str]]]


def _drop_uid(uid: str) -> Callable[[Lines], Lines]:
    return lambda lines: [(n, c) for n, c in lines if c[2] != uid]


def _relist(lines: Lines) -> Lines:
    return [(n, ["lst", *c[1:]] if n > 1 and c[2] == "6997" else c) for n, c in lines]


COUNTED = (
    "the workbook's “{sheet}” sheet does not hold the {what} its settings count for the record's "
    "{slot} schedule"
)
UNNUMBERED = (
    "the pieces in the workbook's “Work pieces (restore)” sheet are not numbered as Marco "
    "writes them — a line was deleted, added or moved"
)
SPLIT = {"sheet": PIECES_SHEET, "what": "split tasks", "slot": "list"}
UNREAD_COUNT = {"sheet": UNREAD_SHEET, "what": "tasks whose work could not be read", "slot": "list"}
#: name -> (session, sheet, what is done to its lines, the refusal)
BENT_SHEETS: dict[str, tuple[str, str, Callable[[Lines], Lines], str]] = {
    "one-tasks-lines-deleted": (
        "timeline",
        PIECES_SHEET,
        _drop_uid("6997"),
        COUNTED.format(**SPLIT),
    ),
    "the-middle-piece-deleted": (
        "timeline",
        PIECES_SHEET,
        lambda ls_: [(n, c) for n, c in ls_ if not (c[2] == "5541" and c[3] == "2 of 3")],
        UNNUMBERED,
    ),
    "a-one-day-piece-doubled": (
        "timeline",
        PIECES_SHEET,
        lambda ls_: [e for n, c in ls_ for e in [(n, c)] * (1 + (c[2:4] == ["6997", "1 of 2"]))],
        UNNUMBERED,
    ),
    "a-list-name-mistyped": (
        "timeline",
        PIECES_SHEET,
        _relist,
        "a line of the workbook's “Work pieces (restore)” sheet names no list of it",
    ),
    "a-list-the-record-has-not": (
        "timeline",
        PIECES_SHEET,
        lambda ls_: [(n, ["prior", *c[1:]] if n > 1 else c) for n, c in ls_],
        "the record is format 8 but carries nothing only format 8 carries",
    ),
    "one-schedules-lines-deleted": (
        "several",
        PIECES_SHEET,
        lambda ls_: [(n, c) for n, c in ls_ if c[0] != "list 2"],
        COUNTED.format(**{**SPLIT, "slot": "list 2"}),
    ),
    "the-sheet-emptied": (
        "timeline",
        PIECES_SHEET,
        lambda ls_: ls_[:1],
        "the record is format 8 but carries nothing only format 8 carries",
    ),
    "the-count-deleted": (
        "timeline",
        "LODESTAR",
        lambda ls_: [(n, c) for n, c in ls_ if c[0] != "list split tasks"],
        COUNTED.format(**SPLIT),
    ),
    "the-count-changed": (
        "timeline",
        "LODESTAR",
        lambda ls_: [(n, [c[0], "3"] if c[0] == "list split tasks" else c) for n, c in ls_],
        COUNTED.format(**SPLIT),
    ),
    "a-summarys-line-deleted": (
        "timeline",
        PARENTS_SHEET,
        lambda ls_: ls_[:-1],
        COUNTED.format(sheet=PARENTS_SHEET, what="tasks under a summary", slot="list"),
    ),
    "a-summarys-list-mistyped": (
        "timeline",
        PARENTS_SHEET,
        lambda ls_: [*ls_[:-1], (ls_[-1][0], ["lst", *ls_[-1][1][1:]])],
        "a line of the workbook's “Summaries (restore)” sheet names no list of it",
    ),
    "an-unread-tasks-line-deleted": (
        "unread",
        UNREAD_SHEET,
        lambda ls_: ls_[:1],
        COUNTED.format(**UNREAD_COUNT),
    ),
    "an-unread-tasks-line-doubled": (
        "unread",
        UNREAD_SHEET,
        lambda ls_: [*ls_, ls_[-1]],
        COUNTED.format(**UNREAD_COUNT),
    ),
    "an-unread-tasks-list-mistyped": (
        "unread",
        UNREAD_SHEET,
        lambda ls_: [ls_[0], (2, ["lst", "210"])],
        "a line of the workbook's “Work not read (restore)” sheet names no list of it",
    ),
}


@pytest.mark.parametrize("name", list(BENT_SHEETS))
def test_a_workbook_whose_stops_were_edited_is_refused_by_name(
    name: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A line of the sheet deleted, doubled or misnamed is a stop lost in silence: a solid bar, and
    re-exported a file 2.8.1 reads. Refused, the session untouched — and the list slot still knows
    the workbook for an export. Red with ``check_sheets`` not asked: seven of these restore."""
    session, sheet, change, said = BENT_SHEETS[name]
    data = _made(session)[1]["xlsx"]
    real = oa.read_xlsx_numbered

    def bent(data_: bytes, **kw: Any) -> Any:
        sheets = real(data_, **kw)
        if kw.get("max_columns") == oa.RESTORE_COLUMNS:
            sheets[sheet] = change(sheets[sheet])
        return sheets

    monkeypatch.setattr(oa, "read_xlsx_numbered", bent)
    into = hand.example()
    before = capture(into)
    back, got = _restore(data, "xlsx", into)
    assert got.label is None and got.toast == f"Nothing restored from export.xlsx: {said}."
    assert capture(back) == before
    listed = oa.read_list(data, "export.xlsx", max_bytes=20 << 20)
    assert isinstance(listed, str) and listed.startswith("That workbook is a Marco export")


def test_the_sheet_sorted_by_another_column_is_refused() -> None:
    """The analyst sorts the sheet by its start date: the lines are all there, in another order."""
    sheets = _sheets("compare")
    rec = sp.payload_from_sheets(sheets)["lodestar"]
    sp.check_sheets(sheets, rec)  # the control: as it was written
    head, *lines = sheets[PIECES_SHEET]
    sheets[PIECES_SHEET] = [
        head,
        *((n, c) for n, (_m, c) in enumerate(sorted(lines, key=lambda e: e[1][4]), start=2)),
    ]
    assert sheets[PIECES_SHEET][1:] != lines
    with pytest.raises(sp.PayloadError):
        sp.check_sheets(sheets, sp.payload_from_sheets(sheets)["lodestar"])


# ── LAW 1: the marking, on decks of several slides ────────────────────────────────────────────


@pytest.mark.parametrize("unclassified", [False, True], ids=["cui", "unclassified"])
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_deck_of_several_slides_with_split_tasks_is_marked_on_every_one(
    page: str, unclassified: bool
) -> None:
    """Both markings, the PowerPoint and the PDF, a split task on TWO slides at least."""
    want, other = (UNC, CUI) if unclassified else (CUI, UNC)
    if page == "timeline":
        st = timeline("ltf2", include=HANDOFF)
        deck = onepager_deck(st, hand.TODAY)
        docs = [st.onepager]
    else:
        st = pair("twin", "ltf2", include=HANDOFF)
        deck = onepager_compare_deck(st, hand.TODAY)
        docs = [st.onepager_prior, st.onepager_current]
    split = {it.uid for d in docs if d is not None for it in d.items if it.pieces}
    assert deck is not None and len(deck.pages) >= 2
    assert sum(any(p.uid in split for p in slide.items) for slide in deck.pages) >= 2
    st.unclassified = unclassified
    assert _record(st, page)["format"] == 8
    files = _exports(st, page)
    each = {"CUI marking (top)": want, "CUI marking (bottom)": want}
    assert _strips(files["pptx"]) == [each] * len(deck.pages)
    shown = b"\n".join(_pdf_streams(files["pdf"]))
    pages = len(re.findall(rb"/Type\s*/Page\b(?!s)", files["pdf"]))
    assert pages >= len(deck.pages)
    assert shown.count(_pdf_shown(want)) == 2 * pages and _pdf_shown(other) not in shown
    # a file may raise the session's marking and never lower it (R-105): a format 8 too
    for kind in KINDS:
        into = LodestarState(unclassified=not unclassified)
        back, got = _restore(*carried(files, kind), into)
        assert got.label and back.unclassified is False
