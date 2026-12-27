# D2a builder RETURN (A176, G1, LODESTAR 2.5.0) — tree $B/wt/D2a (detached at cc165f5), NOTHING committed

VERDICT: DONE. Every line below is from a printed output under $B/scratch/D2a/ (file named).

## What was built (src; seven archive members, "REBUILD NEEDED")
- `reports/onepager.py`: `OnePagerItem.done_part` (last; docstring per L-1 + L-15), `ADDED_2_5_ITEMS`/`ADDED_2_5`, `Placed`
  progress/progress_x/slack/done_part (last), `PROGRESS_LEGEND = "Shaded: work done through the Stop date"` (L-3 / Q1),
  `shade_part(milestone, percent, done_part, schedule)` (L-1, 4 params, verbatim), `shade_shows`, `progress_x`, `extras_text`;
  `build_layout(..., extra_fields=())`; legend entry and span are ONE computation (shade_shows on the same item and window).
- `reports/onepager_compare.py`: `CompareRow.current_percent/current_done_part` (last, set by keyword), `PlacedCompare` four fields,
  `current_part`, `current_shade`, `slack_run`, `slack_legend` (RA-04 target_name clause kept), legend progress + slack entries,
  extras + slack run in pack, shading / slack / day note in draw.
- `reports/schedule_slack.py`: `format_value_days`. `web/onepager.py`: both `build_layout` calls pass `extra_fields`.
- `web/lodestar_schedule.py`: `_done_part` = L-1 + L-15 VERBATIM (summary/milestone/<=0 -> None; >=100 -> 1.0; integer half-up whole
  drawn days; same-day bar whole or nothing).
- `reports/session_payload.py`: VALUES_WIDTH 12, "Done part" header, 12th cell only when set, refusals (below), "wider than twelve cells".
- `web/onepager_actions.py::_from_shapes`: the finished-part clause (sentences below).

## DEVIATIONS / FINDINGS FOR THE LEAD
1. Compare's CURRENT `schedule` flag is `bool(doc.current_derived)` — CompareRow has no shape; equal to bool(cur.shape) for every
   current item ("" Excel / "schedule"). Not the literal "CURRENT's shape" (no new field added).
2. A175's Z constants (f6ea4889…) are NOT reproducible (probe source gone). Z1/Z2/Z3 re-made on pristine HEAD with my own fixture
   (`_zero_plan`), twice identical; they did NOT move under L-1/L-15 (the fixture has no complete task) — no re-pin.
3. TP1 pin `[10, 11] -> [10, 11, 12]` in test_session_payload_schedule (L-1, not in the brief): every complete non-summary
   non-milestone row now carries "1.0".
