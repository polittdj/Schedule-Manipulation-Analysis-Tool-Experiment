"""Local-only FastAPI web app — the dark, NASA-themed forensic dashboard (M13, §6.A).

Runs entirely on the local machine (binds 127.0.0.1 only): upload up to twenty schedules,
see each one's DCMA audit, Acumen §A/§C metrics, cited risk/opportunity/concern findings
and AI narrative, compare two versions (manipulation trends + Net Finish Impact), manage the
local AI model + classification (with the persistent CUI banner), browse the in-tool metric
dictionary, and wipe the session. No schedule content is ever logged (paths/counts only —
CUI), and the AI never leaves the box (`ai.route_backend` fail-closed). Interactive
Power-BI-style visuals are layered on at M14; M13 is the shell + server-rendered views.
"""

from __future__ import annotations

import contextlib
import os
import threading
import time
from collections.abc import AsyncIterator, Callable
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from schedule_forensics.ai.config_store import load_ai_config
from schedule_forensics.ai.ollama_process import OllamaLauncher
from schedule_forensics.engine.cache import get_default_cache
from schedule_forensics.logging_redaction import configure_logging
from schedule_forensics.net_guard import (
    assert_local_only,
    is_loopback_host,
)
from schedule_forensics.web import onepager_actions as op_actions

# ADR-0376 (phase 3, slice 12): the /analysis page family — the per-schedule report body,
# the chapter-01 "Where we stand" header, the DCMA cell/card builders and the analysis-page
# panels — lives in ``web/analysis.py`` now, extracted verbatim. Same ``X as X`` re-export
# idiom. `_target_panel` descended to ``web/components.py`` in the same slice (3 families).
from schedule_forensics.web.analysis import _EROSION_BADGE as _EROSION_BADGE
from schedule_forensics.web.analysis import _WEEKDAY_NAMES as _WEEKDAY_NAMES
from schedule_forensics.web.analysis import _analysis_body as _analysis_body
from schedule_forensics.web.analysis import _analysis_data as _analysis_data
from schedule_forensics.web.analysis import _calendar_disclosure as _calendar_disclosure
from schedule_forensics.web.analysis import _calendar_panel as _calendar_panel
from schedule_forensics.web.analysis import _calendar_uses as _calendar_uses
from schedule_forensics.web.analysis import _cites_cell as _cites_cell
from schedule_forensics.web.analysis import _completion_panel as _completion_panel
from schedule_forensics.web.analysis import _constraint_checks_panel as _constraint_checks_panel
from schedule_forensics.web.analysis import _dcma_card as _dcma_card
from schedule_forensics.web.analysis import _dcma_count_cells as _dcma_count_cells
from schedule_forensics.web.analysis import _dcma_definition_cell as _dcma_definition_cell
from schedule_forensics.web.analysis import _dcma_label as _dcma_label
from schedule_forensics.web.analysis import _dcma_measure as _dcma_measure
from schedule_forensics.web.analysis import _dcma_metric_cell as _dcma_metric_cell
from schedule_forensics.web.analysis import _float_bands_panel as _float_bands_panel
from schedule_forensics.web.analysis import _float_erosion_panel as _float_erosion_panel
from schedule_forensics.web.analysis import _float_histogram_panel as _float_histogram_panel
from schedule_forensics.web.analysis import _health_checks_panel as _health_checks_panel
from schedule_forensics.web.analysis import _logic_checks_panel as _logic_checks_panel
from schedule_forensics.web.analysis import _margin_panel as _margin_panel
from schedule_forensics.web.analysis import _scatter_panel as _scatter_panel
from schedule_forensics.web.analysis import _schedule_variance_panel as _schedule_variance_panel
from schedule_forensics.web.analysis import _stoplight_board as _stoplight_board
from schedule_forensics.web.analysis import (
    _vertical_integration_panel as _vertical_integration_panel,
)
from schedule_forensics.web.analysis import _where_we_stand_header as _where_we_stand_header

# ADR-0387 (phase 4, slice 22): THREE page families leave together, each extracted verbatim
# and each re-exported with the same ``X as X`` idiom — the /brief document body with the export
# title only it reads (``web/brief.py``), the /card ID card and the count/percent pivot table
# only it calls (``web/card.py``), and the /scorecards ribbons, their export table and the
# committed-date parser behind the reserve API (``web/scorecards.py``). ``brief`` is seeded on
# the EXACT route list, never the substring: it is a prefix of ``briefing``, which left in
# slice 23 (ADR-0388) as its own module — the two families are still seeded separately, and
# that is exactly why.
from schedule_forensics.web.brief import _BRIEF_XLSX_TITLE as _BRIEF_XLSX_TITLE
from schedule_forensics.web.brief import _brief_body as _brief_body

# ADR-0388 (phase 4, slice 23): the /briefing and /cei page families leave together, both
# extracted verbatim, both re-exported with the same ``X as X`` idiom. Both carry ZERO descents
# — and the record said ``briefing`` carried three. Re-walked, its supposed AI-backend descents
# belong to ``settings`` (``_ollama_or_none`` / ``_openai_or_none``, reached from
# ``_ai_status_note`` and ``_settings_body``) or are reached only from a ROUTE
# (``_active_backend``, from ``/api/ai/briefing``), and a route-only referrer never forces a
# descent. All three stay here.
from schedule_forensics.web.briefing import _BRIEFING_XLSX_TITLE as _BRIEFING_XLSX_TITLE
from schedule_forensics.web.briefing import _briefing_body as _briefing_body
from schedule_forensics.web.briefing import _briefing_table_html as _briefing_table_html
from schedule_forensics.web.briefing import _cite_tag as _cite_tag
from schedule_forensics.web.briefing import _the_briefing_header as _the_briefing_header
from schedule_forensics.web.card import _card_body as _card_body
from schedule_forensics.web.card import _count_bar_table as _count_bar_table
from schedule_forensics.web.cei import _cei_body as _cei_body
from schedule_forensics.web.cei import _cei_data as _cei_data
from schedule_forensics.web.cei import _stack_not_measured as _stack_not_measured
from schedule_forensics.web.cei import _work_piling_header as _work_piling_header

