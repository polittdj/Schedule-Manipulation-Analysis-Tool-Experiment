"""DD (lead rulings R-84 (3), R-88 L1-L10; DESIGN-DD-v3): the data date starts at the schedule's
status date; on Compare at the CURRENT schedule's — since LODESTAR 2.6 (the operator's request of
2026-12-18, item 5) at the LATER of the PRIOR's and the CURRENT's; a typed date wins on both pages;
the record and the Title carry ONLY the status date the slide draws; where that costs a date the
page says so. The tests written for 2.5's CURRENT-only rule that 2.6 moves are re-pinned BY NAME
— marked "RE-PINNED (2.6/5)" — the old line kept in a comment beside the new one.

The witnesses of DESIGN-DD-v3 §6, as RULED by R-180 (which adds F1: the reversed-roles alert under
a typed date; F3: a typed date wins everywhere, R-178 answer 2; F6: no alert after a restore, and no
PRIOR status date in any export byte; T8: the AST census) — each red on f197e16 (LODESTAR 2.5's tree
before DD). The ORACLES are independent of the code under test: the file's own ``<StatusDate>`` read
by ``xml.etree`` (its date part, typed here as literals beside it), the export's bytes inflated by
``zipfile`` / ``zlib``, and dates and words written by hand. A fixed clock (2026-09-01).
"""

from __future__ import annotations

import contextlib
import datetime as dt
import gzip
import html as H
import io
import json
import re
import socketserver
import threading
import xml.etree.ElementTree as ET
import zipfile
import zlib
from pathlib import Path
from typing import Any

import pytest
from lodestar_probe import form, multipart, request
from schedule_page import LIST_XLSX, without_record

import route_layer
from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import schedule_read as sr
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.web import lodestar_schedule as ls

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
CLOCK = dt.date(2026, 9, 1)
LTF_REL = "golden/fuse_ltf/Large_Test_File.mspdi.xml.gz"
LTF2_REL = "golden/fuse_ltf/Large_Test_File2.mspdi.xml.gz"
LTF = gzip.decompress((FIXTURES / LTF_REL).read_bytes())
LTF2 = gzip.decompress((FIXTURES / LTF2_REL).read_bytes())
#: the files' own StatusDate, date part — typed from ``<StatusDate>2025-02-07T17:00:00`` /
#: ``2025-03-10T17:00:00`` (and checked against the XML by :func:`_oracle` below)
LTF_SD, LTF2_SD = "2025-02-07", "2025-03-10"
LANE, FLAG = "ext:188744015", "ext:188743979"
UNRECORDED = "the restored file does not record"


def _oracle(xml: bytes) -> str | None:
    """The file's ``<StatusDate>`` date part, by ElementTree alone (never the reader)."""
    for el in ET.fromstring(xml).iter():
        if el.tag.rsplit("}", 1)[-1] == "StatusDate" and el.text:
            return el.text.strip()[:10]
    return None


class _Srv:
    def __init__(self, clock: dt.date = CLOCK) -> None:
        self.st = LodestarState(onepager_today=None)
        self.srv = LodestarServer(0, self.st, clock)
        threading.Thread(
            target=self.srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True
        ).start()
        self.port = self.srv.server_port

    def close(self) -> None:
        socketserver.BaseServer.shutdown(self.srv)
        self.srv.server_close()

    def drop(self, name: str, data: bytes, slot: str = "", restore: str = "") -> str:
        compare = bool(slot) or restore == "compare"
        route = ("/onepager-compare" if compare else "/onepager") + (
            "/restore/upload" if restore else "/upload"
        )
        body, ct = multipart({"slot": slot} if slot and not restore else {}, name, data)
        r = request(
            self.port, "POST", route, body=body, headers=[("Content-Type", ct)], timeout=300
        )
        assert r.status == 303, (r.status, r.text[:300])
        return (self.st.onepager_compare_msg if compare else self.st.onepager_msg) or ""

    def press(self, path: str, body: dict[str, str]) -> str:
        r = form(self.port, path, body, timeout=60)
        assert r.status == 303, (path, r.status)
        compare = path.startswith("/onepager-compare")
        return (self.st.onepager_compare_msg if compare else self.st.onepager_msg) or ""

    def state(self, page: str) -> dict[str, Any]:
        return json.loads(request(self.port, "GET", f"/api/state?page={page}", timeout=60).body)

    def export(self, fmt: str, page: str) -> bytes:
        stem = "onepager-compare" if page == "compare" else "onepager"
        r = request(self.port, "GET", f"/export/{fmt}/{stem}", timeout=300)
        assert r.status == 200
        return r.body

    def text(self, path: str) -> str:
        t = request(self.port, "GET", path, timeout=60).text
        t = re.sub(r"<script\b.*?</script>", " ", t, flags=re.S)
        return " ".join(H.unescape(re.sub(r"<[^>]+>", " ", t)).split())


@pytest.fixture()
def srv() -> Any:
    s = _Srv()
    yield s
    s.close()


def _record(pptx: bytes) -> dict[str, Any]:
    z = zipfile.ZipFile(io.BytesIO(pptx))
    for n in z.namelist():
        if n.startswith("customXml/item") and "Props" not in n:
            t = H.unescape(z.read(n).decode("utf-8", "replace"))
            m = re.search(r"\{.*\}", t, re.S)
            if m and '"lodestar"' in t:
                return json.loads(m.group(0))["lodestar"]  # type: ignore[no-any-return]
    raise AssertionError("no record")


def _title(pptx: bytes) -> dict[str, Any]:
    slide = zipfile.ZipFile(io.BytesIO(pptx)).read("ppt/slides/slide1.xml").decode()
    d = re.findall(r'descr="(LODESTAR slide: [^"]*)"', slide)
    return json.loads(H.unescape(d[0])[len("LODESTAR slide: ") :])  # type: ignore[no-any-return]


def _inflated(fmt: str, blob: bytes) -> bytes:
    """Every byte of an export as text can carry it: a zip's members (pptx, xlsx) read, a PDF's
    streams inflated (and its raw bytes kept) — never the deflated bytes as written."""
    if fmt in ("pptx", "xlsx"):
        z = zipfile.ZipFile(io.BytesIO(blob))
        return b"\n".join(z.read(n) for n in z.namelist())
    out = [blob]
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", blob, re.S):
        with contextlib.suppress(zlib.error):
            out.append(zlib.decompress(m.group(1)))
    return b"\n".join(out)


def _legend(pptx: bytes) -> list[str]:
    """The slide's legend date(s) as the slide SHOWS them: the text run ``Data date (m/d/yy)``
    of the first slide (the legend shape's name repeats it; that copy is not read)."""
    x = zipfile.ZipFile(io.BytesIO(pptx)).read("ppt/slides/slide1.xml").decode()
    return re.findall(r"<a:t>Data date \((\d+/\d+/\d+)\)</a:t>", x)


def _statuses(rec: dict[str, Any]) -> dict[str, str]:
    return {k: v["status_date"] for k, v in rec["lists"].items() if "status_date" in v}


def _timeline(s: _Srv, data: bytes = LTF) -> None:
    s.drop("Large_Test_File.xml", data)
    s.press("/onepager/mapping", {"slot": "list", "lane": LANE, "include": FLAG})


def _pair(s: _Srv) -> None:
    s.drop("Large_Test_File.xml", LTF, "prior")
    s.drop("Large_Test_File2.xml", LTF2, "current")
    for slot in ("prior", "current"):
        s.press("/onepager-compare/mapping", {"slot": slot, "lane": LANE, "include": FLAG})


def _pair25(s: _Srv) -> None:
    """A pair whose export has 2.5's record shape (lead ruling A187): the PRIOR's file carries no
    status date (jacked_up_schedule_1), so only the CURRENT's (LTF2, 2025-03-10) is recorded and,
    restored, the PRIOR is "unrecorded"."""
    s.drop("plain.xml", JACKED, "prior")
    s.press(
        "/onepager-compare/mapping", {"slot": "prior", "lane": "std:WBS", "include": "std:Active"}
    )
    s.drop("Large_Test_File2.xml", LTF2, "current")
    s.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})


# ── T1: the document carries the file's own status date (its calendar date, never +1) ──────────
@pytest.mark.parametrize(
    ("rel", "want"),
    [
        (LTF_REL, LTF_SD),
        (LTF2_REL, LTF2_SD),
        ("golden/fuse_hardfile/Hard_File_updated.mspdi.xml.gz", "2026-08-11"),
        ("test_projects/TP1_Library_Progressed.xml", "2026-03-31"),
        ("mspdi/jacked_up_schedule_1.xml", None),
    ],
)
def test_a_schedules_document_carries_its_files_status_date(rel: str, want: str | None) -> None:
    raw = (FIXTURES / rel).read_bytes()
    xml = gzip.decompress(raw) if rel.endswith(".gz") else raw
    assert _oracle(xml) == want  # the literal is the file's own (ElementTree, not the reader)
    sched = sr.read_mspdi(xml, rel)
    doc = ls.document(sched, sr.FieldMapping("", "", ()), source="x", digest="d")  # unmapped: L7
    got = doc.status_date
    assert (got.isoformat() if got is not None else None) == want
    assert "status_date" not in repr(doc)  # L3: repr=False (G36)


# ── T2: the Timeline starts at the status date, says so, and the export draws it ──────────────
def test_the_timeline_starts_at_the_files_status_date(srv: _Srv) -> None:
    _timeline(srv)
    st = srv.state("timeline")
    assert st["dataDate"] == LTF_SD and st["dataDateChosen"] is False
    assert st["dataDateStatus"] == LTF_SD
    assert f"the data date is {LTF_SD} (the file's status date)" in srv.text("/onepager")
    deck = srv.export("pptx", "timeline")
    assert _statuses(_record(deck)) == {"list": LTF_SD} and _record(deck)["today"] is None
    assert _title(deck)["status"] == {"list": LTF_SD}
    slide = zipfile.ZipFile(io.BytesIO(deck)).read("ppt/slides/slide1.xml").decode()
    assert "Data date (2/7/25)" in slide  # the legend names the same date the record carries


# ── T4: Compare takes the CURRENT's; Swap follows and says so; a typed date is untouched ──────
def test_compare_starts_at_the_current_schedules_status_date_and_swap_follows(srv: _Srv) -> None:
    _pair(srv)
    assert srv.state("compare")["dataDate"] == LTF2_SD
    assert srv.state("timeline")["dataDate"] == CLOCK.isoformat()  # L4: two dates live
    assert "(the CURRENT schedule's status date)" in srv.text("/onepager-compare")
    msg = srv.press("/onepager-compare/swap", {})
    # RE-PINNED (2.6/5) — was:
    #   assert msg == ("Prior and current swapped. The data date is now the CURRENT schedule's "
    #                  f"status date, {LTF_SD}.")
    #   assert srv.state("compare")["dataDate"] == LTF_SD
    assert msg == (  # the later date stays: Swap does not move it, and says so
        "Prior and current swapped. The data date stays at the PRIOR schedule's status date, the "
        f"later of the two, {LTF2_SD}."
    )
    assert srv.state("compare")["dataDate"] == LTF2_SD
    assert "is earlier than the PRIOR's" in srv.text("/onepager-compare")  # W6 (L5)
    srv.press("/onepager-compare/today", {"today": "2025-01-15"})
    assert srv.press("/onepager-compare/swap", {}) == "Prior and current swapped."
    assert srv.state("compare")["dataDate"] == "2025-01-15"
    rec = _record(srv.export("pptx", "compare"))
    assert _statuses(rec) == {} and rec["today"] == "2025-01-15"  # L1: nothing under a typed date


