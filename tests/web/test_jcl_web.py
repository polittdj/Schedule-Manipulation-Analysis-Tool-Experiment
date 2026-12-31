"""JCL panel + API (ADR-0269): the cost-loaded gate, honest 422, config persistence, the
payload's joint statement, the SSI finish-marginal coherence at the web layer, the SRA
Excel export gaining the JCL sheets only when the file is cost-loaded, and the full
import-path pipeline (a namespaced MSPDI file's costs open the gate and land exactly)."""

from __future__ import annotations

import datetime as dt
import io
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from schedule_forensics.model.relationship import Relationship, RelationshipType
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.model.task import Task
from schedule_forensics.web.app import SessionState, create_app

MON = dt.datetime(2025, 1, 6, 8, 0)
DAY = 480


def _sched(costed: bool) -> Schedule:
    budgets = {2: 1000.0, 3: 50.0} if costed else {}
    tasks = tuple(
        Task(
            unique_id=u,
            name=f"T{u}",
            duration_minutes=int(d * DAY),
            budgeted_cost=budgets.get(u, 0.0),
        )
        for u, d in ((1, 1), (2, 10), (3, 2), (4, 1))
    )
    rels = tuple(
        Relationship(predecessor_id=p, successor_id=s, type=RelationshipType.FS, lag_minutes=0)
        for p, s in ((1, 2), (1, 3), (2, 4), (3, 4))
    )
    return Schedule(name="J", project_start=MON, tasks=tasks, relationships=rels)


def _client(costed: bool) -> TestClient:
    st = SessionState()
    st.schedules["j1"] = _sched(costed)
    return TestClient(create_app(st))


# --- the panel gate -------------------------------------------------------------------


def test_panel_gated_without_cost_never_offers_a_run() -> None:
    page = _client(costed=False).get("/sra").text
    assert "Joint Cost-&amp;-Schedule Confidence (JCL / FICSM)" in page
    assert "Needs a cost-loaded schedule" in page
    assert "id=jclRun" not in page  # no run control behind the gate — never a number


def test_panel_live_with_cost_offers_controls_and_script() -> None:
    page = _client(costed=True).get("/sra").text
    assert "id=jclRun" in page and "id=jclIters" in page and "id=jclStatus" in page
    assert 'action="/sra/jcl-config"' in page
    assert "/static/sra_jcl.js" in page
    assert "Screening setup" in page  # defaults are honestly labeled
    assert "id=jclSummary" in page and "id=jclCharts" in page
    # the shared-inputs enumeration includes the branch registers (JCL-BR-01, ADR-0408) and
    # states the zero-budget fragnet honestly — the "same inputs" claim names ALL of them
    assert "conditional branches" in page and "carries no budget" in page


def test_sra_explainer_now_points_at_the_live_panel() -> None:
    page = _client(costed=False).get("/sra").text
    assert "out of scope until cost inputs exist" not in page  # the old framing is gone
    assert "Confidence panel below" in page
    # the pinned honesty language survives (test_sra_view relies on it too)
    assert "cost-loaded" in page and "Schedule</b> Confidence Level (SCL)" in page


# --- the API --------------------------------------------------------------------------


def test_api_jcl_422_when_not_cost_loaded_and_400_when_empty() -> None:
    r = _client(costed=False).get("/api/sra/jcl?iterations=100")
    assert r.status_code == 422
    assert "not cost-loaded" in r.json()["error"]
    empty = TestClient(create_app(SessionState()))
    assert empty.get("/api/sra/jcl").status_code == 400


def test_api_jcl_runs_point_mass_and_the_joint_statement_holds() -> None:
    c = _client(costed=True)
    d = c.get("/api/sra/jcl?iterations=100").json()
    assert d["iterations"] == 100
    assert d["deterministic"]["eac"] == 1050.0  # BAC 1000 + 50, unprogressed
    q = d["quadrants"]
    assert abs(q["both"] + q["date_only"] + q["cost_only"] + q["neither"] - 100.0) < 0.2
    lv = d["levels"]
    assert lv["jcl"] <= min(lv["scl"], lv["ccl"]) + 1e-9
    # no uncertainty inputs => a point mass at the deterministic targets => 100% everywhere
    assert lv["scl"] == lv["ccl"] == lv["jcl"] == 100.0
    assert len(d["points"]) == 100
    assert d["points"][0][1] == 1050.0
    assert d["cost_cdf"] and d["finish_percentiles"][1]["label"] == "P50"
    assert d["provenance"]["cost_uncertainty_on"] is False


