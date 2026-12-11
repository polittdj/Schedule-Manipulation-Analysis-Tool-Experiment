# JOIN-FIX2 — lane JOIN fixer, R-151 candidate A. Session 17, lead A183. Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
T = $B/wt/JOIN (detached 019c7e4). Started 21:54Z (date -u). Predecessor JOIN-FIX STOPPED (T unedited); its scratch survives (same container).
Owns: base.css rule B split ONLY (ink into one shared rule naming .cui-banner.op-print-mark). No app.css edit.
## In progress
## QC-3 (on unchanged T)
A1 base.css rule B (`body>.cui-banner{...color:#000!important;background:#fff!important;border:0!important;box-shadow:none!important}`) is
   inside the R-104 @media print block; the deck strips (`.cui-banner.<m>[.bottom].op-print-mark`, onepager_links.js strip()) are inside
   .op-print-page, so rule B does not reach them. HOLDS (read; JOIN-FIX's measurement: strips rgb(255,255,255) on rgb(80,43,133)).
A2 the R-104 twins' anchors (_FIXED "position:fixed!important;left:0", _BAR_FONT, _INSET_*, _BAR_INK "color:#000!important;background:#fff!important",
   _SIZE_RULE, _ROOM, _CLONE) each occur once and the split keeps each once (the _BAR_INK literal moves with the ink, count 1). Checked after edit.
A3 LODESTAR loads no base.css: server STATIC_ASSETS css = lodestar_tokens/studio/launch only; build_lodestar has no base.css; op-print-mark
   occurs only in app.css + onepager_links.js (POLARIS). HOLDS (grep) -> no archive member, no REBUILD.
A4 the guard block (html:not(.sf-print-marks) ...) sets no ink on body>.cui-banner; unaffected by a split of rule B. HOLDS (read).
## RED / GREEN (deck file WHOLE, Chromium 158 headless-shell, Playwright 1.63.0)
RED  on unchanged T (21:55-21:57Z): `pytest tests/web/test_onepager_deck_browser.py` -> "24 failed, 39 passed in 105.45s", all 24 at :580 (inks == banners).
     Names: scratch/JOIN-FIX2/red-names.txt. Strip ink before (probe styles-before.json, print media): rgb(255,255,255) on rgb(80,43,133)
     (console/daylight/apollo), rgb(233,213,255) on rgb(58,22,96) (jarvis); bars rgb(0,0,0) on rgb(255,255,255).
EDIT (21:57Z): base.css rule B split — position/font/padding stay on `body>.cui-banner`; the ink (color/background/border/box-shadow,
     all !important, text unchanged) moved into ONE new rule `body>.cui-banner,.cui-banner.op-print-mark{...}` right after it, with a
     3-line comment. Anchors of the R-104 twins each still count 1 (_BAR_INK, _FIXED, _BAR_FONT, insets, _SIZE_RULE, _HUD_RULE, _CLONE).
GREEN on T (21:57-22:00Z): deck file -> "63 passed in 139.46s". No test file edited, no assert changed.
## In progress: mutants m1 (strip selector removed) / m2 (whole new rule removed) in copies scratch/JOIN-FIX2/m1, m2.
## MUTANTS (copies scratch/JOIN-FIX2/m1, m2 = T's src+tests+pyproject; import proved under m1)
m1 ".op-print-mark dropped from the new rule" (= the ink back on the bars only): deck file "24 failed, 39 passed in 105.56s" — the SAME 24
   names as the red on T (diff of sorted FAILED lists empty), all at :580. RED BY NAME.
m2 "the whole new rule removed" (no print ink on bars OR strips): deck file "63 passed in 110.63s" — the deck test only compares strips
   to banners (both theme ink, equal, >= 4.5:1), so it cannot see m2. -> the marking module must hold it (run below).
