"""The /integrity page family - the Schedule Integrity & Change Forensics page.

Monolith split, phase 3 slice 4 (ADR-0358), extracted VERBATIM from ``web/app.py``: every
function, docstring and comment moves byte-for-byte, only the module boundary changes.

The seam is the AST transitive closure of the family's entry points, seeded by behaviour (the
``/integrity`` route's body builder). Here the closure IS the ``_integrity_*`` prefix pair -
``_integrity_header`` + ``_integrity_body``, 2 names / 402 lines - and its only external
referrer is ``create_app``, a route, which imports downward and stays put. Both routes that
serve the family (``/integrity`` and ``/export/{fmt}/integrity``) use only shared machinery
otherwise, so nothing descends into ``components.py`` this slice.

Layering: ``app`` -> ``integrity`` -> ``components`` -> ``chrome`` -> ``state`` -> engine/model.
Nothing here imports ``web.app``.
"""

from __future__ import annotations

import json
import logging
from urllib.parse import quote

from schedule_forensics.engine.change_effects import (
    ChangeEffect,
    _wd_text,
    compute_change_effects,
    duration_text,
)
from schedule_forensics.engine.cpm import (
    CPMError,
    CPMResult,
    offset_to_datetime,
)
from schedule_forensics.engine.manipulation import detect_manipulation
from schedule_forensics.engine.path_counterfactual import (
    compute_path_counterfactual,
)
from schedule_forensics.engine.recommendations import Finding
from schedule_forensics.model.schedule import Schedule
from schedule_forensics.reports.tables import Cell, Table
from schedule_forensics.web.chrome import _e
from schedule_forensics.web.components import (
    _pair_prov_chip,
    _panel_head,
    _shell_tools,
)


def _lag_chip(lag: int | None, per_day: int) -> str:
    """Signed lag text for a logic link (empty when no lag): whole days bare (``+2d``), a
    sub-day lag as fractional working days (never a collapsed ``+0d`` — the ADR-0366 rule)."""
    if not lag:
        return ""
    if lag % per_day == 0:
        return f" {lag // per_day:+d}d"
    return f" {'+' if lag > 0 else '-'}{_wd_text(abs(lag), per_day)}d"


def _duration_cells(e: ChangeEffect, was: int, now: int, per_day: int) -> tuple[str, str, str]:
    """Was, is now and the difference, in days of the clock each runs on. Between working and
    elapsed time no difference of the two numbers means anything (ADR-0593)."""
    before = duration_text(was, per_day, elapsed=e.prior_duration_elapsed)
    after = duration_text(now, per_day, elapsed=e.current_duration_elapsed)
    if e.prior_duration_elapsed != e.current_duration_elapsed:
        return before, after, "another clock"
    moved = duration_text(abs(now - was), per_day, elapsed=e.current_duration_elapsed)
    return before, after, f"{'+' if now > was else '-'}{moved}"


def _was_now(e: ChangeEffect, per_day: int) -> str:
    """The "was → is now" cell (operator 2026-08-08): the engine's STRUCTURED before→after
    fields rendered per kind — a duration as working days with the removed/added delta and the
    activity's % complete, a constraint as its two descriptors, a logic link as its identity
    and which side of the pair carries it. A row the engine gave no structure for shows the
    literal — sentinel, never a re-parse of the label and never a fabricated figure."""
    if (
        e.kind == "duration_restored"
        and e.prior_duration_minutes is not None
        and e.current_duration_minutes is not None
    ):
        was, now, delta_txt = _duration_cells(
            e, e.prior_duration_minutes, e.current_duration_minutes, per_day
        )
        if e.prior_duration_elapsed == e.current_duration_elapsed:
            longer = e.current_duration_minutes > e.prior_duration_minutes
            delta_txt += " added" if longer else " removed"
        pct = f"; {e.percent_complete:g}% complete" if e.percent_complete is not None else ""
        return f"was {was} → now {now} ({delta_txt}{pct})"
    if e.kind == "constraint_restored" and e.prior_constraint and e.current_constraint:
        pct = f"; {e.percent_complete:g}% complete" if e.percent_complete is not None else ""
        return f"was {e.prior_constraint} → now {e.current_constraint}{pct}"
    if e.kind in ("logic_restored", "logic_dropped") and len(e.citation_uids) == 2 and e.link_type:
        pred, succ = e.citation_uids
        link = f"{e.link_type}{_lag_chip(e.lag_minutes, per_day)} {pred}→{succ}"
        if e.kind == "logic_restored":
            return f"link {link} — was present, now removed"
        return f"link {link} — was absent, now added"
    return "—"


def _target_effect_html(e: ChangeEffect) -> str:
    """The signed target-finish effect cell — EXACTLY the change-effects table's rendering
    (whole days ``{:+d} wd``, a true sub-day mover as signed ``<1 wd``, else the muted
    "no effect"), factored so the logic diagram and the table can never disagree."""
    d = e.target_finish_delta_days
    m = e.target_finish_delta_minutes or d  # minutes, falling back to days
    cls = "fail" if m > 0 else "ok" if m < 0 else "muted"
    if d:
        return f"<b class={cls}>{d:+d} wd</b>"
    if m:
        # a true sub-day effect that rounds to 0 wd — signed, never "no effect"
        return f"<b class={cls}>{'+' if m > 0 else '-'}&lt;1 wd</b>"
    return "<span class=muted>no effect</span>"


