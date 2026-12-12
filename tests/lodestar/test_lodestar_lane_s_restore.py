"""A restore judges everything that can refuse BEFORE the session is touched, and says what it did
on the page it lands on with scripting off (LODESTAR 2.5, stage E's fix round, lane S: E-14-F1,
E-14-F2 — both confirmed by two verifiers; F1 also in the released 2.4.0).

E-14-F1 (LAW 1): a record whose data date is not ``yyyy-mm-dd`` — an export's ``today`` cell typed
over in a spreadsheet, which leaves a NUMBER there (a date typed into a General cell becomes its
serial: LibreOffice 24.2, measured by the second verifier) — answered HTTP 500 AFTER the record's
lists were on the session and BEFORE its marking was applied, with no log step: a CUI export
restored into an Unclassified session was then drawn and exported under Unclassified strips. Now
the record is refused BY NAME and the session is unchanged to the byte — every attribute the log
keeps (the lists, the links, the titles, the windows, the data date, the register, the marking)
and the log itself. The same class: the risk register was read after the marking was applied, and
a figure past any float raised ``OverflowError`` there — now read first and refused by name.

E-14-F2 (LAW 1): on the no-script form route a restore that changed the session's marking said
nothing (its sentence went only into the scripted route's toast). Now the restore's sentence is
the LANDED page's banner — escaped — on both pages.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import re
import socketserver
import threading
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from html.parser import HTMLParser

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, Reply, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager_risks import parse_risk_workbook
from schedule_forensics.web.lodestar_history import capture
from web.onepager_twin import twin_xlsx

TODAY = dt.date(2026, 9, 1)
REFUSED_DATE = "the record's data date is not a date written yyyy-mm-dd"
RISK_ROWS: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Risk", "Potential impact", "Probability", "Date of occurrence"),
    ("Alpha", "Vendor part late", "30 d", "High", "3/10/2027"),
)


@dataclass
class Live:
    server: LodestarServer
    state: LodestarState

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
        yield Live(srv, st)
    finally:
        socketserver.BaseServer.shutdown(srv)
        srv.server_close()
        thread.join(timeout=10)


def _mark(live: Live, marking: str) -> None:
    assert form(live.port, "/marking", {"marking": marking, "next": "/onepager"}).status == 303
    assert live.state.unclassified is (marking == "unclassified")


def _whole(live: Live) -> tuple[object, ...]:
    """Everything a restore could change: every attribute the log keeps, and the log's labels."""
    st = live.state
    return (
        capture(st),
        [s.label for s in st.history.past],
        [s.label for s in st.history.future],
    )


def _drop(live: Live, path: str, name: str, data: bytes, *, fetch: bool) -> Reply:
    body, ctype = multipart({}, name, data)
    headers = [("Content-Type", ctype)]
    if fetch:
        headers.append(("Accept", "application/json"))
    return request(live.port, "POST", path, body=body, headers=headers)


#: ``id -> the today cell as a spreadsheet leaves it`` (sheet XML of the cell B7).
_TYPED = {
    # a date typed into the General cell: its serial, a NUMBER cell (the second verifier's file)
    "a-typed-date-serial": b'<c r="B7" s="0"><v>46090</v></c>',
    "words": b'<c r="B7" s="0" t="inlineStr"><is><t>next Tuesday</t></is></c>',
    "no-such-day": b'<c r="B7" s="0" t="inlineStr"><is><t>2027-02-30</t></is></c>',
}


def _cui_export_with_its_date_typed_over(live: Live, cell: bytes) -> bytes:
    """The Timeline list exported as CUI with a data date, its ``today`` cell then replaced."""
    assert upload(live.port, "/onepager/upload", ROWS, "cui list.xlsx").status == 303
    _mark(live, "cui")
    window = {"today": "2027-03-01", "action": "apply"}
    assert form(live.port, "/onepager/today", window).status == 303
    exported = request(live.port, "GET", "/export/xlsx/onepager").body
    was = b'<c r="B7" s="0" t="inlineStr"><is><t>2027-03-01</t></is></c>'
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(exported)) as zin, zipfile.ZipFile(out, "w") as zout:
        hits = 0
        for member in zin.namelist():
            data = zin.read(member)
            if b"<t>today</t>" in data:
                hits += data.count(was)
                data = data.replace(was, cell)
            zout.writestr(member, data)
    assert hits == 1  # the test changes exactly the one cell
    return out.getvalue()


