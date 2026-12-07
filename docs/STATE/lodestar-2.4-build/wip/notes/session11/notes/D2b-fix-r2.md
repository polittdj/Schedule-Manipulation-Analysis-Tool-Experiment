# D2b-fix-r2 notes (A177, G2 round 2) — fixer of D2b-v2-r1's two defects
- Read: _COMMON-R2.txt, LEAD-RULINGS-A176/A177, briefs/G2/D2b.md (whole), notes/D2b-v2-r1-RETURN.md.
- wt/D2b HEAD e3c2e81 (rev-parse printed e3c2e81acdb3...); dirty with D2b build + fix-v2 (4 M + 1 ??).
- Import proof: schedule_forensics -> .../wt/D2b/src/schedule_forensics/__init__.py; reports.page_space_oracle -> .../wt/D2b/tests/reports/page_space_oracle.py
- Mutants of v2-r1 (scratch/D2b-v2-r1/mut/OB10*, OB3*) diffed vs the worktree: each differs ONLY by its one mutated line (oracle :1561 / :1529-1531).
## Defects re-run FIRST (both REAL, neither refuted)
- probes/zero.py (v2-r1's), S1 UID 1: build `done_part 0.0 -> ['progress_field']`, `1.5 -> ['progress_field']`; OB10 `0.0 -> []`; OB10b `1.5 -> []`.
- probes/tie.py: build `0.625x4 cut 2 faults []`, `0.7x15 cut 10 faults []`; OB3 both `['progress_x']`; OB3b `0.625 -> []`, `0.7 -> ['progress_x']`.
- v2-r1's ORIGINAL mutants on the old selection (probes/runB.sh): OB10, OB10b, OB3, OB3b each `100 passed, 117 deselected` = SURVIVING.
## Arithmetic (scratch/D2b-fix-r2/probes/geo.py, printed)
- `Decimal(0.7)` = 0.6999999999999999555910790149937383830547332763671875; x15 = 10.4999999999999993338...; float `0.7*15` = 10.5 (hex 0x1.5p+3): 6.7e-16 below 10.5 < half-ulp 8.9e-16 -> rounds to 10.5; product int(10.5+0.5)=11 > 10 -> shows. 0.625 exact; 0.625*4 = 2.5.
- Layouts: 0.625: t0 2026-03-03 span 364 X0 112 X1 944 px 113.142857 = 112+416/364 (diff 0.0); 0.7: t0 2026-03-11 span 356 px 113.168539 = 112+416/356 (diff -1.4e-14).
- Only a hand record ties: grid parts round(k/days,6), days 1..4000: closest part*days to a half is 0.498001 away (days 3999, k 8).
## Built (test_onepager_progress_oracle.py ONLY; additions)
- `test_progress_field_a_done_part_of_zero_or_past_one_is_named[zero|past-one]` (0.0 at x0; 1.000001 at x1; UID 4's 1.0 legal).
- `test_progress_x_a_done_point_half_a_day_past_the_cut_rounds_up[0.625-of-4-days-cut-2|0.7-of-15-days-cut-10]` (clean with span by hand; bare twin -> {'progress_x'}).
## Red/green (my mutants scratch/D2b-fix-r2/mut/, made by probes/mk.py from the worktree, one oracle line each; runB.sh selection)
- OB10: `1 failed, 103 passed` FAILED ...zero_or_past_one_is_named[zero] (`assert set() == {'progress_field'}`)
- OB10b: `1 failed, 103 passed` FAILED ...[past-one]
- OB3: `2 failed, 102 passed` FAILED ...rounds_up[0.625-of-4-days-cut-2], [0.7-of-15-days-cut-10]
- OB3b: `1 failed, 103 passed` FAILED ...rounds_up[0.7-of-15-days-cut-10] (`progress_x 113.168... where done_part 0.7 gives no span`)
- BUILD: `104 passed, 117 deselected`
## Gate on wt/D2b
- progress_oracle `34 passed in 1.31s`; page_space `187 passed in 72.46s`; tripwire `22 passed`; ruff clean; format `1851 files already formatted`; mypy `no issues in 195`; bandit exit 0; 3.10 parse ok. No src change -> no REBUILD.
