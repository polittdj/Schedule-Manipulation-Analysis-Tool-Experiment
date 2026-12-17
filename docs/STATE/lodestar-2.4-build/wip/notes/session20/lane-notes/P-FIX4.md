# P-FIX4 notes (Sonnet 5.5; lane P loop 4 fixer; session 20, lead A186). T = $B/wt/PB. Scratch: $B/scratch/P-FIX4, mutants $B/mut/P-FIX4, runs $B/runs/P-FIX4
Import trap: PYTHONPATH=<tree>/src[:<tree>/tests]; printed module path = <tree>/src/schedule_forensics/__init__.py (T, snap, mutant copies each).
## QC-3 (plan attacked before editing)
- A1 the four modules collect and run together in CI's shape: `pytest --co` with PYTHONPATH=src only (no tests/ on the path), POLARIS modules first:
  411 tests collected = 89 + 122 + 18 + 182 (the lodestar modules import `web.*` and `lodestar_probe`; tests/web has __init__ so tests/ lands on sys.path
  when the POLARIS modules are collected first). SURVIVED.
- A2 the sheets module's one Java test: `java` present here; on CI a skip fails the job, and the converter's guard refuses a world-writable JDK
  (the browser job's step): the print job gets the same step. NEW wiring test pins it (red on the old job, red on the mutant with the step removed).
- A3 TEETH-2 must read the page, not click: the app root + first link + elementFromPoint (no click). SURVIVED (see below).
- A4 TEXT-1 / TEXT-B words checked by probe (probe_text.py), not copied from the notes.
## TEETH-CI
- wiring test (tests/guards/test_print_marking_ci_wiring.py): MODULES 2 -> 4, MIN_PASSED 211 -> 411 (docstrings/comments updated; no assert removed; test names kept).
- RED FIRST (old ci.yml = $B/scratch/P-FIX4/ci.orig.yml, new wiring test): 3 failed, 8 passed —
  test_the_print_job_runs_both_print_modules_and_only_them, test_the_print_job_fails_unless_enough_tests_passed, and the new JDK test.
- GREEN after the ci.yml edit (four modules on the pytest line; a JDK step before it; floor 411 in both places): 11 passed.
- Mutants of the new ci.yml (copy tree $B/mut/P-FIX4/wire), each red BY NAME: dropSheets, dropGuard, dropBothLodestar -> ..._runs_both_print_modules_and_only_them;
  floor211, floor410 -> ..._fails_unless_enough_tests_passed ("one test fewer passed the job"); noJdk -> ..._jdk_only_root_can_change.
- other ci.yml readers (workflow_action_pins, browser_resolver, parity_tolerance_ledger, audit_20260923_tst): 33 passed 9 xfailed with the first edit.
## TEETH-2 (print-only)
- tests/lodestar/test_lodestar_print_guard_browser.py: section W13: screen_faults(page) reads the guard's display+box, .ls-root's display+box, and whether
  elementFromPoint at the first link's centre reaches it. 12 witnesses (4 pages x chromium / non-chromium / scripting-off), 12 twins (in-memory patches).
  GREEN on T: 24 passed.
- Mutants as FILE-level CSS edits in copies ($B/mut/P-FIX4/g9b, g1): g9b (@media print -> @media all): 11 of 12 witnesses red (the app hidden on screen /
  the guard shown; chromium deck passes: the lifted deck has no empty-page rule); g1 (the base display:none dropped from the guard): 12 of 12 red.
  Failures are assertion lists of sentences ("the guard shows on screen (...)", "the app is hidden on screen (...)"), 0 Timeout.
## the measured total (the floor)
- a COPY of T with the final tests/CSS (mut/P-FIX4/snap; src + tests + tools symlink + intake symlink; module path printed = snap/src), CI's shape
  (PYTHONPATH=src only, the four modules in the job's order, `-q -p no:cacheprovider -rs`): "411 passed in 483.58s (0:08:03)", exit 0, 0 SKIPPED lines
  (runs/P-FIX4/four3.txt). Per module (--co): cui 89, polaris guard 122, lodestar sheets 18, lodestar guard 182 = 411 (the 24 W13 tests included).
  An earlier run of the same copy (four2.txt) read "1 failed, 410 passed": the failure was MY COPY's: it had no tools/ (the Java test's converter,
  load_twin timed out at 180 s); with tools/ linked the test passes alone (16 s) and the full run is 411. Not a product finding.
- MIN_PASSED = 411 in tests/guards/test_print_marking_ci_wiring.py and `-lt 411` + the message in ci.yml.
## TEXT
- TEXT-1 + TEXT-B (one comment, the POSITIONING block): probe_text.py (scratch) on T, measured: guard mode, visibility:hidden!important at (0,2,2) on the guard
  ELEMENT alone HELD (also at (0,4,2)); on its children at (0,2,2) BLANK, (0,2,1) held. Lifted nothing-to-print (launch + empty): `:root` + five `:not(.k)` + `body *`
  {display:none} = (0,6,1) BLANK; same for visibility:hidden and for body>*; four `:not` = (0,5,1) HELD. So "(one id)" was wrong: six classes, no id.
  The comment now says exactly that (and keeps P-FIX3's "one id moves it" attributed to P-FIX3).
- TEXT-2: tests/lodestar/test_lodestar_pyz.py MEMBERS comment: "NONE of Polaris²'s static files any more" -> exactly ONE (printguard.js); history extended to 60.
## P-V2's owed reruns (jobs2): FILE-LEVEL mutants (CSS edited in a copy, module path printed per copy), the guard module's witnesses run with the in-module
## twins (`mutation_`) and the two anchors-once tests deselected (their anchors are the mutant's own edit): 150 selected, runs/P-FIX4/m_<name>.txt
- vPos (plain force without `position:static`): 37 failed = 33 BEHAVIOURAL ("the sheet reads ''", 0 strips; positions 9, descendants 12, no-layer children 9,
  no-layer position force 3) + 4 anchor errors (test_the_layer_alone_*: "the mutation's anchor moved"). RED BY NAME.
- vForcePlain (plain force removed): 37 failed = the same 33 behavioural + 4 anchor. RED BY NAME.
- vForceId (id force of the guard element removed): 8 failed = 4 behavioural (test_without_the_layer_the_forced_guard_still_holds[classes-out-rank-the-force]
  + test_without_the_layer_the_guards_children_still_hold[deck|one|launch-classes-out-rank-the-child-force]) + 4 anchor. RED BY NAME (the no-layer witnesses).
- idChild (id child force removed): 3 failed, all behavioural: test_without_the_layer_the_guards_children_still_hold[deck|one|launch-classes-out-rank-the-child-force].
  RED BY NAME (the no-layer witness).
- g6b (plain force without `visibility:visible`): 4 failed, ALL anchor errors; 146 behavioural witnesses PASS => survives every behaviour witness. SHOWN EQUIVALENT:
  the guard element's own visibility never reaches the paper, because the guard forces its CHILDREN visible by their own rule (`body>.ls-print-guard *`); probe_text.py
  (T): a page rule `:root:not(.k0):not(.k1):not(.k2) body>.ls-print-guard{visibility:hidden!important}` (0,4,2), which BEATS the plain force's (0,2,2) and hides the element,
  still prints the marked sheet ("GUARD deck vis-hidden element only, 3 classes (0,4,2) -> HELD"; the same at (0,2,2)). A hidden parent with visible children paints the children.
  So the removed declaration is redundant on every shape that reaches the page; same conclusion as P-V2 (its probe p3). Not witnessed; named here.
- T untouched by the mutants (mutants are copies under mut/P-FIX4/*); T's own changes: 4 files (below).
## files changed in T (uncommitted; only the 4 below vs the index): .github/workflows/ci.yml, tests/guards/test_print_marking_ci_wiring.py,
## tests/lodestar/test_lodestar_print_guard_browser.py, tests/lodestar/test_lodestar_pyz.py. No src / CSS / JS line. Removed lines: comments / docstrings / the two floor constants only.
## gate on T: ruff check . clean; ruff format --check . 2505 files; wiring 11 passed; ci.yml readers 34 passed 9 xfailed; the four print modules 411 passed (copy).
## NOT RUN: P-V2's g6a / g8b / g5b (not in this brief's list); mypy / bandit (no src change); real non-Chromium browsers (simulated in Chromium 158).
