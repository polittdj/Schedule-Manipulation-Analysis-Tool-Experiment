# R34-RV1 RETURN — re-verify of R34-FIX1 on T (session 20, lead A186), 2026-12-18

T = $B/wt/R34 (HEAD 0b4dac75fe26 + uncommitted R3 + R4 + FIX1). Nothing committed, pushed or rebuilt; T was not edited.
Instrument: $B/scratch/R34-RV1.mutants.py; log $B/runs/R34-RV1/mutants.log. Every mutant was run in the COPY
$B/mut/R34-RV1/M0 (T minus .git, `diff -rq` showed it identical before the runs and identical again after them). IMPORT line printed:
`.../mut/R34-RV1/M0/src/schedule_forensics/__init__.py`. Private TMPDIR $B/tmp/R34-RV1.

VERDICT: FIX1 HOLDS. No PRODUCT finding and no lead ruling needed.

## 1. Scope of the diff (T against 0b4dac7 + R34-on-0b4dac7.patch, the whole of it)
- Base built in $B/mut/R34-RV1/base (git archive 0b4dac7 + `git apply --binary` of the R34 patch). `diff -rq` base vs T
  lists exactly 3 files: reports/onepager.py, tests/lodestar/test_lodestar_compare_headings.py, tests/lodestar/test_lodestar_drawn_dates.py.
  No other file differs, and no file exists in only one of the two trees.
- src: the only change is the `#:` comment above FIRST_DRAWN (8 lines grew to 13). Python AST of all 195 src .py files, base vs T:
  **0 differ**.
- Anti-weakening: drawn_dates +257 / -0 lines and compare_headings +72 / -0 lines (a `diff` count of `>` and `<`). No assert
  was deleted or changed.
- `ruff check .` "All checks passed!"; `ruff format --check .` "2595 files already formatted".
- X1's arithmetic was run again in Python, not copied: 0001-07-03 − 183 d = 0001-01-01; 0001-07-02 − 183 d raises
  OverflowError; 9999-07-01 + 183 d = 9999-12-31; 9999-07-02 + 183 d raises OverflowError. Reading the code agrees with the
  comment: plot_window's reach test is `lo - 183 d <= today <= hi + 183 d` (onepager.py ~3504), and the year band uses
  `dt.date(yb.year + 1, 1, 1)` (~3444).

## 2. Mutants (BASE on the unmutated copy: 137 passed in 15.07 s; the four witness modules)
Each line gives the mutant and what the run printed. "RED-BY-NAME" means every expected witness id was among the failed tests.
R34-V1's 13 survivors. Each one is now red, and only through the NEW witness:
| N8b list row: finish only | 1 failed: test_a_list_row_whose_start_alone_is_undrawable_is_skipped_by_name |
| N15b record rows: start only | 1 failed: test_a_records_row_with_one_undrawable_end_is_refused_and_touches_nothing[finish-alone] |
| N15c record rows: finish only | 1 failed: …[start-alone] |
| N15d record rows: list slot only | 2 failed: test_a_compare_records_rows_are_refused_in_each_of_its_two_slots[prior], [current] |
| N14c status_date: prior not checked | 1 failed: test_a_status_date_in_the_prior_slot_of_a_record_is_refused_then_swap_is_safe |
| N13b restore data date: Timeline only | 1 failed: test_a_compare_records_data_date_no_slide_can_draw_is_refused_and_touches_nothing |
| N12b preview: Timeline only | 1 failed: test_the_compare_pages_preview_does_not_take_a_data_date_no_slide_can_draw |
| N3b intake: finish only | 6 failed: test_a_task_whose_start_alone_is_undrawable_is_refused_at_the_door[all 6 ids] |
| S7b refusal not an error | 2 failed: test_the_refusal_of_a_typed_data_date_is_an_error_not_a_pass[timeline], [compare] |
| F6 notice on the Timeline too | 1 failed: test_the_timeline_page_never_carries_the_headed_notice |
| F10 _DAY_SUFFIX whole hours only | 1 failed: test_a_restored_pair_whose_day_is_not_whole_hours_gets_no_false_notice |
| F18 tone "info" | 1 failed: test_the_headed_notice_is_a_warning_under_its_own_key |
| F19 key "headedx" | 1 failed: test_the_headed_notice_is_a_warning_under_its_own_key |
RV1's own mutants, one per T1 item, each written differently from V1's:
| O8b list row: `start > LAST_DRAWN or finish > LAST_DRAWN` (upper bound only) | 2 failed: test_a_list_row_of_year_one_is_skipped_by_name + the N8b witness |
| O15b record rows: `can_draw(min(begins, ends))` | 1 failed: …[finish-alone] |
| O15c record rows: `can_draw(max(begins, ends))` | 1 failed: …[start-alone] |
| O15d record rows: `slot != "current" and …` | 1 failed: …two_slots[current] |
| O14c status_date: `page != "compare" and …` | 5 failed: 4 older Q10b compare ids + the N14c witness |
| O13b data date: `… and doc is lists.get("list")` | 1 failed: the N13b witness |
| O12b preview: `can_draw(got[0]) or st.onepager_current is not None` | 1 failed: the N12b witness |
Total: 20 mutants run, **20 RED-BY-NAME, 0 survived, 0 not applied**.

