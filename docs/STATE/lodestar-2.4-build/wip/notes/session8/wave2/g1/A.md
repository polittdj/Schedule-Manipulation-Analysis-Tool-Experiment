# Notes A (builder, sub-stage A of rest-of-C) — started 2026-12-05 05:40Z
- worktree wt/A at e5ebd71a (verified `git rev-parse HEAD`); import proof: PYTHONPATH=$PWD/src -> wt/A/src/schedule_forensics/__init__.py
## QC-3 (probe scratch/A/qc3.py on UNCHANGED tree, `PYTHONPATH=$PWD/src:$PWD/tests/lodestar:$PWD/tests python scratch/A/qc3.py`) — all premises SURVIVED:
- P1 A1 reproduces: Timeline mapped, re-drop -> mapping ('','') items 0; Compare CURRENT mapped re-dropped (PRIOR empty) -> unmapped too.
- P2 "12345678901" -> warn NOT_A_UID.  P3 per_day 480/600, change=on -> "Change from PRIOR shown" pass.
- P5 target 999 -> toast 'Driving-slack target set: Unique ID 999.' pass (no why).  P6 toast "4 tasks drawn, 2 flagged tasks left out".
- P7 add -> "Schedule fields changed".  P8 clear on a schedule -> "List cleared" / "Both lists cleared".
- session_payload: settings cell str(target) (:874), reader _INT `0|[1-9][0-9]{0,17}` (:457) -> 18 digits read. pdf restore exists (onepager_actions.restore_export kind pdf).
- clear's toast today is NONE (Outcome toast ""); the banner msg is written by shared onepager_actions.clear_list/clear_compare ("List cleared." / "Both lists cleared.") — NOT mine: I rewrite the msg's first sentence in lodestar_actions for schedules only.
## Pins found that the brief did NOT list (my owned file; move by name):
- test_lodestar_schedule_actions::test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind: "12345678901" in refused list (A3 makes it a target) -> 19 digits; toast for target 6 (PRIOR refuses unknown) gains the PRIOR sentence (A5).
- ::test_after_a_restore_a_mapping_or_target_change_asks_for_the_file_again :1033 lane-only change label -> "CURRENT: swimlane field chosen" (A10).
## Interpretations (say in return)
- A10: a lane/include CLEARED (empty) or extras only REORDERED -> generic "fields changed" label (no "chosen" for a clear).
- V3: Compare with NO schedule in either slot keeps "Both lists cleared" (Excel world unmoved, incl. one list + empty); both schedules "Both schedules cleared"; else "Both slots cleared". Toast stays empty as today; banner msg first sentence rewritten.
## Done
- (06:1xZ) lodestar_actions.py: A1 (_schedule_loaded + _fields_of + _started(whose)), A3 (_UNIQUE_ID {1,18}), A4 (_two_day_lengths + _DAY_LENGTHS in _slack),
  A5 (_target toast reasons, warn when both), A9 ("selected"), A10 (_kind), V3 (_clear). ruff/format/mypy on file clean.
- GREEN: new tests `-k "<11 names>"` -> "24 passed, 19 deselected"; whole file after pin moves -> "43 passed in 25.96s".
- Pins moved in test_lodestar_schedule_actions.py (seen red under new code first: "6 failed, 37 passed"):
  :441 toast "6 tasks drawn"->"6 tasks selected" (A9); :603 target-6 toast + " Unique ID 6 is not a task of the PRIOR schedule." (A5);
  :618 "12345678901"->"1234567890123456789" (A3); :796 "4 tasks drawn"->"4 tasks selected" (A9);
  test_a_second_schedule... 2nd half: clear + re-drop March + map PRIOR (AREA) then FIRST drop of May on CURRENT (A1, SKC3-17);
  :932/:937 "Both lists cleared"/"List cleared" -> "Both schedules cleared"/"Schedule cleared" (V3); :1034 "CURRENT schedule fields changed" -> "CURRENT: swimlane field chosen" (A10).
## Red/green pairs
- RED (06:0xZ) on unchanged src, new tests appended to tests/lodestar/test_lodestar_schedule_actions.py:
  `PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_schedule_actions.py -q -p no:cacheprovider -k "<the 11 names>"`
  -> "24 failed, 19 deselected" (log scratch/A/red1.log); each failed for its claim (A1 toasts unmapped; 18-digit refused; change=on passed;
  toast status pass w/o why; "tasks drawn"; "fields changed"; "List cleared"). After rewriting the clear test (banner read via perform:
  the page sentence is one-shot, consumed by /api's state): `-k clearing_a_schedule` -> "4 failed, 1 passed" (both-lists = HOLD green).
  several_parts test is red only by its last body (lane chosen again -> kind label); the rest of it is a HOLD.
- C-core pins (seen red under new code "2 failed, 48 passed"): :673 ["Schedule fields changed"]*4 -> ["A field added"]*3+["A field removed"];
  :1160 (brief's :1143) third label -> "CURRENT: a field added". After: "50 passed in 7.17s".
- bounds attack: `pytest tests/lodestar/test_lodestar_bounds.py` -> "12 passed in 1.64s", NO pin moved; A1 DOES engage there (probe: after file0 mapped
  WBS/Active and files 1-4 re-dropped, mapping kept, 19 items, alive 4) — the memory walk counts schedules, not items.
- mutants (scratch/A/mut copy): M1 holder=other (replacing load drops the target) -> red [beside-nothing],[beside-an-excel-list] "2 failed, 3 passed";
  M2 label + chosen_labels -> red all four [lane|include|add|remove] "4 failed"; M3 refusal only with show+change -> red "1 failed" (count_a_day_differently).
- Edited test files vs ORIGINAL src (e5ebd71a lodestar_actions in scratch copy): "30 failed, 63 passed" — every new test red except
  clearing[both-lists] (HOLD); every moved pin red; the re-pinned 2nd half of test_a_second_schedule... is green there (a first drop: today's D5 rule, a HOLD).
- GATE (06:0x): group4 schedule/task0/payload/deck_fallback/record_2_2 -> "179 passed in 14.97s"; tripwire alone tests/reports/test_record_2_2.py -> "22 passed in 2.70s";
  server+studio_api -> "200 passed in 37.83s"; onepager_page+links_page+compare_page -> "69 passed in 16.44s"; ruff check . "All checks passed!";
  ruff format --check . "1691 files already formatted"; mypy src/ "Success: no issues found in 195 source files"; bandit exit 0.
- **CENSUS RED -> STOPPED (brief: census not mine, red = STOP).** `pytest tests/lodestar/test_lodestar_schedule_words.py -x -v` ->
  "1 failed, 2 passed in 19.00s": test_no_surface_of_a_schedule_session_cites_a_sheet, at _let_go_session :829 `assert doc ... source == "plan1.xml"` (doc None).
  CAUSE (a scenario premise, not a wording): A1 makes plan2..5 re-drops KEEP MAP, so each following `mapping` MAP is a no-op: 6 steps not 10, and
  `for _ in range(8)` undo walks past the first load. PROOF in scratch copy (scratch/A/mut, my src): range(8)->range(4) -> "92 passed in 24.01s".
  The full (non -x) run did not finish in 12+ min (killed) — UNVERIFIED why; likely the failing session census recomputed per test.
- NOT DONE because of the STOP: rebuild LODESTAR.pyz, test_lodestar_pyz, test_lodestar_py310, the 3.10 probe (written: scratch/A/probe310.py, not run).
## In progress
- STOPPED at census red; awaiting lead (census owner edits range(8)->range(4) or equivalent)
## UNVERIFIED
