"""LODESTAR 2.9 (lead A193, R-A193-13), on the page of a slide RESTORED from a file: a record with
no split task may come from LODESTAR 2.8.1 or earlier, which never recorded a stop, so the page
says ONCE that a solid bar may hide one, and to load the schedule file to check. The sentence
replaced R-160's, below, about the SHADING of such a slide, and took its place, its doors and its
tests: what they hold — every door, both pages, both ways of serving, a reload, Swap, undo, the
settings, never in an export — holds of it. Three answers changed with the rule, each at its test
with a lead note: a deck that lost its record says it (its bars come back solid too), so does a
record with no done part, and a slide with no bar on it does not. New: it is asked of EACH list,
and never of one that has pieces.

WHAT FOLLOWS IS 2.5.0's REASON FOR THE SENTENCE THAT STOOD HERE.

LODESTAR 2.5.0, lane RS (lead rulings R-139 Q6, R-160; LAW 2): a slide RESTORED from a record
draws the shading the record carries, and LODESTAR cannot tell from a record which build wrote it —
one written before C', or with a converter that wrote no work records (the July class, R-132 /
R-135), shades bars across a stop exactly as a correct one shades its bars. So whenever the page
shows a document restored from a record that carries at least one done part, the PAGE says so, in
ONE sentence; the shading itself is not removed.

THE HOLE, measured red on the tree before this lane (RS-B's notes, QC-3; CONV-DESIGN M4): the
pre-C' archive (f258dcdc's tracked pyz) and the head archive fed the twin's conversion with every
work record removed each export 9 done parts; every one of their 18 exports restored here drew the
9 and the page said nothing.

The oracles, none of them the module's output:

* the ruling's words, typed here (:data:`SENTENCE`; R-160's until LODESTAR 2.9);
* the facts of construction: which slot was restored from a record and which was read from its
  file is what each test DID through the real routes; whether a record carries a done part is read
  off the restored document's items (the record's own twelfth cell, ``session_payload``'s reader)
  and, for the live documents that wrote them, off ``lodestar_schedule.document``'s items;
* on the committed twin, the four Unique IDs MS Project's own screen shows split (the operator's
  screenshot, R-80 / R-121): a July-class record of the twin carries a done part on each of them.

Every door: the Excel workbook, the PowerPoint's record, the PDF's record; through the Timeline's
and Compare's restore route; by the plain form (scripting off: the page as served) and by the
scripted fetch (the state the studio repaints from); a Timeline record and a Compare record.
"""

from __future__ import annotations

import dataclasses
import gzip
import html
import io
import json
import re
import zipfile
import zlib
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, multipart, request, upload
from schedule_page import PATH, Server, built, map_slot, without_record
from test_lodestar_stopped_tasks import (
    DRAWN_TOKEN,
    LATE,
    MAP,
    PLAN,
    QUIET,
    _at,
    _block,
    plan_xml,
)

from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio as studio

#: The sentence, typed from the brief of 2.9 (lead note: it WAS R-160's "The shading on these bars
#: comes from the file you restored, … Load the .mpp to have it checked.").
SENTENCE = (
    "This slide was restored from a file that may not say where work stopped (LODESTAR 2.8.1 and "
    "earlier never recorded it), so a solid bar may hide a stop. Load the schedule file to check."
)
#: ...and Compare's of the PRIOR alone, typed from ruling R-A193-25.
PRIOR_SENTENCE = (
    "The prior dates on this slide were restored from a file that may not say where work stopped, "
    "so a stop that looks new may not be. Load the prior schedule to check."
)
#: Pieces of them that no other sentence of the program says: never in an export, record or note.
PIECES = (
    "may not say where work stopped",
    "never recorded it",
    "may hide a stop",
    "a stop that looks new",
)

REPO = Path(__file__).resolve().parents[2]
TWIN_XML = REPO / "tests" / "fixtures" / "golden" / "ssi_uid152" / "Large_Test_File.mspdi.xml.gz"
#: The operator's fields on the twin: swimlane Text29, include Flag18 (SPL-V2's mapping).
TWIN_LANE, TWIN_FLAG = "ext:188744015", "ext:188743979"
#: The four bars MS Project draws split on the twin (the operator's screenshot, R-80).
SHOWN = (6997, 5541, 5540, 5543)

#: The plan with NO work records (what a converter that writes none gives for it): every task in
#: progress shades as before C' — a stop is invisible.
SILENT = plan_xml(QUIET)
ROUTES = {
    "timeline-route": "/onepager/restore/upload",
    "compare-route": "/onepager-compare/restore/upload",
}
DOORS = ("xlsx", "pptx", "pdf")