4. Under L-1, the HEAD (cc165f5) reader REFUSES a 2.5 export of any schedule with a complete task — probe
   scratch/D2a/probes/old_reader.py, new src writes values rows `[12, 11, 11, 11]`, pristine src restores: pptx and xlsx both
   "Nothing restored from x.<kind>: a values row of the record's list schedule is wider than eleven cells." The released 2.4.0
   binary itself: UNVERIFIED here (the released-reader run is stage G3's).
5. L-15 consequences the operator may not expect: 24 h UID 389 (67 %) is now the WHOLE bar (1.5 of 2 days, an exact half, rounded up);
   UID 4593 (1 %, 9 h of a 144-day bar) now draws NOTHING (k = 0), on all three files. Census: 108 with a Stop -> 107 with a done day.
6. RA-07 "never occurs on the SSI pair (0 of 29,376)" is POPULATION-SPECIFIC: on my population (month-start windows of 90/180/365/730 d,
   x0 112/214) 28 of 454,032 windowed bars are floored and cut at the left edge, 8 with a done part — all complete (UID 6396, 1.0), and
   days and points AGREE on all 8 (0 disagreements). The hand corner stays the test.
7. L-1.5 "the Compare test's complete summary has NO progress_x": my first Compare test lacked that case — added after the regression run
   (see "after the run").

## L-15 (the operator's "round it to whole days") — found in LEAD-RULINGS-A176.md mid-build, built VERBATIM
- Premises proved (probes/l15.py -> l15_before.out / l15_after.out): sub-second instants 0 of 5341 / 5341 / 408 / 5349 (LTF, Leveled, 24 h,
  LTF2); drawn-days mismatches (finish.date - start.date vs item.finish - item.start) 0 on all four. A Fraction oracle (floor(x + 1/2))
  vs the built done part: 108 / 108 / 1 / 92 mismatches BEFORE L-15, 0 / 0 / 0 / 0 AFTER.
- Every witness is now a LITERAL with its hand arithmetic beside it, never a call of the rule (return_lines.out):
  SSI prior 4593 None (32400/12474000*144 = 0.37 -> k 0); 6997 0.736842 (98/133) progress_x 651.9734 = test x; 4136 0.27477 (269/979) x 338.2309.
  SSI current 4593 None; 6997 0.710145 (98/138) x 651.9736; 4136 0.276181 (269/974) x 338.2313.
  24 h 267 None (num 0); 302 1.0 and 385 1.0 (progress_x == x1, no check); 389 1.0 (1.5 of 2 days, exact half up).
  LTF2 6997 0.091163 (98/1075) x 186.4623 = test x; 4593 None; 4136 0.164627 (269/1634) x 250.2449 = test x.
- Census line (test's own rationals): "with a Stop, done days >= 1, complete: (108, 107, 609)" both SSI files; summaries 161 of 162 in
  progress, 117 complete — all carry none.
- Hand cases (test): ten-day 90 % Stop 13:00 last day -> 1.0; five-day 20 % Stop first day 17:00 -> None; one-day Stop 12:00 -> None,
  13:00 -> 1.0; exact half (2.5 of 5) -> 0.6; 17:00-to-08:00 bar -> 0.333333 (dates, not instants); Stop 00:30 -> 0.3 (not the date's 0.4).

## Mutants (scratch copies, probes/mutate.py), each RED BY NAME (mutants_layout.out, mutants_payload.out, mutants_z.out, mutants_cmp_summary.out)
float round() -> [exact-half-five-days]; days from instants -> [late-start-dates-not-instants],[stop-date-is-not-the-share];
M1 Stop DATE share -> [exact-half],[stop-date-is-not-the-share], 24 h 389; L-1 summary dropped from >=100 -> census, [complete-summary] (Timeline
and Compare); M2 summaries -> census, [summary-in-progress-with-stop], [complete-summary]; M3 percent/100 -> [fifty-no-stop]; kept 0.0
(num<=0) -> 24 h 267; kept 0.0 (k<=0) -> five-day, 4593 x3, census; decided by points -> corner, legend-one-computation, complete-relocated;
NO `part >= 1.0` BRANCH -> [complete-relocated] ONLY; legend on any percent -> 12; M4 slack name regardless -> slack legend test;
Compare schedule flag False -> 7; Z twins: progress entry unconditional -> Z1; blank 12th cell -> Z1,Z2,Z3; payload: percent to 1 dp 12,
part str(round(,4)) 6, missing complete part read as 1.0 -> eleven-cell test, each refusal removed -> its own cases; fallback: finished-part
clause for any schedule -> [prior schedule alone] + mixed[prior]; Timeline clause dropped -> [timeline] x2. PRE-L15 body -> 28 red.

## Z1/Z2/Z3 (layout, pptx, pdf; first 16 hex) — computed on pristine HEAD, unmoved by D2a/L-1/L-15
Z1 37b1018de4cc18e7 41922ce8f65c9633 816c7a264841f828; Z2 46e139dce66f7658 4c30593e0d8f56e8 dcb98e1ad6ead404;
Z3 46e139dce66f7658 9f8edb0bfd8908e2 4c3bc68ce820be15. 648 population: 0 layouts with a non-default ADDED_2_5 value, 0 progress/slack
legend entries; SWITCH_OFF_POPULATION_SHA256 NOT moved; with LODESTAR_PRISTINE_SRC=pristine: -k switch_off "4 passed".
Corner [RA-07]: "corner x0 112.0 window 364d dur 1d part 0.9: days say False, points say True (raw 112.421 vs x0 112.000, floored True); progress_x None".

## Refusals as the restore printed them (sentences.out)
...carry a percent complete outside 0 to 100 | ...carry a percent complete no export writes | ...carry a done part that is not a number
between 0 and 1 | ...carry a done part no export writes (also 100 % with a part != 1.0) | ...carry a done part, but no percent complete above
0 and up to 100 | ...carry a done part on a milestone | a values row of the record's list schedule is wider than twelve cells.
## _from_shapes sentences (tails): Timeline "Any extra fields and each task's finished part (where its shading ends) were in the record this deck
has lost, with the schedule's swimlane field, include flag and left-out tasks." Compare and mixed (CURRENT schedule): "Any extra fields, each
task's finished part (where its shading ends) and the driving slack were in the record ..."; PRIOR schedule alone [RA-09]: HEAD's sentence,
no finished part (…as_before[prior] green, unedited; my [prior schedule alone] case green).

## Tests (NEW / moved pins) — each seen red first
- NEW test_onepager_progress_layout.py 72 passed; pristine 71 failed 1 passed (the slack-status pin, HEAD-true by design).
- NEW test_session_payload_done_part.py 58 passed; pristine 43 failed 15 passed (percent round-trips: a guard, red under the 1-dp mutant).
- test_deck_fallback_schedule.py: NEW ...names_the_finished_parts_it_lost[timeline|compare|prior schedule alone]; SAID_* + _FINISHED; _pair
  gains keyword current_data (default unchanged). 28 passed; pristine 6 failed 22 passed.
- Pins moved by name: schedule_model NEW_ITEM done_part; session_payload_schedule padded-row (twelve) and TP1 [10,11,12] (L-1);
  date_runs (ADDED_2_5 in three pins + worker) and window _ADDED_ITEM_FIELDS — red before (3 / 2 failed), green after (92+1 skip / 15).

## Gate
ruff check . "All checks passed!"; ruff format --check . "1816 files already formatted"; mypy src/ "Success: no issues found in 195 source
files"; bandit -q -r src exit 0. Python 3.10.20 probe (py310.out): shade_part / shade_shows / progress_x / extras_text / format_value_days
"−1.50 d" / _done_part exact half 0.6 / _values_row 12 cells "0.6" / _values_of part 0.6 / slack_run "" — all run.
Regression set (tests/reports tests/lodestar monolith, -k "not pdfdetach"): "3 failed, 4355 passed, 1 skipped, 2 deselected in 1433.40s":
test_lodestar_pyz x2 = EXPECTED lockstep, REBUILD NEEDED (onepager.py, onepager_compare.py, schedule_slack.py, session_payload.py,
web/lodestar_schedule.py, web/onepager.py, web/onepager_actions.py); test_lodestar_schedule_page_browser::test_mutation_schedule_forms_left_
to_navigate_are_counted "timed out: CURRENT loaded" — the file alone twice: "162 passed" x2 (timing under load; for the lead's run to settle).
Tripwire test_record_2_2 "22 passed". POLARIS² twelve non-browser files: all green (polaris12.txt). The progress-layout file was patched
AFTER the regression run (complete-summary case) and re-run alone (72 passed).

## Memory: none used.
