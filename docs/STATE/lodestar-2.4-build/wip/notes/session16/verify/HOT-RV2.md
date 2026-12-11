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