def test_the_record_carries_only_the_drawn_slots_status_date(srv: _Srv) -> None:
    # RE-PINNED (2.6/5, lead ruling A187 — ADR-0571 DISCLOSED LIMIT 1 lifted): a Compare record
    # carries EACH slot's own status date. Was:
    #   assert _statuses(_record(deck)) == {"current": LTF2_SD}  # never the PRIOR's (L1)
    #   assert _title(deck)["status"] == {"current": LTF2_SD}
    #   ... and, in every inflated byte of pptx / pdf / xlsx: LTF_SD and "2/7/25" absent
    # Now each recorded date is its own file's StatusDate (ElementTree's), under its own slot.
    _pair(srv)
    assert (_oracle(LTF), _oracle(LTF2)) == (LTF_SD, LTF2_SD)
    deck = srv.export("pptx", "compare")
    assert _statuses(_record(deck)) == {"prior": LTF_SD, "current": LTF2_SD}
    assert _title(deck)["status"] == {"prior": LTF_SD, "current": LTF2_SD}
    assert _legend(deck) == ["3/10/25"]  # the slide still DRAWS the later one only
    for fmt in ("pptx", "pdf", "xlsx"):
        # every byte INFLATED (a zip's members, a PDF's streams): read raw, both are deflated and
        # a date could never be seen there (R-180: the check must be able to fail)
        body = _inflated(fmt, srv.export(fmt, "compare"))
        assert LTF2_SD.encode() in body and LTF_SD.encode() in body


def test_a_compare_with_an_excel_current_starts_at_the_computers_date(srv: _Srv) -> None:
    # RE-PINNED (2.6/5): a PRIOR schedule WITH a status date beside an Excel CURRENT now gives its
    # date (the other's, when one has none) — was:
    #   srv.drop("Large_Test_File.xml", LTF, "prior") ... -> st["dataDate"] == CLOCK.isoformat()
    # The computer's date stands where NEITHER carries one: a PRIOR schedule without a status date
    _plain_slot(srv, "prior")
    srv.drop("list.xlsx", LIST_XLSX, "current")
    st = srv.state("compare")
    assert st["dataDate"] == CLOCK.isoformat() and "dataDateStatus" not in st


# ── F-1 of ATTACK-DD2: where the ruled L1 costs a date, the page says so ─────────────────────
@pytest.mark.parametrize("fmt", ["pptx", "pdf", "xlsx"])
def test_a_restored_compare_swapped_says_the_restored_file_does_not_record_it(fmt: str) -> None:
    # A187: a 2.6 Compare export records EACH slot's date, so the "unrecorded" path needs a
    # record of 2.5's shape — here made naturally: a PRIOR whose file has NO status date
    # (jacked_up_schedule_1), so only the CURRENT's is recorded (was: _pair(a)).
    a = _Srv()
    try:
        _pair25(a)
        blob = a.export(fmt, "compare")
    finally:
        a.close()
    b = _Srv()
    try:
        msg = b.drop(f"c.{fmt}", blob, restore="compare")
        # RE-PINNED BY NAME (R-189 E8, the W8 words): was
        #   assert f"each page draws its schedule's status date (this page: {LTF2_SD})" in msg
        assert (
            "each page draws its schedule's status date, or the computer's date when its "
            f"schedule has none (this page: {LTF2_SD})." in msg
        )
        assert b.state("compare")["dataDate"] == LTF2_SD
        msg = b.press("/onepager-compare/swap", {})
        # LODESTAR 2.6 (lead ruling, build 1): a restored list whose export recorded no status
        # date keeps 2.5's CURRENT-only rule exactly — these words are 2.5's, unchanged
        assert b.state("compare")["dataDate"] == CLOCK.isoformat()
        assert msg == (
            "Prior and current swapped. The data date is now the computer's date: the restored "
            "file does not record the CURRENT schedule's status date. Load the schedule itself "
            "to use it."
        )
        assert UNRECORDED in b.text("/onepager-compare")
    finally:
        b.close()


def test_a_typed_restore_cleared_says_why_it_is_the_computers_date(srv: _Srv) -> None:
    _timeline(srv)
    srv.press("/onepager/today", {"today": LTF_SD})
    deck = srv.export("pptx", "timeline")
    b = _Srv()
    try:
        b.drop("t.pptx", deck, restore="timeline")
        assert b.state("timeline")["dataDate"] == LTF_SD
        msg = b.press("/onepager/today", {"action": "clear"})
        assert b.state("timeline")["dataDate"] == CLOCK.isoformat()
        assert msg == (
            "Data date cleared — the red line is drawn at the computer's date: the restored file "
            "does not record this schedule's status date. Load the schedule itself to use it."
        )
        assert UNRECORDED in b.text("/onepager")
    finally:
        b.close()


# ── T10 / L2: a deck that lost its record restores the date it drew ─────────────────────────
def test_a_deck_without_its_record_restores_the_drawn_status_date(srv: _Srv) -> None:
    _timeline(srv)
    deck = without_record(srv.export("pptx", "timeline"))
    b = _Srv()
    try:
        b.drop("t.pptx", deck, restore="timeline")
        assert b.state("timeline")["dataDate"] == LTF_SD
    finally:
        b.close()


# ── T6 / F-5: the record's status date is yyyy-mm-dd or refused by name (R-94's one rule) ────
@pytest.mark.parametrize(
    "bad", ["20250207", "2025-W06-5", "2025-02-30", " 2025-02-07", "2025-02-07T17:00:00", 20250207]
)
def test_a_records_status_date_is_read_only_as_yyyy_mm_dd(srv: _Srv, bad: object) -> None:
    _timeline(srv)
    payload = sp.build_payload(srv.st, "timeline", program="x", today=None)
    assert payload["lodestar"]["lists"]["list"]["status_date"] == LTF_SD
    payload["lodestar"]["lists"]["list"]["status_date"] = bad
    back = LodestarState(onepager_today=None)
    with pytest.raises(sp.PayloadError, match="carries a status date that is not a date"):
        sp.restore_payload(back, payload, schedule_sentences=ls.schedule_sentences)
    for fine in (None, LTF_SD):
        payload["lodestar"]["lists"]["list"]["status_date"] = fine
        sp.restore_payload(back, payload, schedule_sentences=ls.schedule_sentences)
        got = back.onepager.status_date
        assert (got.isoformat() if got else None) == fine


# ── A9 / F-4: an Excel list moves nothing ────────────────────────────────────────────────────
def test_an_excel_lists_page_gains_no_status_key_and_keeps_todays_words(srv: _Srv) -> None:
    srv.drop("list.xlsx", LIST_XLSX)
    st = srv.state("timeline")
    assert st["dataDate"] == CLOCK.isoformat() and "dataDateStatus" not in st
    deck = srv.export("pptx", "timeline")
    assert _statuses(_record(deck)) == {} and "status" not in _title(deck)
    assert srv.press("/onepager/today", {"action": "clear"}) == (
        "Data date cleared — the red line is drawn at the computer's date."
    )


# ── W9 / W10: the launch tile says which page; the help card is true ─────────────────────────
def test_the_launch_tile_names_each_pages_date(srv: _Srv) -> None:
    _timeline(srv)
    assert f"{LTF_SD} · file status date" in srv.text("/launch")
    _pair(srv)
    assert f"Timeline {LTF_SD} · Compare {LTF2_SD}" in srv.text("/launch")
    srv.press("/onepager/today", {"today": "2025-01-15"})
    assert "2025-01-15 · set by you" in srv.text("/launch")


def test_the_help_card_names_the_status_date(srv: _Srv) -> None:
    _timeline(srv)
    page = request(srv.port, "GET", "/onepager", timeout=60).text
    assert "Leave it blank and each page starts at its schedule's status date" in H.unescape(page)
    assert "Leave it blank for the computer's date." not in H.unescape(page)


# ── the preview (the scrubber, the demos) decides the date on its COPY, after the proposal ────
def test_a_preview_starts_at_the_status_date_and_takes_a_proposed_date(srv: _Srv) -> None:
    def preview(**kw: Any) -> str:
        r = request(
            srv.port,
            "POST",
            "/api/preview",
            body=json.dumps(kw).encode(),
            headers=[("Content-Type", "application/json")],
            timeout=120,
        )
        return str(json.loads(r.body)["dataDate"])

    assert preview(page="timeline", example=True) == CLOCK.isoformat()  # the example: no status
    _timeline(srv)
    assert preview(page="timeline", window=["2024-06-01", "2025-06-30"]) == LTF_SD
    assert preview(page="timeline", today="2025-03-01") == "2025-03-01"
    assert srv.state("timeline")["dataDate"] == LTF_SD  # the session itself is untouched


# ── F-6 of ATTACK-DD2: W8 keeps lane S's marking part as lane S composes it (R-105's KEPT_CUI) ──
def test_the_restore_sentence_keeps_lane_s_marking_words(srv: _Srv) -> None:
    from schedule_forensics.reports.session_payload import KEPT_CUI

    _timeline(srv)
    r = form(srv.port, "/marking", {"marking": "unclassified", "next": "/onepager"}, timeout=60)
    assert r.status == 303 and srv.st.unclassified
    deck = srv.export("pptx", "timeline")
    b = _Srv()  # a fresh session: CUI
    try:
        msg = b.drop("t.pptx", deck, restore="timeline")
        # RE-PINNED BY NAME (R-189 E8, the W8 words): was
        #   "No data date was set in the export: each page draws its schedule's status date "
        #   f"(this page: {LTF_SD}), or the computer's date. {KEPT_CUI}"
        assert msg.endswith(
            "No data date was set in the export: each page draws its schedule's status date, or "
            f"the computer's date when its schedule has none (this page: {LTF_SD}). {KEPT_CUI}"
        ), msg
        assert not b.st.unclassified
    finally:
        b.close()
    c = _Srv()
    try:
        c.press("/marking", {"marking": "unclassified", "next": "/onepager"})
        msg = c.drop("t.pptx", deck, restore="timeline")
        # RE-PINNED BY NAME (R-189 E8, the W8 words): was
        #   f"(this page: {LTF_SD}), or the computer's date. Marking Unclassified applied to both "
        #   "pages."
        assert msg.endswith(
            f"when its schedule has none (this page: {LTF_SD}). Marking Unclassified applied to "
            "both pages."
        ), msg
    finally:
        c.close()


# ── E8 (DD-V1 TEXT, ruled R-189: default words, the operator's to change): W8 states the rule
#    first and THIS page's date last. The old words put this page's date inside the rule, so a page
#    without a status date read "(this page: the computer's date), or the computer's date." ─────
W8_RULE = (
    "No data date was set in the export: each page draws its schedule's status date, or the "
    "computer's date when its schedule has none"
)


@pytest.mark.parametrize("case", ["status date present", "status date absent"])
def test_the_restore_sentence_states_the_rule_then_this_pages_date(case: str) -> None:
    a = _Srv()
    try:
        if case == "status date present":
            _timeline(a)  # LTF: its schedule's status date is 2025-02-07
            this = LTF_SD
        else:
            a.drop("list.xlsx", LIST_XLSX)  # an Excel list: no status date on this page
            this = "the computer's date"
        deck = a.export("pptx", "timeline")
    finally:
        a.close()
    b = _Srv()
    try:
        _pair(b)  # the session holds schedules WITH status dates (W8's own condition, E8's case)
        msg = b.drop("t.pptx", deck, restore="timeline")
        assert msg.endswith(
            f" {W8_RULE} (this page: {this}). Marking CUI applied to both pages."
        ), msg
        assert msg.count("the computer's date") == (1 if case == "status date present" else 2)
        assert b.state("timeline")["dataDate"] == (
            LTF_SD if case == "status date present" else CLOCK.isoformat()
        )
    finally:
        b.close()


