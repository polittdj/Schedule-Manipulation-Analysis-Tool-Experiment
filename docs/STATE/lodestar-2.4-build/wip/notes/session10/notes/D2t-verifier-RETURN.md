# D2t verifier RETURN (A176, G1) — PASS

Tree `$B/wt/D2t` at cc165f5 (rev-parse checked). `import schedule_forensics` resolves to `$B/wt/D2t/src/schedule_forensics/__init__.py`. No git write was made in M or in the tree; the scratch worktrees `scratch/D2t/old` and `scratch/D2t/mut` were removed.

## 1. Every changed line was read
- `git diff --numstat`: lodestar_tokens.css 37/0, sf-themes.css 12/0, test_onepager_bar_ink.py 252/0. No line was removed and there are no untracked files.
- The diff carries 70 `-done` tokens (5 views x 6 + 4 themes x 10). Each is a literal uppercase `#RRGGBB`. Neither sheet contains `color-mix`.
- The patch sha256 is 68ee80e2…, which matches the builder's.

## 2. Built against the brief and the rulings
- BUILD 1 is built: the `:root` comment states the rule and D6's "2.83:1 in Bright", and each of the five LODESTAR blocks has its own `--viz-N-done`.
- BUILD 2 is built: all four POLARIS² themes have `--lane-K-done`, with one comment.
- BUILD 3 holds: the diff adds lines only.
- The test module has `done_tone` and a new `DONE` mapping, and `PROGRAMS` is unchanged. Tests 1-6 are present, as are the in-memory twins for tests 2, 4, 5 and 6.
- L-14 and operator Q3 ("Darker shade") are built as written and pinned in test 6.
- The rulings' new mutants (L-1, L-15) concern D2a only. None applies to D2t.
- Nothing is missing. There are two harmless extras: a test-4 twin, and one extra sentence in the sf-themes comment naming the operator's choice.

## 3. Independent checks (`scratch/D2t/probe/indep.py`)
This probe uses my own `Fraction` half-up arithmetic and only HEAD's resolver.
- Every one of the 70 sheet tones equals the rule ("sheet != my rule: []").
- All 9 views match the planner's lists.
- There are six exact .5 ties. Python's `round` differs on exactly four of them: dark-1 B 223, bright-3 B 249, print-3 B 249, apollo-7 G 171.
- 24 of 70 pairs can hold both a 3:1 separation and the 4.5 ink, which confirms test 4's docstring.
- D6's mix gives bright-5 at 2.827 (`probe/d6.py`).
- CONTRACT ruling 22 is quoted verbatim in the test comment.

## 4. Tests in the tree
- `test_onepager_bar_ink.py`: 91 passed in 0.41s.
- Per-view minimums: ink:tone 6.57 (jarvis), separation 1.067 (lodestar:contrast), mark 4.78 (daylight).
- Darker census: polaris:daylight [1, 3, 4, 7, 8, 9, 10]; every other view [].

## 5. Red on old
HEAD's sheets with the builder's test file give "79 failed, 12 passed in 1.86s": all 79 new tests fail (70 parametrised + 9) and the 12 old ones pass.

## 6. Mutants (scratch worktree with the patch applied; each restored afterwards)
| mutant | change | went red by name |
|---|---|---|
| M1 | polaris:jarvis-5 tone = its hue | test 4 `{'polaris:jarvis-5': 1.0}`; test 2 `[polaris:jarvis-5]` |
| M2 | lodestar:dark-4 mixed toward its ink, `#6E5AA6` | test 2 `[lodestar:dark-4]` first; test 3 `{'lodestar:dark-4': 3.45}` |
| M3 | dark-1 `#7AEADE` | "2 failed": of the 70 ids only test 2 `[lodestar:dark-1]`, plus the D6 twin |
| M4 (mine) | bright's `--viz-3-done` deleted | test 2 `[lodestar:bright-3]` |
| M5 (mine) | only the print block's viz-2 changed | test 2 `[lodestar:print-2]` and test 3 |
| M6 (mine) | lowercase hex | test 1 `('lodestar:dark', 6, '#ff9f9f')` |

## 7. Must-hold files and readers of the sheets (run one at a time)
| test file | result |
|---|---|
| target_and_theme | 22 passed |
| static_cache | 4 passed |
| home_shell | 10 passed |
| hud_layer | 16 passed |
| lodestar_launch | 5 passed |
| intake_manifest | 12 passed |
| lodestar_page_hygiene | 13 passed |
| audit_20260923_doc | 1 passed, 16 xfailed |
| audit_20260923_tst | 12 xfailed |
| lodestar_server | 197 passed |

`test_lodestar_pyz` gives "2 failed, 34 passed" (`test_committed_pyz_is_byte_identical_to_a_fresh_build`, `test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim`). The tree's pyz is HEAD's bytes (22e13190). After `build_lodestar.py` in the scratch copy it gives "36 passed". **REBUILD NEEDED.**

## 8. Gate
- `ruff check .`: "All checks passed!"
- `ruff format --check .`: "1814 files already formatted"
- `mypy src/`: "Success: no issues found in 195 source files"
- bandit: exit 0

## Not run (D2p's, G3)
- `tests/web/test_axis_titles_visual.py`
- `tests/lodestar/test_lodestar_frame_browser.py`

## Notes for the lead (not defects)
- The twin tests compare whole sets, so any other sheet defect also turns them red. This is coupling, not a weakness: the parametrised test still names the id.
- The builder used minimal copies for its mutants; I re-ran the mutants on a full worktree.
- **NUMBERS (stage E):** all 70 tones; the 1.05 and 3.0 floors; the darker census.
- **LAW 1:** none.
