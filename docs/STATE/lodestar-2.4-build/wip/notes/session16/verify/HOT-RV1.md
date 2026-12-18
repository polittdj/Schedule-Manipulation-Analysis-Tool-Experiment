# HOT-RV1 — re-verifier after fixer 1 (POLARIS print hotfix, LAW 1 on main), lead A182, R-119. Started 2026-12-11 08:24Z
Read WHOLE: _COMMON-S16, A182 R-104 / R-112 / R-116 / R-118 / R-119, lanes/HOT.md, HOT-V1.json, HOT-FIX1-RETURN.md, HOT-FIX1.md.
Import trap: `PYTHONPATH=T/src:T/tests python -c "import schedule_forensics…"` -> T/src/schedule_forensics/__init__.py.
NOTE: HOT-V1's scratch (scratch/HOT-V1/: drv/, mut/) SURVIVES in this container (same session 16) — reused, read first.

## QC-3 (assumptions this re-verify rests on)
Q1 the builder's tree = main + scratch/HOT-V1/hot.diff (V1 saved it 06:01, after R-118's SKILL edit) -> the fixer's own diff is
   (T) minus (that). Checked: rebuilt `pre` (git archive a6e81648 + hot.diff, applies clean); diff per file:
   ci.yml 0, SKILL.md 0, guard module 0; base.css 26 lines (rule F + the rule Z comment), chartframe.js 16 (beforeprint exit),
   cui module 341 lines; + new untracked tests/guards/test_print_marking_ci_wiring.py. HOLDS.
Q2 V1's mutant recipes (mut/mk_css.py, mk_ci.sh) apply to the FIXED tree by anchor (each asserts count == 1). To check by running.
Q3 V1's dialog driver (drv/drv2.py, ana.py, runs-FS*.json) still runs here (xvfb, full Chromium). To check by running.

