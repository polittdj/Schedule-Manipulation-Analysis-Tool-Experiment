"""The /onepager-compare page through the app: the two slots, the comparison it shows, the exports,
the design rows (ADR-0465).

The synthetic pair is the twin workbook (ADR-0446's) as PRIOR and a re-dated copy as CURRENT — a
slip, a pull-in, a new row, a removed row, a type change — so every figure the page prints is one
the engine tests already pin. Red-first (2026-09-05): before the route existed every request here
was a 404.

Since ADR-0612 the page is Marco's: the same claims, read off his page. The slide's layout is in
his ``lsState`` block; the sentences are looked for in what is SHOWN (scripts taken out), because
that block repeats most of them. The two slots and the change log are in a menu and in the DATA
table there, and the page speaks English only.
"""

from __future__ import annotations

import datetime as dt
import html
import io
import json
import re
import xml.etree.ElementTree as ET
import zipfile

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.reports.xlsx_read import read_xlsx
from schedule_forensics.web.app import SessionState, create_app
from schedule_forensics.web.i18n import catalog_for
from schedule_forensics.web.onepager_compare import COMPARE_EXPLAINER
from web.marco_kit import marco_of
from web.onepager_twin import TWIN_ROWS, twin_xlsx

TODAY = dt.date(2026, 9, 1)

#: The CURRENT sheet: the twin with "Boots 1" slipped 30 calendar days, "CDR" pulled in 7, "MET
#: Testing" removed, "Boots 3" added, "TRR" (a milestone) turned into a two-week activity.
CURRENT_ROWS: tuple[tuple[object, ...], ...] = (
    *(
        row
        for row in (
            ("Flight Manifests", "Boots 1", 46595)
            if r[:2] == ("Flight Manifests", "Boots 1")
            else ("Dallas", "CDR", 46655)
            if r[:2] == ("Dallas", "CDR")
            else None
            if r[:2] == ("Crew Life", "MET Testing")
            else ("GRC- (MCaRR-2)", "TRR", "9/20/2026 - 10/4/2026")
            if r[:2] == ("GRC- (MCaRR-2)", "TRR")
            else r
            for r in TWIN_ROWS
        )
        if row is not None
    ),
    ("Flight Manifests", "Boots 3", "12/1/2028"),
)


@pytest.fixture
def state() -> SessionState:
    st = SessionState()
    marco_of(st).onepager_today = TODAY
    return st


@pytest.fixture
def client(state: SessionState) -> TestClient:
    return TestClient(create_app(state))


def _upload(client: TestClient, data: bytes, slot: str, name: str) -> str:
    r = client.post(
        "/onepager-compare/upload",
        files={"file": (name, data, "application/octet-stream")},
        data={"slot": slot},
        follow_redirects=False,
    )
    assert r.status_code == 303 and r.headers["location"] == "/onepager-compare"
    return client.get("/onepager-compare").text


def _both(client: TestClient) -> str:
    _upload(client, twin_xlsx(TWIN_ROWS), "prior", "March_baseline.xlsx")
    return _upload(client, twin_xlsx(CURRENT_ROWS), "current", "April_update.xlsx")


def _state_block(page: str) -> str:
    """The JSON the page's script paints from, as it stands in the page."""
    m = re.search(r'<script type="application/json" id=lsState>(.*?)</script>', page, re.S)
    assert m, "the state JSON block is missing"
    return m.group(1)


def _layout_block(page: str) -> dict:
    lay = json.loads(_state_block(page))["layout"]
    assert lay is not None, "the page has no slide"
    return lay


def _no_slide(page: str) -> bool:
    return json.loads(_state_block(page))["layout"] is None


def _shown(page: str) -> str:
    """The page without its scripts and JSON: what is read on it, not what it is painted from."""
    return re.sub(r"<script\b.*?</script>", "", page, flags=re.S)


