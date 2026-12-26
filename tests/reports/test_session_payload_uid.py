"""The session record and a list with the Unique-ID column (ADR-0545, LODESTAR 2.2).

Every export carries the slide's record (ADR-0544) and a restore reads it back through the same
parser a drop goes through. A list with the Unique-ID column is six cells wide — rows a 2.1
program would read as unusable — so what this file pins is the compatibility the plan attack
asked for, in both directions:

* a record is **format 2 only when one of its lists carries the column**, and format 1 — the
  bytes LODESTAR 2.1 itself wrote — for every slide a 2.1 program could draw;
* this program reads formats 1 and 2 (and, since LODESTAR 2.5, a schedule's format 4) and refuses
  any other BY NAME on every carrier — the Excel workbook included, which until now was never
  checked (a format-2 workbook restored in 2.1 as "0 item(s)", replacing the slide on screen);
* a list with the column restores to a document EQUAL to the exported one (ids, keys, notes,
  skipped rows) through the Excel sheets, the PDF attachment and the PowerPoint part;
* a record LODESTAR 2.1 wrote restores exactly as 2.1 restored it (derived on the pristine tree);
* a logic link made before a list had the column finds its item after the column is added —
  even when the item has slipped since, where the identity fallback alone would lose it;
* a deck whose record part was stripped rebuilds a list WITH the column when its shapes name ids.

Red-first (2026-11-30): run with ``PYTHONPATH`` at the pristine tree f9b2a466's ``src`` — the
stage note (S0-data) holds the per-test record.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import hashlib
import io
import json
import re
import zipfile
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

import pytest

from schedule_forensics.reports import onepager as op
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import OnePagerDoc
from schedule_forensics.reports.onepager_links import Link, rebind
from schedule_forensics.reports.onepager_risks import RiskDoc
from schedule_forensics.reports.tableset import Table, TableSet
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.web import onepager_actions as actions
from web.onepager_twin import twin_xlsx

_Row = tuple[object, ...]
_CAP = 10 * 1024 * 1024
TODAY = dt.date(2027, 3, 1)
HEAD6: _Row = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
HEAD5: _Row = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
#: A list WITH the column and every quirk the parser names beside it: a spacer row, an inherited
#: swimlane, a skipped row, a month-only date, an unknown status word, a blank id, an id typed
#: as a number, as text with leading zeros and as text.
ROWS6: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("", "0102", "Build", "2/1/2027", "4/15/2027", "In work"),
    (),
    ("Beta", "WP-7", "Test", "5/1/2027", "6/30/2027", ""),
    ("Beta", "", "Dry Run", "7/1/2027", "7/15/2027", "Maybe"),
    ("Beta", 105, "Ship", "soon", "", ""),
    ("Beta", 106, "Review", "Jan 2028", "", ""),
)
PRIOR6: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", ""),
    ("Alpha", 102, "Assemble", "2/1/2027", "3/31/2027", ""),
    ("Beta", "WP-7", "Test", "5/1/2027", "6/30/2027", ""),
)
#: The same list as LODESTAR 2.1 knew it: no column B.
ROWS5: tuple[_Row, ...] = tuple((*r[:1], *r[2:]) for r in ROWS6)
PRIOR5: tuple[_Row, ...] = tuple((*r[:1], *r[2:]) for r in PRIOR6)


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


def _doc(rows: tuple[_Row, ...], name: str, **kw: Any) -> OnePagerDoc:
    got = actions.read_list(twin_xlsx(rows, **kw), name, max_bytes=_CAP)
    assert not isinstance(got, str), got
    return got


def _link(doc: OnePagerDoc, a: int, b: int, kind: str = "FS") -> Link:
    """A link between two of the list's items as the page makes one: keys, labels, identities."""
    idents, labels = sp.list_idents(doc), sp.list_labels(doc)
    p, s = doc.items[a].key, doc.items[b].key
    return Link(p, s, kind, labels[p], labels[s], idents[p], idents[s])


def _timeline(rows: tuple[_Row, ...] = ROWS6) -> Session:
    st = Session(onepager=_doc(rows, "Program list.xlsx", omit_blank=True))
    assert st.onepager is not None
    st.onepager_links = (_link(st.onepager, 0, 1), _link(st.onepager, 1, 2, "SS"))
    st.onepager_title = "Program — Q1"
    st.onepager_today = TODAY
    return st


def _compare(prior: tuple[_Row, ...] = PRIOR6, current: tuple[_Row, ...] = ROWS6) -> Session:
    st = Session(
        onepager_prior=_doc(prior, "March.xlsx"),
        onepager_current=_doc(current, "April.xlsx", omit_blank=True),
    )
    assert st.onepager_current is not None
    st.onepager_compare_links = (_link(st.onepager_current, 0, 2),)
    return st


# ── the format: 2 only for a list with the column ─────────────────────────────────────────────


def test_a_record_is_format_2_only_when_one_of_its_lists_carries_the_column() -> None:
    def fmt(st: Session, page: str) -> int:
        return int(sp.build_payload(st, page, program="LODESTAR 2.2.0")["lodestar"]["format"])

    assert fmt(_timeline(ROWS6), "timeline") == 2
    assert fmt(_timeline(ROWS5), "timeline") == 1  # a slide 2.1 can draw stays a 2.1 record
    assert fmt(_compare(PRIOR6, ROWS6), "compare") == 2
    assert fmt(_compare(PRIOR5, ROWS6), "compare") == 2  # either list is enough
    assert fmt(_compare(PRIOR6, ROWS5), "compare") == 2
    assert fmt(_compare(PRIOR5, ROWS5), "compare") == 1
    # MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24): FORMATS was (1, 2); a schedule's
    # record is format 4 (SCHEDULE_FORMAT), and FORMAT — the Unique-ID format — stays 2
    # MOVED BY NAME again (LODESTAR 2.7, build 2, item 9): a Timeline of several schedules is
    # format 5 (PARTS_FORMAT), written only for two schedules or more
    # MOVED BY NAME again (LODESTAR 2.8, build 3, item 11): WAS ``sp.FORMATS == (1, 2, 4, 5)``; an
    # extended record (swimlane colours) is format 6 (EXTENDED_FORMAT), written only when used
    # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS ``(1, 2, 4, 5, 6)``; a record
    # with a swimlane background or Compare's "Pushed by / Why" is format 7, written only when used
    assert fmt(Session(), "timeline") == 1 and sp.FORMAT == 2
    # lead note: WAS ``(1, 2, 4, 5, 6, 7)``; since LODESTAR 2.9 a schedule's record whose tasks
    # say where work stopped is format 8 (PIECES_FORMAT), written only when one does
    # lead note: WAS ``(1, 2, 4, 5, 6, 7, 8)``; since LODESTAR 2.10 a slide whose timeline rows were
    # chosen is format 9 (VIEW_FORMAT), written only when they were
    assert sp.FORMATS == (1, 2, 4, 5, 6, 7, 8, 9)


