# P-FIX4 RETURN (Sonnet 5.5; lane P loop 4 fixer; session 20, lead A186). Notes: notes/P-FIX4.md. T = wt/PB. STATUS: DONE. lead_ruling_needed: none (no STOP).
CHANGED in T (4 files, uncommitted; src / CSS / JS untouched; no assert deleted or changed — removed lines are comments, docstrings and the two floor constants 211 -> 411):
 .github/workflows/ci.yml; tests/guards/test_print_marking_ci_wiring.py; tests/lodestar/test_lodestar_print_guard_browser.py; tests/lodestar/test_lodestar_pyz.py.
TEETH-CI: `print-marking` now runs all four print modules (POLARIS's two, then LODESTAR's two), carries the browser job's JDK step (the sheets module has one Java-gated test
  and a skip fails the job), floor 411 in ci.yml (`-lt 411` + message) AND MIN_PASSED = 411 (+ MODULES x4) in the wiring test. MEASURED: a COPY of T in CI's shape (PYTHONPATH=src
  only, the job's order): "411 passed in 483.58s", exit 0, 0 SKIPPED (= 89 + 122 + 18 + 182, `--co` per module). RED FIRST: the new wiring tests vs the old ci.yml: 3 failed
  (..._runs_both_print_modules_and_only_them, ..._fails_unless_enough_tests_passed, the new ..._gives_lodestars_java_test_a_jdk_only_root_can_change); GREEN after: 11 passed.
  Mutants of the new ci.yml, each red by name: dropSheets / dropGuard / dropBothLodestar (modules test), floor211 / floor410 (floor test), noJdk (JDK test). 34 passed 9 xfailed over the
  other ci.yml readers.
TEETH-2: W13 in the guard module — screen_faults(page) reads (no click) the guard's display + box, the app root's display + box, and whether elementFromPoint at the first link's
  centre reaches it; 12 witnesses (deck / empty / compare-empty / launch x Chromium / non-Chromium / scripting-off) + 12 in-memory twins. Green on T (24 passed). FILE-level mutants in
  copies: g9b (@media print -> @media all): 11 of 12 red, g1 (guard base display:none dropped): 12 of 12 red — assertion sentences ("the guard shows on screen (...)", "the app is hidden on
  screen (...)"), 0 Timeout. (g9b also shows the lifted nothing-to-print guard on screen in Chromium: empty / compare-empty / launch red there too.)
TEXT-1 + TEXT-B (the POSITIONING comment, measured by probe on T): visibility:hidden at (0,2,2) on the guard ELEMENT alone is HELD (also at (0,4,2)); on its CHILDREN at (0,2,2) it blanks
  the sheet, (0,2,1) held. W8 (lifted nothing-to-print): `:root` + five `:not(.k)` `body *` = (0,6,1) blanks it (display, visibility, body>*), four = (0,5,1) held: six classes, no id.
  TEXT-2: the pyz MEMBERS comment now says exactly ONE of Polaris²'s static files (printguard.js) and carries the 60.
P-V2's owed reruns (file-level mutants in copies; the in-module twins and anchors tests deselected): vPos 33 behavioural reds, vForcePlain 33, vForceId 4 (the no-layer witnesses), the id
  child copy 3 (test_without_the_layer_the_guards_children_still_hold[...classes-out-rank-the-child-force]) — each RED BY NAME (the other failures in those runs are anchor errors, not counted).
  The plain force without `visibility` (g6b): 0 behaviour reds (146 pass; 4 anchor errors only) — SHOWN EQUIVALENT: the children are forced visible by their own rule, so the element's
  visibility never reaches the paper (probe: a (0,4,2) hidden rule that beats the force still prints the marked sheet).
FINDINGS (class first)
- NOTE: docs/STATE/HANDOFF.md line 28 (in T) says the job "runs ONLY the two print modules ... needs 211" — false once this lands (four modules, 411). Not edited (state docs are the
  lead's stage-F rewrite; test_state_docs does not pin it).
- NOTE: the ci.yml `print-marking` job's runtime grows by ~200 tests of LODESTAR (the four modules measured 8 min on this shared box).
- NOTE: my first full run read "1 failed, 410 passed" — MY COPY lacked tools/ (the Java test's converter); not a product finding; with tools/ linked 411 passed.
- NOTE: P-V2's g6a / g8b / g5b (redundant-declaration mutants) were not in this brief and were not re-run.
UNVERIFIED: GitHub's runner (the JDK step is the browser job's words; the Java-gated test ran here on this machine's java, not the runner's); real non-Chromium browsers (simulated in Chromium 158).