# ── R-180 F1 (the operator, R-178 answer 3: "if it is then alert the user"): the reversed-roles
#    alert shows WHATEVER the data date is — a typed date too (its words drop the clause that is
#    false there) ──────────────────────────────────────────────────────────────────────────────
# RE-PINNED (2.6/5) — was: "… ({LTF2_SD}). The data date follows the CURRENT schedule — Swap if …"
ALERT_DEFAULT = (
    f"The CURRENT schedule's status date ({LTF_SD}) is earlier than the PRIOR's ({LTF2_SD}). The "
    "data date is the later one, the PRIOR's. Swap if the roles are reversed."
)
ALERT_TYPED = (
    f"The CURRENT schedule's status date ({LTF_SD}) is earlier than the PRIOR's ({LTF2_SD}). Swap "
    "if the roles are reversed."
)


def _reversed(s: _Srv) -> None:
    """A pair loaded the wrong way round: the PRIOR slot holds the later status date."""
    s.drop("Large_Test_File2.xml", LTF2, "prior")
    s.drop("Large_Test_File.xml", LTF, "current")
    for slot in ("prior", "current"):
        s.press("/onepager-compare/mapping", {"slot": slot, "lane": LANE, "include": FLAG})


def _alerts(s: _Srv) -> list[str]:
    """The ``roles`` notice's text as the studio's JSON carries it (the page the script draws)."""
    notices = s.state("compare")["notices"]
    return [n["text"] for n in notices if n["key"] == "roles"]


def test_the_reversed_roles_alert_shows_under_a_typed_date_too(srv: _Srv) -> None:
    _reversed(srv)
    assert _alerts(srv) == [ALERT_DEFAULT]
    assert ALERT_DEFAULT in srv.text("/onepager-compare")  # the no-script page says it too
    srv.press("/onepager-compare/today", {"today": "2025-01-15"})
    assert srv.state("compare")["dataDate"] == "2025-01-15"
    assert _alerts(srv) == [ALERT_TYPED]  # typed: still alerted, without the false clause
    assert ALERT_TYPED in srv.text("/onepager-compare")
    assert ALERT_DEFAULT not in srv.text("/onepager-compare")
    srv.press("/onepager-compare/swap", {})  # the roles now right: no alert, typed or not
    assert _alerts(srv) == []
    srv.press("/onepager-compare/swap", {})
    assert _alerts(srv) == [ALERT_TYPED]
    srv.press("/onepager-compare/today", {"action": "clear"})
    assert _alerts(srv) == [ALERT_DEFAULT]
    assert srv.state("timeline")["notices"] == [] or all(
        n["key"] != "roles" for n in srv.state("timeline")["notices"]
    )  # the Timeline never carries it


# ── R-180 F6, REPLACED (lead ruling A187, LODESTAR 2.6): F6 was ADR-0571's DISCLOSED LIMIT 1 — "an
#    export records only the drawn slot's status date, never the PRIOR's", so after a restore the
#    reversed-roles alert could not fire, and this test asserted the PRIOR's date was in no byte
#    of any export (it was labelled "(LAW 1)", but ADR-0571 lists it as a limit, not a law). The
#    limit is lifted: each slot records its OWN file's status date. THE INVARIANT NOW: each slot's
#    recorded status date equals that file's own StatusDate (ElementTree's, never the reader's),
#    or is absent when the file has none, and no other slot's date is written under it; restored,
#    the page draws the date the export drew and the alert shows again. ──────────────────────────
@pytest.mark.parametrize("fmt", ["pptx", "pdf", "xlsx"])
def test_a_restored_reversed_pair_shows_no_alert_and_no_export_carries_the_priors_date(
    fmt: str,
) -> None:
    # (name kept so the history reads; what it asserts is the invariant above — was:
    #   body: LTF_SD in it, LTF2_SD / "3/10/25" never; restored: PRIOR None, CURRENT LTF_SD,
    #   _alerts == [], "is earlier than the PRIOR's" absent from the page)
    a = _Srv()
    try:
        _reversed(a)  # PRIOR = Large_Test_File2 (2025-03-10), CURRENT = Large_Test_File (02-07)
        assert _alerts(a) == [ALERT_DEFAULT]  # live, the alert is there
        assert a.state("compare")["dataDate"] == LTF2_SD
        blob = a.export(fmt, "compare")
    finally:
        a.close()
    want = {"prior": _oracle(LTF2), "current": _oracle(LTF)}  # each file's own StatusDate
    assert want == {"prior": LTF2_SD, "current": LTF_SD}
    if fmt == "pptx":
        assert _statuses(_record(blob)) == want and _title(blob)["status"] == want
    b = _Srv()
    try:
        b.drop(f"c.{fmt}", blob, restore="compare")
        got = {
            slot: (d.status_date.isoformat() if d.status_date else None)
            for slot, d in (("prior", b.st.onepager_prior), ("current", b.st.onepager_current))
            if d is not None
        }
        assert got == want  # each under its own slot, none swapped, none missing
        assert b.state("compare")["dataDate"] == LTF2_SD  # the date the export drew
        assert _alerts(b) == [ALERT_DEFAULT]  # ADR-0571 limit 1 lifted: the alert shows again
    finally:
        b.close()


def test_a_slot_whose_file_has_no_status_date_records_none(srv: _Srv) -> None:
    """The invariant's other half: a schedule without a StatusDate (jacked_up_schedule_1) beside
    one with a date — only the dated slot is recorded, under its own name."""
    assert _oracle(JACKED) is None
    _plain_slot(srv, "prior")
    srv.drop("Large_Test_File2.xml", LTF2, "current")
    srv.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
    assert _statuses(_record(srv.export("pptx", "compare"))) == {"current": LTF2_SD}


# ── R-180 F3 (the operator, R-178 answer 2: "leave the ability for the user to adjust it"): a
#    TYPED date wins over the file's status date AND the clock — on both pages, after Swap, after
#    a reload, after a restore of every carrier; clearing returns to the page's own default ───────
TYPED, TYPED_LATE = "2025-01-15", "2026-10-20"  # earlier than both status dates; later than CLOCK
CLEARED_T = (
    f"Data date cleared — on this page the red line is drawn at the file's status date, {LTF_SD}; "
    "each page follows its own schedule's status date, or the computer's date where it has none."
)


def _typed_everywhere(s: _Srv, page: str, typed: str) -> None:
    """``typed`` is the page's data date in the state, the takeaway (after a reload: a second
    GET), the slide's legend and the record — and the record names no status date (L1)."""
    m, d, y = (int(x) for x in typed.split("-"))
    st = s.state(page)
    assert st["dataDate"] == typed and st["dataDateChosen"] is True
    path = "/onepager-compare" if page == "compare" else "/onepager"
    said = f"the data date is {typed} (set with the Data date control)"
    assert said in s.text(path)
    assert said in s.text(path)  # a reload says the same
    deck = s.export("pptx", page)
    assert _legend(deck) == [f"{d}/{y}/{m % 100}"]
    rec = _record(deck)
    assert rec["today"] == typed and _statuses(rec) == {}


def test_a_typed_date_wins_on_the_timeline_over_the_status_date_and_the_clock(srv: _Srv) -> None:
    _timeline(srv)
    assert srv.state("timeline")["dataDate"] == LTF_SD  # the default it must beat
    srv.press("/onepager/today", {"today": TYPED})
    _typed_everywhere(srv, "timeline", TYPED)
    assert srv.state("compare")["dataDate"] == TYPED  # one setting for both pages
    srv.press("/onepager/today", {"today": TYPED_LATE})  # later than the clock: still wins
    _typed_everywhere(srv, "timeline", TYPED_LATE)
    assert srv.press("/onepager/today", {"action": "clear"}) == CLEARED_T
    st = srv.state("timeline")
    assert st["dataDate"] == LTF_SD and st["dataDateChosen"] is False


def test_a_typed_date_wins_on_compare_and_survives_swap(srv: _Srv) -> None:
    _pair(srv)
    assert srv.state("compare")["dataDate"] == LTF2_SD
    srv.press("/onepager-compare/today", {"today": TYPED})
    _typed_everywhere(srv, "compare", TYPED)
    assert srv.state("timeline")["dataDate"] == TYPED
    assert srv.press("/onepager-compare/swap", {}) == "Prior and current swapped."
    _typed_everywhere(srv, "compare", TYPED)
    srv.press("/onepager-compare/today", {"today": TYPED_LATE})
    _typed_everywhere(srv, "compare", TYPED_LATE)
    # RE-PINNED (2.6/5) — was: "… drawn at the CURRENT schedule's status date, {LTF_SD}; …" and
    # the date LTF_SD ("Swap made LTF the CURRENT"); the later date (LTF2's) is now the PRIOR's
    assert srv.press("/onepager-compare/today", {"action": "clear"}) == (
        "Data date cleared — on this page the red line is drawn at the PRIOR schedule's status "
        f"date, the later of the two, {LTF2_SD}; each page follows its own schedule's status "
        "date, or the computer's date where it has none."
    )
    assert srv.state("compare")["dataDate"] == LTF2_SD


@pytest.fixture(scope="module")
def nothing_typed_exports() -> dict[str, bytes]:
    """Each carrier of a nothing-typed export: the Timeline (pptx, pdf, xlsx, a pptx whose record
    was cut — the Title alone) and Compare (pptx, pdf, xlsx)."""
    out: dict[str, bytes] = {}
    s = _Srv()
    try:
        _timeline(s)
        for fmt in ("pptx", "pdf", "xlsx"):
            out[f"timeline-{fmt}"] = s.export(fmt, "timeline")
        out["timeline-title"] = without_record(out["timeline-pptx"])
        _pair(s)
        for fmt in ("pptx", "pdf", "xlsx"):
            out[f"compare-{fmt}"] = s.export(fmt, "compare")
    finally:
        s.close()
    s = _Srv()
    try:  # A187: a Compare export of 2.5's record shape (only the CURRENT's date recorded)
        _pair25(s)
        for fmt in ("pptx", "pdf", "xlsx"):
            out[f"compare25-{fmt}"] = s.export(fmt, "compare")
    finally:
        s.close()
    return out


@pytest.mark.parametrize("carrier", ["pptx", "pdf", "xlsx", "title"])
def test_a_typed_date_wins_after_a_timeline_restore(
    nothing_typed_exports: dict[str, bytes], carrier: str
) -> None:
    b = _Srv()
    try:
        name = "t.pptx" if carrier == "title" else f"t.{carrier}"
        b.drop(name, nothing_typed_exports[f"timeline-{carrier}"], restore="timeline")
        assert b.state("timeline")["dataDate"] == LTF_SD  # the restored default it must beat
        b.press("/onepager/today", {"today": TYPED})
        _typed_everywhere(b, "timeline", TYPED)
        assert b.press("/onepager/today", {"action": "clear"}) == CLEARED_T
        assert b.state("timeline")["dataDate"] == LTF_SD
    finally:
        b.close()


@pytest.mark.parametrize("carrier", ["pptx", "pdf", "xlsx"])
def test_a_typed_date_wins_after_a_compare_restore_and_its_swap(
    nothing_typed_exports: dict[str, bytes], carrier: str
) -> None:
    b = _Srv()
    try:
        # A187: the 2.5-shaped carrier (was: "compare-{carrier}", which now records both slots)
        b.drop(f"c.{carrier}", nothing_typed_exports[f"compare25-{carrier}"], restore="compare")
        assert b.state("compare")["dataDate"] == LTF2_SD
        b.press("/onepager-compare/today", {"today": TYPED})
        _typed_everywhere(b, "compare", TYPED)
        assert b.press("/onepager-compare/swap", {}) == "Prior and current swapped."
        _typed_everywhere(b, "compare", TYPED)
        # cleared: the new CURRENT is the restored PRIOR, whose date no export records (L1) — a
        # restored list without a recorded date keeps 2.5's rule (lead ruling, LODESTAR 2.6)
        assert b.press("/onepager-compare/today", {"action": "clear"}) == (
            "Data date cleared — the red line is drawn at the computer's date: the restored file "
            "does not record the CURRENT schedule's status date. Load the schedule itself to use "
            "it."
        )
        assert b.state("compare")["dataDate"] == CLOCK.isoformat()
    finally:
        b.close()


