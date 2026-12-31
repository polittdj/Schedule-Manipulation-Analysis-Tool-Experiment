"""Margin, earned value and resources.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_margin` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import contextlib
import datetime as dt
from typing import Any, cast
from urllib.parse import quote

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.engine.cpm import CPMError, CPMResult, offset_to_datetime
from schedule_forensics.engine.margin_guideline import (
    DEFAULT_CORRECTIVE_PCT,
    DEFAULT_WATCH_PCT,
    FIG_5_30_DEFAULT_RATES,
    FIG_5_30_ROWS,
    MONTH_WORK_DAYS,
    GuidelineBandConfig,
    band_position,
    expected_margin_band,
    margin_risk_read,
)
from schedule_forensics.engine.metrics._common import CheckStatus, MetricResult, non_summary
from schedule_forensics.engine.metrics.evm import compute_evm_indices, compute_schedule_variance
from schedule_forensics.engine.metrics.margin import compute_margin_trend
from schedule_forensics.engine.resources import compute_resource_loading
from schedule_forensics.engine.sra import (
    SRAConfig,
    compute_sra_ssi,
    deterministic_margin_bounds,
    stored_finish_correction,
)
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.tables import Cell, Table, TableSet
from schedule_forensics.web.chrome import _page
from schedule_forensics.web.components import (
    _export_bar,
    _latest_solvable,
    _schedule_risks,
    _sra_selected,
)
from schedule_forensics.web.evm import _evm_body, _how_we_execute_evm_header
from schedule_forensics.web.forecast import _field_forecast_panel
from schedule_forensics.web.margin import (
    _band_payload,
    _margin_dashboard_body,
    _margin_dashboard_data,
    _margin_dashboard_for,
    _wmpd_label,
)
from schedule_forensics.web.offload import OFFLOAD_TASK_THRESHOLD, run_maybe_offloaded
from schedule_forensics.web.resources import _resources_body, _who_is_overloaded_header
from schedule_forensics.web.routekit import RouteKit, _parse_uid
from schedule_forensics.web.ssi import (
    _correlation_spec,
    _schedule_branches,
    _schedule_conditionals,
    _ssi_three_point,
)
from schedule_forensics.web.state import SessionState


def _export_cell(result: MetricResult | None) -> float | str:
    """A metric's exported value, or blank when the metric does not apply (MF-02, ADR-0411).

    NOT_APPLICABLE is carried by ``status``; ``value`` is 0.0 on such a result, so guarding a
    workbook cell on ``value is not None`` writes a fabricated 0.00 for every index the page
    honestly renders as NA. Law 2, and the design system's "missing shows an em dash, never a
    fabricated figure" — a workbook leaves the tool and gets quoted.
    """
    if result is None or result.status is CheckStatus.NOT_APPLICABLE or result.value is None:
        return ""
    return result.value


def register_margin(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    @app.get("/api/margin")
    def margin_json() -> JSONResponse:
        """Schedule-margin burndown across versions: total vs effective buffer per submission.

        Iterates the loaded versions (oldest -> newest by data date), skipping any whose network
        cannot be solved, and reports each version's total and effective margin (working days) over
        the active scope. ``{"versions": []}`` when nothing analyzable is loaded.
        """
        st = session()
        rows: list[tuple[str, str | None, Schedule, CPMResult]] = []
        for key, raw in st.ordered_versions():
            try:
                a = st.analysis_for(key, raw)
            except CPMError:
                continue
            status = raw.status_date.date().isoformat() if raw.status_date else None
            rows.append((raw.source_file or raw.name, status, a.scoped, a.cpm))
        if not rows:
            return JSONResponse({"versions": []})
        points = compute_margin_trend(rows, margin_uids=st.confirmed_margin_union())
        return JSONResponse(
            {
                "versions": [
                    {
                        "label": p.label,
                        "status_date": p.status_date,
                        "total": p.total_margin_days,
                        "effective": p.effective_margin_days,
                    }
                    for p in points
                ]
            }
        )

    @app.get("/margin", response_class=HTMLResponse)
    def margin_view(rate: float | None = Query(None)) -> HTMLResponse:
        st = session()
        if rate is not None:
            st.set_margin_rate(rate)  # F3c: operator-set Gold-Rule requirement rate (fail-soft)
        if not st.schedules:
            return _page(
                st,
                "Margin Dashboard",
                "<div class=panel>Load one or more monthly schedule versions to see the NASA "
                "margin/contingency burn-down and the margin-erosion trend.</div>",
            )
        return _page(st, "Margin Dashboard", _margin_dashboard_body(st))

    @app.get("/api/margin/dashboard")
    def margin_dashboard_json() -> JSONResponse:
        st = session()
        d = _margin_dashboard_for(st)
        data = _margin_dashboard_data(d)
        data["band"] = _band_payload(st, d)  # the Fig 5-30 overlay (None until dates entered)
        return JSONResponse(data)

    @app.post("/margin/confirm")
    async def margin_confirm(request: Request) -> RedirectResponse:
        """Persist (or reset) the operator's confirmed schedule-margin set for one loaded version (F3b).

        ``action="reset"`` drops the overlay for ``key`` (revert to the name-based default);
        ``action="confirm"`` stores the ticked UniqueIDs as this version's margin set — an explicitly
        empty tick list is a deliberate "no margin" stored as an empty frozenset (NOT a reset), so the
        dashboard honors it. Only real non-summary UIDs present in the version are kept; unknown /
        summary UIDs are dropped. Redirects back to the version's analysis page (multi-value ``uid``
        checkboxes are read straight off the form body, so there is no list default to worry about)."""
        form = await request.form()
        key = str(form.get("key", ""))
        action = str(form.get("action", "confirm"))
        back = str(form.get("back", ""))
        raw_uids = form.getlist("uid")
        st = session()
        with st._lock:
            sch = st.schedules.get(key)
            if sch is not None:
                if action == "reset":
                    st.margin_overlay.pop(key, None)
                else:
                    valid: set[int] = set()
                    for raw in raw_uids:
                        u = _parse_uid(str(raw))
                        if u is None:
                            continue
                        t = sch.tasks_by_id.get(u)
                        if t is not None and not t.is_summary:
                            valid.add(u)
                    st.margin_overlay[key] = frozenset(valid)
                # ADR-0263: the confirmed set feeds the summary tier's margin now, and the
                # UNION fallback means a confirm on ONE version can change every version's
                # summary — drop the in-memory tier so the Portfolio recomputes against the
                # new set (the disk blobs stay valid: they hold only the name-based default,
                # which overlaid sessions no longer consult).
                st.summaries.clear()
                # ADR-0321: the manifest-projection memo (ADR-0291) now bakes the summary
                # tier's margin_days into every /api/dashboard card, and its epoch key does
                # NOT cover the margin overlay — drop it with the summaries, or the cards
                # keep serving the pre-confirm margin the engine no longer computes.
                st.dash_cards.clear()
        dest = back if back.startswith("/analysis/") else f"/analysis/{quote(key, safe='')}"
        return RedirectResponse(url=dest, status_code=303)

    @app.post("/margin/band")
    async def margin_band(request: Request) -> RedirectResponse:
        """Persist the operator's Fig 5-30 guideline band + sufficiency thresholds (ADR-0254).

        ``action="clear"`` drops the phase dates (the band disappears; rates/thresholds reset to
        the cited defaults). Otherwise the four phase dates, six band rates, and two percentile
        thresholds are read off the form; each piece is validated fail-soft by the SessionState
        setters — an invalid piece keeps the current value, it never wipes the setting."""
        form = await request.form()
        st = session()
        if str(form.get("action", "apply")) == "clear":
            st.set_margin_band(None, FIG_5_30_DEFAULT_RATES)
            st.set_margin_risk_pcts(DEFAULT_WATCH_PCT, DEFAULT_CORRECTIVE_PCT)
            return RedirectResponse(url="/margin", status_code=303)
        dates: tuple[str, str, str, str] = (
            str(form.get("phase0", "")).strip(),
            str(form.get("phase1", "")).strip(),
            str(form.get("phase2", "")).strip(),
            str(form.get("phase3", "")).strip(),
        )
        rates: list[tuple[float, float]] = []
        for i in range(3):
            try:
                rates.append(
                    (float(str(form.get(f"low{i}", ""))), float(str(form.get(f"high{i}", ""))))
                )
            except ValueError:
                rates.append((-1.0, -1.0))  # invalid row -> setter rejects the whole rate set
        st.set_margin_band(
            dates if all(dates) else None if not any(dates) else st.margin_band_dates,
            tuple(rates),
        )
        with contextlib.suppress(ValueError):  # fail-soft: keep the current thresholds
            st.set_margin_risk_pcts(
                float(str(form.get("watch_pct", ""))), float(str(form.get("ca_pct", "")))
            )
        return RedirectResponse(url="/margin", status_code=303)

    def _margin_risk_data(
        st: SessionState,
        iterations: int = 1000,
        distribution: str = "triangular",
        zero_margin: bool = False,
    ) -> dict[str, object]:
        """The §7.3.3.2.3 risk-based margin-sufficiency read (F3c tier-b, ADR-0254) — shared by
        the API route and the Excel/Word export (identical results by seeded determinism).

        Runs the seeded SSI SRA through the same path as ``/api/sra/ssi``, computes the
        deterministic margin window ``[E, D]`` EXACTLY on the run's own all-ML axis via
        ``sra.deterministic_margin_bounds`` (the confirmed margin overlay, else the name-based
        default set), and reads the stored CDF against it. Every parameter is echoed for the
        provenance chip and the export. Fail-soft: no schedule / a raised run / a degenerate
        (point-mass) distribution each return an honest disclosure (an ``error`` or flagged
        payload), never a fabricated verdict."""
        chosen = _sra_selected(st)
        if chosen is None:
            return {"error": "No analyzable schedule loaded."}
        key, sch, _cpm = chosen
        # the margin set: this version's confirmed overlay, else the cross-version union, else the
        # name-based default — the same precedence the margin dashboard uses
        confirmed = st.margin_overlay.get(key, st.confirmed_margin_union())
        if confirmed is not None:
            margin_uids = frozenset(confirmed)
        else:
            from schedule_forensics.engine.metrics.margin import is_margin_task

            margin_uids = frozenset(t.unique_id for t in non_summary(sch) if is_margin_task(t))
        cfg = SRAConfig(
            iterations=max(100, min(10000, iterations)),
            distribution="pert" if distribution == "pert" else "triangular",
            target_uid=st.sra_focus_uid,
            occurrence_mode=st.sra_occurrence_mode,
            use_risk_register=st.sra_use_risk_register,
            correlation=st.sra_correlation,
            correlation_matrix=_correlation_spec(st),
            sampling=st.sra_sampling,
            lhs_centered=st.sra_lhs_centered,
        )
        three_point = _ssi_three_point(st, sch)
        if zero_margin:
            # ADR-0266 (Fig 7-43 "Current Plan, Zero Margin, With Risks"): every margin
            # activity is carried at ZERO duration in every iteration — via the existing
            # three-point surface, exactly as ADR-0254 queued. The [E, D] read window below
            # is untouched; only the CURVE's basis moves, and the payload labels which one.
            three_point = {**three_point, **dict.fromkeys(margin_uids, (0, 0, 0))}
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        try:
            result = run_maybe_offloaded(
                heavy,
                compute_sra_ssi,
                sch,
                config=cfg,
                three_point=three_point,
                risks=_schedule_risks(st),
                branches=_schedule_branches(st),
                conditionals=_schedule_conditionals(st),
            )
        except Exception as exc:
            return {"error": str(exc)}
        d_anchor, e_zero = deterministic_margin_bounds(sch, cfg.target_uid, margin_uids)
        watch, corrective = st.margin_risk_pcts
        wmpd = sch.calendar.working_minutes_per_day or 480
        read = margin_risk_read(
            result.cdf,
            d_anchor,
            e_zero,
            wmpd=wmpd,
            watch_pct=watch,
            corrective_pct=corrective,
        )
        cal = sch.calendar
        # Audit F1 (ADR-0256): convert offsets on the SAME realigned date axis the SSI result
        # itself uses — on a progressed schedule the naive conversion packs completed work at the
        # project start and would print D/E/percentile dates months before the stored plan dates
        # (while /sra shows the same seeded run realigned). The correction is the engine's own
        # constant stored-finish shift; _iso(D) == result.deterministic_finish_date is pinned.
        correction = stored_finish_correction(sch, cfg.target_uid, d_anchor)

        def _iso(offset: int) -> str:
            return (
                (offset_to_datetime(sch.project_start, max(offset, 0), cal) + correction)
                .date()
                .isoformat()
            )

        return {
            "file": key,
            "focus_uid": cfg.target_uid,
            "iterations": cfg.iterations,
            "seed": result.seed,
            "distribution": cfg.distribution,
            "occurrence_mode": cfg.occurrence_mode,
            "use_risk_register": cfg.use_risk_register,
            "correlation": cfg.correlation,
            "sampling": result.sampling,
            "lhs_centered": cfg.lhs_centered,
            "margin_task_count": len(margin_uids),
            "zero_margin": zero_margin,
            "curve_basis": (
                'zero-margin (Fig 7-43 "Current Plan, Zero Margin, With Risks")'
                if zero_margin
                else "in-network margin at plan durations"
            ),
            "have_margin": bool(margin_uids) and d_anchor > e_zero,
            "covered_pct": read.covered_pct,
            "verdict": read.verdict,
            "degenerate": read.degenerate,
            "margin_wd": read.margin_wd,
            "watch_pct": read.watch_pct,
            "corrective_pct": read.corrective_pct,
            "deterministic_finish": d_anchor,
            "deterministic_finish_date": _iso(d_anchor),
            "zero_margin_finish": e_zero,
            "zero_margin_finish_date": _iso(e_zero),
            "basis_wmpd": wmpd,
            "rows": [
                {
                    "pct": r.pct,
                    "finish_offset": r.finish_offset,
                    "finish_date": _iso(r.finish_offset),
                    "delta_vs_plan_wd": r.delta_vs_plan_wd,
                    "margin_needed_wd": r.margin_needed_wd,
                    "covered": r.covered,
                }
                for r in read.rows
            ],
        }

    @app.get("/api/margin/risk")
    def margin_risk_json(
        iterations: int = Query(1000),
        distribution: str = Query("triangular"),
        zero_margin: int = Query(0),
    ) -> JSONResponse:
        """Button-triggered risk-based margin sufficiency (never on page load — SRA doctrine).
        ``zero_margin=1`` (ADR-0266) runs the handbook-faithful Fig 7-43 curve: the margin
        activities at zero duration, read against the SAME deterministic [E, D] window."""
        data = _margin_risk_data(session(), iterations, distribution, bool(zero_margin))
        if "error" in data:
            code = 400 if data["error"] == "No analyzable schedule loaded." else 422
            return JSONResponse(data, status_code=code)
        return JSONResponse(data)

    @app.get("/evm", response_class=HTMLResponse)
    def evm_view(group_field: str = Query("")) -> HTMLResponse:
        st = session()
        # per-field metric grouping, same machinery as /forecast (operator 2026-07-10: the
        # ADR-0179 forecast-calculation treatment applies to the EVM metrics too — per-group
        # indices with honest N/A, never an imputed figure)
        schedules, _cpms, _skipped = _solvable_versions()
        panel = _field_forecast_panel(schedules, group_field, action="/evm") if schedules else ""
        bar = _export_bar("evm") if schedules else ""
        return _page(st, "EVM", _how_we_execute_evm_header(st) + bar + _evm_body(st) + panel)

    @app.get("/resources", response_class=HTMLResponse)
    def resources_view(bucket: str = Query("month")) -> HTMLResponse:
        st = session()
        bar = _export_bar(f"resources?bucket={bucket}") if st.schedules else ""
        return _page(
            st,
            "Resources",
            _who_is_overloaded_header(st, bucket) + bar + _resources_body(st, bucket),
        )

    @app.get("/export/{fmt}/evm")
    def export_evm(fmt: str) -> Response:
        """Every loaded version's EVM indices + schedule variance + baseline compliance
        (operator 2026-07-10: every graph/table exports to Excel)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if not schedules:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        idx_keys = ("spi_t", "spi_t_acumen", "cei_finish", "cei_start", "spi", "cpi", "tcpi")
        rows = []
        for s, c in zip(schedules, cpms, strict=True):
            indices = compute_evm_indices(s, c)
            sv = compute_schedule_variance(s, non_summary(s))
            rows.append(
                (
                    s.source_file or s.name,
                    *(
                        # Gate on STATUS, not on `value is not None`: `_na_index` builds a
                        # NOT_APPLICABLE result with value=0.0 (never None), so a value-only
                        # guard never fires and a cost-free file exported CPI/SPI/TCPI as
                        # 0.00 — read as catastrophic performance while the page said NA
                        # (MF-02, ADR-0411). The workbook must not contradict the screen.
                        _export_cell(indices.get(k))
                        for k in idx_keys
                    ),
                    sv.svt_days if sv.svt_days is not None else "",
                    sv.es_days if sv.es_days is not None else "",
                )
            )
        headers = ("File", *(k.upper() for k in idx_keys), "SVt (wd)", "ES (wd)")
        tableset = TableSet("EVM indices per version", (Table("EVM", headers, tuple(rows)),))
        return _export_response(fmt, tableset, "evm")

    @app.get("/export/{fmt}/resources")
    def export_resources(fmt: str, bucket: str = Query("month")) -> Response:
        """The resource-loading dataset (per resource x period load/capacity/over) + roster."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        chosen = _latest_solvable(st)
        if chosen is None:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        _key, sch, cpm = chosen
        bucket = bucket if bucket in ("day", "week", "month") else "month"
        rl = compute_resource_loading(sch, cpm, bucket)
        mpd = rl.working_minutes_per_day or 480
        series_rows = []
        for r in rl.resources:
            for per in r.series:
                series_rows.append(
                    (
                        r.name,
                        per.period,
                        round(per.load_minutes / mpd, 2),
                        round(per.capacity_minutes / mpd, 2),
                        "yes" if per.over_allocated else "",
                    )
                )
        roster_rows = tuple(
            (
                r.name,
                r.type.title(),
                r.max_units,
                round(r.total_work_minutes / mpd, 1),
                r.task_count,
                r.peak_period or "",
                len(r.over_allocated_periods),
            )
            for r in rl.resources
        )
        tableset = TableSet(
            f"Resource loading — {sch.source_file or sch.name} ({bucket})",
            (
                Table(
                    "Loading",
                    ("Resource", "Period", "Load (d)", "Capacity (d)", "Over-allocated"),
                    tuple(series_rows),
                ),
                Table(
                    "Roster",
                    (
                        "Resource",
                        "Type",
                        "Max units",
                        "Work (d)",
                        "Tasks",
                        "Peak period",
                        "Over-allocated periods",
                    ),
                    roster_rows,
                ),
            ),
        )
        return _export_response(fmt, tableset, "resources")

    @app.get("/export/{fmt}/margin")
    def export_margin(fmt: str, zero_margin: int = Query(0)) -> Response:
        """The margin/contingency burn-down + the erosion summary as one Excel/Word workbook.
        ADR-0268: ``zero_margin=1`` runs the §7.3.3.2.3 sufficiency read on the Fig 7-43
        zero-margin curve (ADR-0266) so an operator can export the same snapshot the panel
        toggle shows; the "Curve basis" row names which curve produced the figures."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        d = _margin_dashboard_for(session())
        headers = (
            "Status date",
            "Target",
            "Planned margin (wd)",
            "Effective margin (wd)",
            "Total margin (wd)",
            "Consumed (wd)",
            "Contingency (days)",
            "Total available",
            "NASA requirement (wd)",
            "Days-to-go",
            "% available",
            "% effective",
            "Corrective (>=50% consumed)",
            "Trigger",
        )
        body: list[tuple[Cell, ...]] = [
            (
                m.status_date or "—",
                m.target_name or "project finish",
                m.planned_margin_wd if m.planned_margin_wd is not None else "—",
                m.effective_margin_wd,
                m.total_margin_wd,
                m.consumed_wd if m.consumed_wd is not None else "—",
                m.contingency_wd,
                m.total_available,
                m.nasa_rqmt_wd,
                m.days_to_go,
                round(100 * m.pct_available, 1) if m.pct_available is not None else "—",
                round(100 * m.pct_effective, 1) if m.pct_effective is not None else "—",
                "yes" if m.corrective_action else "no",
                "trigger" if m.below_requirement else "ok",
            )
            for m in d.months
        ]
        basis_note = (
            "mixed — " + " vs ".join(_wmpd_label(w) for w in d.erosion_mixed_basis)
            if d.erosion_mixed_basis
            else (_wmpd_label(d.erosion_basis_wmpd) if d.erosion_basis_wmpd else "—")
        )
        erosion: tuple[tuple[Cell, ...], ...] = (
            ("NASA requirement rate (wd / program year)", d.gold_rule_per_year),
            (
                "Erosion (work days / month)",
                d.erosion_wd_per_month if not d.erosion_mixed_basis else "—",
            ),
            ("Projected zero-margin date", d.zero_margin_date or "—"),
            ("Trend fit R-squared", d.erosion_r2),
            ("Work-day basis", basis_note),
        )
        # Fig 5-30 guideline band (ADR-0254): the operator's parameters + the per-status-date
        # expected/actual/position read — or the single not-configured row (the band is never
        # derived). The convention and every rate are stated (export provenance, like the rate).
        st = session()
        band_rows: list[tuple[Cell, ...]] = []
        if st.margin_band_dates is None:
            band_rows = [("not configured (enter the phase dates on /margin)", "—", "—", "—", "—")]
        else:
            try:
                cfg_band: GuidelineBandConfig | None = GuidelineBandConfig(
                    phase_dates=(
                        dt.date.fromisoformat(st.margin_band_dates[0]),
                        dt.date.fromisoformat(st.margin_band_dates[1]),
                        dt.date.fromisoformat(st.margin_band_dates[2]),
                        dt.date.fromisoformat(st.margin_band_dates[3]),
                    ),
                    rates=st.margin_band_rates,
                )
            except ValueError:
                cfg_band = None  # fail-soft: disclose, never render a wrong band
            if cfg_band is None:
                band_rows = [("stored band configuration invalid", "—", "—", "—", "—")]
            else:
                dated = [(m.status_date, m.effective_margin_wd) for m in d.months if m.status_date]
                pts = {
                    p.date.isoformat(): p
                    for p in expected_margin_band(
                        cfg_band, tuple(dt.date.fromisoformat(s) for s, _ in dated)
                    )
                }
                mixed = bool(d.erosion_mixed_basis)
                for iso, eff in dated:
                    p = pts[iso]
                    pos = (
                        "— (mixed work-day basis)"
                        if mixed
                        else band_position(eff, p.low_wd, p.high_wd)
                    )
                    band_rows.append((iso, p.low_wd, p.high_wd, eff, pos))
                if not band_rows:
                    band_rows = [("no dated versions to compare", "—", "—", "—", "—")]
        band_params: tuple[tuple[Cell, ...], ...] = (
            (
                "Phase dates (CR / I&T start / delivery / launch)",
                ", ".join(st.margin_band_dates) if st.margin_band_dates else "—",
            ),
            *(
                (
                    f"Rate row {i + 1}: {frm} -> {to}",
                    f"{st.margin_band_rates[i][0]:g}-{st.margin_band_rates[i][1]:g} wd/yr "
                    f'(handbook: "{amount}")',
                )
                for i, (frm, to, amount) in enumerate(FIG_5_30_ROWS)
            ),
            ("Conversion convention", f"1 month = {MONTH_WORK_DAYS:g} work days (ADR-0230/0253)"),
        )
        # §7.3.3.2.3 risk-based sufficiency: the same seeded read the panel button runs
        # (byte-identical by determinism); parameters stated; disclosures instead of fabrication.
        risk = _margin_risk_data(st, zero_margin=bool(zero_margin))
        if "error" in risk:
            risk_rows: tuple[tuple[Cell, ...], ...] = (("Status", str(risk["error"])),)
        else:
            verdict = (
                "no verdict — every iteration identical (no uncertainty/risk inputs)"
                if risk["degenerate"]
                else str(risk["verdict"])
            )
            risk_pct_rows = [
                (
                    f"P{row['pct']:g} finish",
                    f"{row['finish_date']}  (delta vs plan {row['delta_vs_plan_wd']:+g} wd; "
                    f"margin needed {row['margin_needed_wd']:g} wd; "
                    f"{'covered' if row['covered'] else 'NOT covered'})",
                )
                for row in cast("list[dict[str, object]]", risk["rows"])
            ]
            risk_rows = (
                ("File", str(risk["file"])),
                ("Curve basis", str(risk["curve_basis"])),
                ("Covered percentile (CDF at deterministic finish)", f"{risk['covered_pct']}"),
                ("Verdict", verdict),
                ("Margin window (wd)", f"{risk['margin_wd']}"),
                (
                    "Watch / Corrective thresholds (%)",
                    f"{risk['watch_pct']:g} / {risk['corrective_pct']:g} "
                    "(handbook example values, operator-set)",
                ),
                ("Deterministic finish (D)", str(risk["deterministic_finish_date"])),
                ("Zero-margin finish (E)", str(risk["zero_margin_finish_date"])),
                (
                    "Iterations / seed / distribution",
                    f"{risk['iterations']} / {risk['seed']} / {risk['distribution']} "
                    "(computed at export time; deterministic by seed)",
                ),
                *risk_pct_rows,
            )
        tableset = TableSet(
            "Margin Dashboard",
            (
                Table("Margin & contingency burn-down (oldest first)", headers, tuple(body)),
                Table("Margin erosion trend", ("Measure", "Value"), erosion),
                Table(
                    "Figure 5-30 guideline band (operator-set; SMH §5.5.11.2 / §7.3.3.1.6)",
                    (
                        "Status date",
                        "Expected low (wd)",
                        "Expected high (wd)",
                        "Actual effective (wd)",
                        "Position",
                    ),
                    tuple(band_rows),
                ),
                Table("Figure 5-30 band parameters", ("Parameter", "Value"), band_params),
                Table(
                    "Risk-based margin sufficiency (SRA; SMH §7.3.3.2.3)",
                    ("Measure", "Value"),
                    risk_rows,
                ),
            ),
        )
        return _export_response(fmt, tableset, "margin-dashboard")

    @app.get("/export/{fmt}/resource-drill")
    def export_resource_drill(
        fmt: str,
        resource: int = Query(...),
        period: str = Query(...),
        bucket: str = Query("month"),
        cols: str = Query(""),
    ) -> Response:
        """The activities behind one resource-loading bar (resource x period), with the
        operator's extra drill columns — the Resources click-through's Excel export
        (operator 2026-07-10)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        chosen = _latest_solvable(st)
        if chosen is None:
            return JSONResponse({"error": "load a schedule first"}, status_code=422)
        _key, sch, cpm = chosen
        bucket = bucket if bucket in ("day", "week", "month") else "month"
        rl = compute_resource_loading(sch, cpm, bucket)
        res = next((r for r in rl.resources if r.resource_id == resource), None)
        if res is None:
            return JSONResponse({"error": "unknown resource"}, status_code=422)
        per = next((p for p in res.series if p.period == period), None)
        if per is None:
            return JSONResponse({"error": "unknown period"}, status_code=422)
        mpd = rl.working_minutes_per_day or 480
        analysis = st.analysis_for(_key, sch)
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = (
            "UID",
            "Name",
            f"Work (d) this {bucket}",
            "Duration (d)",
            "% complete",
            "Start",
            "Finish",
            *extra,
        )

        def _cell(value: object) -> str | int | float | None:
            return value if isinstance(value, str | int | float) or value is None else str(value)

        by_uid: dict[int, dict[str, Any]] = {}
        for a in analysis.activity_rows:
            uid_v = a.get("unique_id")
            if isinstance(uid_v, int):
                by_uid[uid_v] = cast(dict[str, Any], a)
        body = []
        for uid, mins in per.contributors:
            a = by_uid.get(uid, {})
            custom_obj = a.get("custom")
            custom: dict[str, object] = custom_obj if isinstance(custom_obj, dict) else {}
            body.append(
                (
                    uid,
                    _cell(a.get("name", f"UID {uid}")),
                    round(mins / mpd, 2),
                    _cell(a.get("duration_days")),
                    _cell(a.get("percent_complete")),
                    _cell(a.get("start")),
                    _cell(a.get("finish")),
                    *(_cell(a.get(c, custom.get(c))) for c in extra),
                )
            )
        tableset = TableSet(
            f"{sch.source_file or sch.name} — {res.name} @ {period}",
            (Table(f"Resource drill — {res.name} {period}", headers, tuple(body)),),
        )
        return _export_response(fmt, tableset, "resource-drill")
