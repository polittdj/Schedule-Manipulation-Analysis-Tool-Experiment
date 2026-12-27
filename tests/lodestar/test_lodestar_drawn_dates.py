"""Lane R, R4 (R-110 N3 + ATTACK-R A-2; DESIGN-R-v2 §7; rulings R-180 Q9 / Q10 / Q10b, F2): a
date no slide can draw is refused BY NAME where it enters — a list's row, a risk register's row,
the date window (typed, proposed, recorded), the data date (typed through the form and the JSON
door, proposed, restored), a schedule's task dates and status date at the upload door, and a
record's schedule rows and status date (Q10b's record-key half, F2) — never laid out into a page, a
state or an export that answers HTTP 500.

THE MECHANISM (measured on LODESTAR 2.5's tree before R4, 0b4dac7): the layout widens its span to
whole months and to the data date when that lies within about six months of the data; the
timescale's year band then builds the first day of the NEXT year for every year of the span, so any
plotted day of year 9999 raises (and a span reaching back past 0001-01-01 underflows). On that tree
each case below answered HTTP 500 on five of the eleven routes it sweeps (the page, its state, its
three exports) — or, for the record's status date, RESTORED the record and then answered 500.

THE DATE (ATTACK-DDR F2b, TEETH): a far date the layout does NOT widen to draws nothing and crashes
nothing (9999-06-30 / 9999-12-31 beside data ending 9998-12-26 gave 0 of 11) — so every data-date
witness here uses 9999-03-01 beside data of 9998-12-22 … 26, the date the layout DOES widen to.

THE ORACLES are written by hand: the dates, the edges and the refusal sentences are literals here,
never read off the code under test (a refusal's words are fixed: the value itself is never echoed).
Default words, the operator's to change at close-out.
"""

from __future__ import annotations

import io
import json
import re
import zipfile
import zlib
from collections.abc import Callable
from typing import Any

import pytest
from lodestar_probe import multipart, request
from schedule_page import (
    INACTIVE_UID,
    LIST_XLSX,
    PRIOR_XML,
    TODAY,
    Server,
    map_slot,
    schedule,
    without_record,
)

from web.onepager_twin import twin_xlsx

#: the bound, as every refusal names it (hand-written; default words)
OUT = "a slide draws dates from 0002-01-01 to 9998-12-31 only"
CONTROL = f"Data date not applied — {OUT}."
WINDOW = f"Date window not applied — {OUT}."
RECORD_TODAY = f"the record's data date is outside the dates a slide draws ({OUT})"
#: the eleven routes a far date reached on the tree before R4 (five answered 500)
ROUTES = (
    "/onepager",
    "/onepager-compare",
    "/api/state?page=timeline",
    "/api/state?page=compare",
    "/export/pptx/onepager",
    "/export/pdf/onepager",
    "/export/xlsx/onepager",
    "/export/pptx/onepager-compare",
    "/export/pdf/onepager-compare",
    "/export/xlsx/onepager-compare",
    "/launch",
)
PATH = {"timeline": "/onepager", "compare": "/onepager-compare"}
HEAD = ("Swimlane Name", "Task", "Start", "Finish", "Complete")
RISK_HEAD = ("Swimlane", "Risk", "Potential impact", "Probability", "Date of occurrence")
#: the in-range status date the source sessions carry — a unique marker, edited in the exports
MARK = "9998-12-30"
#: the in-range status date the Compare exports' PRIOR schedule carries — a marker of its own, so
#: an edit can reach ONE slot (LODESTAR 2.6 records each slot's own status date, lead ruling A187;
#: the drawn data date stays CURRENT's, the later of the two)
PRIOR_MARK = "9998-12-28"
NEAR = "9999-03-01"  # the far date the layout widens to (beside data ending 9998-12-26)


def intake_refusal(name: str) -> str:
    return f"{name} was not loaded: it holds a date no slide can draw — {OUT}."


def near_schedule(status: str | None = None, variant: int = 0) -> bytes:
    """The schedule fixture with its tasks moved to 9998-12-22 … 26 (and a status date)."""
    xml = schedule(variant=variant).decode()
    assert "2026-03-0" in xml
    xml = xml.replace("2026-03-0", "9998-12-2")
    if status:
        xml = xml.replace(
            "<CalendarUID>", f"<StatusDate>{status}T17:00:00</StatusDate><CalendarUID>", 1
        )
    return xml.encode()


def sweep(s: Server) -> list[str]:
    """The routes that answer HTTP 500 (none may)."""
    return [r for r in ROUTES if request(s.port, "GET", r, timeout=300).status == 500]


def msg(s: Server, page: str) -> str:
    st = s.state
    return (st.onepager_compare_msg if page == "compare" else st.onepager_msg) or ""


def held(s: Server) -> tuple[object, ...]:
    """What a refusal may not touch: every slot, the data date, the windows, the marking."""
    st = s.state
    return (
        st.onepager,
        st.onepager_prior,
        st.onepager_current,
        st.onepager_risks,
        st.onepager_today,
        st.onepager_window,
        st.onepager_compare_window,
        st.unclassified,
    )


def same(a: tuple[object, ...], b: tuple[object, ...]) -> bool:
    return all(x is y or x == y for x, y in zip(a, b, strict=True))


def upload(s: Server, route: str, name: str, data: bytes, fields: dict[str, str]) -> int:
    body, ctype = multipart(fields, name, data)
    got = request(s.port, "POST", route, body=body, headers=[("Content-Type", ctype)], timeout=300)
    return got.status


@pytest.fixture()
def srv() -> Any:
    s = Server.start()
    yield s
    s.close()


# ── the date window: typed (W17), at the edges (W21), recorded (W18) ─────────────────────────────


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_window_reaching_a_date_no_slide_can_draw_is_refused_by_name(
    srv: Server, page: str
) -> None:
    """W17: a window 2026-03-01 … 9999-12-31 — on the tree before R4 the window was SET and five
    routes answered 500. Now refused by its fixed words, the window as it was."""
    srv.drop("list.xlsx", LIST_XLSX, "prior" if page == "compare" else "")
    if page == "compare":
        srv.drop("list2.xlsx", LIST_XLSX, "current")
    before = held(srv)
    got = srv.post(f"{PATH[page]}/window", {"start": "2026-03-01", "end": "9999-12-31"})
    assert got.status == 303
    assert msg(srv, page) == WINDOW
    assert same(held(srv), before)
    assert sweep(srv) == []


