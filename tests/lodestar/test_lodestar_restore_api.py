"""The risk register and the restore of an export, driven over real HTTP (ADR-0544).

Operator (2026-10-01): a risk register dropped beside the list, drawn on both slides; and "take
any export and reimport that file into the program and have it recreate the OnePager", links
included, on both pages. Each check here runs against the live standalone server: a register
upload, its clear and undo, a restore from each of the three exports (PowerPoint, Excel, PDF)
of each page, the refusals (an export on a list slot, a register on a list slot, a browser-like
PDF, a workbook that is a plain list), and the one-door property (the form route and the JSON
route leave the same state). Mutation twins break the product in memory and show the SAME
checker going red by name.
"""

from __future__ import annotations

import datetime as dt
import json
import socketserver
import threading
from collections.abc import Callable, Iterator
from dataclasses import dataclass, replace
from pathlib import Path

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, Reply, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web import lodestar_schedule as ls
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 1)
JSON_CT = ("Content-Type", "application/json")
RISK_ROWS: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Risk", "Potential impact", "Probability", "Date of occurrence"),
    ("Alpha", "Vendor part late", "30 d", "High", "3/10/2027"),
    ("Beta", "Range unavailable", "2 wk", "Medium", "6/1/2027"),
    ("Gamma", "Funding gap", "a quarter", "Low", "4/1/2027"),
)


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState
    thread: threading.Thread

    @property
    def port(self) -> int:
        return int(self.server.server_port)


@pytest.fixture
def live() -> Iterator[Live]:
    st = LodestarState()
    srv = LodestarServer(0, st, TODAY)
    thread = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    thread.start()
    try:
        yield Live(srv, st, thread)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _api(live: Live, name: str, **body: object) -> dict[str, object]:
    got = request(
        live.port, "POST", f"/api/{name}", body=json.dumps(body).encode(), headers=[JSON_CT]
    )
    assert got.status == 200, (name, got.status, got.text[:200])
    return dict(json.loads(got.body))


def _state(live: Live, page: str) -> dict[str, object]:
    return dict(json.loads(request(live.port, "GET", f"/api/state?page={page}").body))


def _drop(live: Live, path: str, name: str, data: bytes, **fields: str) -> Reply:
    body, ctype = multipart(fields, name, data)
    return request(
        live.port,
        "POST",
        path,
        body=body,
        headers=[("Content-Type", ctype), ("Accept", "application/json")],
    )


def _load_timeline(live: Live) -> None:
    assert upload(live.port, "/onepager/upload", ROWS, "Program list.xlsx").status == 303


def _load_compare(live: Live) -> None:
    for slot, rows, name in (("prior", PRIOR_ROWS, "March.xlsx"), ("current", ROWS, "April.xlsx")):
        assert upload(live.port, "/onepager-compare/upload", rows, name, slot=slot).status == 303


def _links(live: Live, page: str, path: str, n: int = 2) -> None:
    keys = [x["key"] for x in _state(live, page)["linkable"]]  # type: ignore[index]
    for i in range(n):
        got = _api(
            live, "links", page=page, action="add", pred=keys[i], succ=keys[i + 1], kind="FS"
        )
        assert got["label"], got.get("toast")


# ── the register ──────────────────────────────────────────────────────────────────────────────