def _banner(page: str) -> tuple[str, str]:
    """``(role, sentence)`` of the page's one-shot banner."""
    m = re.search(
        r'id=lsBanner><div class="[^"]*" role=(\w+)>.*?__msg">(.*?)</div>', _shown(page), re.S
    )
    return (m.group(1), html.unescape(m.group(2))) if m else ("", "")


def _notice(page: str, key: str) -> tuple[str, list[str]]:
    """``(title, lines)`` of the notice ``key`` under the slide, as shown."""
    m = re.search(rf'data-notice="{key}">(.*?)</div></div></div>', _shown(page), re.S)
    if m is None:
        return "", []
    title = re.search(r'__title">(.*?)</div>', m.group(1), re.S)
    lines = re.findall(r"<li>(.*?)</li>", m.group(1), re.S)
    return html.unescape(title.group(1)) if title else "", [html.unescape(x) for x in lines]


def _tables(page: str) -> dict[str, str]:
    """The page's three tables: the compared rows and the change log (the DATA drawer, closed
    until asked for) and the per-swimlane summary."""
    drawer = re.search(
        r"<div class=ls-data id=lsData hidden>(<table.*?</table>)(<table.*?</table>)</div>",
        page,
        re.S,
    )
    summary = re.search(r"Per-swimlane summary[^<]*</div>(<table.*?</table>)", page, re.S)
    assert drawer and summary and "id=lsChangeLog" in drawer.group(2)
    return {"rows": drawer.group(1), "log": drawer.group(2), "summary": summary.group(1)}


def _cells(row: str) -> list[str]:
    return [html.unescape(c) for c in re.findall(r"<t[dh][^>]*>([^<]*)</t[dh]>", row)]


