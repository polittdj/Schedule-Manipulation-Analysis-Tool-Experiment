# D2a builder notes (A176 G1) — running
- tree: $B/wt/D2a detached at cc165f5 (verified rev-parse)
- rulings: LEAD-RULINGS-A176.md L-1 REVERSED (no summary ever shaded; shade_part gains `schedule` param; complete tasks carry done_part 1.0 in record)
## Done
## In progress
- reading docs
- import proven 03:17Z: PYTHONPATH=$wt/src:$wt/tests -> .../wt/D2a/src/schedule_forensics/__init__.py
## QC-3 (on HEAD cc165f5, before any edit) 03:40Z
- P1 witnesses re-run: probe $B/scratch/D2a/probes/wit.py (rewritten) -> $B/scratch/D2a/wit.out: LTF 4593 0.002597, 6997 0.737582, 4136 0.275048;
  Leveled 4593 0.002599, 6997 0.712773, 4136 0.276462; 24h 267 0.0, 302 1.0, 385 1.0, 389 0.75; LTF2 6997 0.091498, 4593 0.002286, 4136 0.164845.
  census each SSI file: non-summary with Stop 108, summaries in progress 162 items 161, complete summaries 117 items 117, left_out {'project':1};
  complete non-summary non-ms items 609 (both SSI files) -> under L-1 these carry done part 1.0. HELD.
- P2 no Excel path sets shape: grep `shape=` in src -> only lodestar_schedule.document and session_payload.schedule_from_record. HELD.
  Compare has no CURRENT shape on CompareRow: use `bool(doc.current_derived)` (CompareDoc.current_derived = current.derived, "" Excel /
  "schedule") as CURRENT's `schedule` flag — equal to bool(cur.shape) for every current item. DEVIATION from the literal "CURRENT's shape" (no new field).
- P5 HEAD date_runs + window: `107 passed, 1 skipped` (=92+1 skip, 15). HELD.
- P6 A175's sched_zero.py SOURCE IS GONE: its constants (f6ea4889…) cannot be reproduced. Re-made probe $B/scratch/D2a/probes/sched_zero.py
  (own fixture: 4 tasks at 0 %/no percent, 2 lanes, links) on pristine archive $B/scratch/D2a/pristine (git archive HEAD), twice identical:
  Z1 timeline zero% layout 37b1018de4cc18e7 pptx 41922ce8f65c9633 pdf 816c7a264841f828
  Z2 compare no-target layout 46e139dce66f7658 pptx 4c30593e0d8f56e8 pdf dcb98e1ad6ead404
  Z3 compare target-4 show-off layout 46e139dce66f7658 pptx 9f8edb0bfd8908e2 pdf 4c3bc68ce820be15
- RISK noted: L-1 gives every complete task row a 12th cell -> TP1 pin `[10, 11]` may move; 2.4.0's test build refuses those rows.
## Built (src, ~04:00Z) — ruff/format/mypy clean on src
- onepager.py: OnePagerItem.done_part (last); ADDED_2_5_ITEMS/ADDED_2_5; Placed progress/progress_x/slack/done_part (last);
  PROGRESS_LEGEND, shade_part(milestone, percent, done_part, schedule) [L-1 4th param], shade_shows, progress_x, extras_text;
  build_layout(extra_fields=()) — part_of(it)=shade_part(..., bool(it.shape)); legend entry in scene from shade_shows over `shown`;
  extras appended to whole label in pack; draw computes progress_x on uncut bar a,b and drawn (p.x0,p.x1).
- onepager_compare.py: CompareRow.current_percent/current_done_part (from_current + matched row by keyword); PlacedCompare 4 fields;
  current_part(r, schedule), current_shade(r, window, schedule) [schedule = bool(doc.current_derived)], slack_run, slack_legend
  (target_name non-empty clause, RA-04); scene legend progress + slack; pack extras + run; draw shading, slack, day note.
- schedule_slack.format_value_days. web/onepager.py both build_layout calls pass extra_fields. lodestar_schedule._done_part (L-1: 100% -> 1.0).
- session_payload: VALUES_WIDTH 12, "Done part" header, _values_row 12th cell only when set; _values_of refusals (range, percent no export
  writes, part not number, part no export writes, part but no percent above 0 up to 100, 100% part != 1.0 -> no export writes, milestone),
  "wider than twelve cells"; schedule_from_record passes done_part.