@pytest.mark.parametrize(
    ("first", "last", "taken"),
    [
        ("9998-12-01", "9998-12-31", True),  # the last day a slide draws
        ("9998-12-01", "9999-01-01", False),  # the day after: 500 on the tree before R4
        ("0002-01-01", "0002-01-31", True),  # the first day a slide draws
        ("0001-12-31", "0002-01-31", False),  # the day before (ruled, Q9)
    ],
)
def test_the_window_edges_are_the_first_and_last_days_a_slide_draws(
    srv: Server, first: str, last: str, taken: bool
) -> None:
    """W21 (the window): 0002-01-01 and 9998-12-31 are taken and drawn (0 HTTP 500); a day
    outside is refused by name."""
    year = "9998" if first.startswith("9998") else "0002"
    rows = (
        (("Eng", "A", "9998-12-22", "9998-12-26", ""),)
        if year == "9998"
        else (("Eng", "A", "0002-01-05", "0002-01-09", ""),)
    )
    srv.drop("l.xlsx", twin_xlsx([HEAD, *rows]))
    srv.post("/onepager/window", {"start": first, "end": last})
    if taken:
        assert srv.state.onepager_window is not None
        assert msg(srv, "timeline") == f"Date window set: {first} to {last}."
    else:
        assert srv.state.onepager_window is None
        assert msg(srv, "timeline") == WINDOW
    assert sweep(srv) == []


def _record_edit(blob: bytes, old: str, new: str) -> bytes:
    """A pptx whose RECORD alone has ``old`` replaced by ``new`` (every shape as written)."""
    out, hits = io.BytesIO(), 0
    with (
        zipfile.ZipFile(io.BytesIO(blob)) as zin,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout,
    ):
        for member in zin.namelist():
            body = zin.read(member)
            if member.startswith("customXml/") and old.encode() in body:
                hits += 1
                body = body.replace(old.encode(), new.encode())
            zout.writestr(member, body)
    assert hits, f"{old} is not in the record"
    return out.getvalue()


def test_a_records_window_reaching_a_date_no_slide_can_draw_is_not_taken(srv: Server) -> None:
    """W18: a real export whose record's window ends 9999-12-31 (edited): restored, and the
    window NOT taken (R-96's rule for a window not read) — on the tree before R4 it was taken
    and five routes answered 500."""
    srv.drop("March.xml", PRIOR_XML)
    map_slot(srv, "list")
    srv.post("/onepager/window", {"start": "2026-03-01", "end": "2026-03-31"})
    deck = srv.export("pptx", "timeline")
    fresh = Server.start()
    try:
        fresh.drop("r.pptx", _record_edit(deck, "2026-03-31", "9999-12-31"), kind="restore")
        assert fresh.state.onepager is not None
        assert fresh.state.onepager_window is None
        assert sweep(fresh) == []
    finally:
        fresh.close()


# ── a list's row and a risk register's row (W19, N-M6) ─────────────────────────────────────────


def test_a_list_row_dated_where_no_slide_can_draw_is_skipped_by_name(srv: Server) -> None:
    """W19: an Excel list with a row ending 12/31/9999 — on the tree before R4 the row was read
    and five routes answered 500. Now that row is skipped by name, the rest drawn."""
    srv.drop(
        "list.xlsx",
        twin_xlsx(
            [
                HEAD,
                ("Eng", "Design", "3/2/2026", "12/31/9999", ""),
                ("Ver", "Test", "3/5/2026", "3/5/2026", ""),
            ]
        ),
    )
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["Test"]
    assert f"row 2 (Eng · Design): a date — {OUT}; skipped" in doc.problems
    assert sweep(srv) == []


def test_a_list_row_of_year_one_is_skipped_by_name(srv: Server) -> None:
    """The low side: a row of 0001-03-01 (an ISO cell: ``3/1/0001`` read as 2001 until LODESTAR 2.7,
    debt B — it is the year 1 now, in every spelling) underflowed the
    span's widening (500 on the tree before R4)."""
    srv.drop(
        "list.xlsx",
        twin_xlsx(
            [
                HEAD,
                ("Eng", "Design", "0001-03-01", "0001-03-05", ""),
                ("Ver", "Test", "3/5/2026", "3/5/2026", ""),
            ]
        ),
    )
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["Test"]
    assert f"row 2 (Eng · Design): a date — {OUT}; skipped" in doc.problems
    assert sweep(srv) == []


def test_a_risk_dated_where_no_slide_can_draw_is_skipped_by_name(srv: Server) -> None:
    """N-M6's witness: a risk dated 12/31/9999 beside a list — on the tree before R4 it was drawn
    and five routes answered 500. Now that risk is skipped by name, the others drawn."""
    srv.drop("list.xlsx", twin_xlsx([HEAD, ("Eng", "Design", "3/2/2026", "3/6/2026", "")]))
    risks = twin_xlsx(
        [
            RISK_HEAD,
            ("Eng", "Late part", "30 d", "High", "12/31/9999"),
            ("Eng", "Range", "2 wk", "Low", "3/4/2026"),
        ]
    )
    assert upload(srv, "/onepager/risks/upload", "risks.xlsx", risks, {}) == 303
    reg = srv.state.onepager_risks
    assert reg is not None
    assert [r.name for r in reg.risks] == ["Range"]
    assert f"row 2 (Eng · Late part): a date — {OUT}; skipped" in reg.problems
    assert sweep(srv) == []


# ── the schedule door: a task's dates (W20), the status date (W23) ─────────────────────────────

