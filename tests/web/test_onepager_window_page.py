"""The One-Pager date window through the app (operator request 2026-09-23, ADR-0527): the two date
inputs on /onepager and /onepager-compare, what the page states about the window, and that the
slide, the PowerPoint, ▦ DATA and ⤓ EXCEL all read the window's items.

The list is ADR-0446's twin workbook; on the window 2027-01-01 .. 2027-06-30 nine of its sixteen
items touch the window (six of them straddle an edge) and seven lie wholly outside it — counted by
hand from the twin's dates, not by the code under test.

Red-first (2026-09-24): on the pristine tree the window routes were 404/405 and neither page
carried a date input — every test here failed.

2026-12-27 (LODESTAR 2.10.1, ADR-0584): the note under the slide said that the items outside the
window are left off "the PowerPoint" and "the Excel list" too. Every file the page exports holds
them. The last test was red on that sentence alone; what the files hold did not change.

Since ADR-0612 both pages are Marco's: the same claims, read off his page. The two dates are a pane
of his Format menu, the slide's layout is in his ``lsState`` block, and the PDF is one file more.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re
import zipfile
import zlib

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web.app import SessionState, create_app
from web.marco_kit import marco_of
from web.onepager_twin import TWIN_ROWS, twin_xlsx

TODAY = dt.date(2027, 3, 1)
WINDOW = {"start": "2027-01-01", "end": "2027-06-30", "action": "apply"}
#: the twin's items wholly outside the window (hand-counted from TWIN_ROWS)
OUTSIDE = (
    "Boots 2",
    "CDR",
    "Crewed Lander Campaign",
    "MET On-Dock",
    "Screen Assembly, Design &amp; Fabrication",
    "TRR",
    "ECT Test",
)


@pytest.fixture
def state() -> SessionState:
    st = SessionState()
    marco_of(st).onepager_today = TODAY
    return st


@pytest.fixture
def client(state: SessionState) -> TestClient:
    return TestClient(create_app(state))


def _load(client: TestClient) -> str:
    r = client.post(
        "/onepager/upload",
        files={"file": ("list.xlsx", twin_xlsx(TWIN_ROWS), "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    return client.get("/onepager").text


def _window(client: TestClient, route: str, **form: str) -> str:
    r = client.post(route, data=form, follow_redirects=False)
    assert r.status_code == 303
    return client.get(r.headers["location"]).text


def _state_block(page: str) -> dict:
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', page, re.S)
    assert m is not None
    return json.loads(m.group(1))


def _layout(page: str) -> dict:
    lay = _state_block(page)["layout"]
    assert lay is not None, "the page has no slide"
    return lay


def _shown(page: str) -> str:
    """The page without its scripts and JSON: what is read on it, not what it is painted from."""
    return re.sub(r"<script\b.*?</script>", "", page, flags=re.S)


def _banner(page: str) -> tuple[str, str]:
    """``(role, sentence)`` of the page's one-shot banner."""
    m = re.search(
        r'id=lsBanner><div class="[^"]*" role=(\w+)>.*?__msg">(.*?)</div>', _shown(page), re.S
    )
    return (m.group(1), html.unescape(m.group(2))) if m else ("", "")


def _dates(page: str, route: str) -> tuple[str, str, bool]:
    """The window's form as the page shows it: its two dates, and whether it offers the way back
    to all dates."""
    m = re.search(rf'<form action="{route}" method=post.*?</form>', _shown(page), re.S)
    assert m, "no date window form"
    boxes = dict(re.findall(r'<input type=date name="(\w+)"[^>]*? value="([^"]*)"', m.group(0)))
    assert set(boxes) == {"start", "end"}, boxes
    return boxes["start"], boxes["end"], "Show all dates" in m.group(0)


def _drawer(page: str) -> str:
    """The first table of the DATA drawer: the list's rows, or the compared rows."""
    return page.split("<div class=ls-data id=lsData hidden>", 1)[1].split("</table>", 1)[0]


def test_the_page_offers_the_two_dates_and_no_window_means_the_whole_list(
    client: TestClient, state: SessionState
) -> None:
    page = _load(client)
    assert _dates(page, "/onepager/window") == ("", "", False)
    assert "Date window 2" not in _shown(page) and "WINDOW 2" not in _shown(page)
    assert marco_of(state).onepager_window is None
    assert len(_layout(page)["items"]) == 16