def test_a_register_dropped_on_the_risks_slot_draws_on_both_slides_and_undoes(live: Live) -> None:
    _load_timeline(live)
    _load_compare(live)
    got = _drop(live, "/onepager/risks/upload", "risks.xlsx", twin_xlsx(RISK_ROWS))
    assert got.status == 200
    st = json.loads(got.body)
    assert st["label"] == "Risks loaded: risks.xlsx" and st["loaded"]["risks"] is True
    assert "3 risk(s)" in st["toast"]["text"]
    for page in ("timeline", "compare"):
        lay = _state(live, page)["layout"]
        risks = [p for p in lay["items"] if p["kind"] == "risk"]  # type: ignore[index]
        assert len(risks) == 3 and {p["prob"] for p in risks} == {"high", "medium", "low"}
        assert all(p["label"].startswith("RISK · ") for p in risks)
        kinds = [e["kind"] for e in lay["legend"]]  # type: ignore[index]
        assert [k for k in kinds if k.startswith("risk-")] == [
            "risk-high",
            "risk-medium",
            "risk-low",
        ]
        assert any(h["label"] == "RISKS" and h["value"] == "3" for h in _state(live, page)["hud"])  # type: ignore[union-attr]
    # Gamma is a band of its own, named
    notes = [n for n in _state(live, "timeline")["notices"] if n["key"] == "assumed"]  # type: ignore[index]
    assert any("Gamma" in item for n in notes for item in n["items"])
    undone = _api(live, "undo", page="timeline")
    assert undone["loaded"]["risks"] is False and not any(  # type: ignore[index]
        p["kind"] == "risk"
        for p in undone["layout"]["items"]  # type: ignore[index]
    )
    redone = _api(live, "redo", page="timeline")
    assert redone["loaded"]["risks"] is True  # type: ignore[index]
    cleared = _api(live, "risks", page="timeline", action="clear")
    assert cleared["label"] == "Risks cleared" and cleared["loaded"]["risks"] is False  # type: ignore[index]


def test_a_register_dropped_on_a_list_slot_is_refused_by_name_and_the_list_stays(
    live: Live,
) -> None:
    _load_timeline(live)
    before = live.state.onepager
    got = _drop(live, "/onepager/upload", "risks.xlsx", twin_xlsx(RISK_ROWS))
    assert got.status == 200 and live.state.onepager is before
    assert "risk register" in json.loads(got.body)["toast"]["text"]


def test_the_risk_template_is_served_and_reads_back_as_a_register(live: Live) -> None:
    got = request(live.port, "GET", "/export/xlsx/risks-template")
    assert got.status == 200 and got.headers.get("content-disposition", "").startswith("attachment")
    dropped = _drop(live, "/onepager/risks/upload", "risk-register-template.xlsx", got.body)
    assert dropped.status == 200 and json.loads(dropped.body)["loaded"]["risks"] is True


# ── restore, three exports by two pages ────────────────────────────────────────────────────────


def _exported(live: Live, fmt: str, stem: str) -> bytes:
    got = request(live.port, "GET", f"/export/{fmt}/{stem}")
    assert got.status == 200, (fmt, stem, got.status)
    return got.body


@pytest.mark.parametrize("fmt", ["pptx", "xlsx", "pdf"])
def test_a_timeline_export_restores_the_slide_its_links_and_its_risks(live: Live, fmt: str) -> None:
    _load_timeline(live)
    _api(live, "title", page="timeline", title="Q1 review")
    _api(live, "window", page="timeline", action="apply", start="2027-01-01", end="2027-12-31")
    _api(live, "today", page="timeline", action="apply", today="2027-03-01")
    _api(live, "marking", page="timeline", marking="unclassified")
    _links(live, "timeline", "/onepager/links")
    assert _drop(live, "/onepager/risks/upload", "risks.xlsx", twin_xlsx(RISK_ROWS)).status == 200
    data = _exported(live, fmt, "onepager")
    was = (
        live.state.onepager,
        live.state.onepager_links,
        live.state.onepager_title,
        live.state.onepager_window,
        live.state.onepager_today,
        live.state.unclassified,
        live.state.onepager_risks,
    )
    was_layout = _state(live, "timeline")["layout"]
    # a fresh session takes the export back
    _api(live, "clear", page="timeline")
    _api(live, "risks", page="timeline", action="clear")
    _api(live, "today", page="timeline", action="clear")
    _api(live, "marking", page="timeline", marking="cui")
    assert live.state.onepager is None and live.state.onepager_links == ()
    got = _drop(live, "/onepager/restore/upload", f"export.{fmt}", data)
    assert got.status == 200, got.text[:300]
    st = json.loads(got.body)
    assert st["label"] == f"Restored from export.{fmt}" and st["page"] == "timeline"
    assert "4 item(s), 2 logic link(s), 3 risk(s)" in st["toast"]["text"]
    # PIN MOVED BY NAME (lane S fixer 2, the operator's ruling R-105): the export was marked
    # Unclassified and the fresh session CUI — this restore used to LOWER it ("marking
    # Unclassified" applied, ``unclassified`` back to True). A file may now raise the marking,
    # never lower it: the session stays CUI and the toast says so; everything else round-trips.
    assert "marking Unclassified" not in st["toast"]["text"]
    assert sp.KEPT_CUI in st["toast"]["text"]
    assert live.state.unclassified is False and was[5] is True
    now = (
        live.state.onepager,
        live.state.onepager_links,
        live.state.onepager_title,
        live.state.onepager_window,
        live.state.onepager_today,
        True,  # was: live.state.unclassified — the marking the file can no longer lower (above)
        live.state.onepager_risks,
    )
    assert now == was
    assert [ln.pred_ident for ln in live.state.onepager_links] == [ln.pred_ident for ln in was[1]]
    assert _state(live, "timeline")["layout"] == was_layout
    undone = _api(live, "undo", page="timeline")
    assert undone["layout"] is None and live.state.onepager is None


