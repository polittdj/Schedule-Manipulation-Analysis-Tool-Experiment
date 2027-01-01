"""The /onepager page through the app: intake, the decisions it shows, the exports (ADR-0446).

Since ADR-0612 the page is Marco's: the same claims, read off his page. The slide's layout is in
his ``lsState`` block, the sentences are looked for in what is SHOWN (scripts taken out), because
that block repeats most of them."""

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
from web.marco_kit import marco_of
from web.onepager_twin import TWIN_ROWS, twin_xlsx

TODAY = dt.date(2026, 9, 1)


@pytest.fixture
def state() -> SessionState:
    st = SessionState()
    marco_of(st).onepager_today = TODAY
    return st


@pytest.fixture
def client(state: SessionState) -> TestClient:
    return TestClient(create_app(state))


def _upload(client: TestClient, data: bytes, name: str = "Politte_PowerPoint_FINAL.xlsx") -> str:
    r = client.post(
        "/onepager/upload",
        files={"file": (name, data, "application/octet-stream")},
        follow_redirects=False,
    )
    assert r.status_code == 303 and r.headers["location"] == "/onepager"
    return client.get("/onepager").text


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


def _drawer(page: str) -> str:
    """The DATA table: closed until asked for."""
    m = re.search(r"<div class=ls-data id=lsData hidden>(.*?)</table>", page, re.S)
    assert m, "no DATA table"
    return m.group(1)


def test_the_empty_page_explains_the_three_columns_and_offers_the_template(
    client: TestClient,
) -> None:
    page = client.get("/onepager").text
    shown = _shown(page)
    assert "No list loaded" in shown and "id=lsDrop" in shown
    assert 'accept=".xlsx,.mpp,.xml"' in shown  # a schedule may be dropped too (ADR-0612)
    assert 'action="/onepager/upload"' in shown
    for column in (
        "<b>A</b> the swimlane name",
        "the task's <b>Unique ID</b>",
        "<b>F</b> complete",
    ):
        assert column in shown, column
    assert 'href="/export/xlsx/onepager-template"' in shown
    assert "/static/lodestar_slide.js" in page and "/static/lodestar_studio.js" in page
    assert _no_slide(page)  # nothing to paint yet
    t = client.get("/export/xlsx/onepager-template")
    assert t.status_code == 200 and t.headers["content-type"].endswith("spreadsheetml.sheet")
    rows = next(iter(read_xlsx(t.content).values()))
    # RE-DERIVED 2026-11-30 (ADR-0545; was the five-column ADR-0539 header): the template ships
    # the Unique-ID layout — B Unique ID · C task · D start · E finish · F complete
    assert any(
        r[:6] == ["Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete"]
        for r in rows
        if len(r) >= 6
    )
    # ...and every sample row carries an id in B (a whole number, as MS Project's Unique ID is)
    body = [r for r in rows if len(r) >= 6 and r[0] and r[1] != "Unique ID"]
    assert [r[1] for r in body] == ["101", "102", "103", "104", "105", "106"]


def test_upload_draws_the_slide_and_names_every_decision(client: TestClient) -> None:
    page = _upload(client, twin_xlsx(TWIN_ROWS))
    # a skipped row is reported as a failure, never a success
    assert _banner(page) == (
        "alert",
        "Loaded 16 item(s) from Politte_PowerPoint_FINAL.xlsx; 1 row(s) skipped.",
    )
    shown = _shown(page)
    assert "7 swimlanes, 6 milestones and 10 activities on one slide" in shown
    assert "row 23" in shown and "10/122/2026" in shown and "Blue Origin On-Dock" in shown
    assert "merged into" in shown and "GRC-(MCaRR-2)" in shown  # the spacing-variant swimlane
    assert "placed under" in shown  # the row that inherited its swimlane
    lay = _layout_block(page)
    assert lay["title"] == "Politte PowerPoint FINAL" and len(lay["items"]) == 16
    assert lay["today_iso"] == "2026-09-01" and lay["today_x"] is not None
    assert len(lay["lanes"]) == 7 and lay["items"][0]["label"].endswith(")")
    # the panel contract: export wired, DATA drawer with the parsed rows, provenance line
    assert 'href="/export/xlsx/onepager"' in shown and "data-ls-data" in shown
    assert _drawer(page).count("<tr><td>") == 16
    assert "SOURCE: Politte_PowerPoint_FINAL.xlsx · DATA DATE 2026-09-01" in shown
    assert 'href="/export/pptx/onepager"' in shown