- onepager_actions._from_shapes: Timeline + Compare(current marked) sentences name the finished part.
## Next: write tests/reports/test_onepager_progress_layout.py, test_session_payload_done_part.py, fallback test; pins.
## Tests: tests/reports/test_onepager_progress_layout.py (NEW, 66 cases)
- green on new src: `cd wt && PYTHONPATH=$PWD/src:$PWD/tests python -u -m pytest tests/reports/test_onepager_progress_layout.py -q -p no:cacheprovider` -> `66 passed in 7.29s`
- RED on pristine src (PYTHONPATH=$B/scratch/D2a/pristine/src:$PWD/tests): `65 failed, 1 passed in 8.78s` — the 1 passed is the pin
  test_a_change_of_slack_alone_changes_no_status (passes on HEAD by design).
- extras long label: wraps to 5 lines (single-item probe), asserted >1 line, chars not cut.
## Pins moved (04:30Z) — each RED on new src before its edit (pins1.txt: 6 failed, 119 passed), green after (pins2 rerun)
- test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were: NEW_ITEM + "done_part": None
- test_deck_fallback_schedule.py SAID_TIMELINE / SAID_COMPARE / SAID_MIXED (+ _FINISHED); SAID_MIXED_THE_OTHER_WAY UNEDITED ([prior] green)
- test_session_payload_schedule.py::test_a_row_is_padded_to_its_width_and_a_longer_one_refused: "eleven"->"twelve", docstring "twelve"->"thirteen",
  `values[0].append("")` -> extend to VALUES_WIDTH+1 (under L-1, row 0 = Design 100 % ALREADY carries "1.0": append made 13).
- ::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank: docstring "padded to eleven"->"twelve"; PIN MOVED (L-1, not in brief):
  `[10, 11]` -> `[10, 11, 12]` + the 12-cell rows are exactly TP1's complete non-summary non-milestone drawn tasks {12,13,15,16}
  (uid 11 is a complete MILESTONE: no part) and each 12th cell == "1.0". Red before edit: `assert [10, 11, 12] == [10, 11]`.
- pristine src on the edited pins: 6 failed, 119 passed (the moved pins are red on HEAD src, as expected for new words/width).
## 03:34Z (clock) — L-15 FOUND in LEAD-RULINGS-A176.md (mtime 03:20, added after builders started): done part ROUNDED TO WHOLE DRAWN DAYS.
- (earlier clock stamps in these notes were estimates and run ahead of the real clock; from here `date -u` is used.)
- plan: replace _done_part's fraction by L-15's integer half-up; prove whole seconds + days == item.finish - item.start on the 4 real files;
  witness tests -> hand-computed literals from printed dates; census by the test's own integer arithmetic; mutants float-round, days-from-instants.
