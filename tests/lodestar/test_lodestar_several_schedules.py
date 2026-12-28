"""A Timeline drawn from SEVERAL schedules (LODESTAR 2.7, build 2, item 9).

The operator (NEXT-BUILD-REQUEST.md, 2026-12-18): "I also want to be able to on the Timeline
page to have the OnePager created from multiple tasks on multiple schedules. Each schedule would
use the same Swimlane field and Flag field however there could be duplicate Unique IDs because
they are independent .mpp schedules. Just note in the export which .mpp file the tasks are
associated with". Rulings: several schedules on the TIMELINE only (Compare stays one prior against
one current); the Unique ID and the schedule's name go in the tables and the Excel export, never on
a bar's label; at most six schedules (lead ruling A188).

THE FIXTURES are TRACKED, non-CUI schedules — ``tests/fixtures/test_projects`` TP1 to TP4 — with
the one thing none of them carries added IN MEMORY by :func:`fielded`: a ``Text1`` swimlane field
and a ``Flag1`` include flag (and, on request, a ``Text2`` "Phase" column), so a Timeline can draw
them. Two versions of TP4 share every Unique ID: the duplicate-UID case the operator names. The
negative check draws TP5 and three golden schedules (``tests/fixtures/golden``) the same way,
their own custom fields taken out first (:data:`GOLDEN`).

Every guard here was seen RED first on the mutant its docstring names (a scratch copy of the tree,
never this one): the builder's notes for stage 2 keep the runs.
"""

from __future__ import annotations

import dataclasses
import datetime as dt
import gzip
import hashlib
import html
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Any

import pytest

from reports import split_paint
from reports import splits_oracle as so
from schedule_forensics.lodestar.server import LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import OnePagerDoc, deck_links
from schedule_forensics.reports.xlsx import render_xlsx
from schedule_forensics.reports.xlsx_read import read_xlsx_numbered
from schedule_forensics.web import lodestar_actions as la
from schedule_forensics.web import lodestar_history as lh
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import onepager_actions as oa
from schedule_forensics.web.lodestar_studio import studio_state
from schedule_forensics.web.onepager import onepager_deck

ROOT = Path(__file__).resolve().parents[2]
TP = ROOT / "tests" / "fixtures" / "test_projects"
TEXT1, FLAG1, TEXT2 = 188743731, 188743752, 188743734
LANE, FLAG, PHASE = f"ext:{TEXT1}", f"ext:{FLAG1}", f"ext:{TEXT2}"
TODAY = dt.date(2026, 6, 1)
GEN = "LODESTAR"
V1, V2, V3 = "TP4_DataCenter_v1.xml", "TP4_DataCenter_v2.xml", "TP4_DataCenter_v3.xml"


def _ext(fid: int, value: str) -> str:
    return f"<ExtendedAttribute><FieldID>{fid}</FieldID><Value>{value}</Value></ExtendedAttribute>"


#: TRACKED golden schedules the negative check draws too (``tests/fixtures/golden``): their own
#: custom fields are taken out in memory (:func:`_fixture_xml`), so :func:`fielded` adds the
#: same three as to a TP file.
GOLDEN = {
    "Hard_File.mspdi.xml": ROOT / "tests/fixtures/golden/fuse_hardfile/Hard_File.mspdi.xml.gz",
    "EVM1.mspdi.xml": ROOT / "tests/fixtures/golden/evm/EVM1.mspdi.xml",
    "Project5.mspdi.xml": ROOT / "tests/fixtures/golden/project2_5/Project5.mspdi.xml",
}


def _fixture_xml(name: str) -> str:
    """A tracked schedule's MS Project XML: a TP file as it is; a golden one (:data:`GOLDEN`)
    without its custom fields — their definitions and every task's values."""
    if name not in GOLDEN:
        return (TP / name).read_text(encoding="utf-8")
    path = GOLDEN[name]
    raw = gzip.decompress(path.read_bytes()) if path.suffix == ".gz" else path.read_bytes()
    xml = re.sub(r"<ExtendedAttribute>.*?</ExtendedAttribute>", "", raw.decode("utf-8"), flags=re.S)
    return re.sub(r"<ExtendedAttributes>\s*</ExtendedAttributes>", "", xml)


def fielded(
    name: str,
    lanes: tuple[str, ...] = ("Site", "Power", "Cooling"),
    *,
    lane: bool = True,
    flag: bool = True,
    phase: bool = False,
    phase_label: str = "Phase",
    status: bool = True,
) -> bytes:
    """A tracked TP schedule with a swimlane field (``Text1``, each task's lane by its Unique ID
    in turn), an include flag (``Flag1``, every task flagged) and, with ``phase``, a ``Text2``
    column — added in memory; ``status=False`` takes its status date out."""
    xml = _fixture_xml(name)
    defs = ""
    if lane:
        defs += (
            f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><FieldName>Text1</FieldName>"
            "<Alias>Swimlane</Alias></ExtendedAttribute>"
        )
    if flag:
        defs += (
            f"<ExtendedAttribute><FieldID>{FLAG1}</FieldID><FieldName>Flag1</FieldName>"
            "<Alias>One Pager</Alias></ExtendedAttribute>"
        )
    if phase:
        defs += (
            f"<ExtendedAttribute><FieldID>{TEXT2}</FieldID><FieldName>Text2</FieldName>"
            f"<Alias>{phase_label}</Alias></ExtendedAttribute>"
        )
    xml = xml.replace(
        "<Calendars>", f"<ExtendedAttributes>{defs}</ExtendedAttributes><Calendars>", 1
    )
    if not status:
        xml = re.sub(r"<StatusDate>[^<]*</StatusDate>", "", xml)

    def task(match: re.Match[str]) -> str:
        body = match.group(1)
        found = re.search(r"<UID>(\d+)</UID>", body)
        assert found is not None
        uid = int(found.group(1))
        add = _ext(TEXT1, lanes[uid % len(lanes)]) if lane else ""
        add += _ext(FLAG1, "1") if flag else ""
        add += _ext(TEXT2, f"P{uid}") if phase else ""
        return f"<Task>{body}{add}</Task>"

    return re.sub(r"<Task>(.*?)</Task>", task, xml, flags=re.S).encode("utf-8")


def drop(st: LodestarState, name: str, data: bytes, *, add: bool = False) -> la.Outcome:
    """A schedule dropped on the Timeline's list slot — or on "Add another schedule" (``add``) —
    through LODESTAR's one door, exactly as the server hands it on."""
    params = {"page": "timeline", "kind": "list", **({"add": "1"} if add else {})}
    return la.perform(
        st,
        st.history,
        "upload",
        params,
        max_bytes=20 << 20,
        upload=(name, b""),
        schedule=(sr.read_mspdi(data, name), ls.digest(data)),
    )


def act(st: LodestarState, verb: str, /, **params: str) -> la.Outcome:
    return la.perform(st, st.history, verb, {"page": "timeline", **params}, max_bytes=20 << 20)


def one_file(name: str, data: bytes, *extras: str) -> LodestarState:
    """A one-file Timeline of ``data``: dropped, its swimlane field and include flag chosen, then
    each of ``extras`` added as an Excel column."""
    st = LodestarState()
    drop(st, name, data)
    act(st, "mapping", lane=LANE, include=FLAG)
    for key in extras:
        act(st, "mapping", add=key)
    return st


def several(*names: str, phase: bool = False) -> LodestarState:
    st = one_file(names[0], fielded(names[0], phase=phase), *((PHASE,) if phase else ()))
    for name in names[1:]:
        got = drop(st, name, fielded(name, phase=phase), add=True)
        assert got.label is not None, got.toast
    return st


def _docs_equal(a: OnePagerDoc, b: OnePagerDoc) -> bool:
    """Equal as documents (the schedule is never compared; the digest is) — and printed alike."""
    return a == b and repr(a) == repr(b)


# ── each part is that file's own one-file Timeline ──────────────────────────────────────────────


def test_each_part_is_exactly_its_files_one_file_timeline() -> None:
    """Three TP4 versions on one Timeline (an Excel column chosen too): every part's document is
    EXACTLY the document a one-file Timeline of that file holds — items, keys, rows, fields,
    left-out tasks, digest. Seen red on ``add_part`` deriving without the shared Excel columns
    (``extras = ()``): parts 2 and 3 lose their Phase values."""
    st = several(V1, V2, V3, phase=True)
    parts = ls.timeline_parts(st)
    assert [p.ordinal for p in parts] == [1, 2, 3]
    for part, name in zip(parts, (V1, V2, V3), strict=True):
        alone = one_file(name, fielded(name, phase=True), PHASE).onepager
        assert alone is not None and _docs_equal(part.doc, alone), name
        assert part.doc.schedule is not None


def test_one_part_is_its_own_document_unchanged() -> None:
    """``merge`` of ONE part is that part's document — the same object — and a one-file Timeline
    keeps no parts: its list slot, record and exports are what they were."""
    st = one_file(V1, fielded(V1))
    doc = st.onepager
    assert doc is not None
    assert ls.merge((ls.Part(1, doc),)) is doc
    assert ls.merge((ls.Part(5, doc),)) is doc
    assert st.onepager_parts == () and not ls.holds_parts(st)
    assert ls.timeline_parts(st) == (ls.Part(1, doc),)


# ── where each file's work stopped ──────────────────────────────────────────────────────────────