# ── T8 (DESIGN-DD-v3 §6, R-180 Q10): an AST census of src/ — a status date is SET in exactly two
#    places, and POLARIS² (web/app.py) reaches none of DD's seam (A3: its lists never carry one) ──
SRC = Path(__file__).resolve().parents[2] / "src" / "schedule_forensics"
STATUS_SETTERS = {
    ("web/lodestar_schedule.py", "document"),
    ("reports/session_payload.py", "schedule_from_record"),
    # LODESTAR 2.7 (build 2, item 9): a Timeline of several schedules' merged document takes the
    # LATEST of its parts' status dates — each set by one of the two doors above — or none
    ("web/lodestar_schedule.py", "merge"),
}
DD_SEAM = {
    "page_doc",
    "page_status_date",
    "status_unrecorded",
    "data_date",
    "data_date_basis",
    "basis_words",
    "DATA_DATE_CHOSEN",
    "DATA_DATE_STATUS",
    "DATA_DATE_CLOCK",
    "DATA_DATE_UNRECORDED",
    # LODESTAR 2.7 (build 2, item 9): a Timeline of several schedules, one with no status date
    "DATA_DATE_UNSTATED",
    "unstated_files",
}


def _status_date_setters() -> set[tuple[str, str]]:
    """Every (module, enclosing function) whose ``OnePagerDoc(...)`` / ``replace(...)`` call
    names ``status_date=`` — or builds an ``OnePagerDoc`` with enough positional arguments to
    reach the field (it is the LAST one)."""
    import ast
    import dataclasses

    from schedule_forensics.reports.onepager import OnePagerDoc

    reach = [f.name for f in dataclasses.fields(OnePagerDoc)].index("status_date")
    found: set[tuple[str, str]] = set()
    for path in sorted(SRC.rglob("*.py")):
        rel = path.relative_to(SRC).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        owner: dict[ast.AST, str] = {}
        for fn in ast.walk(tree):  # outermost first: a nested helper counts as its owner
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for inner in ast.walk(fn):
                    if inner is not fn:
                        owner.setdefault(inner, fn.name)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = (
                f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            )
            if name not in ("OnePagerDoc", "replace"):
                continue
            named = any(k.arg == "status_date" for k in node.keywords)
            positional = name == "OnePagerDoc" and len(node.args) > reach
            if named or positional:
                found.add((rel, owner.get(node, "<module>")))
    return found


def test_a_status_date_is_set_only_by_the_schedule_door_and_the_record_reader() -> None:
    assert _status_date_setters() == STATUS_SETTERS


def test_polaris_reaches_none_of_the_data_date_seam() -> None:
    import ast

    # app.py and every file its routes moved to (ADR-0599)
    trees = [ast.parse(path.read_text(encoding="utf-8")) for path in route_layer.files()]
    imported: set[str] = set()
    modules: set[str] = set()
    for node in (n for tree in trees for n in ast.walk(tree)):
        if isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            modules |= {a.name for a in node.names}
    assert not imported & DD_SEAM, imported & DD_SEAM
    assert "schedule_forensics.web.lodestar_schedule" not in modules
    assert "lodestar_schedule" not in imported
    # the census reads real imports: POLARIS² does reach the shared One-Pager modules
    assert "schedule_forensics.web.onepager" in modules and "onepager_actions" in imported


# ══ DD-FIX1 (session 20, lead A186; ROUND 2 of R-187): the surviving mutants of DD-V1's campaign ══
# DD-V1 (Fable) found the build RIGHT at each of these places and the witnesses above BLIND to
# them: each mutant below changed ONE thing in a COPY of the built src and the module's 40 tests
# stayed green. Each test here is red BY NAME on its mutant (the lead's note names them) and green
# on the build. Where a mutant is no change any door can show, it is pinned where it CAN be seen
# (V2b-none: ``status_unrecorded(None) is False`` at the predicate; V3: every spelling of the
# page through the page doors) — this header said the note "says so with the printed reason", and
# the module prints none (DD-RV1 TEXT, WP-3). V1 (``data_date_basis``'s ``== today`` read as
# ``is not None``) has NO witness: DD-RV1 read it EQUIVALENT from its three callers — each hands
# it the page's own ``data_date()``, so untyped with a status date means today == that date — and
# its 62 tests cannot refute it (a reading, not re-derived here: UNVERIFIED by a run). Oracles
# stay hand-typed (dates, words).
JACKED = (FIXTURES / "mspdi" / "jacked_up_schedule_1.xml").read_bytes()  # NO <StatusDate> (T1)
ALL_SLIDES = re.compile(r"ppt/slides/slide\d+\.xml")
WHOLE_BRACKET = re.compile(r"the data date is \d{4}-\d\d-\d\d \(([^)]*)\)")


def _legends(pptx: bytes) -> list[str]:
    """The legend date of EVERY slide of a deck, as the slide SHOWS it (``Data date (m/d/yy)``)."""
    z = zipfile.ZipFile(io.BytesIO(pptx))
    out: list[str] = []
    for n in sorted(z.namelist()):
        if ALL_SLIDES.fullmatch(n):
            out += re.findall(r"<a:t>Data date \((\d+/\d+/\d+)\)</a:t>", z.read(n).decode())
    return out


def _pdf_drawn(pdf: bytes) -> dict[str, list[str]]:
    """The dates a PDF slide DRAWS, from its inflated content streams: the legend entry, the red
    line's own caption, and the header line (its ``data date`` field, ISO)."""
    body = _inflated("pdf", pdf)
    return {
        "legend": [m.decode() for m in re.findall(rb"\(Data date \\\((\d+/\d+/\d+)\\\)\)", body)],
        "line": [m.decode() for m in re.findall(rb"\(DATA DATE (\d+/\d+/\d+)\)", body)],
        "head": [m.decode() for m in re.findall(rb"data date (\d{4}-\d\d-\d\d) ", body)],
    }


def _bracket(s: _Srv, path: str) -> str:
    """The takeaway's own words for where the data date came from: what follows the date."""
    found = WHOLE_BRACKET.findall(s.text(path))
    assert len(found) == 1, (path, found)
    return found[0]


def _api_preview(s: _Srv, **kw: Any) -> str:
    r = request(
        s.port,
        "POST",
        "/api/preview",
        body=json.dumps(kw).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=120,
    )
    return str(json.loads(r.body)["dataDate"])


def _plain_timeline(s: _Srv, data: bytes = JACKED) -> None:
    """A Timeline schedule through the standard fields (no status date in the default file)."""
    s.drop("plain.xml", data)
    s.press("/onepager/mapping", {"slot": "list", "lane": "std:WBS", "include": "std:Active"})


def _plain_slot(s: _Srv, slot: str, data: bytes = JACKED) -> None:
    s.drop("plain.xml", data, slot)
    s.press("/onepager-compare/mapping", {"slot": slot, "lane": "std:WBS", "include": "std:Active"})


# ── V4 (DD-V1's first): a Compare EXPORT draws the CURRENT schedule's status date ───────────────
#    the Compare export routes are /export/<fmt>/onepager-compare — a route that ends the way the
#    page does; the mutant took the Timeline's date for them and the 40 tests drew none of it.
@pytest.mark.parametrize("fmt", ["pptx", "pdf"])
def test_a_compare_export_draws_the_current_schedules_status_date(srv: _Srv, fmt: str) -> None:
    _timeline(srv)  # the Timeline holds LTF: 2025-02-07 — a DIFFERENT status date from Compare's
    _pair(srv)  # Compare: PRIOR LTF (2025-02-07), CURRENT LTF2 (2025-03-10)
    assert srv.state("timeline")["dataDate"] == LTF_SD
    assert srv.state("compare")["dataDate"] == LTF2_SD
    blob = srv.export(fmt, "compare")
    other = srv.export(fmt, "timeline")
    if fmt == "pptx":
        assert _legends(blob) and set(_legends(blob)) == {"3/10/25"}, _legends(blob)
        assert _legends(other) and set(_legends(other)) == {"2/7/25"}, _legends(other)
    else:
        assert _pdf_drawn(blob) == {"legend": ["3/10/25"], "line": ["3/10/25"], "head": [LTF2_SD]}
        assert _pdf_drawn(other) == {"legend": ["2/7/25"], "line": ["2/7/25"], "head": [LTF_SD]}


def test_a_compare_export_draws_the_computers_date_when_the_current_has_no_status_date(
    srv: _Srv,
) -> None:
    """The other half of V4: a CURRENT without a status date draws the CLOCK on the Compare export
    even though the Timeline holds a status date (the mutant drew the Timeline's)."""
    _timeline(srv)
    # RE-PINNED (2.6/5): a PRIOR WITH a status date would now give its own — was:
    #   srv.drop("Large_Test_File.xml", LTF, "prior") (+ its mapping)
    _plain_slot(srv, "prior")  # a PRIOR schedule WITHOUT a status date: neither slot has one
    srv.drop("list.xlsx", LIST_XLSX, "current")
    assert srv.state("compare")["dataDate"] == CLOCK.isoformat()
    assert set(_legends(srv.export("pptx", "compare"))) == {"9/1/26"}
    assert _pdf_drawn(srv.export("pdf", "compare"))["legend"] == ["9/1/26"]
    assert set(_legends(srv.export("pptx", "timeline"))) == {"2/7/25"}  # the Timeline's own


def test_the_compare_excel_export_names_the_current_status_date_only_in_its_record(
    srv: _Srv,
) -> None:
    """The Excel export DRAWS no data date, but it is not date-free: its status date is the
    record's, a cell, taken from the document, and the CURRENT's — never the Timeline's and never
    the clock (this test). V4 changes no byte of the workbook ON THIS PAIR; it would on a pair whose
    slide count moves with the data date (the Notes sheet states that count, because the workbook
    is built from the deck laid out at the data date) — see the DD-FIX3 witnesses (T-1)."""
    # RE-PINNED BY NAME (DD-FIX3, R-192, DD-V2's TEXT-1): the docstring was
    #   """The Excel export DRAWS no data date: its status date is the record's, a cell, taken from
    #   the document — so V4 (a different date for the export route) changes NO byte of it. Pinned
    #   as the printed reason that V4 needs no xlsx witness: every date the workbook holds is the
    #   CURRENT's, never the Timeline's and never the clock."""
    # which pinned a FALSE equivalence in general (X1 / X2 survived it); its assertions below stand.
    _timeline(srv)
    _pair(srv)
    body = _inflated("xlsx", srv.export("xlsx", "compare"))
    assert LTF2_SD.encode() in body  # the CURRENT's status date, in the record's settings sheet
    assert CLOCK.isoformat().encode() not in body and b"9/1/26" not in body
    # (the PRIOR's, 2025-02-07, is the Timeline's date AND the prior's: LAW 1's byte test is
    # test_the_record_carries_only_the_drawn_slots_status_date's, on a session with no Timeline)


# ── V8 (DD-V1): under a TYPED date the Title names no status date either (L1, both pages) ─────────
@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_typed_date_leaves_the_title_with_no_status_date_as_the_record_has_none(
    srv: _Srv, page: str
) -> None:
    if page == "timeline":
        _timeline(srv)
        press = "/onepager/today"
    else:
        _pair(srv)
        press = "/onepager-compare/today"
    srv.press(press, {"today": TYPED})
    deck = srv.export("pptx", page)
    assert _record(deck)["today"] == TYPED and _statuses(_record(deck)) == {}
    assert "status" not in _title(deck)  # the Title carries the record's key, never its own
    srv.press(press, {"action": "clear"})  # positive control: nothing typed -> the Title has it
    # RE-PINNED (2.6/5, A187) — was: == {"current": LTF2_SD} on Compare (each slot's own now)
    want = {"list": LTF_SD} if page == "timeline" else {"prior": LTF_SD, "current": LTF2_SD}
    assert _title(srv.export("pptx", page))["status"] == want


