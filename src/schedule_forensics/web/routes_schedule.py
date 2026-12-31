"""One schedule's own pages, the wall of all of them, and how they are grouped.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_schedule` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from urllib.parse import quote

from fastapi import FastAPI, Form, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response

from schedule_forensics.engine import recommend
from schedule_forensics.engine.cpm import CPMError
from schedule_forensics.engine.grouping import (
    MAX_FIELDS,
    Criterion,
    available_fields,
    available_fields_union,
    distinct_values,
    filter_schedule,
    group_values,
    resolve_roles,
    role_labels,
)
from schedule_forensics.engine.metrics import (
    compute_activity_makeup,
    compute_bei,
    compute_dcma14,
    compute_schedule_quality,
    compute_wbs_breakdown,
)
from schedule_forensics.engine.metrics._common import non_summary
from schedule_forensics.engine.msp_filters import (
    EVALUATOR_VERSION,
    required_prompts,
    selection_migration_delta,
)
from schedule_forensics.engine.path_evolution import compute_path_evolution
from schedule_forensics.engine.recommendations import Severity
from schedule_forensics.engine.saved_grouping import (
    find_saved_filter,
    find_saved_group,
    group_by_clauses,
    saved_filters_union,
    saved_groups_union,
)
from schedule_forensics.engine.trend import compute_quality_trend
from schedule_forensics.model.saved_view import SavedFilter, SavedGroup
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.tables import (
    Table,
    TableSet,
    activities_table,
    dcma_table,
    findings_table,
    metric_results_table,
    path_evolution_tables,
    schedule_summary_table,
    trend_tables,
    wbs_breakdown_tables,
)
from schedule_forensics.web.analysis import _analysis_body, _analysis_data
from schedule_forensics.web.card import _card_body
from schedule_forensics.web.chrome import (
    _CHAPTER_BY_NUM,
    _criteria_text,
    _criterion_value_list,
    _e,
    _expandable_more,
    _page,
    _utility_takeaway,
)
from schedule_forensics.web.components import (
    _export_bar,
    _metric_scorecard_table,
    _pair_prov_chip,
    _panel_head,
    _prov_chip,
    _series_prov_chip,
    _shell_tools,
    _sources_line,
    _stat_cards,
    _target_panel,
    _user_tip,
)
from schedule_forensics.web.mission import _mission_body
from schedule_forensics.web.portfolio import _portfolio_body
from schedule_forensics.web.risks import _risks_body
from schedule_forensics.web.routekit import RouteKit, _decimal_digits, _find_schedule
from schedule_forensics.web.standards import _standards_body
from schedule_forensics.web.state import SessionState, _Analysis
from schedule_forensics.web.wbs import _wbs_body, _wbs_data


def _unschedulable_panel(sch: Schedule, exc: CPMError) -> str:
    """A readable notice when the network itself cannot be scheduled (e.g. a logic cycle).

    The schedule still loaded; only the CPM-derived analysis is unavailable. We name the
    reason (no schedule contents — CUI) instead of returning a server error.
    """
    return (
        f"<div class=panel><h2>{_e(sch.name)} &mdash; cannot compute the network</h2>"
        f'<div class="notice err">This schedule loaded, but its critical-path network '
        f"could not be solved: {_e(exc)}</div>"
        "<p class=muted>The most common cause is a circular dependency (a logic loop) in the "
        "predecessor/successor links. Open the file in Microsoft Project and resolve the loop, "
        "then re-import. The activity list is still available from the dashboard.</p></div>"
    )


#: The histogram's DCMA-aligned total-float bands, by index — MUST mirror static/histogram.js
#: BUCKETS (the drill panel posts the band INDEX to /export/{fmt}/float-band/{name}).
_FLOAT_HIST_BANDS: tuple[tuple[str, Callable[[float], bool]], ...] = (
    ("< 0", lambda v: v < 0),
    ("0", lambda v: v == 0),
    # upper-bound inclusive, and labelled so (JS-06, ADR-0467): a 0.75-day float is "<= 5", not
    # "1-5" — the histogram's own labels say the same in "≤" glyphs
    ("<= 5", lambda v: 0 < v <= 5),
    ("<= 10", lambda v: 5 < v <= 10),
    ("<= 20", lambda v: 10 < v <= 20),
    ("<= 44", lambda v: 20 < v <= 44),
    ("> 44", lambda v: v > 44),
)


_ROLE_FORM: tuple[tuple[str, str, str], ...] = (
    ("wbs", "WBS field", "the field the WBS pivots and float-erosion groups roll up by"),
    ("cost_account", "Cost Account field", "offered as the Cost Account filter field"),
    ("work_package", "Work Package field", "offered as the Work Package filter field"),
)


def _field_roles_panel(
    st: SessionState, schedules: Sequence[Schedule], *, next_url: str, compact: bool = False
) -> str:
    """The field-ROLE picker (operator 2026-09-02): which loaded field IS the WBS, the Cost
    Account and the Work Package. Options are every standard + custom field across the loaded
    files; blank = the default (the stored WBS column / role not offered). Posts to
    ``/fields/roles`` and returns to ``next_url``. ``compact`` = the WBS role alone (the /wbs page)."""
    if not schedules:
        return ""
    fields = sorted(available_fields_union(schedules), key=str.casefold)
    rows = []
    for role, label, hint in _ROLE_FORM:
        if compact and role != "wbs":
            continue
        cur = st.field_roles.get(role, "")
        blank = "(stored WBS column)" if role == "wbs" else "(not mapped)"
        opts = [f'<option value="">{blank}</option>']
        for f in fields:
            if role == "wbs" and f == "WBS":
                continue  # the blank option IS the stored column
            opts.append(
                f'<option value="{_e(f)}"{" selected" if f == cur else ""}>{_e(f)}</option>'
            )
        rows.append(
            f'<label title="{_e(hint)}">{label}: <select name={role} data-no-i18n>'
            + "".join(opts)
            + "</select></label>"
        )
    intro = (
        "<p class=muted>The WBS pivot groups by the stored WBS column unless you pick the field "
        "your project really uses (a custom field or outline code).</p>"
        if compact
        else "<p class=muted>Not every project keeps its breakdown in the standard WBS column, and "
        "the Cost Account / Work Package live wherever the planner put them. Map each role to the "
        "field that carries it; the WBS pivots follow the WBS role, and mapped roles appear as "
        "filter fields below.</p>"
    )
    return (
        "<div class=panel><h2>Field roles</h2>"
        + intro
        + '<form action="/fields/roles" method=post class=viz-controls>'
        + " ".join(rows)
        + f' <input type=hidden name=next_url value="{_e(next_url)}">'
        + " <button type=submit>Apply</button></form></div>"
    )


def _groups_field_options(fields: Sequence[str], selected: str) -> str:
    """``<option>`` list of the given selectable fields with one pre-selected."""
    opts = ['<option value="">(field…)</option>']
    for f in fields:
        sel = " selected" if f == selected else ""
        opts.append(f'<option value="{_e(f)}"{sel}>{_e(f)}</option>')
    return "".join(opts)


def _groups_form(
    versions: list[tuple[str, Schedule]],
    version_key: str,
    sch: Schedule,
    criteria: list[Criterion],
    breakdown: str,
    roles: dict[str, str] | None = None,
) -> str:
    """The scope controls: filter rows (applied session-wide to every file), a preview-version
    picker, and a breakdown field. Field options are the union across all loaded files."""
    fields = sorted(  # A-Z menu; a mapped role rides along by NAME (resolved at match time)
        [*available_fields_union([s for _, s in versions]), *role_labels(roles or {})],
        key=str.casefold,
    )
    vsel = ""
    if len(versions) > 1:
        vopts = "".join(
            f'<option value="{_e(k)}"{" selected" if k == version_key else ""}>'
            f"{_e(s.source_file or s.name)}</option>"
            for k, s in versions
        )
        vsel = f"<label>Preview file: <select name=version>{vopts}</select></label> "
    # MAX_FIELDS filter rows, each a pair of simple alphabetical dropdowns (operator 2026-07-17,
    # replacing the MS-Project checkbox popup): a FIELD <select> and a VALUE <select>. The value
    # options are the field's distinct values (A-Z, union across files - the same source as
    # /api/group-values); groups.js repopulates the value menu when the field or preview version
    # changes. Server-rendered so the current selection round-trips and it works without JS.
    rows = []
    all_schedules = [s for _, s in versions]
    for i in range(MAX_FIELDS):
        f, v = criteria[i] if i < len(criteria) else ("", "")
        selected = _criterion_value_list(v)
        sel_val = selected[0] if selected else ""  # single-value dropdown
        data_sel = _e(json.dumps(selected))
        value_opts = ['<option value="">(any value)</option>']
        if f:
            for x in distinct_values(all_schedules, f):
                sv = " selected" if x == sel_val else ""
                value_opts.append(f'<option value="{_e(x)}"{sv}>{_e(x)}</option>')
        valsel = (
            f'<select name="value{i}" class=gf-valsel aria-label="Filter value">'
            f"{''.join(value_opts)}</select>"
        )
        rows.append(
            f'<div class=group-row data-row="{i}" data-selected="{data_sel}">'
            f'<select name=field class=gf-field aria-label="Filter field">{_groups_field_options(fields, f)}</select> '
            f"{valsel}</div>"
        )
    bsel = f"<select name=breakdown>{_groups_field_options(fields, breakdown)}</select>"
    return f"""
