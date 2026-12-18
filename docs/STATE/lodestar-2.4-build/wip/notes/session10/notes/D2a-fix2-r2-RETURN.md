# D2a fix 2, round 2 — RETURN

VERDICT: FIXED (tests only, as v1 asked). The src was right and is unchanged. Nothing committed. The .pyz was not touched.
Notes: $B/notes/D2a-fix2-r2.md. Scratch: $B/scratch/D2a-fix2/r2 (pre-src, pre-tests, r1pre, mut/, probes/, *.txt).

## The two gaps, re-proved first (gap-reprove.txt, survivors-old-tests.txt)
Both v1 survivors pass the round-1 tests (`152 passed` each). gap.py: `int(part * days)` hides the 6-day k=2 bar
(`None legend False`; tree `126.10 legend True`); `round(part * days)` hides the off-grid 0.5 of 5 days.

## Added (tests/reports/test_onepager_progress_layout.py only)
- WINDOW_DAY case `k-2-of-6-rounds-down-a-day-past-the-first-day`: 6-day bar 3/2-3/8, Stop 3/4 (k 2, 0.333333,
  x6 = 1.999998), window from 3/3: span + legend. Timeline and Compare.
- `test_a_part_off_the_day_grid_is_decided_at_its_nearest_whole_day`: a hand-set part on a 5-day bar with no Stop, cut 2:
  0.5 (2.5 -> day 3): span + legend; 0.46 (2.3 -> day 2): nothing. Timeline and Compare.

## Red by name
- V2_shade_truncate: 4 red (k-2-of-6 x2, half-a-day x2). V2_shade_half_even: 2 red (half-a-day x2).
- M_float_compare 4; M_int_total_seconds 3; M_no_part_gt_0 5; MB_ge 9; MC 1; MJ 1; MU 1; MK 1 (names in the notes).
- Round-1 pre-fix src: `12 failed, 146 passed` (round 1's 10, plus three-tenths x2). Tree: `158 passed` on the two files.

## Files (tree)
progress_layout 96; done_part 62; deck_fallback 28; schedule_model 6; window 15; payload_schedule 94;
date_runs 92 passed 1 skipped; record_2_2 22; bar_ink 12; lodestar_schedule_page 539.
Gate: ruff check exit 0; ruff format "1816 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.

## Said
REBUILD NEEDED stands from round 1 (no src changed this round). Memory: none used.
