# LX-FIX2 RETURN (fixer after verifier 2, lane X) — DONE; tests and test comments only; REBUILD NEEDED (from the lane's earlier src, not this fix)
FIXED (R-108's three; each reproduced first in a copy, scratch/LX-FIX2/):
- T-W1 (TEETH, LAW 1): W1a / W1b reproduced SURVIVING. NEW test `tests/web/test_workbook_marking_per_request.py::
  test_every_workbook_route_follows_post_settings`: the routes come from `app.routes` (endpoint closes over `_export_response`),
  cross-checked against the table's /export/ non-pptx paths, floor 41; golden pair + list + Compare pair + a question loaded;
  launch CUI -> POST /settings UNCLASSIFIED -> CLASSIFIED; every route, every sheet == the typed words. Green on T (24 s);
  RED BY NAME on W1a, W1b, W1c (only `trend` under-marks), B-V7, B-V11, and on the pristine 2c32671f source.
- T-X1 (TEETH, text): RV1's revert re-created (tour + lodestar/README; plus README.md): 10 + 49 passed. NEW
  `tests/reports/test_workbook_marking.py::test_the_shipped_sentences_say_the_workbook_follows_the_marking` (+ its mutation
  test): typed true sentences present (tour via `studio_config`, both READMEs) and no "Excel … always keep / fixed CUI". Red by
  name on each revert alone and on a false sentence appended.
- X3 (TEXT): `_OVERCLAIM`'s comment and the docstring of `test_no_lodestar_copy_says_the_marking_reaches_every_export` made true;
  no assert touched. NOTE: the rule's first reason (a fixed CUI Excel header) is gone; the rule is kept for the reason that remains.
NOT FIXED by ruling R-108: X2 (lane S's toast), J1 (carry-in join).
PINS MOVED: none. FILES: the three test files above.
GATE: ruff check 0; format --check 0 (2289); mypy 195 OK; bandit 0; 9 files one per run: 8 green; test_lodestar_pyz 2 lockstep reds (expected).
UNVERIFIED: real Excel; Windows.
lead_ruling_needed: none.
