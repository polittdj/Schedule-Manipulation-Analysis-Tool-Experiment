# HOT-FIX2 — fixer after verifier 2 (Opus 5.5), POLARIS print hotfix, lead A182. Start 14:10Z.
T = wt/HOT (git diff HEAD md5 ba5af7b8 at start). Scratch: scratch/HOT-FIX2/.
Read: _COMMON-S16, STAGE-RULES, lanes/HOT.md, R-104 R-112 R-116 R-118 R-119 R-122 R-125 R-128 whole, HOT-V2.json/.md/-RETURN whole.
Import proof: T -> .../wt/HOT/src/schedule_forensics/__init__.py.
Instruments: HOT-V2's dialog driver v3/d2c.py, xt.py, reader rd3.py, srv.py COPIED to scratch/HOT-FIX2/drv (re-read whole); server T cui :8961 (served printguard.js sha1 = T's file).
## S1 RED on T (unchanged), my runs 14:12Z-14:14Z (real dialog, full Chromium 1243 headed under xvfb, Ctrl+P, 4188 chars selected, "Selection only" ticked, read back selOnly True selAvail True):
  R-T0-S1-help-sel-None-key n 2 ut 1..2 ub 1..2 · R-T0-S1-help-sel-Default-key n 2 ut 1..2 ub 1..2 ; pdftotext grep -ci controlled = 0 on both.
## S1: input-box selection ALSO offers the box (pre-fix T, /analysis #gridFind 14 chars selected, Ctrl+P, None): I-T0-input-sel-None-key selAvail True -> n 1 ut 1 ub 1 (unmarked). 
## FIX (printguard.js, 3rd IIFE: getSelection().removeAllRanges() on beforeprint). GREEN in the real dialog 14:14Z-14:15Z (served sha1 17d7aca3 = T's file):
  G-T1-S1-help-sel-None-key selAvail False -> n 26 ut - ub - · G-T1-S1-help-sel-Default-key n 37 ut - ub - · G-T1-input-sel-None-key n 12 ut - ub - ·
  G-T1-S1-an-sel-s1380-A4-MinHfOn-key (selection + scrolled 1380) n 11 ut - ub -, scroll given back 1380 · G-T1-help-sel-None-winprint n 26 ut - ub -.
  (red = R-T0 / I-T0 above = the tree without the clear.)