<div class=panel><form method=get action=/groups class=group-form data-version="{_e(version_key)}">
{vsel}
<fieldset><legend>Filter &mdash; scope every metric on every page, across all loaded files, to tasks
matching ALL rows (up to {MAX_FIELDS})</legend>
{"".join(rows)}</fieldset>
<label>Break down by: {bsel}</label>
<div class=viz-controls><button type=submit name=apply value=1>Apply to all pages</button>
<a class=btn-link href="/groups?clear=1">clear filter</a></div>
</form>
<p class=muted style="margin:.3em 0 0">Pick a field (standard or custom, e.g. <b>CA-WBS</b>) from the
alphabetical menu, then choose a <b>value</b> from its dropdown. <b>Apply</b> makes it the session-wide
scope &mdash; <b>every</b> metric on <b>every</b> page, for <b>every</b> loaded file, then runs over the
matching activities until you clear it. Combine up to {MAX_FIELDS} fields (AND). <b>Break down by</b> a
field to score each of its values separately (one BEI per group) on the preview file below.</p></div>
<script src="/static/groups.js"></script>"""


def _groups_breakdown_table(sub: Schedule, field: str, *, prov: str = "") -> str:
    """One row per distinct value of ``field`` in ``sub`` — population, % complete, and BEI.
    ``prov`` is the preview FILE's chip (codex-review round): the enlarged overlay hides the
    page's file picker, so the pivot must attribute its own source like the scorecard preview
    beside it. The no-values branch is a notice and stays bare."""
    groups = group_values(sub, field)
    if not groups:
        return (
            f"<div class=panel><h3>Breakdown by {_e(field)}</h3>"
            f"<p class=muted>No activities in scope carry a value for this field.</p></div>"
        )
    limit = 200
    shown = list(groups.items())[:limit]
    rows = []
    for value, uids in shown:
        group = filter_schedule(sub, [(field, value)])
        tasks = non_summary(group)
        total = len(tasks)
        complete = sum(1 for t in tasks if t.percent_complete >= 100.0)
        bei = compute_bei(group)
        bei_cell = f"{round(bei.value, 2)}" if bei.population else "<span class=muted>—</span>"
        # ADR-0343 / Law 2 (ADR-0306 sweep row 3, settled by rendering the page). ``group_values``
        # scans EVERY task, summaries included, so a value carried only by rollup rows — WBS "0",
        # Activity Type "Summary" (19 activities on both goldens) — reaches here with an EMPTY
        # non-summary population. The old ``or 1`` put a fabricated denominator under a numerator
        # that is also 0 and rendered "0%", i.e. "nothing in this group is complete", beside a BEI
        # cell already reading "—" for that same empty population. Measured: 19 of 145 WBS rows and
        # 1 of 2 Activity Type rows on each golden. An empty population is NOT_APPLICABLE — the
        # rule ``engine/metrics/dcma14.py`` already applies to its own denominators.
        pct_cell = f"{100.0 * complete / total:.0f}%" if total else "<span class=muted>—</span>"
        rows.append(
            f"<tr><td>{_e(value)}</td><td class=num>{len(uids)}</td>"
            f"<td class=num>{pct_cell}</td>"
            f"<td class=num>{bei_cell} <span class=muted>({bei.count}/{bei.population})</span></td></tr>"
        )
    more = (
        f"<p class=muted>Showing the first {limit} of {len(groups)} values.</p>"
        if len(groups) > limit
        else ""
    )
    # rank 12 (ADR-0327): the populated pivot wears the contract head (h3 → the panel-anatomy
    # h2; the pinned assertions match the TEXT, which is unchanged) + ⛶. No ⤓ — no export
    # covers this pivot (and it truncates at 200 values, so a partial export would also lie).
    return (
        f"<div class=panel>"
        f"{_panel_head(f'Breakdown by {_e(field)} &mdash; {len(groups)} value(s)', tools=_shell_tools(), prov=prov)}"
        "<p class=muted>One row per distinct value of the chosen field within the current "
        "scope: activity count, completion, and the value's own BEI (baseline throughput).</p>"
        "<table class=card-table><tr><th scope=col>Value</th><th scope=col>Activities</th>"
        "<th scope=col>% complete</th><th scope=col>BEI</th></tr>"
        f"{''.join(rows)}</table>{more}</div>"
    )


def _groups_per_file_table(versions: list[tuple[str, Schedule]], criteria: list[Criterion]) -> str:
    """One row per loaded file: how many of its activities the active filter matches (ADR-0104)."""
    rows = []
    grand_m = grand_t = 0
    for _key, s in versions:
        sub = filter_schedule(s, criteria)
        matched, total = len(non_summary(sub)), len(non_summary(s))
        grand_m += matched
        grand_t += total
        pct = f"{100.0 * matched / total:.0f}%" if total else "—"
        rows.append(
            f"<tr><td>{_e(s.source_file or s.name)}</td><td class=num>{matched}</td>"
            f"<td class=num>{total}</td><td class=num>{pct}</td></tr>"
        )
    tpct = f"{100.0 * grand_m / grand_t:.0f}%" if grand_t else "—"
    return (
        f"<h3>Per file &mdash; {len(versions)} loaded</h3>"
        "<table class=card-table><tr><th scope=col>File</th><th scope=col>Matched</th>"
        "<th scope=col>Activities</th><th scope=col>%</th></tr>"
        f"{''.join(rows)}"
        f"<tr><td><b>All files</b></td><td class=num><b>{grand_m}</b></td>"
        f"<td class=num><b>{grand_t}</b></td><td class=num><b>{tpct}</b></td></tr></table>"
    )


def _saved_prompt_form(saved: SavedFilter, answers: dict[str, str], mode: str) -> str:
    """MS Project's interactive-filter prompt, as a form: one input per prompt label; the filter is
    applied only when every prompt is answered (the route re-renders this until then)."""
    labels = required_prompts(saved)
    rows = []
    for i, label in enumerate(labels):
        val = _e(answers.get(label, ""))
        rows.append(
            f"<label style='display:block;margin:.3em 0'>{_e(label)} "
            f'<input type=text name="prompt_{i}" value="{val}" '
            "placeholder='e.g. 2026-05-24 / 3d / 42'></label>"
        )
    return (
        "<div class=panel><h2>Filter needs values</h2>"
        f"<p class=muted>“{_e(saved.display_name)}” is an interactive filter — MS Project asks "
        "for these values when it is applied. Dates accept ISO (2026-05-24), durations accept "
        "3d / 16h, numbers plain.</p>"
        "<form method=get action=/groups>"
        f'<input type=hidden name=saved_filter value="{_e(saved.name)}">'
        f'<input type=hidden name=mode value="{_e(mode)}">'
        f"{''.join(rows)}"
        "<button type=submit>Apply filter</button></form></div>"
    )


def _saved_views_panel(st: SessionState, schedules: list[Schedule]) -> str:
    """Feature #10's saved-views controls: the MS Project saved FILTER picker (A-Z), the
    reduce/highlight mode, and the saved GROUP picker (A-Z) — applied session-wide."""
    filters = saved_filters_union(schedules)
    groups = saved_groups_union(schedules)
    if not filters and not groups:
        return (
            "<div class=panel><h2>MS Project saved views</h2><p class=muted>None of the loaded "
            "files carries saved filters or groups (they load from native .mpp files; MSPDI/XER "
            "formats do not define them).</p></div>"
        )
    active_f = st.active_saved_filter
    fopts = ['<option value="">(no saved filter)</option>']
    for f in filters:
        marks = []
        if f.is_interactive:
            marks.append("…asks values")
        if not f.is_task_filter:
            marks.append("resource")
        suffix = f" ({', '.join(marks)})" if marks else ""
        sel = " selected" if active_f is not None and f.name == active_f.name else ""
        fopts.append(f'<option value="{_e(f.name)}"{sel}>{_e(f.display_name)}{_e(suffix)}</option>')
    gopts = ['<option value="">(no group — file order)</option>']
    for g in groups:
        gsel = (
            " selected"
            if st.active_saved_group is not None and g.name == st.active_saved_group.name
            else ""
        )
        gopts.append(f'<option value="{_e(g.name)}"{gsel}>{_e(g.display_name)}</option>')
    reduce_ck = " checked" if st.filter_mode != "highlight" else ""
    hi_ck = " checked" if st.filter_mode == "highlight" else ""
    active_bits = []
    if active_f is not None:
        answered = ""
        if st.saved_filter_prompts:
            answered = " — " + ", ".join(
                f"{_e(k)} = {_e(str(v))}" for k, v in st.saved_filter_prompts.items()
            )
        active_bits.append(
            f"<p class=muted>Active saved filter: <b>{_e(active_f.display_name)}</b> "
            f"<span class=dp-chip>{_e(_criteria_text(active_f.criteria))}</span>{answered}</p>"
        )
    if st.active_saved_group is not None:
        active_bits.append(
            f"<p class=muted>Active group: <b>{_e(st.active_saved_group.display_name)}</b> "
            "(ordering/banding only — metric populations never change).</p>"
        )
    return f"""
