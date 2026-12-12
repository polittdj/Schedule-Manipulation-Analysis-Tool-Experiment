# JOIN-fix-v-r1 RETURN (A177, G2 JOIN fixer): FIXED

Grant: R-16 amends R-15 for the JOIN's fixers. I changed tests only, no src (`diff -rq src` against the pre copy shows it identical).

DEFECT 1 (c3-ssi-compare-window, 20 slide_pair faults): REAL, now FIXED.
- Re-run on a scratch copy of the joined tree: "slide_pair faults 20", "missing CURRENT wholly outside 8; missing PRIOR wholly outside 12; touching 0".
- `tests/reports/deck_oracle.py`:
  - `DeckExpect` gets two new fields, last, with defaults: `window` (the case's input window) and `sides` (each matched row's prior and current `(start, finish, milestone)`).
  - New `_admitted`: a side counts as drawn if its dates touch the window, inclusive days. A milestone counts at its finish.
  - `_d19_slide_pair` now asks only for the sides the window admits. With no window or no entry, it asks for both sides, as before.
- `tests/reports/deck_population.py`:
  - `_read_file` now also returns the Milestone flag.
  - New `_sides`.
  - `deck_expect` fills `window` and `sides` for d2b cases.
- QC-3 checks, all of which survived:
  - Only the d2b cases carry a window (timeline 10, compare 9).
  - The per-side read matches the product's on all 885 rows checked (0 disagree).
  - On every moved row, a side is drawn exactly when it touches the window: prior 629 / 12, current 633 / 8, with no exceptions.
- RED on the pre copy: `test_every_schedule_…` "1 of 64 decks fail: {'slide_pair': 20}". GREEN: the whole deck test passes.
- Five twins in `test_deck_oracle_rules.py`, with the date arithmetic in their docstrings. Four mutants, one over the cap, because R-16 names four claims. Each goes red by name:
  - blind: day_before and milestone_side
  - t0t1 (the JOIN's earlier proposal): day_before and milestone_side
  - edge: first_day
  - ms: milestone_side

R-16's m2twin: already present (from JOIN-fix-v) and green.

MUST-HOLD (wt/G2, one pytest at a time):
- deck WHOLE: "48 passed" (0 skipped)
- deck_layout 23, rules 34, page_space 203, progress_oracle 34, exports 167, painters 100
- words "111 passed", record_2_2 "22 passed"

Gate: ruff and format clean. REBUILD NEEDED stands for Pa and D2c's src.

For the lead: `DeckExpect` grew two fields, which R-16's "window threaded" implies. NUMBERS: none new.