## 3. The witnesses go through the real doors
All of them run against a real LodestarServer on a free port, over HTTP:
- Server.drop / upload = a multipart POST to /onepager[-compare]/upload or …/restore/upload.
- _preview = POST /api/preview.
- S7b uses the form POST …/today, GET /api/state and POST /api/today.
- F6 / F10 / F18 use GET /api/state?page=… and GET of the page HTML.
- sweep = GET of the 11 ROUTES, asserting no 500.
The S7b witness also reads the session's error flag directly, as well as using the doors.

## 4. The final patch
$B/patches/R34-final-on-0b4dac7.patch was made with a private GIT_INDEX_FILE ($B/tmp/R34-RV1/index.final): read-tree HEAD;
add -A; diff --cached --binary HEAD. T's own index was not touched.
- 14 files, 1426 insertions, 25 deletions. 85,395 bytes; sha256 6afc6162e53af2a2e1c5d0dade28884fd12eb8f8d0f5052e0d51606ffec5078e.
  It is byte-identical to FIX1's R34-FIX1-on-0b4dac7.patch.
- Proof that it equals T: git archive 0b4dac7 → $B/mut/R34-RV1/proof, then `git apply --binary --check` and apply (both clean).
  `diff -rq` against T is empty, and all 3825 files git sees in T (ls-files + others --exclude-standard) are `cmp`-equal: 0 differ.

## Findings
- NOTE: in test_a_records_row_with_one_undrawable_end_is_refused_and_touches_nothing, the line
  `assert "9999" not in said and "0001" not in said` checks the test's OWN expected constant (`said = _row_refusal(...)`), not
  the server's output. It can never fail, but nothing is lost: the line before it, `assert msg(s, "timeline") == said`, already
  pins the exact words. It costs nothing; tightening it to `msg(...)` would be cosmetic. Not a weakening.
- NOTE: O8b and O14c (my own mutants) are also caught by older tests. That is expected, since their shapes are wider than V1's.
  The new witness is among the failed tests in both cases.
- PRODUCT: none. TEETH: none open. TEXT: none (X1 checked by AST and by arithmetic).

## UNVERIFIED
- The full suite, the browser batteries and Python 3.10 on T: not run. Only the four witness modules (137 passed) and ruff were
  run. CI judges.
- X1's "measured before R4" row figures (0001-07-03 … 05 plot; 9998-12-27 … 31 draw): FIX1's edge.py measurement, not
  re-run here. The arithmetic and the code reading behind them were re-checked.
- LODESTAR.pyz is still REBUILD NEEDED (onepager.py is carried), as stated.