NS = "{http://schemas.microsoft.com/project}"
FIXTURES = ROOT / "tests" / "fixtures" / "golden"
#: Three committed saves of ONE plan, in the order they are dropped: the same sixteen flagged tasks
#: in each, stopped on other days. Each with the ``.mpp`` MPXJ read its stops from.
STOPPING = {
    "twin.xml": ("ssi_uid152/Large_Test_File", so.TWIN),
    "file2.xml": (
        "fuse_ltf/Large_Test_File2",
        "00_REFERENCE_INTAKE/mpp/Large Test File2.mpp",
    ),
    "leveled.xml": (
        "ssi_uid152_leveled/Large_Test_File_Leveled",
        "00_REFERENCE_INTAKE/mpp/Large Test File Leveled.mpp",
    ),
}
#: The operator's swimlane field and include flag in those files.
STOP_LANE, STOP_FLAG = 188744016, 188743979


@cache
def _stopping_xml(name: str) -> bytes:
    return gzip.decompress((FIXTURES / f"{STOPPING[name][0]}.mspdi.xml.gz").read_bytes())


@cache
def _stopping_read(name: str) -> tuple[sr.Schedule, str]:
    """A file of :data:`STOPPING` as the server's upload reads it, once for all these tests."""
    return sr.read_mspdi(_stopping_xml(name), name), ls.digest(_stopping_xml(name))


def _stopping(count: int, st: LodestarState) -> None:
    """The first ``count`` of :data:`STOPPING` on the Timeline of ``st``."""
    for n, name in enumerate(list(STOPPING)[:count]):
        params = {"page": "timeline", "kind": "list", **({"add": "1"} if n else {})}
        assert la.perform(
            st,
            st.history,
            "upload",
            params,
            max_bytes=20 << 20,
            upload=(name, b""),
            schedule=_stopping_read(name),
        ).label
        if n == 0:
            assert act(st, "mapping", lane=f"ext:{STOP_LANE}", include=f"ext:{STOP_FLAG}").label


def _worked(name: str) -> dict[str, tuple[str, list[tuple[str, str]]]]:
    """Unique ID -> (name, the dates it was worked between) of every flagged task of a file: its
    name, flag, Start and Finish from the raw XML, its stops from MPXJ's reading of the ``.mpp``.
    A task that never stopped has one run, its start to its finish."""
    root, table = ET.fromstring(_stopping_xml(name)), so.MPXJ_W[STOPPING[name][1]]
    out = {}
    for task in root.iter(f"{NS}Task"):
        if not any(
            (e.findtext(f"{NS}FieldID"), e.findtext(f"{NS}Value")) == (str(STOP_FLAG), "1")
            for e in task.iter(f"{NS}ExtendedAttribute")
        ):
            continue
        uid = task.findtext(f"{NS}UID") or ""
        assert int(uid) not in table.withheld
        days = [d[:10] for run in table.segments.get(int(uid), ("/",)) for d in run.split("/")]
        days[0], days[-1] = ((task.findtext(NS + k) or "")[:10] for k in ("Start", "Finish"))
        out[uid] = (task.findtext(f"{NS}Name") or "", list(zip(days[::2], days[1::2], strict=True)))
    return out


@pytest.mark.parametrize("count", [2, 3])
def test_every_bar_of_a_timeline_of_several_is_drawn_in_its_own_files_pieces(count: int) -> None:
    """LAW 2. The same sixteen tasks from two and from three files: every bar on the slide is drawn
    in the pieces ITS file records, each at its dates with dots over each stop; a bar whose file
    records no stop is solid, though the same Unique ID is split in another file; and the
    PowerPoint has one "Work stopped" shape for each split bar and none beside. The second file
    splits seven tasks and the third four. Red with the merged list losing the pieces of every
    file, of the second and later, or of the third alone."""
    truth = {name: _worked(name) for name in list(STOPPING)[:count]}
    split = {name: sum(len(runs) > 1 for _n, runs in t.values()) for name, t in truth.items()}
    assert list(split.values()) == [4, 7, 4][:count] and all(len(t) == 16 for t in truth.values())
    # the control: a task that stopped in the second file and in no other
    assert [len(t["5539"][1]) for t in truth.values()] == [1, 2, 1][:count]
    st = LodestarState()
    _stopping(count, st)
    assert st.onepager is not None
    of = {it.key: (it.file, it.uid) for it in st.onepager.items}
    deck = onepager_deck(st, TODAY)
    assert deck is not None
    placed = [(lay, p) for lay in deck.pages for p in lay.items]
    assert sorted(of[p.key] for _lay, p in placed) == sorted(
        (n, u) for n in truth for u in truth[n]
    )
    for lay, p in placed:
        file, uid = of[p.key]
        name, runs = truth[file][uid]
        assert p.name == name, (file, uid)
        if len(runs) == 1:
            assert p.pieces is None and not p.dots and not p.worked, (file, uid, "a solid bar")
            continue
        assert p.pieces is not None, (file, uid, "drawn solid, its file records a stop")
        assert [tuple(run) for run in p.worked] == runs, (file, uid)
        t0, t1 = (dt.date.fromisoformat(d) for d in (lay.t0, lay.t1))
        day = (lay.x1 - lay.x0) / (t1 - t0).days
        assert len(p.pieces) == len(runs)
        for (a, b), ends in zip(p.pieces, runs, strict=True):
            u, v = (lay.x0 + (dt.date.fromisoformat(d) - t0).days * day for d in ends)
            if v - u >= 3:
                assert (a, b) == pytest.approx((u, v), abs=1e-6), (file, uid, ends)
            else:  # widened to be seen, and it still covers its days
                assert a <= u + 1e-6 and v <= b + 1e-6 and b - a <= 3 + 1e-6, (file, uid, ends)
        for (_a, b), (c, _d) in pairwise(p.pieces):
            assert any(b <= x < y <= c for x, y in p.dots), (file, uid, "a stop with no dots")
    # ── the PowerPoint, read back: names and how many boxes or dotted lines each shape holds ──
    shapes: dict[str, Counter[tuple[str, int]]] = {"Activity": Counter(), "Work stopped": Counter()}
    for slide in split_paint.slides(_exports(st)["pptx"]):
        for shape in slide.iter(f"{split_paint.P}sp"):
            cnv, body = shape.find(f".//{split_paint.P}cNvPr"), shape.find(f"{split_paint.P}spPr")
            assert cnv is not None and body is not None
            kind, _, name = cnv.get("name", "").partition(": ")
            if kind in shapes:
                shapes[kind][name, len(split_paint._pptx_runs(body))] += 1
    every = [task for t in truth.values() for task in t.values()]
    assert shapes["Work stopped"] == Counter((n, len(r) - 1) for n, r in every if len(r) > 1)
    assert shapes["Work stopped"].total() == [11, 15][count - 2]
    assert shapes["Activity"] == Counter((n, len(r)) for n, r in every)


def test_every_sheet_of_a_timeline_of_three_files_is_marked() -> None:
    """LAW 1. The workbook of three files with split tasks has a list and a schedule sheet for each
    file, one sheet of their work pieces and one of their summaries. Every sheet prints the
    session's marking at the top and at the bottom, in both markings, through the program's own
    routes."""
    from schedule_page import Server

    said = {
        "cui": "&CCONTROLLED UNCLASSIFIED INFORMATION (CUI)",
        "unclassified": "&CUnclassified • no CUI controls asserted",
    }
    srv = Server.start()
    try:
        _stopping(3, srv.state)
        books = {}
        for word in said:
            srv.press("/marking", {"marking": word})
            books[word] = srv.export("xlsx", "timeline")
    finally:
        srv.close()
    main = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    for word, data in books.items():
        rows = read_xlsx_numbered(data)
        assert {"List 3 (restore)", "Work pieces (restore)", "Summaries (restore)"} <= set(rows)
        pieces = {cells[0] for _n, cells in rows["Work pieces (restore)"][1:]}
        assert pieces == {"list", "list 2", "list 3"}
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            parts = [n for n in zf.namelist() if n.startswith("xl/worksheets/sheet")]
            assert len(parts) == len(rows)
            for part in parts:
                sheet = ET.fromstring(zf.read(part))
                marks = [sheet.findtext(f".//{main}{at}") for at in ("oddHeader", "oddFooter")]
                assert marks == [said[word]] * 2, (word, part, marks)


# ── identity: (file, Unique ID) ─────────────────────────────────────────────────────────────────


def test_part_one_keeps_its_bare_keys_and_every_key_is_distinct() -> None:
    """The first file's items keep the keys its one-file Timeline gives them; every later file's
    are behind its ordinal — so the SAME Unique ID in two files (TP4 v1 and v2 share all 16) is
    two items, and the same FILE twice ("(2)") is two schedules. Seen red on ``part_key``
    prefixing ordinal 1 too (the first assertion) and on ``part_key`` keeping every key bare
    (the distinct count: 30 items, 15 keys)."""
    alone = one_file(V1, fielded(V1)).onepager
    assert alone is not None
    st = several(V1, V2, V1)
    doc = st.onepager
    assert doc is not None and doc.files == (V1, V2, f"{V1} (2)")
    first = [it.key for it in doc.items if it.file == V1]
    assert first == [it.key for it in alone.items]
    keys = [it.key for it in doc.items]
    assert len(keys) == 45 and len(set(keys)) == 45
    shared = {it.uid for it in doc.items if it.file == V1} & {
        it.uid for it in doc.items if it.file == V2
    }
    assert len(shared) == 15  # the duplicate-UID case: every drawn task of v1 is in v2 too
    assert {it.file for it in doc.items} == {V1, V2, f"{V1} (2)"}