# ADR-0349 (phase 2 of the monolith split): the page chrome — ``_LAYOUT``, the always-on
# banners, the story spine + nav, the explainers, ``_e``, and ``_page`` itself — lives in
# ``web/chrome.py`` now, extracted verbatim. Same ``X as X`` re-export idiom as phase 1 below.
# Phase 2's trap is NOT phase 1's: tests that read a module's SOURCE TEXT by path (the
# ``_LAYOUT`` script-order guards) do not fail when their subject moves — they quietly search a
# file that no longer contains it. Repoint them in the same commit as any further extraction.
from schedule_forensics.web.chrome import (
    _ASSET_VERSION as _ASSET_VERSION,
)
from schedule_forensics.web.chrome import (
    _CHAPTER_BY_NUM as _CHAPTER_BY_NUM,
)
from schedule_forensics.web.chrome import (
    _DRAWER_HTML as _DRAWER_HTML,
)
from schedule_forensics.web.chrome import (
    _EXPLAINERS as _EXPLAINERS,
)
from schedule_forensics.web.chrome import (
    _LAYOUT as _LAYOUT,
)
from schedule_forensics.web.chrome import (
    _OFF_SPINE as _OFF_SPINE,
)
from schedule_forensics.web.chrome import (
    _OP_TEXT as _OP_TEXT,
)
from schedule_forensics.web.chrome import (
    _PRINT_GUARD_NOTICE as _PRINT_GUARD_NOTICE,
)
from schedule_forensics.web.chrome import (
    _SPINE as _SPINE,
)
from schedule_forensics.web.chrome import (
    _STATIC_REF as _STATIC_REF,
)
from schedule_forensics.web.chrome import (
    _STORY_CHAPTERS as _STORY_CHAPTERS,
)
from schedule_forensics.web.chrome import (
    _STORY_ORDER as _STORY_ORDER,
)
from schedule_forensics.web.chrome import (
    _TITLE_TO_CHAPTER as _TITLE_TO_CHAPTER,
)
from schedule_forensics.web.chrome import (
    _ask_panel_html as _ask_panel_html,
)
from schedule_forensics.web.chrome import (
    _banner_html as _banner_html,
)
from schedule_forensics.web.chrome import (
    _build_title_map as _build_title_map,
)
from schedule_forensics.web.chrome import (
    _bust_static as _bust_static,
)
from schedule_forensics.web.chrome import (
    _Chapter as _Chapter,
)
from schedule_forensics.web.chrome import (
    _chapter_kicker as _chapter_kicker,
)
from schedule_forensics.web.chrome import (
    _compliance_drawer as _compliance_drawer,
)
from schedule_forensics.web.chrome import (
    _criteria_text as _criteria_text,
)
from schedule_forensics.web.chrome import (
    _criterion_value_list as _criterion_value_list,
)
from schedule_forensics.web.chrome import (
    _cui_marking as _cui_marking,
)
from schedule_forensics.web.chrome import (
    _e as _e,
)
from schedule_forensics.web.chrome import (
    _endpoint_banner as _endpoint_banner,
)
from schedule_forensics.web.chrome import (
    _endpoint_clear_form as _endpoint_clear_form,
)
from schedule_forensics.web.chrome import (
    _expandable_more as _expandable_more,
)
from schedule_forensics.web.chrome import (
    _explain as _explain,
)
from schedule_forensics.web.chrome import (
    _filter_banner as _filter_banner,
)
from schedule_forensics.web.chrome import (
    _flash_html as _flash_html,
)
from schedule_forensics.web.chrome import (
    _global_sources_banner as _global_sources_banner,
)
from schedule_forensics.web.chrome import (
    _guide as _guide,
)
from schedule_forensics.web.chrome import (
    _observed_banner as _observed_banner,
)
from schedule_forensics.web.chrome import (
    _page as _page,
)
from schedule_forensics.web.chrome import (
    _page_explainer as _page_explainer,
)
from schedule_forensics.web.chrome import (
    _print_guard_html as _print_guard_html,
)
from schedule_forensics.web.chrome import (
    _render_nav as _render_nav,
)
from schedule_forensics.web.chrome import (
    _render_target_control as _render_target_control,
)
from schedule_forensics.web.chrome import (
    _resolve_route as _resolve_route,
)
from schedule_forensics.web.chrome import (
    _role_strip as _role_strip,
)
from schedule_forensics.web.chrome import (
    _story_footer as _story_footer,
)
from schedule_forensics.web.chrome import (
    _utility_takeaway as _utility_takeaway,
)
from schedule_forensics.web.chrome import (
    tool_version as tool_version,
)
from schedule_forensics.web.compare import _compare_body as _compare_body
from schedule_forensics.web.compare import _what_changed_header as _what_changed_header

# commit as any further extraction.
from schedule_forensics.web.components import _ANALYSIS_XLSX_TITLE as _ANALYSIS_XLSX_TITLE
from schedule_forensics.web.components import _EVO_TIER_LABEL as _EVO_TIER_LABEL
from schedule_forensics.web.components import _HB as _HB
from schedule_forensics.web.components import _HB_MARGIN_SEC as _HB_MARGIN_SEC
from schedule_forensics.web.components import _REMAIN_DAYS_DP as _REMAIN_DAYS_DP
from schedule_forensics.web.components import _TS_CAPTION_MARK as _TS_CAPTION_MARK
from schedule_forensics.web.components import (
    _affected_avg_remaining_days as _affected_avg_remaining_days,
)
from schedule_forensics.web.components import _analysis_export_attr as _analysis_export_attr
from schedule_forensics.web.components import _export_bar as _export_bar
from schedule_forensics.web.components import _focus_panel as _focus_panel
from schedule_forensics.web.components import _focus_rows as _focus_rows
from schedule_forensics.web.components import _latest_solvable as _latest_solvable
from schedule_forensics.web.components import _margin_terminology as _margin_terminology
from schedule_forensics.web.components import _mdY as _mdY
from schedule_forensics.web.components import _metric_help_cell as _metric_help_cell
from schedule_forensics.web.components import _metric_scorecard_table as _metric_scorecard_table
from schedule_forensics.web.components import _pair_prov_chip as _pair_prov_chip
from schedule_forensics.web.components import _panel_head as _panel_head
from schedule_forensics.web.components import _prov_chip as _prov_chip
from schedule_forensics.web.components import _schedule_risks as _schedule_risks
from schedule_forensics.web.components import _series_prov_chip as _series_prov_chip
from schedule_forensics.web.components import _shell_tools as _shell_tools

# ADR-0387: ``_sources_line`` DESCENDED into the shared kernel in slice 22. ``_scorecards_body``
# calls it and eight other page routes call it, so it could neither stay here (``scorecards.py``
# would have had to import UPWARD, closing a cycle) nor move into one page's module. Same
# resolution ADR-0351, ADR-0376 and ADR-0377 each reached for the same shape of name.
from schedule_forensics.web.components import _sources_line as _sources_line
from schedule_forensics.web.components import _sra_selected as _sra_selected
from schedule_forensics.web.components import _ssi_matrix_counts as _ssi_matrix_counts
from schedule_forensics.web.components import _stat_cards as _stat_cards
from schedule_forensics.web.components import _status_class as _status_class
from schedule_forensics.web.components import _status_stack as _status_stack
from schedule_forensics.web.components import _target_panel as _target_panel
from schedule_forensics.web.components import _task_name_across as _task_name_across
from schedule_forensics.web.components import _user_tip as _user_tip

# ADR-0471: ``_version_chips`` DESCENDED from ``card`` into the kernel when ``wbs`` became its
# second referrer (ADR-0351's rule); the re-export follows the definition.
from schedule_forensics.web.components import _version_chips as _version_chips
from schedule_forensics.web.components import _volatility_data as _volatility_data

# ADR-0389 (phase 4, slice 24): the FOUR remaining zero-descent page families leave together —
# ``/curves`` (chapter 05's three monthly delivery curves), ``/ribbon`` (the Acumen-Fuse-style
# Schedule Quality Ribbon, its four ``#:``-documented threshold constants travelling with the
# code that reads them), ``/workbench`` (the Metric Workbench body) and ``/volatility``
# (critical-path membership churn). All four extracted verbatim, all four re-exported with the
# same ``X as X`` idiom. That empties the zero-descent set outside ``groups`` (fenced,
# ADR-0343); ``settings`` is the only page family left in this file, and its three shared
# AI-backend names are why it gets its own slice.
from schedule_forensics.web.curves import _curves_body as _curves_body
from schedule_forensics.web.curves import _curves_data as _curves_data
from schedule_forensics.web.curves import _curves_header as _curves_header

# ADR-0351 (phase 3, slice 2): the driving-path page family — ``_driving_data``,
# ``_driving_path_body``, ``_driving_tiers_panel`` and their private helpers — lives in
# ``web/driving.py`` now, extracted verbatim. First per-PAGE module, and the one the shared
# kernel (ADR-0350) had to come out before. Same ``X as X`` re-export idiom as phases 1-3.
from schedule_forensics.web.driving import _corridor_chips as _corridor_chips
from schedule_forensics.web.driving import _driving_data as _driving_data
from schedule_forensics.web.driving import _driving_path_body as _driving_path_body
from schedule_forensics.web.driving import _driving_path_gantt as _driving_path_gantt
from schedule_forensics.web.driving import _driving_tier_trend as _driving_tier_trend
from schedule_forensics.web.driving import _driving_tiers_panel as _driving_tiers_panel
from schedule_forensics.web.driving import _shown_days as _shown_days
from schedule_forensics.web.driving import _task_iso_dates as _task_iso_dates
from schedule_forensics.web.driving import _whole_schedule_data as _whole_schedule_data

