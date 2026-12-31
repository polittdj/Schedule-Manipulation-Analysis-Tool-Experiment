"""The pages that follow a measure over time: trend, CEI, S-curve, curves, forecast.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_trends` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

from typing import Any, cast

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse, Response

from schedule_forensics.engine.bow_wave import compute_bow_wave
from schedule_forensics.engine.cpm import CPMError, CPMResult
from schedule_forensics.engine.forecast import compute_carnac_summary, compute_finish_forecasts
from schedule_forensics.engine.grouping import Criterion, available_fields_union, filter_schedule
from schedule_forensics.engine.metrics._common import non_summary
from schedule_forensics.engine.metrics.field_forecast import compute_field_forecast
from schedule_forensics.engine.month_curves import compute_month_curves
from schedule_forensics.engine.s_curve import compute_s_curve
from schedule_forensics.engine.trend import compute_quality_trend
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.tables import (
    Table,
    TableSet,
    bow_wave_tables,
    carnac_table,
    forecast_tables,
    month_curves_tables,
    trend_tables,
)
from schedule_forensics.web.cei import _cei_body, _cei_data, _work_piling_header
from schedule_forensics.web.chrome import _e, _page
from schedule_forensics.web.components import (
    _export_bar,
    _series_prov_chip,
    _sources_line,
    _volatility_data,
)
from schedule_forensics.web.curves import _curves_body, _curves_data, _curves_header
from schedule_forensics.web.forecast import (
    _field_forecast_panel,
    _forecast_body,
    _forecast_data,
    _group_rollup_panel,
    _where_it_lands_header,
)
from schedule_forensics.web.routekit import RouteKit, _parse_uid, _parse_uid_list
from schedule_forensics.web.scurve import (
    _pair_criteria,
    _scurve_body,
    _scurve_data,
    _scurve_filter_fields,
    _scurve_header,
)
from schedule_forensics.web.state import _Analysis
from schedule_forensics.web.trend import _how_it_moved_header, _trend_body, _trend_data
from schedule_forensics.web.volatility import _volatility_body

#: Cap on the operator-tracked UIDs on the Bow-Wave / S-Curve charts (operator 2026-07-09:
#: "max of 20 UIDs") — more markers than that turn the animation into noise.
_MAX_TRACK_UIDS = 20


def _parse_track_uids(value: str | None) -> list[int]:
    """The Bow-Wave / S-Curve tracked-UID list: free-text UIDs, capped at 20 (first kept)."""
    return _parse_uid_list(value)[:_MAX_TRACK_UIDS]


#: FastAPI defaults for the optional repeated-string query params (the S-curve per-chart filter's
#: cf/cv). Each param needs its OWN ``Query`` instance: FastAPI binds the field's query key from the
#: FieldInfo, so sharing one instance across two params silently aliases the second to the first's
#: key (cv would read cf's values). Module-level singletons still dodge a call-in-default (B008).
_CF_QUERY = Query(default_factory=list)


_CV_QUERY = Query(default_factory=list)


def register_trends(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    def _solvable_versions_full() -> tuple[
        list[Schedule], list[CPMResult], list[_Analysis], list[str]
    ]:
        """Like _solvable_versions() but also returns the cached _Analysis objects."""
        st = session()
        schedules: list[Schedule] = []
        cpms: list[CPMResult] = []
        analyses: list[_Analysis] = []
        skipped: list[str] = []
        for key, sch in st.ordered_versions():
            try:
                a = st.analysis_for(key, sch)
            except CPMError:
                skipped.append(key)
                continue
            if not a.cpm.timings and not non_summary(
                sch
            ):  # CPM-04 (ADR-0467): an activity-less FILE
                skipped.append(key)
                continue
            schedules.append(a.scoped)  # the exact schedule a.cpm was computed from (ADR-0263)
            cpms.append(a.cpm)
            analyses.append(a)
        return schedules, cpms, analyses, skipped

    @app.get("/trend", response_class=HTMLResponse)
    def trend_view(target: str | None = Query(None)) -> HTMLResponse:
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if len(schedules) < 2:
            return _page(
                st,
                "Trend",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least two analyzable versions to see a trend.</div>",
            )
        # an explicit ?target= (even blank, from the Focus form) wins; otherwise the
        # session-wide target focuses the trend automatically
        uid = _parse_uid(target) if target is not None else st.target_uid
        # PAIR versions for the pairwise manipulation-signal roll-up ONLY (ADR-0371): the
        # series/header stay on the focused scope (the page's ?target= feature), but the
        # signals diff version pairs — on the truncated pair they fabricated deleted-task
        # findings from cone membership and missed real cuts outside the cone.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        return _page(
            st,
            "Trend",
            _how_it_moved_header(schedules, cpms)
            + _export_bar("trend")
            + _skipped_notice(skipped)
            + _sources_line(schedules)
            + _trend_body(schedules, cpms, uid, pair_schedules=pair_schedules, pair_cpms=pair_cpms),
        )

    @app.get("/api/trend")
    def trend_json(target: str | None = Query(None)) -> JSONResponse:
        st = session()
        schedules, cpms, analyses, _skipped = _solvable_versions_full()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two analyzable versions"}, status_code=400)
        uid = _parse_uid(target) if target is not None else st.target_uid
        return JSONResponse(_trend_data(schedules, cpms, analyses, uid))

    @app.get("/cei", response_class=HTMLResponse)
    def cei_view(uids: str = Query("")) -> HTMLResponse:
        st = session()
        # ADR-0268: focusing a target is a STATE change, so it goes through POST /target now
        # (the Focus form), not a GET side effect — a GET must never mutate the session (the
        # ADR-0061 query-set was the recorded residual). ``uids`` stays a GET param: it is a
        # display-only track set, it changes no session state.
        # ADR-0262: the guard counts the ACTIVE population (ADR-0258 — never another Project's
        # files), matching the population compute_bow_wave below actually receives.
        if len(st.ordered()) < 2:
            return _page(
                st,
                "Bow Wave / CEI",
                "<div class=panel>Load at least two versions (monthly snapshots) to run the "
                "bow-wave / CEI analysis.</div>",
            )
        track = _parse_track_uids(uids)
        versions = st.ordered()  # read the population ONCE — the wave, the sources line and
        # the provenance chip must all describe the SAME list
        try:
            wave = compute_bow_wave(versions, st.target_uid, track_uids=track)
        except ValueError as exc:
            return _page(st, "Bow Wave / CEI", f"<div class=panel>{_e(exc)}</div>")
        return _page(
            st,
            "Bow Wave / CEI",
            _work_piling_header(wave)
            + _export_bar("cei")
            + _sources_line(versions)
            + _cei_body(wave, st.target_uid, track_uids=track, prov=_series_prov_chip(versions)),
        )

    @app.get("/api/cei")
    def cei_json(uids: str = Query("")) -> JSONResponse:
        st = session()
        # ADR-0262: population-scoped guard — the wave itself is built from st.ordered()
        if len(st.ordered()) < 2:
            return JSONResponse({"error": "need at least two versions"}, status_code=400)
        try:
            wave = compute_bow_wave(st.ordered(), st.target_uid, track_uids=_parse_track_uids(uids))
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return JSONResponse(_cei_data(wave, st.target_uid))

    @app.get("/scurve", response_class=HTMLResponse)
    def scurve_view(uids: str = Query("")) -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "S-Curve",
                "<div class=panel>Load a schedule to see the cumulative progress S-curve "
                "(load several versions to animate it over time).</div>",
            )
        track = _parse_track_uids(uids)
        try:
            sc = compute_s_curve(st.ordered(), track_uids=track)
        except ValueError as exc:
            return _page(st, "S-Curve", f"<div class=panel>{_e(exc)}</div>")
        versions = st.ordered()
        return _page(
            st,
            "S-Curve",
            _scurve_header(sc)
            + _export_bar("scurve" + (f"?uids={uids}" if uids else ""))
            + _scurve_body(
                sc,
                _scurve_filter_fields(versions),
                track_uids=track,
                prov=_series_prov_chip(versions),
            ),
        )

    @app.get("/api/scurve")
    def scurve_json(
        cf: list[str] = _CF_QUERY, cv: list[str] = _CV_QUERY, uids: str = Query("")
    ) -> JSONResponse:
        st = session()
        if not st.schedules:
            return JSONResponse({"error": "no schedule loaded"}, status_code=400)
        versions = st.ordered()
        # per-chart filter (independent of the page-wide Groups & Filters): up to MAX_FIELDS
        # (field, value) conditions over the parent file's fields, applied on top of the scope.
        criteria = _pair_criteria(cf, cv, versions)
        if criteria:
            versions = [
                v for v in (filter_schedule(s, criteria) for s in versions) if non_summary(v)
            ]
        if not versions:
            return JSONResponse({"months": [], "versions": []})
        try:
            sc = compute_s_curve(versions, track_uids=_parse_track_uids(uids))
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return JSONResponse(_scurve_data(sc))

    @app.get("/volatility", response_class=HTMLResponse)
    def volatility_view() -> HTMLResponse:
        """Critical-Path Volatility (operator 2026-07-09): ten visualizations of how the
        critical-path MEMBERSHIP churns across the loaded versions — which activities stayed
        on the path longest, which jumped off and on, and how stable the controlling chain is
        overall. Framed to the published best practice: GAO's Schedule Assessment Guide (Best
        Practice 6 — a valid, stable critical path) and the DCMA 14-point construct (the CP
        test / CPLI treat an erratic controlling chain as a health failure)."""
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if len(schedules) < 2:
            return _page(
                st,
                "CP Volatility",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least two analyzable versions — critical-path "
                "volatility is a cross-version analysis (membership churn over time).</div>",
            )
        return _page(
            st,
            "CP Volatility",
            _skipped_notice(skipped)
            + _sources_line(st.ordered())
            + _volatility_body(schedules, cpms),
        )

    @app.get("/export/{fmt}/volatility")
    def export_volatility(fmt: str) -> Response:
        """The per-activity volatility scoreboard (tenure / longest streak / flips) as a file."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two versions"}, status_code=422)
        data = _volatility_data(schedules, cpms)
        task_rows = cast(list[dict[str, Any]], data["tasks"])
        headers = (
            "UID",
            "Activity",
            "Versions on path",
            "Longest streak",
            "Jumps (on/off flips)",
            "On path now",
            "Membership (1 = on path, oldest first)",
        )
        rows = tuple(
            (
                t["uid"],
                t["name"],
                t["tenure"],
                t["streak"],
                t["flips"],
                "yes" if t["member"][-1] else "no",
                " ".join(str(m) for m in t["member"]),
            )
            for t in task_rows
        )
        tableset = TableSet(
            "Critical-path volatility scoreboard",
            (Table("CP volatility", headers, rows),),
        )
        return _export_response(fmt, tableset, "cp-volatility")

    @app.get("/export/{fmt}/scurve")
    def export_scurve(fmt: str, uids: str = Query("")) -> Response:
        """The S-Curve dataset (per version x month cumulative planned/actual %) as a file."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        versions = st.ordered()
        if not versions:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        try:
            sc = compute_s_curve(versions, track_uids=_parse_track_uids(uids))
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        rows = []
        for v in sc.versions:
            for i, month in enumerate(sc.month_labels):
                rows.append((v.label, month, v.planned[i], v.actual[i]))
        tableset = TableSet(
            "S-Curve — cumulative planned vs actual (%)",
            (
                Table(
                    "S-Curve",
                    ("File", "Month", "Planned cum %", "Actual/forecast cum %"),
                    tuple(rows),
                ),
            ),
        )
        return _export_response(fmt, tableset, "scurve")

    @app.get("/forecast", response_class=HTMLResponse)
    def forecast_view(group_field: str = Query("")) -> HTMLResponse:
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if not schedules:
            return _page(
                st,
                "Forecast",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least one analyzable schedule to forecast the "
                "finish.</div>",
            )
        sets = [compute_finish_forecasts(s, c) for s, c in zip(schedules, cpms, strict=True)]
        return _page(
            st,
            "Forecast",
            _where_it_lands_header(schedules[-1], sets[-1])
            + _export_bar("forecast")
            + _skipped_notice(skipped)
            + _forecast_body(schedules, cpms, sets)
            + _field_forecast_panel(schedules, group_field)
            + (_group_rollup_panel(schedules[-1], sets[-1], group_field) if group_field else ""),
        )

    @app.get("/export/{fmt}/field-forecast")
    def export_field_forecast(fmt: str, field: str = Query(...)) -> Response:
        """The per-field group execution metrics (ADR-0179) as a file."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, _cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "no analyzable schedule"}, status_code=422)
        if field not in available_fields_union(schedules):
            return JSONResponse({"error": "unknown field"}, status_code=404)
        rows_data = compute_field_forecast(schedules, field)

        def n(v: float | None) -> str | float:
            return "N/A" if v is None else v

        headers = (
            field,
            "Version",
            "Activities",
            "Completed",
            "Started",
            "To go",
            "BEI",
            "HMI (tasks)",
            "CEI (Finish)",
            "CEI (Start)",
            "SPI(t) ES",
            "SPI(t) Acumen",
            "Start index (SEI)",
            "No completed work",
        )
        rows = tuple(
            (
                g.group,
                g.version,
                g.activities,
                g.completed,
                g.started,
                g.to_go,
                n(g.bei),
                n(g.hmi),
                n(g.cei_finish),
                n(g.cei_start),
                n(g.spi_t),
                n(g.spi_t_acumen),
                n(g.sei),
                "yes" if g.no_completed_work else "",
            )
            for g in rows_data
        )
        tableset = TableSet(
            f"Execution metrics by {field}",
            (Table(f"By {field}", headers, rows),),
        )
        return _export_response(fmt, tableset, "field-forecast")

    @app.get("/api/forecast")
    def forecast_json() -> JSONResponse:
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "need at least one analyzable schedule"}, status_code=400)
        sets = [compute_finish_forecasts(s, c) for s, c in zip(schedules, cpms, strict=True)]
        return JSONResponse(_forecast_data(schedules, sets))

    @app.get("/curves", response_class=HTMLResponse)
    def curves_view() -> HTMLResponse:
        st = session()
        # the finish/slippage curves are stored-date views — they do not need the network
        # to solve, so every loaded version contributes (unlike the CPM-gated pages)
        versions = st.ordered()
        if not versions:
            return _page(
                st,
                "Finish & Slippage",
                "<div class=panel>Load at least one schedule to see the finish and slippage "
                "curves.</div>",
            )
        try:
            curves = compute_month_curves(versions)
        except ValueError as exc:
            return _page(st, "Finish & Slippage", f"<div class=panel>{_e(exc)}</div>")
        return _page(
            st,
            "Finish & Slippage",
            _curves_header(curves)
            + _export_bar("curves")
            + _sources_line(versions)
            + _curves_body(curves, prov=_series_prov_chip(versions)),
        )

    @app.get("/api/curves")
    def curves_json(hide_complete: bool = Query(False)) -> JSONResponse:
        st = session()
        versions = st.ordered()
        if not versions:
            return JSONResponse({"error": "need at least one schedule"}, status_code=400)
        if hide_complete:
            # drop 100%-complete activities so the curves show only the remaining/forecast work
            crit: list[Criterion] = [("% Complete", ["In Progress", "Not Started"])]
            versions = [v for v in (filter_schedule(s, crit) for s in versions) if non_summary(v)]
            if not versions:
                return JSONResponse({"months": [], "versions": []})
        try:
            curves = compute_month_curves(versions)
        except ValueError:
            return JSONResponse({"months": [], "versions": []})
        return JSONResponse(_curves_data(curves))

    @app.get("/export/{fmt}/trend")
    def export_trend(fmt: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two analyzable versions"}, status_code=400)
        tableset = TableSet(
            "Schedule-quality trend", trend_tables(compute_quality_trend(schedules, cpms))
        )
        return _export_response(fmt, tableset, "trend")

    @app.get("/export/{fmt}/cei")
    def export_cei(fmt: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        # ADR-0262: population-scoped guard — the wave itself is built from st.ordered()
        if len(st.ordered()) < 2:
            return JSONResponse({"error": "need at least two versions"}, status_code=400)
        try:
            wave = compute_bow_wave(st.ordered(), st.target_uid)
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return _export_response(
            fmt, TableSet("Bow Wave - CEI", bow_wave_tables(wave)), "bow-wave-cei"
        )

    @app.get("/export/{fmt}/forecast")
    def export_forecast(fmt: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "need at least one analyzable schedule"}, status_code=400)
        sets = [compute_finish_forecasts(s, c) for s, c in zip(schedules, cpms, strict=True)]
        labels = [s.source_file or s.name for s in schedules]
        carnac = compute_carnac_summary(schedules[-1], cpms[-1], sets[-1])
        return _export_response(
            fmt,
            TableSet("Finish forecasts", (carnac_table(carnac), *forecast_tables(labels, sets))),
            "forecast",
        )

    @app.get("/export/{fmt}/curves")
    def export_curves(fmt: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        versions = st.ordered()
        if not versions:
            return JSONResponse({"error": "need at least one schedule"}, status_code=400)
        try:
            curves = compute_month_curves(versions)
        except ValueError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return _export_response(
            fmt,
            TableSet("Finish & slippage curves", month_curves_tables(curves)),
            "finish-slippage-curves",
        )
