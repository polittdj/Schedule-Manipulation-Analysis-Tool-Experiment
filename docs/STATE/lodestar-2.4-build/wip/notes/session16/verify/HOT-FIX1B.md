# HOT-FIX1B — second fixer, loop 1, POLARIS print hotfix (lead A182, R-122). Started 2026-12-11 10:18Z. RP1 cap ~11:35Z.
Read WHOLE: _COMMON-S16, A182 R-104/R-112/R-116/R-119/R-122, lanes/HOT.md, HOT-FIX1-RETURN, HOT-RV1.md, HOT-RV1-RETURN.
Scope: (1) RP1 — one time-boxed attempt, mechanism measured first, judged only in the real dialog; (2) T-ci — job asserts a
minimum PASSED count from the summary line; wiring guard red BY NAME on --co / PYTEST_ADDOPTS=--co / never-matching grep.
## log
- 10:19Z import: the server runs from T (srv.py `cd T; PYTHONPATH=T/src:T/tests`), as RV1's servers3.sh.
- Reproducer: copied RV1's drv2.py (full Chromium headed, xvfb-run, R-104 flags) -> scratch/HOT-FIX1B/drvM.py + a PROBE option:
  print-only fixed markers (QP<n> top:n%, QV<n> top:n vh, QBZERO bottom:0, QBBAR bottom:2.6vw) and JS snapshots on
  beforeprint / matchMedia('print') change / afterprint / fullscreenchange (scrollY, viewport, root zoom, bar rect). qread.py
  prints where each marker lands on each sheet (pdftotext -bbox-layout).