def test_the_record_of_a_list_with_the_column_holds_its_six_cells_as_read() -> None:
    st = _timeline()
    rec = sp.build_payload(st, "timeline", program="p", today=TODAY)
    rows = rec["lodestar"]["lists"]["list"]["rows"]
    assert rows[0] == [1, list(HEAD6)] and [n for n, _c in rows] == [1, 2, 3, 5, 6, 7, 8]
    assert rows[1] == [2, ["Alpha", "101", "Design Review", "1/15/2027", "1/15/2027", "Complete"]]
    assert rows[2][1][:3] == ["", "0102", "Build"]  # the id as typed, leading zero and all
    # the analysis tool's own Save-format key is never written (the CUI guard sniffs for it);
    # spelled in two halves so this file does not carry it either
    assert ("ta" + "sks") not in sp.payload_bytes(rec).decode()
    assert len(rec["lodestar"]["links"][0]["pred_ident"]) == 4  # the identity is unchanged


@pytest.mark.parametrize("fmt", [1, 2, 4])
def test_this_program_reads_formats_1_2_and_4(fmt: int) -> None:
    """MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24): was
    ``test_this_program_reads_formats_1_and_2``, over 1 and 2. Format 4 is a schedule's: a
    record that says 4 holds a list that says it was derived from one (G45 a), so that is what
    the record read here carries."""
    rec = sp.build_payload(_timeline(), "timeline", program="p")
    rec["lodestar"]["format"] = fmt
    if fmt == sp.SCHEDULE_FORMAT:
        rec["lodestar"]["lists"]["list"]["derived"] = sp.DERIVED
    assert sp.parse_payload(sp.payload_bytes(rec))["lodestar"]["format"] == fmt


# MOVED BY NAME (LODESTAR 2.7, build 2, item 9): 5 is read now (a Timeline of several schedules:
# a record that says 5 of ONE Excel list is refused by its own sentence — see
# ``test_lodestar_several_schedules``), so the next number nothing reserves, 6, is tried here
# MOVED BY NAME again (LODESTAR 2.8, build 3, item 11): WAS ``[3, 0, "2", None, True, 2.5, 6]``;
# 6 is read now (an extended record — a record that says 6 with no base and no colours is refused
# by its own sentence, see ``test_lodestar_lane_colours``), so the next number, 7, is tried here
# MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS ``[…, 2.5, 7]``; 7 is read now (a
# record that says 7 with no base is refused by its own sentence, see
# ``test_lodestar_lane_grounds``), so the next number, 8, is tried here
# lead note: LODESTAR 2.9 reads format 8 (``test_lodestar_record_pieces``): 9 is the next number
# lead note: LODESTAR 2.10 reads format 9 (``test_lodestar_timescale``): 10 is the next number
@pytest.mark.parametrize("bad", [3, 0, "2", None, True, 2.5, 10])
def test_any_other_format_is_refused_by_name(bad: object) -> None:
    """MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24 and the operator's ruling 9): the
    sentence was "this program reads formats 1 and 2"; it lists the three it reads now, and 3 —
    reserved by nothing — is refused by it like any other number (6 is tried since LODESTAR 2.7
    reads 5; 7 since LODESTAR 2.8 reads 6; 8 since 2.8.1 reads 7)."""
    rec = sp.build_payload(_timeline(), "timeline", program="p")
    rec["lodestar"]["format"] = bad
    # MOVED BY NAME (LODESTAR 2.8, item 11): WAS ``reads formats 1, 2, 4 and 5``
    # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS ``… 1, 2, 4, 5 and 6``
    # lead note: LODESTAR 2.9 reads format 8: WAS ``… 4, 5, 6 and 7``
    # lead note: LODESTAR 2.10 reads format 9: WAS ``… 5, 6, 7 and 8``
    with pytest.raises(
        sp.PayloadError, match=r"this program reads formats 1, 2, 4, 5, 6, 7, 8 and 9"
    ) as err:
        sp.parse_payload(sp.payload_bytes(rec))
    assert f"the record is format {bad!r};" in str(err.value)


# ── a list with the column restores EQUAL through every carrier ───────────────────────────────


def _exported(st: Session, page: str, kind: str) -> bytes:
    """``page``'s export of ``kind`` — the very bytes the program's download hands back."""
    compare = page == "compare"
    if kind == "xlsx":
        make = actions.compare_workbook if compare else actions.onepager_workbook
        ts = make(st, TODAY, TODAY, "LODESTAR 2.2.0")
        assert not isinstance(ts, str), ts
        return render_xlsx(ts)
    table: dict[tuple[bool, str], Callable[..., Any]] = {
        (False, "pptx"): actions.onepager_pptx,
        (False, "pdf"): actions.onepager_pdf,
        (True, "pptx"): actions.compare_pptx,
        (True, "pdf"): actions.compare_pdf,
    }
    got = table[(compare, kind)](st, TODAY, "CUI", "LODESTAR 2.2.0", TODAY)
    assert not isinstance(got, str), got
    return bytes(got.content)


