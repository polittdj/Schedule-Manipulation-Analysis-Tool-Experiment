# D2a VERIFIER RETURN (A176, G1, LODESTAR 2.5.0) — tree $B/wt/D2a (cc165f5, uncommitted builder diff)

B = /tmp/claude-0/s/930919576845/scratchpad/build. Every line below has a printed output under $B/scratch/D2a/v/ (file named).
Nothing edited in the tree. Scratch worktrees made and removed: $B/scratch/D2a/old (cc165f5 + builder TEST files),
$B/scratch/D2a/v/mutwt (cc165f5 + `git apply` of the builder's diff + 2 new test files, `cmp`-identical to the tree).

VERDICT: FIX-NEEDED (one brief case missing from a test; one regression red unresolved) — see the end.

## (1) Every changed line read
`git diff` (7 src, 5 tests; 1094-line patch, v/d2a.patch) and the 2 untracked test files, whole.
- `web/lodestar_schedule.py::_done_part` = LEAD-RULINGS L-1.1 + L-15 VERBATIM (summary/milestone/None/<=0 -> None; >=100 -> 1.0;
  whole-second num/den, days from DATES, num<=0 None, same-day whole-or-nothing at 2*num>=den, integer half-up k, k<=0 None,
  k>=days 1.0, else round(k/days, 6)). `document()` passes `done_part=_done_part(task)`.
- `onepager.shade_part(milestone, percent, done_part, schedule)` = L-1.2 VERBATIM; Timeline callers `bool(it.shape)`.
- `shade_shows`, `progress_x`, `extras_text`, `ADDED_2_5_ITEMS/ADDED_2_5`, `PROGRESS_LEGEND = "Shaded: work done through the Stop date"`,
  `Placed`/`PlacedCompare` four fields LAST, `OnePagerItem.done_part` LAST, `CompareRow.current_percent/current_done_part` LAST and set by
  keyword in `from_current` AND the matched row, `slack_run`, `slack_legend` (RA-04 `target_name` clause kept; x_right = SUMMARY_X1, the
  same x_right `legend_zone` gets), `format_value_days`, day note, `extra_fields` in both `_onepager_layout` calls,
  `session_payload` (VALUES_WIDTH 12, "Done part", 12th cell only when set, refusals, "wider than twelve cells"), `_from_shapes`
  sentences (finished-part clause on Timeline; on Compare only when `"current" in marked`) — all as brief + rulings say.
- grep: `OnePagerItem(` is built only in lodestar_schedule (percent+shape), session_payload (base then `replace(... shape=...)`),
  onepager.py:1350 (Excel parser, 8 positional args: no percent, no shape) and the risk synthetic item -> no Excel path sets shape
  (L-1.2's precondition HELD).

## (2) Brief / rulings items — deviations found
- DEVIATION (builder-declared, accepted as equivalent in product paths): Compare's `schedule` = `bool(doc.current_derived)` instead of
  "CURRENT's shape" (CompareRow carries no shape). `current_derived` is `current.derived` = DERIVED for every schedule document (live
  and restored: session_payload.py:529, lodestar_schedule.py:236), "" for Excel.
- TEST GAP (brief D2a "Red first" for the record test; L-1.5 "a complete SUMMARY -> nothing shaded, live AND restored"):
  `test_session_payload_done_part.py::test_the_record_carries_the_done_part_and_the_restored_slide_is_the_live_one` uses
  `_plan`, whose only summaries are UID 0 (project, left out) and UID 5 (unflagged) — NO summary item is in the record. No test
  restores a summary. BEHAVIOUR verified by my probe (v/probes/summaries_rt.py -> v/summaries_rt.out): CURRENT
  `[('1', 60.0, 0.428571), ('2', 100.0, None), ('3', 40.0, None), ('4', 100.0, 1.0)]` (2 complete summary, 3 in-progress summary
  with a Stop); `pptx|pdf|xlsx docs equal True layout equal True ... shaded ['1', '4']` (Compare) and Timeline `layout equal True
  shaded ['1', '4']`. So the product is right; the brief's case is missing from the test.
- Brief test names renamed/merged under L-15 (fraction -> whole days; refusal tests merged into
  `test_a_cell_no_export_writes_is_refused_by_name[...]` with every listed case; percent range cases run on Build, a row WITH a part —
  harmless here because the range check precedes every part check). TP1 pin `[10, 11] -> [10, 11, 12]` moved by name for L-1.3.

## (3) Tests re-run in the tree (PYTHONPATH=$W/src:$W/tests; import -> .../wt/D2a/src/schedule_forensics/__init__.py)
progress_layout "72 passed"; done_part "58 passed"; deck_fallback "28 passed"; schedule_model "6 passed"; window "15 passed";
record_2_2 (tripwire) "22 passed"; session_payload_schedule "94 passed"; date_runs "92 passed, 1 skipped";
`LODESTAR_PRISTINE_SRC=$B/scratch/D2a/old/src -k switch_off` "4 passed" (SWITCH_OFF_POPULATION_SHA256 e20e78d6… unchanged).
Regression set: see "(3b)" below. Twelve POLARIS² non-browser files: "234 passed in 40.19s" (v/polaris12.txt).
Shape/derived probe (v/shape_derived.out): "ssi prior derived 'schedule' items 2125 shape==derived for all: True", same for
current; "excel derived '' items 2 shape==derived for all: True percent set: 0".

## (3b) The LODESTAR regression set (LODESTAR_PYTHON310 set)
- D2a tree (v/regress.txt): "3 failed, 4357 passed, 1 skipped, 2 deselected in 1346.66s": test_lodestar_pyz x2 = EXPECTED lockstep,
  REBUILD NEEDED ("members that are not their source's bytes: [...onepager.py, onepager_compare.py, schedule_slack.py,
  session_payload.py, web/lodestar_schedule.py, web/onepager.py, web/onepager_actions.py]"), and
  test_lodestar_schedule_page_browser::test_mutation_schedule_forms_left_to_navigate_are_counted "AssertionError: timed out: CURRENT
  loaded" — the SAME red as the builder's run (2 of 2 full runs with D2a).
- PRISTINE cc165f5 worktree, same command (v/regress_pristine.txt): "4227 passed, 1 skipped, 2 deselected in 1276.52s" (that test green).
- Not reproduced in any partial run on the D2a tree: alone x3 "1 passed" (v/browser_alone.txt); tests/lodestar alone "2 failed,
  1872 passed in 826.06s" (pyz only, v/lodestar_dir.txt); the 3 new/changed files + the test "159 passed" (v/iso1.txt); tests/reports
  + the whole browser file "2560 passed, 1 skipped, 2 deselected in 636.47s" (v/iso2.txt). Cause UNRESOLVED (a 10-s wait under the
  full run's load is the likeliest; not proved). The lead's carry-in run decides.

## (4) Red on the old source (cc165f5 src + the builder's test files)
progress_layout "71 failed, 1 passed" (the pin test_a_change_of_slack_alone_changes_no_status); done_part "43 failed, 15 passed"
(15 = percent round trips, HEAD-true guards; red under M3 below); deck_fallback "6 failed, 22 passed" (3 new + 3 SAID pins;
`…as_before[prior]` PASSED unedited); schedule_model "1 failed, 5 passed"; window "1 error" (ADDED_2_5_ITEMS missing);
session_payload_schedule "2 failed, 92 passed"; date_runs moved pins "2 failed, 2 passed, 2 errors".
Z digests on the PRISTINE src (op.ADDED_2_5=() injected, builder's Z test): "3 passed" -> Z1 37b1018de4cc18e7/41922ce8f65c9633/
816c7a264841f828, Z2 46e139dce66f7658/4c30593e0d8f56e8/dcb98e1ad6ead404, Z3 46e139dce66f7658/9f8edb0bfd8908e2/4c3bc68ce820be15
equal HEAD's (the builder's own fixture: A175's are not reproducible).
Independent oracle (v/probes/rawwit.py: regex over the raw gz XML + Fractions, no reader): all 13 witness literals match
(LTF 4593 None, 6997 0.736842, 4136 0.27477; LEV 4593 None, 6997 0.710145, 4136 0.276181; 24h 267 None, 302 1.0, 385 1.0, 389 1.0;
LTF2 6997 0.091163, 4593 None, 4136 0.164627); raw census both SSI files: "busy+Stop 108 with a done day 107 complete plain 609
summaries in progress 162 complete summaries 117".

## (5) Mutants — 20, each in v/mutwt, each RED BY NAME (v/mutants.out)
M1 Stop-DATE share -> [exact-half-five-days], [stop-date-is-not-the-share], 24h 389. M2 summaries not excluded -> census,
[summary-in-progress-with-stop], [complete-summary] (Timeline + Compare). L-1 mutant (task.summary dropped from >=100) -> census,
[complete-summary] x2. M3 percent/100 guess -> [fifty-no-stop] + 15 percent round trips. M4 slack name regardless -> slack legend test.
0.0 kept (num<=0) -> 24h 267. Decided by points -> corner, legend-one-computation, [complete-relocated]. No `part>=1.0` branch ->
[complete-relocated] ONLY. Float round() -> [exact-half-five-days]. Days from instants -> [late-start-dates-not-instants],
[stop-date-is-not-the-share]. Z twin progress unconditional -> Z1 (+15). Z twin blank 12th cell -> Z1, Z2, Z3 (+6 record tests).
Fallback clause for any schedule -> [prior schedule alone], mixed[prior]. Compare schedule=False -> 11. Legend on any percent ->
legend-one-computation (+12). Matched row from PRIOR's done part -> [matched-moved], [matched-unchanged], compare_json test (+7).
Restore: missing complete part read as 1.0 -> eleven-cell test; no milestone check -> [part on a milestone]; no complete-is-1.0
check -> [part 0.5 on a complete row]; `_NUMBER` regex parser -> [part .5], [part 1E-06].

## (6) Gate in the tree
ruff check . "All checks passed!"; ruff format --check . "1816 files already formatted"; mypy src/ "Success: no issues found in 195
source files"; bandit -q -r src exit 0. Python 3.10.20 probe (v/py310.out; web package stubbed: its __init__ imports uvicorn):
shade_part 0.5 / 1.0, shade_shows True, progress_x 4.0, extras_text " · L v", format_value_days "−1.50 d", _done_part exact half 0.6,
_values_row 12 cells "0.6", _values_of part 0.6, _from_shapes Timeline sentence — all run.

## FINDINGS FOR THE LEAD (not builder defects)
- CONFIRMED: cc165f5's reader refuses a D2a export of a schedule with ANY complete task, at all three doors (v/exports): "Nothing
  restored from x.pptx|pdf|xlsx: a values row of the record's list schedule is wider than eleven cells."; with no complete task and no
  Stop: "restored". Consequence of L-1.3 (complete rows carry "1.0"). The released 2.4.0 binary: UNVERIFIED here.
- L-15 consequences (raw oracle above): 4593 (1 %) draws nothing on all three files; 24 h 389 (67 %) is the whole bar.

## VERDICT: FIX-NEEDED
1. TEST GAP — tests/reports/test_session_payload_done_part.py:96 (`test_the_record_carries_the_done_part_and_the_restored_slide_is_
   the_live_one`): the brief's record test must carry a COMPLETE summary and an in-progress summary in CURRENT ("the summaries
   included — L-1"; L-1.5 "nothing shaded, live AND restored"); `_plan` (test_session_payload_schedule.py:144) has no summary ITEM
   (UID 0 left out as the project, UID 5 unflagged). Evidence: grep of the file — no `Summary`; my probe shows the product is right
   (summaries_rt.out "pptx docs equal True layout equal True ... shaded ['1', '4']"), so the fix is the test case only (seen red under
   the L-1 mutant before it lands).
2. UNRESOLVED — test_lodestar_schedule_page_browser.py::test_mutation_schedule_forms_left_to_navigate_are_counted red in both full
   regression runs with D2a ("timed out: CURRENT loaded"), green on the pristine full run and in every partial run. Not attributable
   to a line of the diff; needs the lead's run (or a third full run) before carry-in.
Everything else holds: every src line is the brief + rulings (L-1, L-15 verbatim); 13 witnesses equal an independent raw-XML oracle;
red-on-old seen for every new / moved test; 20 mutants red by name; Z1/Z2/Z3 and SWITCH_OFF unmoved; tripwire "22 passed"; gate clean.
Notes: $B/notes/D2a-verifier.md. Memory: none used.