<div class=panel><h2>MS Project saved views</h2>
<p class=muted>The filters and groups saved INSIDE the loaded .mpp files, reproduced faithfully
(A-Z). A saved filter scopes <b>every metric on every page</b> in <b>Reduce</b> mode; in
<b>Highlight</b> mode it only marks the matching tasks and metrics stay whole-schedule.</p>
<form method=get action=/groups class=viz-controls>
<label>Saved filter: <select name=saved_filter data-no-i18n>{"".join(fopts)}</select></label>
<span class=opt-group><b>Mode</b>
<label><input type=radio name=mode value=reduce{reduce_ck}> Reduce (scope metrics)</label>
<label><input type=radio name=mode value=highlight{hi_ck}> Highlight (mark only)</label></span>
<label>Saved group: <select name=saved_group data-no-i18n>{"".join(gopts)}</select></label>
<button type=submit>Apply saved views</button>
</form>
{"".join(active_bits)}</div>"""


def _saved_group_table(sch: Schedule, group: SavedGroup, *, prov: str = "") -> str:
    """The active saved group realized on the preview file: one row per bucket (in the group's
    own order), with the bucket's activity count and completion split. Presentation only.
    ``prov`` is the preview FILE's chip (codex-review round) — same rationale as the
    breakdown pivot: an enlarged overlay must keep its own source attribution."""
    buckets = group_by_clauses(sch, group)
    by_id = sch.tasks_by_id
    rows = []
    for label, uids in buckets[:200]:
        tasks = [by_id[u] for u in uids if u in by_id]
        n = len(tasks)
        done = sum(1 for t in tasks if t.percent_complete >= 100.0)
        rows.append(
            f"<tr><td>{_e(label)}</td><td class=num>{n}</td>"
            f"<td class=num>{done}</td><td class=num>{n - done}</td></tr>"
        )
    more = (
        f"<p class=muted>… and {len(buckets) - 200} more buckets (showing the first 200).</p>"
        if len(buckets) > 200
        else ""
    )
    return (
        f"<div class=panel>"
        f"{_panel_head(f'Grouped preview — {_e(group.display_name)}', tools=_shell_tools(), prov=prov)}"
        "<p class=muted>Buckets in the group's own order (each clause's direction honored; "
        "MS Project semantics). Grouping never changes a metric.</p>"
        '<div style="overflow-x:auto"><table class=data-table><thead><tr><th>Group</th>'
        "<th>Activities</th><th>Complete</th><th>Remaining</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>{more}</div>"
    )


def _groups_body(
    versions: list[tuple[str, Schedule]],
    version_key: str,
    sch: Schedule,
    criteria: list[Criterion],
    breakdown: str,
    applied: bool = False,
    st: SessionState | None = None,
) -> str:
    """The Groups & Filters view: build a filter that scopes EVERY metric on EVERY page across ALL
    loaded files (ADR-0104), see its reach per file, and preview the scorecard/breakdown on one
    file. ``applied`` marks whether ``criteria`` is the live session scope (vs a URL preview).

    Panel contract (rank 12 toolbar sweep, ADR-0327): the data-visual panels (the Active-scope
    reach table, the preview scorecard, the breakdown and saved-group pivots) wear the head
    strip + ⛶ ENLARGE + a provenance chip. **No panel carries ⤓ EXCEL** — no existing export
    covers what these panels draw, and the preview scorecard can show an UNAPPLIED URL-preview
    scope while every export route reads the APPLIED session scope, so a pinned URL could hand
    the operator different figures than the panel shows (the round-10 live-state defect class).
    The filter-builder form and the status-notice Active-scope branches are not data visuals —
    no toolbar. No ▦ DATA: each panel's table IS its data (the home-shell precedent)."""
    form = _groups_form(
        versions, version_key, sch, criteria, breakdown, st.field_roles if st else None
    )
    sub = filter_schedule(sch, criteria) if criteria else sch
    series_prov = _series_prov_chip([s for _k, s in versions])

    if criteria:

        def _chip(field: str, value: str | Sequence[str]) -> str:
            vals = _criterion_value_list(value)
            shown = (
                "(populated)"
                if not vals
                else _expandable_more(_e(", ".join(vals[:4])), [_e(v) for v in vals[4:]])
            )
            return f'<span class="dp-chip">{_e(field)} = {shown}</span>'

        chips = " ".join(_chip(f, v) for f, v in criteria)
        matched, total = len(non_summary(sub)), len(non_summary(sch))
        live = (
            "This filter is the session-wide scope &mdash; applied to "
            if applied
            else "Not applied yet &mdash; <b>Apply to all pages</b> to scope "
        )
        summary = (
            f"<div class=panel>"
            f"{_panel_head('Active scope', tools=_shell_tools(), prov=series_prov)}"
            f"<p>{chips}</p>"
            f"<p class=muted>{live}<b>every metric on every page</b>, for all loaded files "
            "(logical AND across rows).</p>"
            f"<p class=muted><b>{matched}</b> of {total} activities match in the preview file.</p>"
            f"{_groups_per_file_table(versions, criteria)}</div>"
        )
    elif st is not None and st.active_saved_filter is not None:
        # a SAVED filter owns the session scope (mutual exclusivity with the field rows)
        saved = st.active_saved_filter
        matched_set = st.highlight_uids(sch) if st.filter_mode == "highlight" else None
        if matched_set is None:
            scoped_n = len(non_summary(st.scope(sch)))
            reach = (
                f"<b>{scoped_n}</b> of {len(non_summary(sch))} activities remain in the preview "
                "file (Reduce mode — every metric on every page is scoped)."
            )
        else:
            reach = (
                f"<b>{len(matched_set)}</b> of {len(sch.tasks)} tasks match in the preview file "
                "(Highlight mode — matches are only MARKED; metrics stay whole-schedule)."
            )
        # ADR-0354 migration report: when this filter compares a DURATION against a literal or
        # prompt, show how the corrected (MPXJ-conformant) duration semantics moved its
        # population vs the retired hard-coded 480-minute table — the operator sees the shift
        # instead of silently inheriting it. Version-invariant filters render no note.
        mig_note = ""
        # RAW answers — the delta coerces them under EACH evaluator version internally, so
        # prompt-only population movement surfaces too (ADR-0355, Codex C2)
        delta = selection_migration_delta(sch, saved, st.saved_filter_prompts)
        if delta is not None and set(delta[0]) != set(delta[1]):
            v1_n, v2_n = len(delta[0]), len(delta[1])
            mig_note = (
                f"<p class=muted><b>Duration semantics corrected (evaluator v{EVALUATOR_VERSION}, "
                f"ADR-0354):</b> in the preview file this filter now selects <b>{v2_n}</b> "
                f"activities; the retired 480-minute-day reading selected {v1_n}. Elapsed "
                f"literals (“2.0ed”) now measure wall-clock time, and day/week/month/"
                f"year literals use this file's own calendar scale.</p>"
            )
        summary = (
            f"<div class=panel><h2>Active scope</h2><p>Saved filter "
            f"<b>{_e(saved.display_name)}</b> "
            f'<span class="dp-chip">{_e(_criteria_text(saved.criteria))}</span></p>'
            f"<p class=muted>{reach}</p>{mig_note}</div>"
        )
    else:
        summary = (
            f"<div class=panel><h2>Active scope</h2><p class=muted>No filter &mdash; every page uses "
            f"the full schedules ({len(non_summary(sch))} activities in the preview file). Build a "
            "filter above and <b>Apply to all pages</b> to scope the whole tool.</p></div>"
        )

    if not non_summary(sub):
        scorecard = "<div class=panel><p class=muted>No activities match this filter.</p></div>"
    else:
        makeup = compute_activity_makeup(sub)
        cards = _stat_cards(
            [
                ("Activities", str(makeup.total)),
                ("Normal", str(makeup.normal)),
                ("Milestones", str(makeup.milestones)),
                ("Complete", str(makeup.complete)),
                ("In progress", str(makeup.in_progress)),
                ("Planned", str(makeup.planned)),
            ]
        )
        try:
            dcma = compute_dcma14(sub)
            table = _metric_scorecard_table(dcma)
        except CPMError as exc:
            table = f'<p class="notice err">Network for this scope cannot be solved: {_e(exc)}</p>'
        preview_name = _e(sch.source_file or sch.name)
        scorecard = (
            f"<div class=panel>"
            f"{_panel_head(f'Preview &mdash; metric scorecard for {preview_name}', tools=_shell_tools(), prov=_prov_chip(sch))}"
            f"<p class=muted>The same scope drives this file's full report and every other page.</p>"
            f"{cards}{table}</div>"
        )

    breakdown_html = (
        _groups_breakdown_table(sub, breakdown, prov=_prov_chip(sch))
        if breakdown and breakdown in available_fields(sch)
        else ""
    )
    # the session-wide SAVED group realized on the (scoped) preview file — presentation only
    group_html = ""
    if st is not None and st.active_saved_group is not None:
        group_html = _saved_group_table(st.scope(sch), st.active_saved_group, prov=_prov_chip(sch))
    tip = _user_tip(
        "Build a filter here and <b>Apply to all pages</b> to scope <b>every</b> metric on "
        "<b>every</b> page across all loaded files at once. Rows are AND-ed together "
        "(one value per field)."
    )
    _all = len(non_summary(sch))
    _sel = len(non_summary(sub))
    if criteria:
        _head = (
            f"This filter selects {_sel} of {_all} activities in the preview file."
            if _sel
            else f"This filter selects NO activities out of {_all} in the preview file."
        )
        _lede = (
            "Applied to every page and every loaded file &mdash; the scope below is live."
            if applied
            else "A preview only. <b>Apply to all pages</b> to make it the session scope."
        )
    else:
        _head = f"No filter is active &mdash; every page sees all {_all} activities."
        _lede = (
            "Build a filter above to scope every metric, path and forecast on every page, across "
            "all loaded files at once."
        )
    body = (
        _utility_takeaway(_head, _lede)
        + tip
        + form
        + summary
        + group_html
        + scorecard
        + breakdown_html
    )
    # the include rides ONLY a render that actually carries a contract control (the r11 law:
    # a script with nothing to drive is a dead promise — e.g. a summaries-only preview file
    # renders notice panels with no toolbar at all)
    if "data-sf-" in body:
        body += '\n<script src="/static/panelkit.js"></script>'
    return body


