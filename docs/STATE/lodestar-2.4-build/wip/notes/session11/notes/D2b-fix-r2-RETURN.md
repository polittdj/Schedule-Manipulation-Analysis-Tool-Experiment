# D2b-fix-r2 RETURN — FIXED (both defects real; tests only; one file)

Re-run first (surviving): v2-r1's OB10, OB10b, OB3, OB3b each `100 passed, 117 deselected` (runB.sh). zero.py: OB10 `0.0 -> []`, OB10b `1.5 -> []`. tie.py: OB3 both ties `['progress_x']`; OB3b the 0.7 tie only.

Built in `tests/reports/test_onepager_progress_oracle.py` (additions only):
1. `test_progress_field_a_done_part_of_zero_or_past_one_is_named[zero|past-one]`: S1 UID 1 gets 0.0 at x0 or 1.000001 at x1. Both are consistent for `progress_x`, so the result must be exactly `{'progress_field'}`. UID 4's 1.0 shows the upper bound is legal.
2. `test_progress_x_a_done_point_half_a_day_past_the_cut_rounds_up[0.625-of-4-days-cut-2|0.7-of-15-days-cut-10]`: hand items on a window 2 / 10 days past their start. The slide must be clean with a span at 112+416/364 / 112+416/356. With nothing drawn, it must be `{'progress_x'}`.
   - Float: `Decimal(0.7)` ×15 = 10.49999999999999933…, 6.7e-16 below 10.5 and under the half-ulp 8.9e-16. So float `0.7*15` == 10.5 and the product's `int(11.0)` shows. 0.625 is exact.
   - Only a hand-made record reaches the tie. Grid parts `round(k/days, 6)`, days 1..4000, come no closer to a half than 0.498 (probes/geo.py).

Red/green: my mutant copies in `scratch/D2b-fix-r2/mut/` (runB selection):
- OB10 `1 failed, 103 passed` [zero]
- OB10b [past-one]
- OB3 `2 failed` both ids
- OB3b [0.7-…]
- build `104 passed, 117 deselected`

Gate on wt/D2b:
- progress_oracle `34 passed`; page_space `187 passed in 72.46s`; tripwire `22 passed`.
- ruff clean; format clean; mypy `no issues in 195`; bandit 0; 3.10 parses.
- No src change. No REBUILD needed.

NUMBERS for stage E:
- The bounds (0, 1] are pinned.
- L-16 rounds half up on `Decimal(repr(part))`. Ties are reachable only by a hand-made record.

UNVERIFIED: MS Project's day-rounding. Browser users are not run.
Notes: `$B/notes/D2b-fix-r2.md`.