def _logic_changes_panel(
    logic: list[ChangeEffect],
    skipped_logic: int,
    prior_sch: Schedule,
    cur_sch: Schedule,
    per_day: int,
    pair_prov: str,
    export_url: str,
) -> str:
    """The before→after logic diagram (operator 2026-08-08): every removed/added relationship
    drawn predecessor —TYPE lag→ successor with UIDs AND names, which side of the pair carries
    it, and the measured effect of reversing that one change on the target — the visual form of
    the SAME engine rows the change-effects table measures (one truth, never a second diff)."""
    if not logic and not skipped_logic:
        return ""
    prior_by = prior_sch.tasks_by_id
    cur_by = cur_sch.tasks_by_id
    n_rem = sum(1 for e in logic if e.kind == "logic_restored")
    n_add = len(logic) - n_rem
    rows = ""
    for e in logic:
        removed = e.kind == "logic_restored"
        pred, succ = e.citation_uids[0], e.citation_uids[1]

        def _node(uid: int, *, from_prior: bool) -> str:
            # a removed link's endpoints may exist only in the BASELINE (that absence is the
            # root cause this page now measures correctly) — name from the side that carries
            # the link, falling back to the other side, else the bare UID.
            primary = prior_by if from_prior else cur_by
            fallback = cur_by if from_prior else prior_by
            t = primary.get(uid) or fallback.get(uid)
            name = f" &middot; {_e(t.name)}" if t is not None and t.name else ""
            return f"<span class=logic-node data-no-i18n>UID {uid}{name}</span>"

        cls = "removed" if removed else "added"
        arrow_txt = _e(f"{e.link_type}{_lag_chip(e.lag_minutes, per_day)}")
        tag = "removed in B" if removed else "added in B"
        rows += (
            f'<div class="logic-row {cls}">'
            f"{_node(pred, from_prior=removed)}"
            f'<span class="logic-arrow {cls}" data-no-i18n>&#8212;{arrow_txt}&#8212;&#9654;</span>'
            f"{_node(succ, from_prior=removed)}"
            f'<span class="logic-tag {cls}">{tag}</span>'
            f"<span class=logic-effect>reverting: {_target_effect_html(e)} on target</span>"
            "</div>"
        )
    skip_note = (
        f"<p class=muted>{skipped_logic} further logic change(s) could not be individually "
        "measured — each is named in the skipped list in the change-effects panel above.</p>"
        if skipped_logic
        else ""
    )
    head = _panel_head(
        "Logic changes &mdash; before &rarr; after",
        tools=_shell_tools(
            export_title="Export the underlying change ledger (every change's was→now and "
            "measured effect) — opens in Excel"
        ),
        prov=pair_prov,
    )
    take = (
        f"{n_rem} relationship(s) removed and {n_add} added between A (baseline) and B "
        "(comparison), each with its measured effect on the target."
    )
    return f"""
<div class="panel logic-changes" data-export="{export_url}">{head}
<p class=sf-take data-no-i18n>{_e(take)}</p>
<p class=muted>Each row is one relationship drawn predecessor &rarr; successor (link type and
lag on the arrow). A <b class=fail>struck red</b> row existed in A and is gone in B &mdash;
reverting would restore it; a <b class=ok>green</b> row is new in B &mdash; reverting would
remove it. The chip on the right is the engine-measured working-day movement of the target's
finish if that one change were reversed.</p>
<div class=logic-diagram>{rows}</div>{skip_note}</div>"""


def _integrity_population_note(
    active: tuple[str, str, tuple[str, ...]],
    pops: list[tuple[str, str, tuple[str, ...]]],
    total_loaded: int,
) -> str:
    """The Project-population disclosure for /integrity when more than one Project is loaded
    (I-01, ADR-0457): which Project this page pairs inside, how many of the loaded files it
    holds, the other Projects by name with their version counts, and the switch form that
    returns HERE (the app sends ``Referrer-Policy: no-referrer``; ``next_url`` is explicit and
    validated server-side by ``/project/select``). A page that pairs "the loaded files" must
    never imply it saw all of them."""
    pid, title, keys = active
    others = [(p, t, k) for p, t, k in pops if p != pid]
    other_txt = " &middot; ".join(
        f"<b>{_e(t)}</b> ({len(k)} version{'s' if len(k) != 1 else ''})" for _p, t, k in others
    )
    opts = "".join(
        f'<option value="{_e(p)}"{" selected" if p == pid else ""}>{_e(t)} ({len(k)})</option>'
        for p, t, k in pops
    )
    return (
        '<div class="notice src-banner integrity-population" data-no-i18n>&#128193; Project '
        f"<b>{_e(title)}</b> holds {len(keys)} of the {total_loaded} loaded files &mdash; "
        "this page compares versions inside ONE Project (ADR-0258). Other Projects loaded: "
        f"{other_txt}. Switch: "
        '<form method=post action="/project/select" style="display:inline">'
        '<input type=hidden name=next_url value="/integrity">'
        f"<select name=pid data-sf-nexturl-submit>{opts}</select>"
        "<button type=submit class=btn-link>Go</button></form></div>"
    )


def _scope_phrase(scope: tuple[int, int, int, int], p_label: str, c_label: str) -> str:
    a, a_all, b, b_all = scope
    return (
        f"{a} of {a_all} activities in {p_label} and {b} of {b_all} in {c_label} are in scope "
        "of the active filter"
    )