# ── V19 (DD-V1): a preview decides each page's date from THAT page's document ───────────────────
def test_a_preview_decides_each_pages_date_from_that_pages_document(srv: _Srv) -> None:
    _timeline(srv)  # Timeline: LTF, 2025-02-07
    _pair(srv)  # Compare: CURRENT LTF2, 2025-03-10
    win = ["2024-06-01", "2025-06-30"]
    assert _api_preview(srv, page="compare", window=win) == LTF2_SD
    assert _api_preview(srv, page="timeline", window=win) == LTF_SD
    assert _api_preview(srv, page="compare", window=win, today="2025-03-01") == "2025-03-01"
    fresh = _Srv()
    try:  # the example pair (a page with nothing loaded) carries no status date: the clock
        assert _api_preview(fresh, page="compare", example=True) == CLOCK.isoformat()
    finally:
        fresh.close()
    assert srv.state("compare")["dataDate"] == LTF2_SD  # the session itself is untouched


# ── V24 (DD-V1): a Title's status date lands in ITS slot only — never in the PRIOR's ────────────
def test_a_compare_deck_without_its_record_gives_the_status_date_to_the_current_slot_only(
    nothing_typed_exports: dict[str, bytes],
) -> None:
    # RE-PINNED (2.6/5, A187 — ADR-0571 limit 1 lifted): each slot's own date, each in ITS slot.
    # Was: Title {"current": LTF2_SD}; restored PRIOR.status_date is None ("in no byte").
    deck = without_record(nothing_typed_exports["compare-pptx"])
    assert _title(deck)["status"] == {"prior": LTF_SD, "current": LTF2_SD}  # per slot
    b = _Srv()
    try:
        b.drop("c.pptx", deck, restore="compare")
        assert b.st.onepager_current is not None and b.st.onepager_prior is not None
        assert b.st.onepager_current.status_date == dt.date.fromisoformat(LTF2_SD)
        assert b.st.onepager_prior.status_date == dt.date.fromisoformat(LTF_SD)  # not swapped
        assert b.state("compare")["dataDate"] == LTF2_SD
    finally:
        b.close()


# ── V2 / V2b (DD-V1): status_unrecorded's four conjuncts, each pinned at the predicate ───────────
def test_status_unrecorded_is_true_only_for_a_restored_derived_list_without_a_status_date(
    srv: _Srv,
) -> None:
    from dataclasses import replace

    from schedule_forensics.web.onepager_common import status_unrecorded

    _timeline(srv)
    held = srv.st.onepager
    assert held is not None and held.schedule is not None and held.status_date is not None
    assert held.derived and held.schedule_digest
    # the one TRUE shape: restored from its record (no schedule, no digest), derived, no date
    gone = replace(held, schedule=None, schedule_digest="", status_date=None)
    assert status_unrecorded(gone) is True
    assert status_unrecorded(replace(gone, status_date=held.status_date)) is False  # it has one
    assert status_unrecorded(replace(gone, schedule_digest=held.schedule_digest)) is False  # V2
    assert status_unrecorded(replace(gone, derived="")) is False  # an Excel list's shape
    # the schedule conjunct is unreachable through the doors (a held schedule always has its
    # digest) but is the predicate's own word for "restored": pinned where it can be seen
    assert status_unrecorded(replace(gone, schedule=held.schedule)) is False
    assert status_unrecorded(held) is False and status_unrecorded(None) is False
    srv.drop("list.xlsx", LIST_XLSX, "prior")  # a real Excel list (restored or loaded alike)
    assert srv.st.onepager_prior is not None and srv.st.onepager_prior.derived == ""
    assert status_unrecorded(srv.st.onepager_prior) is False


def test_a_schedule_the_log_let_go_is_not_called_a_restored_file(srv: _Srv) -> None:
    """V2 through the page: a schedule WITHOUT a status date that the session log let go
    (``replace(doc, schedule=None)``: the digest is kept — G36) says the computer's date plainly;
    only a list RESTORED from a record (no digest) says the restored file does not record it."""
    from dataclasses import replace

    _plain_timeline(srv)
    held = srv.st.onepager
    assert held is not None and held.status_date is None and held.schedule_digest
    assert srv.state("timeline")["dataDate"] == CLOCK.isoformat()
    srv.st.onepager = replace(held, schedule=None)  # what ``bound`` does past MAX_HELD
    assert _bracket(srv, "/onepager") == "the computer's date"
    assert srv.press("/onepager/today", {"action": "clear"}) == (
        "Data date cleared — the red line is drawn at the computer's date."
    )
    srv.st.onepager = replace(held, schedule=None, schedule_digest="")  # restored from a record
    assert _bracket(srv, "/onepager") == (
        "the computer's date: the restored file does not record this schedule's status date"
    )
    assert srv.press("/onepager/today", {"action": "clear"}) == (
        "Data date cleared — the red line is drawn at the computer's date: the restored file "
        "does not record this schedule's status date. Load the schedule itself to use it."
    )


# ── V41 (DD-V1): the takeaway's "restored file does not record …" names the page's own schedule ──
def test_the_takeaway_names_whose_status_date_a_restored_file_does_not_record(
    nothing_typed_exports: dict[str, bytes],
) -> None:
    c = _Srv()
    try:  # Compare: restored, Swap -> the new CURRENT is the restored PRIOR (no recorded date)
        # A187: the 2.5-shaped carrier (was: "compare-pptx", which now records both slots)
        c.drop("c.pptx", nothing_typed_exports["compare25-pptx"], restore="compare")
        c.press("/onepager-compare/swap", {})
        assert _bracket(c, "/onepager-compare") == (  # 2.5's rule kept (lead ruling, 2.6)
            "the computer's date: the restored file does not record the CURRENT schedule's "
            "status date"
        )
    finally:
        c.close()
    t = _Srv()
    try:  # Timeline: a TYPED export restored holds no status date -> cleared, the page says why
        _timeline(t)
        t.press("/onepager/today", {"today": LTF_SD})
        typed_deck = t.export("pptx", "timeline")
    finally:
        t.close()
    d = _Srv()
    try:
        d.drop("t.pptx", typed_deck, restore="timeline")
        d.press("/onepager/today", {"action": "clear"})
        assert _bracket(d, "/onepager") == (
            "the computer's date: the restored file does not record this schedule's status date"
        )
    finally:
        d.close()


# ── V11 (DD-V1): clearing on a page whose document has none, while ANOTHER document has one ─────
def test_clearing_on_a_page_without_a_status_date_says_it_follows_the_others(srv: _Srv) -> None:
    want = (
        "Data date cleared — on this page the red line is drawn at the computer's date; each page "
        "follows its own schedule's status date, or the computer's date where it has none."
    )
    srv.drop("list.xlsx", LIST_XLSX)  # the Timeline: an Excel list — no status date
    _pair(srv)  # Compare: both schedules carry one
    srv.press("/onepager/today", {"today": TYPED})
    assert srv.press("/onepager/today", {"action": "clear"}) == want
    assert srv.state("timeline")["dataDate"] == CLOCK.isoformat()
    srv.press("/onepager-compare/today", {"today": TYPED})
    assert srv.press("/onepager-compare/today", {"action": "clear"}) == (
        "Data date cleared — on this page the red line is drawn at the CURRENT schedule's "
        f"status date, {LTF2_SD}; each page follows its own schedule's status date, or the "
        "computer's date where it has none."
    )
    # RE-PINNED (2.6/5) — was: "the same words on Compare when it is CURRENT that holds no status
    # date (a PRIOR's does)" == want; a PRIOR's date is now the page's own:
    s2 = _Srv()
    try:
        s2.drop("Large_Test_File.xml", LTF, "prior")
        s2.press("/onepager-compare/mapping", {"slot": "prior", "lane": LANE, "include": FLAG})
        s2.drop("list.xlsx", LIST_XLSX, "current")
        s2.press("/onepager-compare/today", {"today": TYPED})
        assert s2.press("/onepager-compare/today", {"action": "clear"}) == (
            "Data date cleared — on this page the red line is drawn at the PRIOR schedule's status "
            f"date, the only one of the two, {LTF_SD}; each page follows its own schedule's status "
            "date, or the computer's date where it has none."
        )
        # ... and the old words where NEITHER Compare slot holds one (the Timeline holds one)
        s2.drop("Large_Test_File.xml", LTF)
        s2.press("/onepager/mapping", {"slot": "list", "lane": LANE, "include": FLAG})
        _plain_slot(s2, "prior")
        s2.press("/onepager-compare/today", {"today": TYPED})
        assert s2.press("/onepager-compare/today", {"action": "clear"}) == want
    finally:
        s2.close()


# ── V12 / V12b (DD-V1): what Swap says of the date — W7c, and nothing when it did not move ──────
def test_swap_to_a_current_without_a_status_date_says_the_computers_date(srv: _Srv) -> None:
    # RE-PINNED (2.6/5): W7c ("Prior and current swapped. The data date is now the computer's
    # date.") and W7 ("… now the CURRENT schedule's status date, {LTF2_SD}.") are gone — the
    # date the page starts at is the only status date of the two, whichever slot holds it, so
    # Swap never moves it. Was: after each Swap below, w7c and CLOCK; after the swap back, W7.
    stays = (
        "Prior and current swapped. The data date stays at the PRIOR schedule's status date, the "
        "only one of the two, {}."
    )
    # the PRIOR is an Excel list, the CURRENT a schedule WITH a date: Swap makes the list CURRENT
    srv.drop("list.xlsx", LIST_XLSX, "prior")
    srv.drop("Large_Test_File.xml", LTF, "current")
    srv.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
    assert srv.state("compare")["dataDate"] == LTF_SD
    assert srv.press("/onepager-compare/swap", {}) == stays.format(LTF_SD)
    assert srv.state("compare")["dataDate"] == LTF_SD
    # a schedule WITHOUT a status date is the new CURRENT (jacked_up_schedule_1: none)
    s2 = _Srv()
    try:
        _plain_slot(s2, "prior")
        s2.drop("Large_Test_File2.xml", LTF2, "current")
        s2.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
        assert s2.press("/onepager-compare/swap", {}) == stays.format(LTF2_SD)
        assert s2.state("compare")["dataDate"] == LTF2_SD
        assert s2.press("/onepager-compare/swap", {}) == (
            "Prior and current swapped. The data date stays at the CURRENT schedule's status "
            f"date, {LTF2_SD}."
        )
        assert s2.state("compare")["dataDate"] == LTF2_SD
    finally:
        s2.close()


def test_swap_says_nothing_of_the_date_when_it_did_not_move(srv: _Srv) -> None:
    plain = "Prior and current swapped."
    # EQUAL status dates (the same file in both slots): the date is the same before and after
    for slot in ("prior", "current"):
        srv.drop("Large_Test_File.xml", LTF, slot)
        srv.press("/onepager-compare/mapping", {"slot": slot, "lane": LANE, "include": FLAG})
    assert srv.state("compare")["dataDate"] == LTF_SD
    # RE-PINNED (2.6/5) — was: == plain. Swap now says the date stays (the lead's ruling)
    assert srv.press("/onepager-compare/swap", {}) == (
        f"{plain} The data date stays at the CURRENT schedule's status date, {LTF_SD}."
    )
    assert srv.state("compare")["dataDate"] == LTF_SD
    # NEITHER has one: two Excel lists, and two schedules without a status date
    s2 = _Srv()
    try:
        s2.drop("list.xlsx", LIST_XLSX, "prior")
        s2.drop("list.xlsx", LIST_XLSX, "current")
        assert s2.press("/onepager-compare/swap", {}) == plain
    finally:
        s2.close()
    s3 = _Srv()
    try:
        _plain_slot(s3, "prior")
        _plain_slot(s3, "current")
        assert s3.press("/onepager-compare/swap", {}) == plain
    finally:
        s3.close()