@pytest.mark.parametrize("fetch", [False, True], ids=["form-route", "fetch-route"])
@pytest.mark.parametrize("typed", list(_TYPED))
def test_a_record_whose_data_date_is_no_date_is_refused_and_the_session_is_unchanged(
    live: Live, typed: str, fetch: bool
) -> None:
    """LAW 1 (E-14-F1): a CUI export whose date cell was typed over, restored into an UNCLASSIFIED
    session holding another list: refused by name, no 500, nothing of the file on the session."""
    data = _cui_export_with_its_date_typed_over(live, _TYPED[typed])
    assert upload(live.port, "/onepager/upload", PRIOR_ROWS, "kept list.xlsx").status == 303
    _mark(live, "unclassified")
    before = _whole(live)
    got = _drop(live, "/onepager/restore/upload", "typed.xlsx", data, fetch=fetch)
    said = f"Nothing restored from typed.xlsx: {REFUSED_DATE}."
    if fetch:
        assert got.status == 200, got.body[:200]
        assert json.loads(got.body)["toast"]["text"] == said
    else:
        assert got.status == 303, got.body[:200]
        assert live.state.onepager_msg == said and live.state.onepager_is_error
    assert _whole(live) == before
    assert live.state.unclassified is True
    assert live.state.onepager is not None
    assert sorted(it.name for it in live.state.onepager.items) == ["Build", "Design Review", "Test"]


def test_the_refusal_never_echoes_the_typed_value() -> None:
    """LAW 1: a refusal's words are fixed — what the cell held is never repeated in them."""
    assert "{" not in sp.DATA_DATE_REFUSED and "yyyy-mm-dd" in sp.DATA_DATE_REFUSED


def _record(st: LodestarState) -> dict[str, object]:
    return json.loads(sp.payload_bytes(sp.build_payload(st, "timeline", program="t")))