def _variant(n: int) -> bytes:
    """The silent plan as a file of its own digest (its project Name differs)."""
    return SILENT.replace(b"<Name>stopped</Name>", f"<Name>stopped {n}</Name>".encode())


def _parts(doc: Any) -> dict[str, float]:
    return {it.uid: it.done_part for it in doc.items if it.done_part is not None}


def _drawn_doc(s: Server, page: str) -> Any:
    return s.state.onepager_current if page == "compare" else s.state.onepager


# --- what the page says -------------------------------------------------------------------------


def _visible(markup: str) -> str:
    """The page as a reader sees it: no JSON block, no tags, entities read."""
    text = re.sub(r"<script\b.*?</script>", " ", markup, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def _said_on_page(s: Server, page: str, sentence: str = SENTENCE) -> int:
    """How often the served page (scripting off) says the sentence — and its boot state the same."""
    markup = s.page(page).text
    boot = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', markup, re.S)
    assert boot is not None
    state = json.loads(boot.group(1))
    in_state = sum(n["text"] == sentence for n in state["notices"])
    shown = _visible(markup).count(sentence)
    assert in_state == shown, (in_state, shown)  # the script boots from what the page shows
    return shown


def _said_in_state(state: dict[str, Any]) -> int:
    """How often a studio state (the scripted answer) says it — its notices, and the main region
    the studio repaints from, alike."""
    in_notices = sum(n["text"] == SENTENCE for n in state["notices"])
    region = _visible(state["regions"]["main"]).count(SENTENCE)
    assert in_notices == region, (in_notices, region)
    return in_notices


def _restore(
    s: Server, route: str, name: str, data: bytes, *, fetch: bool
) -> dict[str, Any] | None:
    body, ctype = multipart({}, name, data)
    headers = [("Content-Type", ctype)]
    if fetch:
        headers.append(("Accept", "application/json"))
    got = request(s.port, "POST", route, body=body, headers=headers, timeout=120)
    if fetch:
        assert got.status == 200, got.body[:300]
        state = json.loads(got.body)
        assert state["toast"]["status"] == "pass", state["toast"]
        return dict(state)
    assert got.status == 303, got.body[:300]
    return None


# --- the program's own exports, made once -------------------------------------------------------

Exports = dict[str, dict[str, bytes]]


@pytest.fixture(scope="module")
def exports() -> Iterator[tuple[Exports, dict[str, dict[str, float]]]]:
    """``{record: {format: bytes}}`` — the silent plan's Timeline and Compare slides, and two
    Excel lists' — with the done parts each live document carried when it was exported."""
    s = Server.start()
    try:
        s.drop("plan.xml", SILENT)
        map_slot(s, "list")
        s.drop("March.xml", SILENT, "prior")
        s.drop("April.xml", SILENT, "current")
        map_slot(s, "prior")
        map_slot(s, "current")
        live = {
            "timeline": _parts(s.state.onepager),
            "compare": _parts(s.state.onepager_current),
        }
        assert live["timeline"] and live["compare"]  # the silent plan shades its bars
        made = {
            page: {fmt: s.export(fmt, page) for fmt in DOORS} for page in ("timeline", "compare")
        }
    finally:
        s.close()
    t = Server.start()
    try:
        assert upload(t.port, "/onepager/upload", ROWS, "the list.xlsx").status == 303
        for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
            assert (
                upload(t.port, "/onepager-compare/upload", rows, f"{slot}.xlsx", slot=slot).status
                == 303
            )
        for page in ("timeline", "compare"):
            made[f"excel-{page}"] = {fmt: t.export(fmt, page) for fmt in DOORS}
    finally:
        t.close()
    yield made, live


@pytest.fixture
def s() -> Iterator[Server]:
    server = Server.start()
    try:
        yield server
    finally:
        server.close()


# --- every door says it -------------------------------------------------------------------------


@pytest.mark.parametrize("record", ["timeline", "compare"])
@pytest.mark.parametrize("fetch", [False, True], ids=["no-script", "scripted"])
@pytest.mark.parametrize("route", list(ROUTES))
@pytest.mark.parametrize("door", DOORS)
def test_every_door_says_where_a_restored_slides_shading_comes_from(
    s: Server,
    exports: tuple[Exports, dict[str, dict[str, float]]],
    door: str,
    route: str,
    fetch: bool,
    record: str,
) -> None:
    """A record carrying done parts, restored through any door: the shading comes back as the
    record wrote it (not removed) and the page says so ONCE — on the served page, and in the
    state the scripted route answers."""
    made, live = exports
    state = _restore(s, ROUTES[route], f"export.{door}", made[record][door], fetch=fetch)
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is None  # restored: no schedule held
    assert _parts(doc) == live[record]  # the record's shading, as written
    if state is not None:
        assert state["page"] == record and _said_in_state(state) == 1
    assert _said_on_page(s, record) == 1


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_july_class_deck_of_the_twin_says_it(s: Server, page: str) -> None:
    """The committed twin's conversion with every work record removed (a converter that writes
    none, R-135) shades the four bars MS Project shows split; its deck, restored, carries their
    done parts — and the page says where that shading comes from."""
    xml = re.sub(
        rb"<TimephasedData>.*?</TimephasedData>",
        b"",
        gzip.decompress(TWIN_XML.read_bytes()),
        flags=re.S,
    )
    if page == "compare":
        s.drop("Prior.xml", xml, "prior")
        s.drop("Current.xml", xml, "current")
        map_slot(s, "prior", lane=TWIN_LANE, include=TWIN_FLAG)
        map_slot(s, "current", lane=TWIN_LANE, include=TWIN_FLAG)
    else:
        s.drop("Large_Test_File.xml", xml)
        map_slot(s, "list", lane=TWIN_LANE, include=TWIN_FLAG)
    assert _said_on_page(s, page) == 0  # the schedule is held: LODESTAR read it itself
    deck = s.export("pptx", page)
    s.press(f"{PATH[page]}/clear", {})
    s.drop("export.pptx", deck, "current" if page == "compare" else "", kind="restore")
    doc = _drawn_doc(s, page)
    assert doc is not None and doc.schedule is None
    shaded = {int(uid) for uid in _parts(doc)}
    assert set(SHOWN) <= shaded, sorted(shaded)
    assert _said_on_page(s, page) == 1


# --- it lasts while the restored document is shown, and only then ------------------------------


@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_it_stays_on_a_reload_and_goes_when_the_file_is_read_again(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str
) -> None:
    """Not a one-shot sentence: two GETs both say it. Dropping the schedule's file into the same
    slot (the bars still shaded — now by LODESTAR's own reading) takes it away; undo brings the
    restored document back, and the sentence with it."""
    made, _live = exports
    s.drop("export.pptx", made[record]["pptx"], "x" if record == "compare" else "", kind="restore")
    assert _said_on_page(s, record) == 1
    assert _said_on_page(s, record) == 1  # a reload
    s.drop("again.xml", SILENT, "current" if record == "compare" else "")
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is not None and _parts(doc)  # read, mapped, shaded
    assert _said_on_page(s, record) == 0
    s.undo(record)
    assert _drawn_doc(s, record).schedule is None
    assert _said_on_page(s, record) == 1


def test_compare_says_it_for_the_slot_whose_shading_is_drawn(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]]
) -> None:
    """Compare shades the CURRENT bars only. A restored PRIOR beside a CURRENT read from its file
    draws LODESTAR's own reading — the sentence would be false, and is not said; Swap puts the
    restored document in CURRENT, whose shading is then the record's — said; Swap back — not."""
    made, _live = exports
    s.drop("export.pptx", made["compare"]["pptx"], "x", kind="restore")
    s.drop("April.xml", SILENT, "current")
    prior, current = s.state.onepager_prior, s.state.onepager_current
    assert prior is not None and prior.schedule is None and _parts(prior)
    assert current is not None and current.schedule is not None
    assert _said_on_page(s, "compare") == 0
    s.press("/onepager-compare/swap", {})
    assert s.state.onepager_current is prior
    assert _said_on_page(s, "compare") == 1
    s.press("/onepager-compare/swap", {})
    assert _said_on_page(s, "compare") == 0