#: task 4 ("Ship", drawn) finishing 9999-12-31 — task 0 is the project summary, never drawn, and
#: moving only ITS date crashed nothing on the tree before R4 (a witness must move a drawn task)
SHIP = b"<UID>4</UID><Name>Ship</Name><WBS>1.4</WBS><Start>2026-03-06T08:00:00</Start><Finish>"
FAR_TASK = PRIOR_XML.replace(SHIP + b"2026-03-06T17:00:00", SHIP + b"9999-12-31T17:00:00")


@pytest.mark.parametrize("slot", ["", "prior", "current"])
@pytest.mark.parametrize(
    ("name", "data"),
    [("Far.xml", FAR_TASK), ("Status.xml", near_schedule(NEAR))],
    ids=["task-finish-9999-12-31", "status-date-9999-03-01"],
)
def test_a_schedule_holding_a_date_no_slide_can_draw_is_refused_at_the_door(
    srv: Server, slot: str, name: str, data: bytes
) -> None:
    """W20 + W23 (Q10b's file half): on the tree before R4 the file was READ and, mapped, five
    routes answered 500 (the status date: on the Timeline, and on Compare's CURRENT). Now the file
    is not loaded — the sentence names the file and the bound, never the date — and the slot keeps
    what it held."""
    assert data != PRIOR_XML
    if slot:
        srv.drop("list.xlsx", LIST_XLSX, slot)
    else:
        srv.drop("list.xlsx", LIST_XLSX)
    before = held(srv)
    page = "compare" if slot else "timeline"
    route = "/onepager-compare/upload" if slot else "/onepager/upload"
    assert upload(srv, route, name, data, {"slot": slot} if slot else {}) == 303
    assert msg(srv, page) == intake_refusal(name)
    assert "9999" not in msg(srv, page)
    assert same(held(srv), before)
    assert sweep(srv) == []


# ── the data date: typed (W22a), its edges (W21), the JSON door, proposed (W22c), restored (W22b)


def _near_timeline(s: Server, status: str | None = MARK) -> None:
    s.drop("Near.xml", near_schedule(status))
    map_slot(s, "list")


def _near_compare(s: Server, status: str | None = MARK) -> None:
    s.drop("A.xml", near_schedule(status), "prior")
    s.drop("B.xml", near_schedule(status, variant=1), "current")
    map_slot(s, "prior")
    map_slot(s, "current")


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_a_typed_data_date_no_slide_can_draw_is_refused_by_name(srv: Server, page: str) -> None:
    """W22a (A-2): data ending 9998-12-26 and a typed 9999-03-01 — on the tree before R4 the date
    was SET and five routes answered 500. Now refused by its fixed words, the setting as it was."""
    (_near_compare if page == "compare" else _near_timeline)(srv)
    before = held(srv)
    got = srv.post(f"{PATH[page]}/today", {"today": NEAR})
    assert got.status == 303
    assert msg(srv, page) == CONTROL
    assert same(held(srv), before)
    assert sweep(srv) == []


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_studios_json_door_refuses_it_too(srv: Server, page: str) -> None:
    """The studio's own door (``POST /api/today``, the JS path): on the tree before R4 it answered
    500 itself, and five routes after it. Now 200, the toast the same fixed words."""
    (_near_compare if page == "compare" else _near_timeline)(srv)
    before = held(srv)
    got = request(
        srv.port,
        "POST",
        "/api/today",
        body=json.dumps({"page": page, "today": NEAR}).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=120,
    )
    assert got.status == 200
    assert json.loads(got.body)["toast"]["text"] == CONTROL
    assert same(held(srv), before)
    assert sweep(srv) == []


# LODESTAR 2.6 build 1, item 6 (verifier F1, lead ruling): a TYPED data date whose year is before
# 1000 is refused by its own words — but only while NO loaded document holds a date before 1000
# (ADR-0577, F1's CI regression: the slider commits through the same door). Here the list itself
# is dated 0002-01, so 0002-01-01, the first day a slide draws, is TAKEN again (its pin before
# F1); the refusal on a list of later years is pinned in ``tests/web/test_onepager_data_date.py``
# and ``test_lodestar_typed_date_browser.py``. Hand-written.


@pytest.mark.parametrize(
    ("data", "typed", "refusal"),
    [
        ("9998", "9998-12-31", None),
        ("9998", "9999-01-01", CONTROL),
        # RE-PINNED TWICE (LODESTAR 2.6 build 1): F1 made it SHORT_YEAR; the lead's narrower rule
        # (refused only when no loaded document holds a year before 1000) takes it, as before F1
        ("0002", "0002-01-01", None),
        ("0002", "0001-12-31", CONTROL),
    ],
)
def test_the_data_date_edges_are_the_first_and_last_days_a_slide_draws(
    srv: Server, data: str, typed: str, refusal: str | None
) -> None:
    """W21 (the data date): 9998-12-31 is set and drawn; the day beyond each edge is refused by
    name (9999-01-01 beside data of 9998-12: 500 on the tree before R4). 0002-01-01 beside data
    of 0002-01 is set: the list holds that year, so the typed-year rule (LODESTAR 2.6) does not
    apply — and the pages still answer (the sweep)."""
    row = (
        ("Eng", "A", "9998-12-22", "9998-12-26", "")
        if data == "9998"
        else (
            "Eng",
            "A",
            "0002-01-05",
            "0002-01-09",
            "",
        )
    )
    srv.drop("l.xlsx", twin_xlsx([HEAD, row]))
    srv.post("/onepager/today", {"today": typed})
    if refusal is None:
        assert srv.state.onepager_today is not None
        assert srv.state.onepager_today.isoformat() == typed
    else:
        assert srv.state.onepager_today is None
        assert msg(srv, "timeline") == refusal
    assert sweep(srv) == []


def _preview(s: Server, **kw: object) -> tuple[int, object]:
    got = request(
        s.port,
        "POST",
        "/api/preview",
        body=json.dumps(kw).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=300,
    )
    return got.status, (json.loads(got.body).get("dataDate") if got.status == 200 else None)


