"""LODESTAR 2.5, sub-stage B4: the record of a schedule's slide — format 4 (CONTRACT D4, G24, G26).

A slide drawn from a schedule is carried by every export as the slide's record, as an Excel list's
always was (ADR-0544): the rows it draws, each drawn row's values — its percent complete, its
shape, its driving slack AS SHOWN and the selected fields' values — the fields' keys and labels,
the tasks left out by Unique ID and kind, and on Compare the pair's driving-slack state. A restore
rebuilds the documents from it with a POSITIONAL reader — never the sheet parser, whose heuristics
misread a schedule's rows (G29) — and the documents' sentences with lodestar_schedule's ONE
function.

The oracle is never this module's own writer: the live documents are lodestar_schedule's (stage B2),
built from a schedule written here in memory, and a restore must give them back field for field (but
the schedule a live document holds and its digest); the sheet parser's own reading of the twins is
what the positional reader must NOT give.

Each test was seen red first — on the tree before this sub-stage (`build/B4/before/src`), or under
the mutant its docstring names; the commands and summary lines are in the stage's notes.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import OnePagerDoc
from schedule_forensics.reports.onepager_compare import compare_onepager_docs
from schedule_forensics.reports.onepager_links import Link
from schedule_forensics.reports.onepager_risks import RiskDoc
from schedule_forensics.reports.pdf_read import read_pdf_payload
from schedule_forensics.reports.pptx_read import read_pptx
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

CAP = 64 * 1024 * 1024
TODAY = dt.date(2026, 3, 2)
GEN = "LODESTAR 2.5.0"
#: The template's six headings, typed here — never split from the constant the code reads.
HEADINGS = ["Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"]

# --- a schedule, written in memory (2026-03-02 is a Monday; 08-12 and 13-17 on weekdays) -------

NS = 'xmlns="http://schemas.microsoft.com/project"'
TEXT1, TEXT2, FLAG1 = 188743731, 188743734, 188743752
LANE, PHASE, FLAG = f"ext:{TEXT1}", f"ext:{TEXT2}", f"ext:{FLAG1}"
SIX = ("std:Duration", "std:% Complete", PHASE, "std:WBS", "std:Priority", "std:Outline Level")
MAP6 = sr.FieldMapping(lane=LANE, include=FLAG, extras=SIX)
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
        (FLAG1, "Flag1", "One Pager"),
    )
)
_DUR = "<Duration>PT8H0M0S</Duration><DurationFormat>7</DurationFormat>"


def _at(day: int, hour: int = 8, month: str = "2026-03") -> str:
    return f"{month}-{day:02d}T{hour:02d}:00:00"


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
) -> str:
    """One task, named ``Activity <uid>`` unless ``name`` says otherwise (``""``: no name)."""
    parts = [f"<UID>{uid}</UID>"]
    if name != "":
        parts.append(f"<Name>{f'Activity {uid}' if name is None else name}</Name>")
    if start:
        parts.append(f"<Start>{start}</Start>")
    if finish:
        parts.append(f"<Finish>{finish}</Finish>")
    parts.append(
        f"<WBS>1.{uid}</WBS><OutlineLevel>2</OutlineLevel><Priority>{500 + uid}</Priority>"
    )
    if lane:
        parts.append(_ext(TEXT1, lane))
    if phase:
        parts.append(_ext(TEXT2, phase))
    if flagged:
        parts.append(_ext(FLAG1, "1"))
    return f"<Task>{''.join(parts)}{''.join(kids)}</Task>"


def _mspdi(tasks: str) -> bytes:
    return (
        f'<?xml version="1.0" encoding="UTF-8"?><Project {NS}><Title>SENTINEL TITLE</Title>'
        f"<StartDate>{_at(2)}</StartDate><CalendarUID>1</CalendarUID><ExtendedAttributes>{_DEFS}"
        f"</ExtendedAttributes><Calendars>{_CALENDAR}</Calendars><Tasks>{tasks}</Tasks></Project>"
    ).encode()


def _plan(slip: int = 0, *, undated: bool = True) -> bytes:
    """0 the project summary (flagged: left out as the project); 1 Design (100 %), 2 Build (50 %,
    ``slip`` days later in the CURRENT file), 3 Review (a marked milestone, 0 %, on a calendar the
    file does not define: a slack note), 4 Ship (the pair's target), 5 an unflagged summary linked
    into 4 from 6 (a slack note), 7 driven by 2 but with no swimlane, 8 inactive, 9 undated, 10
    nameless, 11 finishing before it starts, 12 unflagged and linked into 4. An undated task beside
    logic on a summary makes driving slack "unsolved" for EVERY target, so a pair has none."""
    return _mspdi(
        _task(0, _at(2), _at(13, 17), "<Summary>1</Summary>", name="SENTINEL TITLE")
        + _task(
            1,
            _at(2),
            _at(2, 17),
            _DUR,
            "<PercentComplete>100</PercentComplete>",
            name="Design",
            phase="P1",
        )
        + _task(
            2,
            _at(3),
            _at(4 + slip, 17),
            _link(1),
            _DUR,
            "<PercentComplete>50</PercentComplete>",
            name="Build",
            phase="P1",
        )
        + _task(
            3,
            _at(5 + slip, 17),
            _at(5 + slip, 17),
            _link(2),
            "<Milestone>1</Milestone><CalendarUID>99</CalendarUID>",
            "<PercentComplete>0</PercentComplete>",
            name="Review",
            lane="Lane B",
            phase="P2",
        )
        + _task(4, _at(10), _at(10, 17), _link(3), _link(5), _link(12), name="Ship", lane="Lane B")
        + _task(
            5, _at(2), _at(3, 17), "<Summary>1</Summary>", _link(6), name="Summary S", flagged=False
        )
        + _task(6, _at(2), _at(2, 17), name="Feeder", flagged=False)
        + _task(7, _at(5), _at(5, 17), _link(2), name="No lane", lane="")
        + _task(8, _at(2), _at(2, 17), "<Active>0</Active>", name="Dropped")
        + (_task(9, name="Undated") if undated else "")
        + _task(10, _at(2), _at(2, 17), name="")
        + _task(11, _at(4), _at(3, 17), name="Backwards")
        + _task(12, _at(3), _at(3, 17), name="Unflagged feeder", flagged=False)
    )


def _doc(data: bytes, mapping: sr.FieldMapping = MAP6, source: str = "plan.xml") -> OnePagerDoc:
    return ls.document(sr.read_mspdi(data, source), mapping, source=source, digest=ls.digest(data))


def _named(names: list[str], *, month: str = "2027-01") -> bytes:
    """A schedule whose flagged tasks carry ``names`` (one a day from the 4th of ``month``)."""
    return _mspdi(
        "".join(
            _task(10 + n, _at(4 + n, month=month), _at(4 + n, 17, month=month), name=name)
            for n, name in enumerate(names)
        )
    )


# --- the session double and the doors ------------------------------------------------------------


@dataclass
class Session:
    """A session double carrying the One-Pager attributes (what LODESTAR's state carries)."""

    onepager: OnePagerDoc | None = None
    onepager_title: str = ""
    onepager_msg: str | None = None
    onepager_is_error: bool = False
    onepager_today: dt.date | None = None
    onepager_window: tuple[dt.date, dt.date] | None = None
    onepager_prior: OnePagerDoc | None = None
    onepager_current: OnePagerDoc | None = None
    onepager_compare_title: str = ""
    onepager_compare_msg: str | None = None
    onepager_compare_is_error: bool = False
    onepager_compare_window: tuple[dt.date, dt.date] | None = None
    onepager_links: tuple[Link, ...] = ()
    onepager_compare_links: tuple[Link, ...] = ()
    onepager_links_msg: str | None = None
    onepager_links_is_error: bool = False
    onepager_compare_links_msg: str | None = None
    onepager_compare_links_is_error: bool = False
    onepager_cache: dict[str, Any] = field(default_factory=dict)
    onepager_risks: RiskDoc | None = None
    unclassified: bool = False


def _link_of(doc: OnePagerDoc, a: int, b: int) -> Link:
    idents, labels = sp.list_idents(doc), sp.list_labels(doc)
    p, s = doc.items[a].key, doc.items[b].key
    return Link(p, s, "FS", labels[p], labels[s], idents[p], idents[s])


def _timeline(doc: OnePagerDoc | None = None) -> Session:
    doc = _doc(_plan()) if doc is None else doc
    st = Session(onepager=doc, onepager_title="Plan — Q1", onepager_today=TODAY)
    if len(doc.items) > 1:
        st.onepager_links = (_link_of(doc, 0, 1),)
    return st


def _pair(
    target: int | None = 4,
    *,
    show: bool = True,
    change: bool = False,
    mapping: sr.FieldMapping = MAP6,
) -> Session:
    """PRIOR and CURRENT drawn from the two files, the pair's state set as the actions set it."""
    prior = ls.adopt(_doc(_plan(0, undated=False), mapping, "prior.xml"), None)
    current = ls.adopt(_doc(_plan(1, undated=False), mapping, "current.xml"), prior)
    pair = ls.retarget(prior, current, target)
    p, c = ls.switch(*pair, show=show, change=change)
    assert p is not None and c is not None
    st = Session(onepager_prior=p, onepager_current=c, onepager_compare_title="Pair")
    st.onepager_compare_links = (_link_of(c, 0, 1),)
    return st


def _export(st: Session, page: str, kind: str) -> bytes:
    """``page``'s export of ``kind`` — the very bytes the program's download hands back."""
    compare = page == "compare"
    if kind == "xlsx":
        make = actions.compare_workbook if compare else actions.onepager_workbook
        ts = make(st, TODAY, TODAY, GEN)
        assert not isinstance(ts, str), ts
        return render_xlsx(ts)
    table: dict[tuple[bool, str], Callable[..., Any]] = {
        (False, "pptx"): actions.onepager_pptx,
        (False, "pdf"): actions.onepager_pdf,
        (True, "pptx"): actions.compare_pptx,
        (True, "pdf"): actions.compare_pdf,
    }
    got = table[(compare, kind)](st, TODAY, "CUI", GEN, TODAY)
    assert not isinstance(got, str), got
    return bytes(got.content)


def _restore(
    data: bytes, kind: str, back: Session | None = None, **kw: Any
) -> tuple[Session, sp.Restored | str]:
    back = Session() if back is None else back
    kw.setdefault("schedule_sentences", ls.schedule_sentences)
    got = actions.restore_export(back, "timeline", f"x.{kind}", data, max_bytes=CAP, **kw)
    return back, got


def _record_of(data: bytes, kind: str) -> Any:
    """The record an export carries, as the door reads it: the JSON part / attachment, or the
    sheets from the settings sheet on (an Excel export's record)."""
    if kind == "pptx":
        return read_pptx(data).payload
    if kind == "pdf":
        return read_pdf_payload(data)
    sheets = read_xlsx_numbered(data, max_columns=actions.RESTORE_COLUMNS)
    names = list(sheets)
    return {name: sheets[name] for name in names[names.index(sp.SETTINGS_SHEET) :]}


def _as_restored(doc: OnePagerDoc | None) -> OnePagerDoc | None:
    """A live document as a restore must give it back: the schedule it held (``None``) and its
    digest (``""``) are the two fields a record does not carry (G24)."""
    return None if doc is None else dataclasses.replace(doc, schedule=None, schedule_digest="")


def _json(st: Session, page: str) -> dict[str, Any]:
    return sp.build_payload(st, page, program=GEN, today=st.onepager_today)


def _json_restore(rec: dict[str, Any], back: Session | None = None) -> tuple[Session, Any]:
    """The JSON door, through the PDF carrier's own reader and the restore."""
    back = Session() if back is None else back
    try:
        payload = sp.parse_payload(sp.payload_bytes(rec))
        return back, sp.restore_payload(back, payload, schedule_sentences=ls.schedule_sentences)
    except sp.PayloadError as exc:
        return back, str(exc)


def _sheets(st: Session, page: str) -> dict[str, list[list[str]]]:
    """The Excel export's sheets as read back (13 columns: the restore's width)."""
    data = _export(st, page, "xlsx")
    return {
        k: [list(c) for _n, c in v] for k, v in read_xlsx_numbered(data, max_columns=13).items()
    }


def _workbook(
    st: Session, page: str, edit: Callable[[str, tuple[object, ...]], tuple[object, ...]]
) -> bytes:
    """``st``'s Excel export with each row of the record's sheets passed through ``edit(sheet,
    row)`` — an edit an operator could make with Excel."""
    make = actions.compare_workbook if page == "compare" else actions.onepager_workbook
    ts = make(st, TODAY, TODAY, GEN)
    assert not isinstance(ts, str), ts
    tables = [Table(t.title, t.headers, tuple(edit(t.title, r) for r in t.rows)) for t in ts.tables]
    return render_xlsx(TableSet(ts.title, tuple(tables)))


def _setting(label: str, value: object) -> Callable[[str, tuple[object, ...]], tuple[object, ...]]:
    def edit(sheet: str, row: tuple[object, ...]) -> tuple[object, ...]:
        return (label, value) if sheet == sp.SETTINGS_SHEET and row[0] == label else row

    return edit


def _keys(value: Any) -> Iterator[str]:
    if isinstance(value, dict):
        for key, inner in value.items():
            yield key
            yield from _keys(inner)
    elif isinstance(value, list):
        for inner in value:
            yield from _keys(inner)


# === the round trip, through every door ==========================================================


@pytest.mark.parametrize("slide", ["timeline", "compare"])
@pytest.mark.parametrize("door", ["pptx", "pdf", "xlsx"])
def test_export_then_restore_gives_the_live_documents_and_the_same_record_again(
    door: str, slide: str
) -> None:
    """Export → restore gives documents EQUAL to the live ones — items (percent, shape, the six
    extras, the slack as shown), rows, keys, sentences, the fields' keys and labels, the left-out
    tasks, the mapping and the pair's state — but the schedule a live document holds and its
    digest; the comparison built from them is the live one; and the restored slide's export
    carries the very record bytes the first one did.

    Seen red on the tree before B4: a restore of a schedule's export gave the sheet parser's
    reading (no ``derived``, no percent, no shape, no extras, no slack)."""
    st = _timeline() if slide == "timeline" else _pair()
    first = _export(st, slide, door)
    back, got = _restore(first, door)
    assert not isinstance(got, str), got
    assert got.page == slide
    if slide == "timeline":
        assert st.onepager is not None and st.onepager.derived == "schedule"
        assert back.onepager == _as_restored(st.onepager)
        assert back.onepager is not None and back.onepager.schedule is None
        assert back.onepager_links == st.onepager_links and got.counts["not_drawn"] == 0
        assert (back.onepager_title, back.onepager_today) == ("Plan — Q1", TODAY)
    else:
        assert back.onepager_prior == _as_restored(st.onepager_prior)
        assert back.onepager_current == _as_restored(st.onepager_current)
        assert back.onepager_prior is not None and back.onepager_current is not None
        assert st.onepager_prior is not None and st.onepager_current is not None
        assert compare_onepager_docs(back.onepager_prior, back.onepager_current) == (
            compare_onepager_docs(st.onepager_prior, st.onepager_current)
        )
        assert back.onepager_compare_links == st.onepager_compare_links
    again = _export(back, slide, door)
    assert _record_of(again, door) == _record_of(first, door)
    # and the very bytes: the slide, every table (stage B6's slack and extras columns among
    # them) and the record — nothing the slide or its tables show was lost on the way
    assert again == first


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_the_json_record_is_the_same_bytes_again(slide: str) -> None:
    """The record JSON itself, written, read back through the JSON door and written again: the
    same bytes (the carriers embed these bytes)."""
    st = _timeline() if slide == "timeline" else _pair()
    rec = _json(st, slide)
    assert rec[sp.ROOT]["format"] == sp.SCHEDULE_FORMAT == 4
    back, got = _json_restore(rec)
    assert not isinstance(got, str), got
    assert sp.payload_bytes(_json(back, slide)) == sp.payload_bytes(rec)


def test_six_extras_survive_the_excel_door() -> None:
    """Six extra fields — the most a mapping takes (G7) — each row's six values, the six keys and
    labels: back through the Excel door whole. Eleven cells a values row, read thirteen wide.

    Seen red on the tree before B4 (the Excel door carried no field at all)."""
    st = _timeline()
    live = st.onepager
    assert live is not None and len(live.extra_fields) == 6
    assert all(len(it.extras) == 6 for it in live.items)
    back, got = _restore(_export(st, "timeline", "xlsx"), "xlsx")
    assert not isinstance(got, str), got
    assert back.onepager is not None
    assert back.onepager.extra_fields == live.extra_fields
    assert [it.extras for it in back.onepager.items] == [it.extras for it in live.items]
    assert back.onepager.mapping == live.mapping == MAP6


def test_a_values_row_given_another_unique_id_is_refused_by_name() -> None:
    """A values row whose Unique ID is not its list row's — an edit, or a sheet pasted from
    another export — is refused by name, at both doors, and the slide on screen is kept."""
    st = _timeline()

    def edit(sheet: str, row: tuple[object, ...]) -> tuple[object, ...]:
        if sheet == sp.SCHEDULE_SHEETS["list"] and row[0] == "3":
            return (row[0], "1", *row[2:])
        return row

    mine = _timeline()
    before = mine.onepager
    _back, got = _restore(_workbook(st, "timeline", edit), "xlsx", mine)
    assert got == (
        "Nothing restored from x.xlsx: the values of row 3 of the record's list schedule carry "
        "another Unique ID than the row."
    )
    assert mine.onepager is before
    rec = _json(st, "timeline")
    rec[sp.ROOT]["lists"]["list"]["values"][1][1] = "1"
    _back, said = _json_restore(rec)
    assert said == (
        "the values of row 3 of the record's list schedule carry another Unique ID than the row"
    )


# === G29: the positional reader, never the sheet parser ==========================================


#: The rows the sheet parser misreads (map M1 hazard 14; G29), and the one it reads right.
TWINS: dict[str, list[str]] = {
    "date-like": ["January 2027", "March 2027", "May 2027", "Kickoff"],
    "five-digit": ["45000", "45001", "45002", "Kickoff"],
    "placeholders": ["TBD", "N/A", "TBD"],
    "pre-2000": ["Pour slab", "Cure"],
    "control": ["Design", "Build", "Test"],
}


def _twin_session(twin: str) -> Session:
    month = "1998-06" if twin == "pre-2000" else "2027-01"
    return _timeline(_doc(_named(TWINS[twin], month=month), sr.FieldMapping(LANE, FLAG)))


def _edge_space_record() -> dict[str, Any]:
    """A hand-built RECORD — no file carries a name with edge white space past the reader (it
    strips), so only a record can: the name and the swimlane kept exactly as written."""
    st = _twin_session("control")
    st.onepager_links = ()
    rec = _json(st, "timeline")
    item = rec[sp.ROOT]["lists"]["list"]
    item["rows"][1][1][2] = "  Pour slab  "
    item["rows"][2][1][0] = " Lane A"
    return rec


@pytest.mark.parametrize(
    "twin", ["date-like", "five-digit", "placeholders", "pre-2000", "edge space", "control"]
)
def test_a_format_4_list_never_passes_through_the_sheet_parser(twin: str) -> None:
    """Names the sheet parser misreads — date-like or five-digit codes on MOST rows, a placeholder
    on EVERY row — a name and a swimlane with edge white space, and dates before 2000, all come back
    exactly as the live document holds them: no header, layout, Unique-ID-majority, placeholder or
    date-name test, no trimming, no date swap (G29).

    Seen red: on the tree before B4 (every twin, the sheet parser read them), and under the mutant
    "route the rows through ``list_from_record``"
    (:func:`test_mutation_through_the_sheet_parser_each_twin_goes_red_by_name`)."""
    if twin == "edge space":
        rec = _edge_space_record()
        back, got = _json_restore(rec)
        assert not isinstance(got, str), got
        assert back.onepager is not None
        assert back.onepager.items[0].name == "  Pour slab  "
        assert back.onepager.items[1].lane == " Lane A"
        assert back.onepager.rows[1][1][2] == "  Pour slab  "
        assert sp.payload_bytes(_json(back, "timeline")) == sp.payload_bytes(rec)
        return
    st = _twin_session(twin)
    assert st.onepager is not None and [it.name for it in st.onepager.items] == TWINS[twin]
    for door in ("pdf", "xlsx"):
        back, got = _restore(_export(st, "timeline", door), door)
        assert not isinstance(got, str), (door, got)
        assert back.onepager == _as_restored(st.onepager), door


def _through_the_sheet_parser(rows: Any, slot: str) -> Any:
    """The MUTANT: a schedule's items read as a dropped list's (``list_from_record``) — the rows
    themselves kept and padded as the positional reader keeps them, so only the READING differs."""
    doc = sp.list_from_record({"source": "s", "sheet": "Schedule", "layout": None, "rows": rows})
    padded = tuple((int(n), tuple([*cells, "", "", "", "", "", ""][:6])) for n, cells in rows)
    return padded, doc.items


def test_mutation_through_the_sheet_parser_each_twin_goes_red_by_name(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the positional reader replaced by the sheet parser. Every twin goes red by name
    — but the pre-2000 one, whose ISO dates the parser reads right: its mutant is the next test's
    — and the control stays green (the mutant is not merely broken)."""
    monkeypatch.setattr(sp, "_positional", _through_the_sheet_parser)
    for twin in ("date-like", "five-digit", "placeholders", "edge space"):
        with pytest.raises(AssertionError):
            test_a_format_4_list_never_passes_through_the_sheet_parser(twin)
    test_a_format_4_list_never_passes_through_the_sheet_parser("pre-2000")
    test_a_format_4_list_never_passes_through_the_sheet_parser("control")


def test_mutation_a_writer_of_m_d_yy_reddens_the_pre_2000_twin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the record's dates written m/d/yy (law2's writer). The pre-2000 twin goes red
    by name — the positional reader refuses a date that is not ``yyyy-mm-dd``, where the sheet
    parser would read ``6/4/98`` a century late; so do the other twins, whose rows carry the same
    dates' form (no twin is spared: the reader never guesses a two-digit year)."""
    real = sp._list_record

    def mdy(doc: OnePagerDoc) -> dict[str, Any]:
        out = real(doc)
        for _n, cells in out["rows"][1:]:
            for at in (3, 4):
                d = dt.date.fromisoformat(cells[at])
                cells[at] = f"{d.month}/{d.day}/{d.year % 100:02d}"
        return out

    monkeypatch.setattr(sp, "_list_record", mdy)
    for twin in ("pre-2000", "control"):
        with pytest.raises(AssertionError, match="not yyyy-mm-dd"):
            test_a_format_4_list_never_passes_through_the_sheet_parser(twin)


def test_a_row_is_padded_to_its_width_and_a_longer_one_refused() -> None:
    """The Excel carrier drops a trailing blank: a schedule's row — column F blank — comes back
    FIVE cells wide from the sheets (map M1 hazard 2), and the reader pads it to six, so the
    restored rows are the live ones (G44). A list row of seven cells, or a values row of twelve, is
    refused by name, at both doors.

    Seen red on the tree before B4 (the five-cell rows went to the sheet parser)."""
    st = _timeline()
    data = _export(st, "timeline", "xlsx")
    sheets = read_xlsx_numbered(data, max_columns=actions.RESTORE_COLUMNS)
    rows = sp.payload_from_sheets(sheets)[sp.ROOT]["lists"]["list"]["rows"]
    assert [len(cells) for _n, cells in rows] == [6, 5, 5, 5, 5]
    back, got = _restore(data, "xlsx")
    assert not isinstance(got, str), got
    assert st.onepager is not None and back.onepager is not None
    assert back.onepager.rows == st.onepager.rows
    assert all(len(cells) == 6 for _n, cells in back.onepager.rows)

    rec = _json(st, "timeline")
    rec[sp.ROOT]["lists"]["list"]["rows"][2][1].append("")
    assert _json_restore(rec)[1] == "row 3 of the record's list schedule is wider than six cells"
    rec = _json(st, "timeline")
    rec[sp.ROOT]["lists"]["list"]["values"][0].append("")
    assert _json_restore(rec)[1] == (
        "a values row of the record's list schedule is wider than eleven cells"
    )

    def wider(sheet: str, row: tuple[object, ...]) -> tuple[object, ...]:
        if sheet == sp.LIST_SHEETS["list"]:
            return (*row, "x")
        return row

    _back, said = _restore(_workbook(st, "timeline", wider), "xlsx")
    assert said == (
        "Nothing restored from x.xlsx: row 2 of the record's list schedule is wider than six cells."
    )


# === the pair's driving-slack state (G23, G38, G39, G49) =========================================


def test_the_slack_data_leaves_with_the_switch_off() -> None:
    """With a target set and "show driving slack" OFF, every export still carries the slack data
    (ruling 8, ruled scope 11; G38): each drawn row's value as shown, the target, its name (drawn:
    G49), each side's day, refusal kind and notes, and both switches — in the JSON and in the Excel
    carrier's settings and values sheets.

    Seen red: on the tree before B4 (no slack in any record), and under the mutant "the slack data
    only while shown" (:func:`test_mutation_the_slack_data_only_while_shown_is_caught`)."""
    st = _pair(4, show=False, change=False)
    rec = _json(st, "compare")
    lists = rec[sp.ROOT]["lists"]
    assert lists["prior"]["slack"] == {
        "target": 4,
        "show": False,
        "change": False,
        "name": "Ship",
        "day": 480,
        "refusal": "",
        "notes": [["calendar", 1], ["summary", 1]],
    }
    assert lists["current"]["slack"] == lists["prior"]["slack"]
    assert [row[4] for row in lists["prior"]["values"]] == ["3.00", "3.00", "2.00", "0.00"]
    assert [row[4] for row in lists["current"]["values"]] == ["2.00", "2.00", "1.00", "0.00"]
    sheets = _sheets(st, "compare")
    settings = {r[0]: r[1] for r in sheets[sp.SETTINGS_SHEET] if len(r) > 1}
    for side in ("prior", "current"):
        assert settings[f"{side} slack target"] == "4"
        assert (settings[f"{side} slack show"], settings[f"{side} slack change"]) == ("off", "off")
        assert settings[f"{side} slack name"] == "Ship"
        assert settings[f"{side} slack day"] == "480"
        assert settings[f"{side} slack refusal"] == ""
        assert (settings[f"{side} slack note 1"], settings[f"{side} slack note 2"]) == (
            "calendar 1",
            "summary 1",
        )
    values = sheets[sp.SCHEDULE_SHEETS["current"]]
    assert [r[4] for r in values[1:]] == ["2.00", "2.00", "1.00", "0.00"]


def test_mutation_the_slack_data_only_while_shown_is_caught(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: v1's "the slack leaves only while shown" — the writer drops the slack data when
    the switch is off. The test above goes red."""
    real = sp.build_payload

    def only_while_shown(st: Any, page: str, **kw: Any) -> dict[str, Any]:
        out = real(st, page, **kw)
        for item in out[sp.ROOT]["lists"].values():
            state = item.get("slack")
            if state and not state["show"]:
                for key in ("name", "day", "refusal", "notes"):
                    state.pop(key, None)
                for row in item["values"]:
                    row[4] = ""
        return out

    monkeypatch.setattr(sp, "build_payload", only_while_shown)
    monkeypatch.setattr(actions, "build_payload", only_while_shown)
    with pytest.raises(AssertionError):
        test_the_slack_data_leaves_with_the_switch_off()


def test_with_no_target_the_record_carries_the_switches_and_no_value() -> None:
    """No target: no slack value in any record (G39) — every values row's slack cell is empty —
    and still ``slack: {target: null, show, change}``, so both switches survive a restore."""
    st = _pair(None, show=True, change=True)
    rec = _json(st, "compare")
    for side in ("prior", "current"):
        item = rec[sp.ROOT]["lists"][side]
        assert item["slack"] == {"target": None, "show": True, "change": True}
        assert {row[4] for row in item["values"]} == {""}
    for door in ("pdf", "xlsx"):
        back, got = _restore(_export(st, "compare", door), door)
        assert not isinstance(got, str), got
        assert back.onepager_prior is not None and back.onepager_current is not None
        for doc in (back.onepager_prior, back.onepager_current):
            assert doc.slack == op.SlackInfo(None, True, True, "", 0, "", ())
        assert back.onepager_current == _as_restored(st.onepager_current)
    settings = {r[0]: r[1] for r in _sheets(st, "compare")[sp.SETTINGS_SHEET] if len(r) > 1}
    assert (settings["prior slack target"], settings["prior slack show"]) == ("", "on")
    assert "prior slack day" not in settings and "prior slack name" not in settings


def test_the_round_trip_carries_a_slack_note_and_a_left_out_target() -> None:
    """A pair whose path crosses a summary task (and a task on a calendar the file does not
    define) carries its two notes as (kind, count) pairs — the page's sentences are rebuilt from
    them (SK1-02); a target ``select()`` left out (task 7: no swimlane) is carried by its Unique ID
    with NO name on either side (G49), its values with it.

    Seen red on the tree before B4: the restored documents held no driving-slack state."""
    for target, notes, name in (
        (4, (("calendar", 1), ("summary", 1)), "Ship"),
        (7, (), ""),
    ):
        st = _pair(target, show=True, change=True)
        for door in ("pptx", "xlsx"):
            back, got = _restore(_export(st, "compare", door), door)
            assert not isinstance(got, str), got
            for live, doc in (
                (st.onepager_prior, back.onepager_prior),
                (st.onepager_current, back.onepager_current),
            ):
                assert doc == _as_restored(live), (target, door)
                assert doc is not None and doc.slack is not None
                assert (doc.slack.target, doc.slack.notes, doc.slack.target_name) == (
                    target,
                    notes,
                    name,
                )
                assert any(it.slack_days is not None for it in doc.items)


def test_two_copies_of_the_pairs_state_that_differ_are_refused_by_name() -> None:
    """The pair's state is held as identical copies in both documents (G23): a record whose two
    copies differ — in the target or a switch — is refused by name at both doors, never one of
    them picked; the slide on screen is kept."""
    st = _pair(4, show=True, change=False)
    for key, value in (("show", False), ("change", True), ("target", 3)):
        rec = _json(st, "compare")
        rec[sp.ROOT]["lists"]["prior"]["slack"][key] = value
        mine = _pair(None)
        before = mine.onepager_prior
        _back, said = _json_restore(rec, mine)
        assert said == "the record's two copies of the driving-slack state differ", key
        assert mine.onepager_prior is before
    _back, got = _restore(_workbook(st, "compare", _setting("current slack show", "off")), "xlsx")
    assert got == (
        "Nothing restored from x.xlsx: the record's two copies of the driving-slack state differ."
    )


# === the record's edges (G45) ====================================================================


def test_derived_under_format_2_and_format_4_without_it_are_refused_by_name() -> None:
    """G45 (a): a record that says format 4 and holds no schedule's list, and a list that carries
    ``derived`` under format 1 or 2, are each refused by name — never repaired — at both doors."""
    excel = Session(onepager=_twin_excel())
    rec = _json(excel, "timeline")
    assert rec[sp.ROOT]["format"] == 2
    rec[sp.ROOT]["format"] = 4
    with pytest.raises(sp.PayloadError, match=r"^the record is format 4 but none of its lists"):
        sp.parse_payload(sp.payload_bytes(rec))
    rec = _json(_timeline(), "timeline")
    for fmt in (1, 2):
        rec[sp.ROOT]["format"] = fmt
        with pytest.raises(
            sp.PayloadError,
            match=f"^the record is format {fmt} but its list slot holds a list derived from a "
            "schedule",
        ):
            sp.parse_payload(sp.payload_bytes(rec))
    _back, got = _restore(_workbook(_timeline(), "timeline", _setting("format", 2)), "xlsx")
    assert got == (
        "Nothing restored from x.xlsx: the record is format 2 but its list slot holds a list "
        "derived from a schedule, which only format 4 carries."
    )
    _back, got = _restore(_workbook(_timeline(), "timeline", _setting("list derived", "")), "xlsx")
    assert got == (
        "Nothing restored from x.xlsx: the record is format 4 but none of its lists was derived "
        "from a schedule."
    )


def _twin_excel() -> OnePagerDoc:
    rows = (HEADINGS, ("Design", "101", "Draft the plan", "2026-03-02", "2026-03-06", ""))
    doc = actions.read_list(twin_xlsx(rows), "list.xlsx", max_bytes=CAP)
    assert not isinstance(doc, str), doc
    return doc


def test_a_record_over_the_cap_is_refused_at_export() -> None:
    """A format-4 record over ``MAX_PAYLOAD_BYTES`` (8 MB) is refused AT EXPORT, by name — every
    export, the Excel one too — never written to be refused at restore (G24). Here a real one:
    one row's swimlane is nine million characters (a hand-built document; no layout is asked for).

    Seen red on the tree before B4: the record was written."""
    live = _doc(_plan())
    big = dataclasses.replace(
        live,
        items=(dataclasses.replace(live.items[0], lane="L" * 9_000_000), *live.items[1:]),
        rows=(
            live.rows[0],
            (live.rows[1][0], ("L" * 9_000_000, *live.rows[1][1][1:])),
            *live.rows[2:],
        ),
    )
    st = _timeline(big)
    said = actions._record(st, "timeline", GEN)
    assert isinstance(said, str), "the record was written"
    assert said.startswith("the slide's record is ") and "bytes, more than the 8 MB" in said
    ts = actions._with_record(st, "timeline", TableSet("x", ()), None, GEN)
    assert ts == said
    small = actions._record(_timeline(), "timeline", GEN)
    assert not isinstance(small, str)


@pytest.mark.parametrize("slide", ["timeline", "compare"])
def test_each_export_says_the_cap_sentence_and_an_excel_lists_never_does(
    slide: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every export action hands the cap's sentence back as its answer (never a file, never an
    exception) once a schedule's record passes the cap — lowered here so a small slide passes it;
    an Excel list's record, format 1 or 2, is not held to it (its bytes are B0's pins)."""
    st = _timeline() if slide == "timeline" else _pair()
    monkeypatch.setattr(sp, "MAX_PAYLOAD_BYTES", 500)
    compare = slide == "compare"
    for make in (
        actions.compare_pptx if compare else actions.onepager_pptx,
        actions.compare_pdf if compare else actions.onepager_pdf,
    ):
        got = make(st, TODAY, "CUI", GEN, TODAY)
        assert isinstance(got, str) and got.startswith("the slide's record is "), make.__name__
    book = (actions.compare_workbook if compare else actions.onepager_workbook)(
        st, TODAY, TODAY, GEN
    )
    assert isinstance(book, str) and book.startswith("the slide's record is ")
    excel = Session(
        onepager=_twin_excel(), onepager_prior=_twin_excel(), onepager_current=_twin_excel()
    )
    monkeypatch.setattr(sp, "MAX_PAYLOAD_BYTES", 10)
    assert not isinstance(actions.onepager_pdf(excel, TODAY, "CUI", GEN, TODAY), str)
    assert not isinstance(actions.compare_workbook(excel, TODAY, TODAY, GEN), str)


def test_an_operators_text_is_never_a_key_and_tasks_is_never_written() -> None:
    """Every key of a format-4 record is the program's own: an operator's text — a swimlane, a
    name, a field's label or value, the file's name, the slide's title — is only ever a VALUE, even
    when it reads as a key; and the key ``tasks`` (the analysis tool's Save-format signature, which
    the CUI guard sniffs) is never written."""
    tricky = 'tasks": {"x'
    st = _pair(4)
    for doc_attr in ("onepager_prior", "onepager_current"):
        doc = getattr(st, doc_attr)
        items = tuple(
            dataclasses.replace(
                it, lane="tasks", name=tricky, extras=tuple((k, "tasks") for k, _v in it.extras)
            )
            for it in doc.items
        )
        rows = (doc.rows[0], *((n, ("tasks", c[1], tricky, *c[3:])) for n, c in doc.rows[1:]))
        fields = tuple((k, "tasks") for k, _label in doc.extra_fields)
        setattr(
            st,
            doc_attr,
            dataclasses.replace(doc, items=items, rows=rows, extra_fields=fields, source="tasks"),
        )
    st.onepager_compare_title = "tasks"
    rec = _json(st, "compare")
    program = {
        "lodestar", "format", "program", "page", "title", "window", "today", "marking", "lists",
        "links", "risks", "prior", "current", "source", "sheet", "layout", "rows", "derived",
        "lane", "include", "extras", "values", "left_out", "slack", "target", "show", "change",
        "name", "day", "refusal", "notes", "pred", "succ", "kind", "pred_label", "succ_label",
        "pred_ident", "succ_ident",
    }  # fmt: skip
    assert set(_keys(rec)) <= program
    raw = sp.payload_bytes(rec).decode()
    assert '"' + "ta" + 'sks":' not in raw.replace('\\"', "")
    assert raw.count("tasks") >= 10  # the operator's text is all there, as values


def test_a_format_4_workbook_on_a_list_slot_is_an_export_and_its_sheet_is_not_offered_as_a_list():
    """A 2.5 Excel export of a schedule's slide dropped on a LIST slot is an export, never a list
    — and the sentence stops at "Restore a slide": its "List (restore)" sheet is a schedule's rows,
    which the sheet parser misreads (G45 d). An Excel list's export keeps today's whole sentence.

    Seen red on the tree before B4: the whole sentence, the invitation included."""
    for page, st in (("timeline", _timeline()), ("compare", _pair())):
        got = actions.read_list(_export(st, page, "xlsx"), "x.xlsx", max_bytes=CAP)
        assert got == (
            "That workbook is a LODESTAR export, not a list — drop it on “Restore a slide” to "
            "bring its slide back."
        ), page
    mixed = Session(onepager_prior=_twin_excel(), onepager_current=_pair().onepager_current)
    got = actions.read_list(_export(mixed, "compare", "xlsx"), "x.xlsx", max_bytes=CAP)
    assert isinstance(got, str) and got.endswith("to bring its slide back.")
    excel = Session(onepager=_twin_excel())
    got = actions.read_list(_export(excel, "timeline", "xlsx"), "x.xlsx", max_bytes=CAP)
    assert got == (
        "That workbook is a LODESTAR export, not a list — drop it on “Restore a slide” to bring "
        "its slide back, or drop its “List (restore)” sheet as a list of its own."
    )


def test_the_record_settings_carry_the_marker_only_for_a_schedule_slot() -> None:
    """``_record`` builds the settings the PowerPoint's Title shape carries (SK1-03): the format-4
    marker ``derived: {slot: "schedule"}`` names each schedule-derived slot and no other; an Excel
    list's settings carry no such key at all (stage B0's pins hold their bytes)."""
    got = actions._record(_timeline(), "timeline", GEN)
    assert not isinstance(got, str)
    assert got[1]["derived"] == {"list": "schedule"}
    mixed = Session(onepager_prior=_twin_excel(), onepager_current=_pair().onepager_current)
    got = actions._record(mixed, "compare", GEN)
    assert not isinstance(got, str)
    assert got[1]["derived"] == {"current": "schedule"}
    got = actions._record(Session(onepager=_twin_excel()), "timeline", GEN)
    assert not isinstance(got, str)
    assert "derived" not in got[1]
    deck = read_pptx(_export(_timeline(), "timeline", "pptx"))
    assert deck.settings is not None and deck.settings["derived"] == {"list": "schedule"}


# === the format number, whole at both doors (G45 b) ==============================================


def test_a_format_number_that_is_not_whole_is_refused_by_name_at_both_doors() -> None:
    """The format is a WHOLE number. The sheet door reads the cell with ``float()``: "2.9" is
    passed on as it is and refused by today's sentence — where the tree before B4 cut it to 2 and
    RESTORED it; "4.0" is 4. The JSON door refuses 2.9 the same way."""
    excel = Session(onepager=_twin_excel())
    _back, got = _restore(_workbook(excel, "timeline", _setting("format", "2.9")), "xlsx")
    assert got == (
        "Nothing restored from x.xlsx: the record is format 2.9; this program reads formats 1, 2 "
        "and 4."
    )
    rec = _json(excel, "timeline")
    rec[sp.ROOT]["format"] = 2.9
    with pytest.raises(sp.PayloadError, match=r"^the record is format 2\.9; this program reads"):
        sp.parse_payload(sp.payload_bytes(rec))
    back, got = _restore(_workbook(_timeline(), "timeline", _setting("format", "4.0")), "xlsx")
    assert not isinstance(got, str), got
    assert back.onepager is not None and back.onepager.derived == "schedule"


@pytest.mark.parametrize("cell", ["inf", "1e400", "-inf", "nan"])
def test_a_format_cell_of_inf_is_refused_by_name_never_a_500(cell: str) -> None:
    """A format cell that is no finite number names no record format — at the restore, by
    today's sentence, and on a list slot without an error. The tree before B4 raised OverflowError
    for "inf" and "1e400", past both doors into the server's generic 500 (as 2.2.1, 2.2.2 and
    2.4.0 do)."""
    data = _workbook(Session(onepager=_twin_excel()), "timeline", _setting("format", cell))
    _back, got = _restore(data, "xlsx")
    assert got == "Nothing restored from x.xlsx: the settings sheet names no record format."
    on_slot = actions.read_list(data, "x.xlsx", max_bytes=CAP)
    assert on_slot is not None  # a list read, or a sentence — never an exception


def test_a_list_slot_still_recognises_an_export_whose_format_is_not_whole() -> None:
    """``payload_from_sheets`` raises for no finite format, whole or not: a list slot recognises
    an export by it, so a "2.9" workbook is still told it is an export — never read as a list.

    Seen red under the mutant "``payload_from_sheets`` refuses a number that is not whole"
    (:func:`test_mutation_a_sheet_door_that_refuses_a_fraction_reads_the_export_as_a_list`)."""
    data = _workbook(Session(onepager=_twin_excel()), "timeline", _setting("format", "2.9"))
    got = actions.read_list(data, "x.xlsx", max_bytes=CAP)
    assert isinstance(got, str) and got.startswith("That workbook is a LODESTAR export, not a list")


def test_mutation_a_sheet_door_that_refuses_a_fraction_reads_the_export_as_a_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = sp.payload_from_sheets

    def strict(sheets: Any) -> dict[str, Any]:
        out = real(sheets)
        if not isinstance(out[sp.ROOT]["format"], int):
            raise sp.PayloadError("the settings sheet names no record format")
        return out

    monkeypatch.setattr(sp, "payload_from_sheets", strict)
    monkeypatch.setattr(actions, "payload_from_sheets", strict)
    with pytest.raises(AssertionError):
        test_a_list_slot_still_recognises_an_export_whose_format_is_not_whole()


# === the reader refuses what it cannot read, by name =============================================


def _corrupt(path: tuple[Any, ...], value: Any) -> Callable[[dict[str, Any]], None]:
    def edit(rec: dict[str, Any]) -> None:
        here: Any = rec[sp.ROOT]["lists"]
        for step in path[:-1]:
            here = here[step]
        if value is _DROP:
            del here[path[-1]]
        else:
            here[path[-1]] = value

    return edit


_DROP = object()
#: (page, a corruption, the sentence) — each check of the positional reader, by name.
CORRUPT: dict[str, tuple[str, Callable[[dict[str, Any]], None], str]] = {
    "rows out of order": (
        "timeline",
        _corrupt(("list", "rows", 2, 0), 9),
        "the record's list schedule rows are not numbered 1 to 5",
    ),
    "no headings": (
        "timeline",
        _corrupt(("list", "rows", 0, 1, 2), "Name"),
        "the record's list schedule does not start with the six headings",
    ),
    "a Unique ID that is no number": (
        "timeline",
        _corrupt(("list", "rows", 1, 1, 1), "1a"),
        "row 2 of the record's list schedule carries no Unique ID",
    ),
    "a date that is not ISO": (
        "timeline",
        _corrupt(("list", "rows", 1, 1, 3), "3/2/26"),
        "row 2 of the record's list schedule carries a date that is not yyyy-mm-dd",
    ),
    "a date ISO only to Python 3.11": (
        "timeline",
        _corrupt(("list", "rows", 1, 1, 3), "20260302"),
        "row 2 of the record's list schedule carries a date that is not yyyy-mm-dd",
    ),
    "finish before start": (
        "timeline",
        _corrupt(("list", "rows", 2, 1, 4), "2026-03-01"),
        "row 3 of the record's list schedule finishes before it starts",
    ),
    "column F filled": (
        "timeline",
        _corrupt(("list", "rows", 1, 1, 5), "Complete"),
        "row 2 of the record's list schedule carries a value in column F",
    ),
    "a row with no values": (
        "timeline",
        _corrupt(("list", "values", 3), _DROP),
        "row 5 of the record's list schedule has no values row",
    ),
    "a values row for no row": (
        "timeline",
        _corrupt(("list", "values", 0, 0), "9"),
        "a values row of the record's list schedule names no row of its list",
    ),
    "two values rows for a row": (
        "timeline",
        lambda rec: rec[sp.ROOT]["lists"]["list"]["values"].append(
            list(rec[sp.ROOT]["lists"]["list"]["values"][0])
        ),
        "row 2 of the record's list schedule has two values rows",
    ),
    "a percent that is no number": (
        "timeline",
        _corrupt(("list", "values", 0, 2), "half"),
        "the values of row 2 of the record's list schedule carry a percent complete that is not a "
        "number",
    ),
    "an unknown shape": (
        "timeline",
        _corrupt(("list", "values", 0, 3), "diamond"),
        "the values of row 2 of the record's list schedule carry a shape that is neither task nor "
        "milestone",
    ),
    "a slack on a Timeline": (
        "timeline",
        _corrupt(("list", "values", 0, 4), "1.00"),
        "the values of row 2 of the record's list schedule carry a driving slack, but the list "
        "schedule has no target",
    ),
    "a slack of minus zero": (
        "compare",
        _corrupt(("prior", "values", 3, 4), "-0.00"),
        "the values of row 5 of the record's prior schedule carry a driving slack of -0.00, where "
        "zero is 0.00",
    ),
    "a slack of one decimal": (
        "compare",
        _corrupt(("prior", "values", 0, 4), "3.0"),
        "the values of row 2 of the record's prior schedule carry a driving slack that is not a "
        "two-decimal number",
    ),
    "a value with no field": (
        "timeline",
        _corrupt(("list", "extras"), [["std:Duration", "Duration"]]),
        "the values of row 2 of the record's list schedule carry a value with no field",
    ),
    "seven extras": (
        "timeline",
        _corrupt(("list", "extras"), [[f"k{n}", "l"] for n in range(7)]),
        "the record's list schedule names more than six extra fields",
    ),
    "an extra twice": (
        "timeline",
        _corrupt(("list", "extras"), [["std:WBS", "WBS"]] * 6),
        "the record's list schedule names an extra field twice",
    ),
    "an unknown left-out reason": (
        "timeline",
        _corrupt(("list", "left_out", 0), [7, "late"]),
        "the record's list schedule lists a left-out task that is not a Unique ID and a reason",
    ),
    "a drawn task left out": (
        "timeline",
        _corrupt(("list", "left_out", 0), [1, "lane"]),
        "the record's list schedule lists a drawn task as left out",
    ),
    "a Timeline list with a slack state": (
        "timeline",
        _corrupt(("list", "slack"), {"target": None, "show": False, "change": False}),
        "a Timeline list carries no driving-slack state",
    ),
    "a Compare schedule without one": (
        "compare",
        _corrupt(("prior", "slack"), _DROP),
        "the record's prior schedule carries no driving-slack state",
    ),
    "a switch that is no switch": (
        "compare",
        _corrupt(("prior", "slack", "show"), "yes"),
        "the record's prior driving-slack state is not one",
    ),
    "an unknown refusal": (
        "compare",
        _corrupt(("prior", "slack", "refusal"), "busy"),
        "the record's prior driving-slack state is not one",
    ),
    "a slack beside a refusal": (
        "compare",
        lambda rec: [
            _corrupt(("prior", "slack", "refusal"), "cycle")(rec),
            _corrupt(("prior", "slack", "notes"), [])(rec),
        ],
        "the values of row 2 of the record's prior schedule carry a driving slack, but the prior "
        "schedule's target is refused",
    ),
    "notes beside a refusal": (
        "compare",
        _corrupt(("prior", "slack", "refusal"), "cycle"),
        "the record's prior driving-slack state is not one",
    ),
    "an unknown note": (
        "compare",
        _corrupt(("prior", "slack", "notes"), [["weather", 1]]),
        "the record's prior driving-slack state is not one",
    ),
    "a name with no target": (
        "compare",
        _corrupt(("prior", "slack"), {"target": None, "show": True, "change": False, "name": "x"}),
        "the record's prior driving-slack state is not one",
    ),
    "the name of an undrawn target": (
        "compare",
        lambda rec: [_corrupt((side, "slack", "target"), 7)(rec) for side in ("prior", "current")],
        "the record's current driving-slack state names a target the slide does not draw",
    ),
    "an unknown derivation": (
        "timeline",
        _corrupt(("list", "derived"), "plan"),
        "the record's list slot names a derivation this program does not know",
    ),
}


@pytest.mark.parametrize("case", list(CORRUPT))
def test_a_row_it_cannot_read_is_a_corrupt_record_refused_by_name(case: str) -> None:
    """Each check of the positional reader refuses its own corruption BY NAME, never repairs it:
    removing any one of them lets its case restore (seen: each case below passes the reader of
    the tree before B4's checks were written)."""
    page, corrupt, sentence = CORRUPT[case]
    st = _timeline() if page == "timeline" else _pair(4)
    rec = _json(st, page)
    corrupt(rec)
    _back, said = _json_restore(rec)
    assert said == sentence


@pytest.mark.parametrize(
    "label,sentence",
    [
        ("list extra 1 key", "names an extra field that is not a key and a label"),
        ("list left out 2", "lists a left-out task that is not a Unique ID and a reason"),
    ],
)
def test_a_settings_row_missing_from_a_series_is_refused_by_name(label: str, sentence: str) -> None:
    """The settings sheet numbers a slot's rows (G44): a series with a row taken out — an edit in
    Excel — is not 1 to N, and the restore refuses it by name, never shifting the rest up."""

    def blank(sheet: str, row: tuple[object, ...]) -> tuple[object, ...]:
        return ("", "") if sheet == sp.SETTINGS_SHEET and row[0] == label else row

    _back, got = _restore(_workbook(_timeline(), "timeline", blank), "xlsx")
    assert got == f"Nothing restored from x.xlsx: the record's list schedule {sentence}."


def test_a_slack_that_rounds_to_zero_is_written_0_00_never_minus_zero() -> None:
    """G40 at the record: a value that rounds to zero is ``0.00`` wherever it is carried — the
    derivation normalises ``days()``' ``-0.00`` already, and the record's writer again, so a
    document holding ``Decimal("-0.00")`` (built here by hand) still writes ``"0.00"``."""
    st = _pair(4)
    doc = st.onepager_prior
    assert doc is not None
    first = dataclasses.replace(doc.items[0], slack_days=Decimal("-0.00"))
    st.onepager_prior = dataclasses.replace(doc, items=(first, *doc.items[1:]))
    rec = _json(st, "compare")
    assert rec[sp.ROOT]["lists"]["prior"]["values"][0][4] == "0.00"


def test_a_record_of_a_schedule_without_the_sentences_function_is_refused_by_name() -> None:
    """The restore rebuilds a schedule document's sentences with lodestar_schedule's ONE function,
    handed in by the caller (the layering keeps ``onepager_actions`` below it): a caller that hands
    none is told so by name and the session is untouched — never a document with no sentences."""
    st = _timeline()
    mine = _timeline()
    before = mine.onepager
    _back, got = _restore(_export(st, "timeline", "pdf"), "pdf", mine, schedule_sentences=None)
    assert got == (
        "Nothing restored from x.pdf: the record holds a list derived from a schedule, which this "
        "page cannot restore."
    )
    assert mine.onepager is before
    assert sp.DERIVED == ls.DERIVED and tuple(HEADINGS) == ls.HEADINGS


def test_the_eight_refusal_kinds_are_the_ones_the_record_reads() -> None:
    """Each of driving slack's eight refusals (G13) round-trips as its kind: the record's list of
    kinds is the slack module's, kind for kind (the targets B2's test raises each with)."""
    assert set(sp.SLACK_REFUSALS) == {
        "unknown", "summary", "inactive", "date", "undated", "lag", "cycle", "unsolved"
    }  # fmt: skip
    for kind in sp.SLACK_REFUSALS:
        st = _pair(4)
        p, c = st.onepager_prior, st.onepager_current
        assert p is not None and c is not None and p.slack is not None and c.slack is not None
        refused = {"slack": dataclasses.replace(p.slack, refusal=kind, notes=())}
        st.onepager_prior = dataclasses.replace(
            p, items=tuple(dataclasses.replace(it, slack_days=None) for it in p.items), **refused
        )
        back, got = _json_restore(_json(st, "compare"))
        assert not isinstance(got, str), (kind, got)
        assert back.onepager_prior == _as_restored(st.onepager_prior), kind


def test_an_excel_lists_record_is_unchanged_by_format_4() -> None:
    """An Excel list's record keeps its four keys and its format (B0's pins hold the bytes):
    nothing of format 4 is written for it, and a JSON value never names a format-4 key."""
    rec = _json(Session(onepager=_twin_excel()), "timeline")
    assert set(rec[sp.ROOT]["lists"]["list"]) == {"source", "sheet", "layout", "rows"}
    assert rec[sp.ROOT]["format"] == 2
    tables = sp.payload_tables(rec)
    assert [t.title for t in tables] == [sp.SETTINGS_SHEET, sp.LIST_SHEETS["list"], sp.LINKS_SHEET]
    assert not [
        r for r in tables[0].rows if str(r[0]).startswith("list ") and "derived" in str(r[0])
    ]
    assert json.loads(sp.payload_bytes(rec))[sp.ROOT]["format"] == 2