# --- never where it would be false --------------------------------------------------------------


@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_a_schedule_read_from_its_file_never_says_it(s: Server, record: str) -> None:
    """The schedule itself, read and mapped — its bars shaded by LODESTAR's own reading."""
    if record == "compare":
        s.drop("March.xml", SILENT, "prior")
        s.drop("April.xml", SILENT, "current")
        map_slot(s, "prior")
        map_slot(s, "current")
    else:
        s.drop("plan.xml", SILENT)
        map_slot(s, "list")
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is not None and _parts(doc)
    assert _said_on_page(s, record) == 0


@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_a_schedule_let_go_past_the_memory_bound_never_says_it(s: Server, record: str) -> None:
    """MAX_HELD + 1 schedules (one past the bound: nine since LODESTAR 2.7, item 9), then undo
    back to the first: its schedule was let go
    (``schedule`` None, its digest kept) — it was READ, never restored: nothing is said."""
    slot = "current" if record == "compare" else ""
    if record == "compare":
        s.drop("March.xml", SILENT, "prior")
        map_slot(s, "prior")
    # MOVED BY NAME (LODESTAR 2.7, item 9, A188): the bound keeps EIGHT; nine is one past it
    for n in range(1, ls.MAX_HELD + 2):
        s.drop(f"plan{n}.xml", _variant(n), slot)
        if n == 1:
            map_slot(s, "current" if record == "compare" else "list")
    for _ in range(2 * ls.MAX_HELD + 4):
        doc = _drawn_doc(s, record)
        if doc is not None and doc.source == "plan1.xml":
            break
        s.undo(record)
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.source == "plan1.xml"
    assert doc.schedule is None and doc.schedule_digest, "the bound let no schedule go"
    assert _parts(doc)  # it shades bars — LODESTAR's own reading of plan1.xml
    assert _said_on_page(s, record) == 0