# ── V16 (DD-V1): the way back is NAMED for what it returns to (W3's two labels) ────────────────
def test_the_data_date_control_names_what_clearing_returns_to(srv: _Srv) -> None:
    _timeline(srv)
    srv.press("/onepager/today", {"today": TYPED})
    page = srv.text("/onepager")
    assert "File's status date" in page and "Computer's date" not in page
    _pair(srv)
    assert "File's status date" in srv.text("/onepager-compare")  # typed: ONE date, both pages
    srv.press("/onepager/today", {"action": "clear"})
    assert "File's status date" not in srv.text("/onepager")  # nothing typed: no way back to show
    ex = _Srv()
    try:  # an Excel list (no status date): the way back is the computer's date
        ex.drop("list.xlsx", LIST_XLSX)
        ex.press("/onepager/today", {"today": TYPED})
        page = ex.text("/onepager")
        assert "Computer's date" in page and "File's status date" not in page
    finally:
        ex.close()
    pl = _Srv()
    try:  # a schedule without one: the same
        _plain_timeline(pl)
        pl.press("/onepager/today", {"today": TYPED})
        page = pl.text("/onepager")
        assert "Computer's date" in page and "File's status date" not in page
    finally:
        pl.close()


# ── V13 (DD-V1): W6 only when the CURRENT is strictly EARLIER than the PRIOR ────────────────────
def test_the_reversed_roles_alert_needs_a_strictly_earlier_current_with_both_dates(
    srv: _Srv,
) -> None:
    _pair(srv)  # PRIOR 2025-02-07 < CURRENT 2025-03-10: the right way round
    assert _alerts(srv) == [] and "is earlier than the PRIOR's" not in srv.text("/onepager-compare")
    for slot in ("prior", "current"):  # EQUAL dates: the same file twice
        srv.drop("Large_Test_File.xml", LTF, slot)
        srv.press("/onepager-compare/mapping", {"slot": slot, "lane": LANE, "include": FLAG})
    assert srv.state("compare")["dataDate"] == LTF_SD
    assert _alerts(srv) == []
    assert "is earlier than the PRIOR's" not in srv.text("/onepager-compare")
    srv.press("/onepager-compare/today", {"today": TYPED})  # typed: equal still says nothing
    assert _alerts(srv) == []
    # a missing date on either side says nothing (a schedule without one; an Excel list)
    a = _Srv()
    try:
        a.drop("Large_Test_File2.xml", LTF2, "prior")
        a.press("/onepager-compare/mapping", {"slot": "prior", "lane": LANE, "include": FLAG})
        _plain_slot(a, "current")
        assert _alerts(a) == []
        a.drop("list.xlsx", LIST_XLSX, "current")
        assert _alerts(a) == []
    finally:
        a.close()
    b = _Srv()
    try:
        _plain_slot(b, "prior")
        b.drop("Large_Test_File.xml", LTF, "current")
        b.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
        assert _alerts(b) == []
    finally:
        b.close()


# ── V10 (DD-V1): W8 is said only when NOTHING was typed in the export ──────────────────────────
def test_a_typed_export_restored_says_the_data_date_it_carries_not_the_status_date_words(
    srv: _Srv,
) -> None:
    _timeline(srv)
    srv.press("/onepager/today", {"today": TYPED})
    deck = srv.export("pptx", "timeline")
    b = _Srv()
    try:
        _pair(b)  # the session already holds documents with status dates (W8's own condition)
        msg = b.drop("t.pptx", deck, restore="timeline")
        assert "No data date was set in the export" not in msg, msg
        assert msg.endswith(f"Data date {TYPED} and marking CUI applied to both pages."), msg
        assert b.state("timeline")["dataDate"] == TYPED
    finally:
        b.close()


# ── V36 (DD-V1): the status date is part of the document's EQUALITY (DESIGN §10 Q2: re-pin, not
#    compare=False) — a round trip that loses it is a difference a ``==`` must see ──────────────
def test_two_documents_that_differ_only_in_their_status_date_are_not_equal(srv: _Srv) -> None:
    import dataclasses
    from dataclasses import replace

    _timeline(srv)
    doc = srv.st.onepager
    assert doc is not None and doc.status_date is not None
    other = replace(doc, status_date=doc.status_date + dt.timedelta(days=1))
    assert other != doc and replace(doc, status_date=None) != doc
    assert replace(doc, status_date=doc.status_date) == doc  # the control: equal when equal
    field = next(f for f in dataclasses.fields(doc) if f.name == "status_date")
    assert field.compare is True and field.repr is False  # compared, never printed (L3)


# ── V40 (DD-V1): the launch tile names a page's date by its OWN basis ───────────────────────────
def test_the_launch_tile_says_file_status_date_only_when_every_page_has_one(
    srv: _Srv,
) -> None:
    # the Timeline holds a status date; Compare holds two Excel lists (the computer's date)
    srv.drop("Large_Test_File.xml", LTF, "")
    srv.press("/onepager/mapping", {"slot": "list", "lane": LANE, "include": FLAG})
    srv.drop("a.xlsx", LIST_XLSX, "prior")
    srv.drop("b.xlsx", LIST_XLSX, "current")
    tile = srv.text("/launch")
    assert f"Timeline {LTF_SD} · Compare {CLOCK.isoformat()}" in tile
    assert "file status date" not in tile and f"{LTF_SD} · computer date" not in tile
    # the SAME two dates (the clock IS the Timeline's status date): the bases still differ, so
    # the tile must not say "file status date" for the page that has none
    eq = _Srv(clock=dt.date.fromisoformat(LTF_SD))
    try:
        eq.drop("Large_Test_File.xml", LTF, "")
        eq.press("/onepager/mapping", {"slot": "list", "lane": LANE, "include": FLAG})
        eq.drop("a.xlsx", LIST_XLSX, "prior")
        eq.drop("b.xlsx", LIST_XLSX, "current")
        tile = eq.text("/launch")
        assert f"Timeline {LTF_SD} · Compare {LTF_SD}" in tile and "file status date" not in tile
    finally:
        eq.close()
    # an Excel Timeline beside a schedule's Compare: each page named
    ex = _Srv()
    try:
        ex.drop("list.xlsx", LIST_XLSX)
        _pair(ex)
        assert f"Timeline {CLOCK.isoformat()} · Compare {LTF2_SD}" in ex.text("/launch")
    finally:
        ex.close()
    # a Timeline alone, no status date: today's tile
    pl = _Srv()
    try:
        _plain_timeline(pl)
        assert f"{CLOCK.isoformat()} · computer date" in pl.text("/launch")
    finally:
        pl.close()
    # only the pages that HOLD a list are named: Compare alone (both slots), a PRIOR alone beside
    # a Timeline, a CURRENT alone beside an Excel Timeline
    only = _Srv()
    try:
        _pair(only)
        assert f"{LTF2_SD} · file status date" in only.text("/launch")
        assert f"Timeline {CLOCK.isoformat()}" not in only.text("/launch")
    finally:
        only.close()
    pr = _Srv()
    try:
        pr.drop("Large_Test_File.xml", LTF, "")
        pr.press("/onepager/mapping", {"slot": "list", "lane": LANE, "include": FLAG})
        pr.drop("Large_Test_File.xml", LTF, "prior")
        pr.press("/onepager-compare/mapping", {"slot": "prior", "lane": LANE, "include": FLAG})
        assert f"{LTF_SD} · file status date" in pr.text("/launch")
        assert f"Compare {CLOCK.isoformat()}" not in pr.text("/launch")
    finally:
        pr.close()
    cu = _Srv()
    try:
        cu.drop("list.xlsx", LIST_XLSX)
        cu.drop("Large_Test_File2.xml", LTF2, "current")
        cu.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
        assert f"Timeline {CLOCK.isoformat()} · Compare {LTF2_SD}" in cu.text("/launch")
    finally:
        cu.close()


# ── V3 (DD-V1): ``page_doc`` reads a page as ``lodestar_actions.page_of`` reads it ──────────────
def test_page_doc_reads_every_spelling_of_the_compare_page(srv: _Srv) -> None:
    from schedule_forensics.web.lodestar_actions import page_of
    from schedule_forensics.web.onepager_common import page_doc, page_status_date

    _timeline(srv)
    _pair(srv)
    for spelling in ("compare", "onepager-compare", "/onepager-compare", " Compare "):
        assert page_of(spelling) == "compare"
        assert page_doc(srv.st, spelling) is srv.st.onepager_current, spelling
        assert page_status_date(srv.st, spelling) == dt.date.fromisoformat(LTF2_SD)
    for spelling in ("timeline", "onepager", "", None, "/onepager"):
        assert page_of(spelling) == "timeline"
        assert page_doc(srv.st, spelling or "") is srv.st.onepager, spelling
    assert page_status_date(srv.st, "timeline") == dt.date.fromisoformat(LTF_SD)


# ══ DD-FIX3 (session 20, lead A186; R-192): DD-V2's survivors on the NUMBERS seam ═════════════════
# DD-V2 (Fable) changed ONE thing in a COPY of the built src and the module's 62 tests stayed green:
#   X1   the Compare Excel route took the TIMELINE's data date (T-1)
#   X2   the Timeline Excel route took the clock, not the page's date (T-1)
#   X4a / X4b  the status date read one minute / eight hours early, so a 00:00 / 07:00 stamp drew
#        the DAY BEFORE (T-2)
#   Z2a  the JSON answer of POST /api/<action> asked the Timeline's date for a Compare page (T-4)
#   X14 / X15  the per-page ``dataDateStatus`` key and the clear button's label took the Timeline's
#   document for every page (T-3).
# Each test below is red BY NAME on its mutants (the lead's note names them) and green on the build.
# The oracles are the ones above: a hand-typed date, the file's own ``<StatusDate>`` by ElementTree,
# the export's bytes opened by ``zipfile`` — and, for T-1, the deck the SAME session draws.
HARD_NOW = dt.date(2026, 12, 12)  # a clock LATER than every Hard_File status date (2026-07-07 …)
SLIDES_SENTENCE = re.compile(rb"This (?:comparison|schedule) needs (\d+) slides")


def _hard(name: str) -> bytes:
    rel = f"golden/fuse_hardfile/{name}.mspdi.xml.gz"
    return gzip.decompress((FIXTURES / rel).read_bytes())


def _deck_slides(pptx: bytes) -> int:
    z = zipfile.ZipFile(io.BytesIO(pptx))
    return sum(1 for n in z.namelist() if ALL_SLIDES.fullmatch(n))


def _workbook_slides(xlsx: bytes) -> int | None:
    """The slide count the workbook's Notes sheet STATES (``None``: it says ``none``, one slide)."""
    found = SLIDES_SENTENCE.findall(_inflated("xlsx", xlsx))
    assert len(found) <= 1, found
    return int(found[0]) if found else None