# ADR-0377 (phase 3, slice 13): the /evm page family — the chapter-07 "How we execute"
# header, the EVM page body, the index/days formatters, the explainer and the threshold
# legend — lives in ``web/evm.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.evm import _actuals_missing_note as _actuals_missing_note
from schedule_forensics.web.evm import _budget_spent_note as _budget_spent_note
from schedule_forensics.web.evm import _evm_body as _evm_body
from schedule_forensics.web.evm import _evm_days_str as _evm_days_str
from schedule_forensics.web.evm import _evm_explainer as _evm_explainer
from schedule_forensics.web.evm import _evm_idx_str as _evm_idx_str
from schedule_forensics.web.evm import _how_we_execute_evm_header as _how_we_execute_evm_header
from schedule_forensics.web.evm import _progress_disagreement_note as _progress_disagreement_note
from schedule_forensics.web.evm import _threshold_legend as _threshold_legend
from schedule_forensics.web.evm import _unbaselined_note as _unbaselined_note
from schedule_forensics.web.evolution import _CH04_NUMERALS as _CH04_NUMERALS

# ADR-0350 (phase 3 of the monolith split): the SHARED presentation kernel — the panel-contract
# strip (``_panel_head``/``_shell_tools``/the provenance chips), the stat cards, the metric help
# cell, the status stack, the export bar and the shared formatters — lives in
# ``web/components.py`` now, extracted verbatim. Membership was measured: every name below is
# reached by the closure of THREE OR MORE page families, so no page module could own it. Same
# ``X as X`` re-export idiom as phases 1-2. The phase-2 trap applies here too: tests that read a
# module's SOURCE TEXT by path do not fail when their subject moves — repoint them in the same
# ADR-0352 (phase 3, slice 3): the /evolution page family - its body, the completed-on-path and
# counterfactual panels, the evolution/tier data builders and the shared trace-options controls -
# lives in ``web/evolution.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.evolution import _EVO_TIER_SELECT as _EVO_TIER_SELECT
from schedule_forensics.web.evolution import _completed_on_path_panel as _completed_on_path_panel
from schedule_forensics.web.evolution import _counterfactual_panel as _counterfactual_panel
from schedule_forensics.web.evolution import _delta_words as _delta_words
from schedule_forensics.web.evolution import _evolution_body as _evolution_body
from schedule_forensics.web.evolution import _evolution_data as _evolution_data
from schedule_forensics.web.evolution import _evolution_export_scope as _evolution_export_scope
from schedule_forensics.web.evolution import _evolution_state_qs as _evolution_state_qs
from schedule_forensics.web.evolution import _evolution_tier_data as _evolution_tier_data
from schedule_forensics.web.evolution import _how_stable_header as _how_stable_header
from schedule_forensics.web.evolution import _keep_hidden as _keep_hidden
from schedule_forensics.web.evolution import _optioned_versions as _optioned_versions
from schedule_forensics.web.evolution import _project_finish_uid as _project_finish_uid
from schedule_forensics.web.evolution import _render_counterfactual as _render_counterfactual
from schedule_forensics.web.evolution import _stability_panels as _stability_panels
from schedule_forensics.web.evolution import _trace_option_names as _trace_option_names
from schedule_forensics.web.evolution import _trace_options_form as _trace_options_form
from schedule_forensics.web.evolution import _whatif_added_rows as _whatif_added_rows

# ADR-0374 (phase 3, slice 10): the /forecast page family - the where-it-lands chapter header,
# the Carnac KPI cards, the method ruler + explainer, the per-field execution panel and its
# group rollup, the page body and the /api/forecast data builder - lives in
# ``web/forecast.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.forecast import _FORECAST_METHOD_COLORS as _FORECAST_METHOD_COLORS
from schedule_forensics.web.forecast import _carnac_cards as _carnac_cards
from schedule_forensics.web.forecast import _field_forecast_panel as _field_forecast_panel
from schedule_forensics.web.forecast import _forecast_body as _forecast_body
from schedule_forensics.web.forecast import _forecast_data as _forecast_data
from schedule_forensics.web.forecast import _forecast_explainer as _forecast_explainer
from schedule_forensics.web.forecast import _forecast_ruler as _forecast_ruler
from schedule_forensics.web.forecast import _group_rollup_panel as _group_rollup_panel
from schedule_forensics.web.forecast import _where_it_lands_header as _where_it_lands_header
from schedule_forensics.web.htmlkit import CUI_MARKING as CUI_MARKING
from schedule_forensics.web.htmlkit import UNCLASSIFIED_MARKING as UNCLASSIFIED_MARKING

# ADR-0358 (phase 3, slice 4): the /integrity page family - the chapter header and the page body
# (findings table + drill, per-change effects, counterfactual) - lives in ``web/integrity.py``
# now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.integrity import _duration_cells as _duration_cells
from schedule_forensics.web.integrity import _integrity_body as _integrity_body
from schedule_forensics.web.integrity import _integrity_header as _integrity_header
from schedule_forensics.web.integrity import _integrity_ledger_tables as _integrity_ledger_tables
from schedule_forensics.web.integrity import (
    _integrity_population_note as _integrity_population_note,
)
from schedule_forensics.web.integrity import _lag_chip as _lag_chip
from schedule_forensics.web.integrity import _ledger_was_now as _ledger_was_now
from schedule_forensics.web.integrity import _logic_changes_panel as _logic_changes_panel
from schedule_forensics.web.integrity import _scope_phrase as _scope_phrase
from schedule_forensics.web.integrity import _target_effect_html as _target_effect_html
from schedule_forensics.web.integrity import _was_now as _was_now
from schedule_forensics.web.launch import _EMPTY_ACTION as _EMPTY_ACTION
from schedule_forensics.web.launch import _NONE as _NONE
from schedule_forensics.web.launch import _QUICK_ACTIONS as _QUICK_ACTIONS
from schedule_forensics.web.launch import _boot_facts as _boot_facts

# ADR-0426: the boot screen served at /launch. Its own module because it is the one route that
# does NOT render through ``_page`` — a startup screen with a nav rail is a dashboard with a
# picture on it. Same ``X as X`` re-export idiom as every other extracted page family.
from schedule_forensics.web.launch import _BootFacts as _BootFacts
from schedule_forensics.web.launch import _launch_html as _launch_html
from schedule_forensics.web.launch import _quick_action_html as _quick_action_html

# ADR-0363 (phase 3, slice 5): the /margin page family - the Executive Margin Dashboard
# (burn-down, Fig 5-30 band, erosion trend, risk-sufficiency shell) - lives in
# ``web/margin.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.margin import _band_payload as _band_payload
from schedule_forensics.web.margin import _margin_band_control as _margin_band_control
from schedule_forensics.web.margin import _margin_cursor_strip as _margin_cursor_strip
from schedule_forensics.web.margin import _margin_dashboard_body as _margin_dashboard_body
from schedule_forensics.web.margin import _margin_dashboard_data as _margin_dashboard_data
from schedule_forensics.web.margin import _margin_dashboard_for as _margin_dashboard_for
from schedule_forensics.web.margin import _margin_dashboard_header as _margin_dashboard_header
from schedule_forensics.web.margin import _margin_rate_control as _margin_rate_control
from schedule_forensics.web.margin import _margin_risk_panel as _margin_risk_panel
from schedule_forensics.web.margin import _solvable_scoped_versions as _solvable_scoped_versions
from schedule_forensics.web.margin import _solvable_versions_keyed as _solvable_versions_keyed
from schedule_forensics.web.margin import _wmpd_label as _wmpd_label

# ADR-0372 (phase 3, slice 8): Mission Control's wall body - the tile mosaic, the verdict
# band and the ctl KPI tiles - lives in ``web/mission.py`` now, extracted verbatim. Same
# ``X as X`` re-export idiom.
from schedule_forensics.web.mission import _mission_body as _mission_body
from schedule_forensics.web.offload import (
    shutdown_offload,
)
from schedule_forensics.web.path import _path_body as _path_body
from schedule_forensics.web.path import _what_drives_header as _what_drives_header
from schedule_forensics.web.performance import _READ_DECIDE as _READ_DECIDE
from schedule_forensics.web.performance import _READ_HOW as _READ_HOW
from schedule_forensics.web.performance import _READ_WHAT as _READ_WHAT

