"""The schedule risk analysis: the SSI run, its inputs, and the joint confidence level.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_sra` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import cast

from fastapi import FastAPI, Form, Query, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.engine.jcl import JCLConfig, JCLResult, compute_jcl, cost_loaded_total
from schedule_forensics.engine.metrics._common import non_summary
from schedule_forensics.engine.sra import (
    ActivityRisk,
    BranchPlan,
    ConditionalBranch,
    OATSensitivity,
    ProbabilisticBranch,
    RiskEvent,
    RiskFactorTable,
    SRAConfig,
    SSIResult,
    _is_completed,
    compute_oat_sensitivity,
    compute_sra,
    compute_sra_ssi,
    factor_to_bc_wc,
)
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.docx import render_document
from schedule_forensics.reports.tables import Cell, Table, TableSet
from schedule_forensics.reports.xlsx_read import XlsxError, read_xlsx
from schedule_forensics.web.chrome import _page
from schedule_forensics.web.components import (
    _affected_avg_remaining_days,
    _schedule_risks,
    _sra_selected,
)
from schedule_forensics.web.offload import OFFLOAD_TASK_THRESHOLD, run_maybe_offloaded
from schedule_forensics.web.routekit import (
    _MAX_UPLOAD_BYTES,
    RouteKit,
    _decimal_digits,
    _parse_uid,
    _parse_uid_list,
)
from schedule_forensics.web.sra import (
    _file_stored_risks,
    _sra_body,
    _sra_data,
    _sra_report_blocks,
    _ssi_export_tables,
    _what_could_go_wrong_header,
)
from schedule_forensics.web.ssi import (
    _apply_ssi_setup,
    _correlation_spec,
    _file_stored_sra_inputs,
    _schedule_branches,
    _schedule_conditionals,
    _setup_vintage_warning,
    _ssi_data,
    _ssi_grid_rows,
    _ssi_setup_dict,
    _ssi_three_point,
)
from schedule_forensics.web.state import SessionState, UnifiedRisk

#: Cap for a saved **SSI setup JSON** (ADR-0313) — deliberately far below `_MAX_UPLOAD_BYTES`,
#: which is sized for an `.mpp`. A setup is scalars plus a per-UID factor / Best-Worst map, so
#: 8 MB holds a schedule an order of magnitude larger than any reference file. Reusing the 500 MB
#: schedule bound here would have been a cap in name only.
_MAX_SETUP_BYTES = 8 * 1024 * 1024


#: ADR-0261 P5: cap on the OAT sensitivity sweep's candidate activities (2 CPM solves each).
#: Far above any realistic schedule (sweeps below it are byte-identical to uncapped); above it
#: the largest-remaining candidates are swept and the payload + panel disclose the cap.
_OAT_MAX_ACTIVITIES = 1500


def _to_float(value: str | None, default: float) -> float:
    """A float from form/query text — blank, non-numeric, or non-finite falls back to ``default``.

    ``inf``/``nan`` are rejected at the boundary (audit L2): ``float('inf')`` parses cleanly but
    later poisons SRA arithmetic (a magnitude of ``inf`` 422s every downstream sim), so a
    non-finite entry is treated like any other invalid input and discarded here.
    """
    if value is None:
        return default
    try:
        parsed = float(value.strip())
    except ValueError:
        return default
    return parsed if math.isfinite(parsed) else default


def _clamp_float(
    value: str | None, lo: float, hi: float, default: float, *, scale: float = 1.0
) -> float:
    """Parse ``value`` times ``scale``, clamp to ``[lo, hi]``; non-numeric keeps ``default``."""
    parsed = _to_float(value, default / scale if scale else default)
    return max(lo, min(hi, parsed * scale))


def _grid_number(value: object) -> float | None:
    """A grid cell's value as a finite float, or ``None`` when it is not a number at all — the
    text an operator typed or pasted, taken literally (no locale guessing: ``12,5`` is refused and
    REPORTED, never read as 12.5 or 125)."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        out = float(value)
    elif isinstance(value, str):
        try:
            out = float(value.strip())
        except ValueError:
            return None
    else:
        return None
    return out if math.isfinite(out) else None


def _grid_factor(value: object) -> int | None:
    """A Risk Ranking Factor as typed: a whole number (``"3"``, ``3``, ``3.0``) or ``None``. The
    0..5 clamp is the caller's, so it can be reported."""
    num = _grid_number(value)
    if num is None or not num.is_integer():
        return None
    return int(num)


def _risk_events(st: SessionState) -> tuple[RiskEvent, ...]:
    """The legacy multiplicative RiskEvents derived from the unified register: ``impact_pct`` becomes
    a point multiplier (``low = ml = high = 1 + pct/100``). compute_sra/RiskEvent stay byte-frozen —
    only the inputs handed to them are derived."""
    out: list[RiskEvent] = []
    for r in st.sra_risks:
        m = max(0.0, 1.0 + r.impact_pct / 100.0)
        out.append(
            RiskEvent(
                id=r.id,
                name=r.name,
                probability=r.probability,
                impact_low=m,
                impact_ml=m,
                impact_high=m,
                affected=r.affected,
            )
        )
    return tuple(out)


#: The accepted numeric grammar for an operator-entered SRA magnitude, applied BEFORE ``float()``
#: (ADR-0313). Deliberately stricter than **both** permissive parsers this value used to meet:
#: Python's ``float()`` accepts ``"1_000"`` / ``"inf"`` / ``"nan"``, and JS ``parseFloat`` accepts a
#: numeric PREFIX (``parseFloat("1.2.3") == 1.2``, ``parseFloat("5 days") == 5``). Those two
#: permissive sets do not agree, which is exactly how the server and ``sra_risk.js`` came to read
#: different numbers from the same keystroke. One shared grammar is the only shape in which they
#: cannot: `tests/web/js/magnitude_cases.json` is the single case table both sides are pinned to.
_MAGNITUDE_RE = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")


#: Longest magnitude string accepted. A real entry is a handful of characters, and this bound is
#: what makes the overflow class unreachable (``float("1" * 400)`` is ``inf``) **without** inventing
#: a magnitude ceiling — "how many days is too many" is a product decision, deliberately not made
#: here, because a schedule-risk impact has no defensible universal maximum.
_MAGNITUDE_MAX_LEN = 32


@dataclass(frozen=True)
class _Magnitude:
    """One operator-entered SRA magnitude in three distinguishable states (ADR-0313).

    ``absent`` (nothing typed) must stay distinct from ``invalid`` (something typed that is not a
    number). Absent is the signal to **derive** this magnitude from the other one; collapsing the
    two is what made an unparseable entry silently *suppress* that derivation and substitute a
    locked zero, leaving one risk row whose two magnitudes described two different events.
    """

    value: float | None = None
    reason: str | None = None

    @property
    def is_absent(self) -> bool:
        return self.value is None and self.reason is None

    @property
    def is_invalid(self) -> bool:
        return self.reason is not None


def _parse_magnitude(raw: str, *, label: str) -> _Magnitude:
    """Parse one SRA magnitude field into absent / valid / invalid-with-a-reason (ADR-0313).

    The reason is operator-facing text, so it names the field and quotes what was entered — never
    a stack trace and never a silent default.
    """
    text = raw.strip()
    if not text:
        return _Magnitude()
    if len(text) > _MAGNITUDE_MAX_LEN:
        return _Magnitude(
            reason=f"{label} is too long (limit {_MAGNITUDE_MAX_LEN} characters) — enter a number."
        )
    if not _MAGNITUDE_RE.match(text):
        return _Magnitude(reason=f"{label} is not a number: {text!r}.")
    try:
        value = float(text)
    except (ValueError, OverflowError):  # pragma: no cover - the grammar already excludes these
        return _Magnitude(reason=f"{label} is not a number: {text!r}.")
    if not math.isfinite(value):  # pragma: no cover - "inf"/"nan" cannot match the grammar
        return _Magnitude(reason=f"{label} is not a finite number: {text!r}.")
    return _Magnitude(value=value)


def _reconcile_magnitudes(
    days_str: str, pct_str: str, days_locked: bool, pct_locked: bool, avg_rem: float
) -> tuple[float, float, bool, bool, tuple[str, ...]]:
    """Parse the two magnitudes and derive whichever the operator did not supply, using ``avg_rem``
    (days = pct/100 x avg ; pct = days/avg x 100). A field that was supplied (or flagged) is locked
    and used verbatim. Mirrors the client-side ``sra_risk.js`` so the JS-off / load path agrees.

    Returns ``(days, pct, days_locked, pct_locked, problems)``. **``problems`` is not advisory** —
    a caller that ignores it stores a magnitude the operator never entered (ADR-0313). An invalid
    field yields no value at all rather than a locked zero, so the caller's only options are to
    report or to refuse; it cannot accidentally proceed with a fabricated figure.
    """
    days_field = _parse_magnitude(days_str, label="Impact (working days)")
    pct_field = _parse_magnitude(pct_str, label="Impact (%)")
    problems = tuple(f.reason for f in (days_field, pct_field) if f.reason is not None)
    days = days_field.value
    pct = pct_field.value
    # An INVALID field is not "supplied": locking it would pin the very value we refused to read.
    dl = (days_locked and not days_field.is_invalid) or days is not None
    pl = (pct_locked and not pct_field.is_invalid) or pct is not None
    if avg_rem > 0:
        if days is not None and pct is None and not pct_field.is_invalid:
            pct = round(days / avg_rem * 100.0, 2)
        elif pct is not None and days is None and not days_field.is_invalid:
            days = round(pct / 100.0 * avg_rem, 2)
    return (days or 0.0), (pct or 0.0), dl, pl, problems