def test_a_link_survives_adding_a_file_and_removing_a_middle_one() -> None:
    """A link between two tasks of the THIRD file is made; a file is added, then the SECOND is
    removed: the third file's keys never move (its ordinal stays 3), so the link still names
    and draws its two tasks. Seen red on ordinals by POSITION (the third file renumbered 2 after
    the removal): the link's keys are gone and it is no longer drawn."""
    st = several(V1, V2, V3)
    doc = st.onepager
    assert doc is not None
    third = [it for it in doc.items if it.file == V3]
    act(st, "links", action="add", pred=third[0].key, succ=third[1].key, kind="FS")
    assert len(st.onepager_links) == 1
    before = {it.key for it in third}
    assert drop(st, "TP4_DataCenter_v4.xml", fielded("TP4_DataCenter_v4.xml"), add=True).label
    two = [p for p in ls.timeline_parts(st) if p.doc.source == V2]
    assert act(st, "parts", action="remove", part=str(two[0].ordinal)).label == (
        f"Schedule removed: {V2}"
    )
    doc = st.onepager
    assert doc is not None and [p.ordinal for p in st.onepager_parts] == [1, 3, 4]
    assert {it.key for it in doc.items if it.file == V3} == before
    (link,) = st.onepager_links
    assert (link.pred, link.succ) == (third[0].key, third[1].key)
    deck = onepager_deck(st, TODAY, TODAY)
    assert deck is not None
    drawn = {(d.pred, d.succ) for d in deck_links(deck)}
    assert (link.pred, link.succ) in drawn


def test_removing_down_to_one_file_gives_its_one_file_timeline_and_keeps_its_links() -> None:
    """Remove the first of two files: the one left is that file's own one-file Timeline (bare
    keys, no parts) and a link made on it while it was part 2 finds its tasks again."""
    st = several(V1, V2)
    doc = st.onepager
    assert doc is not None
    mine = [it for it in doc.items if it.file == V2]
    act(st, "links", action="add", pred=mine[0].key, succ=mine[1].key, kind="SS")
    assert act(st, "parts", action="remove", part="1").label == f"Schedule removed: {V1}"
    alone = one_file(V2, fielded(V2)).onepager
    assert alone is not None and st.onepager is not None
    assert _docs_equal(st.onepager, alone) and st.onepager_parts == ()
    (link,) = st.onepager_links
    assert (link.pred, link.succ) == (alone.items[0].key, alone.items[1].key)


def test_a_remove_that_names_no_part_changes_nothing() -> None:
    st = several(V1, V2)
    was = lh.capture(st)
    steps = len(st.history.past)
    for params in ({"action": "remove", "part": "9"}, {"action": "drop", "part": "2"}, {}):
        got = act(st, "parts", **params)
        assert got.label is None and got.status == "warn"
    assert lh.capture(st) == was and len(st.history.past) == steps
    one = one_file(V1, fielded(V1))
    assert act(one, "parts", action="remove", part="1").label is None  # a one-file Timeline


# ── the Schedule column, the swimlanes ─────────────────────────────────────────────────────────


def test_the_schedule_column_names_each_rows_own_file() -> None:
    """The Excel export's items sheet and the DATA drawer: each task's "Schedule" cell is ITS
    file's shown name, the Unique ID beside it. Seen red on the column written from the
    document's one source (``doc.source``) for every row."""
    st = several(V1, V2, V1)
    doc = st.onepager
    assert doc is not None
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(wb, str)
    items = wb.tables[0]
    assert items.headers[-2:] == ("Unique ID", "Schedule")
    assert [(r[-2], r[-1]) for r in items.rows] == [(it.uid, it.file) for it in doc.items]
    main = studio_state(st, st.history, "timeline", TODAY, TODAY)["regions"]["main"]
    body = main.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    cells = [
        html.unescape(row.rsplit("<td>", 1)[1].split("</td>", 1)[0])
        for row in body.split("<tr>")[1:]
    ]
    assert cells == [it.file for it in doc.items]


def test_same_named_swimlanes_share_one_band() -> None:
    """Two files whose tasks use the same three swimlane NAMES draw three bands, not six; a third
    file with one new name adds one band. Seen red on ``merge`` naming each item's swimlane by
    its file (``f"{lane} ({file})"``): six bands."""
    st = several(V1, V2)
    deck = onepager_deck(st, TODAY, TODAY)
    assert deck is not None
    assert sorted(lane.name for page in deck.pages for lane in page.lanes) == [
        "Cooling",
        "Power",
        "Site",
    ]
    drop(st, V3, fielded(V3, ("Site", "Power", "Cooling", "Fit-out")), add=True)
    deck = onepager_deck(st, TODAY, TODAY)
    assert deck is not None
    assert sorted(lane.name for page in deck.pages for lane in page.lanes) == [
        "Cooling",
        "Fit-out",
        "Power",
        "Site",
    ]


def test_an_excel_column_headed_differently_names_both_headings() -> None:
    """An Excel column is keyed by MS Project's field id across the files; headed "Phase" in one
    and "Stage" in another it is ONE column headed "Phase / Stage", and the page says so."""
    st = one_file(V1, fielded(V1, phase=True), PHASE)
    drop(st, V2, fielded(V2, phase=True, phase_label="Stage"), add=True)
    doc = st.onepager
    assert doc is not None
    assert doc.extra_fields == ((PHASE, "Phase (Text2) / Stage (Text2)"),)
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(wb, str) and "Phase (Text2) / Stage (Text2)" in wb.tables[0].headers
    state = studio_state(st, st.history, "timeline", TODAY, TODAY)
    (headed,) = [n for n in state["notices"] if n["key"] == "headed"]
    assert len(headed["items"]) == 1 and V1 in headed["items"][0] and V2 in headed["items"][0]


# ── refusals by name ────────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("which", "said"),
    [
        ("lane", "lacks the swimlane field “Swimlane (Text1)”"),
        ("flag", "lacks the include flag “One Pager (Flag1)”"),
    ],
)
def test_a_file_that_lacks_the_swimlane_field_or_flag_is_refused_by_name(
    which: str, said: str
) -> None:
    """A file without the Timeline's swimlane field (or include flag) is NOT added: one sentence
    names the file and the field; nothing changes and no step is logged."""
    st = several(V1, V2)
    was, steps = lh.capture(st), len(st.history.past)
    name = "TP1_Library_Progressed.xml"
    got = drop(st, name, fielded(name, lane=which != "lane", flag=which != "flag"), add=True)
    assert got.label is None and got.status == "warn"
    assert got.toast == (
        f"{name} was not added: it {said}. Every schedule of a Timeline uses the same swimlane "
        "field and include flag."
    )
    assert lh.capture(st) == was and len(st.history.past) == steps
    assert st.onepager_msg == got.toast and st.onepager_is_error


def test_the_seventh_schedule_is_refused_by_name() -> None:
    """Six schedules are drawn; a seventh is refused BY NAME (lead ruling A188), nothing changed.
    Seen red on ``MAX_PARTS = 7``: the seventh was added."""
    names = [V1, V2, V3, "TP4_DataCenter_v4.xml", "TP4_DataCenter_v5.xml", V1]
    st = several(*names)
    assert len(st.onepager_parts) == ls.MAX_PARTS == 6
    was = lh.capture(st)
    got = drop(st, V2, fielded(V2), add=True)
    assert got.toast == (
        f"{V2} was not added: a Timeline draws at most 6 schedules. Remove one to add another."
    )
    assert lh.capture(st) == was
    rail = _controls(studio_state(st, st.history, "timeline", TODAY, TODAY))
    assert "6 schedules are drawn — remove one to add another." in html.unescape(rail)
    assert "id=lsDropAdd" not in rail


def _controls(state: dict[str, Any]) -> str:
    """PAGE RE-HOMED (LODESTAR 2.8, item 12): the studio's controls — the side panel AND the menu
    bar with its panes ("Add another schedule" is File ▸ Open's pane now). Was: the rail alone."""
    return str(state["regions"]["rail"]) + str(state["regions"]["bar"])


def test_an_excel_list_on_add_another_schedule_is_refused_by_name() -> None:
    st = several(V1, V2)
    was = lh.capture(st)
    got = la.perform(
        st,
        st.history,
        "upload",
        {"page": "timeline", "kind": "list", "add": "1"},
        max_bytes=20 << 20,
        upload=("plan.xlsx", b"PK"),
        schedule=None,
    )
    assert got.label is None and got.toast.startswith("plan.xlsx was not added: “Add another")
    assert lh.capture(st) == was


def test_add_another_schedule_needs_a_schedule_with_its_fields_chosen() -> None:
    st = LodestarState()
    drop(st, V1, fielded(V1))  # its fields not chosen yet
    got = drop(st, V2, fielded(V2), add=True)
    assert got.label is None and "choose the swimlane field and the include flag" in got.toast
    rail = _controls(studio_state(st, st.history, "timeline", TODAY, TODAY))
    assert "id=lsDropAdd" not in rail
    act(st, "mapping", lane=LANE, include=FLAG)
    rail = _controls(studio_state(st, st.history, "timeline", TODAY, TODAY))
    assert rail.count("id=lsDropAdd") == 1 and "<input type=hidden name=add value=1>" in rail