# ADR-0378 (phase 3, slice 14): the /performance page family - the memoised per-version
# G1-G5 block, the dataset builder the page AND the export share, the chapter-07 header and
# the page body - lives in ``web/performance.py`` now, extracted verbatim. Same ``X as X``
# re-export idiom.
from schedule_forensics.web.performance import _how_we_execute_header as _how_we_execute_header
from schedule_forensics.web.performance import _perf_version_block as _perf_version_block
from schedule_forensics.web.performance import _performance_body as _performance_body
from schedule_forensics.web.performance import _performance_data as _performance_data

# ADR-0375 (phase 3, slice 11): the /portfolio page family - the cross-project rollup
# ledger, the resident-memory panel and the version-history rows - lives in
# ``web/portfolio.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.portfolio import _portfolio_body as _portfolio_body
from schedule_forensics.web.portfolio import _portfolio_combine_panel as _portfolio_combine_panel
from schedule_forensics.web.portfolio import _portfolio_memory_panel as _portfolio_memory_panel
from schedule_forensics.web.portfolio import _portfolio_version_li as _portfolio_version_li

# ADR-0379 (phase 3, slice 15): the /resources page family - the CSP-safe loading payload,
# the how-to-read explainer, the chapter-08 "Who is overloaded" header and the page body -
# lives in ``web/resources.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.resources import _resource_loading_json as _resource_loading_json
from schedule_forensics.web.resources import _resources_body as _resources_body
from schedule_forensics.web.resources import _resources_explainer as _resources_explainer
from schedule_forensics.web.resources import _who_is_overloaded_header as _who_is_overloaded_header
from schedule_forensics.web.ribbon import _HISTORY_VARIANT_COLS as _HISTORY_VARIANT_COLS
from schedule_forensics.web.ribbon import _RIBBON_CLS_VERDICT as _RIBBON_CLS_VERDICT
from schedule_forensics.web.ribbon import _RIBBON_FLOAT_EXTRAS as _RIBBON_FLOAT_EXTRAS
from schedule_forensics.web.ribbon import _RIBBON_PCT5 as _RIBBON_PCT5
from schedule_forensics.web.ribbon import _RIBBON_WARN_FRACTION as _RIBBON_WARN_FRACTION
from schedule_forensics.web.ribbon import _RIBBON_ZERO_TOLERANCE as _RIBBON_ZERO_TOLERANCE
from schedule_forensics.web.ribbon import _can_we_trust_header as _can_we_trust_header
from schedule_forensics.web.ribbon import (
    _history_variants_panel as _history_variants_panel,
)
from schedule_forensics.web.ribbon import _ribbon_body as _ribbon_body
from schedule_forensics.web.ribbon import _ribbon_cell_class as _ribbon_cell_class
from schedule_forensics.web.ribbon import _ribbon_cell_title as _ribbon_cell_title

# ADR-0383 (phase 4, slice 19): the /risks page family - the 5x5 risk matrix, the score ranking,
# the finding card + its quantified read, the band classifier, the working-days formatter, the
# three findings sections and the page body - lives in ``web/risks.py`` now, extracted verbatim.
# Same ``X as X`` re-export idiom.
from schedule_forensics.web.risks import _IMPACT_LABELS as _IMPACT_LABELS
from schedule_forensics.web.risks import _LIKELIHOOD_LABELS as _LIKELIHOOD_LABELS
from schedule_forensics.web.risks import _RISKS_EXPORT as _RISKS_EXPORT
from schedule_forensics.web.risks import _RISKS_XLSX_TITLE as _RISKS_XLSX_TITLE
from schedule_forensics.web.risks import _finding_card as _finding_card
from schedule_forensics.web.risks import _finding_quant as _finding_quant
from schedule_forensics.web.risks import _risk_band as _risk_band
from schedule_forensics.web.risks import _risk_matrix as _risk_matrix
from schedule_forensics.web.risks import _risk_ranking as _risk_ranking
from schedule_forensics.web.risks import _risks_body as _risks_body
from schedule_forensics.web.risks import _risks_section as _risks_section
from schedule_forensics.web.risks import _wd as _wd
from schedule_forensics.web.routekit import (
    logger,
    route_kit,
)
from schedule_forensics.web.routes_ai import register_ai
from schedule_forensics.web.routes_changes import register_changes
from schedule_forensics.web.routes_margin import register_margin
from schedule_forensics.web.routes_onepager import register_onepager
from schedule_forensics.web.routes_quality import register_quality
from schedule_forensics.web.routes_schedule import register_schedule
from schedule_forensics.web.routes_session import register_session
from schedule_forensics.web.routes_sra import register_sra
from schedule_forensics.web.routes_trends import register_trends

# ADR-0387 (phase 4, slice 22): the /scorecards page family — the status-class lookup, the
# export table, the ribbon panel, the page body, and ``_parse_committed_date``, which lived
# 6,500 lines away and is reached only by the reserve-sizing API. Unlike the families since
# ADR-0378, this one's EXPORT shares the page's surface: ``export_scorecards`` calls
# ``_scorecard_export_table``, so both export formats sit inside the family's proven surface.
from schedule_forensics.web.scorecards import _parse_committed_date as _parse_committed_date
from schedule_forensics.web.scorecards import _sc_status_class as _sc_status_class
from schedule_forensics.web.scorecards import _scorecard_export_table as _scorecard_export_table
from schedule_forensics.web.scorecards import _scorecard_panel as _scorecard_panel
from schedule_forensics.web.scorecards import _scorecard_score_head as _scorecard_score_head
from schedule_forensics.web.scorecards import _scorecards_body as _scorecards_body

# ADR-0380 (phase 3, slice 16): the /scurve page family - the per-chart filter machinery, the
# shared status point, the AI-interpretation panel, the chapter-09 header, the animated page
# body and the chart's JSON payload - lives in ``web/scurve.py`` now, extracted verbatim. Same
# ``X as X`` re-export idiom.
from schedule_forensics.web.scurve import _pair_criteria as _pair_criteria
from schedule_forensics.web.scurve import _scurve_body as _scurve_body
from schedule_forensics.web.scurve import _scurve_data as _scurve_data
from schedule_forensics.web.scurve import _scurve_filter_fields as _scurve_filter_fields
from schedule_forensics.web.scurve import _scurve_header as _scurve_header
from schedule_forensics.web.scurve import _scurve_interpretation as _scurve_interpretation
from schedule_forensics.web.scurve import _scurve_status_point as _scurve_status_point
from schedule_forensics.web.security import _ALLOWED_HOSTS as _ALLOWED_HOSTS
from schedule_forensics.web.security import _CSP as _CSP
from schedule_forensics.web.security import _SECURITY_HEADERS as _SECURITY_HEADERS
from schedule_forensics.web.security import _UNSAFE_METHODS as _UNSAFE_METHODS
from schedule_forensics.web.security import _csrf_safe as _csrf_safe
from schedule_forensics.web.security import _host_allowed as _host_allowed
from schedule_forensics.web.security import _origin_allowed as _origin_allowed