@pytest.mark.parametrize("kind", ["xlsx", "pdf", "pptx"])
def test_a_timeline_list_with_the_column_restores_equal_through_every_export(kind: str) -> None:
    st = _timeline()
    assert st.onepager is not None
    assert st.onepager.uid_column == "B" and st.onepager.problems and st.onepager.notes
    back = Session()
    got = actions.restore_export(
        back, "timeline", f"x.{kind}", _exported(st, "timeline", kind), max_bytes=_CAP
    )
    assert not isinstance(got, str), got
    assert back.onepager == st.onepager  # items, ids, keys, problems, notes, rows — all of it
    assert back.onepager is not None
    assert [i.uid for i in back.onepager.items] == ["101", "0102", "WP-7", "", "106"]
    assert back.onepager_links == st.onepager_links and got.counts["not_drawn"] == 0
    assert [astuple_ for astuple_ in map(dataclasses.astuple, back.onepager_links)] == [
        dataclasses.astuple(ln) for ln in st.onepager_links
    ]
    assert (back.onepager_title, back.onepager_today) == ("Program — Q1", TODAY)


@pytest.mark.parametrize("kind", ["xlsx", "pdf", "pptx"])
def test_a_compare_pair_with_the_column_restores_equal_through_every_export(kind: str) -> None:
    st = _compare()
    back = Session()
    got = actions.restore_export(
        back, "timeline", f"x.{kind}", _exported(st, "compare", kind), max_bytes=_CAP
    )
    assert not isinstance(got, str) and got.page == "compare", got
    assert back.onepager_prior == st.onepager_prior and back.onepager_current == st.onepager_current
    assert back.onepager_compare_links == st.onepager_compare_links
    assert back.onepager_prior is not None and back.onepager_prior.uid_column == "B"


def test_the_excel_carriers_list_sheet_is_a_droppable_list_with_its_ids() -> None:
    """The "List (restore)" sheet keeps the header that declares the column, so the sheet dropped
    on a list slot as a workbook of its own reads as the same list — ids and keys included."""
    st = _timeline()
    assert st.onepager is not None
    rec = sp.build_payload(st, "timeline", program="p")
    (table,) = [t for t in sp.payload_tables(rec) if t.title == sp.LIST_SHEETS["list"]]
    assert table.headers == HEAD6 and len(table.rows[0]) == 6
    alone = render_xlsx(TableSet("x", (Table("One-Pager list", table.headers, table.rows),)))
    dropped = actions.read_list(alone, "Program list.xlsx", max_bytes=_CAP)
    assert not isinstance(dropped, str), dropped
    assert [(i.uid, i.key, i.row) for i in dropped.items] == [
        (i.uid, i.key, i.row) for i in st.onepager.items
    ]


def test_a_six_column_sheet_without_its_header_restores_equal_too() -> None:
    """Without the header the sheet is not a list with the column (the reader never guesses):
    it draws nothing, says why — and its record restores to that same, equal, document."""
    st = Session(onepager=_doc(ROWS6[1:], "Program list.xlsx", omit_blank=True))
    assert st.onepager is not None
    assert st.onepager.items == () and st.onepager.notes[0] == op.UID_REMEDY
    assert len(st.onepager.problems) == 6 and st.onepager.uid_column == ""
    rec = sp.build_payload(st, "timeline", program="p")
    assert rec["lodestar"]["format"] == 1
    back = Session()
    sp.restore_payload(back, sp.parse_payload(sp.payload_bytes(rec)))
    assert back.onepager == st.onepager
    ts = actions.onepager_workbook(st, TODAY, TODAY, "LODESTAR 2.2.0")
    assert not isinstance(ts, str)
    again = Session()
    got = actions.restore_export(again, "timeline", "x.xlsx", render_xlsx(ts), max_bytes=_CAP)
    assert not isinstance(got, str) and again.onepager == st.onepager


def test_mutation_a_restore_that_drops_column_f_is_caught() -> None:
    """MUTATION: the record's rows cut to LODESTAR 2.1's five cells on the way back. The
    restored list has lost its Complete column — it is NOT the exported document."""
    st = _timeline()
    rec = sp.build_payload(st, "timeline", program="p")
    for row in rec["lodestar"]["lists"]["list"]["rows"]:
        row[1] = row[1][:5]
    back = Session()
    sp.restore_payload(back, rec)
    assert back.onepager is not None and st.onepager is not None
    assert back.onepager != st.onepager
    assert back.onepager.status_column == "" and st.onepager.status_column == "F"


# ── the Excel carrier goes through the format check ───────────────────────────────────────────


def _workbook_in_format(st: Session, fmt: object) -> bytes:
    ts = actions.onepager_workbook(st, TODAY, TODAY, "LODESTAR 9")
    assert not isinstance(ts, str), ts
    tables = []
    for t in ts.tables:
        if t.title == sp.SETTINGS_SHEET:
            rows = tuple(("format", fmt) if r[0] == "format" else r for r in t.rows)
            t = Table(t.title, t.headers, rows)
        tables.append(t)
    return render_xlsx(TableSet(ts.title, tuple(tables)))


def test_an_excel_export_in_a_later_format_is_refused_by_name_and_the_slide_is_kept() -> None:
    """Until 2.2 the Excel carrier's record was never checked: a workbook from a later program
    restored as whatever its rows happened to read as, REPLACING the slide on screen.

    MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24, ruling 9): the sentence was "…reads
    formats 1 and 2."; 3 stays the number refused — nothing reserves it."""
    later = _workbook_in_format(_timeline(), 3)
    st = _timeline(ROWS5)
    mine = st.onepager
    got = actions.restore_export(st, "timeline", "later.xlsx", later, max_bytes=_CAP)
    assert got == (
        "Nothing restored from later.xlsx: the record is format 3; this program reads formats "
        # MOVED BY NAME (LODESTAR 2.7, item 9): format 5 is read too
        # MOVED BY NAME again (LODESTAR 2.8, item 11): WAS "1, 2, 4 and 5." — format 6 is read too
        # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS "1, 2, 4, 5 and 6."
        # lead note: LODESTAR 2.9 reads format 8: WAS "4, 5, 6 and 7."
        # lead note: LODESTAR 2.10 reads format 9: WAS "5, 6, 7 and 8."
        "1, 2, 4, 5, 6, 7, 8 and 9."
    )
    assert st.onepager is mine and len(st.onepager_links) == 2  # nothing was touched
    # formats 1 and 2 restore through the same door
    for fmt in (1, 2):
        ok = actions.restore_export(
            Session(), "timeline", "x.xlsx", _workbook_in_format(_timeline(), fmt), max_bytes=_CAP
        )
        assert not isinstance(ok, str), ok
    # ...and a list slot still RECOGNISES the later workbook as an export (never reads it as a list)
    on_slot = actions.read_list(later, "later.xlsx", max_bytes=_CAP)
    assert isinstance(on_slot, str) and "is a LODESTAR export, not a list" in on_slot