@pytest.mark.parametrize("door", DOORS)
@pytest.mark.parametrize("record", ["excel-timeline", "excel-compare"])
def test_a_restored_list_carries_no_done_part_and_says_nothing(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str, door: str
) -> None:
    """An Excel list's record carries no done part: restored, nothing is said."""
    made, _live = exports
    page = record.split("-")[1]
    s.drop(f"export.{door}", made[record][door], "x" if page == "compare" else "", kind="restore")
    doc = _drawn_doc(s, page)
    assert doc is not None and doc.items and not _parts(doc)
    assert _said_on_page(s, page) == 0


@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_a_deck_that_lost_its_record_carries_no_done_part_and_says_it(  # lead note: WAS "nothing"
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str
) -> None:
    """A deck re-saved without its record is rebuilt from its shapes, which carry no finished part
    (the restore's own sentence names it as lost). Lead note: until LODESTAR 2.9 the page then said
    nothing, there being no shading to speak of; but its split bars come back solid."""
    made, _live = exports
    deck = without_record(made[record]["pptx"])
    s.drop("deck.pptx", deck, "x" if record == "compare" else "", kind="restore")
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is None and doc.items and not _parts(doc)
    assert _said_on_page(s, record) == 1  # lead note: WAS 0


@pytest.mark.parametrize("state", ["t-restored", "c-restored", "c-rebuilt", "c-prior-restored"])
def test_a_restored_schedule_record_with_no_done_part_says_it_too(state: str) -> None:
    """The page registry's restored states: schedules with no task in progress, so their records
    carry no done part. Lead note: that was why nothing was said (WAS 0 in all four); since
    LODESTAR 2.9 the question is where work stopped, and a bar with no shading can hide a stop as
    well. ``c-prior-restored`` still says nothing: its CURRENT was read from its file."""
    s = built(state)
    page = "compare" if state.startswith("c-") else "timeline"
    for doc in (s.state.onepager, s.state.onepager_prior, s.state.onepager_current):
        assert doc is None or not _parts(doc)
    assert _said_on_page(s, page) == (0 if state == "c-prior-restored" else 1)


def test_the_rule_reads_the_document_alone() -> None:
    """The combinations, on one document of the silent plan: only a schedule's document holding NO
    schedule and NO digest — a restore — with no pieces and a bar ON THE SLIDE answers yes. One
    holding its schedule never does, whatever its digest; one let go keeps its digest; an Excel
    list's is no schedule's; one that says where one task stopped says it of all. Lead note: "no
    done part" answers yes since LODESTAR 2.9 (WAS no: the sentence was about shading). (A document
    holding its schedule with no digest is not made by any route — every live document carries its
    upload's sha256 — so this is the one place that combination is judged.)"""
    live = ls.document(sr.read_mspdi(SILENT, "plan.xml"), MAP, source="plan.xml", digest="d")
    assert _parts(live)
    bare = dataclasses.replace(
        live, items=tuple(dataclasses.replace(it, done_part=None) for it in live.items)
    )
    assert not _parts(bare)
    lost = dataclasses.replace(live, schedule=None, schedule_digest="")
    first, *rest = live.items
    split = dataclasses.replace(
        first, pieces=((first.start, first.start), (first.finish, first.finish))
    )
    diamonds = tuple(dataclasses.replace(it, shape="milestone") for it in live.items)
    every = {it.key for it in live.items}
    cases = {
        "held, digest": live,
        "held, no digest": dataclasses.replace(live, schedule_digest=""),
        "let go": dataclasses.replace(live, schedule=None),
        "restored": lost,
        "restored, no done part": dataclasses.replace(bare, schedule=None, schedule_digest=""),
        "restored, one task split": dataclasses.replace(lost, items=(split, *rest)),
        "restored, milestones alone": dataclasses.replace(lost, items=diamonds),
        "an Excel list": dataclasses.replace(lost, derived=""),
    }
    said = {name: studio.stops_unrecorded(doc, every) for name, doc in cases.items()}
    assert said == {
        "held, digest": False,
        "held, no digest": False,
        "let go": False,
        "restored": True,
        "restored, no done part": True,
        "restored, one task split": False,
        "restored, milestones alone": False,
        "an Excel list": False,
    }
    assert studio.stops_unrecorded(None, every) is False
    assert studio.stops_unrecorded(lost, set()) is False  # no bar of it is on the slide
    assert studio.stops_unrecorded(lost, {first.key}) is True