def test_a_proposed_data_date_no_slide_can_draw_is_not_taken(srv: Server) -> None:
    """W22c (A-2): ``/api/preview`` proposing 9999-03-01 beside data ending 9998-12-26 answered 500
    on the tree before R4. Now 200 at the session's OWN data date (the file's status date), the
    proposal not taken, as one not read; an in-range proposal is still taken."""
    _near_timeline(srv)
    assert _preview(srv, page="timeline", today=NEAR) == (200, MARK)
    assert _preview(srv, page="timeline", today="9998-12-29") == (200, "9998-12-29")
    assert srv.state.onepager_today is None


# ── a restored record: its data date (W22b), its schedule rows (N-M5), its status date (Q10b, F2)


def _carrier_edit(
    fmt: str, blob: bytes, new: str, title_only: bool = False, marks: tuple[str, ...] = (MARK,)
) -> bytes:
    """An export whose every copy of each of ``marks`` (the record, the Title) reads ``new`` — a
    zip's members rewritten; a PDF's attachment re-framed — or, ``title_only``, a deck that also
    lost its record (the Title alone carries it). Each mark must be found, or the edit is no
    edit."""
    if fmt in ("pptx", "xlsx"):
        out, hits = io.BytesIO(), dict.fromkeys(marks, 0)
        with (
            zipfile.ZipFile(io.BytesIO(blob)) as zin,
            zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout,
        ):
            for member in zin.namelist():
                body = zin.read(member)
                for mark in marks:
                    if mark.encode() in body:
                        hits[mark] += 1
                        body = body.replace(mark.encode(), new.encode())
                zout.writestr(member, body)
        assert all(hits.values()), f"{fmt}: a mark not found ({hits})"
        return without_record(out.getvalue()) if title_only else out.getvalue()
    found = re.search(rb"/Type\s*/EmbeddedFile\b", blob)
    assert found is not None
    obj = blob.rfind(b"obj", 0, found.start())
    head = re.compile(rb"\bstream(?:\r\n|\n|\r)").search(blob, found.start())
    assert head is not None
    end = blob.find(b"endstream", head.end())
    raw = blob[head.end() : end]
    flate = b"FlateDecode" in blob[obj + 3 : head.start()]
    body = zlib.decompress(raw) if flate else raw.rstrip(b"\r\n")
    new_body = body
    for mark in marks:
        assert mark.encode() in body, f"pdf: the marker {mark} is not in the record"
        new_body = new_body.replace(mark.encode(), new.encode())
    framed = b"\n<< /Type /EmbeddedFile /Length %d >>\nstream\n" % len(new_body)
    return blob[: obj + 3] + framed + new_body + b"\n" + blob[end:]


def _near_compare_marked(s: Server) -> None:
    """Compare's pair with a status date of its own in each slot: PRIOR :data:`PRIOR_MARK`,
    CURRENT :data:`MARK` (the later — the date the slide draws)."""
    s.drop("A.xml", near_schedule(PRIOR_MARK), "prior")
    s.drop("B.xml", near_schedule(MARK, variant=1), "current")
    map_slot(s, "prior")
    map_slot(s, "current")


@pytest.fixture(scope="module")
def near_exports() -> dict[str, dict[str, bytes]]:
    """Each page's three exports of near-edge data (nothing typed): the Timeline from one schedule
    whose status date is :data:`MARK`; Compare from a pair, each slot's status date recorded
    (LODESTAR 2.6, lead ruling A187) — PRIOR's :data:`PRIOR_MARK`, CURRENT's :data:`MARK`."""
    out: dict[str, dict[str, bytes]] = {}
    for page, build in (("timeline", _near_timeline), ("compare", _near_compare_marked)):
        s = Server.start()
        try:
            build(s)
            out[page] = {fmt: s.export(fmt, page) for fmt in ("pptx", "pdf", "xlsx")}
        finally:
            s.close()
    return out


def _restore_into_held(page: str, name: str, data: bytes) -> tuple[Server, tuple[object, ...]]:
    """A fresh server holding an Excel list on ``page``, then ``data`` dropped on its restore
    slot; ``(the server, what it held before the drop)``."""
    s = Server.start()
    if page == "compare":
        s.drop("p.xlsx", LIST_XLSX, "prior")
        s.drop("c.xlsx", LIST_XLSX, "current")
    else:
        s.drop("l.xlsx", LIST_XLSX)
    before = held(s)
    assert upload(s, f"{PATH[page]}/restore/upload", name, data, {}) == 303
    return s, before


_CARRIERS = [("pptx", False), ("pptx", True), ("pdf", False), ("xlsx", False)]
_CARRIER_IDS = ["pptx", "pptx-title-only", "pdf", "xlsx"]
#: The slot a Compare refusal names when BOTH slots' status dates are out of range: the first the
#: reader validates (``session_payload.restore_payload`` reads ``rec["lists"]`` in its key order).
#: The JSON record of a pptx or pdf is written with SORTED keys (``payload_bytes``), "current"
#: before "prior"; the Excel carrier's sheets (``LIST_SHEETS``) and a record-less deck's Title
#: (``_payload_from_deck``) are read prior first. Either sentence is true — both slots are out.
_BOTH_NAMES = {"pptx": "current", "pptx-title-only": "prior", "pdf": "current", "xlsx": "prior"}
_EDITS = {"prior": (PRIOR_MARK,), "current": (MARK,), "both": (PRIOR_MARK, MARK)}
_STATUS_CASES = [("timeline", "list", fmt, t) for fmt, t in _CARRIERS] + [
    ("compare", edited, fmt, t) for edited in ("prior", "current", "both") for fmt, t in _CARRIERS
]
_STATUS_IDS = [f"timeline-{c}" for c in _CARRIER_IDS] + [
    f"compare-{edited}-{c}" for edited in ("prior", "current", "both") for c in _CARRIER_IDS
]