def test_api_jcl_finish_marginal_matches_the_ssi_api_run() -> None:
    """The web layer feeds both models the same inputs: with a Risk Ranking Factor set, the
    JCL payload's finish percentiles equal the SSI payload's (the ADR-0269 coherence)."""
    c = _client(costed=True)
    c.post("/sra/factor", data={"uids": "2", "factor": "3"})
    ssi = c.get("/api/sra/ssi?iterations=150").json()
    jcl = c.get("/api/sra/jcl?iterations=150").json()
    assert [p["date"] for p in jcl["finish_percentiles"]] == [p["date"] for p in ssi["percentiles"]]
    assert jcl["deterministic"]["date"] == ssi["deterministic"]["date"]


def test_jcl_config_posts_persist_apply_and_reset() -> None:
    c = _client(costed=True)
    r = c.post(
        "/sra/jcl-config",
        data={
            "target_date": "2025-02-01",
            "target_cost": "1200",
            "td_share": "50",
            "cost_low": "90",
            "cost_ml": "100",
            "cost_high": "120",
            "confidence": "80",
        },
        follow_redirects=False,
    )
    assert r.status_code == 303
    page = c.get("/sra").text
    assert 'value="2025-02-01"' in page and 'value="1200"' in page
    d = c.get("/api/sra/jcl?iterations=100").json()
    assert d["targets"]["date"] == "2025-02-01" and d["targets"]["cost"] == 1200.0
    assert d["targets"]["confidence"] == 80.0
    assert d["provenance"]["td_share_pct"] == 50.0
    assert d["provenance"]["cost_uncertainty_on"] is True
    # an unparseable date leaves the stored target unchanged (never a fabricated date)
    c.post("/sra/jcl-config", data={"target_date": "not-a-date", "target_cost": "1200"})
    assert c.get("/api/sra/jcl?iterations=100").json()["targets"]["date"] == "2025-02-01"
    # reset restores every default (deterministic targets, τ=1, multipliers off, P70)
    c.post("/sra/jcl-config", data={"reset": "1"})
    d2 = c.get("/api/sra/jcl?iterations=100").json()
    assert d2["targets"]["cost"] == d2["deterministic"]["eac"]
    assert d2["targets"]["confidence"] == 70.0
    assert d2["provenance"]["td_share_pct"] == 100.0
    assert d2["provenance"]["cost_uncertainty_on"] is False


# --- the Excel export -----------------------------------------------------------------


def _export_blob(c: TestClient) -> bytes:
    r = c.get("/export/xlsx/sra")
    assert r.status_code == 200 and r.content
    z = zipfile.ZipFile(io.BytesIO(r.content))
    return b"".join(z.read(n) for n in z.namelist())


def test_export_gains_jcl_sheets_only_when_cost_loaded() -> None:
    blob = _export_blob(_client(costed=True))
    assert b"JCL - joint cost" in blob
    assert b"JCL frontier" in blob
    assert b"JCL joint sample" in blob
    bare = _export_blob(_client(costed=False))
    assert b"JCL - joint cost" not in bare  # a duration-only file exports no JCL figure


# --- the real import path (fixture → /upload → importer → gate → JCL) -----------------

MSPDI_COSTED = (
    Path(__file__).resolve().parents[1] / "fixtures" / "mspdi" / "commercial_construction.xml"
)


def test_jcl_runs_through_the_real_mspdi_import_path() -> None:
    """Full pipeline on the synthetic namespaced MSPDI fixture: /upload → the importer
    lands Cost / ActualCost / Baseline-0 Cost on the model → the cost-loaded gate opens →
    the JCL's deterministic EAC is the hand-summed figure. Per the fixture: UID 2 is
    complete with actual cost 52,000 (its 50,000 baseline is superseded by the actual);
    UID 4 is not started with an 800,000 baseline budget; every other task carries no
    cost. EAC = 52,000 + 800,000 = 852,000 — no other value is acceptable (Law 2)."""
    c = TestClient(create_app(SessionState()))
    r = c.post(
        "/upload",
        files={"files": ("commercial_construction.xml", MSPDI_COSTED.read_bytes(), "text/xml")},
    )
    assert r.status_code in (200, 303)
    page = c.get("/sra").text
    assert "id=jclRun" in page  # the gate opened from IMPORTED costs alone
    d = c.get("/api/sra/jcl?iterations=50").json()
    # 852,000 → 8,520 on 2026-09-07 (ADR-0473): the fixture's MSPDI <Cost> literals are HUNDREDTHS
    # of the currency unit, read as units since the importer's currency fix; the same EAC in dollars
    assert d["deterministic"]["eac"] == 8520.0
    assert (
        d["provenance"]["sunk"] == 520.0
    )  # the completed task's recorded actual (hundredths, ADR-0473)
    assert d["provenance"]["completed"] == 1  # UID 2 (the only completed non-summary)
    assert d["provenance"]["incomplete_costed"] == 1  # UID 4 carries the remaining budget
    # the date axis is realigned to the stored plan finish (ADR-0123 realignment through
    # the import path): the all-ML deterministic finish lands on the latest stored finish
    assert d["deterministic"]["date"] == "2025-03-15"
    # and the export carries the JCL sheets for this imported, cost-loaded file
    blob = _export_blob(c)
    assert b"JCL - joint cost" in blob