@pytest.mark.parametrize("fmt", ["pptx", "xlsx", "pdf"])
def test_a_compare_export_restores_both_lists_and_lands_on_the_compare_page(
    live: Live, fmt: str
) -> None:
    _load_compare(live)
    _links(live, "compare", "/onepager-compare/links", n=1)
    data = _exported(live, fmt, "onepager-compare")
    was = (
        live.state.onepager_prior,
        live.state.onepager_current,
        live.state.onepager_compare_links,
    )
    was_layout = _state(live, "compare")["layout"]
    _api(live, "clear", page="compare")
    assert live.state.onepager_prior is None
    # dropped on the TIMELINE page's restore zone: the slide lands on Compare, and says so
    got = _drop(live, "/onepager/restore/upload", f"compare.{fmt}", data)
    assert got.status == 200, got.text[:300]
    st = json.loads(got.body)
    assert st["page"] == "compare" and st["path"] == "/onepager-compare"
    assert (
        live.state.onepager_prior,
        live.state.onepager_current,
        live.state.onepager_compare_links,
    ) == was
    assert _state(live, "compare")["layout"] == was_layout
    # scripting off: the form route redirects to the page the slide landed on
    body, ctype = multipart({}, f"compare.{fmt}", data)
    plain = request(
        live.port, "POST", "/onepager/restore/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert plain.status == 303 and plain.headers.get("location") == "/onepager-compare"


def test_an_export_dropped_on_a_list_slot_is_refused_and_points_at_restore(live: Live) -> None:
    _load_timeline(live)
    for fmt in ("pptx", "pdf", "xlsx"):
        data = _exported(live, fmt, "onepager")
        before = live.state.onepager
        got = _drop(live, "/onepager/upload", f"export.{fmt}", data)
        assert got.status == 200 and live.state.onepager is before, fmt
        assert "Restore a slide" in json.loads(got.body)["toast"]["text"], fmt


def test_a_file_that_carries_no_record_is_refused_by_name(live: Live) -> None:
    _load_timeline(live)
    before = live.state.onepager
    for name, data in (
        ("printed.pdf", b"%PDF-1.4\n1 0 obj << /Type /Catalog >> endobj\ntrailer << >>\n%%EOF\n"),
        ("plain list.xlsx", twin_xlsx(ROWS)),
        ("notes.txt", b"hello"),
    ):
        got = _drop(live, "/onepager/restore/upload", name, data)
        assert got.status == 200 and live.state.onepager is before, name
        text = json.loads(got.body)["toast"]["text"]
        assert "record" in text or "settings sheet" in text, (name, text)


def test_mutation_a_record_with_the_wrong_format_is_refused(live: Live) -> None:
    """MUTATION: the record's format bumped on the way out — the restore names it."""
    _load_timeline(live)
    data = _exported(live, "pdf", "onepager")
    raw = sp.payload_bytes(sp.build_payload(live.state, "timeline", program="x"))
    assert (
        raw in data or b"lodestar" in data
    )  # the record is in the PDF (deflated: by reader below)
    from schedule_forensics.reports.pdf_read import read_pdf_payload

    rec = sp.parse_payload(read_pdf_payload(data) or b"")
    # RE-DERIVED 2026-11-30 (ADR-0545): format 2 is now a format this program WRITES (a list
    # with the Unique-ID column) and reads, so the wrong format is the next one, 3
    rec["lodestar"]["format"] = 3
    bad = sp.payload_bytes(rec)
    # MOVED BY NAME (LODESTAR 2.5, stage B4, CONTRACT G24, ruling 9): the sentence was "…reads
    # formats 1 and 2"; it names the three read now, and 3 — reserved by nothing — is refused
    # MOVED BY NAME again (LODESTAR 2.7, build 2, item 9): format 5 is read too
    # MOVED BY NAME again (LODESTAR 2.8, item 11): WAS "… formats 1, 2, 4 and 5" — 6 is read too
    # MOVED BY NAME again (LODESTAR 2.8.1, format 7): WAS "… formats 1, 2, 4, 5 and 6"
    # lead note: LODESTAR 2.9 reads format 8: WAS "… 4, 5, 6 and 7"
    # lead note: LODESTAR 2.10 reads format 9: WAS "… 5, 6, 7 and 8"
    with pytest.raises(
        sp.PayloadError, match="format 3; this program reads formats 1, 2, 4, 5, 6, 7, 8 and 9"
    ):
        sp.parse_payload(bad)


# ── a schedule's slide (LODESTAR 2.5, record format 4: stage B4) ───────────────────────────────

#: A real MSPDI of 28 tasks (the server tests' own).
_MSPDI = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "test_projects"
    / "TP1_Library_Progressed.xml"
)