# ── SRA Excel round-trip templates (ADR-0211): export a fill-in workbook, reimport it ──────────
# Headers are the contract between the exported template and the importer. The importer matches a
# column by a case-insensitive substring of these labels, so the operator can reorder/rename
# lightly and re-imports still bind — while a missing figure is skipped and reported, never guessed.
_RR_HEADERS = (
    "Risk ID",
    "Risk name",
    "Probability %",
    "Impact (working days)",
    "Consequence (1-5)",
    "Affected UIDs (; separated)",
)


_TR_HEADERS = (
    "UID",
    "Task name",
    "Remaining (days)",
    "Risk Ranking Factor (0-5)",
    "Best-Case (days)",
    "Worst-Case (days)",
)


def _reference_tasks_table(sch: Schedule) -> Table:
    """A read-only UID → name → remaining-days reference sheet so the operator maps valid UIDs."""
    mpd = sch.calendar.working_minutes_per_day or 480
    rows: list[tuple[Cell, ...]] = []
    for t in non_summary(sch):
        rem = (
            t.remaining_duration_minutes
            if t.remaining_duration_minutes is not None
            else t.duration_minutes
        )
        rows.append((t.unique_id, t.name, round(rem / mpd, 1)))
    return Table(
        "Tasks (reference - do not edit)", ("UID", "Task name", "Remaining (days)"), tuple(rows)
    )


def _risk_register_template(st: SessionState, sch: Schedule) -> TableSet:
    """The risk-register fill-in template: the current register (or one example row) + a task
    reference sheet. Re-import via ``POST /sra/import/risk-register``."""
    names = sch.tasks_by_id
    rows: list[tuple[Cell, ...]] = []
    for r in st.sra_risks:
        rows.append(
            (
                r.id,
                r.name,
                round(r.probability * 100, 1),
                round(r.impact_days, 2),
                r.consequence_rating if r.consequence_rating is not None else "",
                "; ".join(str(u) for u in r.affected),
            )
        )
    if not rows:
        example_uid = next((t.unique_id for t in non_summary(sch)), 0)
        example_name = names[example_uid].name if example_uid in names else "some activity"
        rows.append(
            (
                "EXAMPLE (delete this row)",
                f"e.g. vendor delay to {example_name}",
                30,
                10,
                3,
                str(example_uid),
            )
        )
    return TableSet(
        "Risk Register Template",
        (Table("Risk Register", _RR_HEADERS, tuple(rows)), _reference_tasks_table(sch)),
    )


def _task_risk_template(st: SessionState, sch: Schedule) -> TableSet:
    """The per-task Best/Worst-Case + Risk-Ranking-Factor fill-in template, one row per activity,
    pre-filled with any current values. Re-import via ``POST /sra/import/task-risk``."""
    mpd = sch.calendar.working_minutes_per_day or 480

    def _days(minutes: int | None) -> Cell:
        return "" if minutes is None else round(minutes / mpd, 1)

    rows: list[tuple[Cell, ...]] = []
    for t in non_summary(sch):
        u = t.unique_id
        rem = (
            t.remaining_duration_minutes
            if t.remaining_duration_minutes is not None
            else t.duration_minutes
        )
        bc, wc = st.sra_bcwc.get(u, (None, None))
        rows.append(
            (
                u,
                t.name,
                round(rem / mpd, 1),
                st.sra_factors.get(u, ""),
                _days(bc),
                _days(wc),
            )
        )
    return TableSet("Task Risk Template", (Table("Task Risk Inputs", _TR_HEADERS, tuple(rows)),))


def _first_sheet_rows(sheets: dict[str, list[list[str]]], *prefer: str) -> list[list[str]]:
    """The rows of the first sheet whose name matches a preferred label (case-insensitive
    substring), else the first non-empty sheet."""
    for want in prefer:
        for name, rows in sheets.items():
            if want.lower() in name.lower() and rows:
                return rows
    for rows in sheets.values():
        if rows:
            return rows
    return []


def _header_columns(rows: list[list[str]], wanted: Sequence[str]) -> tuple[int, dict[str, int]]:
    """Find the header row (the first row that matches >=2 wanted labels) and map each wanted label
    to its column index by case-insensitive substring. Returns (header_row_index, {label: col})."""
    for i, row in enumerate(rows[:5]):
        cells = [c.strip().lower() for c in row]
        found: dict[str, int] = {}
        for label in wanted:
            key = label.split(" (")[0].strip().lower()  # match on the label before any "( … )"
            for col, cell in enumerate(cells):
                if cell and (key in cell or cell in key):
                    found[label] = col
                    break
        if len(found) >= 2:
            return i, found
    return -1, {}


def _cell(row: list[str], col: int | None) -> str:
    return row[col].strip() if col is not None and 0 <= col < len(row) else ""


def _import_risk_register(
    st: SessionState, sch: Schedule, sheets: dict[str, list[list[str]]]
) -> dict[str, object]:
    """Replace the session risk register from an uploaded template. Returns a summary
    (imported / skipped-empty / dropped-uids) — nothing is fabricated; unmatched UIDs are dropped
    and counted, a row with no name or no valid activity is skipped."""
    rows = _first_sheet_rows(sheets, "risk register", "register", "risk")
    hdr_i, cols = _header_columns(rows, _RR_HEADERS)
    if hdr_i < 0:
        return {
            "error": "could not find a Risk Register header row (need Risk name + Affected UIDs)"
        }
    c_id = cols.get("Risk ID")
    c_name = cols.get("Risk name")
    c_prob = cols.get("Probability %")
    c_days = cols.get("Impact (working days)")
    c_cons = cols.get("Consequence (1-5)")
    c_aff = cols.get("Affected UIDs (; separated)")
    imported: list[UnifiedRisk] = []
    skipped = dropped_uids = malformed = 0
    seq = 0
    for row in rows[hdr_i + 1 :]:
        name = _cell(row, c_name)
        rid_raw = _cell(row, c_id)
        # the exported seed row carries the "EXAMPLE (delete this row)" marker in the ID column
        # (its name is illustrative) — skip it whether or not the operator deleted it
        if rid_raw.lower().startswith("example") or name.lower().startswith("example"):
            continue
        aff_raw = _cell(row, c_aff)
        valid: list[int] = []
        for u in _parse_uid_list(aff_raw):
            task = sch.tasks_by_id.get(u)
            if task is not None and not task.is_summary and u not in valid:
                valid.append(u)
            else:
                dropped_uids += 1
        if not name or not valid:
            if name or aff_raw or _cell(row, c_days):
                skipped += 1
            continue
        avg_rem = _affected_avg_remaining_days(sch, valid)
        days, pct, dl, pl, problems = _reconcile_magnitudes(
            _cell(row, c_days), "", True, False, avg_rem
        )
        if problems:
            # ADR-0313: this function's own contract already promises "a missing figure is skipped
            # and reported, never guessed" — that promise was untrue for a MALFORMED figure, which
            # took the silent-zero path instead. Counted separately from `skipped` because
            # "unreadable" and "incomplete" are different things for the operator to go fix.
            malformed += 1
            continue
        prob = _clamp_float(_cell(row, c_prob) or "0", 0.0, 1.0, 0.0, scale=0.01)
        cons_raw = _cell(row, c_cons)
        cons = min(5, max(1, int(float(cons_raw)))) if _is_number(cons_raw) else None
        seq += 1
        rid = rid_raw or f"R{seq}"
        imported.append(
            UnifiedRisk(
                id=rid,
                name=name,
                probability=prob,
                affected=tuple(valid),
                impact_days=days,
                impact_pct=pct,
                days_locked=dl,
                pct_locked=pl,
                consequence_rating=cons,
            )
        )
    st.sra_risks = imported
    st.sra_use_risk_register = bool(imported)
    return {
        "imported": len(imported),
        "skipped": skipped,
        "dropped_uids": dropped_uids,
        "malformed": malformed,
    }


def _import_task_risk(
    st: SessionState, sch: Schedule, sheets: dict[str, list[list[str]]]
) -> dict[str, object]:
    """Apply per-task Risk Ranking Factors and Best/Worst-Case durations from an uploaded template.
    Days are converted to working minutes via the schedule calendar; unknown UIDs are dropped and
    counted. A BC/WC pair only lands when BOTH cells are present (an incomplete pair is skipped)."""
    rows = _first_sheet_rows(sheets, "task risk", "task", "risk inputs")
    hdr_i, cols = _header_columns(rows, _TR_HEADERS)
    if hdr_i < 0:
        return {"error": "could not find a Task Risk header row (need UID + a factor or duration)"}
    mpd = sch.calendar.working_minutes_per_day or 480
    c_uid = cols.get("UID")
    c_fac = cols.get("Risk Ranking Factor (0-5)")
    c_bc = cols.get("Best-Case (days)")
    c_wc = cols.get("Worst-Case (days)")
    factors = dropped = bcwc = 0
    for row in rows[hdr_i + 1 :]:
        uid_raw = _cell(row, c_uid)
        if not uid_raw or not _is_number(uid_raw):
            continue
        uid = int(float(uid_raw))
        task = sch.tasks_by_id.get(uid)
        if task is None or task.is_summary:
            dropped += 1
            continue
        fac_raw = _cell(row, c_fac)
        if _is_number(fac_raw):
            st.sra_factors[uid] = min(5, max(0, int(float(fac_raw))))
            factors += 1
        bc_raw, wc_raw = _cell(row, c_bc), _cell(row, c_wc)
        if _is_number(bc_raw) and _is_number(wc_raw):
            bc_min = round(float(bc_raw) * mpd)
            wc_min = round(float(wc_raw) * mpd)
            if bc_min <= wc_min:  # BestCase must not exceed WorstCase (Law 2: no inverted range)
                st.sra_bcwc[uid] = (bc_min, wc_min)
                bcwc += 1
    return {"factors": factors, "bcwc": bcwc, "dropped_uids": dropped}


def _is_number(text: str) -> bool:
    try:
        float(text.replace("%", "").strip())
        return True
    except (ValueError, AttributeError):
        return False