# --- LODESTAR 2.9: a list that says where work stopped, and one beside it that may not -----------

#: The same plan WITH its work records: tasks 1, 2, 3, 4 and 12 are split.
SPLIT = plan_xml()


@pytest.fixture(scope="module")
def split_exports() -> Iterator[Exports]:
    """The split plan's Timeline and Compare, in every format: format 8."""
    s = Server.start()
    try:
        s.drop("plan.xml", SPLIT)
        map_slot(s, "list")
        for slot, name in (("prior", "March.xml"), ("current", "April.xml")):
            s.drop(name, SPLIT, slot)
            map_slot(s, slot)
        made = {p: {fmt: s.export(fmt, p) for fmt in DOORS} for p in ("timeline", "compare")}
    finally:
        s.close()
    yield made


@pytest.mark.parametrize("door", DOORS)
@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_a_file_that_says_where_work_stopped_is_not_doubted(
    s: Server, split_exports: Exports, record: str, door: str
) -> None:
    """Restored through any door the list has its pieces, and nothing is said. The same deck with
    its record gone has none: said."""
    slot = "x" if record == "compare" else ""
    s.drop(f"export.{door}", split_exports[record][door], slot, kind="restore")
    doc = _drawn_doc(s, record)
    assert (
        doc is not None and doc.schedule is None and sum(bool(it.pieces) for it in doc.items) == 5
    )
    assert _said_on_page(s, record) == 0
    if door == "pptx":
        s.drop("deck.pptx", without_record(split_exports[record][door]), slot, kind="restore")
        assert not any(it.pieces for it in _drawn_doc(s, record).items)
        assert _said_on_page(s, record) == 1


def test_a_list_with_pieces_does_not_speak_for_the_list_beside_it(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], split_exports: Exports
) -> None:
    """The plan's attack: "say it when NO list has pieces" was silent for a list restored from an
    old file beside one that has them. A Timeline of two schedules, the first restored from a file
    of its own that records no stop, the second read here WITH stops; and a Compare whose PRIOR is
    read with stops and whose CURRENT is the old file's. Said on both — and not with the sides of
    the Compare the other way round, whose bars are the live schedule's."""
    made, _live = exports
    s.drop("export.pptx", made["timeline"]["pptx"], kind="restore")
    body, ctype = multipart({"add": "1"}, "second.xml", SPLIT)
    got = request(
        s.port, "POST", "/onepager/upload", body=body, headers=[("Content-Type", ctype)], timeout=60
    )
    assert got.status == 303
    old, new = ls.timeline_parts(s.state)
    assert old.doc.schedule is None and not any(it.pieces for it in old.doc.items)
    assert new.doc.schedule is not None and any(it.pieces for it in new.doc.items)
    assert _said_on_page(s, "timeline") == 1
    s.drop("export.pptx", made["compare"]["pptx"], "x", kind="restore")
    s.drop("April.xml", SPLIT, "prior")
    prior, current = s.state.onepager_prior, s.state.onepager_current
    assert prior is not None and any(it.pieces for it in prior.items) and prior.schedule
    assert current is not None and not any(it.pieces for it in current.items)
    assert _said_on_page(s, "compare") == 1
    s.press("/onepager-compare/swap", {})
    assert _said_on_page(s, "compare") == 0


# --- LODESTAR 2.9: the PRIOR of a Compare, drawn beside stops the CURRENT has (R-A193-25) --------