def _integrity_header(
    prior: Schedule,
    current: Schedule,
    prior_cpm: CPMResult,
    current_cpm: CPMResult,
    findings: tuple[Finding, ...],
    scope: tuple[int, int, int, int] | None = None,
) -> str:
    """The Chapter-02 beat header for /integrity (Mission Ops rank 6, ADR-0298), modeled on the
    other chapter-header builders: a complete-sentence takeaway h1 + muted lede (the kicker
    itself comes from _page's spine resolution — "Schedule Integrity" is a Chapter 02 title).

    Presentation only, loaded-term guard territory: the takeaway COUNTS the engine's own
    findings for the chosen pair, quotes the worst ENGINE severity verbatim, and reads the
    finish movement from the two versions' engine-computed CPM finishes with the exact
    _what_changed_header wording ("moved out" / "pulled in" / "unchanged" — never an invented
    trend word)."""
    p_label = prior.source_file or prior.name
    c_label = current.source_file or current.name
    prior_fin = offset_to_datetime(prior.project_start, prior_cpm.project_finish, prior.calendar)
    cur_fin = offset_to_datetime(
        current.project_start, current_cpm.project_finish, current.calendar
    )
    fin_delta = (cur_fin.date() - prior_fin.date()).days
    if fin_delta > 0:
        fin = (
            f"; the computed finish moved out {fin_delta} day{'s' if fin_delta != 1 else ''} "
            "between them"
        )
    elif fin_delta < 0:
        n = -fin_delta
        fin = f"; the computed finish pulled in {n} day{'s' if n != 1 else ''} between them"
    else:
        fin = "; the computed finish is unchanged between them"
    # a REDUCE filter that leaves either side EMPTY is not "no findings" — no detector ran on
    # an empty population; the takeaway says what the filter left (ADR-0457)
    scope_empty = scope is not None and (scope[0] == 0 or scope[2] == 0)
    if scope_empty:
        takeaway = (
            f"The active filter leaves nothing to compare between {p_label} and {c_label} — "
            f"{_scope_phrase(scope, p_label, c_label)}; clear or change the filter."  # type: ignore[arg-type]
        )
    elif findings:
        severities = {str(f.severity) for f in findings}
        worst = next(
            (s for s in ("HIGH", "MEDIUM", "LOW", "INFO") if s in severities),
            str(findings[0].severity),
        )
        n_f = len(findings)
        takeaway = (
            f"{n_f} manipulation-pattern finding{'s' if n_f != 1 else ''} between {p_label} "
            f"and {c_label} — highest severity {worst}{fin}."
        )
    else:
        takeaway = f"No manipulation-pattern findings between {p_label} and {c_label}{fin}."
    if scope is not None and not scope_empty:
        takeaway += f" Reduce filter active: {_scope_phrase(scope, p_label, c_label)}."
    return (
        f'<h1 class="page-takeaway" data-no-i18n>{_e(takeaway)}</h1>'
        '<p class="page-lede">Version-over-version change forensics for one chosen pair '
        "&mdash; what changed between the baseline and the comparison, what each change did "
        "to the critical / driving path, and what the finish would have been without those "
        "changes. Every statement below is engine-computed and cited (file + UniqueID + "
        "task); this is analysis for review, not an accusation.</p>"
    )