@pytest.mark.parametrize("fmt", ["pptx", "xlsx", "pdf"])
def test_a_schedules_export_restores_through_lodestars_one_door(live: Live, fmt: str) -> None:
    """A schedule dropped on the Timeline, its fields chosen, exported and restored over HTTP:
    the slide comes back through the studio's ONE door as the document it was — field for field,
    but the schedule it held and its digest (G24) — because the door hands the record's positional
    reader the one function that writes a schedule document's sentences. Seen red without the
    door's ``schedule_sentences``: "the record holds a list derived from a schedule, which this
    page cannot restore"."""
    assert _drop(live, "/onepager/upload", "plan.xml", _MSPDI.read_bytes()).status == 200
    held = live.state.onepager
    assert held is not None and held.derived == "schedule" and held.schedule is not None
    text = sr.text_fields(held.schedule)
    lane = text[0].key if text else "std:WBS"
    live.state.onepager = ls.remap(held, sr.FieldMapping(lane=lane, include="std:Active"))
    was = live.state.onepager
    assert was.items, "the mapping draws nothing"
    data = _exported(live, fmt, "onepager")
    _api(live, "clear", page="timeline")
    assert live.state.onepager is None
    got = _drop(live, "/onepager/restore/upload", f"export.{fmt}", data)
    assert got.status == 200, got.text[:300]
    said = json.loads(got.body)
    assert said["label"] == f"Restored from export.{fmt}", said["toast"]["text"]
    assert live.state.onepager == replace(was, schedule=None, schedule_digest="")


# ── a record's rows are rows of a sheet (R-110 H1, ATTACK-R A-3; lead ruling R-177) ───────────


def _deck_with_record(deck: bytes, record: dict[str, object]) -> bytes:
    """``deck`` with its custom XML record replaced by ``record`` (XML-escaped, every other part
    byte for byte) — a deck edited by hand."""
    import io
    import re
    import zipfile

    text = json.dumps(record).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(deck)) as src, zipfile.ZipFile(out, "w") as dst:
        for info in src.infolist():
            blob = src.read(info.filename)
            if info.filename.startswith("customXml/item") and b"urn:lodestar:session" in blob:
                blob = re.sub(
                    rb"(<lodestar\b[^>]*>).*(</lodestar>)",
                    lambda m: m.group(1) + text.encode() + m.group(2),
                    blob,
                    flags=re.S,
                )
            dst.writestr(info.filename, blob, zipfile.ZIP_DEFLATED)
    return out.getvalue()


