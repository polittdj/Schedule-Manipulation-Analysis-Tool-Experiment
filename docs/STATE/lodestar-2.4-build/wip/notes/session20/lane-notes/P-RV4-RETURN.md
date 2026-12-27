# P-RV4 RETURN (Opus 5.5 high; lane P loop 4 RE-VERIFIER; session 20, lead A186). Notes: notes/P-RV4.md. T = wt/PB, READ ONLY (nothing edited, committed or pushed).
STATUS: CONFIRMED. 0 PRODUCT, 1 TEETH (minor, not LAW 1), TEXT nits, NOTES. lead_ruling_needed: none.

## Measured
- GROUND: T's index == session19/wip/PB-build-on-f197e16.patch (loop 3). Loop 4 = the unstaged diff: 4 files, +177 / -27 (ci.yml, test_print_marking_ci_wiring.py,
  test_lodestar_print_guard_browser.py, test_lodestar_pyz.py). No src / CSS / JS line; no untracked file. Read whole.
- ANTI-WEAKENING: all 24 removed lines listed: comments / docstrings, the pytest line (superset 2 -> 4 modules), the floor 211 -> 411 (raised, both places).
  0 assert lines removed, 4 added; test names kept.
- FLOOR == REAL COUNT: --co in CI's shape 89 / 122 / 18 / 182 = 411. Full run, the job's command and order, on a copy: "411 passed in 477.96s (0:07:57)", exit 0,
  0 skip lines. The job's own post-pytest script on that output: exit 0; with "410 passed": "::error::... PASSED 410 tests, fewer than its 411", exit 1.
- WIRING red -> green: T's index ci.yml (loop 3) + the new wiring test: "3 failed, 8 passed" (..._runs_both_print_modules_and_only_them,
  ..._gives_lodestars_java_test_a_jdk_only_root_can_change, ..._fails_unless_enough_tests_passed); T: "11 passed".
  MY ci.yml mutants, red BY NAME: jdkIfFalse, pytestIfFalse (step `if: false`) -> test_nothing_on_the_print_job_or_its_steps_can_switch_it_off; floorLe (-le 411),
  floorLow (-lt 400) -> ..._fails_unless_enough_tests_passed; dupGuard -> ..._runs_both_...; jdkAfter, jdkNoSudo -> ..._jdk_only_root_can_change.
  nodeId SURVIVES the wiring test ("11 passed") — caught by the real job's floor (NOTE-1).
- W13 (TEETH-2) red -> green, file-level CSS mutants in copies, the 12 witnesses: P-FIX4's g9b 11 / 12 red, g1 12 / 12; MINE mediaScreen 11, baseVis 12,
  hideOut 8 ("the app is hidden on screen", every non-chromium + scripting-off row), forceOut 8 ("the guard shows on screen"), liftOut 3 (empty /
  compare-empty / launch CHROMIUM rows only — the chromium rows are really lifted), rootNoPointer 12 ("the app's first link is not what a pointer at its centre
  reaches"). 0 Timeout, 0 ERROR in all 8 logs: behaviour reds, sentences. Green on T (inside the 411).
- TWINS (the screen check itself mutated in copies): guard check off -> 8 twins red by name; root check off -> 4 twins red; LINK check off -> "24 passed" (TEETH-1).
- TEXT-1 / TEXT-B re-measured on T's copy (probe_text.py, probe_child.py): guard ELEMENT visibility:hidden at (0,2,2) and (0,4,2) HELD; CHILDREN at (0,2,2) BLANK,
  (0,2,1) HELD; lifted `:root`+5 `:not` (0,6,1) display / visibility / body>* BLANK, (0,5,1) HELD; hand specificities (0,5,2) / (0,6,2) agree. The comment is TRUE.
  TEXT-2 TRUE: MEMBERS = 60; of web/static/ only printguard.js is not LODESTAR's own (the fonts are read only by lodestar_tokens.css).
- GATE: T ruff check "All checks passed!", format "2505 files already formatted" (--no-cache). Copy: ci.yml readers + pyz "4 failed, 66 passed, 2 skipped,
  7 xfailed" — the 4 = pyz lockstep (archive lacks printguard.js) = REBUILD NEEDED. JDK step words == the other three jobs'. No job has timeout-minutes.
- PATCH: patches/PB-final-on-f197e16.patch — 18 files, +1663 / -58, 117,615 B, sha256 e13d9c23cc07ff68feb9eb508c8ee94355a8e9a3e84d19294740e78707c08925;
  cmp-equal to `git diff --binary HEAD` in T; f197e16 + `git apply --cached` == T's worktree (`git diff --quiet`). T's index sha256 unchanged.

## Findings (class first)
- TEETH-1 (minor; not LAW 1 — the screen): W13's third check (the app's first link is what a pointer at its centre reaches) has NO twin. Evidence: scrNoLink
  (`if not got["link"]:` -> `if False:` in a copy): "24 passed"; while rootNoPointer shows the check fires today (12 of 12 red with that sentence). The module's
  own rule: "Each load-bearing check has a test_mutation_* twin". Remedy (tests only, backlog / stage E): one twin, e.g. `.ls-root{pointer-events:none}`
  patched in -> the link sentence on deck / launch.
- TEXT-1 (nit): test_the_print_job_runs_both_print_modules_and_only_them still says "both" for four (name kept; harmless). Its docstring names the mutant
  `ciNoLodestar`; P-FIX4's notes call it dropBothLodestar.
- NOTE-1 (pre-existing class): the wiring test reads `tests/\S+\.py` out of a node id, and its narrowing list has no `::`: the guard module narrowed to
  `...browser.py::test_on_screen_...` passes it ("11 passed"). The real job's floor catches it (89+122+18+3 = 232 < 411). Same regex held POLARIS's two before loop 4.
- NOTE-2: docs/STATE/HANDOFF.md:28 in T: "job `print-marking` runs ONLY the two print modules ... needs 211" — false once loop 4 lands (P-FIX4's NOTE, confirmed). Stage F.
- NOTE-3: W13 does not assert the page's mode (the module's other witnesses carry `_lifted(page) is ...`); mode reach is shown by liftOut (chromium rows only)
  and hideOut (non-chromium / scripting-off only), and a dead NOT_CHROMIUM would turn the deck twins red (g9b: deck-chromium passes).
- NOTE-4: P-FIX4's A1 ("tests/ lands on sys.path when POLARIS's modules are collected first") is not needed — LODESTAR's two collect alone ("200 tests
  collected"; tests/conftest.py). Notes only, no shipped text.
- NOTE-5: the brief's patch recipe (`cp -r T`, `git add -A` there) would write T's own worktree index (the copy's .git file points at .git/worktrees/PB);
  a private GIT_INDEX_FILE was used instead (same result, T untouched).
- REBUILD NEEDED at carry-in (pyz + wheel + nine installers), unchanged from P-V2.

## UNVERIFIED
- GitHub's runner: the JDK step's need (world-writable JDKs) and the job's runtime there (8 min on this shared box for the four modules).
- Real non-Chromium browsers (simulated in Chromium 158, as the module does). The full suite (not run; only the four print modules, the ci.yml readers, pyz).