def _integrity_body(
    schedules: list[Schedule],
    cpms: list[CPMResult],
    target_uid: int | None,
    *,
    baseline_idx: int,
    comparison_idx: int,
    raw_sizes: dict[int, int] | None = None,
) -> str:
    """Schedule Integrity & Change Forensics: cited manipulation findings for ONE chosen version
    pair + the counterfactual finish. ``raw_sizes`` (index → UNFILTERED activity count) is
    passed only while a reduce filter is active: the header then states the in-scope counts
    and an empty side is reported as "nothing to compare", never as "no findings" (ADR-0457).

    The operator picks exactly TWO files to compare (baseline A vs comparison B) — previously the
    page diffed EVERY consecutive pair, which on many large files ran a counterfactual CPM sweep
    per pair and, if any single pair produced an unsolvable revert, 500'd the whole page. Now one
    pair is analyzed at a time and every heavy compute is guarded, so it never crashes."""
    n = len(schedules)
    labels = [sch.source_file or sch.name for sch in schedules]
    # resolve the chosen pair; default to the two most recent (what changed last). Order prior ->
    # current chronologically (schedules are oldest-first) regardless of pick order, and never let
    # the two collapse to the same file. The baseline guard must also catch an OUT-OF-RANGE index
    # (e.g. comparison_idx==0 makes cur-1 == -1): a negative base would wrap to schedules[-1], the
    # NEWEST file, and silently render a chronologically REVERSED diff (Law 2 fidelity bug) — so we
    # re-pick an in-range neighbour whenever base is out of range or equal to cur.
    cur = comparison_idx if 0 <= comparison_idx < n else n - 1
    base = baseline_idx if 0 <= baseline_idx < n else cur - 1
    if base == cur or not (0 <= base < n):
        base = cur - 1 if cur > 0 else cur + 1
    prior_idx, cur_idx = (base, cur) if base < cur else (cur, base)
    prior_sch, cur_sch = schedules[prior_idx], schedules[cur_idx]
    # The pair's findings are computed ONCE, up front, so the Chapter-02 beat header can restate
    # them (Mission Ops rank 6) and the findings panel below renders the same tuple — one engine
    # call, one truth (never recomputed per panel).
    try:
        findings = detect_manipulation(
            cur_sch, prior_sch, current_cpm=cpms[cur_idx], prior_cpm=cpms[prior_idx]
        )
    except (CPMError, ValueError, KeyError) as exc:  # never 500 the page on one bad pair
        logging.getLogger("schedule_forensics").warning("integrity findings failed: %s", exc)
        findings = ()
    scope: tuple[int, int, int, int] | None = None
    if raw_sizes is not None:
        scope = (
            len(prior_sch.tasks),
            raw_sizes.get(prior_idx, len(prior_sch.tasks)),
            len(cur_sch.tasks),
            raw_sizes.get(cur_idx, len(cur_sch.tasks)),
        )
    scope_empty = scope is not None and (scope[0] == 0 or scope[2] == 0)
    header = _integrity_header(
        prior_sch, cur_sch, cpms[prior_idx], cpms[cur_idx], findings, scope=scope
    )
    # the 'A vs B' pair provenance chip (v1→v2 · SOURCE: a → b · DD d1 → d2), reused on every
    # shelled panel of this page — the same _pair_prov_chip vocabulary as /compare (rank 5)
    pair_prov = _pair_prov_chip(prior_sch, cur_sch, prior_idx + 1, cur_idx + 1)

    def _file_opts(selected: int) -> str:
        return "".join(
            f'<option value="{i}"{" selected" if i == selected else ""}>{_e(lb)}</option>'
            for i, lb in enumerate(labels)
        )

    banner_name = f"{labels[prior_idx]} → {labels[cur_idx]}"
    picker = (
        f"<label>Baseline (A) <select name=a>{_file_opts(prior_idx)}</select></label>"
        f"<label>Comparison (B) <select name=b>{_file_opts(cur_idx)}</select></label>"
        if n > 2
        else f'<input type=hidden name=a value="{prior_idx}"><input type=hidden name=b value="{cur_idx}">'
    )
    two_note = (
        "<p class=muted>Pick the <b>two</b> versions to compare — A (baseline) vs B (comparison). "
        "The analysis runs on that one pair.</p>"
        if n > 2
        else ""
    )
    # A/B picker panel wearing the panel-contract shell (rank 6): headline strip + ⛶ + the
    # pair provenance chip. The existing Excel (all findings) link stays — nothing removed.
    picker_head = _panel_head(
        "Version pair &mdash; baseline (A) vs comparison (B)",
        tools=_shell_tools(),
        prov=pair_prov,
    )
    # ONE export URL for the whole page (operator 2026-08-08): the existing findings endpoint,
    # now carrying the chosen pair (a/b) so the workbook adds the underlying change ledger +
    # logic changes for exactly this pair (legacy ?file= alone keeps the findings-only shape).
    export_url = (
        f"/export/xlsx/integrity?file={quote(labels[cur_idx], safe='')}&a={prior_idx}&b={cur_idx}"
    )
    controls = f"""
<div class=panel>{picker_head}<div class=integrity-file data-no-i18n>{_e(banner_name)}</div>
<p class=muted>Every statement below is engine-computed and cited (file + UniqueID + task) —
version-over-version changes and what each change did to the critical / driving path. This is
analysis for review, not an accusation: each finding's course of action asks the analyst to
confirm the change was authorized.</p>
{two_note}
<form method=get action=/integrity class=viz-controls>
{picker}
<button type=submit>Apply</button>
<a class=btn-link href="{export_url}">&#11015; Excel (findings + change ledger)</a>
</form></div>"""

    sections: list[str] = []
    pairs = [(prior_idx, schedules[prior_idx], schedules[cur_idx], cpms[prior_idx], cpms[cur_idx])]
    for i, prior, current, pcpm, ccpm in pairs:
        cur_i = (
            cur_idx  # section header uses the actual comparison index (pairs are not consecutive)
        )
        # `findings` was computed once above (the header restates the SAME tuple — one engine call)
        rows = ""
        findings_data: list[dict[str, object]] = []  # per-finding full citation UIDs for the drill
        for f in findings:
            cites = "; ".join(
                f"UID {c.unique_id} — {c.task_name}" for c in f.citations[:4] if c.unique_id
            )
            uids = [c.unique_id for c in f.citations if c.unique_id]
            fi = len(findings_data)
            findings_data.append({"title": f.title, "uids": uids})
            # clickable "view all N" opens a full, columnable, exportable chart of every cited
            # activity below the table (operator 2026-07-08) — no more truncated "(+66 more)".
            more = (
                f' <a href="#" class=cite-more data-finding="{fi}" '
                f'title="List all {len(uids)} cited activities in a chart you can add columns to '
                f'and export">(+{len(f.citations) - 4} more — view all {len(uids)})</a>'
                if len(f.citations) > 4
                else ""
            )
            rows += (
                f"<tr>"
                f'<td class="sev-{_e(f.severity)}">{_e(f.severity)}</td>'
                f"<td>{_e(f.title)}</td>"
                f"<td>{_e(f.detail)}</td>"
                f"<td class=muted>{_e(f.course_of_action)}</td>"
                f"<td class=cite>{_e(cites)}{more}</td></tr>"
            )
        findings_blob = json.dumps({"file": labels[cur_idx], "findings": findings_data}).replace(
            "<", "\\u003c"
        )
        findings_drill = (
            "<div id=findingsDrill class=findings-drill></div>"
            f'<script type="application/json" id=findingsData>{findings_blob}</script>'
            '<script src="/static/findings_drill.js"></script>'
            if findings_data
            else ""
        )
        # Per-change effect (operator 2026-07-08): revert EACH detected change one at a time and
        # re-run CPM to show its isolated working-day effect on the chosen target UID (or, when no
        # target is set, the last task on the critical path). This catches changes the path
        # counterfactual below misses — e.g. a removed predecessor link whose endpoints STAYED
        # critical (the 188→187 case), which nonetheless moves the target's finish.
        effects_html = ""
        try:
            eff = compute_change_effects(prior, current, ccpm, target_uid=target_uid)
        except (
            CPMError,
            ValueError,
            KeyError,
        ) as exc:  # defense in depth; the engine already guards
            logging.getLogger("schedule_forensics").warning("change effects failed: %s", exc)
            eff = None
        if eff is not None and eff.target_unavailable:
            # the chosen target cannot anchor a measurement — disclose it, never a silent
            # omission (audit F2, ADR-0369). No effect figure is shown rather than a wrong one.
            if eff.target_is_last_critical:
                why = (
                    "no activity on the current critical path carries CPM timings to anchor "
                    "the measurement"
                )
            else:
                who = f"UID {eff.target_uid}" + (
                    f" ({_e(eff.target_name)})" if eff.target_name else ""
                )
                why = (
                    f"the chosen focus activity {who} does not resolve to a scheduled activity "
                    f"in {_e(labels[cur_idx])} — it is absent, unscheduled, or a summary row"
                )
            effects_html = f"""
<div class="panel change-effects">{_panel_head("Effect of each change &mdash; target unavailable", tools=_shell_tools(), prov=pair_prov)}
<p class=muted>Per-change counterfactual effects could not be measured for this pair: {why}.
Pick a different focus activity (or clear the focus) to measure change effects here. No effect
figures are shown rather than a wrong figure.</p></div>"""
        elif eff is not None and (eff.per_change or eff.skipped_unsolvable or eff.skipped_capped):
            tgt_label = f"UID {eff.target_uid} ({_e(eff.target_name)})" + (
                " — the last task on the critical path" if eff.target_is_last_critical else ""
            )
            n_measured = len(eff.per_change)
            partial = bool(eff.skipped_unsolvable or eff.skipped_capped)
            # disclose any reverts we could not measure (Law 2: no silent drop)
            notes = []
            if eff.skipped_unsolvable:
                notes.append(
                    f"{eff.skipped_unsolvable} change(s) could not be measured individually — "
                    "reverting one alone reintroduces a logic cycle."
                )
            if eff.skipped_capped:
                cap_note = (
                    f"{eff.skipped_capped} further change(s) beyond the first {n_measured} were "
                    "not individually measured (large diff)."
                )
                if eff.skipped_capped_artifacts:
                    cap_note += (
                        f" {eff.skipped_capped_artifacts} of them match the MS Project "
                        "reschedule-artifact pattern (SNET stamped at the data date on an "
                        "incomplete task) — artifacts are measured last, so the cap starves "
                        "statusing noise, not deliberate changes."
                    )
                notes.append(cap_note)
            skip_note = f"<p class=muted>{' '.join(_e(x) for x in notes)}</p>" if notes else ""

            # the identities behind the skip counts (audit F2, ADR-0369): a count-only
            # disclosure hid WHICH changes went unmeasured — list each skipped revert verbatim
            def _skip_list(summary: str, skipped_labels: tuple[str, ...]) -> str:
                if not skipped_labels:
                    return ""
                items = "".join(f"<li>{_e(x)}</li>" for x in skipped_labels)
                return (
                    f"<details class=skipped-changes><summary>&#9432; {summary}</summary>"
                    f"<ul>{items}</ul></details>"
                )

            skip_note += _skip_list(
                f"the {eff.skipped_unsolvable} change(s) that could not be measured "
                "(click to list)",
                eff.skipped_unsolvable_labels,
            )
            skip_note += _skip_list(
                f"the {eff.skipped_capped} change(s) beyond the measurement cap (click to list)",
                eff.skipped_capped_labels,
            )
            if not eff.per_change:
                # every detected revert was skipped — disclose it instead of hiding the panel
                total_skipped = eff.skipped_unsolvable + eff.skipped_capped
                effects_html = f"""
<div class="panel change-effects">{_panel_head(f"Effect of each change on {tgt_label}", tools=_shell_tools(), prov=pair_prov)}
<p class=muted>{total_skipped} change(s) were detected between these versions but none could be
measured individually — reverting any one alone reintroduces a logic cycle. (Currently
{_e(eff.target_name)} finishes {_e(eff.actual_target_finish)}.)</p>{skip_note}</div>"""
            else:
                per_day = current.calendar.working_minutes_per_day or 480

                def _eff_rows(changes: list[ChangeEffect], *, per_day: int = per_day) -> str:
                    out = ""
                    # sort by the EXACT minute effect so a real sub-day effect outranks a true
                    # zero (audit F1 — round() made both read "no effect" and sort together)
                    for e in sorted(
                        changes,
                        key=lambda ce: (
                            -abs(ce.target_finish_delta_minutes or ce.target_finish_delta_days)
                        ),
                    ):
                        effect_txt = _target_effect_html(e)
                        pd_ = e.project_finish_delta_days
                        pm = e.project_finish_delta_minutes or pd_
                        if pd_:
                            proj_txt = f"{'+' if pd_ > 0 else ''}{pd_} wd"
                        elif pm:
                            proj_txt = f"{'+' if pm > 0 else '-'}&lt;1 wd"
                        else:
                            proj_txt = "0 wd"
                        cites = ", ".join(f"UID {u}" for u in e.citation_uids)
                        # the was→now cell (operator 2026-08-08): the engine's structured
                        # before→after specifics, next to the revert label they belong to
                        out += (
                            f"<tr><td>{_e(e.label)}</td>"
                            f"<td class=was-now data-no-i18n>{_e(_was_now(e, per_day))}</td>"
                            f"<td>{effect_txt}</td>"
                            f"<td>{proj_txt}</td>"
                            f"<td class=cite>{_e(cites)}</td></tr>"
                        )
                    return out

                # MS Project "reschedule uncompleted work" stamps an SNET constraint at the data
                # date on every incomplete task it pushes — dozens of REAL (never hidden) but
                # tool-generated constraint rows. Cluster them under an explanatory collapsible
                # so they don't read as deliberate manual constraint edits (operator 2026-07-09).
                artifacts = [e for e in eff.per_change if e.is_reschedule_artifact]
                genuine = [e for e in eff.per_change if not e.is_reschedule_artifact]
                eff_rows = _eff_rows(genuine)
                artifact_html = ""
                n_art_total = len(artifacts) + eff.skipped_capped_artifacts
                if artifacts:
                    # "no effect" counted on the EXACT minutes — a sub-day mover is not "no effect"
                    n_noeff = sum(
                        1
                        for e in artifacts
                        if not (e.target_finish_delta_minutes or e.target_finish_delta_days)
                    )
                    art_note = (
                        f"{n_art_total} constraint change(s) look like the MS Project "
                        "&ldquo;reschedule uncompleted work&rdquo; statusing artifact: the later "
                        "version carries a Start-No-Earlier-Than constraint stamped exactly at "
                        "its own data date. MS Project writes these automatically when "
                        "incomplete work is pushed past the status date &mdash; they are real "
                        "file differences, but usually a statusing side effect rather than "
                        "manual constraint edits. "
                        f"{n_noeff} of {len(artifacts)} have no effect on the target finish."
                    )
                    if eff.skipped_capped_artifacts:
                        art_note += (
                            f" {eff.skipped_capped_artifacts} further artifact-pattern change(s) "
                            "were detected but not individually measured (measurement cap; see "
                            "the note above) and are not in the table below."
                        )
                    artifact_html = f"""
<details class=artifact-cluster><summary>&#9432; {n_art_total} MS Project reschedule
artifact(s) &mdash; SNET stamped at the data date (click to expand)</summary>
<p class=muted>{art_note}</p>
<table class=integrity-table><tr><th scope=col>Change (reverted)</th>
<th scope=col>Was &rarr; is now</th>
<th scope=col>Effect on target finish</th><th scope=col>Effect on project finish</th>
<th scope=col>Citations</th></tr>{_eff_rows(artifacts)}</table></details>"""
                agg = eff.aggregate_target_finish_delta_days
                agg_m = eff.aggregate_target_finish_delta_minutes or agg
                agg_cls = "fail" if agg_m > 0 else "ok" if agg_m < 0 else "muted"
                if agg:
                    agg_val = f"{agg:+d} working day(s)"
                elif agg_m:
                    # sub-day aggregate (rounds to 0) — signed, never "+0 working day(s)"
                    agg_val = f"{'+' if agg_m > 0 else '-'}&lt;1 working day"
                else:
                    agg_val = f"{agg:+d} working day(s)"
                agg_txt = f"<b class={agg_cls}>{agg_val}</b>"
                # "all changes together" line — the aggregate folds in ONLY the individually-
                # measured reverts, so state that count honestly and, when any change was skipped/
                # capped, say the total EXCLUDES them rather than over-claiming "every change".
                scope_txt = (
                    f"the {n_measured} individually-measured change(s) reverted together (the "
                    "skipped change(s) noted below are excluded)"
                    if partial
                    else f"all {n_measured} change(s) reverted together"
                )
                agg_line = (
                    f" With {scope_txt}, {_e(eff.target_name)} would move {agg_txt} (currently "
                    f"{_e(eff.actual_target_finish)})."
                    if eff.aggregate_solved
                    else f" (Currently {_e(eff.target_name)} finishes "
                    f"{_e(eff.actual_target_finish)}; reverting these changes together would "
                    "reintroduce a logic cycle, so only the per-change effects above are shown.)"
                )
                main_table = (
                    "<table class=integrity-table><tr><th scope=col>Change (reverted)</th>"
                    "<th scope=col>Was &rarr; is now</th>"
                    "<th scope=col>Effect on target finish</th>"
                    "<th scope=col>Effect on project finish</th>"
                    f"<th scope=col>Citations</th></tr>{eff_rows}</table>"
                    if eff_rows
                    else "<p class=muted>Every change between these versions is an MS Project "
                    "reschedule artifact (see below).</p>"
                )
                # ⤓ EXCEL on this panel exports the UNDERLYING change ledger (operator
                # 2026-08-08): the same per-change rows — was→now, exact minutes, effects —
                # through the existing /export/{fmt}/integrity endpoint with the pair pinned.
                effects_html = f"""
<div class="panel change-effects" data-export="{export_url}">{_panel_head(f"Effect of each change on {tgt_label}", tools=_shell_tools(export_title="Export the underlying change ledger (every change's was→now and measured effect) — opens in Excel"), prov=pair_prov)}
<p class=muted>For each change below, the tool reverts <b>only that change</b> on the later version
and re-runs CPM. A <b class=fail>positive</b> value is the working-day slip the change
<b>hid</b> from the target's finish (restoring it would push the finish out that far); a
<b class=ok>negative</b> value means the change pushed the finish out.{agg_line}</p>{skip_note}
{main_table}{artifact_html}</div>"""
                # the before→after logic diagram (operator 2026-08-08) — built from the SAME
                # measured rows (genuine, non-artifact), so diagram and table cannot disagree
                logic_rows = [
                    e
                    for e in genuine
                    if e.kind in ("logic_restored", "logic_dropped")
                    and len(e.citation_uids) == 2
                    and e.link_type  # no structure → no diagram row (the — rule, never "None")
                ]
                n_skipped_logic = sum(
                    1
                    for lbl in (*eff.skipped_unsolvable_labels, *eff.skipped_capped_labels)
                    if " link " in lbl
                )
                effects_html += _logic_changes_panel(
                    logic_rows,
                    n_skipped_logic,
                    prior,
                    current,
                    per_day,
                    pair_prov,
                    export_url,
                )
        cf_html = ""
        try:
            cf = compute_path_counterfactual(prior, current, pcpm, ccpm, target_uid=target_uid)
        except (CPMError, ValueError, KeyError) as exc:
            logging.getLogger("schedule_forensics").warning("path counterfactual failed: %s", exc)
            cf = None
        if cf is not None and cf.reverted:
            # ADR-0462 (operator 2026-09-04): the delta is the engine's WORKING-day move (it was
            # a calendar-date subtraction printed as "working day(s)"), the project finish is
            # NAMED — it is the network's last activity, not the target — and the target line
            # carries its own working-day move, so two different dates on one panel read as
            # two different activities rather than as a contradiction.
            delta_txt = (
                f" — <b class=fail>{cf.finish_delta_days} working day(s)</b> of apparent"
                " recovery came from the changes themselves, not from performed work"
                if cf.finish_delta_days > 0
                else ""
            )
            finish_who = (
                f" (the network's last activity, UID {cf.finish_uid} "
                f"&ldquo;{_e(cf.finish_name or '')}&rdquo;)"
                if cf.finish_uid is not None
                else ""
            )
            reverted = ", ".join(str(r.uid) for r in cf.reverted[:12])
            # "exactly those changes" has two limits, and the reader is told where they bite (ADR-0586)
            notes = [f"UID {r.uid}: {r.note}" for r in cf.reverted if r.note]
            noted = f"<p class=muted>{_e('; '.join(notes))}.</p>" if notes else ""
            tgt = ""
            if cf.target_uid is not None and cf.target_counterfactual_finish:
                td = cf.target_delta_days
                if td is not None and td > 0:
                    tgt_delta = (
                        f" — <b class=fail>{td} working day(s)</b> of apparent recovery on the"
                        " target came from the changes themselves"
                    )
                elif td is not None and td < 0:
                    tgt_delta = f" — the changes pushed the target out <b>{-td} working day(s)</b>"
                elif td == 0:
                    tgt_delta = " — <b>no change</b> on the target"
                else:
                    tgt_delta = ""
                different = (
                    "<p class=muted>The project finish and the target are different activities,"
                    " so their two moves differ; each is the CPM re-run on the same reverted"
                    " network.</p>"
                    if cf.finish_uid is not None and cf.finish_uid != cf.target_uid
                    else ""
                )
                tgt = (
                    f"<p>Target UID {cf.target_uid} ({_e(cf.target_name or '')}): would have"
                    f" finished <b>{_e(cf.target_counterfactual_finish)}</b> instead of"
                    f" <b>{_e(cf.target_actual_finish or '')}</b>{tgt_delta}.</p>{different}"
                )
            cf_html = f"""
<div class="panel counterfactual">{_panel_head("Counterfactual — without these changes", tools=_shell_tools(), prov=pair_prov)}
<p>Activities left the critical/driving path after their own duration / logic / constraints
changed (UIDs {_e(reverted)}). Reverting exactly those changes and re-running CPM: the project
finish{finish_who} would have been <b>{_e(cf.counterfactual_finish)}</b> instead of the reported
<b>{_e(cf.actual_finish)}</b>{delta_txt}.</p>{noted}{tgt}</div>"""
        empty = (
            ""
            if rows
            else "<p class=muted>Nothing was compared under the active filter.</p>"
            if scope_empty
            else "<p class=muted>No manipulation-pattern findings between these two versions.</p>"
        )
        # Findings panel wearing the verdict-band wash (rank 6, the /compare rank-5 precedent):
        # the tone comes from the ENGINE's own worst severity (HIGH → --bad, any → --warn,
        # none → --ok) — never re-judged here — and the takeaway line only COUNTS the engine's
        # findings (loaded-term guard territory: no wording added around the engine's titles).
        severities = {str(f.severity) for f in findings}
        if "HIGH" in severities:
            band_cls = "vb-at-risk"
        elif severities:
            band_cls = "vb-watch"
        else:
            band_cls = "vb-on-track"
        if findings:
            worst = next(
                (s for s in ("HIGH", "MEDIUM", "LOW", "INFO") if s in severities),
                str(findings[0].severity),
            )
            n_f = len(findings)
            find_take = (
                f"{n_f} manipulation-pattern finding{'s' if n_f != 1 else ''} between these two "
                f"versions &mdash; highest severity {worst}; each finding, its course of action "
                "and its citations are the engine's own output, listed below."
            )
        elif scope_empty:
            find_take = (
                "The active filter leaves nothing to compare &mdash; "
                f"{_e(_scope_phrase(scope, labels[i], labels[cur_i]))}. "  # type: ignore[arg-type]
                "No detector ran on an empty population; clear or change the filter."
            )
        else:
            find_take = "No manipulation-pattern findings between these two versions."
        # ⤓ EXCEL rides the EXISTING /export/xlsx/integrity endpoint (exactly these findings —
        # never a dead link); the table is its own data drawer, so no ▦ DATA (the /evm precedent).
        # Since 2026-08-08 the page-level export_url pins the pair (a/b), so the workbook also
        # carries the underlying change ledger + logic changes for exactly this pair.
        find_head = _panel_head(
            f"{_e(labels[i])} &rarr; {_e(labels[cur_i])}",
            tools=_shell_tools(
                export_title="Export this pair's integrity findings + change ledger — opens "
                "in Excel"
            ),
            prov=pair_prov,
        )
        sections.append(f"""
<div class="panel verdict-band vb-stack {band_cls}" data-export="{export_url}">{find_head}
<p class=sf-take data-no-i18n>{find_take}</p>
{f"<table class=integrity-table><tr><th scope=col>Severity</th><th scope=col>Finding</th><th scope=col>Detail</th><th scope=col>Course of action</th><th scope=col>Citations</th></tr>{rows}</table>" if rows else empty}
{findings_drill}</div>
{effects_html}
{cf_html}""")

    if not sections:
        sections.append(
            "<div class=panel><p class=muted>No version pair matches the selected file.</p></div>"
        )
    return header + controls + "".join(sections) + '\n<script src="/static/panelkit.js"></script>'


