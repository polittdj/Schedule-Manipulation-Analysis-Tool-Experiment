# HOT-RV1B — second re-verifier, loop 1, POLARIS print hotfix (lead A182, R-122). Started 2026-12-11 11:06Z
Read WHOLE: _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181, LEAD-RULINGS-A182 (R-101..R-123), lanes/HOT.md, HOT-FIX1B-RETURN,
HOT-FIX1B.md, HOT-RV1-RETURN, HOT-RV1.md. Import trap: T/src/schedule_forensics/__init__.py (proved 11:07Z).
## QC-3 (assumptions, each attacked by a run)
A1 the second fix's diff in T = ci.yml + the wiring guard only (vs RV1's 08:24 copy scratch/HOT-RV1/mut/_base) -> HOLDS (diff -rq: 2 files).
A2 RP1 still fails in T (printguard.js not edited in T) -> dialog batch.
A3 the fixer's mechanism (scroll offset at print, Margins None; at rest, Size 100 %, /analysis scrolled) -> dialog batch, own reader.
A4 the patch (scratch/HOT-FIX1B/RP1-printguard.patch) fixes RP1 + A3 in a COPY P (tar copy of T + patch; printguard == fx's, cmp) -> dialog.
A5 the three T-ci mutants red by name, re-created from their DESCRIPTION by me (not the fixer's runci.py).
A6 earlier src mutants: src + both print modules byte-identical to RV1's base -> verdicts carried; a subset re-run.
## log
- 11:08-11:13Z dialog batch B1 (scratch/HOT-RV1B/outB1*, drvM.py = the fixer's/RV1's driver, full Chromium headed under xvfb;
  servers 8941 = T, 8942 = P; T serves a printguard with 0 'beforeprint', P with 2). Two readers: rd.py (V1's) and myrd.py (mine,
  pdftotext -bbox, marking words in top / bottom 12 %) AGREE on every run:
  T: fs-z175-Letter-None nb 1..12 (window.print) · -key (Ctrl+P) nb 1..12 · fs-z150-A4-None nb 1..11 · rest-z100-scr1380-Letter-None
  nb 1..12 (A3: AT REST, Size 100 %, scrolled -> EVERY sheet loses its bottom line) · rest-z100-scr0 marked · fs-z100 (P1 at 100 %)
  marked · /help z100 None n 26 marked · fs-z175 Default n 13 marked.  => A2 HOLDS (RP1 still in T); A3 HOLDS (the trigger is the
  scroll, not full screen / Size) — the defect in T is BROADER than RP1 and than R-122's disclosed-limit words.
  P (T + patch): all eight of the same marked on every sheet (fs-z175 None both routes, fs-z150 A4, rest scrolled 1380, scr0, fs-z100,
  /help, Default); guard (noUAD, scrolled 1380) 1 sheet, bars in the flow at 57 / 190 pt; nojs /help 1 sheet. sy_after = the scroll
  (given back). => A4 HOLDS. Proxy: 16 refused connects to www.google.com from the FULL Chromium (R-98's known source), not POLARIS.
- 11:14Z (c) T-ci, MY OWN mutants (scratch/HOT-RV1B/mutci.py, minimal trees, re-created from the descriptions; mutci.txt):
  c0 `7 passed`. RED BY NAME: rvCollectOnly (`--co`), v-collect-only, rvAddopts (step env), v-addopts-job-env, v-addopts-export
  -> test_the_print_job_runs_the_tests_it_collects; rvGrepNever, v-grep-F (literal grep) -> test_the_skip_check_matches_pytests_own_skip_report;
  v-floor-low, v-floor-removed, v-head-not-tail -> test_the_print_job_fails_unless_enough_tests_passed.
  HUNT survivors: `-o addopts=--co` / `--override-ini=addopts=--co` on the pytest line pass the guard (7 passed) — but pytest
  then COLLECTS only (205 collected, rc 0) and the job's own floor check FAILS it ("PASSED 0 tests, fewer than its 202", rc 1,
  measured on real output). The job fails closed: equivalent at run time (the floor is the guarantee, and the floor is guarded). NOTE.
- (a) the second fix's diff (T vs RV1's 08:24 copy): ci.yml +9 lines (the PASSED floor 202 from pytest's last line) + the comment
  scoped to "a page printed from its top" (true: measured B1); the guard +3 tests, +MIN_PASSED, docstring; NO existing assert
  touched (diff is additions only + docstring). Nothing beyond R-122. printguard.js NOT in T (the fixer's STOP).
- (d) src + both print modules byte-identical to RV1's base (diff -rq / cmp) -> RV1's 36 verdicts carry; re-run subset on my own
  copy (scratch/HOT-RV1B/mut/summary.txt).
- 11:15-11:29Z (d) src mutants re-made on MY copy (mut/_base = tar of T; RV1's mk_css recipes, -k "not mutation", -x), each red BY
  THE SAME NAME as RV1's: mInk -> legibly[console]; vRbot -> W1[/help-Letter-0]; mFsF -> test_a_chart_in_full_screen_prints_every_sheet_marked[bg-off];
  mExitF -> test_a_chart_in_full_screen_leaves_it_before_the_print; vZidx -> test_a_maximised_chart_prints_under_the_marking;
  mZ -> test_the_screen_size_never_reaches_the_paper[1.75-Letter]; mG -> guard ..._keeps_the_bars_off_the_notice[paged-deck-landscape].
  The other 29 of RV1's list: carried (inputs byte-identical), NOT re-run.
- 11:29Z gate chain launched (gate.sh -> gate/summary.txt): 9 files one per run, ruff, format, mypy, bandit, yaml; then P's three
  new tests green on P and red on P2 (= P with T's printguard.js).
- 11:37Z (e) GATE on T (gate/summary.txt), one file per run: ci_wiring 7 passed · workflow_action_pins 8 · browser_resolver 5 ·
  parity_tolerance_ledger 7 · audit tst 3 passed 9 xfailed · precommit_blocklist 179 · cui 80 passed (217 s) · guard 122 passed
  (158 s) [80 + 122 = 202 = the floor, exactly] · installers 1 failed 74 passed = test_embedded_wheel_is_in_lockstep (base.css,
  chartframe.js drifted: the wheel / installers are the lead's close-out, R-116; NOT from fix 1B) · ruff All checks passed ·
  format 1487 already formatted · mypy no issues (190) · bandit rc 0 · yaml parses.
  P (the patch): its 3 new tests `3 passed` on P; on P2 (P with T's printguard.js) `3 failed`, each BY NAME
  (test_a_scrolled_page_prints_from_its_top, test_a_scrolled_page_with_a_chart_in_full_screen_prints_from_its_top,
  test_mutation_no_scroll_reset_on_print_stays_scrolled_by_name). Patched printguard.js: node --check ok; no signature-like literal
  (grep); the hook census on a tracked tree NOT run (P has no .git): UNVERIFIED until carry-in.
- NOTE: ci.yml lines 205-206 now 101 / 107 chars (the fixer's comment re-wrap; no YAML lint in the gate; cosmetic).
## VERDICT 11:38Z: REOPEN — RP1 is NOT fixed in T and the fixer did NOT stop at the cap: it measured the mechanism and a clean fix
inside the cap, in printguard.js (not its file) -> its STOP. Measured here: the defect in T is BROADER than RP1 (any scrolled print
at Margins None, at rest, Size 100 %: /analysis 12 of 12 sheets without the bottom line), so R-122's disclosed-limit words would be
FALSE. The patch, on a copy, marks every sheet in all 8 dialog cases (both routes, Letter / A4, fs and at rest, None / Default),
the guard and scripting-off unchanged. Lead ruling needed: carry RP1-printguard.patch into T (then one re-verify of the carried
tree), or disclose the broader limit in true words.