- 03:3xZ L-15 built in _done_part; probe l15.py (Fraction oracle): oracle!=built 108/108/1/92 BEFORE, 0/0/0/0 AFTER; sub-second instants 0 in all 4 files; drawn-days mismatches 0. Outputs scratch/D2a/l15_before.out, l15_after.out. Finding: 24h UID 389 (67 %) now 1.0 (share .75 of 2 days -> k=2); 4593 (1 %) now None (k=0).
- 03:38Z tests rewritten for L-15 (hand literals with arithmetic beside, census by test's own Fraction floor(x+1/2)): 70 passed; census line 'with a Stop, done days >= 1, complete: (108, 107, 609)' both SSI files. Fixture change: _shaded_pair ADDED task 3 Stop 3/16->3/18 17:00 (else k=0, nothing to test).
- 03:41Z mutants (scratch copies, probes/mutants_layout.py -> scratch/D2a/mutants_layout.out), progress-layout file, each RED BY NAME:
  MF float round -> [exact-half-five-days]; MI days from instants -> [late-start-dates-not-instants],[stop-date-is-not-the-share];
  M1 Stop DATE share -> [exact-half],[stop-date-is-not-the-share], 24h 389; L1 summary dropped from >=100 -> census + [complete-summary];
  M2 summaries -> census, [summary-in-progress-with-stop], [complete-summary]; M3 percent guess -> [fifty-no-stop];
  K0 kept 0.0 (num<=0) -> 24h 267; K0b kept 0.0 (k<=0) -> five-day, 4593 x3, census; PTS points -> corner, legend-one-computation, complete-relocated;
  NB no part>=1.0 branch -> [complete-relocated] only; LG legend on any percent -> 12 incl fifty-no-stop; M4 slack name regardless -> slack legend test.
  PRE_L15 (old fraction body in scratch copy): 28 failed, 42 passed (every witness, hand, window, compare, census).
- 03:42Z OnePagerItem.done_part docstring: L-15 words. Fallback test NEW test_a_deck_that_lost_its_record_names_the_finished_parts_it_lost[timeline|compare|prior schedule alone]
  (+ _stopped, _frame helpers; _pair gains keyword current_data, default unchanged). Pristine: 6 failed 22 passed (3 new + 3 moved pins); new src: 28 passed.
  Mutants: FB_any_schedule_names_parts -> [prior schedule alone] + mixed[prior]; FB_timeline_clause_dropped -> [timeline] x2.
- 03:45Z NEW tests/reports/test_session_payload_done_part.py: 58 passed (new src); pristine 43 failed, 15 passed (the 15 = percent round-trips, a guard
  that HEAD already passes; red under SP_percent_one_decimal). Mutants (scratch/D2a/mutants_payload.out), each red by name:
  SP_percent_one_decimal 12; SP_part_four_places 6 (1e-06, 0.428571 x3 doors); SP_missing_complete_part_is_1 -> eleven-cell test;
  SP_no_range_check 4; SP_no_percent_text_check 7; SP_no_complete_part_check 1; SP_no_milestone_check 1; SP_no_part_percent_check 1.
  PARTS list: (1e-06, 0.428571, 0.5, 1.0) — the brief's 0.985348 replaced by an L-15 value (3/7). By-hand PRIOR Build 1.0 / CURRENT 0.5 asserted.
- 03:51Z pins moved: date_runs (test_added_2_4_is_exactly..., test_the_layout_json_carries_the_new_keys..., strip_added + _WORKER drop ADDED_2_5)
  and window (_ADDED_ITEM_FIELDS + *op.ADDED_2_5_ITEMS). RED before (new src, scratch/D2a/dr_win_red.txt): date_runs 3 failed 89 passed 1 skipped;
  window 2 failed 13 passed. GREEN after: window 15 passed; date_runs 92 passed 1 skipped. SWITCH_OFF_POPULATION_SHA256 NOT moved.
  With LODESTAR_PRISTINE_SRC=scratch/D2a/pristine/src: -k switch_off 4 passed (pristine HEAD vs this tree, the 648 slides identical with 2.5 keys stripped).
- 03:53Z Z twins: ZT1 progress entry unconditional -> Z1 red; ZT2 blank 12th cell every row -> Z1,Z2,Z3 red. Z DIGESTS DID NOT MOVE under L-1/L-15
  (the zero plan has no complete task) — no re-pin. RETURN lines: scratch/D2a/return_lines.out (population 648: 0 non-default ADDED_2_5 values,
  0 progress/slack legend entries; six SSI + seven committed witness lines; corner line). Floored-and-cut: OWN population (month-start windows
  90/180/365/730 d, x0 112/214) 454032 windowed bars, 28 floored-and-cut at the left edge, 8 with a done part — all complete (UID 6396, 1.0),
  days and points AGREE (0 disagreements, scratch/D2a/corner_ssi.out). The brief's "never occurs (0 of 29,376)" is population-specific: NOT 0 on mine.
  Sentences: scratch/D2a/sentences.out.
- 03:54Z gate: ruff check . 'All checks passed!'; ruff format --check . '1816 files already formatted'; mypy src/ 'Success: no issues found in 195 source files'; bandit exit 0. py3.10 probe scratch/D2a/py310.out (3.10.20: _done_part exact half 0.6; _values_row 12 cells '0.6'; _values_of part 0.6; slack_run ''). Starting regression set (bg) -> scratch/D2a/regress.txt
- 03:55Z FOUND (own audit of L-1.5): the Compare test had NO complete summary case. Patch prepared (scratch/D2a/probes/patch_compare_summary.py:
  tasks 6 complete SUMMARY + 7 complete task on both sides; cases complete-summary -> nothing, complete -> progress_x == x1). Applied AFTER the
  regression run finishes (never edit an instrument under measurement). grep of tests/ for changed names outside the regression set: the
  POLARIS² page files + 5 browser files (lead's) — scratch/D2a/grep_names.txt.
- 03:55Z old-reader probe: HEAD reader refuses a new export with a complete task (pptx+xlsx 'wider than eleven cells') — scratch/D2a/oldread.out
- 04:26Z REGRESSION SET (tests/reports tests/lodestar monolith, -k "not pdfdetach", LODESTAR_PYTHON310 set): "3 failed, 4355 passed, 1 skipped,
  2 deselected in 1433.40s" — 2 = test_lodestar_pyz lockstep (EXPECTED, REBUILD NEEDED, 7 members named); 1 = test_lodestar_schedule_page_browser::
  test_mutation_schedule_forms_left_to_navigate_are_counted ("timed out: CURRENT loaded", 10 s) — the file alone twice on the same tree: 162 passed x2
  (scratch/D2a/browser_rerun.txt): timing under the long run's load, not reproduced. Tripwire alone: 22 passed. POLARIS² twelve: all green (polaris12.txt).
- compare complete-summary patch applied after the run: 72 passed; pristine 71 failed 1 passed; L1_again -> [complete-summary] red; CMP_schedule_false -> 7 red.
