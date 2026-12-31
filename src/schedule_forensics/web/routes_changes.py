"""What changed between two versions, and what drives the finish.

Moved out of ``create_app()`` word for word (ADR-0599): :func:`register_changes` holds the routes
as closures over the app and the shared kit, as ``create_app()`` did.
"""

from __future__ import annotations

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse, Response

from schedule_forensics.engine import compute_driving_slack
from schedule_forensics.engine.cpm import CPMError
from schedule_forensics.engine.manipulation import detect_manipulation
from schedule_forensics.engine.path_counterfactual import compute_path_counterfactual
from schedule_forensics.engine.path_evolution import compute_path_evolution
from schedule_forensics.reports.tables import (
    Table,
    TableSet,
    driving_table,
    findings_table,
    path_evolution_tables,
)
from schedule_forensics.web.chrome import _e, _page
from schedule_forensics.web.compare import _compare_body, _what_changed_header
from schedule_forensics.web.components import (
    _EVO_TIER_LABEL,
    _TS_CAPTION_MARK,
    _export_bar,
    _focus_panel,
    _sources_line,
)
from schedule_forensics.web.driving import _driving_data, _driving_path_body, _whole_schedule_data
from schedule_forensics.web.evolution import (
    _EVO_TIER_SELECT,
    _evolution_body,
    _evolution_data,
    _evolution_export_scope,
    _evolution_state_qs,
    _evolution_tier_data,
    _how_stable_header,
    _optioned_versions,
    _stability_panels,
    _trace_options_form,
    _whatif_added_rows,
)
from schedule_forensics.web.integrity import (
    _integrity_body,
    _integrity_ledger_tables,
    _integrity_population_note,
)
from schedule_forensics.web.path import _path_body, _what_drives_header
from schedule_forensics.web.routekit import RouteKit, _find_schedule, _parse_uid
from schedule_forensics.web.state import _iso_date

#: ADR-0265: driving-tiers drill columns whose values are SOLVED (stored-network dates/float/
#: criticality) — dropped from the drill and its Excel while the counterfactual trace options
#: are active, so a re-solved view never mixes in stored-basis figures. Labels as the drill
#: sends them in ``cols``; the basis-independent INPUT columns (durations, %, WBS, resources,
#: baselines, custom fields) always remain.
_SOLVE_DEPENDENT_COLS = frozenset({"Start", "Finish", "Total float (d)", "Critical"})