def _ledger_was_now(e: ChangeEffect, per_day: int) -> tuple[str, str, str, str]:
    """The (was, is-now, delta, % complete) EXPORT cells for one measured change — the same
    structured engine fields the page's was→now column renders, split into columns an analyst
    can sort/filter. A row the engine gave no structure for shows the — sentinel (Law 2:
    missing shows —, never a fabricated figure)."""
    if (
        e.kind == "duration_restored"
        and e.prior_duration_minutes is not None
        and e.current_duration_minutes is not None
    ):
        pct = f"{e.percent_complete:g}%" if e.percent_complete is not None else "—"
        return (
            *_duration_cells(e, e.prior_duration_minutes, e.current_duration_minutes, per_day),
            pct,
        )
    if e.kind == "constraint_restored" and e.prior_constraint and e.current_constraint:
        pct = f"{e.percent_complete:g}%" if e.percent_complete is not None else "—"
        return (e.prior_constraint, e.current_constraint, "—", pct)
    if e.kind in ("logic_restored", "logic_dropped") and len(e.citation_uids) == 2 and e.link_type:
        link = (
            f"{e.link_type}{_lag_chip(e.lag_minutes, per_day)} "
            f"{e.citation_uids[0]}→{e.citation_uids[1]}"
        )
        if e.kind == "logic_restored":
            return (f"link {link}", "removed", "—", "—")
        return ("no link", f"link {link} added", "—", "—")
    return ("—", "—", "—", "—")