def test_a_field_change_reaches_every_file_and_one_a_file_lacks_is_refused() -> None:
    """ONE mapping for every file: an Excel column added shows in each file that carries it (and
    is blank where one does not); a swimlane field one file lacks is refused naming that file."""
    st = one_file(V1, fielded(V1, phase=True))
    drop(st, V2, fielded(V2), add=True)  # v2 carries no Text2
    got = act(st, "mapping", add=PHASE)
    assert got.label == "A field added", got.toast
    doc = st.onepager
    assert doc is not None
    assert all(dict(it.extras).get(PHASE) for it in doc.items if it.file == V1)
    assert not any(it.extras for it in doc.items if it.file == V2)
    was = lh.capture(st)
    got = act(st, "mapping", lane=PHASE)
    assert got.label is None and got.toast.startswith(f"{V2} lacks the swimlane field chosen")
    assert lh.capture(st) == was


# ── the data date ───────────────────────────────────────────────────────────────────────────────


def test_the_data_date_is_the_latest_status_date_of_the_files() -> None:
    """v1 (2026-01-30), v3 (2026-03-31) and v2 (2026-02-27): the page draws 2026-03-31 and says
    whose it is; a typed date still wins."""
    st = several(V1, V3, V2)
    doc = st.onepager
    assert doc is not None and doc.status_date == dt.date(2026, 3, 31)
    clock = dt.date(2026, 12, 20)
    from schedule_forensics.web.onepager_common import data_date

    assert data_date(st, "timeline", clock) == dt.date(2026, 3, 31)
    sub = studio_state(st, st.history, "timeline", dt.date(2026, 3, 31), clock)["sub"]
    assert "the data date is 2026-03-31 (the latest status date of its 3 schedules)" in sub
    act(st, "today", today="2026-04-15")
    assert data_date(st, "timeline", clock) == dt.date(2026, 4, 15)


def test_a_file_with_no_status_date_gives_the_computers_date_and_the_page_says_so() -> None:
    """One file records no status date: the page draws the computer's date — never the latest
    of the others, which may be earlier than the one it lacks — and its sentence names that
    file. The merged document is NOT taken for a restored one that "does not record" its date
    (premise P-H). Seen red on ``merge`` taking the latest of the dates it HAS."""
    st = several(V1, V2)
    drop(st, V3, fielded(V3, status=False), add=True)
    doc = st.onepager
    assert doc is not None and doc.status_date is None
    assert not sp.status_unrecorded(doc)
    from schedule_forensics.web.onepager_common import data_date, data_date_basis

    clock = dt.date(2026, 12, 20)
    assert data_date(st, "timeline", clock) == clock
    assert data_date_basis(st, "timeline", clock) == "unstated"
    sub = studio_state(st, st.history, "timeline", clock, clock)["sub"]
    assert (
        f"the data date is 2026-12-20 (the computer's date: no status date is recorded for {V3})"
    ) in sub
    act(st, "today", today="2026-05-01")
    act(st, "today", action="clear")
    assert st.onepager_msg == (
        "Data date cleared — the red line is drawn at the computer's date: no status date is "
        f"recorded for {V3}."
    )


def _page_text(st: LodestarState) -> str:
    regions = studio_state(st, st.history, "timeline", TODAY, TODAY)["regions"]
    text = " ".join(str(v) for v in regions.values())
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text)).split())


def _unflagged(name: str) -> bytes:
    return fielded(name).replace(
        f"<FieldID>{FLAG1}</FieldID><Value>1</Value>".encode(),
        f"<FieldID>{FLAG1}</FieldID><Value>0</Value>".encode(),
    )


def test_a_several_schedule_timeline_that_draws_nothing_says_so_in_the_plural() -> None:
    """Verify F8: TP4 v1 and v2 with no task flagged. The page never calls "v1.xml + v2.xml"
    "a schedule": it names both files, says they are 2 schedules, and keeps their task count (16
    each); its card asks for these schedules' fields. Red on 2c8b219 ("... + ... is a schedule",
    no count, "Choose this schedule's fields")."""
    st = LodestarState()
    drop(st, V1, _unflagged(V1))
    act(st, "mapping", lane=LANE, include=FLAG)
    drop(st, V2, _unflagged(V2), add=True)
    assert st.onepager is not None and not st.onepager.items
    page = _page_text(st)
    assert "is a schedule" not in page, page
    assert f"{V1} and {V2} are 2 schedules of 32 tasks. The slide draws the tasks" in page, page
    assert "Choose these schedules' fields" in page and "Choose this schedule's" not in page


def test_a_restored_several_schedule_record_says_the_record_lacks_the_status_dates() -> None:
    """Verify F9: v1 and v2 (each file records a status date), a data date typed, exported to
    Excel, restored, then cleared. The record holds no status date (it carries only the date the
    slide drew), so the page says what the one-file page says — the RESTORED FILE does not
    record them, and the schedules themselves are needed — never that no status date is recorded
    for the named files, which do record one. Red on 2c8b219."""
    st = several(V1, V2)
    act(st, "today", today="2026-05-15")
    back, _got = _restore(_exports(st)["xlsx"], "xlsx")
    act(back, "today", action="clear")
    assert back.onepager_msg == (
        "Data date cleared — the red line is drawn at the computer's date: the restored file "
        f"does not record the status dates of {V1} and {V2}. Load the schedules themselves to "
        "use them."
    )
    page = _page_text(back)
    assert "no status date is recorded for" not in page, page
    assert (
        f"(the computer's date: the restored file does not record the status dates of {V1} and "
        f"{V2})"
    ) in page, page


def test_a_restored_record_and_a_live_file_without_status_dates_are_named_apart() -> None:
    """Re-verify N6 (lead A189's round-2 ruling): the restored record of v1 and v2 (whose files
    DO record a status date) with v3 added live from a file that records none, then cleared.
    The page and the message name each group in its own words — the restored file does not
    record v1's and v2's, and no status date is recorded for v3 — and ask for the schedules
    themselves (v1 and v2) again; with v2 removed, the one restored schedule in the singular. It
    said "no status date is recorded for v1, v2 and v3" on ``4308620``, false of v1 and v2."""
    st = several(V1, V2)
    act(st, "today", today="2026-05-15")
    back, _got = _restore(_exports(st)["xlsx"], "xlsx")
    got = drop(back, V3, fielded(V3, status=False), add=True)
    assert got.label is not None, got.toast
    act(back, "today", action="clear")
    said = (
        f"the computer's date: the restored file does not record the status dates of {V1} and "
        f"{V2}, and no status date is recorded for {V3}"
    )
    assert back.onepager_msg == (
        f"Data date cleared — the red line is drawn at {said}. Load the schedules themselves to "
        "use them."
    )
    page = _page_text(back)
    assert f"({said})" in page, page
    assert f"no status date is recorded for {V1}" not in page, page
    # v2 removed: ONE restored part is asked for again, in the singular, beside the live v3
    two = [p for p in ls.timeline_parts(back) if p.doc.source == V2]
    assert act(back, "parts", action="remove", part=str(two[0].ordinal)).label
    act(back, "today", action="clear")
    assert back.onepager_msg == (
        "Data date cleared — the red line is drawn at the computer's date: the restored file "
        f"does not record the status date of {V1}, and no status date is recorded for {V3}. "
        "Load the schedule itself to use it."
    )


# ── the source line ─────────────────────────────────────────────────────────────────────────────


def test_the_source_line_names_every_file() -> None:
    st = several(V1, V2, V1)
    view = st.onepager
    assert view is not None
    from schedule_forensics.web.onepager_common import timeline_source

    line = timeline_source(view, TODAY, "Marco")
    assert line == f"Sources: {V1} + {V2} + {V1} (2) · 45 items · generated 2026-06-01 by Marco"
    state = studio_state(st, st.history, "timeline", TODAY, TODAY)
    assert state["source"] == line


@pytest.mark.parametrize("glyph", ["W", "x", "日"])
def test_six_long_file_names_keep_the_footer_to_its_two_lines(glyph: str) -> None:
    """Six files of 120-character names (the longest a name is carried): the source line names
    each — cut to its share with "…" — and the deck's footer fits it in at most two lines at no
    less than 3.5 pt, between the legend's floor and the bottom marking strip (ADR-0545's rule,
    ``test_onepager_painters``' measure). Seen red with the names carried whole: three lines."""
    from schedule_forensics.reports import onepager_metrics as om
    from schedule_forensics.reports.pptx import FOOT_MIN, fit_footer, footer_boxes
    from schedule_forensics.web.onepager_common import timeline_source

    names = tuple(f"{n}" + glyph * 116 + ".mpp" for n in range(6))
    doc = dataclasses.replace(OnePagerDoc(" + ".join(names), "S", (), (), ()), files=names)
    line = timeline_source(doc, TODAY, GEN)
    assert line.startswith("Sources: 0") and all(f"{n}{glyph}" in line for n in range(6))
    st = several(V1, V2)
    deck = onepager_deck(st, TODAY, TODAY)
    assert deck is not None
    lay = deck.pages[0]
    from schedule_forensics.reports.pptx import timeline_read_me

    read_me = timeline_read_me(False)
    lines, size, _cell = fit_footer(line, read_me, lay.x1 - lay.lane_col_x0)
    assert len(lines) <= 2 and size >= FOOT_MIN and " ".join(lines) == line
    (_l, pt, _x, y, _w, h), _r = footer_boxes(lay, line, read_me, lay.x1)
    centre = y + h / 2
    top = centre - (len(lines) - 1) * 0.6 * pt - 0.45 * pt
    bottom = centre + (len(lines) - 1) * 0.6 * pt + 0.55 * pt
    assert top >= 522.5 and bottom <= 531.0, (lines, pt, top, bottom)
    assert om.text_width(line, FOOT_MIN, om.HELVETICA) > 0