# --- the closed equivalence break: probabilistic branches (JCL-BR-01, ADR-0408) -------


def test_finish_marginal_still_matches_ssi_with_a_probabilistic_branch() -> None:
    """The ADR-0269 'one story' guarantee, probed in the branch configuration: the same
    web inputs drive both engines. Recorded as a strict-xfail defect under ADR-0401
    (measured 2026-08-14: SSI percentiles moved, JCL's did not); ADR-0408 carried the
    session's branch registers into ``compute_jcl`` and the marker flipped loudly."""
    c = _client(costed=True)
    c.post("/sra/factor", data={"uids": "2", "factor": "3"})
    c.post(
        "/sra/branch",
        data={
            "name": "Retest",
            "after_uid": "2",
            "before_uid": "4",
            "prob": "50",
            "low": "3",
            "ml": "5",
            "high": "8",
        },
    )
    ssi = c.get("/api/sra/ssi?iterations=150").json()
    jcl = c.get("/api/sra/jcl?iterations=150").json()
    assert [p["date"] for p in jcl["finish_percentiles"]] == [p["date"] for p in ssi["percentiles"]]


def test_finish_marginal_still_matches_ssi_with_a_conditional_branch() -> None:
    """JCL-BR-01's other face (ADR-0408): the conditional register reaches ``compute_jcl``
    through the same route plumbing, so contingency switching cannot fork the two engines'
    stories either."""
    c = _client(costed=True)
    c.post("/sra/factor", data={"uids": "2", "factor": "3"})
    c.post(
        "/sra/conditional",
        data={
            "name": "Fallback",
            "monitor_uid": "2",
            "metric": "duration",
            "trip_when": "at_or_above",
            "threshold": "10",
            "a_after": "2",
            "a_before": "4",
            "a_low": "0",
            "a_ml": "1",
            "a_high": "2",
            "b_after": "3",
            "b_before": "4",
            "b_low": "2",
            "b_ml": "5",
            "b_high": "9",
        },
    )
    ssi = c.get("/api/sra/ssi?iterations=150").json()
    jcl = c.get("/api/sra/jcl?iterations=150").json()
    assert [p["date"] for p in jcl["finish_percentiles"]] == [p["date"] for p in ssi["percentiles"]]


def test_export_jcl_sheets_carry_the_session_branches(monkeypatch: pytest.MonkeyPatch) -> None:
    """The export's SSI run passes the session's branches/conditionals (routes_sra.py's export
    route) — the JCL sheets appended to the SAME workbook must be fed the SAME register
    (JCL-BR-01's export face: one file, one story). Pinned at the call site with a spy
    that records the kwargs and calls the real engine through."""
    from schedule_forensics.web import routes_sra

    c = _client(costed=True)
    c.post("/sra/factor", data={"uids": "2", "factor": "3"})
    c.post(
        "/sra/branch",
        data={
            "name": "Retest",
            "after_uid": "2",
            "before_uid": "4",
            "prob": "50",
            "low": "3",
            "ml": "5",
            "high": "8",
        },
    )
    seen: dict[str, object] = {}
    real = routes_sra.compute_jcl

    def spy(sch: Schedule, **kw: object) -> object:
        seen.update(kw)
        return real(sch, **kw)

    monkeypatch.setattr(routes_sra, "compute_jcl", spy)
    blob = _export_blob(c)
    assert b"JCL - joint cost" in blob  # the sheets rendered from the spied-through run
    branches = seen.get("branches")
    assert branches, "the export's compute_jcl call carries no branches — two-story workbook"
    assert [b.name for b in branches] == ["Retest"]  # type: ignore[union-attr]
    assert "conditionals" in seen