@pytest.mark.parametrize(("page", "edited", "fmt", "title_only"), _STATUS_CASES, ids=_STATUS_IDS)
def test_a_records_status_date_no_slide_can_draw_is_refused_and_touches_nothing(
    near_exports: dict[str, dict[str, bytes]], page: str, edited: str, fmt: str, title_only: bool
) -> None:
    """Q10b's record-key half (R-180 F2): a slot's ``status_date`` edited to 9999-03-01 in each
    carrier — the record of a pptx, a pdf, an xlsx, and the Title of a deck that lost its record.
    On the tree before R4 each RESTORED and five routes answered 500 (40 in all). Now each is
    refused by fixed words naming the slot, before the session is touched.

    LODESTAR 2.6 records EACH Compare slot's own status date (lead ruling A187), so the edit
    reaches ONE slot at a time — PRIOR's alone, CURRENT's alone, each named — and both at once,
    where the refusal names the slot the reader validates first (:data:`_BOTH_NAMES`)."""
    data = _carrier_edit(
        fmt, near_exports[page][fmt], NEAR, title_only, _EDITS.get(edited, (MARK,))
    )
    name = f"r.{fmt}"
    carrier = "pptx-title-only" if title_only else fmt
    slot = _BOTH_NAMES[carrier] if edited == "both" else edited
    s, before = _restore_into_held(page, name, data)
    try:
        assert msg(s, page) == (
            f"Nothing restored from {name}: the record's {slot} schedule carries a status date "
            f"no slide can draw — {OUT}."
        )
        assert same(held(s), before)
        assert sweep(s) == []
    finally:
        s.close()


def test_a_records_data_date_no_slide_can_draw_is_refused_and_touches_nothing(
    srv: Server,
) -> None:
    """W22b (A-2): a TYPED export (its record's top-level ``today``) edited to 9999-03-01 beside
    data ending 9998-12-26 — on the tree before R4 restored, then five routes answered 500."""
    _near_timeline(srv, status=None)
    srv.post("/onepager/today", {"today": "9998-12-29"})
    deck = _record_edit(srv.export("pptx", "timeline"), "9998-12-29", NEAR)
    s, before = _restore_into_held("timeline", "t.pptx", deck)
    try:
        assert msg(s, "timeline") == f"Nothing restored from t.pptx: {RECORD_TODAY}."
        assert same(held(s), before)
        assert sweep(s) == []
    finally:
        s.close()


@pytest.mark.parametrize("fmt", ["pptx", "pdf", "xlsx"])
def test_a_records_schedule_row_no_slide_can_draw_is_refused_and_touches_nothing(
    near_exports: dict[str, dict[str, bytes]], fmt: str
) -> None:
    """N-M5's witness: a schedule record's rows moved into year 9999 (every 9998-12-2x of the
    record -> 9999-01-0x) — on the tree before R4 restored, then five routes answered 500. Now
    refused by fixed words naming the row's position, before the session is touched."""
    blob = near_exports["timeline"][fmt]
    if fmt == "pdf":
        found = re.search(rb"/Type\s*/EmbeddedFile\b", blob)
        assert found is not None
        obj = blob.rfind(b"obj", 0, found.start())
        head = re.compile(rb"\bstream(?:\r\n|\n|\r)").search(blob, found.start())
        assert head is not None
        end = blob.find(b"endstream", head.end())
        raw = blob[head.end() : end]
        flate = b"FlateDecode" in blob[obj + 3 : head.start()]
        body = zlib.decompress(raw) if flate else raw.rstrip(b"\r\n")
        new_body = re.sub(rb"9998-12-2(\d)", rb"9999-01-0\1", body)
        assert new_body != body
        framed = b"\n<< /Type /EmbeddedFile /Length %d >>\nstream\n" % len(new_body)
        data = blob[: obj + 3] + framed + new_body + b"\n" + blob[end:]
    else:
        out, hits = io.BytesIO(), 0
        with (
            zipfile.ZipFile(io.BytesIO(blob)) as zin,
            zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout,
        ):
            for member in zin.namelist():
                body = zin.read(member)
                moved = re.sub(rb"9998-12-2(\d)", rb"9999-01-0\1", body)
                hits += moved != body
                zout.writestr(member, moved)
        assert hits
        data = out.getvalue()
    name = f"r.{fmt}"
    s, before = _restore_into_held("timeline", name, data)
    try:
        said = msg(s, "timeline")
        assert re.fullmatch(
            rf"Nothing restored from {re.escape(name)}: row \d+ of the record's list schedule "
            rf"carries a date no slide can draw — {re.escape(OUT)}\.",
            said,
        ), said
        assert "9999" not in said
        assert same(held(s), before)
        assert sweep(s) == []
    finally:
        s.close()


# ── R34-FIX1 (R-193, R34-V1's T1 … T3): each bound's OPERAND, SLOT and PAGE ─────────────────────
#
# R34-V1 broke each bound in a copy and found seven mutants no test above noticed that answered
# HTTP 500 at the real door, because every witness above moved BOTH ends of a date pair, or one
# slot, or one page. Each witness below moves ONE operand / ONE slot / the OTHER page, goes through
# the real route (upload, restore, preview, the typed control), and asserts what a refusal is:
# not a 500 on the eleven routes, the fixed words, the session as it was.


def _record_map(blob: bytes, edit: Callable[[bytes], bytes]) -> bytes:
    """A pptx whose RECORD alone (its ``customXml`` data part) is rewritten by ``edit``."""
    out, hits = io.BytesIO(), 0
    with (
        zipfile.ZipFile(io.BytesIO(blob)) as zin,
        zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout,
    ):
        for member in zin.namelist():
            body = zin.read(member)
            if member.startswith("customXml/") and b"<lodestar " in body:
                changed = edit(body)
                hits += changed != body
                body = changed
            zout.writestr(member, body)
    assert hits, "the record was not changed"
    return out.getvalue()


def _in_slot(slot: str, old: bytes, new: bytes) -> Callable[[bytes], bytes]:
    """An edit of a record that replaces the FIRST ``old`` inside ``slot``'s schedule block only."""
    marker = b'"%s":{"derived"' % slot.encode()

    def edit(body: bytes) -> bytes:
        at = body.find(marker)
        assert at >= 0, f"no {slot} schedule in the record"
        nxt = body.find(b'"derived"', at + len(marker))
        end = len(body) if nxt < 0 else nxt
        i = body.find(old, at, end)
        assert i >= 0, f"{old!r} is not in the {slot} schedule of the record"
        return body[:i] + new + body[i + len(old) :]

    return edit


