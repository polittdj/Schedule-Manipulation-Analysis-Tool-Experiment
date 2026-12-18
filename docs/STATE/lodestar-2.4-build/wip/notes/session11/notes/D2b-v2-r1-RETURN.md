# D2b-v2-r1 RETURN — FIX-NEEDED (two unpinned NUMBERS lines; every number holds)

wt/D2b untouched. Mutants: scratch/D2b-v2-r1/mut. Runner: probes/runB.sh (progress file + schedule cases, 100 tests).

DEFECTS
1. `progress_field`'s `0 < done_part <= 1` has no test at either bound. OB10 (`0 <=`) and OB10b (no `<= 1`) each print `100 passed`. probes/zero.py, S1 UID 1:
   - `done_part 0.0, progress_x x0`: build `['progress_field']`, OB10 `[]`. This is A176 defect B's zero-width span.
   - `1.5, x1`: build `['progress_field']`, OB10b `[]`.
   Fix: add twins.
2. L-16's half-up rounding is unpinned at a tie. OB3 (HALF_EVEN) and OB3b (`Decimal(part)`) each print `100 passed`. probes/tie.py, a hand item `0.7×15 d, cut 10`: the product draws it; build `[]`; OB3 and OB3b both `['progress_x']`. Only a hand-made record reaches this.

RAN
- Red: HEAD's oracle plus `Expect.summaries` `27 failed, 3 passed` (pins); HEAD's population `1 error`.
- Green: `30 passed`; page_space `187 passed`.
- LENS A (std-lib indep.py, integer µs, Fraction): 15 goldens, 9802 reader parts agree. 8860+8860 one-item Timeline/Compare layouts (1666 cut to nothing each): all `agree clean`. T3/C3: 0 mismatches.
- Layout mutants, every disagreement named:
  - LM1 (+1 pt): 29 red.
  - LM2 (strict): s3 first-day plus sliver.
  - LM3 (summary): summary_shaded on T3/C3.
  - LM4 (whole part ignored): s5.
  - LM5 (cut in points): the corner plus 8 cases.
- My oracle mutants:
  - Red: OB1, OB2, OB4, OB5, OB9, OB11, OB14, M3, M6.
  - Survivors: OB3/3b and OB10/10b. OB6 and OB7 are caught by `progress_x`.
- Must-hold files, each green: tripwire `22 passed`; deck `42+6 skip`; the 10 others.
- Diff is additions only; nothing skipped or loosened; no pin moved.
- Gate: ruff, format, mypy (195) and bandit are clean. Changed files parse on 3.10. No src change, so no REBUILD.

UNVERIFIED: browser users; proto.py; MS Project's day-rounding.
