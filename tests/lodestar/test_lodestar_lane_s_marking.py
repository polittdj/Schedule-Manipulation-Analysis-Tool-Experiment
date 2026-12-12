"""A record's marking that the reader cannot read is CUI — applied and SAID (LODESTAR 2.5, stage E's
fix round, lane S: LS-V1-F1, LAW 1, ruled R-98).

LS-V1-F1 (pre-existing; the released archive the same): the restore applied a record's marking only
when it was exactly ``cui`` or ``unclassified``. A CUI export whose marking cell was retyped in a
spreadsheet — ``CUI``, ``Unclassified``, ``cui `` (a trailing space), an emptied cell — restored its
CUI list into an UNCLASSIFIED session with the marking unchanged and the sentence silent on it: the
list was then drawn and exported under Unclassified strips (measured by the first verifier, Python
3.10 and 3.13 alike). Now a marking that is PRESENT and is neither word is read as CUI — LAW 1's
safe direction, needing no operator question to fail closed — applied like any CUI record's and
named in the restore's sentence. The two words keep their meaning exactly (the controls).
"""

from __future__ import annotations

import datetime as dt
import io
import json
import socketserver
import threading
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass

import pytest
from lodestar_probe import PRIOR_ROWS, ROWS, form, multipart, request, upload

from schedule_forensics.lodestar.server import LodestarServer, LodestarState
from schedule_forensics.reports import session_payload as sp
from schedule_forensics.reports.onepager import parse_numbered_workbook

TODAY = dt.date(2026, 9, 1)
SAID_CUI = "marking CUI applied to both pages."
SAID_UNCLASSIFIED = "marking Unclassified applied to both pages."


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


#: ``id -> the settings sheet's marking cell (B8) as a spreadsheet leaves it once retyped``.
_RETYPED = {
    "upper-case-CUI": b'<c r="B8" s="0" t="inlineStr"><is><t>CUI</t></is></c>',
    "capitalised-Unclassified": b'<c r="B8" s="0" t="inlineStr"><is><t>Unclassified</t></is></c>',
    "trailing-space": b'<c r="B8" s="0" t="inlineStr"><is><t>cui </t></is></c>',
    "emptied": b'<c r="B8" s="0" t="inlineStr"><is><t></t></is></c>',
    "another-word": b'<c r="B8" s="0" t="inlineStr"><is><t>secret</t></is></c>',
    "a-number": b'<c r="B8" s="0"><v>1</v></c>',
}
#: The two words, retyped as the writer writes them: their meaning is kept (the controls).
_WORDS = {
    "cui": b'<c r="B8" s="0" t="inlineStr"><is><t>cui</t></is></c>',
    "unclassified": b'<c r="B8" s="0" t="inlineStr"><is><t>unclassified</t></is></c>',
}


def _cui_export_with_its_marking_retyped(live: Live, cell: bytes) -> bytes:
    """The Timeline list exported as CUI, its settings sheet's marking cell then replaced."""
    assert upload(live.port, "/onepager/upload", ROWS, "cui list.xlsx").status == 303
    _mark(live, "cui")
    exported = request(live.port, "GET", "/export/xlsx/onepager").body
    was = b'<c r="B8" s="0" t="inlineStr"><is><t>cui</t></is></c>'
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(exported)) as zin, zipfile.ZipFile(out, "w") as zout:
        hits = 0
        for member in zin.namelist():
            data = zin.read(member)
            if b"<t>marking</t>" in data:
                hits += data.count(was)
                data = data.replace(was, cell)
            zout.writestr(member, data)
    assert hits == 1  # the test changes exactly the one cell
    return out.getvalue()


def _restore_into_an_unclassified_session(live: Live, data: bytes) -> str:
    """Restore ``data`` through the Timeline's plain form (no script) into an UNCLASSIFIED session
    holding another list; the landed page's sentence."""
    assert upload(live.port, "/onepager/upload", PRIOR_ROWS, "kept list.xlsx").status == 303
    _mark(live, "unclassified")
    body, ctype = multipart({}, "retyped.xlsx", data)
    got = request(
        live.port, "POST", "/onepager/restore/upload", body=body, headers=[("Content-Type", ctype)]
    )
    assert got.status == 303, got.body[:200]
    assert live.state.onepager is not None
    assert sorted(it.name for it in live.state.onepager.items) == sorted(
        str(row[1]) for row in ROWS[1:]
    )  # the FILE's list is on the session
    assert not live.state.onepager_is_error
    return str(live.state.onepager_msg)


@pytest.mark.parametrize("retyped", list(_RETYPED))
def test_a_marking_the_reader_cannot_read_is_applied_as_cui_and_said(
    live: Live, retyped: str
) -> None:
    """LAW 1 (LS-V1-F1): a CUI export whose marking cell was retyped, restored into an UNCLASSIFIED
    session: the session is CUI afterwards, and the restore's sentence says so."""
    data = _cui_export_with_its_marking_retyped(live, _RETYPED[retyped])
    said = _restore_into_an_unclassified_session(live, data)
    assert live.state.unclassified is False
    assert said.endswith(SAID_CUI), said


@pytest.mark.parametrize("word", list(_WORDS))
def test_the_two_words_keep_their_meaning(live: Live, word: str) -> None:
    """The controls: ``cui`` and ``unclassified`` exactly as the writer writes them."""
    data = _cui_export_with_its_marking_retyped(live, _WORDS[word])
    said = _restore_into_an_unclassified_session(live, data)
    assert live.state.unclassified is (word == "unclassified")
    assert said.endswith(SAID_UNCLASSIFIED if word == "unclassified" else SAID_CUI), said


def _record(marking: object) -> bytes:
    """A CUI Timeline record written by the record's own writer, its marking then replaced."""
    st = LodestarState()
    st.onepager = parse_numbered_workbook(
        {"Sheet1": [(n, [str(c) for c in row]) for n, row in enumerate(ROWS, 1)]},
        "cui list.xlsx",
        None,
    )
    st.unclassified = False
    rec = json.loads(sp.payload_bytes(sp.build_payload(st, "timeline", program="t")))
    assert rec[sp.ROOT]["marking"] == "cui"  # the writer's own word
    rec[sp.ROOT]["marking"] = marking
    return json.dumps(rec).encode()


@pytest.mark.parametrize(
    "marking", ["CUI", "", "Unclassified", "cui ", None, 0, ["unclassified"], "secret"]
)
def test_the_record_door_reads_an_unreadable_marking_as_cui(marking: object) -> None:
    """The same through the record the PowerPoint and the PDF carry (``restore_payload`` behind
    every carrier): any PRESENT marking that is neither word — JSON ``null``, a number, a list
    included — puts the session at CUI and the sentence names it."""
    st = LodestarState()
    st.unclassified = True
    got = sp.restore_payload(st, sp.parse_payload(_record(marking)))
    assert st.unclassified is False
    assert got.message.endswith(SAID_CUI), got.message