def _renumbered(live: Live, number: object) -> bytes:
    """A real Timeline deck whose record numbers the list's row 2 ``number``."""
    from schedule_forensics.reports.pptx_read import read_pptx

    _load_timeline(live)
    deck = _exported(live, "pptx", "onepager")
    raw = read_pptx(deck).payload
    assert raw is not None
    record = json.loads(raw)
    rows = record["lodestar"]["lists"]["list"]["rows"]
    assert [row[0] for row in rows] == [1, 2, 3, 4, 5]
    rows[1][0] = number
    return _deck_with_record(deck, record)


@pytest.mark.parametrize(
    "number", [10**400, 1_048_577, 0, True], ids=["10**400", "1,048,577", "0", "true"]
)
def test_w15_a_deck_whose_record_numbers_a_row_outside_a_sheet_is_refused_and_touches_nothing(
    live: Live, number: object
) -> None:
    """W15 (DESIGN-R-v2 §6): before (f197e16) each was RESTORED, and after ``10**400`` the
    workbook export never answered and Quit timed out — the one lock held. Now the restore is
    refused by name, the session is the one it was, and the workbook export answers at once."""
    data = _renumbered(live, number)
    before = live.state.onepager
    assert before is not None
    got = _drop(live, "/onepager/restore/upload", "rows.pptx", data)
    assert got.status == 200, got.text[:300]
    assert json.loads(got.body)["toast"]["text"] == (
        "Nothing restored from rows.pptx: the record's list rows are numbered outside a "
        "sheet's rows."
    )
    assert live.state.onepager is before
    book = request(live.port, "GET", "/export/xlsx/onepager", timeout=60)
    assert book.status == 200


@pytest.mark.parametrize("slot", ["prior", "current"])
def test_t_a_a_compare_deck_whose_record_numbers_a_slot_s_row_outside_a_sheet_is_refused(
    live: Live, slot: str
) -> None:
    """R12-V2 T-A (R-189), through the Compare restore door: a real Compare deck whose record
    numbers one slot's row 2 ``10**400``. Under H13c (the rows of the ``list`` slot alone checked)
    it "Restored the Compare slide" and the workbook export then gave no answer in 12.4 s (R-110
    H1, measured by R12-V2). Now: refused by the slot's own name, the session the one it was,
    and the Compare workbook export answers at once."""
    from schedule_forensics.reports.pptx_read import read_pptx

    _load_compare(live)
    deck = _exported(live, "pptx", "onepager-compare")
    raw = read_pptx(deck).payload
    assert raw is not None
    record = json.loads(raw)
    rows = record["lodestar"]["lists"][slot]["rows"]
    assert len(rows) > 2 and rows[1][0] == 2
    rows[1][0] = 10**400
    before = (live.state.onepager_prior, live.state.onepager_current)
    assert None not in before
    got = _drop(live, "/onepager/restore/upload", "rows.pptx", _deck_with_record(deck, record))
    assert got.status == 200, got.text[:300]
    assert json.loads(got.body)["toast"]["text"] == (
        f"Nothing restored from rows.pptx: the record's {slot} rows are numbered outside a "
        "sheet's rows."
    )
    assert live.state.onepager_prior is before[0] and live.state.onepager_current is before[1]
    book = request(live.port, "GET", "/export/xlsx/onepager-compare", timeout=60)
    assert book.status == 200


def test_w15_the_edge_a_row_at_excel_s_last_row_is_restored(live: Live) -> None:
    data = _renumbered(live, 1_048_576)
    got = _drop(live, "/onepager/restore/upload", "rows.pptx", data)
    assert json.loads(got.body)["label"] == "Restored from rows.pptx"
    doc = live.state.onepager
    assert doc is not None and max(n for n, _cells in doc.rows) == 1_048_576


