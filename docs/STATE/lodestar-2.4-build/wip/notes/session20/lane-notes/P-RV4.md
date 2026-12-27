# P-RV4 notes (Opus 5.5 high; lane P loop 4 RE-VERIFIER; session 20, lead A186). T = $B/wt/PB (read only). Started 22:13Z (date -u).
Scratch $B/scratch/P-RV4, copies $B/mut/P-RV4 (snap = T without .git, intake symlinked), runs $B/runs/P-RV4.
Import trap: PYTHONPATH=<copy>/src; printed module path = mut/P-RV4/snap/src/schedule_forensics/__init__.py.
## (0) ground
- T's INDEX == session19/wip/PB-build-on-f197e16.patch (diff --cached vs the committed patch, index lines dropped: SAME, 1,818 lines) = loop 3's tree.
- Loop 4 = the unstaged diff (git diff): 4 files, +177 / -27 — ci.yml, tests/guards/test_print_marking_ci_wiring.py,
  tests/lodestar/test_lodestar_print_guard_browser.py, tests/lodestar/test_lodestar_pyz.py. No untracked file. No src / CSS / JS line. Read whole.
## (1) anti-weakening (removed lines of the loop-4 diff, all 24 listed): comments / docstrings; the pytest line (replaced by a superset: 2 -> 4 modules);
  the floor 211 -> 411 (raised, ci.yml + MIN_PASSED); 0 assert lines removed, 4 added. Test names kept (..._runs_both_print_modules_... still says "both": TEXT nit).
## (2) the floor = the real count
- --co per module, CI shape (PYTHONPATH=src only, from the copy): 89 / 122 / 18 / 182 = 411. LODESTAR's two collected ALONE (no POLARIS module first): 200 —
  P-FIX4's A1 premise ("tests/ lands on sys.path when POLARIS's modules are collected first") is not needed: tests/conftest.py puts tests/ on the path (notes only, not shipped text).
- TEXT-2 checked: MEMBERS = 60; of web/static/ members only printguard.js is not LODESTAR's own (the fonts are read only by lodestar_tokens.css).
- THE FLOOR = THE REAL COUNT (runs/P-RV4/four.txt): the four modules in CI's shape and order on the copy: "411 passed in 477.96s (0:07:57)", exit 0, 0 lines
  matching SKIPPED/skipped. The job's own post-pytest script (extracted by the wiring test's _after_pytest) run under bash -e -o pipefail on that output: exit 0;
  the same output with "410 passed": "::error::... PASSED 410 tests, fewer than its 411", exit 1. Floor == measured total, exactly.
## (3) wiring witnesses, red -> green, and MY ci.yml mutants (mini trees: ci.yml + the wiring test + the 4 module paths; runs/P-RV4/wire_*.txt)
- old (T's INDEX ci.yml = loop 3): 3 failed, 8 passed — ..._runs_both_print_modules_and_only_them, ..._gives_lodestars_java_test_a_jdk_only_root_can_change,
  ..._fails_unless_enough_tests_passed. new (T): 11 passed.
- mine, red BY NAME: jdkIfFalse + pytestIfFalse (step-level `if: false`) -> test_nothing_on_the_print_job_or_its_steps_can_switch_it_off; floorLe (-le 411),
  floorLow (-lt 400) -> ..._fails_unless_enough_tests_passed; dupGuard (sheets module replaced by a 2nd guard module) -> ..._runs_both_...; jdkAfter (step moved
  after the pytest step) + jdkNoSudo (`chmod ... || true`) -> ..._jdk_only_root_can_change.
- SURVIVES the wiring test: nodeId (the guard module narrowed to one node id `...browser.py::test_on_screen_...`): `tests/\S+\.py` reads the module path out
  of the node id, and the narrowing list has no `::`. Caught by the REAL job's floor (89+122+18+3 = 232 < 411 -> exit 1, shown above on 410). Pre-existing
  class (the same regex held POLARIS's two before loop 4). NOTE.
## (4) W13 (TEETH-2) red -> green, file-level CSS mutants in copies (runs/P-RV4/w13_*.txt; the 12 witnesses, `-k test_on_screen_the_guard_is_not_there`)
- GREEN on T: inside the 411 run. P-FIX4's mutants re-run: g9b 11 of 12 red (deck-chromium passes: the lifted deck has none of the guard's selectors), g1 12 of 12.
- MINE: mediaScreen (guard block @media print -> screen) 11; baseVis (base display:none -> visibility:hidden, keeps a box) 12; hideOut (the plain hide rule
  out of @media print) 8 = every non-chromium + scripting-off row, "the app is hidden on screen"; forceOut (the plain force out of print) 8, "the guard shows";
  liftOut (the lifted nothing-to-print .ls-root hide out of print) 3 = empty/compare-empty/launch CHROMIUM only (proves the chromium rows are lifted);
  rootNoPointer (app shown, pointer-events:none) 12, "the app's first link is not what a pointer at its centre reaches". 0 Timeout, 0 ERROR in all 8 logs.
- the instrument's twins (tests module mutated in copies, runs/P-RV4/twin_*.txt): scrNoGuard (guard check -> if False) 8 twins red by name (guard-shown x8);
  scrNoRoot 4 twins red (media-all/app-hidden x4); scrNoLink (link check -> if False): "24 passed" — NO twin holds the third check. TEETH (minor, not LAW 1).
## (5) TEXT-1 / TEXT-B / TEXT-2 re-measured (runs/P-RV4/probe_text.txt; probes scratch/P-RV4/probe_text.py, probe_child.py; module path = snap/src)
- guard mode, non-Chromium: visibility:hidden on the guard ELEMENT alone at (0,2,2) tie and (0,4,2): HELD (deck, launch). On its CHILDREN at (0,2,2): BLANK
  ("the sheet reads ''"); (0,2,1): HELD; control rule: HELD. Lifted, nothing to print (empty, launch): `:root`+5 `:not(.x)` (0,6,1) body * display / visibility,
  and body>* display: BLANK; 4 `:not` (0,5,1) display / visibility: HELD. Hand specificities: lifted element (0,5,2), children's visibility (0,5,2),
  children's display/position (0,6,2). The new comment is TRUE as written. TEXT-2 true (above).
## (6) gate: T: ruff check --no-cache "All checks passed!", ruff format --check --no-cache "2505 files already formatted". On the copy: the 5 ci.yml readers +
  pyz: "4 failed, 66 passed, 2 skipped, 7 xfailed" — the 4 = test_lodestar_pyz lockstep (committed archive lacks printguard.js; 7 members differ) = REBUILD
  NEEDED at carry-in (P-V2 saw the same). The JDK step's words == the test / browser / floor jobs' (ci.yml 59/138/342). No timeout-minutes on any job.
## (7) T untouched: `git diff` byte-identical to my saved loop4.diff at the end; T's index sha256 unchanged across the patch step.
## (8) the patch: the brief's `cp -r T; git add -A there` would write T's OWN index (the copy's .git file points at .git/worktrees/PB) — used a private
  GIT_INDEX_FILE (copy of T's index) + `git add -A` + `git diff --cached --binary HEAD` instead. patches/PB-final-on-f197e16.patch: 18 files, +1663/-58,
  117,615 B, sha256 e13d9c23cc07ff68…; == `git diff --binary HEAD` in T (cmp); read-tree f197e16 + apply --cached == T's worktree (diff --quiet). No untracked file in T.