def _low(body: bytes) -> bytes:
    """The record's data moved to 0002-01-2x (its status date to 0002-01-30), the low edge."""
    return re.sub(rb"9998-12-(2\d|30)", rb"0002-01-\1", body)


#: task 4 ("Ship") as the record writes its row: UID, name, start, finish, complete
SHIP_ROW = b'"Ship","9998-12-26","9998-12-26"'


def _row_refusal(name: str, slot: str, row: int = 5) -> str:
    return (
        f"Nothing restored from {name}: row {row} of the record's {slot} schedule carries a date "
        f"no slide can draw — {OUT}."
    )


def _refused_restore(page: str, name: str, data: bytes, words: str) -> None:
    """``data`` dropped on ``page``'s restore slot over a held pair of lists: refused by exactly
    ``words``, nothing of the session touched, none of the eleven routes a 500; then the Compare
    page's Swap (a refused slot must not be sitting in the session to be moved into another)."""
    s, before = _restore_into_held(page, name, data)
    try:
        assert msg(s, page) == words
        assert same(held(s), before)
        assert sweep(s) == []
        if page == "compare":
            assert s.post("/onepager-compare/swap", {}).status == 303
            assert sweep(s) == []
    finally:
        s.close()


def test_a_list_row_whose_start_alone_is_undrawable_is_skipped_by_name(srv: Server) -> None:
    """N8b (R34-V1): a row starting 0001-03-01 and ending 0002-01-05 — the START is the only
    undrawable end. A check of the finish alone read the row and five routes answered 500."""
    srv.drop(
        "list.xlsx",
        twin_xlsx(
            [
                HEAD,
                ("Eng", "Low", "0001-03-01", "0002-01-05", ""),
                ("Ver", "Test", "0002-01-06", "0002-01-07", ""),
            ]
        ),
    )
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["Test"]
    assert f"row 2 (Eng · Low): a date — {OUT}; skipped" in doc.problems
    assert sweep(srv) == []


def _finish_alone(body: bytes) -> bytes:
    """The record's task 4 ending 9999-03-01 (its start 9998-12-26 drawn)."""
    return _in_slot("list", SHIP_ROW, b'"Ship","9998-12-26","9999-03-01"')(body)


def _start_alone(body: bytes) -> bytes:
    """The record's task 4 starting 0001-03-01 (its finish 0002-01-26 drawn), the data moved
    beside the low edge so the span stays small."""
    return _in_slot(
        "list", b'"Ship","0002-01-26","0002-01-26"', b'"Ship","0001-03-01","0002-01-26"'
    )(_low(body))


@pytest.mark.parametrize("edit", [_finish_alone, _start_alone], ids=["finish-alone", "start-alone"])
def test_a_records_row_with_one_undrawable_end_is_refused_and_touches_nothing(
    near_exports: dict[str, dict[str, bytes]], edit: Callable[[bytes], bytes]
) -> None:
    """N15b + N15c (R34-V1): a record's row of ONE undrawable end — its FINISH in 9999-03-01 (the
    start drawn), or its START at 0001-03-01 (the finish drawn, the data beside the low edge). A
    check of the start alone, or of the finish alone, restored the record and five routes
    answered 500. Refused by the fixed words naming the row, before the session is touched."""
    data = _record_map(near_exports["timeline"]["pptx"], edit)
    said = _row_refusal("r.pptx", "list")
    s, before = _restore_into_held("timeline", "r.pptx", data)
    try:
        assert msg(s, "timeline") == said
        assert "9999" not in said and "0001" not in said
        assert same(held(s), before)
        assert sweep(s) == []
    finally:
        s.close()


@pytest.mark.parametrize("slot", ["prior", "current"])
def test_a_compare_records_rows_are_refused_in_each_of_its_two_slots(
    near_exports: dict[str, dict[str, bytes]], slot: str
) -> None:
    """N15d (R34-V1; R12's T-A again): a COMPARE record whose ``slot`` schedule's row (task 4)
    lies in 9999-03-01. The rows were checked for the Timeline's slot only: a Compare record
    restored and five routes answered 500. Now refused, naming the slot."""
    data = _record_map(
        near_exports["compare"]["pptx"],
        _in_slot(slot, SHIP_ROW, b'"Ship","9999-03-01","9999-03-01"'),
    )
    _refused_restore("compare", "r.pptx", data, _row_refusal("r.pptx", slot))


def test_a_status_date_in_the_prior_slot_of_a_record_is_refused_then_swap_is_safe(
    near_exports: dict[str, dict[str, bytes]],
) -> None:
    """N14c (R34-V1): a Compare record whose PRIOR slot carries ``status_date`` 9999-03-01. The
    check ran for the other two slots: the record restored and, after Swap put that schedule in
    CURRENT's place, five routes answered 500. Refused by the words naming the prior slot; the
    session as it was; Swap, then, safe.

    Since LODESTAR 2.6 an export records the PRIOR's status date too (lead ruling A187), so the
    witness EDITS that recorded date in place, in the record alone (an injected second
    ``status_date`` key would be a duplicate the JSON reader drops for the last one written)."""
    data = _record_map(
        near_exports["compare"]["pptx"],
        _in_slot(
            "prior",
            b'"status_date":"%s"' % PRIOR_MARK.encode(),
            b'"status_date":"9999-03-01"',
        ),
    )
    words = (
        "Nothing restored from r.pptx: the record's prior schedule carries a status date no "
        f"slide can draw — {OUT}."
    )
    _refused_restore("compare", "r.pptx", data, words)


def test_a_compare_records_data_date_no_slide_can_draw_is_refused_and_touches_nothing(
    srv: Server,
) -> None:
    """N13b (R34-V1): a COMPARE export typed with a data date, edited to 9999-03-01 beside data
    ending 9998-12-26. The record's data date was checked for a Timeline record only: a Compare
    record restored and five routes answered 500."""
    _near_compare(srv, status=None)
    srv.post("/onepager-compare/today", {"today": "9998-12-29"})
    deck = _record_edit(srv.export("pptx", "compare"), "9998-12-29", NEAR)
    s, before = _restore_into_held("compare", "t.pptx", deck)
    try:
        assert msg(s, "compare") == f"Nothing restored from t.pptx: {RECORD_TODAY}."
        assert same(held(s), before)
        assert sweep(s) == []
    finally:
        s.close()