@pytest.mark.parametrize("what", ["data-date", "risk-figure"])
def test_every_door_refuses_before_the_session_is_touched(live: Live, what: str) -> None:
    """The class (E-14-v2's sites): the record as every carrier hands it (``restore_payload``,
    reached by the Excel sheet, the PDF's and the PowerPoint's JSON and a stripped deck) — a data
    date that is no date, and a risk register holding a figure past any float (the reader raised
    ``OverflowError`` AFTER the lists and the marking were on the session). Refused by name; the
    session object unchanged in every attribute the log keeps."""
    assert upload(live.port, "/onepager/upload", PRIOR_ROWS, "kept list.xlsx").status == 303
    kept = live.state.onepager
    assert upload(live.port, "/onepager/upload", ROWS, "cui list.xlsx").status == 303
    body, ctype = multipart({}, "risks.xlsx", twin_xlsx(RISK_ROWS))
    got = request(
        live.port, "POST", "/onepager/risks/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert got.status == 303 and live.state.onepager_risks is not None
    _mark(live, "cui")
    rec = _record(live.state)
    body_rec = rec[sp.ROOT]
    assert isinstance(body_rec, dict)
    if what == "data-date":
        body_rec["today"] = "46090"
        reason = sp.DATA_DATE_REFUSED
    else:
        rows = body_rec["risks"]["rows"]
        assert rows[1][1][2] == "30 d"  # the impact cell of the one risk
        rows[1][1][2] = "9" * 400
        reason = sp.RISKS_REFUSED
    # into a DIFFERENT session: Unclassified, another list, no register
    other = LodestarState()
    other.onepager = kept
    other.unclassified = True
    before = capture(other)
    with pytest.raises(sp.PayloadError, match=re.escape(reason)):
        sp.restore_payload(
            other, sp.parse_payload(json.dumps(rec).encode()), risks_reader=parse_risk_workbook
        )
    assert capture(other) == before


# ── E-14-F2: the restore's sentence on the landed page, scripting off ───────────────────────────


class _Banner(HTMLParser):
    """The landed page's banner: its text, every element made INSIDE it, and the KIND of its notice
    (the first element's class and role: a pass is ``aismat-toast--pass`` / ``status``, a warning
    ``aismat-toast--warn`` / ``alert``)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.text = ""
        self.tags: list[str] = []
        self.kind: tuple[str | None, str | None] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth:
            if self.kind is None:
                got = dict(attrs)
                self.kind = (got.get("class"), got.get("role"))
            self.depth += 1
            self.tags.append(tag)
        elif ("id", "lsBanner") in attrs:
            self.depth = 1

    def handle_endtag(self, tag: str) -> None:
        if self.depth:
            self.depth -= 1

    def handle_data(self, data: str) -> None:
        if self.depth:
            self.text += data


def _banner(page: str) -> _Banner:
    got = _Banner()
    got.feed(page)
    return got


#: A list's file name holding the marks HTML gives meaning to that a browser's upload carries
#: whole (a ``/`` is a path the name is cut at; the probe's multipart quotes the name in ``"``).
_MARKED = "Q1 <b>bold<b> & 'single'.xlsx"


@pytest.mark.parametrize("exported_from", ["timeline", "compare"])
def test_a_restore_that_changes_the_marking_says_so_on_the_landed_page_with_scripting_off(
    live: Live, exported_from: str
) -> None:
    """LAW 1 (E-14-F2): a CUI export restored through the Timeline's plain form (no script) into
    an UNCLASSIFIED session: the page it lands on — the Timeline, or Compare for a Compare
    export — carries the restore's sentence, "marking CUI applied to both pages" included,
    ESCAPED (a list named with the five marks makes no element).

    PIN MOVED BY NAME (lane S fixer 2, the operator's ruling R-105: a file may RAISE the
    session's marking, NEVER lower it): this test restored an UNCLASSIFIED export into a CUI
    session and asserted the session LOWERED ("marking Unclassified applied", unclassified True)
    — the very restore R-105 forbids. The marking still CHANGES here, in the one direction a file
    may move it; the refused direction and its sentence are held by
    ``test_lodestar_lane_s_marking_doors.py::test_a_file_saved_as_unclassified_never_lowers_…``."""
    stem = "onepager" if exported_from == "timeline" else "onepager-compare"
    if exported_from == "timeline":
        assert upload(live.port, "/onepager/upload", ROWS, _MARKED).status == 303
    else:
        for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
            got = upload(live.port, "/onepager-compare/upload", rows, _MARKED, slot=slot)
            assert got.status == 303
    # was: _mark "unclassified", export, _mark "cui" — the lowering restore R-105 forbids
    _mark(live, "cui")
    data = request(live.port, "GET", f"/export/xlsx/{stem}").body
    _mark(live, "unclassified")
    for page in ("/onepager", "/onepager-compare"):  # nothing waiting on either page
        request(live.port, "GET", page)
    got = _drop(live, "/onepager/restore/upload", "unc.xlsx", data, fetch=False)
    # was: unclassified is True (lowered); now the marking moves the way a file may move it
    assert got.status == 303 and live.state.unclassified is False
    landed = got.headers.get("location")
    assert landed == f"/{stem}"
    banner = _banner(request(live.port, "GET", landed).text)
    page_name = "Timeline" if exported_from == "timeline" else "Compare"
    assert banner.text.strip().startswith(f"Restored the {page_name} slide from {_MARKED}")
    # was: "marking Unclassified applied to both pages." (the lowering, R-105)
    assert "marking CUI applied to both pages." in banner.text
    assert banner.tags.count("b") == 0, banner.tags  # the name made no element
    # a restore that succeeded is said as one (LS-V1-T4: drawn as a warning, it survived)
    assert banner.kind == ("aismat-toast aismat-toast--pass", "status"), banner.kind
    # the sentence is one-shot: the next view of that page no longer shows it
    assert _banner(request(live.port, "GET", landed).text).text == ""


@pytest.mark.parametrize("exported_from", ["timeline", "compare"])
def test_the_restores_sentence_is_on_the_landed_page_only(live: Live, exported_from: str) -> None:
    """LS-V2-T7 (M11): the sentence goes to the page the slide LANDS on — the other page's banner
    stays as it was (a mutant writing it to both pages' banners survived: the other page then
    showed a stale "Restored the … slide" the analyst never asked there)."""
    stem = "onepager" if exported_from == "timeline" else "onepager-compare"
    if exported_from == "timeline":
        assert upload(live.port, "/onepager/upload", ROWS, "a.xlsx").status == 303
    else:
        for slot, rows in (("prior", PRIOR_ROWS), ("current", ROWS)):
            assert (
                upload(live.port, "/onepager-compare/upload", rows, "a.xlsx", slot=slot).status
                == 303
            )
    data = request(live.port, "GET", f"/export/xlsx/{stem}").body
    for page in ("/onepager", "/onepager-compare"):  # nothing waiting on either page
        request(live.port, "GET", page)
    route = (
        "/onepager-compare/restore/upload"
        if exported_from == "timeline"
        else "/onepager/restore/upload"
    )
    got = _drop(live, route, "x.xlsx", data, fetch=False)
    assert got.status == 303 and got.headers.get("location") == f"/{stem}"
    other = "/onepager-compare" if exported_from == "timeline" else "/onepager"
    st = live.state
    landed_msg = st.onepager_msg if exported_from == "timeline" else st.onepager_compare_msg
    other_msg = st.onepager_compare_msg if exported_from == "timeline" else st.onepager_msg
    assert (landed_msg or "").startswith("Restored the ")
    assert not other_msg, other_msg
    assert _banner(request(live.port, "GET", other).text).text == ""