## log
- 08:25Z dialog batch launched (drv copy of HOT-V1's, unchanged; runs-RV1.json 11 runs + runs-RV1G.json 2 guarded)
- 08:29Z dialog batch 1 DONE (scratch/HOT-RV1/dlg.ana; V1's reader rd.py via ana.py). Q3 HOLDS (driver runs).
  (c) P1 reproducer GONE on T: `T-fs-None n 12 nt - nb -` · `T-fs-None-bg nt - nb -` · `T-fs-Default n 13 nt - nb -` ·
  `T-fs-MinHfOn n 12 nt - nb -` · `T-fs-key-None (Ctrl+P) nt - nb -` · `TU-fs-None (unc) nt - nb - other False`.
  Instrument still red on main: `M-fs-None n 11 nt 1..11 nb 1..11`.
  (d) /help Letter None: `T-help-None-z100 n 26 nt - nb -` · `T-help-None-z175 n 26 nt - nb -`.
  NEW (mine, not in V1/FIX1's batteries): `T-fs-None-z175 [None/Letter/sc100] n 12 nt - nb 1..12` — a chart in FULL SCREEN at
  Size 175 %: EVERY sheet's BOTTOM marking missing (pdftotext: no bottom line; png/fs175-01.png vs fs100-01.png). Isolating
  (batch 2: rest vs fs, T vs builder's pre-fix tree vs main, again, Ctrl+P, Default, 90 %).
- 08:33Z batch 2 (dlg2.ana), Letter, Margins None, chart in full screen unless "rest":
  `T-rest-z175 n 12 nt - nb -` · `T-fs-z175-again n 12 nt - nb 1..12` · `T-fs-z175-key (Ctrl+P) nt - nb 1..12` ·
  `T-fs-z175-Default n 13 nt - nb -` · `T-fs-z090 nt - nb -` · builder's pre-fix tree `P-fs-z175 nt 1..12 nb 1..12`,
  `P-rest-z175 nt - nb -` · main `M-fs-z175 n 18 nt 1..18 nb 1..18`, `M-rest-z175 nt 1..18 nb 1..18`.
  => FINDING RP1 (PRODUCT, LAW 1): P1 is only PARTLY fixed — a chart in full screen at Size 175 % prints every sheet with NO
  bottom marking at Margins None, by window.print() AND Ctrl+P (3 of 3). Narrower than P1 (top restored), but R-104 line 1.
- 08:35Z the module's CHEAP route (cheap175.py: the module's own _expanded_chart path + _edge_faults, headless page.pdf) does
  NOT show it: `size 1.75 fs True infs True sheets 12 kinds {}` (also 1, 0.9). So the CI witness cannot see RP1 (the exit
  lands after page.pdf). Hypothesis: the beforeprint EXIT (candidate b) is the cause at 175 %. Batch 3 tests it on copies:
  mExitF (exit removed = c alone) and mFsF (rule F removed = b alone), + T at 1.25 / 1.5, Min+hf, A4.
- 08:41Z batch 3 (dlg3.ana), Letter None, full screen: copies X = mExitF (exit removed: c alone), F = mFsF (rule F removed: b alone)
  `X-fs-z175 nt - nb 1..12` · `X-fs-z175-key nt - nb 1..12` · `X-fs-z100 nt - nb -` · `F-fs-z175 nt - nb 1..12` ·
  `F-fs-z100 nt - nb -` · T: `z150 nb 1..12` · `z125 nb 1..12` · `z175-MinHf nt - nb -` · `z175-A4 n 11 nb 1..11`.
  => the exit hypothesis FELL: RP1 is neither b nor c alone; it is full screen x any Size above 100 % (1.25 / 1.5 / 1.75),
  Margins None, Letter and A4; at rest the same Size marks (T-rest-z175). Pre-existing on main (worse: all sheets, both bars,
  at rest too) and on the builder's tree (both bars). Mechanism UNMEASURED. Xvfb (no window manager) only: UNVERIFIED on a desktop.
- (a) THE FIX'S DIFF (T minus builder's tree, scratch/HOT-RV1/fix-*.diff): base.css +rule F `:not(:root):fullscreen{display:none!important}`
  in the print block + rule Z comment reworded (X1); chartframe.js +beforeprint exit (only when this frame is fullscreen);
  cui module: _edge_faults + PAINTED-OVER check + under widened to the bar's ground (_bar_box; a superset of the old window),
  W1 at_least 2 -> EDGE_PAGES[path] (stricter), W10 docstring, new: vRbot twin, `charted` fixture, P1 witness [bg-off,bg-on],
  mFs twin, exit witness, mExit twin, T2 witness + vZidx twin; new tests/guards/test_print_marking_ci_wiring.py (4 tests).
  ci.yml / SKILL.md / guard module: unchanged by the fixer. NO assert deleted or loosened (every changed assert is stricter).
  Beyond its findings: the exit on beforeprint is a user-visible change (a chart leaves full screen when the page is printed) —
  it is R-119's candidate b, chosen WITH c; NOTE for the lead (R-119 said "choose the one"), not a STOP.
  T2 witness excludes `under` (V1 N5, unruled) — disclosed in its docstring.
- 08:4xZ guarded (noUAD, dialog, None): TG-fs-None == TG-rest-None: 1 sheet, identical text md5 aa4800da (pdftotext).
- CI wiring mutants (mut/runci.py, ci-summary.txt), wiring guard on each: control 4 passed; RED BY NAME: ciNeeds ->
  test_the_print_job_is_in_checks_needs; ciOneModule, ciDeselect -> ..._runs_both_print_modules_and_only_them; ciNoSkipFail,
  ciNoPipefail, rvExit0, rvOrTrue -> test_a_skipped_print_run_fails_the_job; ciIf, ciContinue, ciNoChromium ->
  ..._installs_chromium_and_cannot_be_switched_off. SURVIVE (mine, new): rvCollectOnly (`--co` on the pytest line: the job
  collects, runs nothing, exits 0, no 'skipped'), rvAddopts (PYTEST_ADDOPTS=--co on the step), rvGrepNever (the skip grep's
  pattern made unmatchable, 'skipped'/'SKIPPED' still substrings) -> TEETH T-ci (backlog class: deliberate edits).
  ciSkillNeeds: survives; the audit test reads `3 passed, 2 skipped` in my copy (no .git / intake) vs `3 passed, 9 xfailed` on T
  -> my copy cannot judge it; re-run on T after the chain (V1 called it text only).
- 09:57Z (b) FILE-LEVEL MUTANTS on the FIXED tree (mut/runmut.py, summary.txt; witnesses only, -k "not mutation", cui -x then
  guard -x): ctl0 `cui 53 passed / guard 103 passed`. RED BY NAME (first red):
  V1's survivors: vZidx -> test_a_maximised_chart_prints_under_the_marking (T2 closed); vRbot ->
  test_every_sheet_carries_the_marking_at_every_dialog_margin[/help-Letter-0] (T3 closed).
  design ten: mR, mClone, mPx, mFix, mInset, mH -> W1[/help-Letter-0]; mInk -> test_the_marking_prints_legibly_in_every_theme[console];
  mG -> test_the_guarded_sheet_at_margin_none_keeps_the_bars_off_the_notice[paged-deck-landscape]; mImp ->
  test_a_type_only_page_rule_cannot_put_the_bars_back_in_the_flow; mZ -> test_the_screen_size_never_reaches_the_paper[1.75-Letter].
  V1's own red: vZsoft, vZbody -> W10[1.75-Letter]; vTop, vBot, vRtop, vHsoft, vFont34, vInset1 -> W1[/help-Letter-0]; vBg, vColor ->
  legibly[console]; vGpos -> test_every_polaris_page_carries_the_guard[/launch]; vRtop6 (V1 triage) -> keeps_its_size[0.5].
  V1's triage (cosmetic / equivalent, V1-classified): vGmargin, vLR, vNowrap, vRbot6, vRoomPaged — survive both modules whole, as V1 found.
  Fixer's P1: mFsF (rule F dropped) -> test_a_chart_in_full_screen_prints_every_sheet_marked[bg-off]; mExitF (exit dropped) ->
  test_a_chart_in_full_screen_leaves_it_before_the_print.
  Mine, survive: vFsoft (rule F without !important: no author display rule on .cf-frame competes — equivalent TODAY, fragile),
  vFvis (visibility:hidden instead of display:none — equivalent unless a descendant sets visibility:visible), vFroot (`:fullscreen`
  incl. root: the product never fullscreens the root — unreachable), vExitAll (exit regardless of which frame — equivalent on paper).
- ciSkillNeeds: the audit test's 2 skips in my copy are the git tracked-file checks (line 104: "not a git work tree"; xfailed on T);
  test_a0923_tst_004 RAN and passed -> ciSkillNeeds survives as V1 found ("text only"). NOTE.
- (e) GATE on T (53 files one per run, gate/summary.txt; fixer's list ⊇ every test naming chartframe / base.css / fullscreen / cf-max):
  52 rc=0, test_r10_performance_contract.py `1 failed, 21 passed` = [jarvis] (ENV-ONLY, _COMMON-S16). cui `80 passed`, guard
  `122 passed`, ci_wiring `4 passed`, precommit_blocklist `179 passed`, audit tst `3 passed, 9 xfailed`. ruff: All checks passed!
  format: 1487 files already formatted · mypy: no issues in 190 files · bandit rc=0 · node --check chartframe.js ok.
  Not run: tests/installer/test_installers.py (V1 N9, close-out).
- 10:17Z VERDICT: REOPEN on RP1 (PRODUCT, LAW 1). Everything else the fix claims HOLDS.