def _one_page(s: _Srv, page: str) -> None:
    """Hard_File (Timeline, in ONE swimlane: ``Active``) / Hard_File_updated -> Hard_File_updated2
    (Compare, in the ``Outline Level``'s), so the page draws few enough rows that its slide count
    moves with the date. (Lead note: Compare was in ``Active`` too; with LODESTAR 2.9's taller
    lists it is three slides there at every date tried, and the count must MOVE.)"""
    if page == "timeline":
        s.drop("Hard_File.xml", _hard("Hard_File"))
        s.press(
            "/onepager/mapping", {"slot": "list", "lane": "std:Active", "include": "std:Active"}
        )
        return
    for slot, name in (("prior", "Hard_File_updated"), ("current", "Hard_File_updated2")):
        s.drop(f"{name}.xml", _hard(name), slot)
        mapping = {"slot": slot, "lane": "std:Outline Level", "include": "std:Active"}
        s.press("/onepager-compare/mapping", mapping)


# ── T-1: the Excel export's Notes sheet states the slide count of the deck AT THE PAGE'S DATE ─────
#    The workbook is built from the deck laid out at the data date, and the number of slides is a
#    function of that date (rows enter and leave the window). So the Excel export is NOT date-free:
#    X1 (the Compare route given the Timeline's date) and X2 (the Timeline route given the clock)
#    each made the workbook state a count its own PowerPoint contradicts.
def test_the_compare_workbook_states_the_slide_count_of_the_deck_at_compares_date() -> None:
    s = _Srv(clock=HARD_NOW)
    try:
        _one_page(s, "compare")  # PRIOR Hard_File_updated, CURRENT Hard_File_updated2; no Timeline
        assert (
            s.state("compare")["dataDate"] == "2026-09-10"
        )  # the CURRENT's status date, not the clock
        assert (
            _deck_slides(s.export("pptx", "compare")),
            _workbook_slides(s.export("xlsx", "compare")),
        ) == (3, 3)
        s.press("/onepager-compare/today", {"today": "2026-12-12"})  # typed: the count MOVES to 2
        assert (
            _deck_slides(s.export("pptx", "compare")),
            _workbook_slides(s.export("xlsx", "compare")),
        ) == (2, 2)
        s.press("/onepager-compare/today", {"action": "clear"})
        assert (
            _workbook_slides(s.export("xlsx", "compare"))
            == _deck_slides(s.export("pptx", "compare"))
            == 3
        )
        s.press("/onepager-compare/swap", {})  # Swap changes the CURRENT, so the date and the count
        assert _workbook_slides(s.export("xlsx", "compare")) == _deck_slides(
            s.export("pptx", "compare")
        )
    finally:
        s.close()


def test_the_timeline_workbook_states_the_slide_count_of_the_deck_at_the_timelines_date() -> None:
    s = _Srv(clock=HARD_NOW)
    try:
        _one_page(s, "timeline")  # Hard_File: status date 2026-07-07, the clock 2026-12-12
        assert s.state("timeline")["dataDate"] == "2026-07-07"
        # lead note: one slide, then two, until LODESTAR 2.9; the one-slide half is the next test's
        assert _deck_slides(s.export("pptx", "timeline")) == 2
        assert _workbook_slides(s.export("xlsx", "timeline")) == 2
        s.press("/onepager/today", {"today": "2026-12-12"})  # typed later, it needs three
        assert _deck_slides(s.export("pptx", "timeline")) == 3
        assert _workbook_slides(s.export("xlsx", "timeline")) == 3
        s.press("/onepager/today", {"action": "clear"})  # cleared: back to the status date's two
        assert _deck_slides(s.export("pptx", "timeline")) == 2
        assert _workbook_slides(s.export("xlsx", "timeline")) == 2
    finally:
        s.close()


def test_a_timeline_workbook_of_one_slide_says_none_and_counts_two_at_another_date() -> None:
    """Hard_File_updated2's critical tasks fit ONE slide at the clock's date (2026-12-12) — the
    Notes sheet then says ``none`` — and need two at an earlier one."""
    s = _Srv(clock=HARD_NOW)
    try:
        s.drop("Hard_File_updated2.xml", _hard("Hard_File_updated2"))
        s.press(
            "/onepager/mapping", {"slot": "list", "lane": "std:Active", "include": "std:Critical"}
        )
        for day, slides, said in (("2026-12-12", 1, None), ("2026-03-01", 2, 2)):
            s.press("/onepager/today", {"today": day})
            assert _deck_slides(s.export("pptx", "timeline")) == slides, day
            assert _workbook_slides(s.export("xlsx", "timeline")) == said, day
    finally:
        s.close()


def test_each_pages_workbook_follows_its_own_date_when_both_pages_hold_a_list() -> None:
    """The two routes are read together: the Timeline (Hard_File, 2026-07-07: TWO slides) and
    Compare (2026-09-10: THREE) each state their own deck's count, whichever was loaded last."""
    s = _Srv(clock=HARD_NOW)
    try:
        _one_page(s, "compare")
        _one_page(s, "timeline")
        got = {
            page: (_deck_slides(s.export("pptx", page)), _workbook_slides(s.export("xlsx", page)))
            for page in ("timeline", "compare")
        }
        assert got == {"timeline": (2, 2), "compare": (3, 3)}
    finally:
        s.close()


# ── T-2: a StatusDate stamp that is NOT 17:00 draws ITS OWN calendar day ────────────────────────
#    Every fixture above stamps 17:00 (the end of a working day), so a reader that took a minute or
#    a working day off the stamp (X4a: -1 minute; X4b: -8 hours) read the same DAY for all of them.
#    A 00:00:00 stamp is the day before under X4a and X4b; TP2_Bridge's 07:00:00 is the day before
#    under X4b; 23:59:59 is the day AFTER under any reader that rounds up. The oracle is the stamp's
#    own text, by ElementTree, and the date typed beside it (never the reader's).
TP2 = (FIXTURES / "test_projects" / "TP2_Bridge_4x10_Calendar.xml").read_bytes()
_LTF_STAMP = b"<StatusDate>2025-02-07T17:00:00</StatusDate>"


def _ltf_stamped(time: str) -> bytes:
    assert LTF.count(_LTF_STAMP) == 1  # the one stamp that is rewritten
    return LTF.replace(_LTF_STAMP, f"<StatusDate>2025-02-07T{time}</StatusDate>".encode())


STAMPS = [
    pytest.param(TP2, "2026-04-06T07:00:00", "2026-04-06", "4/6/26", id="TP2_Bridge-07:00"),
    pytest.param(_ltf_stamped("00:00:00"), "2025-02-07T00:00:00", LTF_SD, "2/7/25", id="00:00:00"),
    pytest.param(_ltf_stamped("23:59:59"), "2025-02-07T23:59:59", LTF_SD, "2/7/25", id="23:59:59"),
]


@pytest.mark.parametrize(("data", "stamp", "day", "legend"), STAMPS)
def test_a_status_date_stamp_that_is_not_five_pm_draws_its_own_calendar_day(
    srv: _Srv, data: bytes, stamp: str, day: str, legend: str
) -> None:
    assert f"<StatusDate>{stamp}</StatusDate>".encode() in data  # the stamp this case is about
    assert _oracle(data) == day and day == stamp[:10]  # the file's own text, its calendar date
    sched = sr.read_mspdi(data, "stamp.xml")
    doc = ls.document(sched, sr.FieldMapping("", "", ()), source="x", digest="d")
    assert doc.status_date is not None and doc.status_date.isoformat() == day
    _plain_timeline(srv, data)  # the live page: the state, the takeaway, the slide and the record
    st = srv.state("timeline")
    assert st["dataDate"] == day and st["dataDateStatus"] == day and st["dataDateChosen"] is False
    assert f"the data date is {day} (the file's status date)" in srv.text("/onepager")
    deck = srv.export("pptx", "timeline")
    assert set(_legends(deck)) == {legend}, _legends(deck)
    assert _statuses(_record(deck)) == {"list": day} and _title(deck)["status"] == {"list": day}


def test_a_stamp_that_is_not_five_pm_draws_its_own_day_as_the_compare_current_too(
    srv: _Srv,
) -> None:
    """The same reader serves Compare's CURRENT: its date is the stamp's own day."""
    _plain_slot(srv, "prior")  # no status date
    _plain_slot(srv, "current", _ltf_stamped("00:00:00"))
    assert srv.state("compare")["dataDate"] == LTF_SD  # not 2025-02-06
    assert set(_legends(srv.export("pptx", "compare"))) == {"2/7/25"}


# ── T-4: the JSON ANSWER of POST /api/<action> carries the PAGE's data date ─────────────────────
#    The studio repaints from the answer, not from a second GET. Z2a asked the Timeline's date for a
#    Compare page whenever the action produced an outcome (every action but a bare state read), so
#    Swap, the title, the window, undo and redo on Compare answered with the Timeline's date. It
#    shows only when the two pages' dates DIFFER: here the Timeline holds TP1 (2026-03-31), Compare
#    holds Large_Test_File -> Large_Test_File2 (2025-02-07 -> 2025-03-10).
TP1 = (FIXTURES / "test_projects" / "TP1_Library_Progressed.xml").read_bytes()
TP1_SD = "2026-03-31"  # <StatusDate>2026-03-31T17:00:00 (typed beside the file's own text)


def _api(s: _Srv, name: str, body: dict[str, str]) -> dict[str, Any]:
    r = request(
        s.port,
        "POST",
        f"/api/{name}",
        body=json.dumps(body).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=120,
    )
    assert r.status == 200, (name, r.status, r.body[:200])
    return json.loads(r.body)  # type: ignore[no-any-return]


def _answer(a: dict[str, Any]) -> tuple[Any, ...]:
    """What the studio repaints from: the page, its data date (and whether it was typed), the
    status date it follows, and the date the drawn red line sits at (``layout.today_iso``)."""
    layout = a.get("layout")
    line = layout["today_iso"] if layout else None
    return (a["page"], a["dataDate"], a["dataDateChosen"], a.get("dataDateStatus"), line)


def test_the_answer_of_a_compare_action_carries_compares_date_not_the_timelines(
    srv: _Srv,
) -> None:
    assert _oracle(TP1) == TP1_SD
    srv.drop("tp1.xml", TP1)  # the Timeline: 2026-03-31 — a date that is NOT Compare's
    _pair(srv)  # Compare: PRIOR 2025-02-07, CURRENT 2025-03-10
    assert srv.state("timeline")["dataDate"] == TP1_SD
    on_compare = ("compare", LTF2_SD, False, LTF2_SD, LTF2_SD)
    # RE-PINNED (2.6/5) — was: swapped = ("compare", LTF_SD, False, LTF_SD, LTF_SD) — Swap moved
    # the date
    swapped = ("compare", LTF2_SD, False, LTF2_SD, LTF2_SD)
    typed = ("compare", TYPED, True, LTF2_SD, TYPED)
    swap = _api(srv, "swap", {"page": "compare"})
    assert _answer(swap) == swapped and swap["dataDate"] != TP1_SD
    assert "is earlier than the PRIOR's" in json.dumps(swap)  # W6 rides in the same answer
    assert _answer(_api(srv, "swap", {"page": "compare"})) == on_compare
    assert _answer(_api(srv, "title", {"page": "compare", "title": "x"})) == on_compare
    assert _answer(_api(srv, "window", {"page": "compare", "action": "clear"})) == on_compare
    assert _answer(_api(srv, "today", {"page": "compare", "today": TYPED})) == typed
    assert _answer(_api(srv, "today", {"page": "compare", "action": "clear"})) == on_compare
    assert _answer(_api(srv, "undo", {"page": "compare"})) == typed  # the typed date is back
    assert _answer(_api(srv, "redo", {"page": "compare"})) == on_compare
    assert _answer(_api(srv, "undo", {"page": "compare"})) == typed
    assert _answer(_api(srv, "redo", {"page": "compare"})) == on_compare