# ── the record: format 5 ────────────────────────────────────────────────────────────────────────


def _exports(st: LodestarState) -> dict[str, bytes]:
    pptx = oa.onepager_pptx(st, TODAY, "CUI", GEN, TODAY)
    pdf = oa.onepager_pdf(st, TODAY, "CUI", GEN, TODAY)
    wb = oa.onepager_workbook(st, TODAY, TODAY, GEN)
    assert not isinstance(pptx, str) and not isinstance(pdf, str) and not isinstance(wb, str)
    return {"pptx": pptx.content, "pdf": pdf.content, "xlsx": render_xlsx(wb)}


def _restore(data: bytes, kind: str) -> tuple[LodestarState, la.Outcome]:
    st = LodestarState()
    got = la.perform(
        st,
        st.history,
        "upload",
        {"page": "timeline", "kind": "restore"},
        max_bytes=20 << 20,
        upload=(f"export.{kind}", data),
    )
    return st, got


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_format_5_round_trips_on_every_carrier(kind: str) -> None:
    """Three files (one twice), an Excel column, a title, a window and a link: each carrier's
    record is format 5, and restoring it rebuilds every part — its ordinal, its rows, its fields,
    its status date, NO schedule held (each needs its file again, as a format-4 restore does) —
    and the merged slide: the same items, keys, files and link. Seen red on the restore
    re-numbering the parts by position (ordinals 1, 2, 3 where 1, 3, 4 were written)."""
    st = several(V1, V2, V3, phase=True)
    act(st, "parts", action="remove", part="2")
    drop(st, V1, fielded(V1, phase=True), add=True)
    act(st, "title", title="Data centre programme")
    act(st, "window", start="2026-01-01", end="2026-12-31")
    doc = st.onepager
    assert doc is not None
    act(st, "links", action="add", pred=doc.items[0].key, succ=doc.items[-1].key, kind="FS")
    payload = sp.build_payload(st, "timeline", program=GEN)
    assert payload["lodestar"]["format"] == 5
    assert list(payload["lodestar"]["lists"]) == ["list", "list 2", "list 3"]
    assert [i["ordinal"] for i in payload["lodestar"]["lists"].values()] == [1, 3, 4]
    back, got = _restore(_exports(st)[kind], kind)
    assert got.label == f"Restored from export.{kind}", got.toast
    assert ls.holds_parts(back) and back.onepager is not None
    assert [p.ordinal for p in back.onepager_parts] == [1, 3, 4]
    for mine, theirs in zip(st.onepager_parts, back.onepager_parts, strict=True):
        assert theirs.doc.schedule is None and theirs.doc.schedule_digest == ""
        assert theirs.doc.items == mine.doc.items and theirs.doc.left_out == mine.doc.left_out
        assert theirs.doc.mapping == mine.doc.mapping
        assert theirs.doc.status_date == mine.doc.status_date
    assert back.onepager.items == doc.items and back.onepager.files == doc.files
    assert back.onepager.extra_fields == doc.extra_fields
    assert back.onepager_links == st.onepager_links
    assert (back.onepager_title, back.onepager_window) == (st.onepager_title, st.onepager_window)


def test_one_file_writes_format_4_byte_for_byte() -> None:
    """A Timeline of ONE schedule writes format 4, the record of its one-file document byte for
    byte — and so does one that held two and is back to one."""
    alone = one_file(V2, fielded(V2))
    st = several(V1, V2)
    act(st, "parts", action="remove", part="1")
    for one in (alone, st):
        payload = sp.build_payload(one, "timeline", program=GEN)
        assert payload["lodestar"]["format"] == 4
    assert sp.payload_bytes(sp.build_payload(st, "timeline", program=GEN)) == sp.payload_bytes(
        sp.build_payload(alone, "timeline", program=GEN)
    )


#: What the RELEASED LODESTAR 2.6.0 says of a format-5 export, door by door. DERIVED 2026-12-20
#: (builder B3) from the released archive, never from this tree::
#:
#:     git show da131f94:lodestar/LODESTAR.pyz > pyz260/LODESTAR.pyz   # LODESTAR 2.6.0, sha256
#:         4a663e9a01b36c4ab3cf8caaf4d3973cc9ec128b645140cd5184cac0353c6565
#:     python3 -I derive_260_refusal.py pyz260/LODESTAR.pyz <this file's several(V1, V2) exports>
#:
#: — the archive first on ``sys.path`` (``schedule_forensics`` loaded from inside it; its
#: ``FORMATS`` printed as (1, 2, 4)), each export dropped on 2.6.0's restore door: no label, this
#: sentence, nothing put on the Timeline. Stage 2's notes keep the script and its run.
#: RE-DERIVED 2026-12-20 by the relaunched builder B3 (the first container, and its notes, were
#: lost): the same archive (same sha256), its ``schedule_forensics`` loaded from inside it under
#: ``python -I`` (FORMATS (1, 2, 4)), ``lodestar_actions.perform(..., "upload", kind "restore")``
#: on this tree's ``several(V1, V2)`` exports — these three sentences, no label, no Timeline —
#: and on its ONE-file exports of V1: "Restored from …", 15 items, on all three carriers.
REFUSED_BY_2_6_0 = {
    kind: (
        f"Nothing restored from export.{kind}: the record is format 5; this program reads "
        "formats 1, 2 and 4."
    )
    for kind in ("pptx", "pdf", "xlsx")
}


