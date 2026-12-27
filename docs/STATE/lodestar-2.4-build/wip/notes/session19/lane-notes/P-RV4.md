# P-RV4 notes (Opus 5.5 high) — lane P loop 4 re-verifier, 2026-12-17. Tree T=$B/wt/PB. Scratch $B/scratch/P-RV4. Edit nothing tracked.
- 21:41Z brief read (S19-ROUND2.md whole, LEAD-RULINGS R-175..R-187, P-FIX4 notes/RETURN, P-RV3-RETURN, P-V2-planmode).
- 21:44Z baseline = f197e16 + session19/wip/PB-build-on-f197e16.patch (== P-RV3's c/T on every changed file, cmp). Loop-4 diff = 4 files: ci.yml, wiring guard, test_lodestar_pyz.py (comment), guard module. Saved scratch/P-RV4/loop4-small.diff, loop4-guard.diff.
- 21:45Z started CI step VERBATIM (extracted from ci.yml -> scratch/P-RV4/ci_step.sh) under bash -e -o pipefail on copy c/T: log ci_step.out / run_ci_step.log
- 21:51Z CI step VERBATIM on copy: '397 passed in 523.65s', STEP EXIT 0, no SKIPPED. --co per module 89+122+18+168=397. Step's checks on the real print.txt: floor 397 exit 0; floor 398 exit 1 => floor == real count exactly. ruff check/format clean on T (2505 files). ci.yml parses (yaml), steps listed.
- 21:55Z wiring guard (scratch/P-RV4/wiring.sh): T 10 passed; base ci.yml 2 failed BY NAME (runs_both..., fails_unless_enough...); own ci.yml mutants c1 floor396, c2 floor211, c5 floor398 -> fails_unless_enough; c3 drop guard mod, c4 drop sheets mod, c6 -k narrowing, c7 dup module -> runs_both. ALL RED BY NAME.
- 21:56Z own mutants of the CSS (scratch/P-RV4/mut.py, forms differ from P-FIX4's twins), screen witness ONLY (twins deselected), -rf --tb=line:
  null 6 passed. r1 @media screen,print 5 red; r1b @media all 5 red (chromium-deck passes: deck has a print zone, expected); r2 guard
  display:none -> visibility:hidden 6 red ("the guard is shown ... [1440,126]"); r2b guard's screen rule dropped 6 red; r3 hide rule leaked
  to screen 4 red ("the app is hidden"); r4 lifted .ls-root hide leaked 1 red (chromium-launch, "the app is hidden"); r5 force leaked 4 red
  ("the guard is shown ... [1440,91]"); r6 .ls-root visibility leak 4 red ("the app is hidden"); r7 .ls-root pointer-events:none 4 red and
  r8 full-screen body::after overlay 4 red ("a click on the app's first control does not reach it"). 0 Timeouts in any log. ALL RED BY NAME.
- test-file mutants (twins included): w1 screen_faults returns [] -> 4 twins red; w2 app-hidden clause off -> g9b twins red (2); w3 guard
  clause off -> g1 twins red (2). The 'reached' / control-box clauses have NO twin (a weakening there passes the module) -> NOTE.
- 21:57Z ci.yml readers in T (read-only flags, PYTHONPATH=T): audit+resolver+ledger+wiring+action pins 33 passed 9 xfailed; installers
  1 failed (test_embedded_wheel_is_in_lockstep... = REBUILD NEEDED, expected) 74 passed. T porcelain md5 unchanged before/after.
- 21:58Z probe (copy only, scratch/P-RV4/probe1.keep.log): guard mode: element-only visibility:hidden at (1,2,2) and (0,3,2) HELD; children
  visibility (0,2,1) held, (0,2,2) tie and (0,3,1) BLANK -> TEXT-1's new words TRUE. Lifted (launch + empty): display/visibility/position at
  5 classes (0,5,1) HELD, at 6 classes (0,6,1) BLANK; children display at (0,6,2) tie BLANK -> TEXT-B's new words TRUE.
- MEMBERS comment: MEMBERS has 60 entries, printguard.js the only POLARIS static file (others are lodestar_* / fonts / ico); printguard.js
  unchanged since ad6bfebe (git log) -> TEXT-2 TRUE.
- Anti-weakening: guard module removed 4 comment lines only; ci.yml: comment lines, the pytest line (superset), floor 211->397 (raised);
  wiring guard: MIN_PASSED 211->397 (old value in a comment), MODULES +2; test_lodestar_pyz: 1 comment line. No assert deleted or loosened.
- New twin anchors GUARD_GATE / GUARD_HIDDEN_ON_SCREEN each once in the CSS (measured); no anchor-once pin for them (NOTE).
- TEXT found: stale "two/both" words made false by loop 4: ci.yml (the pipefail comment "both modules skip"; the floor comment "the tests
  the two modules hold"), wiring guard (module docstring line 1 "runs both print modules", lines 19-20 "ONLY the two modules ... both
  modules skip", line 46 "#: the job, and the two modules it must run", line 128 test docstring "exactly the two print modules").