- 10:20Z batch M1 (outM1.ana), Letter None, T: RP1 REPRODUCED `T-fs-z175-probe n 12 nt - nb 1..12`; controls
  `T-rest-z175-probe nb -`, `T-fs-z100-probe nb -`. Markers, fs-z175: every TOP-anchored fixed marker lands where it does at
  rest (QP90@713, QV90@713, same as rest); EVERY BOTTOM-anchored fixed box is gone (QBZERO, QBBAR, the bar) on every sheet.
  JS: the only difference between fs-z175 and rest-z175 in print media is scrollY: fs-z175 was scrolled (pre sy 1380: the
  driver scrolled the chart's Full-screen button into view, below the fold at 175 %) and the print-media snapshots show
  sy 116 / 50 / 156 vs 0 at rest; fs-z100 had sy 0 (button above the fold). The root zoom in print = 1 in all three;
  the bar's computed bottom is the same (26.806px at Letter None); the print viewport (cw x ch 1031 x 1525) is the same.
  HYPOTHESIS (to refute): the mechanism is the page's SCROLL OFFSET carried into the print, not full screen and not Size.
- 10:21Z batch M2 (outM2.ana): the hypothesis SURVIVED its refutation attempt — AT REST, Size 100 %, scrolled to 1380 px:
  `R-rest-z100-scr n 12 nt - nb 1..12` (window.print), `R-rest-z100-scr-key nt - nb 1..12` (Ctrl+P), `R-rest-z175-scr nb 1..12`;
  full screen at 175 % with the document scrolled back to 0 before the print: `R-fs-z175-top nt - nb -` (MARKED);
  Default margins scrolled: `R-rest-z100-scr-Def n 13 nt - nb -`.
  => RP1 IS NOT ABOUT FULL SCREEN OR SIZE. It is the page's SCROLL OFFSET at the moment of print, at Margins None. Full screen
  and Size > 100 % only made the driver scroll (the chart's button below the fold). BROADER THAN RP1: any POLARIS page printed
  at None while scrolled down loses the BOTTOM bar on every sheet (top bar stays). Earlier batteries printed from scroll 0.
- 10:24Z batch M3 (outM3, sweep, rest, z100): scr0 `nb -` (QBZERO@787 QTR@787 QBBAR@771 all present); scr20 `nb -` but
  QBZERO and QTR (top:100vh;translateY(-100%)) GONE, QCVH@777 kept; scr100 `nb 1..12`, every marker below ~720 pt gone
  incl. top-anchored QCVH (top:calc(100vh-30px)) and QCP (top:calc(100%-30px)), QV90@713 kept; scr400/1380 the same;
  A4 scr400 `nb 1..11` and QV90 (758) gone, QV80 (673) kept; Default scr1380 `nb -` (bars at 52 / 720).
  MECHANISM (measured): at Margins None the FIXED layer of every sheet is CLIPPED from the bottom by a band that grows with
  the scroll offset (20 px -> ~10 pt, 100 px -> > 37 pt); it is a clip, not a shift — top-anchored boxes in that band vanish
  too (so a CSS re-anchoring of the bar cannot fix it). The top band is never clipped. Not seen at Default.
  Candidate J1 (JS): on beforeprint remember scrollX/Y and scrollTo(0,0); on afterprint scroll back. Batch M4 (injected
  into the page, no tree edit yet).
- 10:27Z batch M4 (outM4.ana), J1 INJECTED into the page on T (no tree edit): EVERY run marked on every sheet —
  `J1-rest-z100-scr1380 nt - nb -` · `-key (Ctrl+P) nt - nb -` · `J1-rest-z175-scr1380 nb -` · `J1-fs-z175 nb -` (RP1's own
  reproducer) · `J1-fs-z175-key nb -` · `J1-fs-z150-A4 n 11 nb -` · `J1-fs-z175-Def n 13 nb -` · `J1-rest-z100-scr400-A4 nb -`;
  the scroll is given back after the print (sy_after 1380 / 400 / 1056). In-flow content is not clipped (M3: per sheet,
  scr100 and scr1380 print exactly 5 words fewer than scr0 = the bottom bar's words; content identical).
- 10:29Z CHEAP ROUTE (cheapscroll.py, the module's own _at_margin('0') + _dialog_pdf + _edge_faults, headless) on T, NO fix:
  /help and the chart page at scroll 0 / 100 / 1380: `kinds {}` every time (26 and 12 sheets). => page.pdf does NOT show
  the clip; CI cannot witness it on paper. A CI witness must be the EVENT (like the exit): beforeprint scrolls to 0,
  afterprint gives it back; the paper only in the real dialog here.
- PLACEMENT: the reset must run on EVERY document that prints the fixed bars: chrome.py's _LAYOUT and launch.py's own page
  (/launch has printguard.js but NOT chartframe.js). The one script on both is printguard.js (ADR-0566) — NOT a file the lane
  brief, R-119 or R-122 gave the fixer => built and measured in a COPY of T (scratch/HOT-FIX1B/fx/), carried as a patch for
  the lead's ruling (COMMON: a fix in a file not owned is a STOP).
- 10:30Z FIX COPY fx = `cp -al T` with printguard.js and the cui module UNLINKED first (T's inodes untouched: stat link
  count 1 on T's printguard.js). fx/printguard.js: a second IIFE (beforeprint: remember scrollX/Y, scrollTo 0,0 instant;
  afterprint: back), header line amended ("reads nothing of the page but where it is scrolled to"). node --check ok.
  fx cui module: + test_a_scrolled_page_prints_from_its_top[/help,/launch] (the EVENT) + twin mTop
  test_mutation_no_scroll_reset_on_print_stays_scrolled_by_name. Servers verified: 8931 serves fx's printguard (1 hit),
  8932 serves T's (0). Dialog batches FXb (12: at rest scrolled, /help, /launch, guard, nojs + 3 T controls) and FXa (the
  R-122 matrix: full screen x Size 100/125/150/175 x Letter/A4 x None/Default x window.print/Ctrl+P = 32) running.
- 10:31Z T-ci in T: ci.yml print-marking step + a PASSED-count floor (202 = cui 80 + guard 122, RV1's gate lines) read from
  pytest's last line (`tail -n 1 print.txt | grep -oE "[0-9]+ passed"`); wiring guard + MIN_PASSED=202 and 3 tests:
  test_the_print_job_fails_unless_enough_tests_passed (runs the step's post-pytest script under bash -e -o pipefail on REAL
  pytest output of a scratch module: 202 passed -> 0; 201 -> non-zero; --co of 202 -> non-zero),
  test_the_print_job_runs_the_tests_it_collects (no --co family option on the line; no PYTEST_ADDOPTS in the workflow),
  test_the_skip_check_matches_pytests_own_skip_report (the skip `if grep` block on real -rs output with a skip -> non-zero;
  all-pass -> 0). Not yet run (one process at a time: the dialog batch owns the machine).
- 10:34Z batch FXb (outFXb.ana; server 8931 = fx, 8932 = T): fx marks every sheet — /analysis at rest scrolled 1380 Letter
  None (window.print and Ctrl+P), A4 Size 175 % scrolled 1380, A4 Size 125 % scrolled 400 Ctrl+P, /help scrolled 3000 at None
  (n 26) and at Minimum + hf (n 27), /launch at None (n 1; NOT scrollable at 1400x900: scrolled 0) — each `nt - nb -`, the
  scroll given back after (sy_after = the scroll). Guarded (noUAD, scrolled 1380) and scripting off: ONE sheet, bars at
  57 / 190 pt in the flow around the notice, the same on T and fx (rd's "nb 1" is its 15 % band, not a missing bar).
  Scripting off + mouse wheel: the scroll itself is UNVERIFIED (sy_after reads 0 with JS off).
  NOTE (page-dependence of the clip): T, /help scrolled 3000 at None prints every sheet marked (`T-help-scr3000 nb -`), while
  T /analysis scrolled 100+ does not — the clip is not on every page. Its trigger on /analysis is NOT measured (UNVERIFIED);
  the fix does not depend on it (no scroll -> no clip, measured on both pages).
- 10:34Z fx re-synced with T's T-ci files (ci.yml, wiring guard; rm + cp, no write through a link). diff fx vs T = printguard.js
  and the cui module only.
- 10:44Z batch FXa (outFXa.ana): THE R-122 MATRIX ON fx, chart in full screen (fs True in all 32, no error): Size 100 / 125 /
  150 / 175 % x Letter / A4 x None / Default x window.print() / Ctrl+P — 32 of 32 `nt - nb -` (n 12 / 13 Letter, 11 A4).
  Content: fx /help scrolled 3000 prints the same 7459 words (md5 27cb3927) as T's /help scrolled 3000; /analysis fx scrolled
  vs T scroll 0: equal but for the probe markers pdftotext merged into words.
- 10:45Z chains launched: chainT.sh (T: wiring guard, CI mutants on mut/_base, ci.yml readers, HOT-FIX1's two print modules,
  precommit census, statics) then chainF.sh (fx: RED first on T's printguard.js, green, printguard readers, print modules,
  airgap / sec_hardening / r11 / noprint, ruff on the cui module, node --check).
- 10:46Z T-ci RED/GREEN (mut/runci.py, a copy of RV1's, base mut/_base = cp -al T; ci-summary.txt): T `7 passed`.
  RED FIRST: preFix (ci.yml as HOT-FIX1 left it, no count) -> test_the_print_job_fails_unless_enough_tests_passed.
  THE THREE (R-122): rvCollectOnly, rvAddopts -> test_the_print_job_runs_the_tests_it_collects; rvGrepNever ->
  test_the_skip_check_matches_pytests_own_skip_report. Mine: fbNoCount, fbFloor1 (floor 1), fbCountExit0 ->
  ..._fails_unless_enough_tests_passed; fbAddoptsTop (workflow-level env), fbSetupOnly -> ..._runs_the_tests_it_collects.
  Earlier ten all still red by their names (ciNoSkipFail / rvExit0 now also redden the new skip test; rvOrTrue 3 tests).
- 10:52Z chainT DONE (gateT/summary.txt), T: wiring guard `7 passed`; audit tst `3 passed, 9 xfailed`; browser_resolver 5;
  parity_tolerance_ledger 7; workflow_action_pins 8; precommit_blocklist `179 passed`; HOT-FIX1's files re-run once: cui
  `80 passed in 202.08s`, guard `122 passed in 147.20s`; mypy no issues (190); bandit rc=0; ruff: 1 E501 in my guard test
  -> fixed (argv built first) -> `All checks passed!`, `1487 files already formatted`, wiring guard `7 passed` again.
- 10:52Z chainF (fx): RED FIRST on T's printguard.js (fxred): the witness [/help] [/launch] and the twin red (3 failed).
  The witness's /launch param FELL: /launch does not scroll at all (scrollY 0 at 1400x900 and at 900x300; FXb's dialog
  run also scrolled 0) -> no clip possible there; the param is dropped (the reset still runs there, harmless).
  fx: printguard readers green: axis_titles 35 passed 3 skipped, r11_panel_contract 25, airgap 5, sec_hardening 9,
  print_noprint 1, guard module `122 passed` (printguard.js's own anchors still hold), wiring 7. intake_manifest (1 failed
  5 errors) and precommit_blocklist (4 failed) are `git ls-files` in a copy WITHOUT .git (CalledProcessError 128) — not
  judgeable in the copy; both green on T today; to re-run on the tree the patch lands in. node --check printguard.js ok.
- 11:00Z fx witnesses reworked: test_a_scrolled_page_prints_from_its_top (/help), NEW
  test_a_scrolled_page_with_a_chart_in_full_screen_prints_from_its_top (RP1's own state: Size 1.75, ⤢ below the fold, the
  page left scrolled in full screen), twin mTop. ruff + format clean on the module. chainF2: RED2 / GREEN2 / full module.
- 11:04Z chainF2: RED2 (fx's witnesses on T's printguard.js): test_a_scrolled_page_prints_from_its_top,
  test_a_scrolled_page_with_a_chart_in_full_screen_prints_from_its_top, the twin -> 3 failed. GREEN2 on fx `3 passed`.
  Full cui module on fx `83 passed in 205.50s`.
- 11:05Z chainF3: printguard mutants on copies of fx: mTopF (reset's event renamed) -> both witnesses + twin red by name;
  mBack (no scroll back on afterprint) -> test_a_scrolled_page_prints_from_its_top red. Patch floor: fx + pt/b's ci.yml and
  guard (floor 205 = 83 + 122) -> wiring `7 passed`. T's CI mutants re-run after the guard's cosmetic argv edit: identical
  verdicts (all 19 red by name, ctl 7 passed).
- 11:05Z PATCH scratch/HOT-FIX1B/RP1-printguard.patch (diff -ruN, -p1, applies to T: verified with patch on copies): printguard.js
  (+ the print-from-the-top IIFE), the cui module (+3 tests), ci.yml floor 202 -> 205 and the guard's MIN_PASSED 205. The
  printguard.js / module in it are byte-identical to fx's (cmp), the files every dialog batch and test above ran.
- 11:05Z TEXT fixed in T: ci.yml's comment "measured faithful to the real dialog, sheet for sheet" scoped to a page printed
  from its top (a scrolled print is clipped only by the dialog, R-122). yaml parses; wiring + action pins `15 passed`; ruff ok.
- RP1 CAP: started 10:18Z, mechanism measured 10:24Z, fix measured clean in the real dialog 10:44Z — inside the cap.
  NOT carried into T: printguard.js is not a file the lane brief / R-119 / R-122 gave the fixer (COMMON: STOP).