def _jcl_config_from_state(st: SessionState) -> JCLConfig:
    """The session's JCL settings as the engine's frozen config (ADR-0269)."""
    target: dt.date | None = None
    if st.jcl_target_date:
        with contextlib.suppress(ValueError):
            target = dt.date.fromisoformat(st.jcl_target_date)
    return JCLConfig(
        target_date=target,
        target_cost=st.jcl_target_cost,
        td_share=st.jcl_td_share,
        cost_low=st.jcl_cost_low,
        cost_ml=st.jcl_cost_ml,
        cost_high=st.jcl_cost_high,
        confidence=st.jcl_confidence,
    )


def _jcl_data(sch: Schedule, result: JCLResult) -> dict[str, object]:
    """The JCL run payload for ``sra_jcl.js`` — the joint statement, the football-scatter
    sample, the frontier, and the cost marginal (dates realigned like the SSI result)."""
    names = sch.tasks_by_id
    focus = (
        names[result.target_uid].name
        if result.target_uid is not None and result.target_uid in names
        else "Project finish"
    )
    pct = 100.0
    return {
        "target_uid": result.target_uid,
        "focus_name": focus,
        "iterations": result.iterations,
        "sampling": result.sampling,
        "deterministic": {
            "date": result.deterministic_finish_date,
            "eac": result.deterministic_eac,
        },
        "targets": {
            "date": result.target_date,
            "cost": result.target_cost,
            "confidence": round(result.confidence * pct, 1),
        },
        "levels": {
            "scl": round(result.scl * pct, 1),
            "ccl": round(result.ccl * pct, 1),
            "jcl": round(result.jcl * pct, 1),
        },
        "quadrants": {
            "both": round(result.q_both * pct, 1),
            "date_only": round(result.q_date_only * pct, 1),
            "cost_only": round(result.q_cost_only * pct, 1),
            "neither": round(result.q_neither * pct, 1),
        },
        "finish_percentiles": [
            {"label": "P10", "date": result.finish_p10_date},
            {"label": "P50", "date": result.finish_p50_date},
            {"label": "P80", "date": result.finish_p80_date},
            {"label": "P90", "date": result.finish_p90_date},
        ],
        "cost_percentiles": [
            {"label": "P10", "value": result.cost_p10},
            {"label": "P50", "value": result.cost_p50},
            {"label": "P80", "value": result.cost_p80},
            {"label": "P90", "value": result.cost_p90},
        ],
        "cost_mean": result.cost_mean,
        "cost_std": result.cost_std,
        "cost_min": result.cost_min,
        "cost_max": result.cost_max,
        "points": [[d, c] for d, c in result.points],
        "frontier": [[d, c] for d, c in result.frontier],
        "cost_cdf": [[c, p] for c, p in result.cost_cdf],
        "provenance": {
            "sunk": result.sunk_total,
            "remaining_ti": result.remaining_ti_total,
            "remaining_td": result.remaining_td_total,
            "completed": result.completed_count,
            "incomplete_costed": result.incomplete_costed_count,
            "actuals_assumed": result.actuals_assumed_count,
            "td_share_pct": round(result.td_share * pct, 1),
            "cost_uncertainty_on": result.cost_uncertainty_on,
        },
        "correlation_matrix": {
            "applied": result.correlation_matrix_applied,
            "repaired": result.correlation_matrix_repaired,
            "min_eigenvalue": round(result.correlation_min_eigenvalue, 4),
            "frobenius_distance": round(result.correlation_frobenius_distance, 4),
        },
    }


def _jcl_export_tables(result: JCLResult) -> tuple[Table, ...]:
    """The JCL sheets appended to the SRA Excel hand-out when the file is cost-loaded
    (ADR-0269): the headline joint statement + provenance, the iso-confidence frontier, and
    the joint sample behind the football scatter. Every figure is the engine's own."""
    pct = 100.0
    headline_rows: tuple[tuple[Cell, ...], ...] = (
        ("Iterations", result.iterations),
        (
            "Focus event UID",
            result.target_uid if result.target_uid is not None else "project finish",
        ),
        ("Deterministic finish (all-ML)", result.deterministic_finish_date),
        ("Deterministic EAC = AC + (BAC - EV)", result.deterministic_eac),
        ("Target date", result.target_date),
        ("Target cost", result.target_cost),
        ("SCL - P(finish on/before target date) %", round(result.scl * pct, 1)),
        ("CCL - P(EAC at/below target cost) %", round(result.ccl * pct, 1)),
        ("JCL - P(both) %", round(result.jcl * pct, 1)),
        ("Quadrant: on time AND on cost %", round(result.q_both * pct, 1)),
        ("Quadrant: on time, over cost %", round(result.q_date_only * pct, 1)),
        ("Quadrant: late, on cost %", round(result.q_cost_only * pct, 1)),
        ("Quadrant: late AND over cost %", round(result.q_neither * pct, 1)),
        ("EAC P10", result.cost_p10),
        ("EAC P50", result.cost_p50),
        ("EAC P80", result.cost_p80),
        ("EAC P90", result.cost_p90),
        ("EAC mean", result.cost_mean),
        ("EAC std deviation", result.cost_std),
        ("Sunk (actuals + completed finals)", result.sunk_total),
        (
            "Open tasks with no recorded actual (spent assumed at budget)",
            result.actuals_assumed_count,
        ),
        ("Remaining budget - time-independent", result.remaining_ti_total),
        ("Remaining budget - time-dependent", result.remaining_td_total),
        ("Time-dependent share (tau) %", round(result.td_share * pct, 1)),
        (
            "Cost-estimating uncertainty",
            "on" if result.cost_uncertainty_on else "off (duration-driven cost only)",
        ),
    )
    headline = Table("JCL - joint cost & schedule confidence", ("Measure", "Value"), headline_rows)
    frontier = Table(
        f"JCL frontier (P{round(result.confidence * pct):g})",
        ("Finish on/before", "Minimum EAC target achieving the confidence jointly"),
        tuple((d, c) for d, c in result.frontier),
    )
    sample = Table(
        "JCL joint sample",
        ("Iteration finish date", "Iteration EAC"),
        tuple((d, c) for d, c in result.points),
    )
    return (headline, frontier, sample)


