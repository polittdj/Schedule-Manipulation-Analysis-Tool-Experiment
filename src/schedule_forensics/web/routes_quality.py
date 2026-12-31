"""How sound a schedule is: ribbon, workbench, scorecards, drill-downs, performance.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_quality` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import datetime as dt
from typing import Any, cast

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse, Response

from schedule_forensics.engine.cpm import CPMError, CPMResult, datetime_to_offset
from schedule_forensics.engine.grouping import available_fields, field_value
from schedule_forensics.engine.metric_catalog import (
    catalog_entries,
    catalog_families,
    evaluate_catalog,
)
from schedule_forensics.engine.metrics import (
    RibbonMetrics,
    compute_ribbon,
    compute_schedule_quality,
    ribbon_offender_map,
)
from schedule_forensics.engine.metrics._common import MetricResult, non_summary
from schedule_forensics.engine.scorecards import compute_scorecards, reserve_recommendation
from schedule_forensics.engine.sra import SRAConfig, compute_sra, stored_finish_correction
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.tables import Cell, Table, TableSet
from schedule_forensics.web.chrome import _page
from schedule_forensics.web.components import _export_bar, _prov_chip, _sources_line
from schedule_forensics.web.performance import (
    _how_we_execute_header,
    _performance_body,
    _performance_data,
)
from schedule_forensics.web.ribbon import _can_we_trust_header, _ribbon_body
from schedule_forensics.web.routekit import RouteKit, _parse_uid_list
from schedule_forensics.web.scorecards import (
    _parse_committed_date,
    _scorecard_export_table,
    _scorecards_body,
)
from schedule_forensics.web.state import _Analysis
from schedule_forensics.web.workbench import _workbench_body


def _drill_uid_set(sch: Schedule, analysis: _Analysis, uids: str, segment: str) -> tuple[int, ...]:
    """The UID set behind a drill request — an explicit ``uids`` list, or a named ``segment``
    resolved server-side (ADR-0288).

    The cross-file-comparison charts (status split / activity makeup / completion performance)
    partition the WHOLE schedule, so shipping their UID arrays in ``/api/trend`` cost ~21.8 KiB per
    version (46% of the payload) for data only ever read on a click. The client now marks those bars
    with a segment NAME and this resolver rebuilds the set on demand, using the SAME predicates the
    payload used — so the drill result is byte-identical, it is just no longer pre-shipped.

    An explicit ``uids`` list always wins (every other drill trigger still passes one); an unknown
    segment resolves to the empty set, which the drill renders as "no activities".
    """
    if uids:
        return tuple(_parse_uid_list(uids))
    if not segment:
        return ()
    ns = non_summary(sch)
    if segment == "complete":
        return tuple(t.unique_id for t in ns if t.percent_complete >= 100.0)
    if segment == "in_progress":
        return tuple(t.unique_id for t in ns if 0.0 < t.percent_complete < 100.0)
    if segment == "planned":
        return tuple(t.unique_id for t in ns if t.percent_complete <= 0.0)
    if segment == "milestones":
        return tuple(t.unique_id for t in ns if t.is_milestone)
    if segment == "normal":
        return tuple(t.unique_id for t in ns if not t.is_milestone)
    if segment == "summaries":
        return tuple(t.unique_id for t in sch.tasks if t.is_summary and t.unique_id != 0)
    # completion performance — the engine already computed these offender sets for this version
    cp_key = {
        "ahead": "completed_ahead",
        "on_schedule": "completed_on_schedule",
        "behind": "completed_behind",
    }.get(segment)
    if cp_key is not None:
        return tuple(analysis.completion[cp_key].offender_uids)
    return ()


def register_quality(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _skipped_notice = kit.skipped_notice
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    @app.get("/ribbon", response_class=HTMLResponse)
    def ribbon_view() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Schedule Quality Ribbon",
                "<div class=panel>Load one or more schedules to see the "
                "schedule-quality ribbon.</div>",
            )
        rows: list[tuple[str, object, dict[str, MetricResult]]] = []
        skipped: list[str] = []
        drill: dict[str, dict[str, tuple[int, ...]]] = {}
        for key, sch in st.ordered_versions():
            try:
                analysis = st.analysis_for(key, sch)
            except CPMError:
                skipped.append(key)
                continue
            # RIBBON-MIXED-POPULATION: score the population the CPM was actually solved on.
            # ``ordered_versions()`` is documented UNSCOPED, so pairing its schedule with
            # ``analysis.cpm`` scored the raw file against a CPM from a different task set —
            # the ribbon's figures did not move AT ALL under a reduce filter. Identical to
            # ``sch`` whenever nothing narrows (``scope()`` is then the identity).
            pop = analysis.scoped
            rows.append(
                (
                    key,
                    compute_ribbon(pop, analysis.cpm, analysis.audit),
                    compute_schedule_quality(pop, analysis.cpm),
                )
            )
            drill[key] = ribbon_offender_map(pop, analysis.cpm, analysis.audit)
        note = _skipped_notice(skipped) if skipped else ""
        header = ""
        prov = ""
        if rows:  # the latest schedulable version anchors "Can we trust the plan?" (ADR-0198)
            lkey, lribbon, _lq = rows[-1]
            # the matrix panel's provenance chip quotes the SAME latest version the header
            # anchors on (Mission Ops rank 8) — presentation only, the _prov_chip vocabulary
            prov = _prov_chip(st.schedules[lkey])
            if isinstance(lribbon, RibbonMetrics):
                latest = st.analysis_for(lkey, st.schedules[lkey])
                header = _can_we_trust_header(latest.scoped, latest, lribbon)
        return _page(
            st,
            "Schedule Quality Ribbon",
            header + _export_bar("ribbon") + _ribbon_body(rows, note, drill, prov=prov),
        )

    @app.get("/performance", response_class=HTMLResponse)
    def performance_view(file: str = Query("")) -> HTMLResponse:
        """Performance Analysis Summary (operator 2026-07-10): the seven graph families of the
        operator's PerformanceAnalysisSummary reference workbook, recreated live from the
        loaded schedules — G1 work-to-go census, G2 bow-wave starts/finishes, G3 execution
        index curves, G4 workoff burden, G5 duration ratio, and the G6/G7 portfolio quads
        (one dot per loaded version)."""
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if not schedules:
            return _page(
                st,
                "Performance Summary",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least one analyzable schedule — the Performance "
                "Analysis Summary graphs are computed from the loaded versions.</div>",
            )
        return _page(
            st,
            "Performance Summary",
            _how_we_execute_header(schedules[-1])
            + _skipped_notice(skipped)
            + _sources_line(st.ordered())
            + _performance_body(st, schedules, cpms, file),
        )

    @app.get("/export/{fmt}/performance")
    def export_performance(fmt: str, file: str = Query("")) -> Response:
        """Every Performance-Summary dataset (census / flow / burden / DRM / quads) as a file."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        data = _performance_data(session(), schedules, cpms, file)
        census = cast(list[dict[str, Any]], data["census"])
        flow = cast(list[dict[str, Any]], data["flow"])
        burden = cast(list[dict[str, Any]], data["burden"])
        drm = cast(dict[str, Any], data["drm"])
        quads = cast(list[dict[str, Any]], data["quads"])

        def _tbl(name: str, rows: list[dict[str, Any]]) -> Table:
            headers = tuple(rows[0].keys()) if rows else ("empty",)
            return Table(
                name,
                headers,
                tuple(tuple("" if r[h] is None else r[h] for h in headers) for r in rows),
            )

        tableset = TableSet(
            f"Performance Analysis Summary — {data['version']}",
            (
                _tbl("G1 Work-to-Go census", census),
                _tbl("G2-G3 Activity flow + indices", flow),
                _tbl("G4 Workoff burden", burden),
                _tbl("G5 Duration ratio", cast(list[dict[str, Any]], drm["points"])),
                _tbl("G6-G7 Portfolio quads", quads),
            ),
        )
        return _export_response(fmt, tableset, "performance-summary")

    @app.get("/export/{fmt}/ribbon")
    def export_ribbon(fmt: str) -> Response:
        """The full Schedule Quality Ribbon (all measures, one row per loaded file) as a
        spreadsheet/document — the operator's per-page Excel export (2026-07-08)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        headers = (
            "Schedule",
            "Missing Logic",
            "Logic Density™",
            "Critical",
            "Hard Constraints",
            "Negative Float",
            "Number of Lags",
            "Number of Leads",
            "Merge Hotspot",
            "Insufficient Detail™",
            "Avg Float (d)",
            "Max Float (d)",
            # the reference library's same-named Metric History variants (R-50, ADR-0499) — the
            # /ribbon page shows them in their own panel; the workbook carries them as the last
            # columns of the same row, each header naming the filter that makes it its own metric
            "Insufficient Detail™ (incomplete, no milestones)",
            "Merge Hotspot (Predecessors >2, planned only)",
            "Total # Predecessor Lags (planned only)",
        )
        body = []
        for key, sch in st.ordered_versions():
            try:
                analysis = st.analysis_for(key, sch)
            except CPMError:
                continue
            r = compute_ribbon(analysis.scoped, analysis.cpm, analysis.audit)
            # Empty incomplete-activity population → avg/max float are a placeholder 0.0; export the
            # "—" sentinel, not a fabricated mean/max, to match the grid and the Workbench (NEW-1).
            na_floats = r.incomplete_float_count == 0
            body.append(
                (
                    key,
                    r.missing_logic,
                    r.logic_density,
                    r.critical,
                    r.hard_constraints,
                    r.negative_float,
                    r.number_of_lags,
                    r.number_of_leads,
                    r.merge_hotspot,
                    r.insufficient_detail,
                    "—" if na_floats else r.avg_float_days,
                    "—" if na_floats else r.max_float_days,
                    r.insufficient_detail_history,
                    r.merge_hotspot_predecessors_gt2,
                    r.total_predecessor_lags,
                )
            )
        if not body:
            return JSONResponse({"error": "no analyzable schedules loaded"}, status_code=422)
        tableset = TableSet(
            "Schedule Quality Ribbon", (Table("Quality Ribbon", headers, tuple(body)),)
        )
        return _export_response(fmt, tableset, "quality-ribbon")

    @app.get("/export/{fmt}/ribbon-drill/{name}")
    def export_ribbon_drill(
        fmt: str, name: str, metric: str = Query(...), cols: str = Query("")
    ) -> Response:
        """The activities behind one Quality-Ribbon cell (file x metric), with any extra columns
        the operator toggled on in the drill panel — the ribbon click-through's Excel export
        (operator 2026-07-08)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        try:
            analysis = st.analysis_for(name, sch)
        except CPMError:  # an unsolvable file has no ribbon drill — 422, never 500
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        offenders = ribbon_offender_map(analysis.scoped, analysis.cpm, analysis.audit)
        if metric not in offenders:
            return JSONResponse({"error": "unknown metric"}, status_code=422)
        uid_order = {uid: i for i, uid in enumerate(offenders[metric])}
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Name", "Duration (d)", "% complete", "Start", "Finish", *extra)

        def _cell(value: object) -> str | int | float | None:
            return value if isinstance(value, str | int | float) or value is None else str(value)

        rows_by_uid: dict[int, tuple[str | int | float | None, ...]] = {}
        for a in analysis.activity_rows:
            uid = a.get("unique_id")
            if not isinstance(uid, int) or uid not in uid_order:
                continue
            custom_obj = a.get("custom")
            custom: dict[str, object] = custom_obj if isinstance(custom_obj, dict) else {}
            rows_by_uid[uid] = (
                uid,
                _cell(a.get("name")),
                _cell(a.get("duration_days")),
                _cell(a.get("percent_complete")),
                _cell(a.get("start")),
                _cell(a.get("finish")),
                *(_cell(a.get(c, custom.get(c))) for c in extra),
            )
        body = tuple(rows_by_uid[uid] for uid in offenders[metric] if uid in rows_by_uid)
        tableset = TableSet(
            f"{name} — ribbon {metric}",
            (Table(f"Ribbon drill — {metric}", headers, body),),
        )
        return _export_response(fmt, tableset, "ribbon-drill")

    def _workbench_versions() -> list[tuple[str, Schedule, CPMResult, _Analysis]]:
        """Loaded solvable versions oldest→newest, each with its scoped schedule + cached analysis."""
        st = session()
        out: list[tuple[str, Schedule, CPMResult, _Analysis]] = []
        for key, raw in st.ordered_versions():
            try:
                a = st.analysis_for(key, raw)
            except CPMError:
                continue
            out.append((key, a.scoped, a.cpm, a))
        return out

    # ── Metric Workbench (ADR-0204): pick any library metric, computed per version like Acumen ──

    @app.get("/workbench", response_class=HTMLResponse)
    def workbench_view() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Metric Workbench",
                "<div class=panel>Load one or more schedules to build the metric workbench.</div>",
            )
        # the chip's population must be the ribbon's population: the SOLVABLE subset
        # /api/workbench serves (codex-review round, ADR-0327 addendum) — the raw loaded
        # list can include an unschedulable version the ribbon never draws
        return _page(
            st,
            "Metric Workbench",
            _workbench_body([s for _k, s, _c, _a in _workbench_versions()]),
        )

    @app.get("/api/workbench")
    def workbench_json() -> JSONResponse:
        versions = _workbench_versions()
        if not versions:
            return JSONResponse({"error": "no analyzable schedule loaded"}, status_code=400)
        entries = catalog_entries()
        cells: dict[str, dict[str, object]] = {e.metric_id: {} for e in entries}
        version_rows: list[dict[str, object]] = []
        for key, sch, cpm, a in versions:
            version_rows.append(
                {
                    "key": key,
                    "label": sch.source_file or sch.name,
                    "status": sch.status_date.date().isoformat() if sch.status_date else None,
                }
            )
            rows = evaluate_catalog(sch, cpm, a.audit)
            for e in entries:
                r = rows[e.metric_id]
                cells[e.metric_id][key] = {
                    "value": r.value,
                    "unit": r.unit,
                    "status": r.status,
                    "applicable": r.applicable,  # False → the cell renders "—", not a placeholder 0
                    "offenders": len(r.offender_uids),
                }
        return JSONResponse(
            {
                "versions": version_rows,
                "families": list(catalog_families()),
                "metrics": [
                    {
                        "id": e.metric_id,
                        "name": e.name,
                        "family": e.family,
                        "unit": e.unit,
                        "describe": e.describe,
                        "threshold": e.threshold,
                        "lower_is_better": e.lower_is_better,
                    }
                    for e in entries
                ],
                "cells": cells,
            }
        )

    def _workbench_drill_rows(
        sch: Schedule, a: _Analysis, uids: tuple[int, ...]
    ) -> tuple[list[str], list[dict[str, object]]]:
        """The offender activities as grid rows: the standard columns plus every available field
        value (so the client can add-column / group-by / sort with no refetch). Offender order."""
        fields = list(available_fields(sch))
        by_uid = sch.tasks_by_id
        wanted = {u: i for i, u in enumerate(uids)}
        rows: list[dict[str, object]] = []
        for act in a.activity_rows:
            uid = act.get("unique_id")
            if not isinstance(uid, int) or uid not in wanted:
                continue
            task = by_uid.get(uid)
            field_map = {f: field_value(sch, task, f) for f in fields} if task is not None else {}
            rows.append(
                {
                    "uid": uid,
                    "Name": act.get("name"),
                    "Duration (d)": act.get("duration_days"),
                    "% complete": act.get("percent_complete"),
                    "Start": act.get("start"),
                    "Finish": act.get("finish"),
                    "fields": field_map,
                }
            )
        rows.sort(key=lambda r: wanted.get(cast("int", r["uid"]), 0))
        return fields, rows

    @app.get("/api/workbench/drill")
    def workbench_drill_json(metric: str = Query(...), file: str = Query(...)) -> JSONResponse:
        st = session()
        raw = st.schedules.get(file)
        if raw is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        try:
            a = st.analysis_for(file, raw)
        except CPMError:
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        sch = a.scoped
        rows = evaluate_catalog(sch, a.cpm, a.audit)
        row = rows.get(metric)
        if row is None:
            return JSONResponse({"error": "unknown metric"}, status_code=422)
        entry = next((e for e in catalog_entries() if e.metric_id == metric), None)
        fields, drill = _workbench_drill_rows(sch, a, row.offender_uids)
        return JSONResponse(
            {
                "metric": metric,
                "metric_name": entry.name if entry else metric,
                "file": file,
                "label": sch.source_file or sch.name,
                "columns": ["Name", "Duration (d)", "% complete", "Start", "Finish"],
                "fields": fields,
                "rows": drill,
            }
        )

    @app.get("/export/{fmt}/workbench")
    def export_workbench(fmt: str) -> Response:
        """The whole workbench ribbon (metrics x versions) as one Excel/Word table."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        versions = _workbench_versions()
        if not versions:
            # R-39: 422 like its five sibling exports — an empty session is a state the request
            # cannot be processed in, not a malformed request
            return JSONResponse({"error": "no analyzable schedule loaded"}, status_code=422)
        labels = [sch.source_file or sch.name for _k, sch, _c, _a in versions]
        per_version = [evaluate_catalog(sch, cpm, a.audit) for _k, sch, cpm, a in versions]
        headers = ("Metric", "Family", "Unit", *labels)
        body: list[tuple[Cell, ...]] = []
        for e in catalog_entries():
            cells: list[Cell] = []
            for rows in per_version:
                r = rows[e.metric_id]
                # an unmeasurable metric exports as "NA", not a placeholder 0 (matches the grid);
                # the informational extras stay applicable and export their real value
                cells.append("NA" if not r.applicable else r.value)
            body.append((e.name, e.family, e.unit, *cells))
        tableset = TableSet(
            "Metric Workbench",
            (Table("Metric library vs versions (oldest first)", headers, tuple(body)),),
        )
        return _export_response(fmt, tableset, "metric-workbench")

    @app.get("/export/{fmt}/workbench-drill/{name}")
    def export_workbench_drill(
        fmt: str, name: str, metric: str = Query(...), cols: str = Query("")
    ) -> Response:
        """The activities behind one workbench cell (file x metric) + any extra field columns."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        raw = st.schedules.get(name)
        if raw is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        try:
            a = st.analysis_for(name, raw)
        except CPMError:
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        sch = a.scoped
        row = evaluate_catalog(sch, a.cpm, a.audit).get(metric)
        if row is None:
            return JSONResponse({"error": "unknown metric"}, status_code=422)
        _fields, drill = _workbench_drill_rows(sch, a, row.offender_uids)
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Name", "Duration (d)", "% complete", "Start", "Finish", *extra)

        def _cell(v: object) -> str | int | float | None:
            return v if isinstance(v, str | int | float) or v is None else str(v)

        body = tuple(
            (
                _cell(r["uid"]),
                _cell(r["Name"]),
                _cell(r["Duration (d)"]),
                _cell(r["% complete"]),
                _cell(r["Start"]),
                _cell(r["Finish"]),
                *(_cell(cast("dict[str, object]", r["fields"]).get(c)) for c in extra),
            )
            for r in drill
        )
        tableset = TableSet(
            f"{name} — workbench {metric}",
            (Table(f"Workbench drill — {metric}", headers, body),),
        )
        return _export_response(fmt, tableset, "workbench-drill")

    def _scorecard_versions() -> list[tuple[str, Schedule, _Analysis]]:
        """Loaded solvable versions oldest→newest, each scoped + with its cached analysis."""
        st = session()
        out: list[tuple[str, Schedule, _Analysis]] = []
        for key, raw in st.ordered_versions():
            try:
                a = st.analysis_for(key, raw)
            except CPMError:
                continue
            out.append((key, a.scoped, a))
        return out

    def _pick_scorecard_version(file: str) -> tuple[str, Schedule, _Analysis] | None:
        """The chosen version by key/label, else the latest loaded solvable version."""
        versions = _scorecard_versions()
        if not versions:
            return None
        if file:
            for key, sch, a in versions:
                if key == file or (sch.source_file or sch.name) == file:
                    return (key, sch, a)
        return versions[-1]

    def _pick_drill_version(file: str) -> tuple[str, Schedule, _Analysis] | None:
        """The version behind a drill trigger — resolved across EVERY loaded file, never
        substituted (ADR-0295).

        A drill trigger carries the exact key (or label) of the version whose numbers it was
        rendered from. The dashboard is the session MANIFEST (ADR-0258): its cards cover every
        Project, so a card from a non-active Project must resolve against ITS file — the old
        resolver searched only the active population and silently fell back to ``versions[-1]``,
        listing a DIFFERENT schedule's activities under the clicked card's label. A named version
        that cannot be resolved is therefore an error (``None``), never a substitution. Only an
        UNNAMED request (``file=""``) keeps the historical "latest solvable of the active
        population" meaning — that is how the UID-only triggers (e.g. sra.js) work.

        The active population is searched FIRST, exactly as before, so every trigger that
        resolved correctly yesterday resolves identically today (a label duplicated across
        Projects still prefers the active one); the manifest-wide search only ADDS resolution
        where the old path substituted.
        """
        if not file:
            return _pick_scorecard_version("")
        for key, sch, a in _scorecard_versions():
            if key == file or (sch.source_file or sch.name) == file:
                return (key, sch, a)
        st = session()
        for key, raw in st.all_versions():
            if key == file or (raw.source_file or raw.name) == file:
                try:
                    a = st.analysis_for(key, raw)
                except CPMError:
                    return None  # named but unsolvable — an error, never a substitution
                return (key, a.scoped, a)
        return None

    # ── Assessment Scorecards (issue #331): NASA STAT / GAO-10 / SRA-readiness + reserve sizing.
    # A consolidation of already-validated metrics into three named frameworks
    # (engine/scorecards.py) — no new metric math (Law 2). The reserve card runs the existing
    # seeded SRA Monte-Carlo on demand (off the page-load path). ──

    @app.get("/scorecards", response_class=HTMLResponse)
    def scorecards_view(file: str = Query("")) -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Assessment Scorecards",
                "<div class=panel>Load a schedule to build the NASA STAT, GAO 10-practices and "
                "SRA-readiness scorecards.</div>",
            )
        picked = _pick_scorecard_version(file)
        if picked is None:
            return _page(
                st,
                "Assessment Scorecards",
                "<div class=panel>No loaded version could be solved for the network, so the "
                "assessment scorecards cannot be built. Resolve the logic and re-import.</div>",
            )
        key, sch, a = picked
        return _page(
            st,
            "Assessment Scorecards",
            _scorecards_body(_scorecard_versions(), key, sch, a),
        )

    @app.get("/api/scorecards/buffer")
    def scorecards_buffer_json(
        file: str = Query(""),
        committed: str = Query(""),
        iterations: int = Query(1000),
    ) -> JSONResponse:
        """Size the reserve to hit a committed PROJECT finish date at P50/P70/P80/P90.

        Runs the existing seeded SRA Monte-Carlo on demand, then reads the reserve off its finish
        CDF (engine/scorecards.reserve_recommendation) — pure percentile arithmetic, no new stats.
        """
        picked = _pick_scorecard_version(file)
        if picked is None:
            return JSONResponse({"error": "no analyzable schedule loaded"}, status_code=400)
        key, sch, _a = picked
        committed_dt = _parse_committed_date(committed)
        if committed_dt is None:
            return JSONResponse(
                {"error": "a committed date (YYYY-MM-DD) is required"}, status_code=422
            )
        iters = max(100, min(5000, iterations))
        sra = compute_sra(sch, config=SRAConfig(iterations=iters))
        # The operator's committed date lives on the STORED plan-date axis; the CDF's offsets live
        # on the pure-CPM axis (completed work packed at the project start). Convert the committed
        # date through the run's constant realignment so confidence/reserve compare like with like
        # (ADR-0353 — before this, a progressed file read 100% confidence / 0 reserve).
        correction = stored_finish_correction(sch, None, sra.deterministic_finish)
        # a committed finish DATE means "finish by the end of that day", so map it to the start of
        # the next day (strictly after any finish on the committed day) for the confidence/reserve.
        end_of_day = committed_dt + dt.timedelta(days=1)
        committed_offset = datetime_to_offset(
            sch.project_start, end_of_day - correction, sch.calendar
        )
        rec = reserve_recommendation(
            sra.cdf,
            committed_offset,
            sch.project_start,
            sch.calendar,
            committed_date_display=committed_dt.date().isoformat(),
            date_correction=correction,
        )
        return JSONResponse(
            {
                "file": key,
                "label": sch.source_file or sch.name,
                "iterations": iters,
                "committed_date": rec.committed_date,
                "committed_confidence": rec.committed_confidence,
                "deterministic_finish_date": sra.deterministic_finish_date,
                "recommended_p70_days": rec.recommended_p70_days,
                "recommended_p80_days": rec.recommended_p80_days,
                "rows": [
                    {
                        "percentile": r.percentile,
                        "finish_date": r.finish_date,
                        "reserve_days": r.reserve_days,
                    }
                    for r in rec.rows
                ],
            }
        )

    @app.get("/export/{fmt}/scorecards")
    def export_scorecards(fmt: str, file: str = Query("")) -> Response:
        """The three scorecards (STAT / GAO / readiness) for the chosen version as one export."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        picked = _pick_scorecard_version(file)
        if picked is None:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        _key, sch, a = picked
        cards = compute_scorecards(sch, a.cpm, a.audit)
        tables = tuple(_scorecard_export_table(c) for c in cards)
        label = sch.source_file or sch.name
        tableset = TableSet(f"Assessment scorecards — {label}", tables)
        return _export_response(fmt, tableset, "assessment-scorecards")

    # ── Generic activity drill (shared): click any element carrying a UID set (a scorecard line,
    # a churn-bar segment, …) → the activities behind it, with add-columns + Excel. Reuses
    # `_workbench_drill_rows`; `_pick_scorecard_version` doubles as the version resolver (by key or
    # label, else latest solvable). The UID set is server-computed and sanitized (_parse_uid_list). ──
    _DRILL_BASE_COLS = ("Name", "Duration (d)", "% complete", "Start", "Finish")

    @app.get("/api/activities/drill")
    def activities_drill_json(
        file: str = Query(""),
        uids: str = Query(""),
        title: str = Query(""),
        segment: str = Query(""),
    ) -> JSONResponse:
        picked = _pick_drill_version(file)
        if picked is None:
            msg = (
                f"unknown or unanalyzable version: {file}"
                if file
                else "no analyzable schedule loaded"
            )
            return JSONResponse({"error": msg}, status_code=400)
        key, sch, a = picked
        wanted = _drill_uid_set(sch, a, uids, segment)
        fields, rows = _workbench_drill_rows(sch, a, wanted)
        return JSONResponse(
            {
                "title": title or "Activities",
                "file": key,
                "label": sch.source_file or sch.name,
                "columns": list(_DRILL_BASE_COLS),
                "fields": fields,
                "rows": rows,
            }
        )

    @app.get("/export/{fmt}/activities-drill")
    def export_activities_drill(
        fmt: str,
        file: str = Query(""),
        uids: str = Query(""),
        cols: str = Query(""),
        title: str = Query(""),
        segment: str = Query(""),
    ) -> Response:
        """The activities behind any drillable element (UID set) + chosen extra columns, as Excel/Word."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        picked = _pick_drill_version(file)
        if picked is None:
            msg = f"unknown or unanalyzable version: {file}" if file else "load a schedule first"
            return JSONResponse({"error": msg}, status_code=422)
        _key, sch, a = picked
        fields, rows = _workbench_drill_rows(sch, a, _drill_uid_set(sch, a, uids, segment))
        extra = [c for c in cols.split(",") if c and c in fields]
        headers = ("UID", *_DRILL_BASE_COLS, *extra)
        body: list[tuple[Cell, ...]] = []
        for r in rows:
            fmap = cast("dict[str, object]", r.get("fields", {}))
            cells: list[Cell] = [cast("Cell", r.get("uid"))]
            cells += [cast("Cell", r.get(c)) for c in _DRILL_BASE_COLS]
            cells += [cast("Cell", fmap.get(c)) for c in extra]
            body.append(tuple(cells))
        clean_title = title or "Activities"
        tableset = TableSet(clean_title, (Table(clean_title, headers, tuple(body)),))
        return _export_response(fmt, tableset, "activities-drill")