@pytest.mark.parametrize("kind", ["pptx", "pdf", "xlsx"])
def test_lodestar_2_6_refuses_a_format_5_record_by_name(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """2.6.0 refuses a format-5 export BY NAME (the sentence the released archive says, pinned
    above), and this tree reading as 2.6.0 reads — formats 1, 2 and 4 — says the very same
    sentence: the format number alone refuses it, before any list is read."""
    st = several(V1, V2)
    data = _exports(st)[kind]
    monkeypatch.setattr(sp, "FORMATS", (1, 2, 4))
    back, got = _restore(data, kind)
    assert got.label is None and got.toast == REFUSED_BY_2_6_0[kind]
    assert back.onepager is None


@pytest.mark.parametrize(
    ("change", "said"),
    [
        ("page", "the record is format 5 but its page is not the Timeline"),
        ("one", "the record is format 5 but its lists are not in the slots list, list 2"),
        ("ordinal", "the record's list 2 schedule carries no number from 1"),
        ("twice", "the record numbers two schedules alike"),
        ("lane", "the record's schedules do not share one swimlane field and include flag"),
        ("format4", "the record's list slot 'list 2' is not one"),
    ],
)
def test_a_format_5_record_no_export_writes_is_refused_by_name(change: str, said: str) -> None:
    st = several(V1, V2)
    payload = sp.build_payload(st, "timeline", program=GEN)
    rec = payload["lodestar"]
    lists = rec["lists"]
    if change == "page":
        rec["page"] = "compare"
    elif change == "one":
        del lists["list 2"]
    elif change == "ordinal":
        lists["list 2"]["ordinal"] = "2"
    elif change == "twice":
        lists["list 2"]["ordinal"] = 1
    elif change == "lane":
        lists["list 2"]["lane"] = PHASE
    elif change == "format4":
        rec["format"] = 4
    raw = sp.payload_bytes(payload)
    with pytest.raises(sp.PayloadError, match=re.escape(said)):
        restored = sp.parse_payload(raw)
        sp.restore_payload(
            LodestarState(),
            restored,
            schedule_sentences=ls.schedule_sentences,
            merge_parts=ls.assemble,
        )


def test_a_page_with_no_merge_refuses_a_format_5_record() -> None:
    payload = sp.build_payload(several(V1, V2), "timeline", program=GEN)
    with pytest.raises(sp.PayloadError, match="drawn from several schedules"):
        sp.restore_payload(LodestarState(), payload, schedule_sentences=ls.schedule_sentences)


def test_a_deck_that_lost_its_record_comes_back_as_one_list_and_says_what_it_lost() -> None:
    """A deck of a Timeline of several schedules re-saved without its record: one Unique ID may
    stand in two files and no shape says which, so its Title marks no schedule and gives no fact
    by Unique ID — its shapes rebuild ONE list of the merged slide (every item, no parts), and
    the restore says the files and the fields were in the record it lost. Seen red on the
    sentence's clause taken out (``_parts_lost`` answering ``""``)."""
    import sys

    sys.path.insert(0, str(Path(__file__).parent))
    from schedule_page import without_record

    st = several(V1, V2)
    deck = _exports(st)["pptx"]
    back, got = _restore(without_record(deck), "pptx")
    assert got.label == "Restored from export.pptx", got.toast
    assert back.onepager is not None and back.onepager_parts == ()
    assert len(back.onepager.items) == 30 and back.onepager.derived == ""
    assert got.toast.endswith(
        " The slide was drawn from 2 schedules: which file each task came from, and the "
        "schedules' fields, were in the record this deck has lost — it comes back as one list."
    )


# ── the memory bound (G36) and the session log ──────────────────────────────────────────────────


def _held(st: LodestarState) -> int:
    """Every DISTINCT schedule reachable from the session — its slots, its parts, every capture
    of its log both ways and its layout cache — at ANY depth (an oracle of its own, never the
    bound's walk)."""
    seen: set[int] = set()
    out: set[int] = set()

    def walk(value: Any) -> None:
        if id(value) in seen:
            return
        seen.add(id(value))
        if isinstance(value, OnePagerDoc):
            if value.schedule is not None:
                out.add(id(value.schedule))
        elif isinstance(value, ls.Part):
            walk(value.doc)
        elif isinstance(value, (tuple, list)):
            for v in value:
                walk(v)
        elif isinstance(value, dict):
            for k, v in value.items():
                walk(k)
                walk(v)

    for name, value in vars(st).items():
        if name not in ("history", "lock"):
            walk(value)
    for step in (*st.history.past, *st.history.future):
        walk(step.content)
    return len(out)


def _variant(name: str, n: int) -> bytes:
    """``name`` fielded, a file of its own digest (one task renamed)."""
    data = fielded(name)
    return data.replace(b"<Name>", f"<Name>v{n} ".encode(), 2)


def test_g36_six_parts_and_compare_never_hold_more_than_eight() -> None:
    """Six schedules on the Timeline, a PRIOR and a CURRENT on Compare (eight live), then the six
    replaced twice over and undone: at most EIGHT distinct schedules are held anywhere, at every
    step — and every LIVE one is held. RED FIRST on the bound's pristine ONE-LEVEL walk (the
    base tree's ``bound``, its slots the three documents: a capture's tuple of parts is not
    looked into): 9 held under a bound of 8 at the second round's first schedule."""
    st = LodestarState()
    names = [V1, V2, V3, "TP4_DataCenter_v4.xml", "TP4_DataCenter_v5.xml", V1]
    for round_ in range(3):
        st.onepager = None
        st.onepager_parts = ()
        for n, name in enumerate(names):
            data = _variant(name, 10 * round_ + n)
            if n == 0:
                drop(st, name, data)
                act(st, "mapping", lane=LANE, include=FLAG)
            else:
                assert drop(st, name, data, add=True).label
            assert _held(st) <= ls.MAX_HELD, (round_, n, _held(st))
        if round_ == 0:
            for slot, name in (("prior", V1), ("current", V2)):
                data = _variant(name, 90 + len(slot))
                la.perform(
                    st,
                    st.history,
                    "upload",
                    {"page": "compare", "kind": "list", "slot": slot},
                    max_bytes=20 << 20,
                    upload=(name, b""),
                    schedule=(sr.read_mspdi(data, name), ls.digest(data)),
                )
            assert _held(st) <= ls.MAX_HELD
    assert ls.MAX_HELD == 8
    live = [p.doc for p in st.onepager_parts] + [st.onepager_prior, st.onepager_current]
    assert all(d is not None and d.schedule is not None for d in live)
    at = lh.CONTENT.index("onepager_parts")
    while st.history.past:
        # the parts the step back restores keep every schedule their capture still held
        want = [p.doc.schedule is not None for p in st.history.past[-1].content[at]]
        assert st.history.undo(st)
        assert _held(st) <= ls.MAX_HELD
        assert [p.doc.schedule is not None for p in st.onepager_parts] == want
    while st.history.future:
        want = [p.doc.schedule is not None for p in st.history.future[0].content[at]]
        assert st.history.redo(st)
        assert _held(st) <= ls.MAX_HELD
        assert [p.doc.schedule is not None for p in st.onepager_parts] == want


def test_a_capture_past_the_bound_lets_its_parts_schedules_go_but_draws_the_same() -> None:
    """Captures past the eight keep their parts' documents — the same items — without their
    schedules: a part let go says so ("LODESTAR keeps at most 8 schedules …")."""
    st = several(V1, V2, V3)
    first = [p.doc.items for p in st.onepager_parts]
    for n in range(9):
        drop(st, "TP4_DataCenter_v4.xml", _variant("TP4_DataCenter_v4.xml", n))
    while st.history.undo(st):
        if ls.holds_parts(st) and len(st.onepager_parts) == 3:
            break
    assert [p.doc.items for p in st.onepager_parts] == first
    gone = [p.doc for p in st.onepager_parts if p.doc.schedule is None]
    assert gone and all(d.schedule_digest for d in gone)
    assert ls.not_held(gone[0]).startswith("Marco keeps at most 8 schedules")


def test_every_timeline_step_undoes_and_redoes_with_several_parts() -> None:
    """Load, fields, add, add, an Excel column, a title, a window, a link, a data date, remove,
    add again — each undone in turn gives the state before it, and each redone the state after
    it, parts and merged document together (one consistent Timeline at every step)."""
    st = LodestarState()
    states = [lh.capture(st)]
    steps = [
        lambda: drop(st, V1, fielded(V1, phase=True)),
        lambda: act(st, "mapping", lane=LANE, include=FLAG),
        lambda: drop(st, V2, fielded(V2, phase=True), add=True),
        lambda: drop(st, V3, fielded(V3, phase=True), add=True),
        lambda: act(st, "mapping", add=PHASE),
        lambda: act(st, "title", title="Programme"),
        lambda: act(st, "window", start="2026-01-01", end="2026-06-30"),
        lambda: act(
            st,
            "links",
            action="add",
            pred=st.onepager.items[0].key if st.onepager else "",
            succ=st.onepager.items[-1].key if st.onepager else "",
        ),
        lambda: act(st, "today", today="2026-04-01"),
        lambda: act(st, "parts", action="remove", part="2"),
        lambda: drop(st, V2, fielded(V2, phase=True), add=True),
    ]
    for step in steps:
        got = step()
        assert got.label is not None, got.toast
        states.append(lh.capture(st))

    def consistent() -> None:
        parts = st.onepager_parts
        if parts:
            assert ls.holds_parts(st) and st.onepager == ls.merge(parts)

    for want in reversed(states[:-1]):
        assert st.history.undo(st) is not None
        assert lh.capture(st) == want
        consistent()
    assert st.history.undo(st) is None
    for want in states[1:]:
        assert st.history.redo(st) is not None
        assert lh.capture(st) == want
        consistent()
    assert [p.ordinal for p in st.onepager_parts] == [1, 3, 4]


def test_a_replace_on_the_list_slot_drops_the_parts() -> None:
    """The list slot's own drop zone REPLACES what the Timeline draws, as it always did — a
    schedule or an Excel list — and the parts go with it (no schedule of theirs is held live)."""
    st = several(V1, V2, V3)
    drop(st, "TP4_DataCenter_v4.xml", fielded("TP4_DataCenter_v4.xml"))
    assert st.onepager_parts == () and st.onepager is not None and not st.onepager.files
    st = several(V1, V2)
    act(st, "clear")
    assert st.onepager is None and st.onepager_parts == ()
    assert st.history.past[-1].label == "Schedules cleared"


# ── the one-file Timeline is byte for byte what it was (the negative check) ─────────────────────

#: A ONE-FILE Timeline's exports, record and studio state, as the BASE tree (``ffdc0a2``, build
#: 2's integration head before item 9) writes them — DERIVED 2026-12-20 by builder B3 on a
#: ``git archive ffdc0a2`` of ``src`` with this file's :func:`_one_file_bytes` (sha256, 16 hex),
#: never computed here. The studio state is read with item 9's ONE new control taken off by name
#: (:func:`_without_add_control`: "Add another schedule" on a schedule whose fields are chosen).
#:
#: RE-PINNED for LODESTAR 2.8 (build 3, item 12 — class PAGE RE-HOMED): the rail's controls moved
#: into the menu bar and its panes (the studio's third region, ``bar``), and the side panel holds
#: only REQUIRED fields. The ``state`` digest is now the state's REST — every key, the MAIN region
#: whole, with item 12's one MAIN word ("The downloads in the File menu", :data:`ITEM12_MAIN`)
#: taken back BY NAME — MEASURED on the stage-1 tree (``028a859c``, where the old ``state`` pin
#: held with only rail controls taken off, so its rest is the base tree's) and EQUAL on this tree
#: for all eight; ``controls`` (NEW) pins the side panel and the menu bar byte for byte, measured
#: on this tree. The old ``state`` values are kept beside each, as was.
BASE_ONE_FILE: dict[str, dict[str, str]] = {
    "TP1_Library_Progressed.xml": {
        "pptx": "36bc70c0982dd457",
        "pdf": "4620851128f31cd3",
        "xlsx": "6d62e6b4e2c4b565",
        "record": "de6e62e8cb34bbe4",
        "state": "15b24984adfaff86",  # item 12: the REST; was "2ae85f2696821b04"
        "controls": "c9373457e3aff138",
    },
    "TP2_Bridge_4x10_Calendar.xml": {
        "pptx": "0582f69b6920bfd0",
        "pdf": "ed3469457da12e2a",
        "xlsx": "db553090a62f576c",
        "record": "e6cdb1093c6dfa4f",
        "state": "d1c5f5b1fe593509",  # item 12: the REST; was "1f384022ef847008"
        "controls": "bb2b5e56fbd3564e",
    },
    "TP3_Outage_DCMA_Seeded.xml": {
        "pptx": "82eff8968d87b544",
        "pdf": "16a43da1386c6dd1",
        "xlsx": "ca4d9de22fbccca8",
        "record": "550d09ea2a8b6ada",
        "state": "7d5ec90783722ac6",  # item 12: the REST; was "d741323bd3d6329f"
        "controls": "0e52015260024ff7",
    },
    "TP4_DataCenter_v1.xml": {
        "pptx": "ca36c382f4b6c524",
        "pdf": "f3f11fab82daf36a",
        "xlsx": "1eee43384091d6c2",
        "record": "d0318855736180ae",
        "state": "f50b35bc87510b0e",  # item 12: the REST; was "953027e3aa3541dc"
        "controls": "0e1553b0b9891450",
    },
    # ADDED 2026-12-20 by builder B3 (the relaunch): one more TP file and three golden ones, their
    # custom fields replaced in memory (:func:`_fixture_xml`) — derived the same way, on a
    # ``git archive ffdc0a2`` of ``src`` (TP1 to TP4 above were re-derived there too: identical)
    "TP5_LongSpan_Synthetic.xml": {
        "pptx": "da4cc347d6b105fc",
        "pdf": "62805e70f4126bdc",
        "xlsx": "2f123935386aa954",
        "record": "6dc8d15083346d5b",
        "state": "4a67b84a042bafd6",  # item 12: the REST; was "aa401a6d74cbb7c5"
        "controls": "0b3eee4c44914b8f",
    },
    "Hard_File.mspdi.xml": {
        "pptx": "015cb5095fed321d",
        "pdf": "5ec93f673f689e06",
        "xlsx": "1857992b6fe30790",
        "record": "6c059a985d727bd3",
        "state": "e2bba098633cdc1f",  # item 12: the REST; was "f6fcebdff0d4b847"
        "controls": "cdecb3f78a8cd8ed",
    },
    "EVM1.mspdi.xml": {
        "pptx": "a41bb2c89449b913",
        "pdf": "5d6d1ad8953a472d",
        "xlsx": "884b5b2c0c542ea2",
        "record": "6ef9be79808fee92",
        "state": "e8dc7ae294274c60",  # item 12: the REST; was "977635a0754c8b35"
        "controls": "cf64eb9781eb76ac",
    },
    "Project5.mspdi.xml": {
        "pptx": "daf03f7dca7de38e",
        "pdf": "481e83fafcb49f6d",
        "xlsx": "66e4628e5e2f97cd",
        "record": "530e84dbe6ecff8b",
        "state": "4fe0390e15560752",  # item 12: the REST; was "9463a2edb6f5a5e7"
        "controls": "e3a9af6f280ffc45",
    },
}


#: LODESTAR 2.8 (build 3, item 12): the one MAIN-region word it moves — the no-script line under
#: the slide named "4 · Take it with you", a rail section that is gone — ``(new, old)``.
ITEM12_MAIN = (
    "The downloads in the File menu are complete without it.",
    "The downloads under “4 · Take it with you” are complete without it.",
)


#: LODESTAR 2.8.1's NAMED moves on the menu bar (a swimlane's background, R-A192-14): a pane and a
#: Format entry of its own, and on 2.8.0's colours pane the name of WHAT it colours, one heading row
#: and the form's row class. ``(new, old, how often)`` — ``how often`` a count per slide with
#: swimlanes. Undone by name, so every pinned ``controls`` digest holds as it stood and any OTHER
#: byte that moves is still named.
GROUND_PANE = re.compile(
    r'<div class=ls-pane id=lsPaneGrounds role=region aria-label="Swimlane background colour">'
    r'(?:(?!<div class=ls-pane ).)*?<form action="/onepager(?:-compare)?/grounds" method=post '
    r'class="ls-form ls-lanes" id=lsGrounds>(?:(?!</form>).)*</form></section></div>',
    re.S,
)
GROUND_ENTRY = (
    '<a class=ls-menu-item href="#lsPaneGrounds" data-ls-pane=lsPaneGrounds>'
    "Swimlane background colour…</a>"
)
GROUND_WORDS = (
    (">Bar and milestone colour…</a>", ">Swimlane colours…</a>", 1),
    (' aria-label="Bar and milestone colour">', ' aria-label="Swimlane colours">', 1),
    ('aria-label="Close Bar and milestone colour"', 'aria-label="Close Swimlane colours"', 1),
    (">Bar and milestone colour</div>", ">Swimlane colours</div>", 1),
    ('class="ls-form ls-lanes" id=lsColours>', "class=ls-form id=lsColours>", 1),
    (
        "<div class=ls-fine>The colour of each swimlane&#x27;s bars and milestones, and of its "
        "left edge, on both pages and in every export. A swimlane&#x27;s light tint follows it."
        "</div><div class=ls-lanes-head><span>Swimlane</span><span>Bar and milestone colour</span>"
        "</div>",
        "<div class=ls-fine>Swimlane colours — the same on both pages and in every export.</div>",
        1,
    ),
    (">Default bar and milestone colours<", ">Default colours<", 1),
)


def without_grounds(bar: str) -> str:
    """The menu bar with :data:`GROUND_PANE`, :data:`GROUND_ENTRY` and :data:`GROUND_WORDS` undone
    — a page that draws no swimlane has neither pane, and none of them."""
    if "id=lsColours" not in bar:
        assert "ackground" not in bar and "milestone colour" not in bar
        return bar
    panes = GROUND_PANE.findall(bar)
    assert len(panes) == 1 and bar.count(GROUND_ENTRY) == 1, len(panes)
    lists = panes[0].count("<select name=")
    bar = GROUND_PANE.sub("", bar).replace(GROUND_ENTRY, "")
    # the pane taken off holds one list for each swimlane the colours pane names, no more
    assert lists == bar.count("<input type=hidden name=lane") > 0, lists
    for new, old, times in GROUND_WORDS:
        assert bar.count(new) == times and old not in bar, (new, bar.count(new))
        bar = bar.replace(new, old)
    form = re.search(r"id=lsColours>.*?</form>", bar, re.S)
    assert form is not None and form.group(0).count(">Apply</span>") == 1
    bar = bar.replace(
        form.group(0), form.group(0).replace(">Apply</span>", ">Apply colours</span>")
    )
    assert "ackground" not in bar, "a background word this module does not name"
    assert "milestone colour" not in bar, "a colour word this module does not name"
    return bar


#: ...and LODESTAR 2.10's pane of its own, Format ▸ Timescale, with its entry: there exactly where a
#: slide is drawn (the colours pane is the witness), whole, by its frame and its form.
TIMESCALE_PANE = re.compile(
    r'<div class=ls-pane id=lsPaneTimescale role=region aria-label="Timescale">'
    r'(?:(?!<div class=ls-pane ).)*?<form action="/onepager(?:-compare)?/timescale" method=post '
    r"class=ls-form id=lsTimescale>(?:(?!</form>).)*</form></section></div>",
    re.S,
)
TIMESCALE_ENTRY = (
    '<a class=ls-menu-item href="#lsPaneTimescale" data-ls-pane=lsPaneTimescale>Timescale…</a>'
)


def without_timescale(bar: str) -> str:
    """The menu bar with :data:`TIMESCALE_PANE` and :data:`TIMESCALE_ENTRY` taken off."""
    drawn = "id=lsColours" in bar
    assert bar.count(TIMESCALE_ENTRY) == drawn
    bar, taken = TIMESCALE_PANE.subn("", bar.replace(TIMESCALE_ENTRY, ""))
    assert taken == drawn and "imescale" not in bar, "a timescale control this does not name"
    return bar


#: ...and its one entry in Compare's Format menu (LODESTAR 2.8.1, "Pushed by / Why"): the whole
#: form, off, with the words it has for a pair that can be traced and for one that cannot.
PUSH_ENTRY = re.compile(
    r'<form action="/onepager-compare/push" method=post class=ls-menu-form>'
    r'<input type=hidden name=push value="on"><button type=submit class=ls-menu-item>'
    r"Show &quot;Pushed by / Why&quot;(?: \((?:needs two schedules|load both schedules again)\))?"
    r"</button></form>"
)


def without_push(bar: str, page: str) -> str:
    """The menu bar with :data:`PUSH_ENTRY` taken off — once on Compare, nowhere on a Timeline."""
    bar, taken = PUSH_ENTRY.subn("", bar)
    assert taken == (page == "compare"), (page, taken)
    assert "Pushed by" not in bar and "/push" not in bar, "a push control this does not name"
    return bar


#: ...and 2.10's other entry of the Format menu, "Hide % complete": the whole form, where the bars
#: drawn have a percent.
PERCENT_ENTRY = re.compile(
    r'<form action="/onepager(?:-compare)?/percent" method=post class=ls-menu-form>'
    r'<input type=hidden name=percent value="off"><button type=submit class=ls-menu-item>'
    r"Hide % complete</button></form>"
)


def without_percent(bar: str) -> str:
    """The menu bar with :data:`PERCENT_ENTRY` taken off; where it stands is
    ``test_lodestar_percent.py``'s."""
    bar, taken = PERCENT_ENTRY.subn("", bar)
    assert taken <= 1 and "/percent" not in bar, "a % complete control this does not name"
    return bar


_NAMED = "The number after {} name is the file's own % complete."
_BEFORE = "so LODESTAR cannot tell how much of the bar is done."
#: What 2.10 says of the % complete on a page, taken back by name (new -> old): the end of the two
#: sentences on a bar in progress that is not shaded, the help's two sentences, and the clause in
#: "How to read this" of a schedule's Compare.
PERCENT_WORDS = (
    *(
        (f"{why} {_NAMED.format(whose)}", _BEFORE)
        for why in ("so there is no date to shade to.", "so there is nothing to shade.")
        for whose in ("its", "each")
    ),
    (
        " A bar in progress, a summary's too, has the file's own <b>% complete</b> after its name. "
        "The two can differ: the shading ends at a date, and time in which the work stopped counts "
        "in it. “Hide % complete” in the Format menu takes both off the slide.",
        "",
    ),
    ("; a number after a name is the CURRENT schedule's own % complete", ""),
    ("; a number after a name is the % complete of a CURRENT schedule", ""),
)


def without_percent_words(text: str) -> str:
    """``text`` with :data:`PERCENT_WORDS` taken back, as written and as HTML escapes it."""
    for new, old in PERCENT_WORDS:
        text = text.replace(new, old).replace(new.replace("'", "&#x27;"), old)
    return text


#: What 2.10.1 says in the Restore box, taken back by name (new, old; lead note R-A197-2, ADR-0584):
#: the box promised a data date and a marking that do not always come back.
RESTORE_WORDS = (
    "the data date you set, logic links and risks — and lands on the page it came from. A file "
    "marked CUI marks both pages CUI; a file marked Unclassified leaves a page marked CUI as it "
    "is. An export",
    "data date, marking, logic links and risks — and lands on the page it came from. An export",
)


def without_restore_words(bar: str) -> str:
    """The menu bar with :data:`RESTORE_WORDS` taken back: they stand in it once."""
    new, old = RESTORE_WORDS
    assert bar.count(new) == 1 and old not in bar
    return bar.replace(new, old)


def without_the_new_name(state: dict[str, Any]) -> dict[str, Any]:
    """The studio state as it read while the program was LODESTAR (until ADR-0597): the name put
    back wherever the page says it. A pin read through this says "the name and nothing else"."""
    text = json.dumps(state, ensure_ascii=False)
    assert "Marco" in text and "LODESTAR" not in text
    named: dict[str, Any] = json.loads(text.replace("Marco", "LODESTAR"))
    return named


def item12_split(state: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """The studio state split by item 12's move (class PAGE RE-HOMED): its REST — every key, and
    the MAIN region with item 12's one word taken back by name — and its CONTROLS, the side panel
    and the menu bar (``rail`` and ``bar``) that item 12 re-homed. (Until item 12 the rail was
    read with item 9's "Add another schedule", item 11's colours form and item 8's "Added by hand"
    section taken off by name, ``_without_add_control``: those three now live in the bar.) The
    bar is read with LODESTAR 2.8.1's named moves undone (:func:`without_push`,
    :func:`without_grounds`), and 2.10's (:func:`without_timescale`, :func:`without_percent`), whose
    words of the % complete are taken back too (lead note: :func:`without_percent_words`), and
    2.10.1's of the Restore box (:func:`without_restore_words`). FIRST of all the program's name is
    put back (:func:`without_the_new_name`, ADR-0597)."""
    out = without_the_new_name(state)
    regions = out.pop("regions")
    new, old = ITEM12_MAIN
    main = without_percent_words(str(regions["main"]))
    assert main.count(new) <= 1 and old not in main
    out["notices"] = [
        {**n, "text": without_percent_words(n["text"])} if n.get("text") else n
        for n in out["notices"]
    ]
    rest = {**out, "regions": {"main": main.replace(new, old)}}
    bar = without_timescale(without_push(str(regions["bar"]), str(state["page"])))
    bar = without_restore_words(without_percent(bar))
    return rest, {"rail": str(regions["rail"]), "bar": without_grounds(bar)}


#: Verify F6 (lead A189's ruling, after the base tree): a bar in progress whose file stores a Stop
#: NOT AFTER its Start (EVM1's UID 17) is named in words of its own on the PAGE. The base tree
#: said "no Stop date" of it. Taken back to the base's words BY NAME (new -> old), page only —
#: so the one-file negative check still holds every other byte of the studio state to the base.
F6_WORDS = (
    (
        "in progress and the Stop date the file records for it is not after its Start",
        "in progress and the file records no Stop date for it",
    ),
    (
        "in progress, the file&#x27;s Stop date is not after its Start",
        "in progress, the file records no Stop date",
    ),
    (
        "in progress, the file's Stop date is not after its Start",
        "in progress, the file records no Stop date",
    ),
)


def _as_base_words(state: bytes) -> bytes:
    """The studio state with verify F6's page words taken back to the base tree's, by name."""
    text = state.decode("utf-8")
    for new, old in F6_WORDS:
        text = text.replace(new, old)
    return text.encode("utf-8")


def _one_file_bytes(name: str) -> dict[str, bytes]:
    """A one-file Timeline of ``name`` (its fields chosen, a Phase column, a link) — its three
    exports, its record and its studio state — as bytes."""
    st = one_file(name, fielded(name, phase=True), PHASE)
    doc = st.onepager
    assert doc is not None and len(doc.items) >= 2
    act(st, "links", action="add", pred=doc.items[0].key, succ=doc.items[1].key, kind="FS")
    out = _exports(st)
    out["record"] = sp.payload_bytes(sp.build_payload(st, "timeline", program=GEN))
    state = studio_state(st, lh.History(), "timeline", TODAY, TODAY)
    rest, controls = item12_split(state)
    out["state"] = _as_base_words(json.dumps(rest, sort_keys=True, ensure_ascii=False).encode())
    out["controls"] = _as_base_words(
        json.dumps(controls, sort_keys=True, ensure_ascii=False).encode("utf-8")
    )
    return out


def _digests(name: str) -> dict[str, str]:
    return {k: hashlib.sha256(v).hexdigest()[:16] for k, v in _one_file_bytes(name).items()}


ONE_FILES = (
    "TP1_Library_Progressed.xml",
    "TP2_Bridge_4x10_Calendar.xml",
    "TP3_Outage_DCMA_Seeded.xml",
    V1,
    "TP5_LongSpan_Synthetic.xml",
    *GOLDEN,
)


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("name", ONE_FILES)
def test_a_one_file_timeline_is_byte_for_byte_the_base_trees(name: str) -> None:
    """The NEGATIVE check: a one-file Timeline of eight tracked schedules writes the PowerPoint,
    the PDF, the workbook, the record and the studio state the base tree wrote, byte for byte
    (:data:`BASE_ONE_FILE`). Seen red on ``merge`` keying ONE part behind its ordinal (no
    one-part short cut, ``part_key`` prefixing ordinal 1) — through the path that removes the
    second file (:func:`test_one_file_back_from_two_is_the_one_file_timeline`) — and on the
    Schedule column written from the item's file for a one-file document (``it.file`` alone)."""
    assert _digests(name) == BASE_ONE_FILE[name]


@pytest.mark.usefixtures("tints_of_2_7", "as_2_8_1")
@pytest.mark.parametrize("name", ONE_FILES[:2])
def test_one_file_back_from_two_is_the_one_file_timeline(name: str) -> None:
    """A second file added, then removed: the Timeline is the one-file Timeline again — its
    exports and record byte for byte the base tree's."""
    st = one_file(name, fielded(name, phase=True), PHASE)
    drop(st, V1, fielded(V1, phase=True), add=True)
    act(st, "parts", action="remove", part="2")
    doc = st.onepager
    assert doc is not None and len(doc.items) >= 2
    act(st, "links", action="add", pred=doc.items[0].key, succ=doc.items[1].key, kind="FS")
    got = _exports(st)
    got["record"] = sp.payload_bytes(sp.build_payload(st, "timeline", program=GEN))
    digests = {k: hashlib.sha256(v).hexdigest()[:16] for k, v in got.items()}
    base = {k: v for k, v in BASE_ONE_FILE[name].items() if k not in ("state", "controls")}
    assert digests == base


# ── the server's doors ──────────────────────────────────────────────────────────────────────────


def test_the_doors_add_and_remove_through_the_real_routes() -> None:
    """Through the live server: the list slot's upload with ``add=1`` adds a schedule, the
    ``/onepager/parts`` form removes one, ``/api/parts`` too — and the XLSX export names each
    row's file."""
    import sys

    sys.path.insert(0, str(Path(__file__).parent))
    from lodestar_probe import multipart, request
    from schedule_page import Server

    srv = Server.start()
    try:
        srv.drop(V1, fielded(V1))
        srv.press("/onepager/mapping", {"lane": LANE, "include": FLAG})
        body, ctype = multipart({"add": "1"}, V2, fielded(V2))
        got = request(
            srv.port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)]
        )
        assert got.status == 303
        body, ctype = multipart({"add": "1"}, V3, fielded(V3))
        request(srv.port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)])
        assert srv.state.onepager is not None and srv.state.onepager.files == (V1, V2, V3)
        sheets = read_xlsx_numbered(srv.export("xlsx", "timeline"))
        items = next(rows for title, rows in sheets.items() if title.startswith("One-Pager items"))
        assert {cells[-1] for _n, cells in items[1:]} == {V1, V2, V3}
        assert srv.press("/onepager/parts", {"action": "remove", "part": "2"}) == "/onepager"
        assert srv.state.onepager.files == (V1, V3)
        state = srv.api("parts", page="timeline", action="remove", part="3")
        assert state["label"] == f"Schedule removed: {V3}" and not srv.state.onepager_parts
        assert srv.log()[-3:] == [
            f"Schedule added: {V3}",
            f"Schedule removed: {V2}",
            f"Schedule removed: {V3}",
        ]
        with zipfile.ZipFile(io.BytesIO(srv.export("pptx", "timeline"))) as zf:
            assert any(n.startswith("customXml/") for n in zf.namelist())
    finally:
        srv.close()