def test_a_window_scopes_the_slide_and_names_every_item_it_leaves_off(
    client: TestClient, state: SessionState
) -> None:
    _load(client)
    page = _window(client, "/onepager/window", **WINDOW)
    assert marco_of(state).onepager_window == (dt.date(2027, 1, 1), dt.date(2027, 6, 30))
    assert _banner(page) == ("status", "Date window set: 2027-01-01 to 2027-06-30.")
    assert _dates(page, "/onepager/window") == ("2027-01-01", "2027-06-30", True)
    shown = _shown(page)
    lay = _layout(page)
    assert (lay["t0"], lay["t1"]) == ("2027-01-01", "2027-07-01")
    assert len(lay["items"]) == 9
    assert all(lay["x0"] <= p["x0"] <= p["x1"] <= lay["x1"] for p in lay["items"])
    assert (
        "Date window 2027-01-01 to 2027-06-30: showing 9 of 16 item(s); 7 wholly outside" in shown
    )
    notice = shown.split("wholly outside it are left off", 1)[1].split("</ul>", 1)[0]
    for name in OUTSIDE:
        assert name in notice
    assert "slide — the date window 1/1/27 \u2013 6/30/27." in shown
    assert "3 milestones" not in shown  # the takeaway counts the window, not the list
    assert "WINDOW 2027-01-01 to 2027-06-30" in shown
    drawer = _drawer(page)
    assert drawer.count("<tr><td>") == 9 and "Boots 2" not in drawer


def test_the_headline_counts_the_milestones_and_activities_the_window_keeps(
    client: TestClient, state: SessionState
) -> None:
    """E-12-F1: the page's takeaway counts what the SLIDE draws — the window's items — never the
    whole list's. Counted by hand from ``TWIN_ROWS`` (the module's own docstring and
    ``OUTSIDE``), not from the code:

    * the whole list is sixteen items (the row "Blue Origin On-Dock" carries a date no reader can
      read and is skipped): milestones Boots 1, Boots 2, CDR, MET On-Dock, TRR and MET ATP for
      Hot-Fire — 6, the other 10 activities — in 7 swimlanes (the "GRC- (MCaRR-2)" spacing variant
      is one swimlane, and the blank-swimlane last row joins the one above it);
    * on 2027-01-01 .. 2027-06-30 nine touch the window: milestones Boots 1 (6/27/27) and MET ATP
      for Hot-Fire (1/25/27), and seven activities — Uncrewed Lander Campaign, MET Testing,
      Overall GTA Window, Stack No. 2 Testing, Build up, test, tear down, Life Testing and
      Prepare Test Rig — in 7 swimlanes: 2 milestones and 7 activities.

    Red under the mutant that hands the takeaway the LIST instead of the window's items
    (``slide_sentences(lay, doc, doc, ...)``): it says "6 milestones and 10 activities" over a
    slide that draws 2 and 7 — and every test of the page, the export and the browser passed it
    (the E-12 verifier's M13w)."""
    page = _load(client)
    whole = "7 swimlanes, 6 milestones and 10 activities on one slide \u2014 2025 to 2028."
    assert whole in _shown(page)
    page = _window(client, "/onepager/window", **WINDOW)
    assert marco_of(state).onepager_window == (dt.date(2027, 1, 1), dt.date(2027, 6, 30))
    lay = _layout(page)
    assert len(lay["items"]) == 9  # the slide draws the nine
    assert (
        "7 swimlanes, 2 milestones and 7 activities on one slide "
        "\u2014 the date window 1/1/27 \u2013 6/30/27." in _shown(page)
    )
    assert "6 milestones" not in page and "10 activities" not in page