# ADR-0390 (phase 4, slice 25): the /settings page family — the AI-settings page body, its
# backend explainer, and the status/runtime notes it renders — lives in ``web/settings.py`` now,
# extracted verbatim, with the SAME ``X as X`` re-export idiom. It travels with a five-name
# AI-backend closure (``_ollama_or_none``, ``_openai_or_none``, ``_second_backend``,
# ``_UseMarking``, ``_BACKEND_PROBE_TTL``) that a first-round pricing missed: ADR-0389 recorded
# three descent CANDIDATES, and ``_second_backend`` needs two more names that ``_active_backend``
# also uses. NONE of the five is a forced descent — no extracted module references them, so they
# move into the family module and ``_active_backend`` / ``_ask_response`` stay here and reach them
# through this re-export (ADR-0351's rule permits either remedy; only a referrer in another
# extracted module forces ``components.py``).
from schedule_forensics.web.settings import _BACKEND_PROBE_TTL as _BACKEND_PROBE_TTL
from schedule_forensics.web.settings import _CREDENTIAL_USERS as _CREDENTIAL_USERS
from schedule_forensics.web.settings import _OLLAMA_ENV_VARS as _OLLAMA_ENV_VARS
from schedule_forensics.web.settings import _RUNTIME_STATUS_NOTES as _RUNTIME_STATUS_NOTES
from schedule_forensics.web.settings import _ai_backend_explainer as _ai_backend_explainer
from schedule_forensics.web.settings import _ai_runtime_note as _ai_runtime_note
from schedule_forensics.web.settings import _ai_status_note as _ai_status_note
from schedule_forensics.web.settings import _gateway_or_none as _gateway_or_none
from schedule_forensics.web.settings import _gateway_status_note as _gateway_status_note
from schedule_forensics.web.settings import _model_installed as _model_installed
from schedule_forensics.web.settings import _num_ctx_cost_note as _num_ctx_cost_note
from schedule_forensics.web.settings import _ollama_or_none as _ollama_or_none
from schedule_forensics.web.settings import _openai_or_none as _openai_or_none
from schedule_forensics.web.settings import _receipt_html as _receipt_html
from schedule_forensics.web.settings import _second_backend as _second_backend
from schedule_forensics.web.settings import _settings_body as _settings_body
from schedule_forensics.web.settings import _settings_receipt as _settings_receipt
from schedule_forensics.web.settings import _UseMarking as _UseMarking

# ADR-0373 (phase 3, slice 9): the /sra page family - the panel wall (SSI panel, correlation
# matrix, JCL, overrides, risk/branch/conditional sections), the report/export tables and
# charts, the page body and the /api/sra data builder - lives in ``web/sra.py`` now,
# extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.sra import _CONSEQUENCE_HINT as _CONSEQUENCE_HINT
from schedule_forensics.web.sra import _NASA_CONS_OPP as _NASA_CONS_OPP
from schedule_forensics.web.sra import _NASA_CONS_RISK as _NASA_CONS_RISK
from schedule_forensics.web.sra import _NASA_FILL as _NASA_FILL
from schedule_forensics.web.sra import _NASA_LIK as _NASA_LIK
from schedule_forensics.web.sra import _NASA_RANK as _NASA_RANK
from schedule_forensics.web.sra import _NASA_ZONE as _NASA_ZONE
from schedule_forensics.web.sra import _OCC_EXACT as _OCC_EXACT
from schedule_forensics.web.sra import _OCC_RANDOM as _OCC_RANDOM
from schedule_forensics.web.sra import _SRA_EXPORT as _SRA_EXPORT
from schedule_forensics.web.sra import _SRA_RISK_IMPACT_FIELD as _SRA_RISK_IMPACT_FIELD
from schedule_forensics.web.sra import _SRA_RISK_PROB_FIELD as _SRA_RISK_PROB_FIELD
from schedule_forensics.web.sra import _SRA_XLSX_TITLE as _SRA_XLSX_TITLE
from schedule_forensics.web.sra import _branch_section as _branch_section
from schedule_forensics.web.sra import _conditional_section as _conditional_section
from schedule_forensics.web.sra import _correlation_matrix_panel as _correlation_matrix_panel
from schedule_forensics.web.sra import _file_stored_risks as _file_stored_risks
from schedule_forensics.web.sra import _jcl_panel as _jcl_panel
from schedule_forensics.web.sra import _sra_body as _sra_body
from schedule_forensics.web.sra import _sra_chart_hist as _sra_chart_hist
from schedule_forensics.web.sra import _sra_chart_scurve as _sra_chart_scurve
from schedule_forensics.web.sra import _sra_chart_tornado as _sra_chart_tornado
from schedule_forensics.web.sra import _sra_data as _sra_data
from schedule_forensics.web.sra import _sra_explainers as _sra_explainers
from schedule_forensics.web.sra import _sra_matrix_chart as _sra_matrix_chart
from schedule_forensics.web.sra import _sra_overrides_table as _sra_overrides_table
from schedule_forensics.web.sra import _sra_report_blocks as _sra_report_blocks
from schedule_forensics.web.sra import _ssi_export_tables as _ssi_export_tables
from schedule_forensics.web.sra import _ssi_panel as _ssi_panel
from schedule_forensics.web.sra import _unified_risk_section as _unified_risk_section
from schedule_forensics.web.sra import _what_could_go_wrong_header as _what_could_go_wrong_header

# ADR-0365 (phase 3, slice 7): the SSI run machinery - the /api/sra/ssi dataset builder, the
# factor grid rows and the setup Save/Load - lives in ``web/ssi.py`` now, extracted verbatim.
# Same ``X as X`` re-export idiom.
from schedule_forensics.web.ssi import _SRA_BC_FIELD as _SRA_BC_FIELD
from schedule_forensics.web.ssi import _SRA_FACTOR_FIELD as _SRA_FACTOR_FIELD
from schedule_forensics.web.ssi import _SRA_WC_FIELD as _SRA_WC_FIELD
from schedule_forensics.web.ssi import _SSI_SETUP_VERSION as _SSI_SETUP_VERSION
from schedule_forensics.web.ssi import _apply_ssi_setup as _apply_ssi_setup
from schedule_forensics.web.ssi import _correlation_spec as _correlation_spec
from schedule_forensics.web.ssi import _file_stored_sra_inputs as _file_stored_sra_inputs
from schedule_forensics.web.ssi import _schedule_branches as _schedule_branches
from schedule_forensics.web.ssi import _schedule_conditionals as _schedule_conditionals
from schedule_forensics.web.ssi import _schedule_sra_fingerprint as _schedule_sra_fingerprint
from schedule_forensics.web.ssi import _setup_vintage_warning as _setup_vintage_warning
from schedule_forensics.web.ssi import _ssi_data as _ssi_data
from schedule_forensics.web.ssi import _ssi_grid_rows as _ssi_grid_rows
from schedule_forensics.web.ssi import _ssi_setup_dict as _ssi_setup_dict
from schedule_forensics.web.ssi import _ssi_three_point as _ssi_three_point

# ADR-0384 (phase 4, slice 20): the /standards page family - the value cell, the metric rows,
# the one-family section panel and the page body - lives in ``web/standards.py`` now, extracted
# verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.standards import _standards_body as _standards_body
from schedule_forensics.web.standards import _standards_counts as _standards_counts
from schedule_forensics.web.standards import _standards_family_strip as _standards_family_strip
from schedule_forensics.web.standards import _standards_rows as _standards_rows
from schedule_forensics.web.standards import _standards_section as _standards_section
from schedule_forensics.web.standards import _standards_value_cell as _standards_value_cell
from schedule_forensics.web.state import (
    _ANALYSIS_CACHE_MAX as _ANALYSIS_CACHE_MAX,
)
from schedule_forensics.web.state import (
    _CPM_CACHE_MAX as _CPM_CACHE_MAX,
)
from schedule_forensics.web.state import (
    _ROLE_BY_ID as _ROLE_BY_ID,
)
from schedule_forensics.web.state import (
    _ROLES as _ROLES,
)
from schedule_forensics.web.state import (
    _UNTITLED_PID as _UNTITLED_PID,
)

# ADR-0297 (phase 1 of the monolith split): the session-state machinery lives in
# ``web/state.py`` now, extracted verbatim. The ``X as X`` form is the explicit re-export
# idiom (mypy strict + ruff): every existing ``web.app`` import path and monkeypatch target
# keeps working; tests that patch the engine callables *called from state.py* patch state.
from schedule_forensics.web.state import (
    SessionState as SessionState,
)
from schedule_forensics.web.state import (
    UnifiedRisk as UnifiedRisk,
)
from schedule_forensics.web.state import (
    _activity_rows as _activity_rows,
)
from schedule_forensics.web.state import (
    _Analysis as _Analysis,
)
from schedule_forensics.web.state import (
    _AskFact as _AskFact,
)
from schedule_forensics.web.state import (
    _AskRecord as _AskRecord,
)
from schedule_forensics.web.state import (
    _compute_analysis as _compute_analysis,
)
from schedule_forensics.web.state import (
    _dash_core as _dash_core,
)
from schedule_forensics.web.state import (
    _DashCore as _DashCore,
)
from schedule_forensics.web.state import (
    _Flash as _Flash,
)
from schedule_forensics.web.state import (
    _iso_date as _iso_date,
)
from schedule_forensics.web.state import (
    _LRUCache as _LRUCache,
)
from schedule_forensics.web.state import (
    _Role as _Role,
)