def register_schedule(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    @app.get("/analysis/{name}", response_class=HTMLResponse)
    def analysis(name: str, erosion_field: str | None = Query(None)) -> HTMLResponse:
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return _page(
                st,
                "Not found",
                f"<div class=panel>No schedule named {_e(name)}.</div>",
                status_code=404,
            )
        try:
            analysis = st.analysis_for(name, sch)
        except CPMError as exc:
            return _page(st, name, _unschedulable_panel(sch, exc))
        # Render the DETERMINISTIC narrative immediately so the report opens at once; ai_polish.js
        # fetches /api/ai/narrative in the background and swaps in the local-AI-polished prose when a
        # model is active. The old synchronous per-statement generate here blocked the whole render
        # for minutes on a slow local model — a big .mpp landing on /analysis with a 72B Ollama active
        # looked exactly like "the file won't load" (the browser tab just kept spinning).
        return _page(
            st,
            name,
            _analysis_body(
                name,
                # ANALYSIS-HEADER-MIXED-POPULATION: the panels below pair this schedule with
                # ``analysis.cpm``, so it must BE the population that CPM was solved on, or the
                # header counts the raw file while the grid counts the scoped one (measured: one
                # filtered page saying "9 activities" and "8 activities in the grid"). Identity
                # fields (name, source_file, calendar, project frame) are preserved by the
                # reduction, and this is ``sch`` itself whenever nothing narrows.
                analysis.scoped,
                analysis,
                st.target_uid,
                erosion_field=erosion_field or st.field_roles.get("wbs"),
                margin_confirmed=st.margin_overlay.get(name),
                dcma_acumen_parity=st.dcma_acumen_parity,
                versions=st.ordered_versions(),
            ),
            ask_schedule=name,
            chapter=_CHAPTER_BY_NUM.get(
                "01"
            ),  # "Where we stand" (dynamic title → explicit chapter)
            focus_file=name,
        )

    @app.get("/card/{name}", response_class=HTMLResponse)
    def schedule_card(name: str) -> HTMLResponse:
        """The deck's *Metrics* page (PBIX page 1): the schedule's ID card."""
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return _page(
                st,
                "Not found",
                f"<div class=panel>No schedule named {_e(name)}.</div>",
                status_code=404,
            )
        try:
            analysis = st.analysis_for(name, sch)
        except CPMError as exc:
            return _page(st, name, _unschedulable_panel(sch, exc), ask_schedule=name)
        focus = (
            _target_panel(analysis.scoped, analysis, st.target_uid)
            if st.target_uid is not None
            else ""
        )
        # OR-01 (ADR-0321): the effective margin rides the same cached summary tier the
        # Portfolio row reads (overlay-aware, memoised) — never a second engine path.
        margin_days = st.summary_for(name, sch).effective_margin_days
        return _page(
            st,
            f"{name} — card",
            focus
            + _card_body(
                name,
                analysis.scoped,
                analysis,
                margin_days=margin_days,
                versions=tuple(k for k, _s in st.ordered_versions()),
            ),
            ask_schedule=name,
            # ADR-0311: a dynamic title can never resolve through _TITLE_TO_CHAPTER, so this page
            # rendered with NO kicker at all. It is a per-file drill of chapter 01 (linked beside
            # "Open report"), exactly as /wbs is one of chapter 07 — named explicitly, like /analysis.
            chapter=_CHAPTER_BY_NUM.get("01"),
            focus_file=name,
        )

    @app.get("/wbs/{name}", response_class=HTMLResponse)
    def wbs_breakdown_view(name: str) -> HTMLResponse:
        """The deck's *Completion Metrics* + *SPI and Earned Schedule* pages (PBIX 8, 9):
        the completion family and Earned Schedule pivoted by WBS."""
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return _page(
                st,
                "Not found",
                f"<div class=panel>No schedule named {_e(name)}.</div>",
                status_code=404,
            )
        groups = compute_wbs_breakdown(st.scope(sch), wbs_field=st.field_roles.get("wbs"))
        focus = ""
        if st.target_uid is not None:
            try:
                focus = _target_panel(sch, st.analysis_for(name, sch), st.target_uid)
            except CPMError:
                focus = ""  # unschedulable: skip the focus panel, still show the WBS pivot
        # ADR-0471 (the Claude Design layout): the body owns the order — the masthead leads, then
        # the family's cursor strip (link chips, two or more versions), then the Field-roles picker
        # in the options position, then the two pivots verbatim. The picker's bytes are unchanged.
        body = focus + _wbs_body(
            name,
            groups,
            prov=_prov_chip(sch),
            sch=sch,
            versions=tuple(k for k, _s in st.ordered_versions()),
            options=_field_roles_panel(
                st, [sch], next_url=f"/wbs/{quote(name, safe='')}", compact=True
            ),
        )
        # the include rides ONLY a render that carries a contract control (the r11 law), so
        # the gate reads the ASSEMBLED body, not one builder's branch: the no-groups branch
        # and the absent-UID focus notice are bare, while a POPULATED focus panel carries ⛶
        # since the codex-review round (_target_panel wears the contract now — the original
        # comment here claimed it already did, a misread corrected in the ADR-0327 addendum)
        if "data-sf-" in body:
            body += '\n<script src="/static/panelkit.js"></script>'
        return _page(
            st,
            f"{name} — WBS",
            body,
            ask_schedule=name,
            # ADR-0311: /wbs was ALREADY a declared beat of chapter 07 (("WBS", "@wbs")) yet its
            # dynamic title resolved to no chapter, so it rendered with no kicker. Named explicitly.
            chapter=_CHAPTER_BY_NUM.get("07"),
            focus_file=name,
        )

    @app.get("/api/wbs/{name}")
    def wbs_json(name: str) -> JSONResponse:
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        groups = compute_wbs_breakdown(st.scope(sch), wbs_field=st.field_roles.get("wbs"))
        return JSONResponse(_wbs_data(groups))

    @app.get("/api/analysis/{name}")
    def analysis_json(name: str) -> JSONResponse:
        st = session()
        key, sch = _find_schedule(st, name)  # accept the session key OR the display label
        if key is None or sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        try:
            analysis = st.analysis_for(key, sch)
        except CPMError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        # the payload carries BOTH a "tasks" count and the activity list; they are two views of
        # one population and shipped disagreeing under a filter (9 vs 8).
        return JSONResponse(_analysis_data(analysis.scoped, analysis))

    @app.get("/standards", response_class=HTMLResponse)
    def standards_view() -> HTMLResponse:
        """Standards & Execution Indices: DCMA-14, the NASA/Acumen-Fuse execution indices, and
        the Schedule Execution Metrics (SEM) family — one formula-first row per metric."""
        st = session()
        versions = st.ordered_versions()
        if not versions:
            return _page(
                st,
                "Standards & Execution Indices",
                "<div class=panel>Load a schedule to see the DCMA-14, NASA/Acumen-Fuse, and "
                "Schedule Execution Metrics scorecards with their formulas and sources.</div>",
            )
        key, sch = versions[-1]  # the latest data date carries the current standing
        prior = versions[-2][1] if len(versions) > 1 else None
        try:
            analysis = st.analysis_for(key, sch)
        except CPMError as exc:
            return _page(
                st,
                "Standards & Execution Indices",
                f"<div class=panel>Network cannot be solved: {_e(exc)}</div>",
            )
        return _page(
            st,
            "Standards & Execution Indices",
            _standards_body(st, key, analysis.scoped, prior, analysis),
        )

    @app.get("/portfolio", response_class=HTMLResponse)
    def portfolio() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Portfolio",
                "<div class=panel>Load schedules, or a whole project folder, to see the portfolio "
                "rollup &mdash; every project across the session at a glance.</div>",
            )
        return _page(st, "Portfolio", _portfolio_body(st))

    @app.get("/mission", response_class=HTMLResponse)
    def mission_view() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Mission Control",
                "<div class=panel>Load a schedule to populate the visual wall.</div>",
            )
        # ADR-0262: the cross-version tiles degrade to a "needs ≥2 versions" note below their
        # population threshold, so their scripts never fetch the ≥2-version APIs (no console
        # 4xx — the ADR-0258 known pre-existing defect). Counts are ACTIVE-population-scoped,
        # the same truth the tile APIs serve. The solve pass now runs even for one loaded
        # version (Mission Ops rank 2): the verdict band + KPI tiles read the EXISTING
        # Executive Briefing verbatim — the same memoised briefing /briefing renders
        # (st.briefing_for, ADR-0368), deterministic (Null backend), never re-computed here.
        ordered = st.ordered()
        n_loaded = len(ordered)
        schedules, cpms, _skipped = _solvable_versions()
        n_solvable = len(schedules) if n_loaded >= 2 else 0
        # operator 2026-08-20: files that grouped into OTHER Projects (per-update .xer exports
        # with per-copy names) are invisible to this wall — count them so the degrade note can
        # say where they went instead of "load another update" while updates sit loaded.
        active_pop = st.active_population()
        other_files = len(st.schedules) - len(active_pop[2]) if active_pop is not None else 0
        # PAIR versions for the briefing's critical-path section 3.1 (ADR-0371): entered/left
        # diffs the version pair, so the target never truncates it.
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        briefing = (
            st.briefing_for(schedules, cpms, pair_schedules=pair_schedules, pair_cpms=pair_cpms)
            if schedules
            else None
        )
        return _page(
            st,
            "Mission Control",
            _export_bar("mission")
            + _sources_line(ordered)
            + _mission_body(
                st.target_uid,
                n_loaded=n_loaded,
                n_solvable=n_solvable,
                latest=ordered[-1] if ordered else None,
                briefing=briefing,
                other_files=other_files,
            ),
        )

    @app.get("/export/{fmt}/risks")
    def export_risks(fmt: str) -> Response:
        """The Risks & Opportunities findings (severity / category / finding / citations)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        solv: list[tuple[str, Schedule, _Analysis]] = []
        for key, raw in st.ordered_versions():
            try:
                a = st.analysis_for(key, raw)
            except CPMError:
                continue
            solv.append((key, a.scoped, a))
        if not solv:
            return JSONResponse({"error": "load an analyzable schedule first"}, status_code=422)
        _key, current, cur_an = solv[-1]
        prior = solv[-2][1] if len(solv) >= 2 else None
        prior_cpm = solv[-2][2].cpm if len(solv) >= 2 else None
        findings = recommend(
            current,
            prior,
            current_cpm=cur_an.cpm,
            prior_cpm=prior_cpm,
            target_uid=st.target_uid,
            acumen_parity=st.dcma_acumen_parity,  # ADR-0282 Option A: findings follow the parity audit
        )
        tableset = TableSet("Risks, issues & opportunities", (findings_table(findings),))
        return _export_response(fmt, tableset, "risks")

    @app.get("/export/{fmt}/mission")
    def export_mission(fmt: str) -> Response:
        """The Mission Control wall's underlying series: quality trend + critical-path
        evolution (each tile's own page carries its full export too)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _solvable_versions()
        if len(schedules) < 2:
            # ADR-0268: mirror the on-screen wall's ADR-0262 degrade — the wall's underlying
            # series are cross-version (trend + critical-path evolution), so a one-version
            # population has nothing to plot. Return a VALID workbook with a one-row note (the
            # operator gets a real file explaining why), never a raw 422 the browser downloads
            # as a broken document.
            note = TableSet(
                "Mission Control — underlying series",
                (
                    Table(
                        "Needs at least two analyzable versions",
                        ("Status",),
                        (
                            (
                                "The Mission wall's underlying series (quality trend + "
                                "critical-path evolution) are cross-version — load another "
                                "analyzable version of the active project to populate them.",
                            ),
                        ),
                    ),
                ),
            )
            return _export_response(fmt, note, "mission")
        tables: list[Table] = list(trend_tables(compute_quality_trend(schedules, cpms)))
        # PAIR versions for the evolution tables ONLY (ADR-0371): entered/left diffs version
        # pairs, so the target never truncates; the quality trend stays on the focused scope
        # (per-version series — the same basis as /export/{fmt}/trend).
        pair_schedules, pair_cpms, _pskipped = _pair_versions()
        if len(pair_schedules) >= 2:
            tables.extend(path_evolution_tables(compute_path_evolution(pair_schedules, pair_cpms)))
        tableset = TableSet("Mission Control — underlying series", tuple(tables))
        return _export_response(fmt, tableset, "mission")

    @app.get("/groups", response_class=HTMLResponse)
    def groups_view(request: Request) -> HTMLResponse:
        st = session()
        versions = st.ordered_versions()
        if not versions:
            return _page(
                st,
                "Groups & Filters",
                "<div class=panel>Load a schedule to scope the metrics by a field value.</div>",
            )
        qp = request.query_params
        version_key = qp.get("version") or versions[-1][0]
        sch = dict(versions).get(version_key, versions[-1][1])
        breakdown = qp.get("breakdown") or ""
        # Parse any submitted filter rows. Each row's selected values arrive as repeated value{i}
        # params (the MS-Project-style multi-select); a legacy single `value` list (one per field,
        # exact match) is still honoured. Empty values = "field is populated".
        fields = qp.getlist("field")
        legacy = qp.getlist("value")
        param_criteria: list[Criterion] = []
        for i, f in enumerate(fields):
            if not f:
                continue
            vals = qp.getlist(f"value{i}")
            param_criteria.append((f, vals if vals else (legacy[i] if i < len(legacy) else "")))
        param_criteria = param_criteria[:MAX_FIELDS]
        # Filter MODE (feature #10): reduce = drop non-matches (default); highlight = keep the
        # full population and only MARK the matches. Applies to BOTH filter sources.
        if qp.get("mode") in ("reduce", "highlight"):
            st.set_filter_mode(qp["mode"])
        # Apply / clear MUTATE the session-wide filter (ADR-0104) so it scopes every page and every
        # loaded file; without them a row selection just PREVIEWS here without persisting.
        schedules = [s for _, s in versions]
        prompt_form = ""
        if "clear" in qp:
            st.set_filter(())
            st.set_saved_filter(None)
        elif "apply" in qp:
            st.set_filter(param_criteria)
        elif (sf_name := qp.get("saved_filter")) is not None:
            # the MS Project SAVED-filter picker: "" clears; a name applies (after its prompts)
            if sf_name == "":
                st.set_saved_filter(None)
            else:
                saved = find_saved_filter(schedules, sf_name)
                if saved is not None:
                    labels = required_prompts(saved)
                    raw_answers = {
                        label: qp.get(f"prompt_{i}", "") for i, label in enumerate(labels)
                    }
                    if labels and any(v == "" for v in raw_answers.values()):
                        # interactive filter, unanswered → render the prompt form, do NOT apply
                        # (mirrors MS Project's modal prompt)
                        prompt_form = _saved_prompt_form(saved, raw_answers, st.filter_mode)
                    else:
                        # RAW answers — coercion happens per schedule at selection (ADR-0354)
                        st.set_saved_filter(saved, raw_answers)
        if (sg_name := qp.get("saved_group")) is not None:
            # the SAVED-group picker: "" clears; grouping is presentation-only (never a metric)
            st.set_saved_group(find_saved_group(schedules, sg_name) if sg_name else None)
        # the page shows the URL preview when rows are present, else the live session filter
        criteria: list[Criterion] = param_criteria if fields else list(st.active_filter)
        applied = bool(st.active_filter) and criteria == list(st.active_filter)
        return _page(
            st,
            "Groups & Filters",
            _saved_views_panel(st, schedules)
            + _field_roles_panel(st, schedules, next_url="/groups")
            + prompt_form
            + _groups_body(versions, version_key, sch, criteria, breakdown, applied, st),
        )

    @app.get("/api/group-values")
    def group_values_json(
        version: str | None = Query(None), field: str = Query("")
    ) -> JSONResponse:
        """Distinct values of ``field`` across ALL loaded files — the /groups value autocomplete.

        Aggregated over every version (not just one) because the filter applies to all files, so a
        value present in any version must be offerable. ``version`` is accepted for compatibility."""
        st = session()
        schedules = [s for _, s in st.ordered_versions()]
        if not schedules or not field:
            return JSONResponse({"values": []})
        field = resolve_roles([(field, "")], st.field_roles)[0][0]  # a role name -> its column
        values = distinct_values(schedules, field)
        return JSONResponse({"values": values[:500]})  # cap for a sane datalist

    @app.get("/export/{fmt}/analysis/{name}")
    def export_analysis(fmt: str, name: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        try:
            analysis = st.analysis_for(name, sch)
        except CPMError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        # ANALYSIS-EXPORT-QUALITY-UNSCOPED: a workbook leaves the tool and gets quoted, so it
        # must state the population the screen does — not the raw file scored against a CPM
        # solved on the scoped one (measured: 2 of 9 exported where the page showed 5 of 8).
        pop = analysis.scoped
        quality = compute_schedule_quality(pop, analysis.cpm)
        tableset = TableSet(
            f"POLARIS² - {sch.name}",
            (
                schedule_summary_table(pop),
                dcma_table(analysis.audit),
                metric_results_table("Schedule quality", quality),
                metric_results_table("Float bands", analysis.float_bands),
                metric_results_table("Completion performance", analysis.completion),
                metric_results_table("Baseline compliance", analysis.compliance),
                findings_table(analysis.findings),
                activities_table(analysis.activity_rows),
            ),
        )
        return _export_response(fmt, tableset, f"{name}-analysis")

    @app.get("/export/{fmt}/float-band/{name}")
    def export_float_band(
        fmt: str, name: str, band: int = Query(...), cols: str = Query("")
    ) -> Response:
        """The activities inside one total-float histogram band, with any extra columns the
        operator toggled on in the drill panel (standard or custom fields) — the histogram
        click-through's Excel export (operator 2026-07-08)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        if not 0 <= band < len(_FLOAT_HIST_BANDS):
            return JSONResponse({"error": "unknown band"}, status_code=422)
        label, member = _FLOAT_HIST_BANDS[band]
        try:
            analysis = st.analysis_for(name, sch)
        except CPMError:  # an unsolvable file has no float histogram — 422, never 500
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Name", "Total float (d)", *extra)

        def _cell(value: object) -> str | int | float | None:
            return value if isinstance(value, str | int | float) or value is None else str(value)

        body: list[tuple[str | int | float | None, ...]] = []
        for a in analysis.activity_rows:
            tf = a.get("total_float_days")
            if a.get("is_summary") or not isinstance(tf, int | float) or not member(float(tf)):
                continue
            custom_obj = a.get("custom")
            custom: dict[str, object] = custom_obj if isinstance(custom_obj, dict) else {}
            body.append(
                (
                    _cell(a.get("unique_id")),
                    _cell(a.get("name")),
                    tf,
                    *(_cell(a.get(c, custom.get(c))) for c in extra),
                )
            )
        tableset = TableSet(
            f"{name} — total float {label} d",
            (Table(f"Float band {label} d", headers, tuple(body)),),
        )
        return _export_response(fmt, tableset, "float-band")

    @app.get("/export/{fmt}/activities/{name}")
    def export_activities(
        fmt: str, name: str, uids: str = Query(""), cols: str = Query("")
    ) -> Response:
        """A chosen set of activities (by UniqueID) from one file, with any extra columns — the
        Integrity finding-citation "view all" chart's Excel export (operator 2026-07-08). Rows are
        emitted in the requested UID order."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        key, sch = _find_schedule(st, name)  # accept the session key OR the display label
        if key is None or sch is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        try:
            analysis = st.analysis_for(key, sch)
        except CPMError:
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        want: list[int] = []
        for tok in uids.split(","):
            tok = tok.strip()
            if _decimal_digits(tok.lstrip("-")):
                want.append(int(tok))
        order = {u: i for i, u in enumerate(want)}
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Name", "Duration (d)", "% complete", "Start", "Finish", *extra)

        def _cell(value: object) -> str | int | float | None:
            return value if isinstance(value, str | int | float) or value is None else str(value)

        by_uid: dict[int, tuple[str | int | float | None, ...]] = {}
        for a in analysis.activity_rows:
            uid = a.get("unique_id")
            if not isinstance(uid, int) or uid not in order:
                continue
            custom_obj = a.get("custom")
            custom: dict[str, object] = custom_obj if isinstance(custom_obj, dict) else {}
            by_uid[uid] = (
                uid,
                _cell(a.get("name")),
                _cell(a.get("duration_days")),
                _cell(a.get("percent_complete")),
                _cell(a.get("start")),
                _cell(a.get("finish")),
                *(_cell(a.get(c, custom.get(c))) for c in extra),
            )
        body = tuple(by_uid[u] for u in want if u in by_uid)
        tableset = TableSet(
            f"{name} — cited activities", (Table("Cited activities", headers, body),)
        )
        return _export_response(fmt, tableset, "activities")

    @app.get("/export/{fmt}/wbs/{name}")
    def export_wbs(fmt: str, name: str) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        groups = compute_wbs_breakdown(st.scope(sch), wbs_field=st.field_roles.get("wbs"))
        return _export_response(
            fmt,
            TableSet(f"WBS breakdown - {sch.name}", wbs_breakdown_tables(groups)),
            f"{name}-wbs",
        )

    @app.get("/risks", response_class=HTMLResponse)
    def risks_view() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Risks & Opportunities",
                "<div class=panel>Load a schedule to see risks, issues &amp; opportunities.</div>",
            )
        # latest analyzable version (with the one before it for change findings), scoped to the
        # session filter; keep the key so the narrative cache + ask scope stay consistent.
        solv: list[tuple[str, Schedule, _Analysis]] = []
        skipped: list[str] = []
        for key, raw in st.ordered_versions():
            try:
                a = st.analysis_for(key, raw)
            except CPMError:
                skipped.append(key)
                continue
            solv.append((key, a.scoped, a))
        if not solv:
            return _page(
                st,
                "Risks & Opportunities",
                _skipped_notice(skipped) + "<div class=panel>No analyzable version loaded.</div>",
            )
        key, current, cur_an = solv[-1]
        prior = solv[-2][1] if len(solv) >= 2 else None
        prior_cpm = solv[-2][2].cpm if len(solv) >= 2 else None
        findings = recommend(
            current,
            prior,
            current_cpm=cur_an.cpm,
            prior_cpm=prior_cpm,
            target_uid=st.target_uid,
            acumen_parity=st.dcma_acumen_parity,  # ADR-0282 Option A: findings follow the parity audit
        )
        # ADR-0338 provenance: the findings are computed from the CURRENT version, and the change
        # findings from the PAIR — so when a prior exists the chip names both, with the real
        # version indices rather than 1→2. A single-file chip would under-describe exactly the
        # findings that motivated loading a second version.
        prov = (
            _pair_prov_chip(prior, current, len(solv) - 1, len(solv))
            if prior is not None
            else _prov_chip(current)
        )
        n_high = sum(1 for f in findings if f.severity == Severity.HIGH)
        takeaway = _utility_takeaway(
            f"{len(findings)} finding{'s' if len(findings) != 1 else ''} on this version "
            f"&mdash; {n_high} at HIGH severity.",
            "Forward-looking risks, current issues and recovery opportunities, each scored "
            "likelihood &times; impact and carrying the citation it was derived from.",
        )
        # Render the deterministic narrative immediately so the page never blocks on the model; the
        # local-AI polish (when a model is active) is fetched asynchronously by ai_polish.js via
        # /api/ai/narrative and swapped in. The old synchronous per-statement generate on page load
        # made this page hang (effectively "won't open") on big workbooks with a slow local model.
        body = (
            takeaway
            + _export_bar("risks")
            + _skipped_notice(skipped)
            + _risks_body(current, findings, cur_an.narrative, key, prov=prov)
            + '<script src="/static/panelkit.js"></script>'
        )
        return _page(st, "Risks & Opportunities", body, ask_schedule=key)

    @app.post("/fields/roles")
    def set_field_roles(
        wbs: str = Form(""),
        cost_account: str = Form(""),
        work_package: str = Form(""),
        next_url: str = Form("/groups"),
    ) -> RedirectResponse:
        """Map the WBS / Cost Account / Work Package ROLES to loaded fields (operator 2026-09-02).
        A value that no loaded file carries is dropped (never guessed); blank clears the role.
        Redirects to ``next_url`` when it is a local path, else to /groups."""
        st = session()
        offered = set(available_fields_union([s for _k, s in st.ordered_versions()]))
        wanted = {
            "wbs": wbs.strip(),
            "cost_account": cost_account.strip(),
            "work_package": work_package.strip(),
        }
        roles = {
            k: v for k, v in wanted.items() if v in offered and not (k == "wbs" and v == "WBS")
        }
        st.set_field_roles(roles)
        local = next_url.startswith("/") and not next_url.startswith("//")
        return RedirectResponse(url=next_url if local else "/groups", status_code=303)
