"""LODESTAR 2.5.0, lane RS (lead rulings R-139 Q6, R-160; LAW 2): a slide RESTORED from a record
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

* R-160's default words, typed here from the ruling (:data:`SENTENCE`);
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
from test_lodestar_stopped_tasks import DRAWN_TOKEN, MAP, QUIET, plan_xml

from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.web import lodestar_schedule as ls
from schedule_forensics.web import lodestar_studio as studio

#: R-160's default words (the operator's to change at close-out), typed from the ruling.
SENTENCE = (
    "The shading on these bars comes from the file you restored, not from reading the schedule: "
    "LODESTAR cannot tell from a restored file whether work stopped before the Stop date. Load "
    "the .mpp to have it checked."
)
#: Pieces of it that no other sentence of the program says: never in an export, record or note.
PIECES = ("you restored", "cannot tell from a restored file", "to have it checked")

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


def _said_on_page(s: Server, page: str) -> int:
    """How often the served page (scripting off) says the sentence — and its boot state the same."""
    markup = s.page(page).text
    boot = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', markup, re.S)
    assert boot is not None
    state = json.loads(boot.group(1))
    in_state = sum(n["text"] == SENTENCE for n in state["notices"])
    shown = _visible(markup).count(SENTENCE)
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
def test_a_deck_that_lost_its_record_carries_no_done_part_and_says_nothing(
    s: Server, exports: tuple[Exports, dict[str, dict[str, float]]], record: str
) -> None:
    """A deck re-saved without its record is rebuilt from its shapes, which carry no finished part
    (the restore's own sentence names it as lost): no done part, nothing said."""
    made, _live = exports
    deck = without_record(made[record]["pptx"])
    s.drop("deck.pptx", deck, "x" if record == "compare" else "", kind="restore")
    doc = _drawn_doc(s, record)
    assert doc is not None and doc.schedule is None and doc.items and not _parts(doc)
    assert _said_on_page(s, record) == 0


@pytest.mark.parametrize("state", ["t-restored", "c-restored", "c-rebuilt", "c-prior-restored"])
def test_a_restored_schedule_record_with_no_done_part_says_nothing(state: str) -> None:
    """The page registry's restored states: schedules with no task in progress, so their records
    carry no done part — restored from their records, nothing is said."""
    s = built(state)
    page = "compare" if state.startswith("c-") else "timeline"
    for doc in (s.state.onepager, s.state.onepager_prior, s.state.onepager_current):
        assert doc is None or not _parts(doc)
    assert _said_on_page(s, page) == 0


def test_the_rule_reads_the_document_alone() -> None:
    """The four combinations, on one document of the silent plan (its done parts the live
    derivation's): only a document holding NO schedule and NO digest — a restore — with a done
    part answers yes. One holding its schedule never does, whatever its digest; one let go keeps
    its digest; one with no done part has nothing to say. (A document holding its schedule with no
    digest is not made by any route — every live document carries its upload's sha256 — so this is
    the one place that combination is judged.)"""
    live = ls.document(sr.read_mspdi(SILENT, "plan.xml"), MAP, source="plan.xml", digest="d")
    assert _parts(live)
    bare = dataclasses.replace(
        live, items=tuple(dataclasses.replace(it, done_part=None) for it in live.items)
    )
    assert not _parts(bare)
    cases = {
        "held, digest": live,
        "held, no digest": dataclasses.replace(live, schedule_digest=""),
        "let go": dataclasses.replace(live, schedule=None),
        "restored": dataclasses.replace(live, schedule=None, schedule_digest=""),
        "restored, no done part": dataclasses.replace(bare, schedule=None, schedule_digest=""),
    }
    said = {name: studio.restored_shading(doc) for name, doc in cases.items()}
    assert said == {
        "held, digest": False,
        "held, no digest": False,
        "let go": False,
        "restored": True,
        "restored, no done part": False,
    }
    assert studio.restored_shading(None) is False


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
#: the schedule, so none takes the sentence away (the shading is still the record's).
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
    assert _said_on_page(s, record) == 1
    scripted = json.loads(request(s.port, "GET", f"/api/state?page={record}").body)
    assert scripted["page"] == record and _said_in_state(scripted) == 1
