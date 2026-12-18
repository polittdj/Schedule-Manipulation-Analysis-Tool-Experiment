# D2b-v2 RETURN — status FIX-NEEDED (small: three missing twins; the numbers themselves hold)

DEFECTS. Each is a NUMBERS or LAW 1 line that no test can fail on. Mutants in `scratch/D2b-v2/mt` via `python mut.py <name>`:
1. The `progress_x` tolerance of 1e-6 pt is pinned by no test. `O1 PROGRESS_TOL=1/100`: `119 passed`. The closest twin is `floor twin off by 0.408` pt. Fix: S1 UID 1 at `progress_x+1e-5` is named (`{'progress_x'}`, silent under O1), and `+5e-7` is clean.
2. The rule that a whole bar ends EXACTLY at x1 (`==`) is pinned by no test. `O2` (drops the `==`): `119 passed`. Fix: S5 at `x1-1e-9` gives `{'progress_x'}` (silent under O2).
3. The non-blank check on `slack_legend` (LAW 1, `.strip()`) is pinned by no test. The twin's two-space name fails the regex anyway, so `O4` (drops `.strip()`) gives `119 passed`. Fix: a three-space name gives `{'slack_legend'}` (silent under O4).

WHAT I RAN:
- Red/green, one pytest per run:
  - HEAD oracle with the new tests: progress file `25 failed, 1 passed`; page-space `-k schedule` `63 failed`.
  - Build: progress `26 passed`; page-space `187 passed in 75.69s` (HEAD: 923 lines → 1038 now).
- LENS A: my own independent derivation (raw XML, Fraction, integer µs; no product rule) gave `BAD 0`:
  - every task of 25 goldens plus the SSI pair: `doc-items 9988`, `with-part 3207`;
  - `layouts 19082`, `items 20140` (2512 cut to nothing), plus 75 hand parts across 31 cases.
- Layout mutants, red by name:
  - L1 (off by 1 pt): 27 red.
  - L2 (strict `>`): `is_clean[s3-k-2-of-3-on-the-first-day-*]`.
  - L3 (summary shaded): `summary_shaded` on s1, c1 and SSI (13).
  - L4a/L4b (part 1.0 ignored): `is_clean[s5-complete-relocated]`.
  - L5 (cut decided in points): the hand corner and six s3 first-day cases.
- My oracle mutants:
  - Red: O3, O5, O6, O7, O8, O9, O12, O13, O14.
  - Survivors: O1, O2, O4 (the defects above), O10 (other kinds catch it) and O11 (equivalent).
- LAW-1 teeth: red by `S1<b>&"'` alone. Parts off by one k: hand_worked[s1×2].
- Must-hold files: tripwire `22 passed`; deck `42 passed, 6 skipped`; date_run_rules 52; date_runs 92+1 env-skip; painters 100; legend_caption 31; label_drop 25; label_ghost 32; layout_rules 36; log_counts 13; progress_layout 99.
- Gate: ruff clean; format `1851`; mypy `no issues in 195`; bandit exit 0.
- Python 3.10: parse and probe OK. No archive module changed, so no rebuild is needed.
- No assertion was removed, no skip added, no pin moved.

FOR THE LEAD:
- L6 and L7 (`_done_part` with days taken from the instants, or float rounding) survive both D2b and the real files: only D2a's hand cases can catch them.
- R-1 carry-in hazard confirmed: `deck_population.py:641` reads `schedule_cases`.

UNVERIFIED: browser users; `proto.py` not re-run; MS Project's day rounding (L-15).