def test_the_compare_pages_preview_does_not_take_a_data_date_no_slide_can_draw(
    srv: Server,
) -> None:
    """N12b (R34-V1): ``/api/preview`` for the COMPARE page proposing 9999-03-01 beside data
    ending 9998-12-26 answered 500 when only the Timeline's proposal was checked. Now 200 at the
    pair's own data date (CURRENT's status date); an in-range proposal is still taken."""
    _near_compare(srv)
    assert _preview(srv, page="compare", today=NEAR) == (200, MARK)
    assert _preview(srv, page="compare", today="9998-12-29") == (200, "9998-12-29")
    assert srv.state.onepager_today is None
    assert sweep(srv) == []


# ── T2: a task whose START alone is undrawable (R34-V1's N3b) ──────────────────────────────────

SHIP_START = b"<UID>4</UID><Name>Ship</Name><WBS>1.4</WBS><Start>"
#: Ship starting 9999-03-01 with its finish 2026-03-06 left as it was (a reversed task)...
START_ONLY = PRIOR_XML.replace(
    SHIP_START + b"2026-03-06T08:00:00", SHIP_START + b"9999-03-01T08:00:00"
)
#: ...and with its finish taken away (a task with a start alone)
START_NO_FINISH = re.sub(
    rb"(<Name>Ship</Name>.*?)<Finish>[^<]*</Finish>", rb"\1", START_ONLY, count=1, flags=re.S
)


@pytest.mark.parametrize("slot", ["", "prior", "current"])
@pytest.mark.parametrize(
    "data", [START_ONLY, START_NO_FINISH], ids=["start-9999-finish-drawn", "start-9999-no-finish"]
)
def test_a_task_whose_start_alone_is_undrawable_is_refused_at_the_door(
    srv: Server, slot: str, data: bytes
) -> None:
    """N3b (R34-V1): a schedule whose task 4 STARTS 9999-03-01 (its finish drawn, or none). The
    intake looked at each task's finish and the status date: the file loaded, its start undrawn.
    Now the file is not loaded — the sentence names the file and the bound, never the date."""
    assert data != PRIOR_XML and b"9999-03-01" in data
    if slot:
        srv.drop("list.xlsx", LIST_XLSX, slot)
    else:
        srv.drop("list.xlsx", LIST_XLSX)
    before = held(srv)
    page = "compare" if slot else "timeline"
    route = "/onepager-compare/upload" if slot else "/onepager/upload"
    assert upload(srv, route, "Start.xml", data, {"slot": slot} if slot else {}) == 303
    assert msg(srv, page) == intake_refusal("Start.xml")
    assert "9999" not in msg(srv, page)
    assert same(held(srv), before)
    assert sweep(srv) == []


# ── T3: the typed data date's refusal is an ERROR (R34-V1's S7b) ───────────────────────────────


@pytest.mark.parametrize("page", ["timeline", "compare"])
def test_the_refusal_of_a_typed_data_date_is_an_error_not_a_pass(srv: Server, page: str) -> None:
    """S7b (R34-V1): the sentence for a typed 9999-03-01 shows as a WARNING (status ``warn``), the
    session's error flag set — never as a pass toast (a refusal that looks like a success).
    Checked at both doors: the form's banner and the studio's JSON toast."""
    (_near_compare if page == "compare" else _near_timeline)(srv)
    srv.post(f"{PATH[page]}/today", {"today": NEAR})
    flag = srv.state.onepager_compare_is_error if page == "compare" else srv.state.onepager_is_error
    assert flag is True
    got = request(srv.port, "GET", f"/api/state?page={page}", timeout=60)
    assert json.loads(got.body)["banner"] == {"text": CONTROL, "status": "warn"}
    got = request(
        srv.port,
        "POST",
        "/api/today",
        body=json.dumps({"page": page, "today": NEAR}).encode(),
        headers=[("Content-Type", "application/json")],
        timeout=120,
    )
    assert json.loads(got.body)["toast"] == {"text": CONTROL, "status": "warn"}


# ── SRC-FIX (R-195; R34-V2 X1): a row SKIPPED for its date keeps no note of how it was drawn ───


@pytest.mark.parametrize(
    ("start", "finish", "kept"),
    [
        ("12/9999", "", "“12/9999” names a month, not a day — drawn across the whole month"),
        ("12/1/9998 - 1/5/9999", "1/5/9999", "the range in C ends on D's finish — read as"),
    ],
    ids=["month-token", "range-read-as"],
)
def test_a_list_row_skipped_for_its_date_keeps_no_note_of_how_it_is_drawn(
    srv: Server, start: str, finish: str, kept: str
) -> None:
    """X1: a list row whose span reaches a date no slide can draw is SKIPPED by name — and the
    note its span earned before the bound ("… drawn across the whole month", "… read as …") is
    NOT kept beside it (on the tree before SRC-FIX it was: a note saying how a row is drawn that
    nothing draws). The same notes on a drawable row (9998-12, the last month a slide draws)
    stay."""
    srv.drop(
        "l.xlsx",
        twin_xlsx(
            (
                HEAD,
                ("A", "anchor", "12/1/9998", "12/20/9998", ""),
                ("A", "probe", start, finish, ""),
            ),
            omit_blank=True,
        ),
    )
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["anchor"]
    assert f"row 3 (A · probe): a date — {OUT}; skipped" in doc.problems
    assert [n for n in doc.notes if n.startswith("row 3")] == []
    assert sweep(srv) == []
    fits = Server.start()
    try:
        fits.drop(
            "l.xlsx",
            twin_xlsx(
                (
                    HEAD,
                    ("A", "anchor", "12/1/9998", "12/20/9998", ""),
                    (
                        "A",
                        "probe",
                        start.replace("9999", "9998"),
                        finish.replace("9999", "9998"),
                        "",
                    ),
                ),
                omit_blank=True,
            ),
        )
        drawn = fits.state.onepager
        assert drawn is not None
        assert [it.name for it in drawn.items] == ["anchor", "probe"]
        assert [
            n for n in drawn.notes if n.startswith("row 3") and kept.replace("9999", "9998") in n
        ]
    finally:
        fits.close()