def test_mutation_without_the_check_a_later_workbook_replaces_the_slide(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the check removed from the Excel path (LODESTAR 2.1's behaviour)."""
    monkeypatch.setattr(actions, "check_format", lambda rec: None)
    st = _timeline(ROWS5)
    mine = st.onepager
    got = actions.restore_export(
        st, "timeline", "later.xlsx", _workbook_in_format(_timeline(), 3), max_bytes=_CAP
    )
    assert not isinstance(got, str) and st.onepager is not mine
    with pytest.raises(AssertionError):
        test_an_excel_export_in_a_later_format_is_refused_by_name_and_the_slide_is_kept()


# ── a record LODESTAR 2.1 wrote ───────────────────────────────────────────────────────────────


def _legacy_session() -> Session:
    """A 2.1 slide: a five-column list with a spacer row, an inherited swimlane, a skipped row
    and an unknown status word, two links, a title, a window, a data date, a marking."""
    st = _timeline(ROWS5)
    st.onepager_window = (dt.date(2027, 1, 1), dt.date(2027, 12, 31))
    st.unclassified = True
    return st


def _state_facts(st: Session) -> str:
    """Everything a restore puts on the session, named field by field (so the fields 2.2 adds
    are not in it and the same function runs on the pristine tree) — one digest."""
    doc = st.onepager
    assert doc is not None
    seen = {
        "doc": [
            doc.source,
            doc.sheet,
            doc.problems,
            doc.notes,
            doc.completion_notes,
            doc.layout,
            doc.status_column,
            doc.layout_note,
            doc.rows,
            doc.forced_layout,
        ],
        "items": [[i.lane, i.name, i.start, i.finish, i.row, i.complete, i.key] for i in doc.items],
        "links": [dataclasses.astuple(ln) for ln in st.onepager_links],
        "settings": [st.onepager_title, st.onepager_window, st.onepager_today, st.unclassified],
    }
    blob = json.dumps(seen, default=str, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def _derive_2_1() -> dict[str, str]:
    """What LODESTAR 2.1 wrote for :func:`_legacy_session`, and what it restored from that."""
    st = _legacy_session()
    raw = sp.payload_bytes(
        sp.build_payload(st, "timeline", program="LODESTAR 2.1.0", today=st.onepager_today)
    )
    back = Session()
    sp.restore_payload(back, sp.parse_payload(raw))
    return {"record": raw.decode("utf-8"), "restored": _state_facts(back)}


#: DERIVED 2026-11-30 on the pristine tree f9b2a466 (LODESTAR 2.1.0) by running
#: :func:`_derive_2_1` there: the record's bytes as 2.1 wrote them, and the digest of the session
#: 2.1 restored from them. The oracle is the 2.1 program, never this change.
RECORD_2_1 = (
    '{"lodestar":{"format":1,"links":[{"kind":"FS","pred":"993903541e3082af","pred_ident"'
    ':["alpha","design review","2027-01-15","2027-01-15"],"pred_label":"Alpha \xb7 Design'
    ' Review (1/15/27)","succ":"92124a688711a50b","succ_ident":["alpha","build","2027-02-'
    '01","2027-04-15"],"succ_label":"Alpha \xb7 Build (2/1/27 to 4/15/27)"},{"kind":"SS",'
    '"pred":"92124a688711a50b","pred_ident":["alpha","build","2027-02-01","2027-04-15"],"'
    'pred_label":"Alpha \xb7 Build (2/1/27 to 4/15/27)","succ":"5abddbca0f32b348","succ_i'
    'dent":["beta","test","2027-05-01","2027-06-30"],"succ_label":"Beta \xb7 Test (5/1/27'
    ' to 6/30/27)"}],"lists":{"list":{"layout":null,"rows":[[1,["Swimlane Name","Task","S'
    'tart","Finish","Complete"]],[2,["Alpha","Design Review","1/15/2027","1/15/2027","Com'
    'plete"]],[3,["","Build","2/1/2027","4/15/2027","In work"]],[5,["Beta","Test","5/1/20'
    '27","6/30/2027"]],[6,["Beta","Dry Run","7/1/2027","7/15/2027","Maybe"]],[7,["Beta","'
    'Ship","soon"]],[8,["Beta","Review","Jan 2028"]]],"sheet":"Sheet1","source":"Program '
    'list.xlsx"}},"marking":"unclassified","page":"timeline","program":"LODESTAR 2.1.0","'
    'risks":null,"title":"Program \u2014 Q1","today":"2027-03-01","window":["2027-01-01",'
    '"2027-12-31"]}}'
)
RESTORED_2_1 = "fea5005fa5f3e4eb"


def test_a_slide_without_the_column_is_recorded_byte_for_byte_as_lodestar_2_1_recorded_it() -> None:
    got = _derive_2_1()["record"]
    assert got == RECORD_2_1
    assert json.loads(got)["lodestar"]["format"] == 1 and '"Unique ID"' not in got


def test_a_record_lodestar_2_1_wrote_restores_exactly_as_2_1_restored_it() -> None:
    """PIN MOVED BY NAME (lane S fixer 2, the operator's ruling R-105): the 2.1 record is marked
    ``unclassified``; restored into a fresh (CUI) session it used to LOWER it — a file may now
    raise the marking, never lower it. So it is restored into a session already Unclassified, the
    one where today's rule and 2.1's agree, and the pinned digest ``RESTORED_2_1`` stands as it
    was (its ``settings`` hold the marking: still ``True``)."""
    back = Session(unclassified=True)  # was: Session() — CUI, which the record then lowered
    got = sp.restore_payload(back, sp.parse_payload(RECORD_2_1.encode("utf-8")))
    assert _state_facts(back) == RESTORED_2_1
    assert back.onepager == _legacy_session().onepager  # ...and equal to the list read afresh
    assert back.onepager is not None and back.onepager.uid_column == ""
    assert [i.uid for i in back.onepager.items] == [""] * 5
    assert got.counts == {"items": 5, "links": 2, "risks": 0, "not_drawn": 0}


def test_mutation_a_reader_that_shifts_every_headed_sheet_restores_a_2_1_record_wrongly(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: column B lifted out of every sheet with a header. The 2.1 record then restores
    as a list of unreadable rows — and the pin above is red."""

    def always(stripped: list[list[str]], numbers: Any = None) -> Any:
        content = [k for k, cells in enumerate(stripped) if any(cells[:3])]
        return (content[0], "") if content and op._is_header(stripped[content[0]]) else (None, "")

    monkeypatch.setattr(op, "_uid_header", always)
    # MOVED BY NAME with its pin above (R-105): the same Unclassified session, so the digest can
    # differ only by what the mutation does (a CUI session would differ by the marking alone)
    back = Session(unclassified=True)
    sp.restore_payload(back, sp.parse_payload(RECORD_2_1.encode("utf-8")))
    assert _state_facts(back) != RESTORED_2_1
    with pytest.raises(AssertionError):
        test_a_record_lodestar_2_1_wrote_restores_exactly_as_2_1_restored_it()


# ── a link made before the list had the column ────────────────────────────────────────────────


def _slipped(rows: tuple[_Row, ...]) -> tuple[_Row, ...]:
    """The same list a month on: "Build" (the middle of both links) has slipped six weeks."""
    out = list(rows)
    out[2] = (*out[2][:-3], "3/15/2027", "5/30/2027", "In work")
    return tuple(out)


def test_a_link_made_before_the_column_was_added_finds_its_item_even_after_it_slipped() -> None:
    """Every 2.1 slide's links carry swimlane-and-name keys. The operator adds the Unique-ID
    column to next month's list — in which a linked item has slipped — and drops it: the plan
    attack measured 2 of 2 such links NOT DRAWN (the key changed form AND the dates no longer
    match the stored identity). Both must still be drawn."""
    st = _timeline(ROWS5)
    was = st.onepager_links
    actions.load_list(
        st, "Program list.xlsx", twin_xlsx(_slipped(ROWS6), omit_blank=True), max_bytes=_CAP
    )
    doc = st.onepager
    assert doc is not None and doc.uid_column == "B" and len(doc.items) == 5
    keys = {i.key for i in doc.items}
    assert [(ln.pred in keys, ln.succ in keys) for ln in st.onepager_links] == [(True, True)] * 2
    assert [ln.kind for ln in st.onepager_links] == ["FS", "SS"]
    by_uid = {i.uid: i.key for i in doc.items}
    assert [(ln.pred, ln.succ) for ln in st.onepager_links] == [
        (by_uid["101"], by_uid["0102"]),
        (by_uid["0102"], by_uid["WP-7"]),
    ]
    assert {ln.pred for ln in was}.isdisjoint(keys)  # the keys really did change form
    # every re-bound end now carries the item's identity as it is TODAY (the slipped dates)
    assert st.onepager_links[0].succ_ident[2:] == ("2027-03-15", "2027-05-30")


def test_mutation_without_the_alias_the_slipped_items_links_are_not_drawn() -> None:
    """MUTATION: 2.1's rebind — identity only. The item that slipped is not found again."""
    st = _timeline(ROWS5)
    doc = _doc(_slipped(ROWS6), "Program list.xlsx", omit_blank=True)
    idents, labels = sp.list_idents(doc), sp.list_labels(doc)
    plain = rebind(st.onepager_links, idents, labels)
    assert [(ln.pred in idents, ln.succ in idents) for ln in plain] == [
        (True, False),
        (False, True),
    ]
    aliased = rebind(st.onepager_links, idents, labels, op.key_aliases(doc.items))
    assert all(ln.pred in idents and ln.succ in idents for ln in aliased)


def test_a_2_1_records_links_bind_when_its_list_sheet_gained_the_column() -> None:
    """The same, through a restore: a 2.1 record's links against a list that now has ids."""
    rec = json.loads(RECORD_2_1)
    now = sp.build_payload(
        Session(onepager=_doc(_slipped(ROWS6), "Program list.xlsx", omit_blank=True)),
        "timeline",
        program="p",
    )
    rec["lodestar"]["lists"] = now["lodestar"]["lists"]
    rec["lodestar"]["format"] = 2
    back = Session()
    got = sp.restore_payload(back, sp.parse_payload(sp.payload_bytes(rec)))
    assert got.counts["links"] == 2 and got.counts["not_drawn"] == 0


def test_a_compare_link_finds_its_row_when_the_current_list_gains_the_column() -> None:
    st = _compare(PRIOR5, ROWS5)
    assert st.onepager_current is not None
    actions.load_compare(
        st, "current", "April.xlsx", twin_xlsx(_slipped(ROWS6), omit_blank=True), max_bytes=_CAP
    )
    assert st.onepager_current is not None and st.onepager_current.uid_column == "B"
    by_uid = {i.uid: i.key for i in st.onepager_current.items}
    (link,) = st.onepager_compare_links
    assert (link.pred, link.succ) == (by_uid["101"], by_uid["WP-7"])


# ── a deck whose record part was stripped ─────────────────────────────────────────────────────


def _shape(uid: object, name: str, **more: object) -> dict[str, Any]:
    it: dict[str, Any] = {
        "kind": "item",
        "lane": "Alpha",
        "name": name,
        "start": "2027-01-15",
        "finish": "2027-01-15",
        "complete": None,
    }
    if uid is not None:
        it["uid"] = uid
    return {**it, **more}


def test_a_deck_whose_shapes_name_ids_rebuilds_a_list_with_the_column() -> None:
    shapes = [
        _shape("101", "Design Review", complete=True),
        _shape("", "Dry Run"),
        _shape("WP-7", "Test"),
    ]
    payload = actions._payload_from_deck({"page": "timeline"}, shapes, "timeline", "deck.pptx")
    rec = payload["lodestar"]
    assert rec["format"] == 2
    assert rec["lists"]["list"]["rows"] == [
        [1, list(HEAD6)],
        [2, ["Alpha", "101", "Design Review", "2027-01-15", "2027-01-15", "Complete"]],
        [3, ["Alpha", "", "Dry Run", "2027-01-15", "2027-01-15", ""]],
        [4, ["Alpha", "WP-7", "Test", "2027-01-15", "2027-01-15", ""]],
    ]
    back = Session()
    sp.restore_payload(back, sp.parse_payload(sp.payload_bytes(payload)))
    assert back.onepager is not None and back.onepager.uid_column == "B"
    assert [(i.uid, i.name, i.complete) for i in back.onepager.items] == [
        ("101", "Design Review", True),
        ("", "Dry Run", False),
        ("WP-7", "Test", False),
    ]


def test_a_rebuilt_prior_list_keeps_the_name_and_swimlane_the_task_had() -> None:
    """An UNCHANGED row is drawn once, so the prior list's row is rebuilt from the CURRENT
    shape. When that shape says what the task was called and where it sat (a pair matched by
    Unique ID, renamed or moved with its dates unchanged), the prior row is written under THOSE
    — the review's finding: written under the current ones, the rename was laundered away."""
    shapes = [
        _shape(
            "101",
            "Design Review (final)",
            side="current",
            status="unchanged",
            prior_name="Design Review",
            prior_lane="Beta",
        ),
        _shape("WP-7", "Test", side="current", status="unchanged"),
        # a row that MOVED has two shapes; its ghost is the prior row and says what it was called
        _shape("102", "Build", side="current", status="slipped", prior_name="Assemble"),
        _shape(
            "102",
            "Build",
            side="prior",
            status="slipped",
            prior_name="Assemble",
            finish="2027-01-10",
            start="2027-01-10",
        ),
    ]
    payload = actions._payload_from_deck({"page": "compare"}, shapes, "compare", "deck.pptx")
    lists = payload["lodestar"]["lists"]
    assert [r[1][:3] for r in lists["prior"]["rows"][1:]] == [
        ["Alpha", "102", "Assemble"],
        ["Beta", "101", "Design Review"],
        ["Alpha", "WP-7", "Test"],
    ]
    assert [r[1][:3] for r in lists["current"]["rows"][1:]] == [
        ["Alpha", "101", "Design Review (final)"],
        ["Alpha", "WP-7", "Test"],
        ["Alpha", "102", "Build"],
    ]
    back = Session()
    sp.restore_payload(back, sp.parse_payload(sp.payload_bytes(payload)))
    assert back.onepager_prior is not None and back.onepager_current is not None
    from schedule_forensics.reports.onepager_compare import change_log, compare_onepager_docs

    again = compare_onepager_docs(back.onepager_prior, back.onepager_current)
    assert [e.text for e in change_log(again)] == [
        "renamed (was “Design Review”); swimlane was “Beta”",
        "renamed (was “Assemble”); moved +5 cal d (1/10/27 to 1/15/27)",
    ]


def test_a_deck_whose_shapes_name_no_id_rebuilds_the_five_column_list_it_always_did() -> None:
    """A deck LODESTAR 2.1 wrote (no ``uid`` in its alt text), or one of a list without ids."""
    shapes = [_shape(None, "Design Review", complete=True), _shape(None, "Test")]
    payload = actions._payload_from_deck({"page": "timeline"}, shapes, "timeline", "deck.pptx")
    rec = payload["lodestar"]
    assert rec["format"] == 1
    assert rec["lists"]["list"]["rows"] == [
        [1, list(HEAD5)],
        [2, ["Alpha", "Design Review", "2027-01-15", "2027-01-15", "Complete"]],
        [3, ["Alpha", "Test", "2027-01-15", "2027-01-15", ""]],
    ]
    back = Session()
    sp.restore_payload(back, sp.parse_payload(sp.payload_bytes(payload)))
    assert back.onepager is not None and back.onepager.uid_column == ""
    assert [(i.name, i.complete, i.uid) for i in back.onepager.items] == [
        ("Design Review", True, ""),
        ("Test", False, ""),
    ]


def test_six_headings_over_five_cells_still_read_as_the_five_column_list() -> None:
    """The plan attack's A3 worry — the template's six-column header written over rows that
    carry no id cell — is caught by the reader itself: every column C under that header holds a
    DATE, so the sheet is plainly a list without the column and reads as one. (The rebuild
    writes the header that matches its rows all the same; this is the second line of defence.)"""
    rows = [
        [1, list(HEAD6)],
        [2, ["Alpha", "Design Review", "2027-01-15", "2027-01-15", "Complete"]],
        [3, ["Alpha", "Test", "2027-05-01", "2027-06-30", ""]],
    ]
    doc = sp.list_from_record(
        {"source": "deck.pptx", "sheet": "Sheet1", "layout": None, "rows": rows}
    )
    assert doc.uid_column == "" and doc.problems == () and doc.notes == ()
    assert [(i.uid, i.name, i.complete) for i in doc.items] == [
        ("", "Design Review", True),
        ("", "Test", False),
    ]


def _drop_record_part(data: bytes) -> bytes:
    """What a re-save that does not understand the custom XML part does: the part, its props,
    its rels, its Override and its relationship all gone."""
    out = io.BytesIO()
    with (
        zipfile.ZipFile(io.BytesIO(data)) as src,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst,
    ):
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename.startswith("customXml/"):
                continue
            if info.filename == "[Content_Types].xml":
                blob = re.sub(rb"<Override PartName=\"/customXml/[^>]*/>", b"", blob)
            if info.filename == "ppt/_rels/presentation.xml.rels":
                blob = re.sub(rb"<Relationship [^>]*customXml[^>]*/>", b"", blob)
            dst.writestr(info.filename, blob)
    return out.getvalue()


def test_a_stripped_deck_of_a_list_with_the_column_rebuilds_the_list_with_its_ids() -> None:
    """The alt-text fallback of a list with the column: every item drawn comes back with its
    swimlane, name, dates, status AND its Unique ID — the deck's item shapes name it since the
    painter stage of ADR-0545 — so the rebuilt list carries the column, and the restore SAYS it
    was rebuilt from the shapes and what no shape carries.

    TIGHTENED on purpose (ADR-0545, 2026-11-30): this compared swimlane, name, dates and
    completion only, while the alt text carried no id (the data stage's note said so)."""
    st = _timeline()
    assert st.onepager is not None
    stripped = _drop_record_part(_exported(st, "timeline", "pptx"))
    back = Session()
    got = actions.restore_export(back, "timeline", "resaved.pptx", stripped, max_bytes=_CAP)
    assert not isinstance(got, str), got
    assert got.message.endswith(
        " Rebuilt from the deck's shapes — its record was gone — so what no shape carries is "
        "not restored: rows the slide left off (skipped, outside its window, or past what one "
        "slide holds) and the risk register."
    )
    assert back.onepager is not None and back.onepager.problems == ()
    assert back.onepager.uid_column == "B"
    assert [
        (i.uid, i.lane, i.name, i.start, i.finish, bool(i.complete)) for i in back.onepager.items
    ] == [(i.uid, i.lane, i.name, i.start, i.finish, bool(i.complete)) for i in st.onepager.items]
    assert [i.uid for i in back.onepager.items] == ["101", "0102", "WP-7", "", "106"]
    # ... and the items keep their identity: the keys the logic links name are the same
    assert [i.key for i in back.onepager.items] == [i.key for i in st.onepager.items]
    assert back.onepager_links == st.onepager_links and got.counts["not_drawn"] == 0


#: A pair matched by Unique ID in which one task was RENAMED and one moved to another swimlane
#: (and slipped), one is new and one removed — what a stripped deck must bring back.
_PAIR_PRIOR: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("Alpha", 102, "Assemble", "2/1/2027", "3/31/2027", ""),
    ("Beta", 103, "Test", "5/1/2027", "6/30/2027", ""),
    ("Beta", 104, "Dry Run", "7/1/2027", "7/15/2027", ""),
)
_PAIR_CURRENT: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", "Complete"),
    ("Alpha", 102, "Build", "2/1/2027", "3/31/2027", ""),
    ("Gamma", 103, "Test", "5/1/2027", "7/20/2027", ""),
    ("Beta", 105, "Ship", "8/1/2027", "8/1/2027", ""),
)


def _said(prior: OnePagerDoc, current: OnePagerDoc) -> list[tuple[str, str]]:
    from schedule_forensics.reports.onepager_compare import change_log, compare_onepager_docs

    return [(e.uid, e.text) for e in change_log(compare_onepager_docs(prior, current))]


def test_a_stripped_compare_deck_rebuilds_both_lists_by_id_with_the_rename_and_the_move() -> None:
    """Both item records of a Compare deck (the ghost's and the solid shape's) carry ``uid``,
    ``prior_name`` and ``prior_lane``: a deck whose record part a re-save dropped rebuilds the
    PRIOR list under the names and swimlanes the tasks HAD, and the comparison of the rebuilt
    pair says what the original said — a rename and a swimlane move, not a REMOVED and a NEW."""
    st = _compare(_PAIR_PRIOR, _PAIR_CURRENT)
    assert st.onepager_prior is not None and st.onepager_current is not None
    said = _said(st.onepager_prior, st.onepager_current)
    assert said == [
        ("102", "renamed (was \u201cAssemble\u201d)"),
        ("103", "swimlane was \u201cBeta\u201d; finish +20 cal d (6/30/27 to 7/20/27)"),
        ("105", "new"),
        ("104", "removed"),
    ]
    stripped = _drop_record_part(_exported(st, "compare", "pptx"))
    back = Session()
    got = actions.restore_export(back, "compare", "resaved.pptx", stripped, max_bytes=_CAP)
    assert not isinstance(got, str) and got.page == "compare", got
    # RE-DERIVED on purpose (ADR-0545, 2026-12-01): this pinned "... the risk register and the
    # PRIOR list's Complete column." — true, and silent about the ids. The review found that a
    # deck whose shapes name ids rebuilds the PRIOR list's ids from the CURRENT list's, so the
    # sentence of such a deck now ends by saying so (the deck without ids keeps the old ending:
    # ``test_a_stripped_deck_that_names_no_id_keeps_the_sentence_it_always_had``).
    assert got.message.endswith(_PRIOR_IDS_REBUILT)
    prior, current = back.onepager_prior, back.onepager_current
    assert prior is not None and current is not None
    assert prior.uid_column == current.uid_column == "B"
    assert sorted((i.uid, i.lane, i.name) for i in prior.items) == [
        ("101", "Alpha", "Design Review"),
        ("102", "Alpha", "Assemble"),
        ("103", "Beta", "Test"),
        ("104", "Beta", "Dry Run"),
    ]
    assert sorted((i.uid, i.lane, i.name) for i in current.items) == [
        ("101", "Alpha", "Design Review"),
        ("102", "Alpha", "Build"),
        ("103", "Gamma", "Test"),
        ("105", "Beta", "Ship"),
    ]
    assert sorted(_said(prior, current)) == sorted(said)


#: What a Compare deck's shapes cannot say about the PRIOR list's ids (the review of
#: 2026-12-01): how the restore sentence of a deck that names ids ends.
_PRIOR_IDS_REBUILT = (
    "the risk register, the PRIOR list's Complete column and the PRIOR list's own Unique IDs — "
    "the prior row of every matched item was rebuilt with the Unique ID its CURRENT row "
    "carries, so a pair the lists matched by swimlane and name may read here as matched by "
    "Unique ID, and a Unique ID repeated in the PRIOR list may go unreported."
)
#: The review's p2 in small: the PRIOR list has ONE id (R1) on two different rows, so it
#: identifies neither and both are matched by swimlane and name; the CURRENT list numbers them
#: R1 and R2.
_TWINS_PRIOR: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", ""),
    ("Crew", "R1", "Twin A", "2/15/2027", "2/15/2027", ""),
    ("Crew", "R1", "Twin B", "3/15/2027", "3/15/2027", ""),
)
_TWINS_CURRENT: tuple[_Row, ...] = (
    HEAD6,
    ("Alpha", 101, "Design Review", "1/15/2027", "1/15/2027", ""),
    ("Crew", "R1", "Twin A", "2/15/2027", "2/15/2027", ""),
    ("Crew", "R2", "Twin B", "3/15/2027", "3/20/2027", ""),
)


def _matching(st: Session) -> tuple[int, int, list[str]]:
    """``(pairs made by Unique ID, matched rows, repeated-id problems)`` of the session's pair."""
    from schedule_forensics.reports.onepager_compare import compare_onepager_docs, split_problems

    assert st.onepager_prior is not None and st.onepager_current is not None
    doc = compare_onepager_docs(st.onepager_prior, st.onepager_current)
    return (
        doc.uid_pairs,
        sum(1 for r in doc.rows if r.matched),
        list(split_problems(doc.problems)[1]),
    )


def test_a_stripped_compare_deck_says_the_prior_ids_were_rebuilt_from_the_current_ones() -> None:
    """A shape's record carries ONE Unique ID — the CURRENT row's for a matched item — so the
    rebuilt PRIOR list holds the current id wherever the two rows' ids differed. The slide is
    the same; what the restored page says about the MATCHING is not: more pairs "by Unique
    ID", and the PRIOR list's repeated id gone. The restore sentence said none of it (it named
    the Complete column only); it now names what it rebuilt — and every clause of it is checked
    here against what happened."""
    st = _compare(_TWINS_PRIOR, _TWINS_CURRENT)
    assert st.onepager_prior is not None
    assert [i.uid for i in st.onepager_prior.items] == ["101", "R1", "R1"]
    assert _matching(st) == (
        1,
        3,
        [
            "March.xlsx rows 3, 4: the Unique ID \u201cR1\u201d is on 2 rows that are not the "
            "same row — it identifies none of them, so each is matched by its swimlane and name"
        ],
    )
    stripped = _drop_record_part(_exported(st, "compare", "pptx"))
    back = Session()
    got = actions.restore_export(back, "compare", "resaved.pptx", stripped, max_bytes=_CAP)
    assert not isinstance(got, str) and got.page == "compare", got
    assert got.message.endswith(
        " Rebuilt from the deck's shapes — its record was gone — so what no shape carries is "
        "not restored: rows the slide left off (skipped, outside its window, or past what one "
        f"slide holds), {_PRIOR_IDS_REBUILT}"
    )
    # "rebuilt with the Unique ID its CURRENT row carries": Twin B's prior row was R1, is R2
    assert back.onepager_prior is not None and back.onepager_current is not None
    assert {i.name: i.uid for i in back.onepager_prior.items} == {
        "Design Review": "101",
        "Twin A": "R1",
        "Twin B": "R2",
    }
    assert [i.uid for i in back.onepager_current.items] == ["101", "R1", "R2"]
    # "may read here as matched by Unique ID" and "a repeated Unique ID may go unreported"
    assert _matching(back) == (3, 3, [])


def test_a_stripped_deck_that_names_no_id_keeps_the_sentence_it_always_had() -> None:
    """CONTROL: a pair without the column has no Unique ID to rebuild — the sentence must not
    speak of one."""
    five = (
        tuple((r[0], *r[2:]) for r in _TWINS_PRIOR),
        tuple((r[0], *r[2:]) for r in _TWINS_CURRENT),
    )
    st = _compare(*five)
    stripped = _drop_record_part(_exported(st, "compare", "pptx"))
    got = actions.restore_export(Session(), "compare", "resaved.pptx", stripped, max_bytes=_CAP)
    assert not isinstance(got, str), got
    assert "Unique ID" not in got.message
    assert got.message.endswith(
        " Rebuilt from the deck's shapes — its record was gone — so what no shape carries is "
        "not restored: rows the slide left off (skipped, outside its window, or past what one "
        "slide holds), the risk register and the PRIOR list's Complete column."
    )


def test_mutation_a_restore_sentence_that_never_mentions_the_ids_is_named(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the as-found sentence — the same words whether or not the shapes name ids."""
    real = actions._from_shapes
    monkeypatch.setattr(actions, "_from_shapes", lambda page, ids=False: real(page))
    with pytest.raises(AssertionError):
        test_a_stripped_compare_deck_says_the_prior_ids_were_rebuilt_from_the_current_ones()
    test_a_stripped_deck_that_names_no_id_keeps_the_sentence_it_always_had()


def test_mutation_a_deck_without_the_ids_in_its_alt_text_loses_the_rename(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the deck writer's item records as they were before the painter stage — no
    ``uid``, no ``prior_name``, no ``prior_lane`` — and the SAME rebuild launders both facts
    away: the renamed task comes back under its CURRENT name on both sides (an unchanged row is
    drawn once, so its prior row is rebuilt from that one shape) and the moved task in its
    CURRENT swimlane on both sides. The rebuilt comparison says neither."""
    from schedule_forensics.reports import pptx

    monkeypatch.setattr(pptx, "_ids", lambda **fields: {})
    st = _compare(_PAIR_PRIOR, _PAIR_CURRENT)
    stripped = _drop_record_part(_exported(st, "compare", "pptx"))
    back = Session()
    got = actions.restore_export(back, "compare", "resaved.pptx", stripped, max_bytes=_CAP)
    assert not isinstance(got, str), got
    assert back.onepager_prior is not None and back.onepager_current is not None
    assert back.onepager_current.uid_column == ""
    again = [text for _uid, text in _said(back.onepager_prior, back.onepager_current)]
    assert again == ["finish +20 cal d (6/30/27 to 7/20/27)", "new", "removed"]


def test_mutation_a_record_always_written_as_format_2_is_no_longer_a_2_1_record(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """MUTATION: the format bumped for every slide. A list a 2.1 program could draw would then
    be REFUSED by it ("the record is format 2; this program reads format 1")."""
    monkeypatch.setattr(sp, "record_format", lambda docs: sp.FORMAT)
    assert json.loads(_derive_2_1()["record"])["lodestar"]["format"] == 2
    with pytest.raises(AssertionError):
        test_a_slide_without_the_column_is_recorded_byte_for_byte_as_lodestar_2_1_recorded_it()
    with pytest.raises(AssertionError):
        test_a_record_is_format_2_only_when_one_of_its_lists_carries_the_column()
