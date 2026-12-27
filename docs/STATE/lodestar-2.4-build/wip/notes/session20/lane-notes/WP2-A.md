# WP2-A notes (lead A186 / session 20 / stage E, WP-2) — tests-only witnesses, tests/web + tests/reports
Tree T = wt/WP2 @ 781091f (+ the working-tree edits of this agent and WP2-B). Mutants only in COPY mut/WP2-A/M (applier: notes/WP2-A-mutants.py,
runner mut/WP2-A/run.sh); logs in runs/WP2-A/*.log (every log's first line prints the module path: the copy for M runs, wt/WP2 for T runs).
Rows owned: E-13-T1, E-15-T1, E-01-F1, E-01-F2, E-10-F1, E-10-F2, E-10-F3, E-11-F4, E-12-F1, JOIN-1 (files under tests/web, tests/reports).
Not mine (tests/lodestar -> WP2-B): E-12-F2, E-12-F3, E-07-T2, E-08-K1, P-1, P-6; the lodestar half of E-13-T1/E-15-T1 (test_lodestar_deck_page.py).
Only additions: `git diff -- tests/web tests/reports | grep '^-'` is empty (anti-weakening); ruff check + ruff format --check clean on the 7 files.
## QC-3 — assumptions of the plan, and what fell
- "each row's mutant is a SURVIVOR today" — tested per row on the pristine copy. FELL for E-10-F3 (m15: 2 existing tests red, hash pins
  test_a_fitting_deck_exports_the_old_bytes[pptx|pdf]; re-run alone: recheck_m15_fitting.log) — the row is incidentally CLOSED for pptx/pdf;
  an explicit words witness is added anyway (the hash pin is opaque and does not cover the page / layout). FELL (partly) for JOIN-1:
  a dark-grey ink mutant is red today via test_mutation_white_ink_goes_red_by_name (the mInk twin can no longer produce its own red state),
  a light-grey GROUND mutant (kept literal, later declaration) survives 89 tests. The literal-changing mutants are red at the twins' anchors
  ("the rule is not where the twin expects it") — they are not survivors.
- "E-10-F1 is a missing witness" — FELL: the witness the row implies (an exact-tie off-grid part) is red on T itself: PRODUCT (see below).
- "the Compare / PPTX twins of E-13-T1 are covered" — UNVERIFIED by the verifier; here each of the 4 (timeline/compare x pdf/pptx) has its own mutant and is red by name.
- hand arithmetic of every witness is in its docstring (E-10-F2: 378000/723600 s, 8 d -> 0.5 and 464400/723600, 8 d -> 0.625; E-12-F1: 6/10 whole list, 2/7 window, counted from TWIN_ROWS).
## Browser timeouts seen: surv_join_ink.log test_mutation_white_ink_goes_red_by_name = Page.goto 30 s Timeout under load (load avg ~7), noise on that run; the same test is red by anchor in the literal-mutant runs and by the twin's own state in surv2_m_join_ink2.