# ADR-0364 (phase 3, slice 6): the /trend page family - the "How it moved" header, the
# multi-version trend body and the /api/trend dataset builder - lives in ``web/trend.py``
# now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.trend import _how_it_moved_header as _how_it_moved_header
from schedule_forensics.web.trend import _trend_body as _trend_body
from schedule_forensics.web.trend import _trend_data as _trend_data
from schedule_forensics.web.volatility import _stability_band as _stability_band
from schedule_forensics.web.volatility import _vol_panel_open as _vol_panel_open
from schedule_forensics.web.volatility import _volatility_body as _volatility_body

# ADR-0386 (phase 4, slice 21): the /wbs page family - the optional-number table cell, the
# completion + SPI(t)/Earned-Schedule pivots, and the combo chart's JSON payload - lives in
# ``web/wbs.py`` now, extracted verbatim. Same ``X as X`` re-export idiom.
from schedule_forensics.web.wbs import _num as _num
from schedule_forensics.web.wbs import _wbs_body as _wbs_body
from schedule_forensics.web.wbs import _wbs_data as _wbs_data
from schedule_forensics.web.workbench import _workbench_body as _workbench_body

#: Locally-vendored static assets (CSS/JS) — served from /static; no CDN, no external fetch.
_STATIC_DIR = Path(__file__).parent / "static"


#: How often ``static/heartbeat.js`` beats, in seconds. Mirrored here because
#: :data:`CLOSE_GRACE` is only correct RELATIVE to it, and the JS is vendored with no build
#: step that could share the number. ``tests/web/test_browser_close_stops_promptly.py`` reads
#: the literal back out of the JS, so the two cannot drift apart silently.
HEARTBEAT_INTERVAL = 3.0

#: How long an armed close-fuse burns before the tool stops (ADR-0482).
#:
#: It MUST exceed :data:`HEARTBEAT_INTERVAL`. The fuse is cancelled by the next heartbeat, and
#: in this 35-route server-rendered app every link click unloads the page and arms it — so a
#: fuse shorter than the gap between beats would stop the tool on an ordinary click. Two
#: seconds of margin over the 3 s beat is enough for the new page to load and beat, and short
#: enough that a real close frees the local model's VRAM effectively at once instead of after
#: the 600 s idle grace.
CLOSE_GRACE = 5.0

#: How long uvicorn may drain in-flight connections after a stop is requested, in seconds.
#:
#: **Setting this at all is the fix for OR-13** (ADR-0483). ``uvicorn.Config`` defaults
#: ``timeout_graceful_shutdown`` to ``None``, and ``None`` is passed straight to
#: ``asyncio.wait_for``, where it means *wait forever*. A connection whose peer has stopped
#: draining its socket — a browser that went away with response bytes still queued to it —
#: then never leaves ``server_state.connections``, so ``Server.shutdown`` blocks for good:
#: the listening socket is closed, the process never exits, and the port stays unbindable.
#: Measured: the tool decided to stop and was still alive, holding its port, at the deadline.
#: That is the operator's "I close the browser and then I cannot open the program again".
#:
#: The bound is set by the LAUNCHER, not by taste: ``launcher._HANDOVER_TIMEOUT`` (20 s) is how
#: long a replacement launch waits for a stood-down predecessor to release the port before it
#: gives up — invisibly, under ``pythonw``, where stderr goes to nul. The whole stop must fit
#: inside that with room to spare: :data:`CLOSE_GRACE` (5 s) + the watchdog poll (2 s) + this
#: drain = ~12 s measured, leaving ~8 s of margin. Do not raise it without re-checking that sum.
#:
#: It does not shorten any legitimate response. A drain only starts once a stop has been
#: REQUESTED, which means the operator hit Quit, a replacement launch stood this one down, or
#: the browser has been gone for :data:`CLOSE_GRACE` (or the 600 s idle grace) — in every one
#: of those the peer is either absent or has asked to leave. Note the guard that looks like it
#: covers this, ``active_requests > 0``, does NOT: Starlette's middleware decrements on dispatch
#: return, which happens BEFORE the response body finishes streaming, so a stop can be requested
#: with megabytes still queued (measured). The browser's own heartbeat is what protects a live
#: download, not the in-flight counter.
#:
#: ``int``, not ``float``: that is uvicorn 0.52.4's annotation for the field.
SHUTDOWN_DRAIN_TIMEOUT = 5


