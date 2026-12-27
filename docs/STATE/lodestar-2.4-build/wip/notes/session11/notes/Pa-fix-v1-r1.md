# Pa-fix-v1-r1 notes (A177, G2 round 2 fixer for Pa after Pa-v1-r1)
Worktree $B/wt/Pa @ e3c2e81acdb3383ee8969e3be67e1aa71640152a (printed). Diff md5 at start 5502fe7b0a109619b837cafdbf756709 (= Pa-v1-r1's).
Scratch $B/scratch/Pa-fix-v1-r1/.
Defects in Pa-v1-r1-RETURN: ONE numbered: (1) words census control literal set names reports.onepager.build_layout.draw (outside TABLE).
Lead notes S11-lead.md + LEAD-RULINGS-A177: no grant of that literal (R-10 = TABLE entries ONLY).
## Log
- 14:11 import proven: wt/Pa/src/schedule_forensics/__init__.py.
- Defect 1 RE-RUN in the worktree (uptime load 1.13 -> 1.11): `1 failed, 110 passed in 28.03s`,
  `FAILED ...::test_the_census_sees_the_sheet_words_of_an_excel_session`, `:1265 AssertionError`, `Extra items in the right set:`;
  `seen.charged` printed holds `'reports.onepager._timeline.draw'`. REAL.
- The literal (`named >= {...}` at :1265-1276, line 1270 `"reports.onepager.build_layout.draw"`) is inside the control test's body,
  NOT in TABLE (TABLE ends ~:1110). R-10 / A177 OWNS: TABLE entries ONLY. No grant in S11-lead.md or LEAD-RULINGS-A177. NOT EDITED.
- No honest product-side fix: restoring a `build_layout.draw` closure only to satisfy a qualname literal = shaping product to a test
  (R-10: "No entry is typed just to pass"); the deck shares `_timeline.draw` by design (GA-Pa-04).
- PROOF the requested change suffices (scratch copy $S/lit = cp -r wt src tests pyproject.toml; import proven under lit/src):
  one line 1270 `build_layout.draw` -> `_timeline.draw` (diff printed: `1270c1270`) -> `111 passed in 29.20s`.
  Red twin = the worktree as is (`build_layout.draw`, a name the census no longer charges): `1 failed, 110 passed`.
- Stale prose (not asserted, outside TABLE, for the lead): docstrings :417 (``reports.onepager.build_layout.draw``), :1160
  (``build_layout.draw``); LIST_WORDS value :2486 "build_compare_layout.scene" (now `_compare.scene`; values are not read — only keys).
- Worktree untouched by me: diff md5 at end 5502fe7b0a109619b837cafdbf756709 (same as start).
- OWNS-CHANGE REQUESTED: tests/lodestar/test_lodestar_schedule_words.py (control literal :1270, outside TABLE) because
  `Extra items in the right set:` ... 'reports.onepager.build_layout.draw' -> should read 'reports.onepager._timeline.draw'.
- DONE. RETURN written.
