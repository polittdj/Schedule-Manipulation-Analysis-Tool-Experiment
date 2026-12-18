# D2a fix 2, verifier round 1 (v1): RETURN

VERDICT: FIX-NEEDED, for TESTS ONLY. The src follows L-15a and L-16 word for word and gives the right answer on every
probe. Two of my three mutants on the new L-16 line survive every D2a test file.
Notes: $B/notes/D2a-fix2-v1.md. Scratch: $B/scratch/D2a-fix2/v1. wt/D2a not edited (diff sha256 cce78cf4...cf07b, start = end).
Import proof on every run: `IMPORT .../v1/<tree|pre|mut/NAME>/src/schedule_forensics/__init__.py`.

## Checked and right
- `_done_part`: microseconds by `// dt.timedelta(microseconds=1)`; `k >= days -> 1.0`; `part if part > 0 else None`.
  `shade_shows`: only its last line changed, to L-16's line. Docstrings say so. The nit is fixed.
- Lens A on the fixed tree: zerodiv `document OK ... ('2', 50.0, 1.0)`; zero_part `done_part None`, 11-cell row, all four doors
  `restored`; edges all right (sub-second bar 1.0, ".9 s" tie 1.0, 7,000-year k=1 None). Pre-fix copy reproduces both defects.
- Lens B: MJ 1.0, MB `None legend False`, MU None; edge.py k=2 and k=1 of 3 on the first day: `None legend=False`.
- MY OWN Fraction/microsecond oracle (no product import), every task of all 11 golden files plus document() items:
  `TOTAL MISMATCHES 0`. Teeth: 838 / 1052 / 14 under three in-memory mutants.
- New tests: every literal checked by hand (den 500000 us, k 36001/1/0; 172801 s tie; 2,560,350 days; 0.666667 / 0.333333 / 0.5).
  Pre-fix src: `10 failed, 142 passed`, red by name as the docstrings say. Fixed: `152 passed`.
- Fixer's 8 mutants red by name: int(total_seconds) 3, no `part > 0` 5, float compare 2, MB 7, MC 1, MJ 1, MU 1, MK 1.
  Mine: `// timedelta(seconds=1)` 3 red.
- Files: progress_layout 90, done_part 62, deck_fallback 28, schedule_model 6, window 15, payload_schedule 94, record_2_2 22,
  date_runs `92 passed, 1 skipped`. Gate: ruff 0, format 0, mypy "no issues in 195", bandit 0.
- Python 3.10.20 (uvicorn STUBBED: web package replaced by a bare module with the web __path__): `BAD 0` on 20 cases.

## The gaps (each proved by probes/gap.py)
1. `int(part * days)` (the + 0.5 dropped): `409 passed, 1 skipped` on all D2a files. Product difference: 6-day bar 3/2-3/8,
   Stop 3/4 08:00 (k 2, part 0.333333, x6 = 1.999998), window from 3/3: tree `progress_x 126.10 legend True`, mutant
   `None legend False`. Real files reach it: 58 (LTF) / 39 (LTF2) in-progress items have part*days below k. Every new
   shown case uses a part that rounds UP or is exact. Add this case (Timeline and Compare).
2. `round(part * days)` (half-even): `409 passed, 1 skipped`. Hand-built part 0.5 on a 5-day bar, cut 2: tree
   `progress_x 119.17 legend True`, mutant `None legend False`. L-16's "nearest whole day, half up" is unpinned (hand-made
   records only). Add this case.

Fixer's RETURN (read last) matches my counts. Its note stands: the test's census oracle uses whole seconds; no golden file
has a fraction (my census: `fraction 0`). Memory: none used.