def create_app(
    state: SessionState | None = None,
    *,
    auto_shutdown: bool = False,
    idle_grace: float = 600.0,
    ollama: OllamaLauncher | None = None,
) -> FastAPI:
    """Build the FastAPI app. ``state`` lets a test/launcher inject a fresh session.

    ``auto_shutdown`` (set by the desktop launcher) makes :func:`serve` run a watchdog that
    stops the server once the browser stops sending heartbeats for ``idle_grace`` seconds —
    so closing the window turns the whole tool off. ``request_shutdown`` is wired by
    :func:`serve`; the in-page "Quit" control and the watchdog both call it.

    ``idle_grace`` defaults to **600s (10 minutes)** of no heartbeat before the tool times out
    (ADR-0120). The page beats every 3s, but browsers throttle timers in a backgrounded/minimized
    tab — so a short grace would shut a still-open tool down when it was merely in the background.
    Ten minutes also lets the operator navigate away briefly (or let the laptop sleep) and come
    back to the same session. The in-page **Quit** control still stops it immediately.

    ``ollama`` (passed by the desktop launcher) is the Ollama process manager. It is started
    **lazily** — only when the operator turns the Ollama backend on in AI Settings — and stopped
    on tool close, so the tool never spins Ollama up for a session that never uses the AI (ADR-0122).
    """
    # Law 1, at every construction path (desktop launcher, `run()`, tests, embedding):
    # activate the CUI-redacting JSON log handler on the `schedule_forensics` namespace
    # (idempotent), then fail closed if a forbidden egress-capable dependency or cloud SDK
    # reached the runtime — the app refuses to build rather than serve with a leak path.
    configure_logging()
    assert_local_only()
    app = FastAPI(title="POLARIS²", docs_url=None, redoc_url=None, lifespan=_cui_lifespan)
    # ADR-0404: the desktop-launch path (no injected state) comes up with the PERSISTED AI
    # settings — armed once, armed on every launch. An explicitly injected state (tests,
    # embedders) is never touched, and loading is fail-soft + boundary-sanitized.
    app.state.session = state if state is not None else SessionState(ai_config=load_ai_config())
    app.state.auto_shutdown = auto_shutdown
    app.state.idle_grace = idle_grace
    app.state.ollama = ollama  # lazy-started on AI enable, stopped on close (None in tests)
    if ollama is not None:
        # ADR-0315: let routed Ollama backends mark REAL use (a successful generate) on the
        # manager, so shutdown can free GPU memory even when Settings was never opened. The
        # getattr guard keeps managers/fakes without record_use working unchanged.
        hook = getattr(ollama, "record_use", None)
        if callable(hook):
            app.state.session.ai_use_hook = hook
    app.state.last_beat = time.monotonic()
    app.state.browser_seen = False  # armed once the first heartbeat arrives
    app.state.shutting_down = False
    # When the browser told us a page is going away (ADR-0482): the monotonic instant of that
    # signal, or None when no close is pending. A heartbeat CLEARS it — that is how an ordinary
    # navigation (which unloads a page like any close) cancels the fuse it just armed.
    app.state.closing_at = None
    app.state.request_shutdown = None  # set by serve() to flip the server's should_exit
    app.state.active_requests = 0  # in-flight work holds the auto-shutdown watchdog
    kit = route_kit(app)
    session = kit.session
    _solvable_versions = kit.solvable_versions
    _pair_versions = kit.pair_versions
    _skipped_notice = kit.skipped_notice
    _EXPORT_MEDIA = kit.export_media
    _export_response = kit.export_response
    _bad_format = kit.bad_format
    app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

    @app.middleware("http")
    async def _liveness(request: Request, call_next: Callable) -> Response:  # type: ignore[type-arg]
        # A long import (several real .mpp files spawning Java) once starved the heartbeat
        # and the watchdog killed the server MID-LOAD. Any request in flight is proof the
        # operator is here: count it (the watchdog waits) and refresh the beat on completion.
        app.state.active_requests += 1
        try:
            response: Response
            # ADR-0264 SEC-3: a non-loopback Host is a DNS-rebinding read attempt — refuse
            # before ANY route logic runs (the rejection still carries the security headers).
            if not _host_allowed(request.headers.get("host", "")):
                response = JSONResponse({"error": "invalid host header"}, status_code=400)
            # ADR-0264 SEC-2 (corrected ADR-0268): a cross-site state-mutating request is the
            # CSRF signature — refuse it. Sec-Fetch-Site is the primary discriminator (Origin
            # is nulled by no-referrer on same-origin form navigations); Origin is the
            # fallback for pre-Fetch-Metadata clients.
            elif request.method in _UNSAFE_METHODS and not _csrf_safe(
                request.headers.get("sec-fetch-site"), request.headers.get("origin")
            ):
                response = JSONResponse({"error": "cross-site request refused"}, status_code=403)
            else:
                response = await call_next(request)
            for key, value in _SECURITY_HEADERS.items():
                response.headers.setdefault(key, value)  # CSP/nosniff on every response (Law 1)
            if request.url.path.startswith("/static/"):
                # Always revalidate vendored assets (cheap 304s stay). StaticFiles sends no
                # Cache-Control, so browsers heuristically cache JS/CSS — after an upgrade a
                # deployed install (fixed port = same cache origin) could keep executing the
                # OLD asset for days. Belt to the ?v= cache-busting braces in _bust_static.
                response.headers.setdefault("Cache-Control", "no-cache")
            return response
        finally:
            app.state.active_requests -= 1
            # ADR-0334: a LAUNCHER probing the port is not the operator being present. Refreshing
            # the beat for /api/whoami would push a predecessor's shutdown clock forward by the
            # full idle_grace at the exact moment it is being replaced — so the one endpoint whose
            # caller is another process, not a browser, is exempt. Every other path still counts.
            if request.url.path != "/api/whoami":
                app.state.last_beat = time.monotonic()

    @app.post("/api/closing")
    def api_closing() -> dict[str, bool]:
        """A page is unloading (``pagehide``) — arm the close fuse (ADR-0482).

        This is NOT "stop". Every one of this app's server-rendered routes unloads the page on
        a click, so this fires constantly during ordinary use; the next page's first heartbeat
        clears it. Only a fuse that burns past :data:`CLOSE_GRACE` with no beat means the
        browser really went away.
        """
        app.state.closing_at = time.monotonic()
        return {"closing": True}

    @app.post("/api/heartbeat")
    def heartbeat() -> JSONResponse:
        app.state.last_beat = time.monotonic()
        app.state.browser_seen = True
        app.state.closing_at = None  # a live page cancels any pending close (ADR-0482)
        return JSONResponse({"ok": True})

    @app.get("/api/whoami")
    def whoami() -> JSONResponse:
        """Identify this server process to a LAUNCHER probing the port (ADR-0334).

        Deliberately side-effect-free, which is the whole reason it is not ``/api/heartbeat``:
        a probe must not refresh ``last_beat`` or set ``browser_seen`` on the instance it is
        about to ask to stand down — doing so would extend the life of the very process being
        replaced, and could arm a watchdog that had never seen a browser at all.

        Carries no schedule content (Law 1) — just enough for the launcher to tell "an older
        copy of ME" from "some unrelated program squatting on 8321", which is the difference
        between a clean handover and failing visibly.
        """
        return JSONResponse(
            {
                "app": "schedule-forensics",
                "pid": os.getpid(),
                "version": _ASSET_VERSION,
                "launch_token": app.state.session.launch_token,
            },
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/api/system")
    def system_snapshot() -> JSONResponse:
        """Live LOCAL machine telemetry for the HUD dock (sysmon.js) — CPU/RAM/disk/GPU/temps.

        Local reads only (/proc, /sys, shutil, optional psutil, optional nvidia-smi) — nothing
        network-facing, so Law 1 is untouched; fields a platform can't provide are null."""
        from schedule_forensics.web import system as _system  # local: optional-psutil module

        return JSONResponse(_system.snapshot(), headers={"Cache-Control": "no-store"})

    @app.post("/api/shutdown")
    def shutdown() -> JSONResponse:
        shutdown_offload()  # tear down the SRA worker process, if one was started
        _trigger_shutdown(app)
        return JSONResponse({"stopping": True})

    # --- exports (M18): every view's tables, rendered locally as Excel or Word -------

    # ── /onepager: an Excel list as a swimlane one-pager + a PowerPoint slide (ADR-0446), with
    # the operator's logic links (ADR-0539). The page module lays the slide out and the SHARED
    # actions (web/onepager_actions.py — LODESTAR runs the same ones) decide what each route
    # does; these routes only move bytes and state. ──
    _PPTX_MEDIA = op_actions.PPTX_MEDIA

    # ── /onepager-compare: two One-Pager lists — PRIOR and CURRENT — matched on the (swimlane,
    # item) pair, every move in calendar days (ADR-0465). Same intake and the same shared actions
    # as /onepager; the page module compares and lays out. ──

    # ── Metric Workbench (ADR-0204): pick any library metric, computed per version like Acumen ──

    # ── Assessment Scorecards (issue #331): NASA STAT / GAO-10 / SRA-readiness + reserve sizing.
    # A consolidation of already-validated metrics into three named frameworks
    # (engine/scorecards.py) — no new metric math (Law 2). The reserve card runs the existing
    # seeded SRA Monte-Carlo on demand (off the page-load path). ──

    @app.get("/healthz")
    def healthz(request: Request) -> JSONResponse:
        return JSONResponse({"status": "ok", "loaded": len(session().schedules)})

    register_trends(app, kit)
    register_onepager(app, kit)
    register_quality(app, kit)
    register_changes(app, kit)
    register_schedule(app, kit)
    register_margin(app, kit)
    register_sra(app, kit)
    register_ai(app, kit)
    register_session(app, kit)
    return app


# NASA Schedule Management Handbook citations — verified against the committed reference PDF
# (00_REFERENCE_INTAKE/references/schedule-management-handbook-20240315-update.zip); the section
# numbers and the 50%-consumed corrective threshold are quoted from that document, not invented.
# CITATION CORRECTED (ADR-0254, verified against the PDF): the sentence "The corrective action
# threshold is set where the margin is 50% consumed" lives in §7.3.3.2.3 "Sufficiency of Margin"
# (printed p.324 / PDF p.325), NOT §7.3.3.1.6 as ADR-0230 recorded — and it is EXAMPLE-framed
# there ("In this example case, the P/p has chosen..."). §7.3.3.1.6's own Thresholds paragraph is
# deliberately non-numeric ("corrective action is required when significant margin is consumed");
# the handbook's general rule is that thresholds are program-set in the SMP.
_HB_CONSUME_SEC = "&sect;7.3.3.2.3 Sufficiency of Margin (the handbook's example threshold)"


@contextlib.asynccontextmanager
async def _cui_lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Clear the on-disk CUI cache as the ASGI app is torn down (ADR-0335).

    This is the hook that covers **SIGTERM**, and it is the only one that does. Measured, with a
    real server in a subprocess: uvicorn does handle SIGTERM gracefully, but ``capture_signals``
    restores the original handler and then re-raises the signal it captured, so the process dies
    of the default SIGTERM disposition *before* ``serve()`` returns — ``launcher.main``'s
    ``finally`` and the ``atexit`` backstop both never run (exit ``-15``, no hooks). SIGINT
    escapes that fate only because ``serve()`` deliberately suppresses ``KeyboardInterrupt``.

    | exit | lifespan | `finally` | `atexit` |
    | --- | --- | --- | --- |
    | Quit / `POST /api/shutdown` / watchdog / SIGINT | ✓ | ✓ | ✓ |
    | **SIGTERM** (logout, `kill`, system shutdown) | **✓** | ✗ | ✗ |
    | SIGKILL / `TerminateProcess` (Task Manager) | ✗ | ✗ | ✗ — see below |

    The SIGKILL row is the one no in-process hook can ever cover, and since ADR-0336 it is handled
    from the other end: the run marker a write leaves in the cache is still there at the next
    launch, which reads it as proof the previous run never reached a clear and empties the cache
    before doing anything else. :meth:`ScheduleCache.prune` remains the belt for what that does not
    reach — a cache written by a build older than the marker.

    Without this, an operator on macOS or Linux who simply logs out or shuts the machine down —
    a normal way to finish for the day — left the whole parsed-schedule cache on disk. Nothing
    is awaited before the clear: on a double Ctrl+C uvicorn sets ``force_exit`` and skips the
    ASGI shutdown event, and this body then runs only via task cancellation.
    """
    try:
        yield
    finally:
        cache = get_default_cache()
        cache.seal()  # the app is going away; nothing may write to disk from here on
        cache.clear()


def _trigger_shutdown(app: FastAPI) -> None:
    """Request a graceful server stop, once (idempotent). No-op if no server is wired.

    ADR-0335: a stop is also when the on-disk CUI cache (parsed schedule content + derived
    metrics) leaves the disk. Every graceful exit funnels through here — the in-page Quit
    control, ``POST /api/shutdown`` (including the stand-down a new launcher sends its
    predecessor, ADR-0334), and the browser-gone watchdog — so this is the one place that covers
    them all. ``launcher.main`` clears again in its ``finally`` and registers an ``atexit``
    backstop; this site is what covers ``web.app.run()``/``serve()`` used without the launcher.

    Order matters, and all three steps are deliberate:

    1. **Seal first.** uvicorn keeps serving until in-flight requests drain, so an import that
       started before Quit finishes *after* this clear and writes the schedule it just parsed
       back to disk (measured). ADR-0263's ``wipe_gen`` does not cover a shutdown — only
       ``/session/wipe`` bumps it. Sealing is instantaneous and closes that window for good.
    2. **Then request the stop**, so the listening socket starts closing immediately: a
       predecessor being stood down has only ``launcher._HANDOVER_TIMEOUT`` seconds to release
       the port before the replacement launch refuses to start.
    3. **Then clear**, off the critical path.
    """
    if app.state.shutting_down:
        return
    app.state.shutting_down = True
    cache = get_default_cache()
    cache.seal()
    callback = app.state.request_shutdown
    if callback is not None:
        callback()
    cache.clear()


def _is_idle(browser_seen: bool, idle_seconds: float, grace: float) -> bool:
    """True once a browser has connected and then gone quiet for longer than ``grace``."""
    return browser_seen and idle_seconds > grace


def _shutdown_due(
    *,
    browser_seen: bool,
    idle_seconds: float,
    grace: float,
    closing_seconds: float | None,
    close_grace: float,
) -> bool:
    """Whether the browser is gone, by EITHER of two independent routes (ADR-0482).

    1. **The long idle rule, unchanged.** No heartbeat for ``grace`` seconds (600 s). This is
       the walked-away case and it is deliberately generous: an operator reading a long report
       without clicking must never be shut down under them.
    2. **The close fuse.** The page told us it was unloading ``closing_seconds`` ago and no
       heartbeat has arrived since (a beat sets ``closing_at`` back to ``None``, so a live page
       is represented here by ``closing_seconds is None``). Because every navigation in this
       server-rendered app unloads a page, route 2 is only meaningful once the fuse has burned
       past ``close_grace`` — long enough for the next page to load and beat.

    ``browser_seen`` gates both: a server no browser has ever reached does not stop itself,
    whatever arrives on the wire.
    """
    if not browser_seen:
        return False
    if _is_idle(browser_seen, idle_seconds, grace):
        return True
    return closing_seconds is not None and closing_seconds > close_grace


def _watchdog(app: FastAPI, *, poll: float = 2.0) -> None:
    """Stop the server when the browser is gone (closing the window = tool off).

    Two routes, see :func:`_shutdown_due`: the 600 s no-heartbeat idle rule, and the short
    close fuse a ``pagehide`` beacon arms (ADR-0482) — which is what makes a deliberate close
    stop the tool in seconds instead of ten minutes.

    In-flight requests hold it off: a long import/trace is the opposite of an absent
    operator, even when the beat goes quiet because the work itself is consuming the
    server (the mid-load self-shutdown the operator hit)."""
    grace = app.state.idle_grace
    while not app.state.shutting_down:
        time.sleep(poll)
        if app.state.active_requests > 0:
            continue
        now = time.monotonic()
        closing_at = app.state.closing_at
        closing_seconds = None if closing_at is None else now - closing_at
        if _shutdown_due(
            browser_seen=app.state.browser_seen,
            idle_seconds=now - app.state.last_beat,
            grace=grace,
            closing_seconds=closing_seconds,
            close_grace=CLOSE_GRACE,
        ):
            if closing_seconds is not None:
                logger.info("the browser reported it was closing — shutting the tool down")
            else:
                logger.info("no browser heartbeat for %.0fs — shutting the tool down", grace)
            _trigger_shutdown(app)
            return


def serve(
    app: FastAPI,
    host: str = "127.0.0.1",
    port: int = 8765,
    *,
    server_factory: Callable[[uvicorn.Config], uvicorn.Server] = uvicorn.Server,
    log_level: str = "warning",
) -> None:
    """Serve ``app`` on a loopback address (refuses a non-local host — Law 1).

    Wires graceful shutdown: the in-page Quit control, ``POST /api/shutdown``, and (when the
    app was built with ``auto_shutdown``) the browser-gone watchdog all flip the server's
    ``should_exit``, so the process ends cleanly with nothing left running.
    """
    if not is_loopback_host(host):
        raise ValueError(f"refusing to bind a non-loopback host {host!r} (CUI: local-only).")
    server = server_factory(
        uvicorn.Config(
            app,
            host=host,
            port=port,
            log_level=log_level,
            # OR-13 / ADR-0483: without this uvicorn drains FOREVER and the tool that just
            # decided to stop never exits. See SHUTDOWN_DRAIN_TIMEOUT for why 5 and not more.
            timeout_graceful_shutdown=SHUTDOWN_DRAIN_TIMEOUT,
        )
    )
    app.state.request_shutdown = lambda: setattr(server, "should_exit", True)
    if app.state.auto_shutdown:
        threading.Thread(target=_watchdog, args=(app,), daemon=True).start()
    # Ctrl+C in the terminal: uvicorn has already caught SIGINT and run its graceful shutdown, but
    # Python 3.13's asyncio.run then RE-RAISES KeyboardInterrupt, which would dump a stack trace on a
    # perfectly clean stop and read as a crash. Swallow it so a deliberate stop looks like a stop.
    # The in-page Quit control and the browser-gone watchdog flip should_exit and return from run()
    # normally — they never raise here.
    with contextlib.suppress(KeyboardInterrupt):
        server.run()


def run(
    host: str = "127.0.0.1", port: int = 8765, *, auto_shutdown: bool = False
) -> None:  # pragma: no cover - server entrypoint (covered via serve() unit tests)
    """Serve the app on loopback. ``auto_shutdown`` enables the browser-gone watchdog."""
    serve(create_app(auto_shutdown=auto_shutdown), host=host, port=port)
