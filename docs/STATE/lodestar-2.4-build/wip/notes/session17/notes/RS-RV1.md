# RS-RV1 — lane RS RE-VERIFIER, LOOP 1 (R-161), session 17, lead A183. Model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
T = $B/wt/RS (read-only). Started 14:06Z (date -u). Read: _COMMON-S17, _COMMON-S16, STAGE-RULES, A183 whole; A181 / A182
(R-90, R-101 and the restore / re-verify passages by grep — not every unrelated ruling line by line); lanes/RS.md; RS-B, RS-V1, RS-FIX1 notes + RETURNs.
## 1. The diff is TESTS ONLY, and no existing assert changed (14:06Z)
- Baseline = RS-V1's copy of T at 13:5xZ (scratch/RS-V1/mut/m, still on disk in this container; RS-V1's control ran 48 passed on
  it). `diff baseline T/tests/lodestar/test_lodestar_restored_shading.py` -> 0 lines removed, 67 added, all after the old line 451
  (scratch/RS-RV1/fix1.diff). `diff -rq T/src baseline/src` -> identical; T's lodestar_studio.py == RS-V1's lodestar_studio.orig.py
  (cmp). `git status`: only the lane's 2 files (studio M, test file ??). T's test file == RS-FIX1's copy (diff -q).
- Added: test_each_page_says_it_only_for_the_document_it_draws (1) + test_a_setting_made_after_a_restore_keeps_the_sentence
  (2 pages x 4 settings = 8). Total 57 (= 48 + 9; --collect-only: 57).
## 2. T green; style (14:06Z)
- Import proof: schedule_forensics.__file__ -> T/src/... . `PYTHONPATH=T/src:T/tests:T/tests/lodestar python -u -m pytest
  tests/lodestar/test_lodestar_restored_shading.py -q -p no:cacheprovider` -> "57 passed in 12.05s". ruff check: All checks
  passed. ruff format --check: 1 file already formatted. (mypy/bandit: not run — no src change; test files are not in mypy src/.)
## 3. Mutants — ONE copy of T's src+tests (scratch/RS-RV1/m), each edit applied, the lane file run, the copy restored and
##    checked equal to T after each. probe/mut.py reuses the LITERAL edit tables of RS-B's probe/mutants.py (12) and RS-V1's
##    probe/mutants.py (11) — both scripts survived on disk; NOT re-created from description. Log: scratch/RS-RV1/mut.log.
  CONTROL 57 passed.
  RS-B: M1 1 red (rule_reads_the_document_alone) · M1b 11 · M2a 21 · M2b 40 · M2c 40 · M3a 2 (never_leaves_the_page[t/c]) ·
        M3b 50 · M4 12 · M5 11 · M6 3 (let_go[t/c], rule) · M7 2 (compare_says_it…, reload[compare])  -> 12 of 12 RED BY NAME
  RS-V1: V1 2 · V2 41 · V3 40 · V4 40 · V5 6 · V8 20 · V9 1 (rule) · V10 40                     -> 8 of 8 RED BY NAME
  LOOP 1 targets:
   V6  (said on every page if either drawn slot restored) -> 1 failed: test_each_page_says_it_only_for_the_document_it_draws
   V7  (hidden when model.window set) -> 4 failed: …keeps_the_sentence[timeline-window], [timeline-window-empty],
       [compare-window], [compare-window-empty]   (RS-FIX1 saw only the two timeline ids — its own re-creation differed)
   V11 (hidden when onepager_today set) -> 2 failed: …[timeline-data-date], [compare-data-date]
  MY OWN (closing RS-FIX1's UNVERIFIED):
   V7c hidden when st.onepager_compare_window set -> 2 failed: [compare-window], [compare-window-empty]
   V7d hidden when either st window set -> 4 failed (the four window ids)
   V12 hidden when model.title carries the new title -> 2 failed: [timeline-title], [compare-title]
     (first V12 wording read a doc attribute the title action never sets: 57 passed = NOT a mutant; re-worded, red; mut-v12.log)
## 4. The file read whole (519 lines). Docstrings vs code: true, with one NOTE:
- N1 (NOTE, tests do not ship): test_a_setting_made_after_a_restore_keeps_the_sentence's docstring says "on the served page, and
  in the state the scripted route answers"; the test calls only _said_on_page (the served page + its boot lsState block) — no
  Accept: application/json request after the setting. Every M2b-type mutant is still caught (40 red) by the door tests.
- N2 (NOTE): the title case asserts no witness that the title was taken (window and data date do); V12 red shows it reaches the model.
## UNVERIFIED: nothing new run on the built archive / Windows / browser (test-only loop; RS-V1 measured the archive).
## DONE 14:15Z. PASS.