## QC-3 (assumptions, attacked on the unchanged tree / by run)
- A1 S1 reproduces on T: HELD (R-T0 above). A2 clearing on beforeprint withdraws the box (Ctrl+P) and the page prints whole, marked: HELD (G-T1). 
- A3 (NEW, not in V2) a selection inside a text box also offers the box: TRUE (I-T0) — removeAllRanges clears it too: HELD (G-T1-input).
- A4 the 7 CI mutants + A5 pgAsync/pgSmall + A6 vHscreen survive the current tests: to be shown by running the WHOLE file on each mutant copy (old tests green, new ones red by name).
- A7 ci.yml today: no if:/shell:/defaults:/needs: in print-marking, no if: in check, no top-level defaults (lodestar-py310 has a JOB-level defaults: shell bash — not print-marking): read by grep; the new guard green on T proves it.
- A8 page.pdf has no "Selection only": the CI witness of S1 reads the EVENT (selection gone after beforeprint), the paper only in the dialog (as R-125's scroll fix).
- FELL: the module's comment "the clip takes the bottom bar from ~20 px down" — HOT-FIX1B measured scr20 `nb -` (a ~10 pt band, bar kept), scr100 `nb 1..12`: corrected.
## T-ci2 / T-ci3 (TEETH, LAW 1 wiring) — wiring guard: 3 NEW tests (test_nothing_on_the_print_job_or_its_steps_can_switch_it_off,
## test_check_has_no_if, test_the_workflow_sets_no_default_shell); a key reader that sees if/shell/defaults/needs/continue-on-error at any depth, block or flow, quoted or not.
Mutants (my mk.py: HOT-V2's mk_ci.py / mk_ci3.py anchors RE-MADE, + my cvStepIfQuoted, cvJobDefaultsFlow, control cvHarmless) on copies of T (runm.sh), 14:17Z:
  ctl 10 passed · cvStepIf / cvStepIfHashFiles / cvStepIfQuoted / cvStepShell / cvJobDefaultsShell / cvJobDefaultsFlow / cvPrintNeedsBrowser: each `1 failed, 9 passed`
  FAILED ::test_nothing_on_the_print_job_or_its_steps_can_switch_it_off · cvCheckAlways `1 failed` ::test_check_has_no_if · cvWfDefaultsShell `1 failed` ::test_the_workflow_sets_no_default_shell ·
  cvHarmless (timeout-minutes) 10 passed. The 7 OLD tests pass on every mutant (= the survivors, re-shown).
## T-pg1 / T-pg2 — _printed_from now reads in the SAME evaluate as each dispatch (_PRINT_EVENTS; R-128's words); the full-screen scroll test uses it too;
## NEW test_a_page_scrolled_a_little_prints_from_its_top (1 px). Mutants on copies (cui module -k scroll/selection/telemetry), 14:19Z:
  pgAsync `3 failed` (scrolled_page_prints_from_its_top, page_scrolled_a_little, scrolled_page_with_a_chart_in_full_screen) · pgSmall `1 failed` (page_scrolled_a_little).
## S1 CI witness (event): test_a_selection_is_cleared_before_the_print, test_a_selection_in_a_text_box_is_cleared_before_the_print, twin test_mutation_no_selection_clear_on_print_keeps_it_by_name.
  selNoClear `3 failed` (both witnesses; the twin by its anchor) · selAsync (clear deferred by setTimeout 0) `3 failed` the same.
## vHscreen — NEW test_the_telemetry_dock_shows_on_screen + twin test_mutation_the_telemetry_dock_hidden_on_screen_goes_red_by_name:
  vHscreen copy: `FAILED test_the_telemetry_dock_shows_on_screen` ('the telemetry dock is gone from the screen', 'none'). (Also red there: mH's twin by anchor count 2, and the scroll test by a Page.goto timeout
  that follows mH's route handler raising inside playwright — re-run alone on the copy: the scroll test PASSES; on T 3 x 10 passed.)
## FLOOR moved BY NAME: MIN_PASSED 205 -> 211 and ci.yml `-lt 205` -> `-lt 211` (the modules now hold 89 + 122 = 211, `--co` 211 collected; R-125's rule).
  Red first: MIN_PASSED 211 with ci.yml at 205 -> FAILED test_the_print_job_fails_unless_enough_tests_passed ("one test fewer passed the job", 210 passed); then ci.yml 211 -> 10 passed.
## TEXT: X-ci (ci.yml comment: what check's needs buy, N-ci1 quoted, the R-128 forbids listed; the wiring guard's docstring the same) · X-q7a (base.css comment: position holds ONE shape only, the class listed, the containing-block kind named).
## X-q7b — Q7's disclosed list lives in DESIGN-H-v3 Q7 -> ADR-0568 (the LEAD's close-out text; not a file this lane owns). Corrected wording, from HOT-V2's measured 52 shapes (two readers):
  "position:fixed!important holds ONE shape: an unlayered type-only `position` rule. It does not hold: a layered position rule; a later same-specificity or a more
  specific !important rule (e.g. :root{zoom:1.75!important}); a rule on the bars that hides, un-fixes, moves, clips or shrinks them (display, visibility, opacity, transform,
  translate, scale, zoom, clip-path, filter, mask-image, content-visibility, contain, top/bottom:auto, left:200vw, height:0 or max-width:0 with overflow:hidden,
  text-indent, -webkit-text-fill-color:transparent, letter-spacing, an !important font-size that shrinks them); a rule that hides them by another selector
  (body>*{display:none}, [data-no-i18n]{display:none}); a rule that makes BODY or HTML their containing block (transform, filter, perspective, backdrop-filter,
  contain:layout|paint, will-change on body); a later !important body padding:0 (content under the bars); html,body{height:100%;overflow:hidden} (one sheet).
  will-change on the BARS themselves HOLDS (HOT-V2), so it is not in the list as a bar rule. None of these is shipped (HOT-V2's computed census, 36 pages x 4 themes)."
  base.css's comment (X-q7a) now names the class in one sentence and points to ADR-0568.
## Extra dialog run (14:40Z): a REAL mouse-drag selection (2453 chars), JS on, Ctrl+P, None: box not offered (selAvail False) -> N-T1-js-help-drag-sel-None-key n 26 ut - ub -.
  Scripting OFF + drag + "Selection only": the driver hung twice (timeout 100 s / 200 s): NOT MEASURED -> UNVERIFIED (with scripting off no script can clear a selection;
  the guard's CSS does not reach the selection copy, so S1 there is EXPECTED to stand: a disclosed limit for ADR-0568 unless measured otherwise).
## THE GATE on T (gate/summary.txt, 14:23Z-14:35Z, one file per run): wiring 10 passed · guard module 122 passed · cui module 89 passed (89 + 122 = 211 = the floor) ·
  audit_20260923_tst 3 passed 9 xfailed · browser_resolver 5 · parity_tolerance_ledger 7 · workflow_action_pins 8 · precommit_blocklist (hook census) 179 · intake_manifest 12 ·
  axis_titles 35 passed 3 skipped · ui_scale 2 · ui_chrome_controls_browser 8 · print_noprint 1 · airgap 5 · sec_hardening 9 · static_cache 4 · nasa_theme 8 · target_and_theme 22 ·
  ui_control_effect_census 59 · accessibility 12 · activity_drill 9 · adr0188_batch 5 · app 32 · boot_screen_chromium 16 · dd_line_ledger 36 · gantt_consistency 16 ·
  header_and_loading 3 · home_shell 10 · launch_sequence 8 · portfolio_shell 14 · r11_panel_contract 25 · r12_library_toolbar 17 · responsive 3 · sra_view 19 · version_chip 4 ·
  visuals 28 · hud_layer 16 · lodestar_server 119 · lodestar_pyz 36 · installers `1 failed, 74 passed`: test_embedded_wheel_is_in_lockstep_with_the_source_tree (base.css /
  chartframe.js / printguard.js drifted vs the embedded wheel) = EXPECTED, the close-out's wheel + installers rebuild (R-116); it was red on the lane before me (base/chartframe).
  Statics: ruff All checks passed · format 1487 already formatted · mypy Success (190) · bandit exit 0 · node --check printguard / chartframe OK · ci.yml yaml.safe_load OK.
  No Python in src changed (no 3.10 probe needed); no LODESTAR archive member (no rebuild).
END 14:44Z. T git diff HEAD md5 9936e6dc (+ the untracked wiring guard). Servers / browsers stopped. Mutant copies removed (m/_base kept as scratch).