def register_sra(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _EXPORT_MEDIA = kit.export_media
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    @app.get("/sra", response_class=HTMLResponse)
    def sra_view(file: str = Query("")) -> HTMLResponse:
        st = session()
        # operator picks which loaded file the SRA runs against; persist it so the simulation API
        # and the server-rendered override/risk tables all target the same schedule.
        if file.strip() and file.strip() in st.schedules:
            st.sra_file = file.strip()
        if not st.schedules:
            return _page(
                st,
                "Risk Analysis (SRA)",
                "<div class=panel>Load a schedule to run the Schedule Risk Analysis "
                "(Monte-Carlo).</div>",
            )
        # Render the controls + empty chart hosts IMMEDIATELY — the simulation (1000x CPM) is run
        # only when sra.js fetches /api/sra, never on page load (a synchronous run here would hang
        # the page on a large schedule, the prior Risks/Briefing bug).
        return _page(st, "Risk Analysis (SRA)", _what_could_go_wrong_header(st) + _sra_body(st))

    @app.post("/sra/risk")
    def sra_risk(
        low: str = Form(""),
        ml: str = Form(""),
        high: str = Form(""),
        uid: str = Form(""),
        opt_days: str = Form(""),
        ml_days: str = Form(""),
        pess_days: str = Form(""),
        remove: str = Form(""),
        clear: str = Form(""),
    ) -> RedirectResponse:
        """Persist the analyst's SRA risk inputs on the session, then redirect back to /sra.

        Handles three independent operations (any combination per request): the global triangular
        percentages (entered as 90/100/110 → stored as fractions, clamped + ordered), a per-activity
        3-point override (days → working minutes via the schedule calendar; ignored for an unknown /
        summary uid), and override removal (``remove`` a single uid / ``clear`` all)."""
        st = session()
        # global low/ml/high (percent inputs → fractions); only update on a non-blank value
        lo, mid, hi = st.sra_low, st.sra_ml, st.sra_high
        if low.strip():
            lo = _clamp_float(low, 0.05, 1.0, lo, scale=0.01)
        if ml.strip():
            mid = _clamp_float(ml, 0.5, 1.5, mid, scale=0.01)
        if high.strip():
            hi = _clamp_float(high, 1.0, 3.0, hi, scale=0.01)
        # coerce to low <= ml <= high (the triangular a <= m <= b)
        mid = max(lo, mid)
        hi = max(mid, hi)
        st.sra_low, st.sra_ml, st.sra_high = lo, mid, hi
        # per-activity override removal / clear
        if clear.strip():
            st.sra_overrides.clear()
        rm = _parse_uid(remove)
        if rm is not None:
            st.sra_overrides.pop(rm, None)
        # per-activity 3-point override (days → working minutes), only for a real non-summary task
        add_uid = _parse_uid(uid)
        if add_uid is not None and (opt_days.strip() or ml_days.strip() or pess_days.strip()):
            chosen = _sra_selected(st)
            if chosen is not None:
                _, sch, _cpm = chosen
                task = sch.tasks_by_id.get(add_uid)
                if task is not None and not task.is_summary:
                    # A supplied field that is not a finite, non-negative number is REFUSED by
                    # name — the old path parsed it to 0.0 and stored a (0, 0, 0) override, a
                    # zero-duration point mass the operator never entered (WP7, ADR-0469;
                    # ADR-0313's rule). Blank fields keep the order coercion below.
                    entered = (
                        ("Optimistic", opt_days),
                        ("Most likely", ml_days),
                        ("Pessimistic", pess_days),
                    )
                    bad = [
                        f"{label} {raw.strip()!r}"
                        for label, raw in entered
                        if raw.strip() and _to_float(raw, -1.0) < 0
                    ]
                    if bad:
                        st.sra_import_msg = (
                            "3-point override not stored — not a non-negative number: "
                            + ", ".join(bad)
                            + "."
                        )
                        st.sra_import_is_error = True
                        return RedirectResponse(url="/sra", status_code=303)
                    per_day = sch.calendar.working_minutes_per_day or 1
                    o = max(0, round(_to_float(opt_days, 0.0) * per_day))
                    m = max(0, round(_to_float(ml_days, 0.0) * per_day))
                    p = max(0, round(_to_float(pess_days, 0.0) * per_day))
                    m = max(o, m)  # keep opt <= ml <= pess
                    p = max(m, p)
                    st.sra_overrides[add_uid] = (o, m, p)
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/risk-register")
    def sra_risk_register(
        action: str = Form("add"),
        rid: str = Form(""),
        name: str = Form(""),
        prob: str = Form(""),
        affected: str = Form(""),
        impact_days: str = Form(""),
        impact_pct: str = Form(""),
        days_locked: str = Form(""),
        pct_locked: str = Form(""),
        consequence: str = Form(""),
    ) -> RedirectResponse:
        """Maintain the UNIFIED risk register (entered ONCE; feeds both SRA models), then redirect.

        A risk = a name, a probability (% it occurs), an ``affected`` UID list, and BOTH magnitudes of
        the same event: an additive ``impact_days`` (the SSI model) and a multiplicative ``impact_pct``
        uplift (the legacy model). The operator types one; the other is auto-derived (client-side, and
        mirrored here for the JS-off / load path) from the affected tasks' average remaining duration;
        a supplied field is locked and used verbatim for that model. ``action`` is add / remove /
        clear. Unknown / summary UIDs are dropped; a risk mapping to no real activity is ignored."""
        st = session()
        if action == "clear":
            st.sra_risks.clear()
            return RedirectResponse(url="/sra", status_code=303)
        if action == "remove":
            st.sra_risks = [r for r in st.sra_risks if r.id != rid.strip()]
            return RedirectResponse(url="/sra", status_code=303)
        label = name.strip()
        chosen = _sra_selected(st)
        sch = chosen[1] if chosen is not None else None
        valid: list[int] = []
        if sch is not None:
            for u in _parse_uid_list(affected):
                task = sch.tasks_by_id.get(u)
                if task is not None and not task.is_summary and u not in valid:
                    valid.append(u)
        if label and valid:
            avg_rem = _affected_avg_remaining_days(sch, valid)
            days, pct, dl, pl, problems = _reconcile_magnitudes(
                impact_days,
                impact_pct,
                days_locked.strip() in ("1", "on", "true"),
                pct_locked.strip() in ("1", "on", "true"),
                avg_rem,
            )
            if problems:
                # ADR-0313: refuse the row rather than store a magnitude the operator never
                # entered. The register is a forensic input; a silently-zeroed impact is worse
                # than a rejected form, because nothing downstream can tell the two apart.
                st.sra_import_msg = "Risk not added — " + " ".join(problems)
                st.sra_import_is_error = True
                return RedirectResponse(url="/sra", status_code=303)
            p = _clamp_float(prob, 0.0, 1.0, 0.0, scale=0.01)
            cons = int(consequence) if _decimal_digits(consequence.strip()) else None
            st.sra_risk_seq += 1
            st.sra_risks.append(
                UnifiedRisk(
                    id=f"R{st.sra_risk_seq}",
                    name=label,
                    probability=p,
                    affected=tuple(valid),
                    impact_days=days,
                    impact_pct=pct,
                    days_locked=dl,
                    pct_locked=pl,
                    consequence_rating=min(5, max(1, cons)) if cons is not None else None,
                )
            )
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/branch")
    def sra_branch(
        action: str = Form("add"),
        bid: str = Form(""),
        name: str = Form(""),
        prob: str = Form(""),
        after_uid: str = Form(""),
        before_uid: str = Form(""),
        low: str = Form(""),
        ml: str = Form(""),
        high: str = Form(""),
    ) -> RedirectResponse:
        """Maintain the probabilistic-branch list (ADR-0273, Hulett #8): a rework fragnet inserted
        onto the FS tie ``after_uid -> before_uid`` in ``prob``% of SSI iterations, delaying
        everything downstream by its sampled 3-point duration → a bi-modal finish. ``action`` is
        add / remove / clear; durations are entered in working DAYS and stored in minutes. Endpoints
        must be distinct non-summary activities of the selected schedule; a branch whose FS tie is
        absent is accepted but reported inert after the run (never silently dropped)."""
        st = session()
        if action == "clear":
            st.sra_branches.clear()
            return RedirectResponse(url="/sra", status_code=303)
        if action == "remove":
            st.sra_branches = [b for b in st.sra_branches if b.id != bid.strip()]
            return RedirectResponse(url="/sra", status_code=303)
        chosen = _sra_selected(st)
        sch = chosen[1] if chosen is not None else None
        # _parse_uid, never int() behind an lstrip("-") guard: "--5" passed that guard and
        # int("--5") answered 500 (WP7, ADR-0469 — the L5 defect on a second route)
        a = _parse_uid(after_uid)
        b = _parse_uid(before_uid)
        label = name.strip()
        ok = (
            sch is not None
            and a is not None
            and b is not None
            and a != b
            and a in sch.tasks_by_id
            and b in sch.tasks_by_id
            and not sch.tasks_by_id[a].is_summary
            and not sch.tasks_by_id[b].is_summary
        )
        if label and ok and sch is not None and a is not None and b is not None:
            mpd = sch.calendar.working_minutes_per_day or 480
            p = _clamp_float(prob, 0.0, 1.0, 0.0, scale=0.01)
            lo = max(0, round(_clamp_float(low, 0.0, 1_000_000.0, 0.0) * mpd))
            mid = max(lo, round(_clamp_float(ml, 0.0, 1_000_000.0, 0.0) * mpd))
            hi = max(mid, round(_clamp_float(high, 0.0, 1_000_000.0, 0.0) * mpd))
            st.sra_branch_seq += 1
            st.sra_branches.append(
                ProbabilisticBranch(
                    id=f"B{st.sra_branch_seq}",
                    name=label,
                    probability=p,
                    after_uid=a,
                    before_uid=b,
                    low=lo,
                    ml=mid,
                    high=hi,
                )
            )
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/conditional")
    def sra_conditional(
        action: str = Form("add"),
        cid: str = Form(""),
        name: str = Form(""),
        monitor_uid: str = Form(""),
        metric: str = Form("duration"),
        threshold: str = Form(""),
        trip_when: str = Form("at_or_above"),
        a_after: str = Form(""),
        a_before: str = Form(""),
        a_low: str = Form(""),
        a_ml: str = Form(""),
        a_high: str = Form(""),
        b_after: str = Form(""),
        b_before: str = Form(""),
        b_low: str = Form(""),
        b_ml: str = Form(""),
        b_high: str = Form(""),
    ) -> RedirectResponse:
        """Maintain the conditional-branch list (ADR-0274, Hulett #9): a contingency switch that,
        each SSI iteration, tests a monitored activity and executes the primary Plan A (condition not
        tripped) or the contingency Plan B (tripped) — reporting which plan wins how often. ``metric``
        is ``duration`` (the monitor's sampled duration) or ``finish`` (its pre-contingency early
        finish, read via a probe solve); ``threshold`` is entered in working DAYS; ``trip_when`` is
        ``at_or_above`` (fall to B when the monitor runs late/long) or ``below``. Each plan is a
        fragnet on an FS tie ``after -> before`` with a 3-point rework duration (working days). The
        monitor and both plan endpoints must be distinct non-summary activities of the selected
        schedule; a plan whose FS tie is absent is accepted but the conditional is reported inert
        after the run (never silently dropped)."""
        st = session()
        if action == "clear":
            st.sra_conditionals.clear()
            return RedirectResponse(url="/sra", status_code=303)
        if action == "remove":
            st.sra_conditionals = [c for c in st.sra_conditionals if c.id != cid.strip()]
            return RedirectResponse(url="/sra", status_code=303)
        chosen = _sra_selected(st)
        sch = chosen[1] if chosen is not None else None
        tb = sch.tasks_by_id if sch is not None else {}

        def _valid(u: int | None) -> bool:
            # the monitor and plan endpoints must be SCHEDULED activities: non-summary AND active
            # (is_active) — the set the engine augments/times over. An inactive task would otherwise
            # be accepted here yet crash / silently mis-switch the run (audit M1).
            return u is not None and u in tb and not tb[u].is_summary and tb[u].is_active

        def _uid(raw: str) -> int | None:
            # int() directly (not isdigit(), which admits values int() rejects — '--5', '²', … —
            # and would 500 the endpoint); a clean parse or None (audit L5).
            try:
                return int(raw.strip())
            except ValueError:
                return None

        mon, aa, ab, ba, bb = (
            _uid(monitor_uid),
            _uid(a_after),
            _uid(a_before),
            _uid(b_after),
            _uid(b_before),
        )
        label = name.strip()
        ok = (
            sch is not None
            and label != ""
            and metric in ("duration", "finish")
            and trip_when in ("at_or_above", "below")
            and all(_valid(u) for u in (mon, aa, ab, ba, bb))
            and aa != ab
            and ba != bb
        )
        if (
            ok
            and sch is not None
            and mon is not None
            and aa is not None
            and ab is not None
            and ba is not None
            and bb is not None
        ):
            mpd = sch.calendar.working_minutes_per_day or 480

            def _dur(low: str, ml: str, high: str) -> tuple[int, int, int]:
                lo = max(0, round(_clamp_float(low, 0.0, 1_000_000.0, 0.0) * mpd))
                mid = max(lo, round(_clamp_float(ml, 0.0, 1_000_000.0, 0.0) * mpd))
                hi = max(mid, round(_clamp_float(high, 0.0, 1_000_000.0, 0.0) * mpd))
                return lo, mid, hi

            la, ma, ha = _dur(a_low, a_ml, a_high)
            lb, mb, hb = _dur(b_low, b_ml, b_high)
            thr = max(0, round(_clamp_float(threshold, 0.0, 10_000_000.0, 0.0) * mpd))
            st.sra_conditional_seq += 1
            st.sra_conditionals.append(
                ConditionalBranch(
                    id=f"C{st.sra_conditional_seq}",
                    name=label,
                    monitor_uid=mon,
                    metric=metric,
                    threshold_minutes=thr,
                    plan_a=BranchPlan(
                        after_uid=aa, before_uid=ab, low=la, ml=ma, high=ha, name="Plan A"
                    ),
                    plan_b=BranchPlan(
                        after_uid=ba, before_uid=bb, low=lb, ml=mb, high=hb, name="Plan B"
                    ),
                    trip_when=trip_when,
                )
            )
        return RedirectResponse(url="/sra", status_code=303)

    @app.get("/api/sra")
    def sra_json(
        iterations: int = Query(1000), distribution: str = Query("triangular")
    ) -> JSONResponse:
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, cpm = chosen
        iters = max(100, min(10000, iterations))
        dist = "pert" if distribution == "pert" else "triangular"
        config = SRAConfig(
            iterations=iters,
            auto_low=st.sra_low,
            auto_most_likely=st.sra_ml,
            auto_high=st.sra_high,
            distribution=dist,
        )
        # The Risk Ranking Factors + Best/Worst-Case durations are entered ONCE (the SSI grid) and
        # apply to BOTH models: here they become this legacy run's per-activity 3-point overrides
        # (BestCase, MostLikely=remaining, WorstCase minutes -> optimistic/most_likely/pessimistic).
        # An explicit legacy per-activity override still wins; tasks with neither use the global
        # triangular. compute_sra/RiskEvent are untouched — only the inputs we hand it are shared.
        overrides = {
            u: ActivityRisk(u, o, m, p)
            for u, (o, m, p) in _ssi_three_point(st, sch).items()
            if u in sch.tasks_by_id and o <= m <= p  # skip any inverted manual BC/WC triple
        }
        overrides.update(
            {
                u: ActivityRisk(u, o, m, p)
                for u, (o, m, p) in st.sra_overrides.items()
                if u in sch.tasks_by_id and o <= m <= p
            }
        )
        # never 500 on the simulation — surface the engine message as a 422 instead. A large schedule
        # runs the 1000x CPM Monte-Carlo in a worker process so a concurrent request (e.g. Ask-the-AI)
        # isn't starved while it computes; the result is byte-identical to an in-process run.
        # The seeded run is a pure function of the four inputs handed over here, so the session
        # memoizes it per input set (single-flight): every load of /sra re-ran the identical
        # thousand solves before (ADR-0474's latency follow-up).
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        risks = _risk_events(st)
        try:
            result = st.sra_result(
                sch,
                config,
                overrides,
                risks,
                lambda: run_maybe_offloaded(
                    heavy, compute_sra, sch, config=config, overrides=overrides, risks=risks
                ),
            )
        except Exception as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return JSONResponse(_sra_data(st, sch, cpm, result))

    # --- SSI Schedule Risk & Opportunity Analysis (ADR-0123) -------------------------------
    @app.post("/sra/ssi-run-config")
    def ssi_run_config(
        focus_uid: str = Form(""),
        occurrence_mode: str = Form("random_each"),
        correlation: float = Form(0.0),
        use_risks: str = Form(""),
        sampling: str = Form("mc"),
        lhs_centered: str = Form(""),
    ) -> RedirectResponse:
        st = session()
        st.sra_focus_uid = int(focus_uid) if _decimal_digits(focus_uid.strip()) else None
        st.sra_occurrence_mode = (
            "exact_overall" if occurrence_mode == "exact_overall" else "random_each"
        )
        st.sra_correlation = min(1.0, max(0.0, correlation))
        st.sra_use_risk_register = use_risks in ("on", "true", "1")
        st.sra_sampling = "lhs" if sampling == "lhs" else "mc"
        st.sra_lhs_centered = lhs_centered in ("on", "true", "1")
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/correlation-matrix")
    def sra_correlation_matrix(
        action: str = Form("add-pair"),
        uid_a: str = Form(""),
        uid_b: str = Form(""),
        rho: str = Form(""),
        uids: str = Form(""),
        group_rho: str = Form(""),
    ) -> RedirectResponse:
        """Maintain the correlation-matrix inputs (ADR-0270): ``add-pair`` (uid_a, uid_b, rho),
        ``add-group`` (a shared-driver block of uids at one rho), or ``clear``, then redirect to
        /sra. rho is clamped to [-1, 1] (negatives ARE allowed, unlike the [0,1] blanket); an
        unknown/summary uid is dropped; a pair needs two distinct valid uids and a group >= 2."""
        st = session()
        if action == "clear":
            st.sra_corr_pairs = ()
            st.sra_corr_groups = ()
            return RedirectResponse(url="/sra", status_code=303)
        chosen = _sra_selected(st)
        sch = chosen[1] if chosen is not None else None

        def _valid(uid: int) -> bool:
            if sch is None:
                return False
            task = sch.tasks_by_id.get(uid)
            return task is not None and not task.is_summary

        if action == "add-pair":
            a, b = _parse_uid(uid_a), _parse_uid(uid_b)
            if a is not None and b is not None and a != b and _valid(a) and _valid(b):
                r = _clamp_float(rho, -1.0, 1.0, 0.0)
                st.sra_corr_pairs = (*st.sra_corr_pairs, (a, b, r))
        elif action == "add-group":
            members = tuple(dict.fromkeys(u for u in _parse_uid_list(uids) if _valid(u)))
            if len(members) >= 2:
                r = _clamp_float(group_rho, -1.0, 1.0, 0.0)
                st.sra_corr_groups = (*st.sra_corr_groups, (members, r))
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/factor-table")
    def ssi_factor_table(
        sub1: float = Form(50.0),
        add1: float = Form(10.0),
        sub2: float = Form(40.0),
        add2: float = Form(20.0),
        sub3: float = Form(30.0),
        add3: float = Form(30.0),
        sub4: float = Form(20.0),
        add4: float = Form(40.0),
        sub5: float = Form(10.0),
        add5: float = Form(50.0),
    ) -> RedirectResponse:
        st = session()
        raw = ((1, sub1, add1), (2, sub2, add2), (3, sub3, add3), (4, sub4, add4), (5, sub5, add5))
        st.sra_factor_rows = tuple(
            (f, min(100.0, max(0.0, s)), min(300.0, max(0.0, a))) for f, s, a in raw
        )
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/factor")
    def ssi_set_factor(uids: str = Form(""), factor: int = Form(3)) -> RedirectResponse:
        st = session()
        f = min(5, max(0, factor))  # factor 0 is valid = no Best/Worst uncertainty
        for tok in re.split(r"[,\s]+", uids.strip()):
            if _decimal_digits(tok):
                st.sra_factors[int(tok)] = f
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/load-from-schedule")
    def sra_load_from_schedule() -> RedirectResponse:
        """Seed the SSI grid from the SCHEDULE'S OWN stored SRA fields (ADR-0356) — the values
        SSI itself reads. Replaces the session's factors + Best/Worst pairs wholesale, so the
        run analyzes what the file says instead of whatever a stale setup replayed."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            st.sra_import_msg = "Load a schedule before loading its stored SRA inputs."
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        _key, sch, _cpm = chosen
        factors, bcwc = _file_stored_sra_inputs(sch)
        stored_risks = _file_stored_risks(sch)
        if not factors and not bcwc and not stored_risks:
            st.sra_import_msg = (
                "This schedule carries no stored SRA fields ('SRA Risk Ranking Factors' / "
                "Best/Worst Case Duration / SSI SRA Risk fields) — nothing to load."
            )
            st.sra_import_is_error = True
        else:
            st.sra_factors = factors
            st.sra_bcwc = bcwc
            # ADR-0360: the register rides along — SSI reads its risks off these same fields,
            # so loading factors without them reproduced the input mismatch by another door.
            # A file with NO stored risk fields leaves the operator's register untouched.
            risk_note = ""
            if stored_risks:
                st.sra_risks = stored_risks
                risk_note = f" and {len(stored_risks)} register risk(s)"
            st.sra_import_msg = (
                f"Loaded the schedule's own stored SRA inputs: {len(factors)} Risk Ranking "
                f"Factor(s), {len(bcwc)} Best/Worst Case pair(s){risk_note} "
                "(incomplete activities)."
            )
            st.sra_import_is_error = False
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/auto-calc")
    def ssi_auto_calc(scope: str = Form("all"), uids: str = Form("")) -> RedirectResponse:
        st = session()
        chosen = _sra_selected(st)
        if chosen is not None:
            _key, sch, _cpm = chosen
            tbl = RiskFactorTable(rows=st.sra_factor_rows)
            want: set[int] | None = None
            if scope == "selected":
                want = {int(t) for t in re.split(r"[,\s]+", uids.strip()) if _decimal_digits(t)}
            for t in non_summary(sch):
                u = t.unique_id
                if u not in st.sra_factors or (want is not None and u not in want):
                    continue
                # a completed activity gets no Best/Worst spread (ADR-0307) — the engine holds it
                # at a point mass, so auto-calc must not leave a range the run will not use. Drop
                # any stale entry (calculated before completion, or restored from a setup) rather
                # than merely skipping the recalculation (ADR-0308).
                if _is_completed(t):
                    st.sra_bcwc.pop(u, None)
                    continue
                rem = (
                    t.remaining_duration_minutes
                    if t.remaining_duration_minutes is not None
                    else t.duration_minutes
                )
                bc, _ml, wc = factor_to_bc_wc(rem, st.sra_factors[u], tbl)
                st.sra_bcwc[u] = (bc, wc)
        return RedirectResponse(url="/sra", status_code=303)

    def _sra_reuse_key(st: SessionState, key: str) -> tuple[object, ...]:
        """The full resolved-input identity of an SSI run / OAT sweep (ADR-0360 export reuse).

        Compared by equality, never hashed. Any input change — a factor, a Best/Worst pair, a
        register row, the focus, the sampler, the correlation spec, the factor table, the
        session SCOPE, or the schedule bytes themselves (``content_hashes``) — changes the
        tuple, so a cached result can never be served across an input edit or a re-uploaded
        file of the same name.

        The scope signature is load-bearing and was MISSING (SRA-EXPORT-STALE-SCOPE, audit
        2026-08-16). The SRA does not run on the raw file: ``_sra_selected`` returns
        ``analysis.scoped``, so the active group/filter is a real input to the cached run.
        ``content_hashes`` cannot stand in for it — that hashes the FILE, which a filter does
        not touch. Observed pre-fix: with ``scope_signature()`` moving from ``A=1`` to
        ``F=(('name', [...]))A=1`` the key was unchanged and ``/export/{fmt}/sra`` handed back
        the object cached under the previous scope."""
        return (
            key,
            st.content_hashes.get(key),
            st.scope_signature(),
            st.sra_focus_uid,
            st.sra_use_risk_register,
            st.sra_occurrence_mode,
            st.sra_correlation,
            _correlation_spec(st),
            st.sra_sampling,
            st.sra_lhs_centered,
            st.sra_factor_rows,
            tuple(sorted(st.sra_factors.items())),
            tuple(sorted(st.sra_bcwc.items())),
            tuple(sorted(st.sra_overrides.items())),
            (st.sra_low, st.sra_ml, st.sra_high),
            tuple(st.sra_risks),
            tuple(st.sra_branches),
            tuple(st.sra_conditionals),
        )

    @app.get("/api/sra/ssi")
    def sra_ssi_json(
        iterations: int = Query(1000), distribution: str = Query("triangular")
    ) -> JSONResponse:
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, _cpm = chosen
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
        # offload the heavy Monte-Carlo to a worker process on big schedules (keeps the server
        # responsive for a concurrent Ask-the-AI call); byte-identical to an in-process run
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        try:
            result = run_maybe_offloaded(
                heavy,
                compute_sra_ssi,
                sch,
                config=cfg,
                three_point=_ssi_three_point(st, sch),
                risks=_schedule_risks(st),
                branches=_schedule_branches(st),
                conditionals=_schedule_conditionals(st),
            )
        except Exception as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        # cache this run's per-activity Criticality Index (ADR-0272) so the SSI grid Gantt can tint
        # its bars by "how often critical" — the grid is a separate fetch, so it reads the last run.
        st.sra_criticality = {int(u): ci for u, ci in result.criticality}
        st.sra_criticality_iters = result.iterations
        # ADR-0360: remember the run under its full input identity so ⤓ EXCEL exports THIS
        # result instead of re-running the model for minutes on click.
        st.sra_run_cache = (_sra_reuse_key(st, _key), result)
        return JSONResponse(_ssi_data(sch, result))

    @app.post("/sra/jcl-config")
    def sra_jcl_config(
        target_date: str = Form(""),
        target_cost: str = Form(""),
        td_share: str = Form(""),
        cost_low: str = Form(""),
        cost_ml: str = Form(""),
        cost_high: str = Form(""),
        confidence: str = Form(""),
        reset: str = Form(""),
    ) -> RedirectResponse:
        """Persist the JCL settings (ADR-0269) on the session, then redirect back to /sra.

        Blank targets mean "use the run's deterministic finish / EAC" (stored ``None``);
        percent inputs are scaled to fractions, clamped, and order-coerced (low <= ml <=
        high); an unparseable target date leaves the stored value unchanged; ``reset``
        restores every default."""
        st = session()
        if reset.strip():
            st.jcl_target_date = None
            st.jcl_target_cost = None
            st.jcl_td_share = 1.0
            st.jcl_cost_low = st.jcl_cost_ml = st.jcl_cost_high = 1.0
            st.jcl_confidence = 0.70
            return RedirectResponse(url="/sra", status_code=303)
        raw_date = target_date.strip()
        if raw_date:
            with contextlib.suppress(ValueError):
                st.jcl_target_date = dt.date.fromisoformat(raw_date).isoformat()
        else:
            st.jcl_target_date = None
        raw_cost = target_cost.strip()
        if raw_cost:
            with contextlib.suppress(ValueError):
                parsed_cost = float(raw_cost)
                # audit L2's boundary rule, at the one site that bypassed _to_float: inf/nan
                # parse cleanly and would become the JCL cost target (WP7, ADR-0469)
                if math.isfinite(parsed_cost):
                    st.jcl_target_cost = parsed_cost
        else:
            st.jcl_target_cost = None
        if td_share.strip():
            st.jcl_td_share = _clamp_float(td_share, 0.0, 1.0, st.jcl_td_share, scale=0.01)
        lo, mid, hi = st.jcl_cost_low, st.jcl_cost_ml, st.jcl_cost_high
        if cost_low.strip():
            lo = _clamp_float(cost_low, 0.1, 1.5, lo, scale=0.01)
        if cost_ml.strip():
            mid = _clamp_float(cost_ml, 0.5, 1.5, mid, scale=0.01)
        if cost_high.strip():
            hi = _clamp_float(cost_high, 1.0, 3.0, hi, scale=0.01)
        mid = max(lo, mid)
        hi = max(mid, hi)
        st.jcl_cost_low, st.jcl_cost_ml, st.jcl_cost_high = lo, mid, hi
        if confidence.strip():
            st.jcl_confidence = _clamp_float(confidence, 0.10, 0.95, st.jcl_confidence, scale=0.01)
        return RedirectResponse(url="/sra", status_code=303)

    @app.get("/api/sra/jcl")
    def sra_jcl_json(
        iterations: int = Query(1000), distribution: str = Query("triangular")
    ) -> JSONResponse:
        """The joint cost-&-schedule Monte-Carlo (ADR-0269): the SAME schedule inputs as the
        ``/api/sra/ssi`` run (so the finish marginal is identical — the equivalence a test
        pins) plus the session's JCL cost settings. An honest 422 when the file is not
        cost-loaded — a duration-only run is an SCL and is never labeled JCL (Law 2)."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, _cpm = chosen
        if cost_loaded_total(sch) <= 0.0:
            return JSONResponse(
                {
                    "error": "This schedule is not cost-loaded (no budgeted cost on its "
                    "tasks) — a duration-only run is a schedule confidence level (SCL), "
                    "not a JCL. Load a cost-loaded schedule to run the joint simulation."
                },
                status_code=422,
            )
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
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        try:
            result = run_maybe_offloaded(
                heavy,
                compute_jcl,
                sch,
                config=cfg,
                three_point=_ssi_three_point(st, sch),
                risks=_schedule_risks(st),
                branches=_schedule_branches(st),
                conditionals=_schedule_conditionals(st),
                jcl=_jcl_config_from_state(st),
            )
        except Exception as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        return JSONResponse(_jcl_data(sch, result))

    @app.get("/api/sra/oat")
    def sra_oat_json() -> JSONResponse:
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, _cpm = chosen
        # ADR-0359: risk-affected activities keep their own duration rows AND the register
        # contributes fired-alone R/O rows — SSI's Sensitivity export lists both, so nothing
        # is excluded any more.
        exclude: frozenset[int] = frozenset()
        oat_risks = _schedule_risks(st) if st.sra_use_risk_register else ()
        three_point = _ssi_three_point(st, sch)
        # ADR-0261 P5: the sweep is TWO CPM solves per candidate activity and was unbounded — a
        # huge schedule could pin the worker for hours. Above the cap, sweep only the candidates
        # with the LARGEST ML/remaining duration (the biggest possible swing; deterministic uid
        # tiebreak) and DISCLOSE it in the payload + on the panel — never a silent subset. The
        # engine itself is untouched; below the cap the sweep is byte-identical to before.
        candidates = [u for u in three_point if u not in exclude]
        capped = len(candidates) > _OAT_MAX_ACTIVITIES
        if capped:
            keep = sorted(candidates, key=lambda u: (-three_point[u][1], u))[:_OAT_MAX_ACTIVITIES]
            three_point = {u: three_point[u] for u in keep}
        # the OAT sweep is one CPM solve per task — offload it on big schedules too
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        oat_key = (_sra_reuse_key(st, _key), tuple(sorted(three_point.items())))
        ocache = st.sra_oat_cache
        if ocache is not None and ocache[0] == oat_key:
            oat = cast(tuple[OATSensitivity, ...], ocache[1])  # ADR-0360: same inputs, same rows
        else:
            try:
                oat = run_maybe_offloaded(
                    heavy,
                    compute_oat_sensitivity,
                    sch,
                    three_point=three_point,
                    target_uid=st.sra_focus_uid,
                    exclude_uids=exclude,
                    risks=oat_risks,
                )
            except Exception as exc:
                return JSONResponse({"error": str(exc)}, status_code=422)
            st.sra_oat_cache = (oat_key, oat)
        names = sch.tasks_by_id
        mpd = sch.calendar.working_minutes_per_day or 480
        payload: dict[str, object] = {
            "rows": [
                {
                    "uid": o.unique_id,
                    # an R/O row (ADR-0359) is the register risk fired alone on its affected
                    # activity — named for the risk, like SSI's own Sensitivity export
                    "name": (
                        f"R/O — {o.risk_name or o.risk_id}"
                        if o.risk_id
                        else (names[o.unique_id].name if o.unique_id in names else "")
                    ),
                    "risk_id": o.risk_id,
                    "bc_days": round(o.bc_minutes / mpd, 1),
                    "wc_days": round(o.wc_minutes / mpd, 1),
                    "ml_days": round(o.ml_minutes / mpd, 1),
                    "opportunity": o.opportunity_days,
                    "risk": o.risk_days,
                    "total": o.total_days,
                }
                for o in oat[:40]
            ]
        }
        if capped:
            payload["note"] = (
                f"Sensitivity swept the {_OAT_MAX_ACTIVITIES} largest-remaining of "
                f"{len(candidates)} candidate activities (size cap — narrow with a filter or "
                "target for a full sweep of a smaller population)."
            )
        return JSONResponse(payload)

    @app.get("/api/sra/grid")
    def sra_grid_json() -> JSONResponse:
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, cpm = chosen
        return JSONResponse(
            {
                "rows": _ssi_grid_rows(st, sch, cpm),
                "data_date": sch.status_date.date().isoformat() if sch.status_date else None,
                # criticality-tint provenance (ADR-0272): whether the last SSI run's CI is available
                # to tint by, and at what iteration count — the grid labels the tint honestly.
                "criticality_available": bool(st.sra_criticality),
                "criticality_iters": st.sra_criticality_iters,
            }
        )

    @app.post("/sra/grid")
    def sra_grid_save(deltas: str = Form("[]")) -> JSONResponse:
        """Batched inline-edit save from the SSI grid: one JSON array of per-task deltas
        ``[{uid, factor?, bc_days?, wc_days?, focus?}]`` (the fields_json/gantt JSON-in-page
        precedent). A factor delta auto-fills Best/Worst from the factor table; an explicit
        bc_days/wc_days delta is a manual override that wins (mirrors ``_ssi_three_point``).

        ADR-0454 (the grid driven for the first time, WP3): **what the operator sees before Save is
        what is saved, and nothing they typed is altered or dropped in silence.**

        * A blank (``""``) CLEARS the cell it came from — the factor, or one side of the range. A
          cleared side drops the stored pair and re-derives it from the factor when one exists (the
          run would use that derivation anyway — ``_ssi_three_point``), so the grid then shows
          what the run uses. Before this the route skipped a blank and the old value came back.
        * Every value it cannot apply as typed is returned by name: ``rejected`` (not a number, a
          range on completed work — ADR-0308) and ``clamped`` (a factor outside 0..5, a negative
          duration), each with the uid, field, the text as sent and what happened. ADR-0313's rule
          for this page, now on the grid: an operator-visible refusal, never a silent one.
        """
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "No analyzable schedule loaded."}, status_code=400)
        _key, sch, _cpm = chosen
        mpd = sch.calendar.working_minutes_per_day or 480
        tbl = RiskFactorTable(rows=st.sra_factor_rows)
        by_id = sch.tasks_by_id
        try:
            items = json.loads(deltas)
        except (ValueError, TypeError):
            return JSONResponse({"error": "bad deltas payload"}, status_code=422)
        saved = 0
        rejected: list[dict[str, object]] = []
        clamped: list[dict[str, object]] = []

        def _blank(value: object) -> bool:
            return isinstance(value, str) and value.strip() == ""

        for d in items if isinstance(items, list) else []:
            if not isinstance(d, dict):
                continue
            uid = d.get("uid")
            if not isinstance(uid, int) or uid not in by_id or by_id[uid].is_summary:
                continue
            task = by_id[uid]
            rem = (
                task.remaining_duration_minutes
                if task.remaining_duration_minutes is not None
                else task.duration_minutes
            )
            changed = False
            if d.get("focus"):
                st.sra_focus_uid = uid
                changed = True
            # ADR-0308: a completed activity carries no Best/Worst spread, so the grid must neither
            # derive one from a factor nor accept a hand-typed one — the run would ignore it and the
            # operator would be looking at a range that does not exist. The factor itself is still
            # recorded (it is the operator's ranking), only the range is refused.
            done_task = _is_completed(task)
            if done_task:
                st.sra_bcwc.pop(uid, None)
            raw_factor = d.get("factor")
            if _blank(raw_factor):
                # a blanked Factor cell clears the ranking; a stored range is the operator's own
                # (or was derived from the ranking they just removed) and stays until IT is blanked
                if st.sra_factors.pop(uid, None) is not None:
                    changed = True
            elif raw_factor is not None:
                f = _grid_factor(raw_factor)
                if f is None:
                    reason = (
                        "not a whole number (Factor is 0-5)"
                        if _grid_number(raw_factor) is not None
                        else "not a number"
                    )
                    rejected.append(
                        {"uid": uid, "field": "factor", "value": str(raw_factor), "reason": reason}
                    )
                else:
                    # factor 0 is VALID (no Best/Worst uncertainty -> use remaining); only 1..5
                    # carry a Best/Worst spread, so clamp to 0..5, not 1..5 — and SAY so
                    fc = min(5, max(0, f))
                    if fc != f:
                        clamped.append(
                            {"uid": uid, "field": "factor", "value": str(raw_factor), "applied": fc}
                        )
                    st.sra_factors[uid] = fc
                    if not done_task:
                        bc, _ml, wc = factor_to_bc_wc(rem, fc, tbl)
                        st.sra_bcwc[uid] = (bc, wc)
                    changed = True
            cleared_side = False
            sides: dict[int, int] = {}
            for key, slot in (("bc_days", 0), ("wc_days", 1)):
                raw = d.get(key)
                if raw is None:
                    continue
                if _blank(raw):
                    cleared_side = True
                    continue
                if done_task:
                    rejected.append(
                        {
                            "uid": uid,
                            "field": key,
                            "value": str(raw),
                            "reason": "a completed activity carries no Best/Worst range",
                        }
                    )
                    continue
                days = _grid_number(raw)
                if days is None:
                    rejected.append(
                        {"uid": uid, "field": key, "value": str(raw), "reason": "not a number"}
                    )
                    continue
                minutes = round(days * mpd)
                if minutes < 0:
                    clamped.append({"uid": uid, "field": key, "value": str(raw), "applied": 0})
                    minutes = 0
                sides[slot] = minutes
            if not done_task and (cleared_side or sides):
                if cleared_side:
                    # the pair is one object: a blanked side drops it, and the ranking (if any)
                    # re-derives it — the grid then shows exactly what the run will use
                    st.sra_bcwc.pop(uid, None)
                    if uid in st.sra_factors:
                        bc, _ml, wc = factor_to_bc_wc(rem, st.sra_factors[uid], tbl)
                        st.sra_bcwc[uid] = (bc, wc)
                    changed = True
                if sides:
                    bc_min, wc_min = st.sra_bcwc.get(uid, (rem, rem))
                    bc_min = sides.get(0, bc_min)
                    wc_min = sides.get(1, wc_min)
                    st.sra_bcwc[uid] = (int(bc_min), int(wc_min))
                    changed = True
            saved += int(changed)
        return JSONResponse({"ok": True, "saved": saved, "rejected": rejected, "clamped": clamped})

    @app.get("/sra/ssi/save")
    def sra_ssi_save() -> Response:
        """Download the whole SSI setup (focus, factor table, per-task factors + Best/Worst,
        risk register, run options) as a versioned JSON file — local download, CUI-safe."""
        st = session()
        return Response(
            json.dumps(_ssi_setup_dict(st), indent=2),
            media_type="application/json",
            headers={"Content-Disposition": 'attachment; filename="sra-ssi-setup.json"'},
        )

    @app.post("/sra/ssi/load")
    def sra_ssi_load(setup: UploadFile) -> RedirectResponse:
        """Restore an SSI setup from a previously-saved JSON file. UIDs are validated against the
        active schedule (unknown/summary tasks dropped, factors clamped) so a setup saved on one
        version applies cleanly to another.

        ADR-0313: the read is **bounded** and every rejection is **reported**. This route used to
        do an unbounded ``setup.file.read()`` and then redirect in total silence on bad JSON —
        so an operator who picked the wrong file saw their previous setup apparently survive with
        no indication their load had failed. Its two sibling importers already read
        ``_MAX_UPLOAD_BYTES + 1`` and report; this is conformance to that convention, not new policy.
        """
        st = session()
        # A setup JSON is small by construction (scalars + per-UID factor maps), so it gets its own
        # far tighter cap than the 500 MB schedule-file limit rather than inheriting a bound sized
        # for an .mpp. Sized to hold a per-task factor + BC/WC entry for a schedule far larger than
        # any reference file, with room to spare.
        data = setup.file.read(_MAX_SETUP_BYTES + 1)
        if len(data) > _MAX_SETUP_BYTES:
            st.sra_import_msg = (
                f"SSI setup not loaded — file exceeds the {_MAX_SETUP_BYTES // (1024 * 1024)} MB "
                "cap for a setup file. Nothing on this page was changed."
            )
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        try:
            payload = json.loads(data)
        except (ValueError, TypeError) as exc:
            st.sra_import_msg = (
                f"SSI setup not loaded — that file is not readable JSON: {exc}. "
                "Nothing on this page was changed."
            )
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        if isinstance(payload, dict):
            _apply_ssi_setup(st, payload)
            # ADR-0356: a setup replayed onto a changed schedule must announce itself — the
            # root-caused SSI delta was exactly this, silent (605 of 783 factors stale).
            chosen = _sra_selected(st)
            warning = (
                _setup_vintage_warning(st, chosen[1], payload.get("schedule_fingerprint"))
                if chosen is not None
                else None
            )
            if warning:
                st.sra_import_msg = f"SSI setup loaded — CHECK INPUTS: {warning}"
                st.sra_import_is_error = True
            else:
                st.sra_import_msg = "SSI setup loaded."
        else:
            st.sra_import_msg = (
                "SSI setup not loaded — that JSON is not an SSI setup object. "
                "Nothing on this page was changed."
            )
            st.sra_import_is_error = True
        return RedirectResponse(url="/sra", status_code=303)

    @app.get("/export/{fmt}/sra")
    def export_sra(fmt: str) -> Response:
        """The SSI setup + a focus-targeted run + the deterministic OAT as a six-table Excel/Word
        hand-out (ADR-0123). Runs the Monte-Carlo + OAT on demand (off the page-load path)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "need an analyzable schedule"}, status_code=400)
        _key, sch, _cpm = chosen
        tp = _ssi_three_point(st, sch)
        cfg = SRAConfig(
            iterations=2000,
            distribution="triangular",
            target_uid=st.sra_focus_uid,
            occurrence_mode=st.sra_occurrence_mode,
            use_risk_register=st.sra_use_risk_register,
            correlation=st.sra_correlation,
            correlation_matrix=_correlation_spec(st),
            sampling=st.sra_sampling,
            lhs_centered=st.sra_lhs_centered,
        )
        heavy = len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD
        # ADR-0360: this endpoint used to re-run the Monte-Carlo AND the full OAT sweep on
        # every ⤓ EXCEL click — measured 140 s on the committed 2,125-task SRA schedule, which
        # reads as a dead button. When the page has already run on identical inputs, export
        # EXACTLY that result (fidelity bonus: the workbook now always matches the screen —
        # including the operator's chosen iteration count instead of a hardcoded 2000).
        rk = _sra_reuse_key(st, _key)
        rcache = st.sra_run_cache
        if rcache is not None and rcache[0] == rk:
            result = cast(SSIResult, rcache[1])
        else:
            result = run_maybe_offloaded(
                heavy,
                compute_sra_ssi,
                sch,
                config=cfg,
                three_point=tp,
                risks=_schedule_risks(st),
                branches=_schedule_branches(st),
                conditionals=_schedule_conditionals(st),
            )
            st.sra_run_cache = (rk, result)
        oat_key = (rk, tuple(sorted(tp.items())))
        ocache = st.sra_oat_cache
        if ocache is not None and ocache[0] == oat_key:
            oat = cast(tuple[OATSensitivity, ...], ocache[1])
        else:
            oat = run_maybe_offloaded(
                heavy,
                compute_oat_sensitivity,
                sch,
                three_point=tp,
                target_uid=st.sra_focus_uid,
                risks=_schedule_risks(st) if st.sra_use_risk_register else (),
            )
            st.sra_oat_cache = (oat_key, oat)
        if fmt == "docx":
            # the comprehensive narrative SRA report (PM summary -> per-section detail + vector
            # charts + the 5x5 matrices + assumptions); ADR-0124
            return Response(
                content=render_document(_sra_report_blocks(st, sch, result, oat)),
                media_type=_EXPORT_MEDIA["docx"][0],
                headers={"Content-Disposition": 'attachment; filename="sra-report.docx"'},
            )
        tables = _ssi_export_tables(st, sch, result, oat)
        if cost_loaded_total(sch) > 0.0:
            # cost-loaded file: append the JCL sheets (ADR-0269) — same schedule inputs as
            # the SSI run above, branches/conditionals included (JCL-BR-01, ADR-0408), so
            # the joint sample's finish marginal matches it exactly: one workbook, one story
            jr = run_maybe_offloaded(
                heavy,
                compute_jcl,
                sch,
                config=cfg,
                three_point=tp,
                risks=_schedule_risks(st),
                branches=_schedule_branches(st),
                conditionals=_schedule_conditionals(st),
                jcl=_jcl_config_from_state(st),
            )
            tables = TableSet(tables.title, tables.tables + _jcl_export_tables(jr))
        return _export_response(fmt, tables, "sra-ssi")

    @app.get("/export/{fmt}/sra-registry")
    def export_sra_registry(fmt: str) -> Response:
        """The risk / opportunity registry as a standalone downloadable workbook/doc (register +
        the per-task Best/Worst durations) — the operator's downloadable risk registry (ADR-0124)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "need an analyzable schedule"}, status_code=400)
        _key, sch, _cpm = chosen
        tp = _ssi_three_point(st, sch)
        cfg = SRAConfig(
            iterations=2000,
            distribution="triangular",
            target_uid=st.sra_focus_uid,
            occurrence_mode=st.sra_occurrence_mode,
            use_risk_register=st.sra_use_risk_register,
            correlation=st.sra_correlation,
            correlation_matrix=_correlation_spec(st),
            sampling=st.sra_sampling,
            lhs_centered=st.sra_lhs_centered,
        )
        result = run_maybe_offloaded(
            len(sch.tasks_by_id) >= OFFLOAD_TASK_THRESHOLD,
            compute_sra_ssi,
            sch,
            config=cfg,
            three_point=tp,
            risks=_schedule_risks(st),
            branches=_schedule_branches(st),
            conditionals=_schedule_conditionals(st),
        )
        keep = {"Risk register", "Per-task durations"}
        full = _ssi_export_tables(st, sch, result, [])  # registry needs no OAT (skip the 2N solves)
        ts = TableSet(
            f"SRA Risk Registry - {sch.name}",
            tuple(t for t in full.tables if t.title in keep),
        )
        return _export_response(fmt, ts, "sra-risk-registry")

    # ── SRA Excel round-trip templates (ADR-0211) ─────────────────────────────────────────────
    # Export a fill-in workbook, edit it in Excel, re-import — no third-party parser (Law 1), and
    # nothing fabricated on import: unmatched UIDs are dropped and counted, an inverted Best/Worst
    # pair is skipped, and the operator sees a one-shot summary of exactly what landed (Law 2).
    @app.get("/export/xlsx/risk-register-template")
    def export_risk_register_template() -> Response:
        """Download the risk-register fill-in template (current register or one example row + a
        read-only task reference sheet). Re-import via ``POST /sra/import/risk-register``."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "need an analyzable schedule"}, status_code=400)
        _key, sch, _cpm = chosen
        return _export_response("xlsx", _risk_register_template(st, sch), "risk-register-template")

    @app.get("/export/xlsx/task-risk-template")
    def export_task_risk_template() -> Response:
        """Download the per-task Best/Worst-Case + Risk-Ranking-Factor fill-in template (one row per
        activity, pre-filled). Re-import via ``POST /sra/import/task-risk``."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            return JSONResponse({"error": "need an analyzable schedule"}, status_code=400)
        _key, sch, _cpm = chosen
        return _export_response("xlsx", _task_risk_template(st, sch), "task-risk-template")

    @app.post("/sra/import/risk-register")
    def sra_import_risk_register(file: UploadFile) -> RedirectResponse:
        """Rebuild the session risk register from a filled-in template, then redirect to /sra with a
        one-shot summary. A bad workbook (or no schedule loaded) is reported, never silently lost."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            st.sra_import_msg = "Load a schedule before importing a risk register."
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        _key, sch, _cpm = chosen
        # cap the COMPRESSED upload (parity with /upload's 500 MB per-file limit) before read_xlsx,
        # whose own decompression cap then guards against a zip bomb (small file, huge inflation).
        data = file.file.read(_MAX_UPLOAD_BYTES + 1)
        if len(data) > _MAX_UPLOAD_BYTES:
            st.sra_import_msg = (
                f"Risk register not imported — file exceeds the "
                f"{_MAX_UPLOAD_BYTES // (1024 * 1024)} MB cap."
            )
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        try:
            sheets = read_xlsx(data)
        except XlsxError as exc:
            st.sra_import_msg = f"Could not read that file: {exc}"
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        summary = _import_risk_register(st, sch, sheets)
        if "error" in summary:
            st.sra_import_msg = f"Risk register not imported — {summary['error']}."
            st.sra_import_is_error = True
        else:
            malformed = int(cast(int, summary.get("malformed", 0)))
            st.sra_import_msg = (
                f"Imported {summary['imported']} risk(s); skipped {summary['skipped']} incomplete "
                f"row(s); dropped {summary['dropped_uids']} unmatched UID(s)"
                + (
                    f"; SKIPPED {malformed} row(s) with an unreadable impact figure — "
                    "those risks are NOT in the register."
                    if malformed
                    else "."
                )
            )
            st.sra_import_is_error = bool(malformed)
        return RedirectResponse(url="/sra", status_code=303)

    @app.post("/sra/import/task-risk")
    def sra_import_task_risk(file: UploadFile) -> RedirectResponse:
        """Apply per-task Risk Ranking Factors + Best/Worst-Case durations from a filled-in template,
        then redirect to /sra with a one-shot summary."""
        st = session()
        chosen = _sra_selected(st)
        if chosen is None:
            st.sra_import_msg = "Load a schedule before importing task risk inputs."
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        _key, sch, _cpm = chosen
        # cap the COMPRESSED upload (parity with /upload's 500 MB per-file limit) before read_xlsx,
        # whose own decompression cap then guards against a zip bomb (small file, huge inflation).
        data = file.file.read(_MAX_UPLOAD_BYTES + 1)
        if len(data) > _MAX_UPLOAD_BYTES:
            st.sra_import_msg = (
                f"Task risk inputs not imported — file exceeds the "
                f"{_MAX_UPLOAD_BYTES // (1024 * 1024)} MB cap."
            )
            return RedirectResponse(url="/sra", status_code=303)
        try:
            sheets = read_xlsx(data)
        except XlsxError as exc:
            st.sra_import_msg = f"Could not read that file: {exc}"
            st.sra_import_is_error = True
            return RedirectResponse(url="/sra", status_code=303)
        summary = _import_task_risk(st, sch, sheets)
        if "error" in summary:
            st.sra_import_msg = f"Task risk inputs not imported — {summary['error']}."
            st.sra_import_is_error = True
        else:
            st.sra_import_msg = (
                f"Set {summary['factors']} Risk Ranking Factor(s) and {summary['bcwc']} Best/Worst "
                f"duration pair(s); dropped {summary['dropped_uids']} unmatched UID(s)."
            )
        return RedirectResponse(url="/sra", status_code=303)
