# DD-FIX3 RETURN (session 20, lead A186; R-192) — tests only, no src change, nothing committed/pushed
T = wt/DD, file changed: tests/lodestar/test_lodestar_status_date.py (62 -> 73 tests). Patch vs the pre-fix module:
patches/DD-FIX3-tests.patch (295 added lines; the ONLY removed lines are the 4 docstring lines of the V4 Excel test).
Runs/logs: runs/DD-FIX3/ (OLD.txt, NEW.txt, NEW-T.txt, WHOLE-T.txt, p/mut.py, p/chain_*.sh, p/k.py); mutants mut/DD-FIX3/<name>/.
Every run printed its IMPORT path (the mutant's / T's own src). Private TMPDIR tmp/DD-FIX3. LODESTAR.pyz not rebuilt.

STEP 1 — mutants SURVIVE the pre-fix module (62 tests, whole, each in its own copy): X1 62 passed (189 s), X2 62 passed
(203 s), X4a 62 passed (198 s), X4b 62 passed (186 s), Z2a 62 passed (189 s), X14 62 passed (189 s), X15 62 passed (185 s).
STEP 2/3 — new witnesses, RED BY NAME on the mutants (new tests only, -k), GREEN on T (12 selected incl. 1 old, 12 passed
42 s; whole module on T: `73 passed in 235.72s`):
 T-1 test_the_compare_workbook_states_the_slide_count_of_the_deck_at_compares_date   RED X1 (1 failed)
     test_the_timeline_workbook_states_the_slide_count_of_the_deck_at_the_timelines_date + test_each_pages_workbook_follows_
     its_own_date_when_both_pages_hold_a_list                                          RED X2 (2 failed)
     (Compare: Hard_File_updated -> Hard_File_updated2 at clock 2026-12-12: 3 slides at 2026-09-10, 2 typed 2026-12-12, Notes
     "needs N slides" == the pptx's count; Timeline Hard_File: 1 slide / Notes "none" at 2026-07-07, 2 / "needs 2" typed
     2026-12-12. REAL doors: lane+include `std:Active` give DD-V2's counts — no session injection.)
 T-2 test_a_status_date_stamp_that_is_not_five_pm_draws_its_own_calendar_day[TP2_Bridge-07:00 | 00:00:00 | 23:59:59] and
     test_a_stamp_that_is_not_five_pm_draws_its_own_day_as_the_compare_current_too
        X4a: [00:00:00] + compare-current RED (2 failed)   X4b: [TP2_Bridge-07:00] + [00:00:00] + compare-current RED (3 failed)
        extra mutant X4c (+1 second: round-up) RED on [23:59:59] only (1 failed) — shows the 23:59:59 case has teeth.
 T-4 test_the_answer_of_a_compare_action_carries_compares_date_not_the_timelines    RED Z2a (1 failed), X14 too
     test_the_answer_of_a_timeline_action_carries_the_timelines_date_not_compares (green on Z2a: Z2a only affects non-Timeline pages;
     it is the symmetric pin). Timeline = TP1 (2026-03-31), Compare = LTF -> LTF2; swap / swap back / title / window / today /
     clear / undo / redo answers: (page, dataDate, chosen, dataDateStatus, layout.today_iso).
 T-3 test_the_status_key_and_the_clear_label_follow_each_pages_own_schedule_a (Timeline schedule, Compare Excel pair) and _b
     (Timeline Excel, Compare CURRENT schedule)                                      RED X14 (_a, _b, + the T-4 test) and X15 (_a, _b)
TEXT-1 — the V4 Excel test's docstring corrected (see lead note); its assertions and name untouched.
GATE: ruff check + ruff format --check on the file clean; whole module 73 passed on T.