# ── R-185 F1 + N3: the Excel carrier's rows, and its refusal's words (R12-FIX2) ────────────────


def _edited_export(live: Live, edit: Callable[[str], str]) -> bytes:
    """The program's own workbook export of the loaded Timeline, its list restore sheet's XML
    passed through ``edit`` (every other part byte for byte) — a workbook edited by hand."""
    import io
    import re
    import zipfile

    book = _exported(live, "xlsx", "onepager")
    with zipfile.ZipFile(io.BytesIO(book)) as src:
        wb = src.read("xl/workbook.xml").decode()
        rels = src.read("xl/_rels/workbook.xml.rels").decode()
        rid = re.findall(
            rf'<sheet [^>]*name="{re.escape(sp.LIST_SHEETS["list"])}"[^>]*r:id="([^"]+)"', wb
        )
        target = re.findall(rf'Id="{rid[0]}"[^>]*Target="([^"]+)"', rels)
        path = "xl/" + target[0].lstrip("/").removeprefix("xl/")
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
            for info in src.infolist():
                blob = src.read(info.filename)
                if info.filename == path:
                    edited = edit(blob.decode())
                    assert edited != blob.decode(), "the edit changed nothing"
                    blob = edited.encode()
                dst.writestr(info.filename, blob)
    return out.getvalue()


def _last_row_counted_on_to(number: int) -> Callable[[str], str]:
    """Move the sheet's last row (row 5) to ``number`` the way ECMA-376 allows: empty ``<row/>``
    elements with no ``r=``, then the row itself with its ``r=`` dropped — each counted on from
    the one before. Empty rows add no padded cells, so the reader's cell budget never sees them."""
    import re

    def edit(xml: str) -> str:
        rows = re.findall(r"<row\b[^>]*>.*?</row>", xml, re.S)
        assert [re.search(r'r="(\d+)"', row).group(1) for row in rows] == ["1", "2", "3", "4", "5"]  # type: ignore[union-attr]
        moved = re.sub(r'^<row r="5"', "<row", rows[-1])
        return xml.replace(rows[-1], "<row/>" * (number - 5) + moved)

    return edit


def test_f1_one_record_whose_last_row_is_past_excel_s_last_row_is_refused_at_every_carrier(
    live: Live,
) -> None:
    """R12-RV1 F1 (R-185): ``xlsx_read`` bounded a row number only where ``r=`` gave it, so this
    workbook — the program's own export, its last row counted on to 1,048,577 — was RESTORED
    (200, "Restored from export.xlsx") while the same record in a deck is refused; the workbook
    export then wrote a sheet past Excel's last row (13.7 MB, 10 s, 1.1 GB, measured). Now the
    Excel carrier refuses it in its reader's words, the deck in the record's, and the session is
    the one it was."""
    _load_timeline(live)
    before = live.state.onepager
    assert before is not None
    book = _edited_export(live, _last_row_counted_on_to(1_048_577))
    got = _drop(live, "/onepager/restore/upload", "export.xlsx", book)
    assert got.status == 200, got.text[:300]
    # R12-RV2 X1 moved this pin: the old words wrote the row two ways in one sentence —
    #     "Could not read that file: a row past Excel's last row (1,048,576) follows row 1048576"
    assert json.loads(got.body)["toast"]["text"] == (
        "Could not read that file: the row after row 1,048,576 is past Excel's last row (1,048,576)"
    )
    assert live.state.onepager is before
    # the same record (row 5 numbered 1,048,577) through the PowerPoint carrier
    from schedule_forensics.reports.pptx_read import read_pptx

    deck = _exported(live, "pptx", "onepager")
    raw = read_pptx(deck).payload
    assert raw is not None
    record = json.loads(raw)
    rows = record["lodestar"]["lists"]["list"]["rows"]
    assert [row[0] for row in rows] == [1, 2, 3, 4, 5]
    rows[-1][0] = 1_048_577
    got = _drop(live, "/onepager/restore/upload", "rows.pptx", _deck_with_record(deck, record))
    assert json.loads(got.body)["toast"]["text"] == (
        "Nothing restored from rows.pptx: the record's list rows are numbered outside a "
        "sheet's rows."
    )
    assert live.state.onepager is before