def _moved(*uids: int) -> dict[int, Any]:
    """The plan with the tasks ``uids`` nine weeks later, their stop with them."""
    later = tuple(
        _block(kind, _at(a + LATE), _at(b + LATE, "17:00"))
        for kind, a, b in ((2, 3, 7), (1, 17, 21))
    )
    stop = _at(12 + LATE, "17:00")
    return {
        u: (n, 50, stop, later, f) if u in uids else (n, p, s, b, f)
        for u, (n, p, s, b, f) in PLAN.items()
    }


def _beside(s: Server, prior: bytes, current: bytes, *, kind: str = "restore") -> tuple[int, int]:
    """PRIOR put in its slot (a restored deck's, or ``kind`` "": the file read), CURRENT read from
    its file: how often the page says CURRENT's sentence, and PRIOR's."""
    s.drop("export.pptx" if kind else "March.xml", prior, "prior", kind=kind)
    if not kind:
        map_slot(s, "prior")
    s.drop("April.xml", current, "current")
    map_slot(s, "current")
    return _said_on_page(s, "compare"), _said_on_page(s, "compare", PRIOR_SENTENCE)


#: What CURRENT is beside a PRIOR restored from a file that records no stop -> whether the page
#: says PRIOR's sentence.
BESIDE = {
    # its outline whole in March, the CURRENT bar in two pieces in May: the stop looks new
    "a task moved": (plan_xml(_moved(1), frozenset({1})), 1),
    # a REMOVED task: its outline is all there is of it
    "a task removed": (plan_xml({u: t for u, t in PLAN.items() if u != 7}), 1),
    # every bar where it was: each drawn once, at its CURRENT dates, and nothing of PRIOR's is there
    "nothing moved": (SPLIT, 0),
}


@pytest.mark.parametrize("which", list(BESIDE))
def test_a_restored_prior_beside_a_schedule_read_here_is_doubted_where_it_is_drawn(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], which: str
) -> None:
    """The first verifier's V1-7. PRIOR restored from a file that says nothing of stops, CURRENT
    read here with stops: PRIOR's own sentence, once, where a bar of PRIOR's is on the slide. Swap
    makes it the CURRENT's: that sentence then, and not both. Red until R-A193-25: nothing."""
    made, _live = exports
    current, want = BESIDE[which]
    assert _beside(s, made["compare"]["pptx"], current) == (0, want)
    prior, now = s.state.onepager_prior, s.state.onepager_current
    assert prior is not None and prior.schedule is None and not any(i.pieces for i in prior.items)
    assert now is not None and now.schedule is not None and any(i.pieces for i in now.items)
    s.press("/onepager-compare/swap", {})
    assert (_said_on_page(s, "compare"), _said_on_page(s, "compare", PRIOR_SENTENCE)) == (1, 0)


def test_the_prior_is_not_doubted_where_its_bars_are_off_the_slide(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]]
) -> None:
    """A window of May: the CURRENT bar alone is there. One of the spring: both, and said."""
    made, _live = exports
    current = plan_xml(_moved(1), frozenset({1}))
    assert _beside(s, made["compare"]["pptx"], current) == (0, 1)
    for start, end, want in (("2025-04-20", "2025-06-30", 0), ("2025-03-01", "2025-06-30", 1)):
        s.press("/onepager-compare/window", {"start": start, "end": end, "action": "apply"})
        assert s.state.onepager_compare_window is not None
        assert _said_on_page(s, "compare", PRIOR_SENTENCE) == want, start


@pytest.mark.parametrize("prior", ["read", "restored with its stops", "let go", "an Excel list"])
def test_a_prior_that_says_where_work_stopped_is_not_doubted(
    s: Server,
    exports: tuple[Exports, dict[str, dict[str, float]]],
    split_exports: Exports,
    prior: str,
) -> None:
    """The same slide, a bar of PRIOR's on it, with a PRIOR read from its file (with no stop),
    restored with its pieces, let go by the session (it WAS read), or an Excel list's."""
    made, _live = exports
    current = plan_xml(_moved(1), frozenset({1}))
    if prior == "read":
        assert _beside(s, SILENT, current, kind="") == (0, 0)
    elif prior == "restored with its stops":
        assert _beside(s, split_exports["compare"]["pptx"], current) == (0, 0)
    else:
        assert _beside(s, made["compare"]["pptx"], current) == (0, 1)
        change = {"schedule_digest": "d"} if prior == "let go" else {"derived": ""}
        s.state.onepager_prior = dataclasses.replace(s.state.onepager_prior, **change)  # type: ignore[type-var]
        said = _said_on_page(s, "compare"), _said_on_page(s, "compare", PRIOR_SENTENCE)
        assert said == (0, 0)