def _integrity_ledger_tables(
    prior: Schedule,
    current: Schedule,
    current_cpm: CPMResult,
    target_uid: int | None,
) -> tuple[Table, ...]:
    """The underlying change-ledger tables for ONE chosen pair (operator 2026-08-08): every
    measured change with its was→now specifics, exact minute deltas and per-change effects on
    the chosen target and the project finish; every skipped revert NAMED (never count-only);
    the aggregate line when the joint re-solve succeeded; and the logic changes as their own
    sheet. Engine truth only — the same ``compute_change_effects`` call the page renders, so
    workbook and page can never disagree."""
    try:
        eff = compute_change_effects(prior, current, current_cpm, target_uid=target_uid)
    except (CPMError, ValueError, KeyError) as exc:
        logging.getLogger("schedule_forensics").warning("ledger export failed: %s", exc)
        eff = None
    if eff is None:
        return (Table("Change ledger", ("Note",), (("No changes detected between this pair.",),)),)
    if eff.target_unavailable:
        note = (
            f"The chosen focus activity UID {eff.target_uid} does not resolve to a scheduled "
            "activity in the comparison version — no change effects were measured (no figure "
            "is exported rather than a wrong one). Pick a different focus, or clear it."
        )
        return (Table("Change ledger", ("Note",), ((note,),)),)
    per_day = current.calendar.working_minutes_per_day or 480
    tgt = f"UID {eff.target_uid} ({eff.target_name})" + (
        " — last task on the critical path" if eff.target_is_last_critical else ""
    )
    headers = (
        "Kind",
        "Change (reverted)",
        "Was",
        "Is now",
        "Delta",
        "% complete",
        f"Effect on target {tgt} (wd)",
        "Effect on target (working min)",
        "Effect on project finish (wd)",
        "Effect on project finish (working min)",
        "MS Project reschedule artifact",
        "Citations (UniqueID)",
    )
    rows: list[tuple[Cell, ...]] = []
    ordered = sorted(
        eff.per_change,
        key=lambda ce: -abs(ce.target_finish_delta_minutes or ce.target_finish_delta_days),
    )
    for e in ordered:
        was, now, delta, pct = _ledger_was_now(e, per_day)
        rows.append(
            (
                e.kind,
                e.label,
                was,
                now,
                delta,
                pct,
                e.target_finish_delta_days,
                e.target_finish_delta_minutes,
                e.project_finish_delta_days,
                e.project_finish_delta_minutes,
                "yes" if e.is_reschedule_artifact else "",
                ", ".join(str(u) for u in e.citation_uids),
            )
        )
    if eff.per_change and eff.aggregate_solved:
        partial = bool(eff.skipped_unsolvable or eff.skipped_capped)
        agg_label = f"ALL {len(eff.per_change)} MEASURED CHANGE(S) REVERTED TOGETHER" + (
            " (skipped changes excluded)" if partial else ""
        )
        rows.append(
            (
                "aggregate",
                agg_label,
                "—",
                "—",
                "—",
                "—",
                eff.aggregate_target_finish_delta_days,
                eff.aggregate_target_finish_delta_minutes,
                eff.aggregate_project_finish_delta_days,
                eff.aggregate_project_finish_delta_minutes,
                "",
                "",
            )
        )
    for lbl in eff.skipped_unsolvable_labels:
        rows.append(
            (
                "skipped — cyclic revert (unmeasurable)",
                lbl,
                "—",
                "—",
                "—",
                "—",
                None,
                None,
                None,
                None,
                "",
                "",
            )
        )
    for lbl in eff.skipped_capped_labels:
        rows.append(
            (
                "skipped — beyond measurement cap",
                lbl,
                "—",
                "—",
                "—",
                "—",
                None,
                None,
                None,
                None,
                "",
                "",
            )
        )
    ledger = Table("Change ledger", headers, tuple(rows))

    logic_headers = (
        "Change",
        "Predecessor UID",
        "Predecessor name",
        "Link",
        "Lag",
        "Successor UID",
        "Successor name",
        "Effect on target (wd)",
        "Effect on target (working min)",
        "Effect on project finish (wd)",
    )
    prior_by = prior.tasks_by_id
    cur_by = current.tasks_by_id
    logic_rows: list[tuple[Cell, ...]] = []
    for e in ordered:
        if e.kind not in ("logic_restored", "logic_dropped") or len(e.citation_uids) != 2:
            continue
        removed = e.kind == "logic_restored"
        pred, succ = e.citation_uids[0], e.citation_uids[1]
        primary, fallback = (prior_by, cur_by) if removed else (cur_by, prior_by)
        p_t = primary.get(pred) or fallback.get(pred)
        s_t = primary.get(succ) or fallback.get(succ)
        logic_rows.append(
            (
                "removed in comparison" if removed else "added in comparison",
                pred,
                p_t.name if p_t is not None else "—",
                e.link_type or "—",
                _lag_chip(e.lag_minutes, per_day).strip() or "0d",
                succ,
                s_t.name if s_t is not None else "—",
                e.target_finish_delta_days,
                e.target_finish_delta_minutes,
                e.project_finish_delta_days,
            )
        )
    if logic_rows:
        return (ledger, Table("Logic changes", logic_headers, tuple(logic_rows)))
    return (ledger,)