def test_f1_the_edge_a_last_row_counted_on_to_excel_s_last_row_is_restored(live: Live) -> None:
    _load_timeline(live)
    book = _edited_export(live, _last_row_counted_on_to(1_048_576))
    got = _drop(live, "/onepager/restore/upload", "export.xlsx", book)
    assert json.loads(got.body)["label"] == "Restored from export.xlsx", got.text[:300]
    doc = live.state.onepager
    assert doc is not None and max(n for n, _cells in doc.rows) == 1_048_576


#: A string no export writes, put where ``xlsx_read``'s old refusals echoed the file's text.
_SENTINEL = "ZZSENTINEL"


@pytest.mark.parametrize(
    ("edit", "words"),
    [
        (
            lambda xml: xml.replace('<row r="5"', f'<row r="{_SENTINEL}"', 1),
            # R12-RV2 X1 moved this pin (the same refusal, the row named first) —
            #     "a row number that cannot be read follows row 4",
            "the row after row 4 has a row number that cannot be read",
        ),
        (
            lambda xml: xml.replace('<c r="A5"', f'<c r="{_SENTINEL}5"', 1),
            "a cell reference is past Excel's last column (XFD)",
        ),
        (
            lambda xml: xml.replace('<c r="A5"', f'<c r="{_SENTINEL.lower()}-5"', 1),
            "a cell reference that cannot be read is on row 5",
        ),
        (
            lambda xml: f'<?xml version="1.0" encoding="{_SENTINEL}"?>' + xml.split("?>", 1)[-1],
            "malformed xlsx XML part: it declares an encoding this reader cannot use",
        ),
    ],
    ids=["a row number", "a cell past XFD", "a cell reference", "a declared encoding"],
)
def test_n3_the_restore_toast_never_carries_the_file_s_text(
    live: Live, edit: Callable[[str], str], words: str
) -> None:
    """R12-RV1 N3 (R-185): before, each toast here was ``Could not read that file: …`` with the
    file's own string in it (``r='ZZSENTINEL'``, ``'ZZSENTINEL5'``, ``'zzsentinel-5'``, ``unknown
    encoding: ZZSENTINEL``). The refusal now names what and where in fixed words."""
    _load_timeline(live)
    before = live.state.onepager
    got = _drop(live, "/onepager/restore/upload", "export.xlsx", _edited_export(live, edit))
    assert got.status == 200, got.text[:300]
    assert json.loads(got.body)["toast"]["text"] == f"Could not read that file: {words}"
    assert _SENTINEL.lower() not in got.body.decode().lower()
    assert live.state.onepager is before


@pytest.mark.parametrize(
    ("edit", "words"),
    [
        (
            lambda xml: xml.replace('<row r="1"', '<row r="0"', 1),
            "the sheet's first row is numbered 0, and Excel's rows start at 1",
        ),
        (
            lambda xml: xml.replace('<row r="5"', '<row r="0"', 1),
            "the row after row 4 is numbered 0, and Excel's rows start at 1",
        ),
    ],
    ids=["the first row numbered 0", "a later row numbered 0"],
)
def test_x1_the_restore_toast_names_no_row_0_and_calls_a_read_0_a_0(
    live: Live, edit: Callable[[str], str], words: str
) -> None:
    """R12-RV2 X1: before, both toasts were "Could not read that file: a row number that cannot
    be read follows row …" — row 0 (a sheet has none) for the first, and "cannot be read" of a
    number the reader read. Default words, the operator's to change."""
    _load_timeline(live)
    before = live.state.onepager
    got = _drop(live, "/onepager/restore/upload", "export.xlsx", _edited_export(live, edit))
    assert got.status == 200, got.text[:300]
    assert json.loads(got.body)["toast"]["text"] == f"Could not read that file: {words}"
    assert live.state.onepager is before
