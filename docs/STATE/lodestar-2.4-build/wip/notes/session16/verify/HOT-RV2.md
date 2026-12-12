# HOT-RV2 — re-verifier after fixer 2 (Opus 5.5), POLARIS print hotfix, lead A182. Start 14:44Z.
T = wt/HOT, git diff HEAD md5 9936e6dc (+ untracked wiring guard). Scratch scratch/HOT-RV2/. I edit no tracked file.
Read: _COMMON-S16, R-104 R-112 R-116 R-128 whole, lanes/HOT.md, HOT-V2.json, HOT-FIX2-RETURN.md, HOT-FIX2.md, HOT-V2.md (mutant sections).
Import proof: .../wt/HOT/src/schedule_forensics/__init__.py.
## (a) fix2's diff: pre = HEAD + V2's hot.diff (md5 ba5af7b8) + V2's mut/_base wiring guard (cmp-equal to _base for ci.yml/base.css/printguard.js/cui module); post = T. scratch/HOT-RV2/fix2.diff.
## (b) CI mutants (V2's mk_ci.py / mk_ci3.py, unchanged makers, on hardlinked copies with the mutated file made real): ci-summary.txt
(a) READ: 5 files changed by fix2 (ci.yml comment + floor 205->211; base.css comment only; printguard.js 2nd IIFE removeAllRanges on beforeprint + header sentence; wiring guard +3 tests, MIN_PASSED 205->211, docstring;
 cui module: _printed_from now ONE evaluate (dispatch+read+afterprint+read), full-screen test's 2 lines -> _printed_from(page)[0]==0 (same claim, read in the dispatch's evaluate: R-128), +1 px scroll test, +3 selection tests, +2 HUD tests).
 Asserts deleted/loosened: NONE (the full-screen test's assert is the same value read earlier; MIN_PASSED raised). No rule added to base.css (comment only). Behaviour beyond findings: none beyond R-128's ruled clear (selection not given back: said in the comment).
 TEXT candidate: wiring guard docstring "so that check can never report success over a red sheet" contradicts its own quote two lines up (GitHub reports a skipped job's status as Success).
(b) CI: ctl 10 passed; cvStepIf / cvStepShell / cvStepIfHashFiles / cvJobDefaultsShell / cvPrintNeedsBrowser -> 1 failed ::test_nothing_on_the_print_job_or_its_steps_can_switch_it_off; cvCheckAlways -> ::test_check_has_no_if;
 cvWfDefaultsShell -> ::test_the_workflow_sets_no_default_shell; control cvInstallStepIf (timeout-minutes) 10 passed. audit_20260923_tst 3p 2s 7xf on all (unchanged).
 Mine (mk_extra.py): xStepCOE 2 failed (…installs_chromium_and_cannot_be_switched_off, …nothing_on_the_print_job…), xJobNeedsQuoted, xCheckIfQuoted, xWfDefaultsQuoted: each red by name.
(b) src mutants (V2's mk_src.py: pgAsync pgRaf pgSmall pgSmooth vHscreen vZscreen vFscreen vGoff) running: run_src.sh -> src-summary.txt (started 14:47Z). Then dialog.sh (runs.json, 10 runs), then gate.sh.
(b) src mutants, cui module whole on each (src-summary.txt, 14:47Z-15:21Z):
 pgAsync 3 failed ::test_a_scrolled_page_prints_from_its_top, ::test_a_page_scrolled_a_little_prints_from_its_top, ::test_a_scrolled_page_with_a_chart_in_full_screen_prints_from_its_top · pgRaf the same 3 · pgSmooth the same 3 ·
 pgSmall 1 failed ::test_a_page_scrolled_a_little_prints_from_its_top · vHscreen 4 failed incl ::test_the_telemetry_dock_shows_on_screen ('the telemetry dock is gone from the screen', 'none') (+ twins by anchor, + white_ink by a goto timeout after a twin's route raised) ·
 vZscreen ui_chrome_controls 1 failed ::test_ui_scale_rescales_the_rendered_page_and_persists (cui: twins by anchor + full-screen test y 0) · vFscreen census -k chartframe_fullscreen 1 failed ::test_chartframe_fullscreen_toggles_and_returns; cui ::test_mutation_the_full_screen_chart_printed_goes_red_by_name ·
 vGoff (rule G without top/bottom:auto): cui 89 passed; guard 2 failed = ONLY the mG twin's anchor ("rule G is not where the twin expects it"; landscape by a goto timeout after it). W8 (behaviour) green under it: NOTE N-goff (text-pinned only; not fix2's code; V2 made it but recorded no run).
(c)+(d) REAL DIALOG (d2c.py = HOT-FIX2's copy of V2's v3 driver, re-read whole; rd3.py V2's reader; full Chromium 1243 headed, xvfb; T :8971 printguard sha1 17d7aca3 = T's file; red copy selNoClear :8972; main (V2's archive, cmp = HEAD) :8973):
 RED first: RED-main-help-Letter-None-100 n 23 ut 2..23(22) ub 1..23(23) · RED-selNoClear-help-sel-None-key (Ctrl+P, selAvail True, selOnly True) n 2 ut 1..2 ub 1..2.
 T: S1-help-sel-None-key 4188 chars selected, Ctrl+P -> "selectionOnly not available", n 26 ut - ub - · S1-help-sel-Default-key n 37 - - · S1-input-sel-None-key (gridFind, 14 chars) not available, n 12 - - ·
 D-help-Letter-None-100 n 26 - - · D-help-Letter-None-175 (window.print) n 26 - - · D-help-Letter-None-175-key (Ctrl+P) n 26 - - · PG-an-None-s250-win n 12 - -, after sy 250 · PG-an-None-s1380-win n 12 - -, after sy 1380.
 Instrument note: the headed Chromium tried www.google.com 20 times (proxy refused): the browser's own traffic, as V2 recorded.
(e) GATE on T (gate-summary.txt, 15:05Z-15:34Z, one file per run, 45 files): all green except the two EXPECTED: test_r10_performance_contract ::...[jarvis] (environment-only, _COMMON) and
 test_installers ::test_embedded_wheel_is_in_lockstep_with_the_source_tree (close-out wheel rebuild, R-116). Key lines: wiring 10 · cui 89 · guard 122 (=211 = the floor) · precommit census 179 · ui_scale 2 · chrome_controls 8 ·
 census 59 · airgap 5 · sec_hardening 9 · print_noprint 1 · lodestar_frame 49 · lodestar_pyz 36 · standing_rules 7. Statics: ruff clean · format 1487 · mypy Success 190 · bandit exit 0 · node printguard/chartframe OK · yaml ok.
END 15:35Z: T unchanged (git diff HEAD md5 9936e6dc, same status). Servers/browsers stopped; mutant copies removed (base/ kept as scratch).
UNVERIFIED (unchanged from FIX2/V2): Selection only with scripting OFF; Firefox/Safari print-selection; Chromium other than 1243; physical printer; a live GitHub run of the wiring mutants / N-ci1.