def test_two_restored_sides_make_one_notice(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]]
) -> None:
    """Both sides from files that say nothing of stops, a bar moved between them: the one sentence
    of the whole slide, never two. No stop is drawn, so none looks new."""
    s.drop("March.xml", SILENT, "prior")
    quiet = {u: (*t[:3], (), t[4]) for u, t in _moved(1).items()}
    s.drop("April.xml", plan_xml(quiet, frozenset({1})), "current")
    map_slot(s, "prior")
    map_slot(s, "current")
    deck = s.export("pptx", "compare")
    s.press("/onepager-compare/clear", {})
    s.drop("export.pptx", deck, "x", kind="restore")
    assert (_said_on_page(s, "compare"), _said_on_page(s, "compare", PRIOR_SENTENCE)) == (1, 0)
    assert s.page("compare").text.count('data-notice="restored-stops"') == 1


def test_a_restored_current_whose_bars_are_off_the_slide_is_not_doubted(s: Server) -> None:
    """V3-5 (ADR-0582 §9): both sides restored from files that say nothing of stops, every CURRENT
    bar in May, a window of March: "a solid bar may hide a stop" with no solid bar on the slide. The
    outlines are PRIOR's, and its own sentence is the true one. Red until LODESTAR 2.10.0."""
    s.drop("March.xml", SILENT, "prior")
    s.drop("April.xml", plan_xml(QUIET, frozenset(QUIET)), "current")
    map_slot(s, "prior")
    map_slot(s, "current")
    deck = s.export("pptx", "compare")
    s.press("/onepager-compare/clear", {})
    s.drop("export.pptx", deck, "x", kind="restore")
    for start, end, want in (
        ("2025-03-01", "2025-06-30", (1, 0)),
        ("2025-03-01", "2025-03-31", (0, 1)),
        ("2025-05-01", "2025-05-31", (1, 0)),
    ):
        s.press("/onepager-compare/window", {"start": start, "end": end, "action": "apply"})
        assert s.state.onepager_compare_window is not None
        said = _said_on_page(s, "compare"), _said_on_page(s, "compare", PRIOR_SENTENCE)
        assert said == want, start


def test_a_prior_milestone_that_moved_hides_no_stop(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]]
) -> None:
    """The only thing of PRIOR's on the slide is a diamond: nothing is said."""
    made, _live = exports
    current = plan_xml(_moved(1), frozenset({1}))
    assert _beside(s, made["compare"]["pptx"], current) == (0, 1)
    prior = s.state.onepager_prior
    assert prior is not None
    diamond = [
        dataclasses.replace(it, shape="milestone") if it.uid == "1" else it for it in prior.items
    ]
    s.state.onepager_prior = dataclasses.replace(prior, items=tuple(diamond))
    assert _said_on_page(s, "compare", PRIOR_SENTENCE) == 0


# --- page only ----------------------------------------------------------------------------------


