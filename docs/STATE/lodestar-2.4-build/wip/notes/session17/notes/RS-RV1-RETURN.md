# RS-RV1 RETURN — lane RS re-verifier, loop 1 (R-161). Opus 5.5 (Fable spent). Status: PASS. Notes: notes/RS-RV1.md. 14:15Z.
TESTS ONLY: RS-V1's copy of T (scratch/RS-V1/mut/m, on disk) is the baseline. The test file shows 0 lines removed and 67 added
(after old line 451). src is identical to RS-V1's (cmp). git status shows the lane's 2 files only. No existing assert changed.
T: the lane file has 57 passed (48 + 9). ruff check and format are clean.
MUTANTS: one copy of T, restored and checked after each. The literal edit tables come from RS-B's and RS-V1's own scripts, which
survived; they were not re-created. Control: 57 passed.
- RS-B: 12 of 12 RED BY NAME.
- RS-V1 V1-V5, V8-V10: 8 of 8 RED BY NAME.
- V6 -> test_each_page_says_it_only_for_the_document_it_draws.
- V7 -> keeps_the_sentence[timeline-window], [timeline-window-empty], [compare-window], [compare-window-empty].
- V11 -> [timeline-data-date], [compare-data-date].
- RS-FIX1's UNVERIFIED is closed. My V7c (hidden once the COMPARE window is set) goes red on [compare-window] and
  [compare-window-empty]. My V12 (hidden after a title change) goes red on [timeline-title] and [compare-title].
FILE READ WHOLE. NOTES (tests only, nothing ships):
- N1: the settings test's docstring claims "the state the scripted route answers", but the test reads only the served page and
  its boot state.
- N2: the title case has no witness that the title was taken. V12 shows it reaches the model.
UNVERIFIED: no archive, browser or Windows run. This loop changed tests only; RS-V1 measured the archive.
