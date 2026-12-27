# D2p-fix-v2-r3 RETURN — FIXED (wt/D2p, test file only; no git writes)
EDIT tests/lodestar/test_lodestar_progress_browser.py: T2 gains a real bar `nearly31` "one day short of 31 years", 2000-01-01..2030-12-31: days 11322 (31x365 = 11315 + 8 leap days 2000..2028 = 11323, less 1), k = 11321, done_part 11321/11322 = 0.99991168 -> 0.999912, short share 0.000088 (literals in a `_NEAR` table beside the old `nearly`). T2 asserts done_part == literal, |(x1-px) - share*(x1-x0)| < 1e-6, 0 < x1-px < 0.1, and ONE mark in all 4 views.
Layout: x1-px = 0.07321 pt (hand 0.000088 x 831.93 = 0.07321).
IMPORT printed .../wt/D2p/src (green) and .../scratch/D2p-fix-v2-r3/mut/src (red).
RED (scratch/D2p-fix-v2-r3, runmut.sh):
- MG (px < x1-0.1): 4 failed, [nearly31-dark|bright|contrast|console], "one day short of 31 years: 0 marks"; 12 passed
- X17 (-0.5): 8 failed, nearly-* and nearly31-*
- Case-shape teeth: nearly31 moved to 2018 dates -> the gap assert goes red (0.1023).
GREEN wt/D2p whole file: 45 passed (41 + 4). ruff check and format --check clean.
Not run: mypy on the file; the wider suite.