def _members(blob: bytes) -> bytes:
    """Every byte an export carries that a reader could find words in: a package's members, or
    a PDF with each of its streams inflated."""
    if blob[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            return b"\n".join(z.read(name) for name in z.namelist())
    out = [blob]
    for raw in re.findall(rb"stream\r?\n(.*?)\r?\nendstream", blob, re.S):
        try:
            out.append(zlib.decompress(raw))
        except zlib.error:
            out.append(raw)
    return b"\n".join(out)


@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_the_sentence_never_leaves_the_page(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str
) -> None:
    """While the page says it: no export (each member, each PDF stream inflated) — the record
    inside each included — no document note, no repr, and neither the slide's layout nor its pages
    in the page's state carry a word of it; the state's notices do (the positive control)."""
    made, _live = exports
    s.drop("export.pdf", made[record]["pdf"], "x" if record == "compare" else "", kind="restore")
    assert _said_on_page(s, record) == 1
    for fmt in DOORS:
        text = _members(s.export(fmt, record))
        assert DRAWN_TOKEN.encode() in text, fmt  # the grep sees the slide's words
        assert [p for p in PIECES if p.encode() in text] == [], fmt
    for doc in (s.state.onepager, s.state.onepager_prior, s.state.onepager_current):
        if doc is not None:
            assert not [n for n in doc.notes if any(p in n for p in PIECES)]
            assert not [p for p in PIECES if p in repr(doc)]
    got = request(
        s.port,
        "POST",
        "/api/title",
        body=json.dumps({"page": record, "title": ""}).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=60,
    )
    assert got.status == 200
    state = json.loads(got.body)
    assert _said_in_state(state) == 1
    for key in ("layout", "pages"):
        blob = json.dumps(state.get(key))
        assert [p for p in PIECES if p in blob] == [], key
    if record == "compare":  # ...and PRIOR's own sentence, no more than the other
        assert _beside(s, made[record]["pptx"], BESIDE["a task moved"][0]) == (0, 1)
        for fmt in DOORS:
            text = _members(s.export(fmt, record))
            assert DRAWN_TOKEN.encode() in text, fmt
            assert [p for p in PIECES if p.encode() in text] == [], fmt


# --- loop 1 (RS-V1's V6 / V7 / V11): the page that does not hold it, and the page's own settings -


def test_each_page_says_it_only_for_the_document_it_draws(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]]
) -> None:
    """Both pages at once, one holding a RESTORED record and the other a schedule READ from its
    file (both shading bars): only the page drawing the restored document says it — the other
    page's bars are LODESTAR's own reading, and the sentence there would be false. Both ways
    round, so a rule that looked at the other page's document (or at either) cannot pass."""
    made, _live = exports
    # Timeline read from its file; Compare restored from its record
    s.drop("plan.xml", SILENT)
    map_slot(s, "list")
    s.drop("export.pptx", made["compare"]["pptx"], "x", kind="restore")
    timeline, compare = s.state.onepager, s.state.onepager_current
    assert timeline is not None and timeline.schedule is not None and _parts(timeline)
    assert compare is not None and compare.schedule is None and _parts(compare)
    assert _said_on_page(s, "timeline") == 0
    assert _said_on_page(s, "compare") == 1
    # and the other way: the Timeline restored, Compare's slots read from their files
    s.drop("export.pptx", made["timeline"]["pptx"], kind="restore")
    s.drop("March.xml", SILENT, "prior")
    s.drop("April.xml", SILENT, "current")
    map_slot(s, "prior")
    map_slot(s, "current")
    timeline, compare = s.state.onepager, s.state.onepager_current
    assert timeline is not None and timeline.schedule is None and _parts(timeline)
    assert compare is not None and compare.schedule is not None and _parts(compare)
    assert _said_on_page(s, "timeline") == 1
    assert _said_on_page(s, "compare") == 0


#: The settings a reader makes on a restored slide: a date window wide enough to draw its bars, a
#: window that leaves every bar off, a typed data date, a changed title. None of them is reading
#: the schedule, so none takes the sentence away — but the empty window, which leaves no bar to
#: doubt (lead note: until LODESTAR 2.9 it was said over an empty slide too).
SETTINGS = {
    "window": ("window", {"start": "2000-01-01", "end": "2099-12-31", "action": "apply"}),
    "window-empty": ("window", {"start": "1990-01-01", "end": "1990-01-31", "action": "apply"}),
    "data-date": ("today", {"today": "2025-03-01", "action": "apply"}),
    "title": ("title", {"title": "A title of my own"}),
}


@pytest.mark.parametrize("setting", list(SETTINGS))
@pytest.mark.parametrize("record", ["timeline", "compare"])
def test_a_setting_made_after_a_restore_keeps_the_sentence(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str, setting: str
) -> None:
    """The restored document is still the one shown after the reader picks a date window, types a
    data date or retitles the slide: the page still says where its shading comes from, once —
    on the served page, and in the state the scripted route answers (``GET /api/state``, read
    here: RS-1, R-162 N1, whose first words claimed that read and made only the page's). A title
    set is READ BACK, on the state and on the page (RS-2, R-162 N2: the case passed whether or
    not the title was taken)."""
    made, live = exports
    s.drop("export.pptx", made[record]["pptx"], "x" if record == "compare" else "", kind="restore")
    assert _said_on_page(s, record) == 1
    action, fields = SETTINGS[setting]
    s.press(f"{PATH[record]}/{action}", fields)
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is None and _parts(doc) == live[record]
    if action == "window":
        win = s.state.onepager_compare_window if record == "compare" else s.state.onepager_window
        assert win is not None  # the window was taken
    if action == "today":
        assert s.state.onepager_today is not None  # the data date was taken
    if action == "title":
        held = s.state.onepager_compare_title if record == "compare" else s.state.onepager_title
        assert held == fields["title"], held  # the title was taken...
        assert fields["title"] in s.page(record).text  # ...and is the one the page shows
    want = 0 if setting == "window-empty" else 1
    assert _said_on_page(s, record) == want
    scripted = json.loads(request(s.port, "GET", f"/api/state?page={record}").body)
    assert scripted["page"] == record and _said_in_state(scripted) == want