def register_changes(app: FastAPI, kit: RouteKit) -> None:
    """Add this family's routes to ``app``."""
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _export_response = kit.export_response
    _bad_format = kit.bad_format

    @app.get("/api/driving/{name}")
    def driving_json(
        name: str,
        # target 0 / absent = the COMPLETE schedule (operator 2026-08-20): /path opens on the
        # whole plan and a UID click retargets; a positive target traces exactly as before.
        target: int = Query(0),
        secondary: int = Query(10),
        tertiary: int = Query(20),
        direction: str = Query("predecessors"),
        range_mode: str = Query("all"),
        range_days: int = Query(0),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
        drag: int = Query(0),
    ) -> JSONResponse:
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        try:
            a = st.analysis_for(name, sch)
        except CPMError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        # pair the schedule with the SAME scope as its cpm: tracing the raw (unscoped) network
        # against a scoped cpm would mix a filtered/target-truncated timing set onto the full
        # task list. a.scoped IS the object the cpm was computed from (ADR-0263 — one source,
        # no second lock window a concurrent scope change could slip between).
        cpm = a.cpm
        scoped = a.scoped
        # target <= 0 → the whole-schedule default view; the trace builder stays untouched
        # (its payload is byte-pinned under the SSI option flags, ADR-0251).
        payload = (
            _whole_schedule_data(scoped, cpm)
            if target <= 0
            else _driving_data(
                scoped,
                cpm,
                target,
                secondary,
                tertiary,
                direction=direction,
                range_mode=range_mode,
                range_days=range_days,
                ignore_constraints=bool(ignore_constraints),
                ignore_leveling=bool(ignore_leveling),
                with_drag=bool(drag),
            )
        )
        # HIGHLIGHT mode (feature #10): the session filter's match set for THIS file, so the grid
        # marks matching rows/bars instead of dropping non-matches (None when not highlighting).
        marked = st.highlight_uids(sch)
        if marked is not None:
            payload["highlight_uids"] = sorted(marked)
        return JSONResponse(payload)

    def _resolve_pair_indices(n: int, a: int, b: int) -> tuple[int, int]:
        """Resolve the operator's A/B pick over ``n`` data-date-ordered versions (operator
        2026-08-20 — "select any two schedules", the /integrity precedent verbatim).

        Defaults to the two most recent. Ordered prior → current chronologically regardless
        of pick order, and the two can never collapse to one file. The baseline guard also
        catches an OUT-OF-RANGE index (e.g. ``b==0`` makes ``cur-1 == -1``): a negative base
        would wrap to ``schedules[-1]``, the NEWEST file, and silently render a
        chronologically REVERSED diff (a Law-2 fidelity bug), so an in-range neighbour is
        re-picked whenever base is out of range or equal to cur."""
        cur = b if 0 <= b < n else n - 1
        base = a if 0 <= a < n else cur - 1
        if base == cur or not (0 <= base < n):
            base = cur - 1 if cur > 0 else cur + 1
        return (base, cur) if base < cur else (cur, base)

    @app.get("/compare", response_class=HTMLResponse)
    def compare(a: int = Query(-1), b: int = Query(-1)) -> HTMLResponse:
        """What changed between TWO versions — any two (operator 2026-08-20): ``a``/``b`` are
        baseline / comparison indices into the data-date-ordered analyzable list, defaulting
        to the two most recent (yesterday's behavior, byte-compatible: the bare URL emits the
        bare export target)."""
        st = session()
        if len(st.schedules) < 2:
            return _page(
                st, "Compare", "<div class=panel>Load at least two versions to compare.</div>"
            )
        # Forensic order is by data date (the Acumen/SSI ProjectTimeNow pattern), not load
        # order; unschedulable versions (e.g. a logic cycle) are skipped, never a 500.
        # PAIR versions (ADR-0371, the ADR-0370 exposure sweep): the whole page is a version-
        # PAIR diff (diff_versions header, manipulation signals, focus rows), so the Target UID
        # must never truncate the populations being diffed — the truncated pair fabricated
        # "removed" activities/links from cone membership and hid real edits outside the cone.
        schedules, cpms, skipped = _pair_versions()
        if len(schedules) < 2:
            return _page(
                st,
                "Compare",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least two analyzable versions to compare.</div>",
            )
        n = len(schedules)
        prior_idx, cur_idx = _resolve_pair_indices(n, a, b)
        prior, current = schedules[prior_idx], schedules[cur_idx]
        default_pair = (prior_idx, cur_idx) == (n - 2, n - 1)
        # the ADR-0320 emit-only-non-default rule: a bare /compare keeps its exact byte shape
        # (export target, chip ordinals) so every existing pin and remembered URL still holds.
        export_qs = "" if default_pair else f"?a={prior_idx}&amp;b={cur_idx}"
        picker = ""
        if n > 2:
            labels = [sch.source_file or sch.name for sch in schedules]
            opts_a = "".join(
                f'<option value="{i}"{" selected" if i == prior_idx else ""}>{_e(lb)}</option>'
                for i, lb in enumerate(labels)
            )
            opts_b = "".join(
                f'<option value="{i}"{" selected" if i == cur_idx else ""}>{_e(lb)}</option>'
                for i, lb in enumerate(labels)
            )
            picker = (
                "<form method=get action=/compare class=viz-controls>"
                f"<label>Baseline (A) <select name=a>{opts_a}</select></label>"
                f"<label>Comparison (B) <select name=b>{opts_b}</select></label>"
                "<button type=submit>Apply</button>"
                "<span class=muted>Pick any two versions — the whole page compares that "
                "pair (chronological order is kept automatically).</span></form>"
            )
        body = (
            _what_changed_header(prior, current, cpms[prior_idx], cpms[cur_idx])
            + picker
            + _export_bar("compare" + export_qs.replace("&amp;", "&"))
            + _skipped_notice(skipped)
            + _sources_line([prior, current])
            + _compare_body(
                prior,
                current,
                cpms[prior_idx],
                cpms[cur_idx],
                # the pair chip's v-ordinals: position in the data-date-ordered solvable list
                vfrom=prior_idx + 1,
                vto=cur_idx + 1,
                export_qs=export_qs,
            )
        )
        if st.target_uid is not None:
            body += _focus_panel([prior, current], [cpms[prior_idx], cpms[cur_idx]], st.target_uid)
        # the panel-contract toolbar behavior (⛶ / ⤓) — a PER-PAGE include (rank-5 law:
        # markup alone is not evidence; the script must actually load on /compare)
        body += '\n<script src="/static/panelkit.js"></script>'
        return _page(st, "Compare", body)

    @app.get("/path", response_class=HTMLResponse)
    def path_view() -> HTMLResponse:
        st = session()
        if not st.schedules:
            return _page(
                st,
                "Path Analysis",
                "<div class=panel>Load a schedule to run the path analysis.</div>",
            )
        keys = [k for k, _ in st.ordered_versions()]
        header = ""
        if keys:  # anchor "What drives the date" on the latest version (ADR-0199)
            lkey = keys[-1]
            try:
                header = _what_drives_header(
                    st.schedules[lkey], st.analysis_for(lkey, st.schedules[lkey])
                )
            except CPMError:
                header = ""
        return _page(
            st, "Path Analysis", _TS_CAPTION_MARK + header + _path_body(keys, st.target_uid)
        )

    @app.get("/evolution", response_class=HTMLResponse)
    def evolution_view(
        target: str | None = Query(None),
        tier: str = Query("off"),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
        cf_a: int = Query(-1),
        cf_b: int = Query(-1),
    ) -> HTMLResponse:
        st = session()
        # PAIR versions (ADR-0371): every panel here diffs a version pair — path_evolution's
        # entered/left + per-step signals, the counterfactual, the what-if tables. The focus
        # semantics are delivered by the target_uid ANCHOR (the 0-driving-slack chain to the
        # target), never by truncating the populations being diffed.
        schedules, cpms, skipped = _pair_versions()
        if len(schedules) < 2:
            return _page(
                st,
                "Critical-Path Evolution",
                _skipped_notice(skipped)
                + "<div class=panel>Load at least two analyzable versions to watch the "
                "critical path evolve.</div>",
            )
        uid = _parse_uid(target) if target is not None else st.target_uid
        schedules, cpms, opt_banner = _optioned_versions(
            schedules,
            cpms,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        opt_form = _trace_options_form(
            "/evolution",
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
            keep={"target": target or "", "tier": tier},
        )
        # ADR-0320: the ⤓ links carry the LIVE page state (focus / tier / trace options), so
        # the export route can honor the options banner's "including the Excel exports" line
        # for THIS render; a stateless render keeps the bare path byte-identical.
        export_qs = _evolution_state_qs(
            target=target,
            tier=tier,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        # ALL solvable versions for the stability band -- a separate population from the PAIR
        # above, deliberately (ADR-0371 pairs; ADR-0427's band spans the history).
        all_schedules, all_cpms, _all_skipped = _solvable_versions()
        header = _how_stable_header(compute_path_evolution(schedules, cpms, target_uid=uid))
        return _page(
            st,
            "Critical-Path Evolution",
            _TS_CAPTION_MARK
            + header
            + _export_bar("evolution" + (f"?{export_qs}" if export_qs else ""))
            + _skipped_notice(skipped)
            + opt_banner
            + opt_form
            + _sources_line(schedules)
            # ADR-0427: the prototype's Chapter-04 stability band (panels 1-4) sits ABOVE the
            # pair-scoped panels. It is drawn from ALL solvable versions, not the pair, because
            # "how stable is the path" is a question about the whole loaded history -- and every
            # one of its takeaways says so, per ADR-0420's mixed-population rule.
            + (_stability_panels(all_schedules, all_cpms) if len(all_schedules) >= 2 else "")
            + _evolution_body(
                schedules,
                cpms,
                uid,
                tier,
                cf_a=cf_a,
                cf_b=cf_b,
                ignore_constraints=bool(ignore_constraints),
                ignore_leveling=bool(ignore_leveling),
            ),
        )

    @app.get("/integrity", response_class=HTMLResponse)
    def integrity_view(
        a: int = Query(-1),
        b: int = Query(-1),
        file: str = Query(""),
    ) -> HTMLResponse:
        """Schedule Integrity & Change Forensics — the tool's namesake page (operator
        2026-07-08): manipulation-pattern findings for one CHOSEN version pair and the
        counterfactual "what the finish would have been without those changes". ``a``/``b`` are
        the baseline / comparison file indices (operator: pick exactly two files to compare when
        more are loaded); ``file`` is honored for back-compat (comparison label -> its
        predecessor). The custom-field exception filter was removed (operator 2026-07-09: "the
        Exception Field makes no sense")."""
        st = session()
        # PAIR versions (operator 2026-08-08): the diff/findings/counterfactuals must see the
        # two versions' REAL networks — the session Target UID anchors the measurement inside
        # _integrity_body, it must never truncate the populations being diffed (_pair_versions).
        schedules, cpms, skipped = _pair_versions()
        # I-01 (operator 2026-09-03, ADR-0457): with more than one Project loaded this page
        # pairs ONLY the active Project's versions (ADR-0258). A testimony surface must SAY so
        # — which Project, how many of the loaded files it holds, where the others are — and
        # never tell the operator to "load two versions" while the other version sits loaded
        # in another Project one switch away.
        active = st.active_population()
        with st._lock:
            pops = st.populations()
        project_note = (
            _integrity_population_note(active, pops, len(st.all_versions()))
            if active is not None and len(pops) > 1
            else ""
        )
        if len(schedules) < 2:
            if project_note:
                body = (
                    "<div class=panel>Integrity findings compare two versions inside ONE "
                    f"Project, and Project <b>{_e(active[1])}</b> has "  # type: ignore[index]
                    f"{len(schedules)} solvable version{'s' if len(schedules) != 1 else ''}. "
                    "Switch to a Project that holds two or more, or — if these files are "
                    "updates of one schedule — combine them on "
                    '<a class=btn-link href="/portfolio">Portfolio</a>.</div>'
                )
            else:
                body = (
                    "<div class=panel>Load at least two versions of the schedule — integrity "
                    "findings are version-over-version comparisons (what changed, and what "
                    "the change did to the critical path).</div>"
                )
            return _page(st, "Schedule Integrity", _skipped_notice(skipped) + project_note + body)
        # back-compat: a bare ?file=<label> means "compare that file to its predecessor"
        if b < 0 and file:
            labels = [sch.source_file or sch.name for sch in schedules]
            if file in labels:
                b = labels.index(file)
                a = b - 1
        # a REDUCE filter narrows the pair the detectors see (a role-named criterion with no
        # mapping matches NOTHING — ADR-0450): the page states the in-scope counts, and an
        # empty side never reads as "no findings" (ADR-0457)
        raw_sizes: dict[int, int] | None = None
        if st.filter_mode != "highlight" and (st.active_filter or st.active_saved_filter):
            # _pair_versions walks ordered_versions() in order and drops the skipped keys, so
            # the surviving raw schedules line up with ``schedules`` by index
            kept = [sch for key, sch in st.ordered_versions() if key not in skipped]
            raw_sizes = {i: len(sch.tasks) for i, sch in enumerate(kept[: len(schedules)])}
        return _page(
            st,
            "Schedule Integrity",
            _skipped_notice(skipped)
            + project_note
            + _integrity_body(
                schedules,
                cpms,
                st.target_uid,
                baseline_idx=a,
                comparison_idx=b,
                raw_sizes=raw_sizes,
            ),
        )

    @app.get("/api/evolution")
    def evolution_json(
        target: str | None = Query(None),
        tier: str = Query("off"),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
    ) -> JSONResponse:
        """The stepper's feed. ADR-0265 (closing the ADR-0251 disclosure): it accepts the SAME
        counterfactual trace options as the /evolution page, so the client-fetched chart and
        the server-rendered panels share ONE basis. Defaults reproduce the stored-schedule
        payload byte-for-byte (the /mission wall passes no options). PAIR versions (ADR-0371):
        the stepper diffs version pairs, so the target anchors and never truncates."""
        st = session()
        schedules, cpms, _skipped = _pair_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two analyzable versions"}, status_code=400)
        uid = _parse_uid(target) if target is not None else st.target_uid
        schedules, cpms, _banner = _optioned_versions(
            schedules,
            cpms,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        if tier in _EVO_TIER_SELECT:
            return JSONResponse(_evolution_tier_data(schedules, cpms, uid, tier))
        return JSONResponse(_evolution_data(schedules, cpms, uid))

    @app.get("/driving-path", response_class=HTMLResponse)
    def driving_path_view(
        source: str | None = Query(None),
        target: str | None = Query(None),
        file: str = Query(""),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
    ) -> HTMLResponse:
        st = session()
        schedules, cpms, skipped = _solvable_versions()
        if not schedules:
            return _page(
                st,
                "Driving Path",
                "<div class=panel>Load a schedule to trace the driving path between two "
                "activities.</div>",
            )
        # per-file scope (operator 2026-07-08): the driving path can differ between files, so
        # the operator picks WHICH loaded version to trace; default stays every version of the
        # ACTIVE project. Options are the FILENAMES (source_file), not the internal project
        # name — every version of the same project carries the same name, so the picker read as
        # N identical entries (operator 2026-07-09: "They all say the same thing"). Widened to
        # EVERY loaded schedule across projects (operator 2026-08-21): the option value is the
        # session KEY (unique where labels can collide across folders), the display stays the
        # filename, and ?file= accepts key OR legacy label via _find_schedule.
        file_options = [
            (v.key, s.source_file or s.name, p.title)
            for p in st.projects()
            for v in p.versions
            if (s := st.schedules.get(v.key)) is not None  # one atomic read per key (D18)
        ]
        file_key = ""
        if file:
            fkey, fsch = _find_schedule(st, file)
            if fkey is not None and fsch is not None:
                try:
                    scoped_sel, cpm_sel = st.cpm_scoped_for(fkey, fsch)
                    schedules, cpms, skipped = [scoped_sel], [cpm_sel], []
                    file_key = fkey
                except CPMError:
                    # the chosen file cannot solve — name it and fall back to the population
                    skipped = [*skipped, fkey]
        src = _parse_uid(source)
        tgt = _parse_uid(target)
        # the session KEY of the last displayed version — the Excel trace export route looks
        # schedules up by session key, NOT by internal project name (which the old link used
        # and which 404'd whenever the filename-derived key differed from the project name).
        # A chosen file IS its own key, cross-project included; the population fallback stays
        # the active project's latest.
        export_key: str | None
        if file_key:
            export_key = file_key
        else:
            last_label = schedules[-1].source_file or schedules[-1].name
            export_key = next(
                (k for k, s in st.ordered_versions() if (s.source_file or s.name) == last_label),
                None,
            )
        schedules, cpms, opt_banner = _optioned_versions(
            schedules,
            cpms,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        body = (
            _TS_CAPTION_MARK
            + _skipped_notice(skipped)
            + opt_banner
            + _driving_path_body(
                schedules,
                cpms,
                src,
                tgt,
                ignore_constraints=bool(ignore_constraints),
                ignore_leveling=bool(ignore_leveling),
                file_options=file_options,
                selected_file=file_key,
                export_key=export_key,
                whole_schedule_below=tgt is None,
            )
        )
        if tgt is None:
            # the operator's default view (2026-08-21): the COMPLETE schedule of the chosen
            # file (else the active project's latest) — the SAME workspace /path renders, same
            # default columns, its Schedule select offering every loaded key so any Project's
            # schedule is one pick away. Only in the no-target state: a traced page belongs to
            # the tiers/corridor views (and to their single panelkit include).
            all_keys = [k for k, _ in st.all_versions()]
            ordered_keys = [k for k, _ in st.ordered_versions()]
            active_latest = ordered_keys[-1] if ordered_keys else None
            body += _path_body(all_keys, None, selected=file_key or active_latest)
        return _page(st, "Driving Path", body)

    @app.get("/export/{fmt}/path/{name}")
    def export_path(
        fmt: str,
        name: str,
        target: int = Query(...),
        secondary: int = Query(10),
        tertiary: int = Query(20),
        cols: str = Query(""),
        direction: str = Query("predecessors"),
        range_mode: str = Query("all"),
        range_days: int = Query(0),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
        drag: int = Query(0),
        basis: str = Query("stored"),
    ) -> Response:
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        sch = st.schedules.get(name)
        if sch is None:
            return JSONResponse({"error": "not found"}, status_code=404)
        try:
            cpm = st.analysis_for(name, sch).cpm
        except CPMError as exc:
            return JSONResponse({"error": str(exc)}, status_code=422)
        # ADR-0265: ``basis=resolve`` (the /driving-path page's link) runs this export on the
        # page's COUNTERFACTUAL re-solved network — the same _optioned_versions transform the
        # tiers panel shows — so the downloaded trace mirrors the screen. The trace's own
        # family-A flags are then OFF (the transform already embodies them at the network
        # level). Default ``stored`` keeps the SSI-parity stored-date trace byte-identical.
        counterfactual = basis == "resolve" and bool(ignore_constraints or ignore_leveling)
        if counterfactual:
            opt_s, opt_c, _b = _optioned_versions(
                [sch],
                [cpm],
                ignore_constraints=bool(ignore_constraints),
                ignore_leveling=bool(ignore_leveling),
            )
            sch, cpm = opt_s[0], opt_c[0]
        data = _driving_data(
            sch,
            cpm,
            target,
            secondary,
            tertiary,
            direction=direction,
            range_mode=range_mode,
            range_days=range_days,
            ignore_constraints=bool(ignore_constraints) and not counterfactual,
            ignore_leveling=bool(ignore_leveling) and not counterfactual,
            with_drag=bool(drag),
        )
        rows = data.get("rows") or []
        if not rows:
            return JSONResponse({"error": str(data.get("note", "no path"))}, status_code=422)
        # selected custom-field columns to mirror the grid (ADR-0095): only the schedule's own
        # mapped fields, in the order requested, deduped.
        valid = set(sch.custom_field_labels)
        custom_labels = list(
            dict.fromkeys(c for c in (s.strip() for s in cols.split(",")) if c in valid)
        )
        title = f"Path analysis - {sch.name}" + (
            " (counterfactual re-solve basis - ADR-0265)" if counterfactual else ""
        )
        tableset = TableSet(
            title,
            (driving_table(rows, target, custom_labels),),  # type: ignore[arg-type]
        )
        return _export_response(fmt, tableset, f"{name}-path-uid{target}")

    @app.get("/export/{fmt}/driving-tiers/{name}")
    def export_driving_tiers(
        fmt: str,
        name: str,
        target: int = Query(...),
        cols: str = Query(""),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
    ) -> Response:
        """Every activity driving ``target`` in one file, bucketed by driving-slack tier, with a
        Tier + Slack(d) column and any extra fields the operator toggled on — the Driving-Path
        tiers chart's Excel export (operator #72). Rows are ordered driving → secondary → tertiary,
        then by slack then UID (matching the on-screen buckets). The export honours the same
        ``ignore_constraints`` / ``ignore_leveling`` trace options as the page, so the downloaded
        tier membership + slack are computed on the SAME network the panel shows (ADR-0174)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        key, sch = _find_schedule(st, name)  # accept the session key OR the display label
        if key is None or sch is None:
            return JSONResponse({"error": "unknown schedule"}, status_code=404)
        if target not in sch.tasks_by_id:
            return JSONResponse({"error": "target not in schedule"}, status_code=404)
        try:
            analysis = st.analysis_for(key, sch)
            # re-solve with the active trace options (constraints stripped / dates cleared), exactly
            # as _driving_tiers_panel does, so the exported tier/slack match the on-screen table
            # rather than the stored network (ADR-0174). No options => the originals, untouched.
            opt_scheds, opt_cpms, _banner = _optioned_versions(
                [sch],
                [analysis.cpm],
                ignore_constraints=bool(ignore_constraints),
                ignore_leveling=bool(ignore_leveling),
            )
            osch, ocpm = opt_scheds[0], opt_cpms[0]
            results = compute_driving_slack(osch, target, cpm_result=ocpm)
        except (CPMError, KeyError, ValueError):
            return JSONResponse({"error": "schedule does not solve"}, status_code=422)
        tier_order = {"driving": 0, "secondary": 1, "tertiary": 2}
        tier_title = {
            "driving": "Critical / driving",
            "secondary": "Secondary",
            "tertiary": "Tertiary",
        }
        graded: list[tuple[int, int, float, str]] = []
        for uid, r in results.items():
            if uid == target:
                continue
            label = _EVO_TIER_LABEL.get(r.tier)
            if label in tier_order:
                graded.append((tier_order[label], uid, float(r.driving_slack_days), label))
        graded.sort(key=lambda g: (g[0], g[2], g[1]))
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        if ignore_constraints or ignore_leveling:
            # ADR-0265: the extra columns come from the BASE (stored-network) analysis rows —
            # mixing them into a counterfactual export would put two bases in one file. The
            # solve-dependent columns are dropped (the drill hides them too); input columns
            # (durations, %, WBS, resources, baselines, custom fields) are basis-independent.
            extra = [c for c in extra if c not in _SOLVE_DEPENDENT_COLS]
        by_row: dict[int, dict[str, object]] = {}
        for a in analysis.activity_rows:
            row_uid = a.get("unique_id")
            if isinstance(row_uid, int):
                by_row[row_uid] = a

        def _cell(value: object) -> str | int | float | None:
            return value if isinstance(value, str | int | float) or value is None else str(value)

        headers = ("Tier", "UID", "Activity", "Slack (d)", *extra)
        rows: list[tuple[str | int | float | None, ...]] = []
        for _ord, uid, slack, label in graded:
            a = by_row.get(uid, {})
            custom_obj = a.get("custom")
            custom: dict[str, object] = custom_obj if isinstance(custom_obj, dict) else {}
            rows.append(
                (
                    tier_title[label],
                    uid,
                    _cell(a.get("name")),
                    round(slack, 1),
                    *(_cell(a.get(c, custom.get(c))) for c in extra),
                )
            )
        tableset = TableSet(
            f"{name} — driving tiers to {target}",
            (Table(f"Driving tiers to {target}", headers, tuple(rows)),),
        )
        return _export_response(fmt, tableset, "driving-tiers")

    @app.get("/export/{fmt}/whatif")
    def export_whatif(
        fmt: str, a: str = Query(""), b: str = Query(""), cols: str = Query("")
    ) -> Response:
        """The 'What-if' reverted-changes list for a chosen version pair, with any extra columns
        the operator toggled on — the Evolution counterfactual table's Excel export (operator
        2026-07-08). PAIR versions (ADR-0371): the counterfactual restores prior links/durations
        onto the comparison network, so the target anchors the measurement and never truncates
        (a truncated pair starved the restore into a false "no changes to revert")."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _pair_versions()
        labels = [s.source_file or s.name for s in schedules]
        if a not in labels or b not in labels:
            return JSONResponse({"error": "unknown file(s)"}, status_code=404)
        ia, ib = labels.index(a), labels.index(b)
        prior_idx, cur_idx = (ia, ib) if ia < ib else (ib, ia)
        st = session()
        pc = compute_path_counterfactual(
            schedules[prior_idx],
            schedules[cur_idx],
            cpms[prior_idx],
            cpms[cur_idx],
            target_uid=st.target_uid,
        )
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Activity", "Why it left", "Change reverted", *extra)
        by_id = schedules[cur_idx].tasks_by_id
        per_day = schedules[cur_idx].calendar.working_minutes_per_day or 480

        def _field(uid: int, key: str) -> str | int | float | None:
            t = by_id.get(uid)
            if t is None:
                return ""
            simple: dict[str, object] = {
                "duration_days": round(
                    t.duration_minutes / (1440 if t.duration_is_elapsed else per_day), 1
                ),
                "percent_complete": t.percent_complete,
                "start": _iso_date(t.start),
                "finish": _iso_date(t.finish),
                "wbs": t.wbs or "",
                "resource_names": ", ".join(t.resource_names),
            }
            if key in simple:
                v = simple[key]
                return v if isinstance(v, str | int | float) else str(v)
            cv = t.custom_field_map.get(key)
            return cv if isinstance(cv, str | int | float) or cv is None else str(cv)

        rev = pc.reverted if pc is not None else ()
        rows = tuple(
            (r.uid, r.name, r.reason, "; ".join(r.changes), *(_field(r.uid, c) for c in extra))
            for r in rev
        )
        tableset = TableSet(
            f"What-if reverted changes — {a} → {b}",
            (Table("Reverted changes", headers, rows),),
        )
        return _export_response(fmt, tableset, "whatif")

    @app.get("/export/{fmt}/whatif-added")
    def export_whatif_added(
        fmt: str, a: str = Query(""), b: str = Query(""), cols: str = Query("")
    ) -> Response:
        """The 'What-if' work-ADDED-to-the-critical-path list for a chosen version pair, with any
        extra columns the operator toggled on (operator 2026-07-09 — the mirror of /whatif).
        PAIR versions (ADR-0371): entered-the-path attribution diffs the version pair."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _pair_versions()
        labels = [s.source_file or s.name for s in schedules]
        if a not in labels or b not in labels:
            return JSONResponse({"error": "unknown file(s)"}, status_code=404)
        ia, ib = labels.index(a), labels.index(b)
        prior_idx, cur_idx = (ia, ib) if ia < ib else (ib, ia)
        st = session()
        added = _whatif_added_rows(
            schedules[prior_idx],
            schedules[cur_idx],
            cpms[prior_idx],
            cpms[cur_idx],
            st.target_uid,
        )
        extra = [c for c in (s.strip() for s in cols.split(",")) if c]
        headers = ("UID", "Activity", "Why it entered", "Detail", *extra)

        def _cell(row: dict[str, object], key: str) -> str | int | float | None:
            v = row.get(key)
            if v is None:
                custom = row.get("custom")
                if isinstance(custom, dict):
                    v = custom.get(key)
            return v if isinstance(v, str | int | float) or v is None else str(v)

        rows = tuple(
            (
                _cell(r, "unique_id"),
                _cell(r, "name"),
                _cell(r, "why_entered"),
                _cell(r, "detail"),
                *(_cell(r, c) for c in extra),
            )
            for r in added
        )
        tableset = TableSet(
            f"What-if — work added to the critical path — {a} → {b}",
            (Table("Added to the critical path", headers, rows),),
        )
        return _export_response(fmt, tableset, "whatif-added")

    @app.get("/export/{fmt}/integrity")
    def export_integrity(
        fmt: str, file: str = Query(""), a: int = Query(-1), b: int = Query(-1)
    ) -> Response:
        """Every integrity finding across the analyzed version pairs. With a valid ``a``/``b``
        pair (the page's picker, operator 2026-08-08) the workbook restricts the findings to
        exactly that pair AND adds the UNDERLYING change ledger (every change's was→now,
        exact minute deltas, per-change effects on the session target, skipped reverts named)
        plus the logic changes as their own sheet; a legacy call without ``a``/``b`` keeps the
        findings-only shape. PAIR versions throughout: the Target UID anchors the ledger's
        measurement, it never truncates the populations being diffed (_pair_versions)."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        st = session()
        schedules, cpms, _skipped = _pair_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need two versions"}, status_code=422)
        labels = [sch.source_file or sch.name for sch in schedules]
        n = len(schedules)
        chosen: tuple[int, int] | None = None
        if 0 <= a < n and 0 <= b < n and a != b:
            chosen = (a, b) if a < b else (b, a)  # chronological, like the page
        pair_indices = [chosen] if chosen is not None else [(i, i + 1) for i in range(n - 1)]
        body = []
        for pi, ci in pair_indices:
            if chosen is None and file and labels[ci] != file:
                continue
            prior, current = schedules[pi], schedules[ci]
            for f in detect_manipulation(current, prior, current_cpm=cpms[ci], prior_cpm=cpms[pi]):
                cites = "; ".join(
                    f"UID {c.unique_id} — {c.task_name}" for c in f.citations if c.unique_id
                )
                body.append(
                    (
                        f"{labels[pi]} → {labels[ci]}",
                        str(f.severity),
                        f.metric_id,
                        f.title,
                        f.detail,
                        f.course_of_action,
                        cites,
                    )
                )
        headers = (
            "Version pair",
            "Severity",
            "Signal",
            "Finding",
            "Detail",
            "Course of action",
            "Citations",
        )
        tables: tuple[Table, ...] = (Table("Integrity findings", headers, tuple(body)),)
        if chosen is not None:
            tables += _integrity_ledger_tables(
                schedules[chosen[0]],
                schedules[chosen[1]],
                cpms[chosen[1]],
                st.target_uid,
            )
        tableset = TableSet("Schedule Integrity findings", tables)
        return _export_response(fmt, tableset, "schedule-integrity")

    @app.get("/export/{fmt}/evolution")
    def export_evolution(
        fmt: str,
        target: str | None = Query(None),
        tier: str = Query("off"),
        ignore_constraints: int = Query(0),
        ignore_leveling: int = Query(0),
    ) -> Response:
        """ADR-0320: the workbook honors the SAME page state as /evolution and /api/evolution —
        the focused UID (URL first, session fallback, exactly like the page) and the
        counterfactual trace options via ``_optioned_versions`` — so the options banner's
        "including the Excel exports" promise is true. Defaults reproduce the pre-0320 export
        byte-for-byte. ``tier`` never filters these tables (the tier stepper is a different
        on-screen lens over the same versions); a chosen tier is DISCLOSED as not applied
        rather than silently implied. PAIR versions (ADR-0371): same basis as the page."""
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _pair_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two analyzable versions"}, status_code=400)
        uid = _parse_uid(target) if target is not None else session().target_uid
        schedules, cpms, _banner = _optioned_versions(
            schedules,
            cpms,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        ev = compute_path_evolution(schedules, cpms, target_uid=uid)
        applied, notes = _evolution_export_scope(
            uid,
            tier,
            ignore_constraints=bool(ignore_constraints),
            ignore_leveling=bool(ignore_leveling),
        )
        tables = path_evolution_tables(ev)
        title = "Critical-path evolution"
        if applied:
            title += " - " + "; ".join(applied)
        if applied or notes:
            # the applied scope must be readable in BOTH formats: the TableSet title only
            # reaches the Word heading, so the workbook carries its own "Applied scope" sheet.
            scope_table = Table(
                "Applied scope", ("Applied scope",), tuple((p,) for p in (*applied, *notes))
            )
            tables = (scope_table, *tables)
        return _export_response(fmt, TableSet(title, tables), "critical-path-evolution")

    @app.get("/export/{fmt}/compare")
    def export_compare(fmt: str, a: int = Query(-1), b: int = Query(-1)) -> Response:
        # PAIR versions (ADR-0371): the signals diff the version pair — same basis as /compare.
        # a/b (operator 2026-08-20): the SAME resolver as the page, so the workbook can never
        # describe a different pair than the one on screen.
        if (bad := _bad_format(fmt)) is not None:
            return bad
        schedules, cpms, _skipped = _pair_versions()
        if len(schedules) < 2:
            return JSONResponse({"error": "need at least two analyzable versions"}, status_code=400)
        prior_idx, cur_idx = _resolve_pair_indices(len(schedules), a, b)
        manip = detect_manipulation(
            schedules[cur_idx],
            schedules[prior_idx],
            current_cpm=cpms[cur_idx],
            prior_cpm=cpms[prior_idx],
        )
        tableset = TableSet(
            "Compare - manipulation signals",
            (findings_table(manip),),
        )
        return _export_response(fmt, tableset, "compare-signals")
