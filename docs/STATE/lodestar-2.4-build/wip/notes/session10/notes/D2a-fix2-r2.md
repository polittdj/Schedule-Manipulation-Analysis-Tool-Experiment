# D2a fix 2, round 2 (r2): notes

R = $B/scratch/D2a-fix2/r2. Tree edited: $B/wt/D2a (detached at cc165f5). Nothing committed. The .pyz was not touched.
Python 3.13.18. Import proof on every run: `IMPORT <tree>/src/schedule_forensics/__init__.py` (in each output file).

## 0. What round 2 is for
The round-1 verifier (D2a-fix2-v1-RETURN.md) said the src follows L-15a and L-16 word for word. It said FIX-NEEDED for
tests only: two mutants of L-16's line survived every D2a test file.
- GAP 1: `int(part * days)` (the + 0.5 dropped). No shown left-cut case had a part that rounds DOWN at six places.
- GAP 2: `round(part * days)` (half to even). No test pinned "an off-grid part: nearest whole day, half up".

## 1. Snapshot before editing
wt diff fingerprint at start: 24bbba5f...96b7 (R/wt-sha-start.txt). `cp -a src R/pre-src`, `cp -a tests R/pre-tests`.
At the end the src is UNCHANGED (`diff -rq -x __pycache__ src R/pre-src`: no difference). Only
tests/reports/test_onepager_progress_layout.py changed (R/test_layout-r2.diff, 93 lines). End fingerprint f91c2569...66db.

## 2. Re-proved both gaps myself (R/gap-reprove.txt; v1's gap.py, run on my own snapshot and my own mutants)
- pre-src (= the tree's src): (1) 6-day bar, part 0.333333, part*6 1.999998, window from 3/3: `progress_x 126.10 legend True`.
  (2) off-grid 0.5 of 5 days, cut 2: `progress_x 119.17 legend True`.
- V2_shade_truncate: (1) `None legend False`, (2) `None legend False`.
- V2_shade_half_even: (1) `126.10 legend True`, (2) `None legend False`.
- Both survivors pass the round-1 tests: `152 passed` each (R/survivors-old-tests.txt). Gaps confirmed.

## 3. The tests added (expected values by hand, arithmetic beside them)
- WINDOW_DAY gains `k-2-of-6-rounds-down-a-day-past-the-first-day`: (4, 8, 3, 0.333333, True). A 6-day bar 3/2 08:00 to
  3/8 08:00, Stop 3/4 08:00: k = 2, 2/6 = 0.333333 (rounds down: 0.333333 * 6 = 1.999998). Window opens 3/3 (cut 1).
  Half up: 2 > 1, so the span and the legend. Cut instead: 1, nothing. Timeline AND Compare (the test is parametrized).
  The test's docstring now names the `int(part * days)` mutant.
- NEW `test_a_part_off_the_day_grid_is_decided_at_its_nearest_whole_day` (OFF_GRID), Timeline AND Compare. A bare 5-day
  bar 3/2 to 3/7 at 50 % with NO Stop (asserted: done_part None from document()); the part is put on the item by hand
  (`replace`). Window opens 3/4 (cut 2).
  - 0.5: 0.5 * 5 = 2.5, half up day 3 > 2: span and legend. (round(2.5) = 2 and int(2.5) = 2: nothing.)
  - 0.46: 0.46 * 5 = 2.3, nearest day 2, not past 2: nothing. (The float compare 2.3 > 2 would draw.)
  The test asserts the hand inputs from the item itself: start 3/2, finish 3/7, percent 50, 5 days, cut 2.
- On the tree: the 14 tests of the two L-16 tests all PASSED by name (R/new-tree.txt).

## 4. Red before green (R/mutants.txt; final tests copied into each scratch tree; mutants built by R/probes/mutants.py
## from R/pre-src, one exact replacement each)
- The tree's src (= R/pre-src): green (above). The new cases are tests for a src that is already right, so their red is
  under the mutants and on the round-1 pre-fix src.
- Round-1 pre-fix src (r1/pre-src, float compare, whole seconds): `12 failed, 146 passed`. The 10 round-1 reds by name, plus
  `off_the_day_grid[three-tenths-...-timeline|compare]`. The `k-2-of-6` and `half-a-day` cases pass there (the float
  compare agrees with L-16 on them); their teeth are V2_shade_truncate / V2_shade_half_even.
- V2_shade_truncate (`int(part * days)`): 4 red — `window_s_first_day[k-2-of-6-rounds-down-...-timeline|compare]`,
  `off_the_day_grid[half-a-day-past-the-cut-rounds-up-timeline|compare]`.
- V2_shade_half_even (`round(part * days)`): 2 red — `off_the_day_grid[half-a-day-past-the-cut-rounds-up-timeline|compare]`.
- M_float_compare: 4 red — `k-2-of-3-on-the-first-day` x2 and `three-tenths-...` x2.
- M_int_total_seconds: 3 red (microseconds[stop-0500-next-day], [stop-at-midnight], tie_exactly[stop-0.9-...]).
- M_no_part_gt_0: 5 red (2560350_days; rounds_to_nothing[json|pptx|pdf|xlsx]).
- MB_ge: 9 red (corner test; every on-the-first-day case x2; three-tenths x2).
- MC_legend_all_items: 1 red (drops_its_only_shaded_item). MJ_same_day_gt: 1 red (one-day-0800-1600-stop-1200-exact-half).
- MU_finish_lt_start: 1 red (no_stop_no_span[zero-length-in-progress-with-stop]). MK_extras_unselected: 1 red
  (unselected_extra_held_by_a_hand_built_item).

## 5. Files on the tree (R/files.txt), one at a time
progress_layout 96 passed; done_part 62; deck_fallback_schedule 28; schedule_model 6; window 15; session_payload_schedule 94;
date_runs 92 passed, 1 skipped; record_2_2 22; web/test_onepager_bar_ink 12; lodestar/test_lodestar_schedule_page 539.

## 6. Gate on the tree (R/gate.txt)
ruff check --no-cache: "All checks passed!" exit 0. ruff format --check: "1816 files already formatted" exit 0.
mypy src/ (cache in R): "Success: no issues found in 195 source files" exit 0. bandit -q -r src: exit 0 (nosec warnings only).

## 7. Said, not changed
- One early `ruff check` / `ruff format --diff` on the one test file ran with the cache on, inside the wt's existing
  (git-ignored) .ruff_cache. No tracked file is affected.
- No src changed this round, so the archive members are as round 1 left them (REBUILD NEEDED stands from round 1).
- The census oracle `_whole_days` still uses whole seconds (v1: no golden file carries a fraction). Not touched.