m2 on tests/web/test_cui_marking_every_sheet_browser.py: "2 failed, 87 passed in 190.13s": `test_mutation_white_ink_goes_red_by_name` red
   (its anchor `_replaced` count 0 == 1: the twin cannot find _BAR_INK) + `test_mutation_position_without_important_goes_red_by_name[type-only-rule]`
   (Page.goto /help 30 s TIMEOUT: load, not m2 — the module green on T below). NOTE (pre-existing, also main's): NO positive witness reads the
   bars' print ink as black on white; removing rule B's ink entirely is caught only by the mInk twin's anchor count. Not in this lane.
## REAL DIALOG (re-created driver: HOT-V1's drv.py is GONE with its container)
- scratch/JOIN-FIX2/probe/dlg.py: full Chrome for Testing 158 (/opt/pw-browsers/chromium-1243/chrome-linux64/chrome) HEADED under
  `xvfb-run -a`, flags --no-sandbox --disable-background-networking --disable-component-update --no-first-run --remote-debugging-port=0;
  the POLARIS deck page served from the tree on PYTHONPATH (the deck test's own session/serve helpers); window.print() opens the REAL
  preview (chrome://print); a std-lib WebSocket (probe/miniws.py) to that target sets the dialog's OWN model (print-preview-app.model_:
  margins, cssBackground, headerFooter), READS THE TICKET BACK, and clicks the dialog's own Save (Save as PDF, fresh profile).
  (Playwright's CDPSession could not reach the preview: non-flat attach delivered no replies.) The browser's own start-up calls to
  www.google.com were refused by the proxy (4x; the browser's, as HOT-V1 N10 / R-98 found; nothing of a schedule).
- scratch/JOIN-FIX2/probe/rd.py (MINE): pdftotext -bbox-layout marking lines + pdftoppm 100 dpi: ground = commonest colour in the line's box,
  ink = darkest pixel; BLACK-ON-WHITE iff ground >= 245 per channel and ink <= 40 and dark share > 2 %.
- First run T console, bg OFF, Margins None, A4: ticket {dest "Save as PDF", margins 1, bg false, pages 2}; 2 sheets, each 2 marking lines
  ground (255,255,255) ink (0,0,0) BLACK-ON-WHITE.
- Batch (dlgbatch.sh, BATCH.txt) running 22:12Z: m1 console/jarvis (red expected), T x4 themes bg0 None, bg1 None, Default, Minimum, Compare.
- BATCH RESULT (22:12-22:14Z, every ticket read back: dest "Save as PDF", the margins and bg asked):
  m1 (strip selector removed) console bg0 None: 2 sheets, 4 strips ground (80,43,133) NOT black on white; jarvis: ground (58,22,96) NOT. RED.
  T: /onepager K2 console/daylight/apollo/jarvis bg0 None; console bg1 None; jarvis bg1 Default; console bg0 Default; apollo bg0 Minimum;
  /onepager-compare K3 jarvis bg0 None, daylight bg1 None: EVERY sheet (2 or 3) 2 marking lines, ground (255,255,255) ink (0,0,0)
  BLACK-ON-WHITE: 44 of 44 strips. LOOKED at sheet 1 of T-jarvis-bg0-none and m1-jarvis-bg0-none (60 dpi PNG): black on white vs white on purple.
## SCREEN UNCHANGED (probe/styles.py, before = unchanged T 21:5xZ, after = T edited; cmp.py)
- 15 computed properties of every .cui-banner, /onepager K2 and /onepager-compare K3, 4 themes, states screen-rest / screen-built (after
  beforeprint) / screen-after (afterprint): ALL SAME (24 of 24 keys). Under print media: ONLY the .op-print-mark strips differ (theme ink ->
  color rgb(0,0,0), background rgb(255,255,255), border 0, box-shadow none); the body bars identical.
## GATE (T edited; one file per run, gate.sh, logs scratch/JOIN-FIX2/gate/) — in progress 22:14Z on
ruff check "All checks passed!"; ruff format --check "2444 files already formatted"; tests/guards/test_precommit_blocklist.py "179 passed".
(see SUMMARY lines appended at the end)
GATE RESULTS:
  tests/web/test_cui_marking_every_sheet_browser.py :: 89 passed in 162.31s (0:02:42)
  tests/web/test_print_guard_non_chromium_browser.py :: 122 passed in 117.39s (0:01:57)
  tests/web/test_print_noprint.py :: 1 passed in 1.51s
  tests/guards/test_print_marking_ci_wiring.py :: 10 passed in 1.08s
  tests/lodestar/test_lodestar_deck_browser.py :: 13 passed in 19.42s
  tests/lodestar/test_lodestar_frame_browser.py :: 49 passed in 8.39s
  tests/lodestar/test_lodestar_glyph_table_browser.py :: 19 passed in 48.83s
  tests/lodestar/test_lodestar_launch_browser.py :: 14 passed in 3.52s
  tests/lodestar/test_lodestar_page_hygiene_browser.py :: 9 passed in 10.78s
  tests/lodestar/test_lodestar_page_space_browser.py :: 76 passed in 207.33s (0:03:27)
  tests/lodestar/test_lodestar_progress_browser.py :: 45 passed in 16.91s
  tests/lodestar/test_lodestar_schedule_card_browser.py :: 13 passed in 4.83s
  tests/lodestar/test_lodestar_schedule_page_browser.py :: 162 passed in 150.25s (0:02:30)
  tests/lodestar/test_lodestar_studio_browser.py :: 80 passed in 62.01s (0:01:02)
  tests/lodestar/test_lodestar_pyz.py :: 36 passed in 14.01s
  tests/lodestar/test_lodestar_server.py :: 197 passed in 33.02s
  tests/web/test_airgap.py :: 5 passed in 10.00s
  tests/web/test_responsive.py :: 3 passed in 0.71s
  tests/web/test_target_and_theme.py :: 22 passed in 4.35s
  tests/web/test_home_shell.py :: 10 passed in 1.54s
  tests/web/test_version_chip.py :: 4 passed in 0.87s
  tests/web/test_activity_drill.py :: 9 passed in 1.76s
  tests/web/test_axis_titles.py :: 35 passed, 3 skipped in 0.24s
  tests/web/test_app.py :: 32 passed in 6.31s
  tests/web/test_sra_view.py :: 19 passed in 9.29s
  tests/web/test_adr0188_batch.py :: 5 passed in 1.22s
  tests/web/test_dd_line_ledger.py :: 36 passed in 0.33s
  tests/web/test_accessibility.py :: 12 passed in 2.05s
  tests/web/test_visuals.py :: 28 passed in 5.75s
  tests/web/test_launch_sequence.py :: 8 passed in 1.11s
  tests/web/test_static_cache.py :: 4 passed in 0.79s
  tests/web/test_header_and_loading.py :: 3 passed in 0.69s
  tests/web/test_portfolio_shell.py :: 14 passed in 1.07s
  tests/web/test_sec_hardening.py :: 9 passed in 1.52s
  tests/web/test_nasa_theme.py :: 8 passed in 1.43s
  tests/web/test_gantt_consistency.py :: 16 passed in 3.51s
  tests/audit/test_audit_20260923_tst.py :: 3 passed, 9 xfailed in 2.21s
  tests/web/test_boot_screen_chromium.py :: 16 passed in 47.32s
  tests/web/test_r11_panel_contract.py :: 25 passed in 16.33s
  tests/web/test_r12_library_toolbar.py :: 17 passed in 3.55s
  tests/web/test_ui_control_effect_census.py :: 59 passed in 145.36s (0:02:25)
  tests/web/test_r10_performance_contract.py :: 1 failed, 21 passed in 9.01s
  DONE
  r10's one red = test_panelkit_click_drives_a_performance_tile[jarvis]: the common brief's named ENVIRONMENT-ONLY red (not chased).
  mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0. test_lodestar_pyz 36 passed: lockstep green, no archive
  member changed -> NO REBUILD. git status: only base.css modified (+5 / -1).
  The marking module 89 passed on T = mInk and every R-104 / rule-B twin still red BY NAME (twins pass when their mutation is caught).
## DONE (22:35Z). Files changed: src/schedule_forensics/web/static/base.css only. No test edited, no pin moved.
UNVERIFIED: CfT 160 (CI's browser) not run here — Chromium 158 only; non-Chromium print not run (the guard file 122 passed);
  Letter / other papers / scale in the real dialog not run (A4 default only, None / Default / Minimum); the R-104 hotfix's full dialog matrix not re-run.
NOTE for the lead (pre-existing, main too, not this lane): no positive test reads the bars' print ink as black on white — m2 (the whole ink rule
  removed) is caught ONLY by the mInk twin's anchor count; the deck test (inks == banners) cannot see it.