def test_the_list_of_skipped_rows_is_an_alert(client: TestClient) -> None:
    """The banner is shown once; the list under the slide stays. It was an alert on the page before
    Marco's (``_notice_list("Rows skipped", ..., "warn", "alert")``), so a screen reader heard
    which rows are missing, not only how many."""
    page = _upload(client, twin_xlsx(TWIN_ROWS))
    m = re.search(r'<div class="[^"]*" role=(\w+) data-notice="skipped">(.*?)</ul>', page, re.S)
    assert m and "10/122/2026" in m.group(2)
    assert m.group(1) == "alert"


def test_operator_text_never_becomes_markup(client: TestClient) -> None:
    hostile = (
        ("Swimlane Name", "Task", "Date"),
        ("<b>Lane</b> & co", "<script>alert(1)</script>", "1/1/2027 - 2/1/2027"),
        ("<b>Lane</b> & co", "<img src=x onerror=alert(2)>", "3/1/2027"),
    )
    page = _upload(client, twin_xlsx(hostile), "x<y>&z.xlsx")
    # no TAG can form: the raw "<" never reaches the HTML (entities) or the JSON (\u003c);
    # the attribute text itself survives inside the escaped JSON, inert
    assert "<script>alert(1)" not in page and "<img src=x" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in _shown(page)
    lay = _layout_block(page)
    assert lay["items"][0]["name"] == "<script>alert(1)</script>"  # the data is intact…
    assert "\\u003c" in _state_block(page)  # …and inert
    pptx = client.get("/export/pptx/onepager")
    assert pptx.status_code == 200
    with zipfile.ZipFile(io.BytesIO(pptx.content)) as zf:
        ET.fromstring(zf.read("ppt/slides/slide1.xml"))  # well-formed under the hostile names


