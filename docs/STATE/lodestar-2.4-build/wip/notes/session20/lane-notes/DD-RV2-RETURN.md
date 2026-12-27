# DD-RV2 RETURN — re-verify of DD-FIX3 on T (session 20, lead A186). 02:35Z-02:52Z (`date -u`)
T = /tmp/claude-0/s/633146967856/scratchpad/build/wt/DD. Nothing tracked edited, nothing committed or pushed, LODESTAR.pyz not
rebuilt. T before == after (private-index tree ba9df9ed16eaef197f8acaa7b2613a1ab7fb24fe; `git status --short` 18 lines).
Every pytest printed its IMPORT path (T's or the mutant copy's own src). Private TMPDIR tmp/DD-RV2. One pytest at a time.
Notes: notes/DD-RV2.md. Logs: runs/DD-RV2/ (WHOLE-T.txt, mut/<name>.txt, mut/CHAIN.txt, T-vs-final.diff, p/mut.py, p/chain.sh).

STATUS: 0 PRODUCT, 0 TEETH, 0 TEXT. DD-FIX3 HOLDS.

## 1. The diff is tests only
Base = f197e16 + patches/DD-final-on-f197e16.patch (private index) = tree a8d19f9500fe… (the tree DD-V2 recorded).
T = ba9df9ed… `git diff --stat`: `tests/lodestar/test_lodestar_status_date.py | 298 +++-  1 file changed, 294 insertions(+),
4 deletions(-)`. Read whole. No src file and no other test file changed.

## 2. Anti-weakening
The 4 removed lines are the docstring of test_the_compare_excel_export_names_the_current_status_date_only_in_its_record. The old
text is kept as a comment marked "RE-PINNED BY NAME (DD-FIX3, R-192, DD-V2's TEXT-1)", and the test's assertions are unchanged.
That is the one ordered re-pin. No assert was deleted or changed.

## 3. Witnesses: green on T
`73 passed in 239.62s` (62 old + 11 new).

## 4. Red BY NAME, each mutant in a fresh copy (11 new tests selected with -k; every red is an AssertionError/KeyError of behaviour)
DD-V2's survivors, copied VERBATIM from runs/DD-V2/p/mut.py (an exec-compare of the MUT entries printed VERBATIM x7):
- X1  1 failed: test_the_compare_workbook_states_the_slide_count_of_the_deck_at_compares_date
- X2  2 failed: test_the_timeline_workbook_states_the_slide_count_of_the_deck_at_the_timelines_date, test_each_pages_workbook_follows_its_own_date_when_both_pages_hold_a_list
- X4a 2 failed: …not_five_pm_draws_its_own_calendar_day[00:00:00], …not_five_pm_draws_its_own_day_as_the_compare_current_too (`'2025-02-06' == '2025-02-07'`)
- X4b 3 failed: [TP2_Bridge-07:00], [00:00:00], …compare_current_too
- X14 3 failed: test_the_answer_of_a_compare_action_carries_compares_date_not_the_timelines, …clear_label_follow_each_pages_own_schedule_a, _b
- X15 2 failed: …clear_label_follow_each_pages_own_schedule_a, _b
- Z2a 1 failed: test_the_answer_of_a_compare_action_carries_compares_date_not_the_timelines
DD-V2's list of surviving mutants is now EMPTY: all seven go red. No equivalence needed to be argued.

My own mutants, at least two per finding:
- T-1 M1a (Compare xlsx route given the clock: `compare_workbook(st, made, made, NAME)`) 2 failed: compare_workbook test plus
  each_pages (`'compare': (3, 2)` against `(3, 3)`). M1b (onepager_workbook builds its deck at `prepared or today`, a change in
  the actions layer, not in the server) 2 failed: timeline_workbook (`assert 2 is None`) plus each_pages.
- T-2 M2a (a stamp before 12:00 is read as the day before) 3 failed: [TP2_Bridge-07:00], [00:00:00], compare_current_too.
  M2b (the READER in schedule_read reads 00:00:00 as the end of the previous day) 2 failed: [00:00:00], compare_current_too.
  M2c (rounds up by 6:59:59) 1 failed: [23:59:59]. This shows independently that the 23:59:59 case has teeth.
- T-3 M3a (`_status_key` takes Compare's document) 6 failed, among them clear_label_a and _b, and the timeline-answer test.
  M3b (the clear label takes Compare's document) 2 failed: clear_label_a, _b.
- T-4 M4a (for an action answer, the Timeline is given Compare's date) 1 failed: test_the_answer_of_a_timeline_action_carries_the_timelines_date_not_compares.
  M4b (dataDate is still right, but the drawn line, `layout.today_iso`, takes the Timeline's date for an action answer) 1 failed:
  the compare-answer test, which went red on the 5th element of the tuple (`'2026-03-31'` against `'2025-02-07'`). This proves the witness reads the drawn line and not only dataDate.

## 5. The oracles do not come from the code under test
- T-1: each workbook is checked against the slide count of the PowerPoint that the same session exports (zipfile, slideN.xml).
  The workbook's own count is read from its Notes sentence. The dates were checked by my own ElementTree read: Hard_File
  2026-07-07T17:00:00 and Hard_File_updated2 2026-09-10T17:00:00, the literals the tests use.
- T-2: the test asserts its stamp text is in the bytes and checks `_oracle` (ElementTree), with `day == stamp[:10]`. My own ET
  read gives TP2 2026-04-06T07:00:00, and LTF carries exactly one 2025-02-07T17:00:00 stamp (the one that is rewritten).
- T-4: the test checks `_oracle(TP1) == "2026-03-31"`, and my ET read agrees. LTF and LTF2 are the module's existing
  ElementTree-checked literals.
- T-3: the expected values are words written by hand and the files' status-date literals.

## 6. Statics
On the changed file: `ruff check` reports "All checks passed!" and `ruff format --check` reports "1 file already formatted" (ruff 0.16.9).

## 7. The patch
patches/DD-final2-on-f197e16.patch (131,891 bytes, sha256 9b65b3484dee6592bf163919565fd0af401c091704756a3b2a367c25cd780b3f).
It was made with a private GIT_INDEX_FILE (read-tree HEAD; add -A; diff --cached --binary HEAD).
- Proof 1: read-tree f197e16, then `git apply --cached --binary` the patch, then write-tree gives ba9df9ed16eaef197f8acaa7b2613a1ab7fb24fe, which is T's tree.
- Proof 2: the patch was applied to a `git archive f197e16` export. All 18 changed files, and every file `git ls-files` lists in T, are byte-identical (cmp).

## NOTES
- N-1: the X4c of DD-FIX3 was not re-run. My M2c is the same kind of mutant and goes red on [23:59:59].
- N-2: for the mutants I ran only the 11 new tests. A red there is enough to kill a mutant at module level. The old 62 tests
  were not re-run on the copies.

## UNVERIFIED
- The full suite and CI. Only test_lodestar_status_date.py was run (whole on T; the -k subset on the mutants).
