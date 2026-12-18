# Pa-fix-v1-r1 RETURN (A177): STOPPED — the one defect is REAL and its fix is outside my OWNS
Worktree $B/wt/Pa @ e3c2e81; notes $B/notes/Pa-fix-v1-r1.md. Worktree untouched (diff md5 5502fe7b… start and end).

## Defect 1 (the words census control): REAL
- Re-run in the worktree, import proven under wt/Pa/src (load 1.13→1.11). It printed `1 failed, 110 passed in 28.03s`.
  - The failure: `FAILED …::test_the_census_sees_the_sheet_words_of_an_excel_session`, `:1265 AssertionError`, `Extra items in the right set:`.
  - `seen.charged` includes `'reports.onepager._timeline.draw'`.
- The failing name is the literal at line 1270, `"reports.onepager.build_layout.draw"`. It sits in the control test's `named >= {…}` set, not in TABLE.
- R-10 and the A177 OWNS grant Pa TABLE entries only. Neither S11-lead.md nor LEAD-RULINGS-A177 grants this literal, so I did not edit it.
- No honest product-side fix: a revived `build_layout.draw` closure would shape the product to a test literal (R-10's spirit).
- **Proof that the requested change is enough.** In a scratch copy at $S/lit (import proven), the one-line change 1270 `build_layout.draw` → `_timeline.draw` printed `111 passed in 29.20s`. The red twin is the worktree as it stands: `1 failed, 110 passed`.

**OWNS-CHANGE REQUESTED:** tests/lodestar/test_lodestar_schedule_words.py, control literal at :1270, because of `Extra items in the right set: 'reports.onepager.build_layout.draw'`. It should read `'reports.onepager._timeline.draw'`.

## Stale prose for the lead (not asserted, outside TABLE)
- Docstrings at :417 and :1160 still name `build_layout.draw`.
- The LIST_WORDS value at :2486 names `build_compare_layout.scene`, which is now `_compare.scene`. Only the keys of LIST_WORDS are read.

## Not re-run
- Nothing changed, so Pa-v1-r1's lines stand: layout `23 passed`, deck `3 failed, 45 passed` (R-1's three), record_2_2 `22 passed`, and the gate clean.
- pyz: REBUILD NEEDED (2 lockstep reds, as before).

## For stage E (NUMBERS / LAW 1)
Unchanged from Pa-fix-v1 and Pa-r2: the K-slides sentence, the ladder pin, deck_lanes, the 3 s / 10 s bounds.
