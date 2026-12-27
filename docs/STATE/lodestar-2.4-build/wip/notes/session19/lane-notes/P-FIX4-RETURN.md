# P-FIX4-RETURN (Sonnet), 2026-12-17 ~21:25Z. Tree T=$B/wt/PB. Notes: notes/P-FIX4.md. Nothing committed/pushed.
STATUS: DONE. lead_ruling_needed: none (see FOR THE LEAD).
Files changed: .github/workflows/ci.yml (print-marking job), tests/guards/test_print_marking_ci_wiring.py, tests/lodestar/test_lodestar_print_guard_browser.py, tests/lodestar/test_lodestar_pyz.py (comment). No src change.
TEETH-CI: print-marking now runs 4 modules; floor 211 -> 397 in ci.yml and MIN_PASSED; measured: 4 modules, one run, 397 passed (530 s; before the 10 TEETH-2 tests 387). Wiring guard RED with old ci.yml
 (test_the_print_job_runs_both_print_modules_and_only_them, test_the_print_job_fails_unless_enough_tests_passed), GREEN after; all 5 ci.yml-reading test files green (33 passed, 9 xfailed). Added the JDK chmod step to the job (the twin needs Java; UNVERIFIED on a real runner).
TEETH-2: 10 new tests (screen_faults); red BY NAME as fault lists on g9b (5/6 plain witnesses) and g1 (6/6), not timeouts.
TEXT-1, TEXT-2, TEXT-B edited. Owed reruns: vPos, vForcePlain, g5b, vForceId, id child copy RED by name; g6b, g6a, g8b equivalent (reasons in notes).
FOR THE LEAD: (1) wiring guard's MODULES / MIN_PASSED are re-pinned (moved-by-name note in the file; old value kept in a comment). (2) docs/adr/0568 still says "211" (historic; ADR/handoff refresh is the lead's). (3) the test name "...runs_both_print_modules..." kept (a rename would break references).