def test_the_powerpoint_export_is_the_same_slide(client: TestClient, state: SessionState) -> None:
    assert (
        client.get("/export/pptx/onepager").status_code == 422
    )  # nothing loaded: refused, not empty
    page = _upload(client, twin_xlsx(TWIN_ROWS))
    lay = _layout_block(page)
    r = client.get("/export/pptx/onepager")
    assert r.status_code == 200
    assert (
        r.headers["content-type"]
        == "application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )
    # ADR-0539: an ASCII-safe filename PLUS the real title as RFC 5987 filename* (a non-Latin-1
    # title used to 500 this export)
    assert r.headers["content-disposition"] == (
        'attachment; filename="Politte_PowerPoint_FINAL.pptx"; '
        "filename*=UTF-8''Politte%20PowerPoint%20FINAL.pptx"
    )
    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
        slide = zf.read("ppt/slides/slide1.xml").decode()
    assert slide.count('name="Milestone: ') == sum(i["milestone"] for i in lay["items"])
    assert slide.count('name="Activity: ') == sum(not i["milestone"] for i in lay["items"])
    assert "Controlled Unclassified Information • CUI" in slide  # the page's own marking
    # ADR-0541: the frozen date is the DATA DATE; "generated" is the computer's date
    assert re.search(
        r"Source: Politte_PowerPoint_FINAL\.xlsx · 16 items · generated \d{4}-\d{2}-\d{2} by", slide
    )


def test_the_excel_export_is_the_parsed_list(client: TestClient) -> None:
    for fmt in ("xlsx", "pdf"):  # nothing loaded: refused, not empty
        assert client.get(f"/export/{fmt}/onepager").status_code == 422, fmt
    _upload(client, twin_xlsx(TWIN_ROWS))
    r = client.get("/export/xlsx/onepager")
    assert (
        r.status_code == 200
        and 'filename="one-pager-list.xlsx"' in r.headers["content-disposition"]
    )
    sheets = read_xlsx(r.content)
    assert any("items" in name.lower() for name in sheets)
    assert any("10/122/2026" in c for rows in sheets.values() for row in rows for c in row)
    assert client.get("/export/docx/onepager").status_code == 200
    pdf = client.get("/export/pdf/onepager")  # served since ADR-0612 (404 before)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")


def test_title_and_clear(client: TestClient) -> None:
    _upload(client, twin_xlsx(TWIN_ROWS))
    r = client.post(
        "/onepager/title",
        data={"title": "  Artemis Integrated Master One-Pager  "},
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = client.get("/onepager").text
    assert _layout_block(page)["title"] == "Artemis Integrated Master One-Pager"
    box = re.search(r'<input[^>]*name="title"[^>]*>', _shown(page))
    assert box and 'value="Artemis Integrated Master One-Pager"' in box.group(0)
    pptx = client.get("/export/pptx/onepager")
    assert (
        'filename="Artemis_Integrated_Master_One-Pager.pptx"' in pptx.headers["content-disposition"]
    )
    assert client.post("/onepager/clear", follow_redirects=False).status_code == 303
    page = client.get("/onepager").text
    assert _banner(page) == ("status", "List cleared.")
    assert "No list loaded" in _shown(page) and _no_slide(page)


def test_a_bad_file_and_a_list_with_no_usable_rows_are_refused_by_name(client: TestClient) -> None:
    page = _upload(client, b"not a workbook", "notes.xlsx")
    role, said = _banner(page)
    assert role == "alert" and "notes.xlsx was not loaded" in said and "none of them" in said
    assert "No list loaded" in _shown(page) and _no_slide(page)
    page = _upload(client, b"PK\x03\x04 torn", "torn.xlsx")  # begins as a workbook does
    role, said = _banner(page)
    assert role == "alert" and "Could not read that file" in said
    assert "No list loaded" in _shown(page) and _no_slide(page)
    only_bad = (
        ("Swimlane Name", "Task", "Date"),
        ("Lane", "Thing", "TBD"),
        ("Lane", "Other", "soon"),
    )
    page = _upload(client, twin_xlsx(only_bad), "bad.xlsx")
    role, said = _banner(page)
    assert role == "alert" and "No usable rows in bad.xlsx" in said
    assert "row 2 " in _shown(page) and "row 3 " in _shown(page) and _no_slide(page)


def test_the_nav_carries_the_page_on_the_library_rail(client: TestClient) -> None:
    home = client.get("/").text
    assert 'href="/onepager"' in home and "One-Pager Timeline" in home
    for lang in ("es", "fr", "de", "pt"):
        assert "One-Pager Timeline" in catalog_for(lang)


def test_the_page_kicker_resolves_and_the_upload_cap_is_enforced(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from schedule_forensics.web import lodestar_desk

    assert "<div class=aismat-panel__eyebrow>ONE-PAGER TIMELINE</div>" in _upload(
        client, twin_xlsx(TWIN_ROWS)
    )
    client.post("/onepager/clear")
    monkeypatch.setattr(lodestar_desk, "MAX_UPLOAD_BYTES", 64)
    page = _upload(client, twin_xlsx(TWIN_ROWS))
    role, said = _banner(page)
    assert role == "alert" and "exceeds the 0 MB cap" in said and _no_slide(page)


def test_every_row_the_page_cites_is_the_row_excel_shows(client: TestClient) -> None:
    """ADR-0524: Excel leaves an unformatted blank row OUT of the file, so a list with spacer rows
    reaches the upload with gaps in its row numbers. The page must still send the operator to the
    row Excel shows — the typo on row 23, the inherited swimlane on row 25 — not to the 16th and
    18th row that happen to be present (the default twin writes every spacer and cannot see it)."""
    page = _upload(client, twin_xlsx(TWIN_ROWS, omit_blank=True))
    shown = _shown(page)
    assert "row 23 (GRC-MET Testing · Blue Origin On-Dock)" in shown
    assert "row 25: no swimlane name" in shown
    assert "row 16 " not in shown and "row 18:" not in shown
    boots = next(tr for tr in _drawer(page).split("<tr>") if "<td>Boots 1</td>" in tr)
    # the sheet row, then the file it came from (Marco's DATA table names the file too)
    assert re.findall(r"<td[^>]*>([^<]*)</td>", boots)[-2:] == [
        "3",
        "Politte_PowerPoint_FINAL.xlsx",
    ], boots
