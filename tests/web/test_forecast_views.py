"""Forecast page + report panel tests — the M15 deck-informed surfaces (ADR-0030)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.web.app import SessionState, create_app

GOLDEN = Path(__file__).resolve().parents[1] / "fixtures" / "golden"


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(SessionState()))


def _upload(client: TestClient, name: str) -> None:
    data = (GOLDEN / "project2_5" / f"{name}.mspdi.xml").read_bytes()
    resp = client.post("/upload", files={"files": (f"{name}.mspdi.xml", data, "text/xml")})
    assert resp.status_code == 200


def test_forecast_page_needs_a_schedule(client: TestClient) -> None:
    page = client.get("/forecast")
    assert page.status_code == 200
    assert "Load at least one analyzable schedule" in page.text
    assert client.get("/api/forecast").status_code == 400


def test_forecast_page_shows_three_methods_and_inputs(client: TestClient) -> None:
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert "Finish forecast" in page
    for method in (
        "Schedule logic (CPM)",
        "As-scheduled (stored dates)",
        "Completion-rate extrapolation",
        "Earned-schedule",
    ):
        assert method in page
    assert "01/26/2028" in page  # CPM — the stored finish since ADR-0474 (MM/DD/YYYY)
    assert "01/26/2028" in page  # as-scheduled (source-tool stored finish, MM/DD/YYYY)
    assert "06/10/2028" in page  # rate
    assert "02/01/2029" in page  # earned schedule (exact-ratio IEAC)
    assert "SPI(t)" in page and "0.47" in page
    assert "Finish-controlling:" in page  # the §6 citation anchor
    assert "Forecast drift" not in page  # a single version has no drift table


def test_forecast_page_carries_carnac_cards(client: TestClient) -> None:
    # PBIX page 13 (ADR-0042): the Carnac KPI card row on the forecast page
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert "Forecast cards" in page and "Carnac" in page
    for label in (
        "Earliest start",
        "Latest finish (CPM)",
        "Project duration (wd)",
        "Forecasted end (rate)",
        "Estimated end (ES, to-go)",
        "Avg tasks / month",
        "Remaining duration (wd)",
        "Earned schedule (wd)",
        "Tasks to complete",
    ):
        assert label in page, label
    # card values cross-check the methods (golden P5)
    assert "03/02/2026" in page  # earliest start (MM/DD/YYYY)
    assert "498" in page  # project duration (working days; the stored finish, ADR-0474)
    assert ">99<" in page  # to-go count card value


def test_forecast_page_explains_methodology_and_shows_spread_ruler(client: TestClient) -> None:
    # M18 item 8 — the plain-English explainer + the static single-version spread ruler
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert "How the forecasts are computed" in page
    assert "The throughput answer" in page and "The performance answer" in page
    assert "rate = completed" in page  # the rate method explained in words
    assert "IEAC(t) = AT" in page  # the earned-schedule formula
    assert "id=forecastRuler" in page and "Forecast spread" in page  # the inline-SVG ruler
    # the explainer/ruler ship even with a single version; the animated drift does NOT
    assert "Forecast drift" not in page and "id=driftChart" not in page


def test_forecast_export_includes_carnac_summary(client: TestClient) -> None:
    _upload(client, "Project5")
    for fmt in ("xlsx", "docx"):
        resp = client.get(f"/export/{fmt}/forecast")
        assert resp.status_code == 200 and len(resp.content) > 0


def test_forecast_drift_table_across_versions_and_api(client: TestClient) -> None:
    _upload(client, "Project5")  # newer data date, loaded first — ordering must hold
    _upload(client, "Project2")
    page = client.get("/forecast").text
    assert "Forecast drift across versions" in page
    data = client.get("/api/forecast").json()
    labels = [v["label"] for v in data["versions"]]
    assert labels == ["Project2.mspdi.xml", "Project5.mspdi.xml"]  # by data date
    first, last = data["versions"][0], data["versions"][-1]
    assert first["forecasts"]["cpm"] == "2027-09-14"  # the stored finish (ADR-0474)
    assert first["forecasts"]["earned_schedule"] == "2029-03-08"
    assert last["forecasts"]["rate"] == "2028-06-10"
    assert last["spi_t"] == 0.47 and last["remaining"] == 99


def test_forecast_drift_animation_controls_and_locked_axis(client: TestClient) -> None:
    # item 5: the Bow-Wave-style forecast-drift stepper on a LOCKED date axis
    _upload(client, "Project5")
    _upload(client, "Project2")
    page = client.get("/forecast").text
    for control in ("id=prevDrift", "id=nextDrift", "id=driftPlay", "id=driftChart"):
        assert control in page
    assert "/static/drift.js" in page
    assert "locked date axis" in page  # the operator-facing explanation
    data = client.get("/api/forecast").json()
    axis = data["axis"]
    # the axis spans every version's forecasts + data dates + baseline finishes
    all_iso = []
    for v in data["versions"]:
        all_iso += [d for d in v["forecasts"].values() if d]
        if v["as_of"]:
            all_iso.append(v["as_of"])
        if v["planned_finish"]:
            all_iso.append(v["planned_finish"])
    assert axis["min"] == min(all_iso) and axis["max"] == max(all_iso)
    # the method lanes the animation plots, in a stable order
    assert [m["id"] for m in data["methods"]] == [
        "cpm",
        "as_scheduled",
        "rate",
        "earned_schedule",
    ]


def test_single_version_has_no_drift_animation(client: TestClient) -> None:
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert "id=driftChart" not in page and "/static/drift.js" not in page
    # the axis is still well-formed (single version) — drift.js no-ops on <2 versions
    axis = client.get("/api/forecast").json()["axis"]
    assert axis["min"] and axis["max"]


def test_report_page_shows_float_bands_and_completion_panels(client: TestClient) -> None:
    _upload(client, "Project5")
    page = client.get("/analysis/Project5").text
    assert "Float analysis &mdash; low-float bands" in page or "low-float bands" in page
    assert "4 <span class=muted>(4%)</span>" in page  # total float 0 days
    assert "Completion performance" in page
    assert "18 of 27 (66.7%)" in page  # completed behind baseline
    data = client.get("/api/analysis/Project5").json()
    assert data["float_bands"]["float_total_0"]["count"] == 4
    # RE-PINNED 69 -> 72 on 2026-09-22 (R-74, ADR-0522); ADR-0474 had moved it 73 -> 69. Both
    # earlier figures were the DEFECT: a leveled successor's delay went into its early start
    # without coming out of the free-float measurement, so a predecessor was credited with slack
    # that belongs to the delay. MS Project's own stored FreeSlack is under 10 days on exactly 72
    # of these 99 incomplete activities. The engine-side twin of this pin lives in
    # tests/engine/metrics/test_float_bands.py::test_golden_pins -- THIS one was missed by a
    # consumer sweep that grepped "free_float", because it keys on the band ID instead.
    assert data["float_bands"]["float_free_lt10"]["count"] == 72
    assert data["completion"]["avg_days_late"]["value"] == 39.2
    assert data["completion"]["mei"]["population"] == 0  # NA on the goldens — honest


def test_field_group_metrics_panel_dropdown_table_and_export(client: TestClient) -> None:
    """Operator 2026-07-09 (ADR-0179): the Forecast page groups every version's activities by
    ANY standard or custom field (plus an NA group for unassigned tasks) and scores each group
    with the same engine metrics as the schedule-wide figures — BEI / HMI / CEI / both SPI(t)s
    — never imputing a finish index for a no-completions group (the start-basis SEI is the
    documented leading substitute)."""
    _upload(client, "Project2")
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert "Execution metrics by field group" in page
    assert "name=group_field" in page
    assert ">Resource</option>" in page  # standard fields offered in the dropdown
    grouped = client.get("/forecast?group_field=Resource").text
    for col in ("BEI", "HMI", "CEI (F)", "CEI (S)", "SPI(t) ES", "SPI(t) Acumen", "SEI (start)"):
        assert col in grouped, col
    assert "best-practice analysis" in grouped  # the no-completed-work explainer
    assert "never fabricated" in grouped or "N/A" in grouped
    # Excel export works for a valid field and 404s an unknown one
    assert client.get("/export/xlsx/field-forecast?field=Resource").status_code == 200
    assert client.get("/export/xlsx/field-forecast?field=Nope").status_code == 404
    # an unknown group_field falls back to the picker (no 500)
    assert client.get("/forecast?group_field=Nope").status_code == 200


def test_forecast_chapter_09_page_shell(client: TestClient) -> None:
    """ADR-0207 — chapter 09 "Where it lands": the data-driven takeaway h1, the forecast KPI
    strip, and the Progress-to-finish / Method-agreement bars, from the finish-forecast set the
    page already computes. The method-comparison scaffold survives beneath."""
    _upload(client, "Project5")
    page = client.get("/forecast").text
    assert 'class="page-takeaway"' in page
    assert "forecasting methods place the finish" in page or "No forecasting method" in page
    assert 'class="ws-kpi"' in page and "Methods with a date" in page and "CPM finish" in page
    assert "Progress to the finish" in page and "Method agreement" in page
    assert 'class="stack-bar"' in page
    assert "CHAPTER 09 · WHERE IT LANDS" in page
    assert "Chapter 10" in page


def test_every_forecast_method_is_complete_on_every_surface(client: TestClient) -> None:
    """ADR-0310 (audit H6): a forecast method must be complete EVERYWHERE it appears.

    ``as_scheduled`` was absent from the lane-colour map in ``web/app.py`` AND from the duplicate
    map in ``static/drift.js``, absent from the methodology cards, and its ``basis`` never reached
    ``/api/forecast`` — four independent omissions all pointing at the one method that reports the
    SOURCE TOOL's own progress-aware date. Each was individually invisible because every lookup
    had a silent fallback. This pins all four, and pins the two colour maps to each other so the
    pair cannot drift again (the enumeration lives in two languages; nothing else agrees them).
    """
    import json
    import re

    from schedule_forensics.web.forecast import _FORECAST_METHOD_COLORS

    _upload(client, "Project5")
    payload = client.get("/api/forecast").json()
    methods = payload["methods"]
    assert methods, "no forecast methods in the payload"

    # 1. every method carries its BASIS, not just id+name
    for m in methods:
        assert m.get("basis"), f"{m['id']} ships no basis to its consumers"

    # 2. every method has an explicit lane colour — no silent var(--ink) fallback
    ids = {m["id"] for m in methods}
    assert ids <= set(_FORECAST_METHOD_COLORS), (
        f"methods with no lane colour: {sorted(ids - set(_FORECAST_METHOD_COLORS))}"
    )

    # 3. the duplicate map in drift.js agrees with the Python one, key for key and value for value
    drift = (
        Path(__file__).resolve().parents[2]
        / "src"
        / "schedule_forensics"
        / "web"
        / "static"
        / "drift.js"
    ).read_text(encoding="utf-8")
    body = re.search(r"var COLORS = \{(.*?)\};", drift, re.S)
    assert body is not None, "could not find the COLORS map in drift.js"
    js_map = dict(re.findall(r'(\w+):\s*"([^"]+)"', body.group(1)))
    assert js_map == _FORECAST_METHOD_COLORS, (
        f"drift.js and app.py lane colours disagree: {js_map} vs {_FORECAST_METHOD_COLORS}"
    )
    assert json.dumps(js_map)  # the parsed map is plain data, not a regex artefact

    # 4. every method has a methodology card on the page, named exactly as the payload names it
    page = client.get("/forecast").text
    for m in methods:
        assert f"<h3>{m['name']}</h3>" in page, f"{m['name']} has no methodology card"
