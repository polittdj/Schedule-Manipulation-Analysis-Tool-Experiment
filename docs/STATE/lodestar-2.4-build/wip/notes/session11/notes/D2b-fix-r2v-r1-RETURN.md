# D2b-fix-r2v-r1 RETURN — FIXED (the one numbered defect was real; tests only; no src, no REBUILD)

Re-run first: scratch `$B/scratch/D2b-fix-r2v-r1/{base,m6}`. base = archive e3c2e81 plus wt/D2b's 7 files. m6 = base without `del left[named]` in `page_space_oracle._expect_faults`. Imports printed under each copy.
- `probes/surv.py` (two Logistics·Test rows, none drawn, ONE left_off entry): base `["item_missing [expect] 'Test' of 'Logistics': not drawn, not named"]`, m6 `[]`.
- m6 passed the R-7 tests: `11 passed, 12 deselected`. Defect 1 is REAL.

Built (one addition to `tests/reports/test_deck_oracle_rules.py`): `test_one_left_off_entry_names_one_row_never_both_namesakes`.
- One entry: exactly that item_missing. Worked by hand: 2 asked - 0 drawn - 1 named = 1.
- Two entries: `[]` (2 - 0 - 2 = 0).

Red/green:
- m6: `FAILED …::test_one_left_off_entry_names_one_row_never_both_namesakes`, `1 failed, 11 passed, 12 deselected`.
- base: `12 passed, 12 deselected`.

Gate (wt/D2b):
- rules: `24 passed in 143.80s` (was 23).
- tripwire record_2_2: `22 passed`.
- ruff clean; format `1852 files already formatted`; mypy `no issues found in 195`; bandit exit 0; py3.10 parses.
- No other file touched (diff --stat unchanged). No pin moved.

Not numbered defects, so not acted on: m13 (the carry-in's compare-pair test catches it), m4 (d.14 still names the deck), m12 (equivalent on every caller).

NUMBERS / LAW 1: none new.
UNVERIFIED: the d2b family (R-1 join); browser users.
Notes: `$B/notes/D2b-fix-r2v-r1.md`.