def test_the_answer_of_a_timeline_action_carries_the_timelines_date_not_compares(
    srv: _Srv,
) -> None:
    srv.drop("tp1.xml", TP1)
    _pair(srv)
    on_timeline = ("timeline", TP1_SD, False, TP1_SD)
    assert _answer(_api(srv, "today", {"page": "timeline", "today": TYPED}))[:4] == (
        "timeline",
        TYPED,
        True,
        TP1_SD,
    )
    assert _answer(_api(srv, "today", {"page": "timeline", "action": "clear"}))[:4] == on_timeline
    assert _answer(_api(srv, "undo", {"page": "timeline"}))[:4] == ("timeline", TYPED, True, TP1_SD)
    assert _answer(_api(srv, "redo", {"page": "timeline"}))[:4] == on_timeline
    assert srv.state("compare")["dataDate"] == LTF2_SD  # Compare never moved


# ── T-3: the per-page ``dataDateStatus`` key and the clear button's label, where the two pages
#    DISAGREE about whether their schedule has a status date (X14, X15 took the Timeline's) ───────
def _clear_labels(s: _Srv, path: str) -> list[str]:
    """The clear button's label(s) as the page's HTML carries them (``File's status date`` /
    ``Computer's date``: what pressing it returns the data date to)."""
    page = H.unescape(request(s.port, "GET", path, timeout=60).text)
    return sorted(set(re.findall(r">\s*(File's status date|Computer's date)\s*<", page)))


def _two_excel_slots(s: _Srv) -> None:
    s.drop("a.xlsx", LIST_XLSX, "prior")
    s.drop("b.xlsx", LIST_XLSX, "current")


def test_the_status_key_and_the_clear_label_follow_each_pages_own_schedule_a(
    srv: _Srv,
) -> None:
    """The Timeline holds a schedule WITH a status date, Compare an Excel pair WITHOUT one."""
    _timeline(srv)
    _two_excel_slots(srv)
    srv.press("/onepager/today", {"today": TYPED})  # ONE typed date: both pages show the control
    on_timeline, on_compare = srv.state("timeline"), srv.state("compare")
    assert on_timeline["dataDateStatus"] == LTF_SD and "dataDateStatus" not in on_compare
    assert _clear_labels(srv, "/onepager") == ["File's status date"]
    assert _clear_labels(srv, "/onepager-compare") == ["Computer's date"]


def test_the_status_key_and_the_clear_label_follow_each_pages_own_schedule_b(
    srv: _Srv,
) -> None:
    """The Timeline holds an Excel list WITHOUT a status date, Compare a CURRENT schedule WITH."""
    srv.drop("list.xlsx", LIST_XLSX)
    srv.drop("a.xlsx", LIST_XLSX, "prior")
    srv.drop("Large_Test_File2.xml", LTF2, "current")
    srv.press("/onepager-compare/mapping", {"slot": "current", "lane": LANE, "include": FLAG})
    srv.press("/onepager/today", {"today": TYPED})
    on_timeline, on_compare = srv.state("timeline"), srv.state("compare")
    assert "dataDateStatus" not in on_timeline and on_compare["dataDateStatus"] == LTF2_SD
    assert _clear_labels(srv, "/onepager") == ["Computer's date"]
    assert _clear_labels(srv, "/onepager-compare") == ["File's status date"]


# ── LODESTAR 2.6 (the operator's request of 2026-12-18, item 5, and answer 2: "the most recent
#    .mpp" = the file with the LATEST status date): on Compare the data date starts at the LATER
#    of the PRIOR's and the CURRENT's status dates — the other's when one has none, the clock
#    when neither has one; the Timeline is unchanged; a typed date still wins. The words name the
#    file whose date it is, and the record carries THAT slot's status date (the date the slide
#    draws). Red on 4dc85376 (which drew the CURRENT's: 2025-02-07 for a reversed pair). ─────────
LATEST_PRIOR = "(the PRIOR schedule's status date, the later of the two)"


def test_compare_starts_at_the_priors_status_date_when_it_is_the_later(srv: _Srv) -> None:
    _reversed(srv)  # PRIOR LTF2 (2025-03-10), CURRENT LTF (2025-02-07)
    st = srv.state("compare")
    assert (st["dataDate"], st["dataDateChosen"], st.get("dataDateStatus")) == (
        LTF2_SD,
        False,
        LTF2_SD,
    )
    page = srv.text("/onepager-compare")
    assert f"the data date is {LTF2_SD} {LATEST_PRIOR}" in page
    assert "(the CURRENT schedule's status date)" not in page
    assert "The data date follows the CURRENT schedule" not in page  # W6 no longer claims it
    deck = srv.export("pptx", "compare")
    assert _legend(deck) == ["3/10/25"]
    # each slot's own date (lead ruling A187); the slide draws the later, the PRIOR's
    assert _statuses(_record(deck)) == {"prior": LTF2_SD, "current": LTF_SD}
    assert _title(deck)["status"] == {"prior": LTF2_SD, "current": LTF_SD}
    assert srv.state("timeline")["dataDate"] == CLOCK.isoformat()  # the Timeline: unchanged


@pytest.mark.parametrize("pair", ["right-way-round", "reversed"])
def test_a_25_shaped_record_restores_to_what_25_drew(pair: str) -> None:
    """LEAD RULING (A187): a record of 2.5's shape — ONLY the drawn slot's status date, and 2.5
    drew the CURRENT's — restores under 2.5's rule exactly (the PRIOR is "unrecorded"): the
    CURRENT's recorded date. The 2.5 record is made here from a 2.6 one by keeping only the
    CURRENT's date, which is what 4dc85376 wrote (checked against real 4dc85376 exports in the
    build notes). A plain later-of-two would draw nothing different here; the case that splits
    them is below (a restored CURRENT without a recorded date)."""
    a = _Srv()
    try:
        (_pair if pair == "right-way-round" else _reversed)(a)
        payload = sp.build_payload(a.st, "compare", program="x", today=None)
    finally:
        a.close()
    lists = payload["lodestar"]["lists"]
    drawn_25 = lists["current"]["status_date"]  # what 2.5 drew: the CURRENT's
    del lists["prior"]["status_date"]  # 2.5 never recorded the PRIOR's
    back = LodestarState(onepager_today=None)
    sp.restore_payload(back, payload, schedule_sentences=ls.schedule_sentences)
    from schedule_forensics.web.onepager_common import data_date, data_date_basis

    got = data_date(back, "compare", CLOCK)
    assert got.isoformat() == drawn_25 == (LTF2_SD if pair == "right-way-round" else LTF_SD)
    assert data_date_basis(back, "compare", got) == "status"


def test_a_restored_current_unrecorded_beside_a_live_prior_with_a_date_keeps_the_clock(
    srv: _Srv,
) -> None:
    """THE LEAD's CASE: a restored CURRENT whose export recorded no status date (a typed export)
    and a LIVE PRIOR schedule WITH one — the clock and the ``unrecorded`` words, as in 2.5; a
    plain max would have drawn the PRIOR's 2025-03-10."""
    a = _Srv()
    try:
        _pair(a)
        a.press("/onepager-compare/today", {"today": TYPED})  # a typed export records no date
        blob = a.export("pptx", "compare")
    finally:
        a.close()
    srv.drop("c.pptx", blob, restore="compare")
    srv.press("/onepager-compare/today", {"action": "clear"})
    srv.drop("Large_Test_File2.xml", LTF2, "prior")  # a live PRIOR with a status date
    srv.press("/onepager-compare/mapping", {"slot": "prior", "lane": LANE, "include": FLAG})
    assert srv.st.onepager_prior is not None
    assert srv.st.onepager_prior.status_date == dt.date.fromisoformat(LTF2_SD)
    st = srv.state("compare")
    assert (st["dataDate"], st["dataDateChosen"]) == (CLOCK.isoformat(), False)
    assert "dataDateStatus" not in st
    assert _bracket(srv, "/onepager-compare") == (
        "the computer's date: the restored file does not record the CURRENT schedule's status date"
    )
    deck = srv.export("pptx", "compare")
    # each slot's own date (A187): the live PRIOR's; the restored CURRENT still has none
    assert _statuses(_record(deck)) == {"prior": LTF2_SD}
    assert _legend(deck) == ["9/1/26"]  # the slide drew the clock ...
    again = _Srv()
    try:  # ... and its export restores to the clock, for the same reason
        again.drop("again.pptx", deck, restore="compare")
        assert again.state("compare")["dataDate"] == CLOCK.isoformat()
    finally:
        again.close()


def test_swap_leaves_the_later_status_date_where_it_is_and_says_whose_it_is(srv: _Srv) -> None:
    _pair(srv)  # PRIOR 2025-02-07, CURRENT 2025-03-10: the CURRENT's is the later
    assert srv.state("compare")["dataDate"] == LTF2_SD
    assert "(the CURRENT schedule's status date)" in srv.text("/onepager-compare")
    assert srv.press("/onepager-compare/swap", {}) == (
        "Prior and current swapped. The data date stays at the PRIOR schedule's status date, the "
        f"later of the two, {LTF2_SD}."
    )
    assert srv.state("compare")["dataDate"] == LTF2_SD  # the later date, now the PRIOR's
    assert LATEST_PRIOR in srv.text("/onepager-compare")
    cleared = (
        "Data date cleared — on this page the red line is drawn at the PRIOR schedule's status "
        f"date, the later of the two, {LTF2_SD}; each page follows its own schedule's status "
        "date, or the computer's date where it has none."
    )
    srv.press("/onepager-compare/today", {"today": TYPED})
    assert srv.state("compare")["dataDate"] == TYPED  # a typed date still wins
    assert srv.press("/onepager-compare/today", {"action": "clear"}) == cleared
    assert srv.state("compare")["dataDate"] == LTF2_SD


def test_a_prior_schedule_beside_an_excel_current_gives_its_status_date(srv: _Srv) -> None:
    srv.drop("Large_Test_File.xml", LTF, "prior")
    srv.press("/onepager-compare/mapping", {"slot": "prior", "lane": LANE, "include": FLAG})
    srv.drop("list.xlsx", LIST_XLSX, "current")
    st = srv.state("compare")
    assert st["dataDate"] == LTF_SD and st["dataDateStatus"] == LTF_SD
    words = "(the PRIOR schedule's status date, the only one of the two)"
    assert f"the data date is {LTF_SD} {words}" in srv.text("/onepager-compare")
    deck = srv.export("pptx", "compare")
    assert _statuses(_record(deck)) == {"prior": LTF_SD} and _legend(deck) == ["2/7/25"]


def test_the_later_status_slot_rule() -> None:
    """The rule itself, on bare documents: PRIOR only when its date is later than the CURRENT's
    or the CURRENT has none (and a CURRENT is loaded); a tie, or no date at all, is CURRENT."""

    class _Doc:
        def __init__(self, sd: str | None, *, restored: bool = False) -> None:
            self.status_date = dt.date.fromisoformat(sd) if sd else None
            # a restored derived list holds no schedule and no digest (``status_unrecorded``)
            self.derived, self.schedule, self.schedule_digest = (
                ("schedule", None, "") if restored else ("", object(), "d")
            )

    early, late = _Doc(LTF_SD), _Doc(LTF2_SD)
    cases = [
        (late, early, "prior"),
        (early, late, "current"),
        (early, _Doc(LTF_SD), "current"),  # a tie: the CURRENT's
        (early, _Doc(None), "prior"),
        (_Doc(None), early, "current"),
        (_Doc(None), _Doc(None), "current"),
        (late, None, "current"),  # no CURRENT loaded: no Compare slide, nothing moves
        (None, early, "current"),
    ]
    unrecorded = _Doc(None, restored=True)  # the lead's ruling: 2.5's rule, the CURRENT's
    cases += [(late, unrecorded, "current"), (unrecorded, early, "current")]
    got = [(sp.status_slot(p, c), want) for p, c, want in cases]
    assert [g for g, w in got] == [w for g, w in got]
