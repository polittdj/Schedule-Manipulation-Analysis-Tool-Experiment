# P1-fix notes (started 06:36Z 2026-12-05)
Worktree $B/wt/P1 (builder's uncommitted work). Scratch $B/scratch/P1-fix.
Defects: P1V-1 (crossing: compare toolbar from pair), P1V-2 (empty window: said= on both paths), P1V-3 (mixed pair keeps Excel bytes).
Plan: tests only, in tests/lodestar/test_lodestar_schedule_words.py (owned). Each red under verifier's mutant V10 / V2+V3 / V1 (copies at $B/scratch/P1-verify/m/<name>, or re-made in my scratch).
## Progress
- REPRODUCED all three (time not read) with verifier's survivors.py ($B/scratch/P1-verify/probes/survivors.py), run on WT and on MY mutant copies
  ($B/scratch/P1-fix/m/<name>, made by $B/scratch/P1-fix/probes/mutate.py from the worktree). WT: A 'compared rows'/'Export the rows';
  B tl 'Excel export:', cmp 'compared tasks ... Excel export'; C 'compared rows'/'Export the rows'. V10: A 'compared tasks'/'Export the tables'.
  V3: B tl 'Excel list:'. V2: B cmp 'compared rows of ▦ DATA and the Excel list'. V1: C 'compared tasks'/'Export the tables'.
- TESTS ADDED (time not read) in tests/lodestar/test_lodestar_schedule_words.py only (no src change):
  * STUDIO_SENTENCES gains "window-empty" (window 2030-01-01..02 via new _WINDOWS, schedule and Excel sessions) [P1V-2]
  * ::test_each_pages_toolbar_speaks_of_its_own_document[schedule|excel] (+ _TOOLBAR table) [P1V-1]
  * ::test_a_mixed_pair_keeps_the_excel_words_of_the_studios_own_sentences[panel-and-left-off|window-notice|window-empty] (+ MIXED_SENTENCES) [P1V-3]
  First draft's mixed unsaid "the Excel export" was too broad (page help says "a sheet of the Excel export"): narrowed to
  "the compared tasks of ▦ DATA and the Excel export".
  GREEN on WT: `-k "studios_own_sentences or toolbar_speaks or mixed_pair_keeps"` -> "11 passed, 92 deselected in 4.17s"
  RED (test file copied into my mutant copies, same -k):
   V10 -> FAILED ::test_each_pages_toolbar_speaks_of_its_own_document[schedule] and [excel]; "2 failed, 9 passed"
   V2  -> FAILED ::test_the_studios_own_sentences_speak_of_a_schedules_tasks[window-empty]; "1 failed, 10 passed"
   V3  -> FAILED ::...[window-empty]; "1 failed, 10 passed"
   V1  -> FAILED ::test_a_mixed_pair_keeps_the_excel_words_of_the_studios_own_sentences[panel-and-left-off]; "1 failed, 10 passed"
- NEXT: gate.
- GATE (date -u 06:40:53Z after it): hygiene "12 passed in 1.78s"; schedule_words "103 passed in 26.31s"; schedule_tables+record_2_2
  "37 passed in 12.63s" (tripwire green); must-hold 7 files "161 passed in 24.17s"; browser_resolver "5 passed in 0.23s";
  ruff "All checks passed!"; format "1693 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0.
  Browser files NOT re-run by me (no src / archive member changed by the fix; tests only) — UNVERIFIED by P1-fix.
  No rebuild needed for the fix (no archive member touched); the builder's src still needs the lead's rebuild.
- DONE.