def test_the_exports_follow_the_window(client: TestClient) -> None:
    _load(client)
    _window(client, "/onepager/window", **WINDOW)
    x = client.get("/export/xlsx/onepager")
    assert x.status_code == 200
    items, _skipped, notes = list(read_xlsx(x.content).values())[:3]
    assert len([r for r in items[1:] if any(r)]) == 9  # the header row, then nine items
    flat = [c for r in notes for c in r]
    assert any(c.startswith("date window 2027-01-01 to 2027-06-30: 7 item(s)") for c in flat)
    assert sum(c.startswith("left off (outside the window): ") for c in flat) == 7
    p = client.get("/export/pptx/onepager")
    assert p.status_code == 200
    with zipfile.ZipFile(io.BytesIO(p.content)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    assert "window 1/1/27 \u2013 6/30/27 · 9 items" in slide
    assert "Boots 2" not in slide and "Uncrewed Lander Campaign" in slide


def test_an_empty_window_keeps_its_controls_and_refuses_the_slide(
    client: TestClient, state: SessionState
) -> None:
    _load(client)
    page = _window(client, "/onepager/window", start="2031-01-01", end="2031-02-01")
    assert "No item of 16 falls inside the date window 1/1/31 \u2013 2/1/31." in _shown(page)
    assert _dates(page, "/onepager/window") == ("2031-01-01", "2031-02-01", True)
    assert _state_block(page)["layout"] is None
    for fmt in ("pptx", "pdf"):
        r = client.get(f"/export/{fmt}/onepager")
        assert r.status_code == 422 and "date window" in r.json()["error"], fmt
    page = _window(client, "/onepager/window", action="clear")
    assert marco_of(state).onepager_window is None and _banner(page) == (
        "status",
        "Showing all dates.",
    )
    assert len(_layout(page)["items"]) == 16


@pytest.mark.parametrize(
    ("start", "end", "said"),
    [
        ("2027-06-30", "2027-01-01", "the last date 2027-01-01 is before the first 2027-06-30"),
        ("", "2027-01-01", "enter both dates (“blank” not read)"),
        ("tomorrow", "2027-01-01", "enter both dates (“tomorrow” not read)"),
    ],
)
def test_a_bad_window_is_refused_by_name_and_the_current_one_kept(
    client: TestClient, state: SessionState, start: str, end: str, said: str
) -> None:
    _load(client)
    _window(client, "/onepager/window", **WINDOW)
    page = _window(client, "/onepager/window", start=start, end=end, action="apply")
    role, sentence = _banner(page)
    assert role == "alert" and f"Date window not applied — {said}" in sentence
    assert marco_of(state).onepager_window == (dt.date(2027, 1, 1), dt.date(2027, 6, 30))


def test_a_typed_month_window_spans_whole_months(client: TestClient, state: SessionState) -> None:
    _load(client)
    _window(client, "/onepager/window", start="01/2027", end="6/2027", action="apply")
    assert marco_of(state).onepager_window == (dt.date(2027, 1, 1), dt.date(2027, 6, 30))


def test_clearing_the_list_clears_its_window(client: TestClient, state: SessionState) -> None:
    _load(client)
    _window(client, "/onepager/window", **WINDOW)
    client.post("/onepager/clear")
    assert marco_of(state).onepager_window is None


# ── /onepager-compare ─────────────────────────────────────────────────────────────────────────

#: CURRENT: "Boots 1" slips from 6/27/27 out of the window to 9/1/27; "MET On-Dock" (10/15/26,
#: outside) slips into it at 2/1/27; everything else unchanged.
CURRENT_ROWS = tuple(
    ("Flight Manifests", "Boots 1", "9/1/2027")
    if r[:2] == ("Flight Manifests", "Boots 1")
    else ("Crew Life", "MET On-Dock", "2/1/2027")
    if r[:2] == ("Crew Life", "MET On-Dock")
    else r
    for r in TWIN_ROWS
)


def _both(client: TestClient) -> str:
    for slot, rows, name in (
        ("prior", TWIN_ROWS, "March.xlsx"),
        ("current", CURRENT_ROWS, "April.xlsx"),
    ):
        r = client.post(
            "/onepager-compare/upload",
            files={"file": (name, twin_xlsx(rows), "application/octet-stream")},
            data={"slot": slot},
            follow_redirects=False,
        )
        assert r.status_code == 303
    return client.get("/onepager-compare").text


def test_the_compare_window_keeps_a_slip_out_of_the_window_on_the_slide(
    client: TestClient, state: SessionState
) -> None:
    page = _both(client)
    assert _dates(page, "/onepager-compare/window") == ("", "", False)
    assert len(_layout(page)["items"]) == 16
    page = _window(client, "/onepager-compare/window", **WINDOW)
    assert marco_of(state).onepager_compare_window == (dt.date(2027, 1, 1), dt.date(2027, 6, 30))
    lay = _layout(page)
    by = {p["name"]: p for p in lay["items"]}
    assert len(by) == 10  # the nine inside, plus MET On-Dock slipping INTO the window
    boots = by["Boots 1"]  # slipped OUT: its ghost stays, its arrow runs to the right edge
    assert boots["status"] == "slipped" and boots["x0"] is None
    # the move keeps its true figure — in the CHANGE SUMMARY since ADR-0545 (it was the label's
    # ``delta == "+66 cal d"``; re-derived 2026-11-30)
    assert boots["arrow_x1"] == pytest.approx(lay["x1"]) and boots["delta"] == ""
    strip = next(" ".join(s_["lines"]) for s_ in lay["summaries"] if s_["lane"] == boots["lane"])
    assert "Boots 1: moved +66 cal d" in strip
    dock = by["MET On-Dock"]  # slipped IN: no ghost, the arrow starts at the left edge
    assert dock["ghost_x0"] is None and dock["arrow_x0"] == pytest.approx(lay["x0"])
    shown = _shown(page)
    assert "Date window 2027-01-01 to 2027-06-30: showing 10 of 16 item(s); 6 wholly" in shown
    assert "2 slipped, 0 pulled in, 8 unchanged, 0 new, 0 removed" in shown
    assert _drawer(page).count("<tr><td>") == 10
    summary = shown.split("Per-swimlane summary", 1)[1].split("</table>", 1)[0]
    total = re.findall(r"<td[^>]*>([^<]*)</td>", summary.split("<td>Total</td>", 1)[1])
    assert total[:4] == ["2", "0", "0", "8"]  # slipped, pulled in, start moved, unchanged
    x = client.get("/export/xlsx/onepager-compare")
    compared = next(iter(read_xlsx(x.content).values()))
    assert len([r for r in compared[1:] if any(r)]) == 10
    assert client.get("/export/pptx/onepager-compare").status_code == 200


def test_an_empty_compare_window_keeps_its_controls(
    client: TestClient, state: SessionState
) -> None:
    _both(client)
    page = _window(client, "/onepager-compare/window", start="2031-01-01", end="2031-02-01")
    assert "No compared item of 16 falls inside the date window" in _shown(page)
    assert _dates(page, "/onepager-compare/window") == ("2031-01-01", "2031-02-01", True)
    assert _state_block(page)["layout"] is None
    assert client.get("/export/pptx/onepager-compare").status_code == 422
    page = _window(client, "/onepager-compare/window", action="clear")
    assert marco_of(state).onepager_compare_window is None
    client.post("/onepager-compare/window", data=WINDOW)
    client.post("/onepager-compare/clear")
    assert marco_of(state).onepager_compare_window is None


# ── what the note says of a FILE is what the file does (LAW 1; ADR-0584) ──────────────────────

#: Items outside the window on both pages, each with its date as its cell of ``TWIN_ROWS`` has it
#: (46840 is a real Excel date, 3/28/2028).
FAR = {
    "Boots 2": "46840",
    "Crewed Lander Campaign": "03/15/2028 - 07/10/2028",
    "ECT Test": "11/4/2026 - 12/12/26",
}
#: ``route -> the date window's note, whole``.
TOLD = {
    "/onepager": "Date window 2027-01-01 to 2027-06-30: showing 9 of 16 item(s); 7 wholly outside "
    "it are left off the slide and ▦ DATA. An exported file still holds them, with their names and "
    "dates:",
    "/onepager-compare": "Date window 2027-01-01 to 2027-06-30: showing 10 of 16 item(s); 6 wholly "
    "outside it are left off the slide and the compared rows of ▦ DATA — the change log keeps "
    "every one that changed. An exported file still holds them, with their names and dates:",
}


def _held(data: bytes) -> str:
    """Every word a file holds: each part of a zip, each unpacked stream of a PDF."""
    if data.startswith(b"%PDF"):
        out = []
        for m in re.finditer(rb"stream\r?\n", data):
            try:
                out.append(
                    zlib.decompressobj().decompress(data[m.end() :]).decode("utf-8", "replace")
                )
            except zlib.error:
                continue
        return "\n".join(out)
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        parts = [zf.read(n).decode("utf-8", "replace") for n in zf.namelist()]
    return "\n".join(html.unescape(html.unescape(p)) for p in parts)


@pytest.fixture
def windowed(client: TestClient) -> TestClient:
    _load(client)
    _both(client)
    for route in TOLD:
        _window(client, f"{route}/window", **WINDOW)
    return client


@pytest.mark.parametrize("route", list(TOLD))
def test_every_file_the_page_exports_holds_the_items_outside_the_window(
    windowed: TestClient, route: str
) -> None:
    """The fact the note is about: CONTROL (green before and after) — the PowerPoint, the
    workbook, the Word document and (since ADR-0612) the PDF: every format the page's export
    routes write."""
    for fmt in ("pptx", "xlsx", "docx", "pdf"):
        got = windowed.get(f"/export/{fmt}{route}")
        assert got.status_code == 200, (fmt, got.text[:200])
        held = _held(got.content)
        for name, date in FAR.items():
            assert re.search(rf"\b{name}\b", held) and date in held, (fmt, name, date)


@pytest.mark.parametrize("route", list(TOLD))
def test_the_window_note_says_that_an_exported_file_still_holds_them(
    windowed: TestClient, route: str
) -> None:
    assert _note(windowed.get(route).text) == TOLD[route]
    # ... and so it does when no item is left to draw
    said = _note(_window(windowed, f"{route}/window", start="2031-01-01", end="2031-02-01"))
    assert "showing 0 of 16 item(s); 16 wholly outside" in said
    assert said.endswith(TOLD[route].partition("wholly outside it")[2])


def _note(page: str) -> str:
    """The date window's note, whole, as the page shows it: one, and no other."""
    said = re.findall(r">(Date window \d{4}-\d\d-\d\d to [^<]*)<", _shown(page))
    assert len(said) == 1, said
    return html.unescape(said[0])