def _row(table: str, first: str, second: str | None = None) -> dict[str, str]:
    """The row that starts with ``first`` (and ``second``), by its column headings."""
    head, *rows = [_cells(tr) for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", table, re.S)]
    got = [c for c in rows if c[0] == first and second in (None, c[1])]
    assert len(got) == 1, (first, second, got)
    return dict(zip(head, got[0], strict=True))


def test_the_empty_page_offers_two_slots_the_rules_and_no_slide(client: TestClient) -> None:
    page = client.get("/onepager-compare").text
    shown = _shown(page)
    assert "Drop two One-Pager lists" in shown and _no_slide(page)
    for key in ("Prior", "Current"):
        form = re.search(rf"<form [^>]*id=lsSlot{key} .*?</form>", shown, re.S)
        assert form, key
        assert 'action="/onepager-compare/upload"' in form.group(0)
        assert f"name=slot value={key.lower()}>" in form.group(0)  # each says which list it is
        assert f"id=lsFile{key}" in form.group(0) and "Nothing loaded yet." in form.group(0)
    assert shown.count("name=slot value=prior") == 1 == shown.count("name=slot value=current")
    assert "id=lsDropHint" in shown and "the page never guesses which list is PRIOR" in shown
    assert "How the two lists are matched" in shown and "never inferred from a file name" in shown
    assert "there is no threshold" in shown and "one <b>REMOVED</b> and one <b>NEW</b>" in shown
    assert 'href="/export/xlsx/onepager-template"' in shown
    for script in ("lodestar_slide.js", "lodestar_studio.js"):
        assert page.count(f"/static/{script}") == 1, script


def test_one_list_is_not_a_comparison(client: TestClient) -> None:
    page = _upload(client, twin_xlsx(TWIN_ROWS), "prior", "March_baseline.xlsx")
    shown = _shown(page)
    assert _banner(page) == (
        "alert",
        "Loaded 16 item(s) from March_baseline.xlsx as the PRIOR list; 1 row(s) skipped.",
    )
    assert "One list loaded" in shown and _no_slide(page)
    # DELIBERATE re-baseline (ADR-0524): each slot also says what it read in its status column
    # — ADR-0539 names it by the column the sheet used, so a sheet with none says so
    assert "Loaded March_baseline.xlsx · 16 item(s) · no status column · 1 row(s) skipped." in shown
    title, lines = _notice(page, "skipped")
    assert title == "ROWS SKIPPED" and len(lines) == 1
    assert lines[0].startswith("PRIOR: row 23") and "10/122/2026" in lines[0]
    for fmt in ("pptx", "xlsx", "pdf"):
        assert client.get(f"/export/{fmt}/onepager-compare").status_code == 422, fmt


def test_both_lists_draw_the_compare_slide_and_state_every_move(client: TestClient) -> None:
    page = _both(client)
    shown = _shown(page)
    # DELIBERATE re-baseline (ADR-0524): the headline counts what did NOT slip too — the
    # operator's goal is "to show the slips as well as show what has not slipped"
    assert (
        "2 slipped, 1 pulled in, 12 unchanged, 1 new, 1 removed — March_baseline.xlsx → "
        "April_update.xlsx." in shown
    )
    # two slips (Boots 1 +30, TRR +19): the takeaway names the larger one, with its unit
    assert "Worst slip: Boots 1 +30 cal d." in shown
    assert "Every move is in <b>calendar days</b>" in shown  # the unit is on the lede
    lay = _layout_block(page)
    assert (
        lay["prior_source"] == "March_baseline.xlsx"
        and lay["current_source"] == "April_update.xlsx"
    )
    assert lay["title"] == "March baseline → April update" and lay["today_x"] is not None
    by_name = {(p["name"], p["status"]): p for p in lay["items"]}
    # Re-derived on purpose (ADR-0545, D3, 2026-11-30): these pinned the variance run on the
    # labels (``delta == "+30 cal d"`` / ``"\u22127 cal d"``). The run is off the labels; each
    # figure is a line of its swimlane's CHANGE SUMMARY box — read here, by name.
    strips = {s_["lane"]: " ".join(s_["lines"]) for s_ in lay["summaries"]}
    slip = by_name[("Boots 1", "slipped")]
    assert slip["delta"] == "" and slip["arrow_x1"] > slip["arrow_x0"]
    assert "Boots 1: moved +30 cal d" in strips[slip["lane"]]
    pull = by_name[("CDR", "pulled in")]
    assert pull["delta"] == "" and pull["arrow_x1"] < pull["arrow_x0"]
    assert "CDR: moved \u22127 cal d" in strips[pull["lane"]]
    assert not any(p["delta"] for p in lay["items"])
    assert by_name[("Boots 3", "new")]["badge"] == "NEW"
    assert by_name[("MET Testing", "removed")]["badge"] == "REMOVED"
    trr = by_name[("TRR", "slipped")]
    assert (
        trr["ghost_milestone"] is True and trr["milestone"] is False
    )  # a diamond ghost under a bar
    assert len(lay["summaries"]) == len(lay["lanes"]) == 7
    # the panel contract: export wired, DATA table with every compared row, provenance line.
    # The CHANGE LOG (ADR-0545) is beside it, and both go out in the one workbook.
    assert 'href="/export/xlsx/onepager-compare"' in shown and "data-ls-data" in shown
    tables = _tables(page)
    assert tables["rows"].count("<tr><td>") == len(lay["items"]) == 17
    moved = {c[1] for c in map(_cells, tables["log"].split("<tr>")[2:])}
    assert moved == {"Boots 1", "CDR", "TRR", "Boots 3", "MET Testing"}
    assert "PRIOR: March_baseline.xlsx · CURRENT: April_update.xlsx · DATA DATE 2026-09-01" in shown
    assert 'href="/export/pptx/onepager-compare"' in shown
    # the type change and the intake's own decisions are on the page
    assert "a milestone in the prior sheet, an activity in the current" in shown
    _title, lines = _notice(page, "skipped")
    assert [line.split(":")[0] for line in lines] == ["PRIOR", "CURRENT"]


def test_the_list_of_skipped_rows_is_an_alert(client: TestClient) -> None:
    """As on the Timeline: an alert on the page before Marco's (``_notice_list("Rows skipped in the
    PRIOR list", ..., "warn", "alert")``)."""
    m = re.search(r'role=(\w+) data-notice="skipped"', _shown(_both(client)))
    assert m and m.group(1) == "alert"


def test_every_figure_the_takeaway_quotes_is_a_cell_the_page_renders(client: TestClient) -> None:
    """The r10 rule: the counts are the Total row's cells, the worst slip a row's delta cell."""
    page = _both(client)
    take = re.search(r"<h1 [^>]*id=lsTakeaway[^>]*>(.*?)</h1>", _shown(page), re.S)
    assert take
    summary = _tables(page)["summary"]
    total = _row(summary, "Total")
    quoted = re.sub(r"[A-Za-z_]+\.xlsx", "", take.group(1))
    counts = dict(
        (what, n)
        for n, what in re.findall(r"(\d+) (slipped|pulled in|unchanged|new|removed)", quoted)
    )
    assert counts == {k: total[k.capitalize()] for k in counts} and len(counts) == 5
    worst = re.search(r"Worst slip: (.+) ([+\u2212]\d+) cal d", quoted)
    assert worst and worst.groups() == (total["Worst slip"], total["cal d"])
    # every figure it quotes is one of the six just compared, or a digit of the item's name
    assert len(re.findall(r"[+\u2212-]?\d+", quoted)) == 5 + 1 + 1, quoted
    # the summary table: one row per swimlane and the Total row with the same counts
    assert len(re.findall(r"<tr[ >]", summary)) == 1 + 7 + 1  # header + 7 lanes + Total


def test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block(
    client: TestClient,
) -> None:
    page = _both(client)
    shown = _shown(page)
    markers = [
        "ONE-PAGER COMPARE</div>",
        "id=lsTakeaway",
        "id=lsSlide ",
        "<caption>Compared rows",
        "id=lsChangeLog",
        "id=lsNotices",
        "Per-swimlane summary",
        "How to read this</div>",
        "How the two lists are matched",
    ]
    positions = [shown.index(m) for m in markers]
    assert positions == sorted(positions), list(zip(markers, positions, strict=True))
    what, _how, why = COMPARE_EXPLAINER
    # like with like: the page writes the explainer HTML-escaped (an apostrophe as &#x27;), so the
    # sentence is looked for as HTML (2026-12-02, LODESTAR 2.4: "a bar's start" made the RAW
    # sentence absent from a page that carried it)
    assert f"<b>What it shows.</b> {html.escape(what)}" in shown
    assert f"<b>Why it matters.</b> {html.escape(why)}" in shown
    # one slide, and the two tables of the DATA drawer, and the summary: each once
    assert shown.count("id=lsSlide ") == 1 and shown.count("<table") == 3
    # the two slots are still on a page that has its comparison (File, Open)
    pane = shown[shown.index("id=lsPaneOpen") : shown.index("id=lsPaneRestore")]
    assert "id=lsSlotPrior" in pane and "id=lsSlotCurrent" in pane


def test_the_powerpoint_export_is_the_same_slide_with_native_delta_shapes(
    client: TestClient,
) -> None:
    page = _both(client)
    lay = _layout_block(page)
    r = client.get("/export/pptx/onepager-compare")
    assert r.status_code == 200
    assert (
        r.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )
    # ADR-0539: the ASCII-safe filename is unchanged; the real title rides as filename*
    assert r.headers["content-disposition"] == (
        'attachment; filename="March_baseline___April_update.pptx"; '
        "filename*=UTF-8''March%20baseline%20%E2%86%92%20April%20update.pptx"
    )
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    ET.fromstring(slide)
    ghosts = sum(1 for p in lay["items"] if p["ghost_x0"] is not None)
    arrows = sum(1 for p in lay["items"] if p["arrow_x0"] is not None)
    assert slide.count('name="Prior activity: ') + slide.count('name="Prior milestone: ') == ghosts
    assert slide.count('name="Slip: ') + slide.count('name="Pull-in: ') == arrows == 3
    assert slide.count('name="Tag: NEW — ') == 1 and slide.count('name="Tag: REMOVED — ') == 1
    assert slide.count('name="Summary: ') == 7 and "+30 cal d" in slide and "\u22127 cal d" in slide
    # native encoding: every ghost is a DASHED outline with no fill, every arrow has a triangle
    # head, and the one pull-in (plus the legend's) is the flipped connector
    assert slide.count('<a:prstDash val="dash"/>') == ghosts + 2  # + the two legend ghosts
    assert slide.count('<a:tailEnd type="triangle" w="med" len="med"/>') == arrows + 2
    assert slide.count('flipH="1"') == 1 + 1  # CDR's pull-in + the legend's pull-in
    prior = re.search(
        r'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Prior activity: [^"]*"[^>]*/>.*?</p:sp>', slide
    )
    assert prior and "<a:noFill/>" in prior.group(0) and 'prstDash val="dash"' in prior.group(0)
    assert "Controlled Unclassified Information • CUI" in slide
    assert "Prior: March_baseline.xlsx · Current: April_update.xlsx" in slide


def test_the_excel_export_carries_prior_current_and_delta_columns(client: TestClient) -> None:
    _both(client)
    r = client.get("/export/xlsx/onepager-compare")
    assert (
        r.status_code == 200
        and 'filename="one-pager-compare.xlsx"' in r.headers["content-disposition"]
    )
    sheets = read_xlsx(r.content)
    items = next(rows for name, rows in sheets.items() if "Compared" in name)
    header = next(row for row in items if row and row[0] == "Swimlane")
    assert "Finish delta (calendar days)" in header and "Current finish" in header
    boots = next(row for row in items if len(row) > 1 and row[1] == "Boots 1")
    assert boots[header.index("Finish delta (calendar days)")] == "30"
    # one workbook holds everything: the page's buttons for the log and the summary are gone
    assert any("summary" in name.lower() for name in sheets)
    log = next(rows for name, rows in sheets.items() if "log" in name.lower())
    assert any("moved +30 cal d (6/27/27 to 7/27/27)" in c for row in log for c in row)
    assert client.get("/export/docx/onepager-compare").status_code == 200
    pdf = client.get("/export/pdf/onepager-compare")  # served since ADR-0612 (404 before)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


def test_swap_title_and_clear(client: TestClient) -> None:
    _both(client)
    r = client.post("/onepager-compare/swap", follow_redirects=False)
    assert r.status_code == 303
    page = client.get("/onepager-compare").text
    assert _banner(page) == ("status", "Prior and current swapped.")
    # what was a slip is now a pull-in, by the same figure
    assert (
        "1 slipped, 2 pulled in, 12 unchanged, 1 new, 1 removed — April_update.xlsx → "
        "March_baseline.xlsx." in _shown(page)
    )
    lay = _layout_block(page)
    assert {(p["name"], p["status"]) for p in lay["items"]} >= {
        ("Boots 1", "pulled in"),
        ("CDR", "slipped"),
        ("Boots 3", "removed"),
        ("MET Testing", "new"),
    }
    r = client.post(
        "/onepager-compare/title",
        data={"title": "  Where the month went  "},
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = client.get("/onepager-compare").text
    assert _layout_block(page)["title"] == "Where the month went"
    pptx = client.get("/export/pptx/onepager-compare")
    assert 'filename="Where_the_month_went.pptx"' in pptx.headers["content-disposition"]
    assert client.post("/onepager-compare/clear", follow_redirects=False).status_code == 303
    page = client.get("/onepager-compare").text
    assert _banner(page) == ("status", "Both lists cleared.")
    assert "Drop two One-Pager lists" in _shown(page)
    assert _no_slide(page) and _shown(page).count("Nothing loaded yet.") == 2


def test_a_bad_file_an_unknown_slot_and_the_cap_are_refused_by_name(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    page = _upload(client, b"not a workbook", "current", "notes.xlsx")
    role, said = _banner(page)
    assert role == "alert" and "notes.xlsx was not loaded" in said and "none of them" in said
    page = _upload(client, b"PK\x03\x04 torn", "current", "torn.xlsx")  # begins as a workbook does
    role, said = _banner(page)
    assert role == "alert" and "Could not read that file" in said
    r = client.post(
        "/onepager-compare/upload",
        files={"file": ("x.xlsx", twin_xlsx(TWIN_ROWS), "application/octet-stream")},
        data={"slot": "middle"},
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = client.get("/onepager-compare").text
    role, said = _banner(page)
    assert role == "alert" and "Unknown slot “middle”" in said and _no_slide(page)
    assert _shown(page).count("Nothing loaded yet.") == 2  # it went into neither slot
    from schedule_forensics.web import lodestar_desk

    monkeypatch.setattr(lodestar_desk, "MAX_UPLOAD_BYTES", 64)
    page = _upload(client, twin_xlsx(TWIN_ROWS), "prior", "big.xlsx")
    role, said = _banner(page)
    assert role == "alert" and "exceeds the 0 MB cap" in said
    assert _shown(page).count("Nothing loaded yet.") == 2


def test_operator_text_never_becomes_markup(client: TestClient) -> None:
    hostile = (
        ("Swimlane Name", "Task", "Date"),
        ("<b>Lane</b> & co", "<script>alert(1)</script>", "1/1/2027 - 2/1/2027"),
    )
    later = (
        ("Swimlane Name", "Task", "Date"),
        ("<b>Lane</b> & co", "<script>alert(1)</script>", "1/1/2027 - 3/1/2027"),
        ("<b>Lane</b> & co", "<img src=x onerror=alert(2)>", "3/1/2027"),
    )
    _upload(client, twin_xlsx(hostile), "prior", "p<y>&z.xlsx")
    page = _upload(client, twin_xlsx(later), "current", "c<y>&z.xlsx")
    assert "<script>alert(1)" not in page and "<img src=x" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in _shown(page)
    lay = _layout_block(page)
    assert {p["name"] for p in lay["items"]} == {
        "<script>alert(1)</script>",
        "<img src=x onerror=alert(2)>",
    }
    assert "\\u003c" in _state_block(page)
    pptx = client.get("/export/pptx/onepager-compare")
    assert pptx.status_code == 200
    with zipfile.ZipFile(io.BytesIO(pptx.content)) as zf:
        ET.fromstring(zf.read("ppt/slides/slide1.xml"))


def test_the_nav_carries_the_page_on_the_library_rail(client: TestClient) -> None:
    home = client.get("/").text
    assert 'href="/onepager-compare"' in home and "One-Pager Compare" in home
    for lang in ("es", "fr", "de", "pt"):
        # the menu of POLARIS² is translated; Marco's page is English only (ADR-0612), so its
        # own words are not asked of the catalog any more
        assert "One-Pager Compare" in catalog_for(lang), lang


# ── round two (ADR-0524): column D, a repeated name, the true sheet row, the words on the page ─

#: A four-column pair, written the way Excel writes it (the spacer row between the swimlanes is
#: ABSENT from the file, so every Beta row sits on a later Excel row than its position).
PRIOR_D: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Task", "Date", "Status"),
    ("Alpha", "Design Review", "1/15/2027", "Complete"),
    ("Alpha", "Design Review", "5/15/2027", "Not Started"),
    ("Alpha", "Build", "2/1/2027 - 4/1/2027", "In Progress"),
    (),
    ("Beta", "Reopened", "2/10/2027", "Complete"),
    ("Beta", "Dropped", "1/20/2027", "Complete"),
)
CURRENT_D: tuple[tuple[object, ...], ...] = (
    ("Swimlane", "Task", "Date", "Status"),
    ("Alpha", "Design Review", "1/15/2027", "Complete"),
    ("Alpha", "Design Review", "5/15/2027", "In Progress"),
    ("Alpha", "Build", "2/1/2027 - 4/20/2027", "Complete"),
    (),
    ("Beta", "Reopened", "2/10/2027", "In Progress"),
    ("Beta", "Brand new", "5/1/2027", "Waiting on vendor"),
)


def _both_d(client: TestClient) -> str:
    _upload(client, twin_xlsx(PRIOR_D, omit_blank=True), "prior", "prior_d.xlsx")
    return _upload(client, twin_xlsx(CURRENT_D, omit_blank=True), "current", "current_d.xlsx")


def test_a_repeated_name_that_did_not_move_is_drawn_once_with_no_duplicate_tag(
    client: TestClient,
) -> None:
    page = _both_d(client)
    lay = _layout_block(page)
    reviews = [p for p in lay["items"] if p["name"] == "Design Review"]
    assert len(reviews) == 2 and {p["status"] for p in reviews} == {"unchanged"}
    assert all(p["badge"] == "" and p["ghost_x0"] is None for p in reviews)
    assert "DUPLICATE NAME" not in json.dumps(lay) and _notice(page, "dup") == ("", [])


def test_column_d_is_counted_checked_flagged_and_its_unread_words_named(
    client: TestClient,
) -> None:
    page = _both_d(client)
    shown = _shown(page)
    assert (
        "1 slipped, 0 pulled in, 3 unchanged, 1 new, 1 removed — prior_d.xlsx → "
        "current_d.xlsx. Worst slip: Build +19 cal d. 2 marked complete in column D." in shown
    )
    lay = _layout_block(page)
    assert sorted(p["name"] for p in lay["items"] if p["done"]) == ["Build", "Design Review"]
    assert [e["kind"] for e in lay["legend"]].count("done") == 1
    # the summary table and the drawer carry column D; the takeaway's count is the Total cell
    tables = _tables(page)
    assert _row(tables["summary"], "Total")["Complete"] == "2"
    reopened = _row(tables["rows"], "Beta", "Reopened")
    assert (reopened["Prior done"], reopened["Current done"]) == ("yes", "no")
    # a completion that went backwards is flagged; a word column D could not read is named;
    # a complete item that dropped off the list is named
    title, lines = _notice(page, "flags")
    assert title == "COMPLETION CHANGES BETWEEN THE LISTS" and len(lines) == 1
    assert "Reopened): marked complete in the prior list, not complete in the current" in lines[0]
    assert "current_d.xlsx: column D “Waiting on vendor” (row 7)" in shown
    assert "marked complete in the prior list are not in the current list: “Dropped”" in shown
    # each slot says what it read in column D — and, since ADR-0539, that D-as-status is the
    # OLDER layout (these sheets carry status words in D)
    assert "Loaded prior_d.xlsx · 5 item(s) · column D: 3 complete · older layout." in shown
    assert "Loaded current_d.xlsx · 5 item(s) · column D: 2 complete · older layout." in shown


def test_every_row_the_page_cites_is_the_row_excel_shows(client: TestClient) -> None:
    """Excel leaves the blank spacer out of the file; the drawer must still say row 6."""
    reopened = _row(_tables(_both_d(client))["rows"], "Beta", "Reopened")
    assert (reopened["Prior row"], reopened["Current row"]) == ("6", "6")


def test_a_three_column_list_says_it_has_no_column_d(client: TestClient) -> None:
    page = _both(client)
    assert (
        "Loaded March_baseline.xlsx · 16 item(s) · no status column · 1 row(s) skipped."
        in _shown(page)
    )
    assert "marked complete in" not in _shown(page)
    assert "done" not in [e["kind"] for e in _layout_block(page)["legend"]]


def test_the_single_list_page_draws_column_d_too(client: TestClient) -> None:
    """DELIBERATE re-baseline (operator ruling 2026-09-23: the check goes on BOTH pages). ADR-0526's
    first cut kept column D off /onepager, which drew nothing there; now it draws the same check,
    so its unread words are named there too."""
    r = client.post(
        "/onepager/upload",
        files={"file": ("d.xlsx", twin_xlsx(CURRENT_D, omit_blank=True), "application/x")},
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = client.get("/onepager").text
    lay = _layout_block(page)
    done = sorted(p["name"] for p in lay["items"] if p["done"])
    assert done == ["Build", "Design Review"]  # the 1/15 review and Build are Complete
    assert [e["kind"] for e in lay["legend"]].count("done") == 1
    assert "column D “Waiting on vendor” (row 7)" in _shown(page)
    pptx = client.get("/export/pptx/onepager")
    with zipfile.ZipFile(io.BytesIO(pptx.content)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    assert sorted(re.findall(r'name="Done: ([^"]*)"', slide)) == done
    assert slide.count('flipV="1"') == len(done) + 1  # one rising stroke per check + legend


def test_the_words_on_the_page_describe_the_new_rules(client: TestClient) -> None:
    empty = _shown(client.get("/onepager-compare").text)
    assert "an identical date in both lists" in empty and "drawn once" in empty
    assert "never paired by elimination" in empty
    # ADR-0539: the status has a column of its own, and the intake text names every column.
    # RE-DERIVED 2026-11-30 (ADR-0545; was "<b>E</b> complete" / "<b>D</b> the finish date"):
    # the template is six columns — the Unique ID in B moved start, finish and complete one
    # letter to the right — and the text still says what a list WITHOUT the column looks like.
    assert "<b>The status column.</b>" in empty and "Complete, Completed, Done, Finished" in empty
    assert "<b>B</b> the task's <b>Unique ID</b>" in empty
    assert "<b>F</b> complete" in empty and "<b>E</b> the <b>finish</b>" in empty
    assert "<b>C</b> start, <b>D</b> finish, <b>E</b> complete" in empty  # the five-column list
    _what, how, _why = COMPARE_EXPLAINER
    assert "a solid shape with no ghost is NEW" not in how  # ADR-0465's sentence, now false
    assert "an unchanged item is drawn once" in how and "check" in how
    shown = _shown(_both(client))
    assert f"<b>How to read it.</b> {html.escape(how)}" in shown  # as HTML, like the page


def test_the_powerpoint_check_is_a_disc_and_two_round_capped_strokes(
    client: TestClient,
) -> None:
    page = _both_d(client)
    lay = _layout_block(page)
    done = sorted(p["name"] for p in lay["items"] if p["done"])
    r = client.get("/export/pptx/onepager-compare")
    assert r.status_code == 200
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    ET.fromstring(slide)
    assert sorted(re.findall(r'name="Done: ([^"]*)"', slide)) == done
    assert slide.count('name="Done tick: ') == 2 * len(done) + 2  # + the legend's check
    # one rising stroke per check (the legend's included) — flipped VERTICALLY, never flipH,
    # drawn with round caps and a round join so the check has no notch at its vertex
    assert slide.count('flipV="1"') == len(done) + 1
    assert slide.count('flipH="1"') == 1  # the legend's pull-in only (this pair has no pull-in)
    tick = re.search(
        r'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="\d+" name="Done tick: .*?</p:cxnSp>', slide
    )
    assert tick and 'cap="rnd"' in tick.group(0) and "<a:round/>" in tick.group(0)
    assert "<a:tailEnd" not in tick.group(0)
    legend = re.search(
        r'<p:sp><p:nvSpPr><p:cNvPr id="\d+" name="Legend: complete"/>.*?</p:sp>', slide
    )
    assert legend and 'prst="ellipse"' in legend.group(0)