# ── RVT-FIX (SRC-RV T-3): the ORDER of a drawn row's two notes ──────────────────────────────────


def test_a_drawn_rows_read_as_note_stands_before_its_dates_swapped_note(srv: Server) -> None:
    """SRC-RV T-3: a row can earn BOTH notes — C ``3/9/2026 - 3/1/2026`` (a reversed range) with D
    ``3/1/2026`` (the range's finish): "the range in C ends on D's finish — read as …" first (how
    the row was read), then "finish before start — dates swapped" (what was done to it). Their
    order was pinned nowhere: a mutant that emitted the swap note first survived 819 + 199 tests.

    Red under that mutant (the ``row_note`` appended after the swap note) — commands in the
    builder's notes (X-c, WP-3: not kept — to reproduce, in a COPY move the ``if row_note:`` block
    of ``reports/onepager.py`` after the "dates swapped" note, and run this test)."""
    srv.drop(
        "l.xlsx",
        twin_xlsx(
            (HEAD, ("A", "back", "3/9/2026 - 3/1/2026", "3/1/2026", "")),
            omit_blank=True,
        ),
    )
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["back"]
    mine = [n for n in doc.notes if n.startswith("row 2 ")]
    assert [n.split("): ", 1)[1][:19] for n in mine] == [
        "the range in C ends",
        "finish before start",
    ]


# ── SRC-FIX (R-195; R34-V2 T1, T2, T3, T6): the bound's LAYOUT, which TASK, the record's FIRST row,
# an inactive task, the example's preview ────────────────────────────────────────────────────────


def test_a_date_status_lists_row_reaching_a_date_no_slide_can_draw_is_skipped_by_name(
    srv: Server,
) -> None:
    """T1 (R34-V2): the list's layout FORCED to date · status at upload, a row whose one date
    cell is the range 12/30/9998 - 1/2/9999. The bound holds for that layout too: the row is
    skipped by name, the other drawn, no route a 500 (a bound applied to the start · finish layout
    alone read the row and six routes answered 500)."""
    book = twin_xlsx(
        [
            ("Swimlane", "Task", "Date", "Status"),
            ("Eng", "Far", "12/30/9998 - 1/2/9999", ""),
            ("Ver", "Test", "3/5/2026", ""),
        ]
    )
    assert upload(srv, "/onepager/upload", "ds.xlsx", book, {"layout": "date-status"}) == 303
    doc = srv.state.onepager
    assert doc is not None
    assert [it.name for it in doc.items] == ["Test"]
    assert f"row 2 (Eng · Far): a date — {OUT}; skipped" in doc.problems
    assert sweep(srv) == []


def _far_task(uid: int, extra: str = "") -> bytes:
    """:data:`PRIOR_XML` with task ``uid``'s Finish moved to 9999-12-31 (and ``extra`` added)."""
    xml = PRIOR_XML.decode()
    found = re.search(rf"<Task><UID>{uid}</UID>.*?</Task>", xml, re.S)
    assert found is not None, uid
    block = found.group(0)
    moved = re.sub(
        r"<Finish>[^<]+</Finish>", "<Finish>9999-12-31T17:00:00</Finish>", block, count=1
    )
    assert moved != block
    moved = moved.replace("</Task>", extra + "</Task>")
    return xml.replace(block, moved).encode()


@pytest.mark.parametrize(
    ("case", "data"),
    [
        ("first-task-the-summary", _far_task(0)),  # task 0: the file's FIRST task, a summary
        ("a-summary-not-first", _far_task(3, "<Summary>1</Summary>")),
        ("a-milestone", _far_task(4, "<Milestone>1</Milestone>")),
        ("an-inactive-task", _far_task(INACTIVE_UID)),
    ],
    ids=lambda v: v if isinstance(v, str) else "",
)
def test_whichever_task_holds_the_date_the_schedule_is_refused_at_the_door(
    srv: Server, case: str, data: bytes
) -> None:
    """T2 + T6 (R34-V2): the far date on the file's FIRST task, on a SUMMARY that is not first,
    on a MILESTONE, and on an INACTIVE task — each refused at the door by the fixed sentence, the
    slot keeping what it held (a scan that skipped any one kind loaded the file: for the first,
    the summary and the milestone six routes then answered 500)."""
    srv.drop("list.xlsx", LIST_XLSX)
    before = held(srv)
    assert upload(srv, "/onepager/upload", "Far.xml", data, {}) == 303
    assert msg(srv, "timeline") == intake_refusal("Far.xml"), case
    assert same(held(srv), before)
    assert sweep(srv) == []


def test_a_records_first_row_reaching_a_date_no_slide_can_draw_is_refused(
    near_exports: dict[str, dict[str, bytes]],
) -> None:
    """T3 (R34-V2): the record's FIRST data row (row 2, task 1 "Design") moved into 9999 — every
    other record witness edits task 4's row 5. Refused by the fixed words naming row 2, the
    session untouched (a check that started at the second row restored it: 500)."""
    data = _record_map(
        near_exports["timeline"]["pptx"],
        _in_slot(
            "list", b'"Design","9998-12-22","9998-12-22"', b'"Design","9999-01-02","9999-01-02"'
        ),
    )
    _refused_restore("timeline", "r.pptx", data, _row_refusal("r.pptx", "list", row=2))


def test_the_examples_preview_does_not_take_a_date_no_slide_can_draw(srv: Server) -> None:
    """T6 (R34-V2): ``/api/preview`` with ``example: true`` proposing 9999-01-01 answers 200 at
    the clock's date (the server's fixed clock, ``TODAY``: the proposal not taken, as one not
    read); an in-range proposal is taken."""
    clock = TODAY.isoformat()
    assert _preview(srv, page="timeline", example=True, today="9999-01-01") == (200, clock)
    assert _preview(srv, page="timeline", example=True, today="2026-03-04") == (200, "2026-03-04")
