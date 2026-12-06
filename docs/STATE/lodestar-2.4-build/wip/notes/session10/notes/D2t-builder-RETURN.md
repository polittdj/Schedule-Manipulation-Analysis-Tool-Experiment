# D2t builder RETURN (A176, G1) — DONE

Tree `$B/wt/D2t` at `cc165f5` (detached, checked). The import resolves to `$B/wt/D2t/src/schedule_forensics/__init__.py` (checked). No commit, push or branch was made. The diff is saved at `$B/scratch/D2t/D2t.diff` (sha256 68ee80e2…).

## Built
- `lodestar_tokens.css`: `--viz-N-done` (N 1..6) as literal `#RRGGBB` values in `:root` (with the rule comment), `[data-theme="bright"]`, `"contrast"`, `"console"`, and the `@media print` block. That is 37 lines added and 0 removed. Contrast and console override their hues, so each gets its own tones.
- `sf-themes.css`: `--lane-K-done` (K 1..10) in all four `html[data-theme=…]` blocks, plus one comment in the header. That is 12 lines added and 0 removed. Neither sheet has any `color-mix`.
- `tests/web/test_onepager_bar_ink.py` (252 lines added, 0 removed; `PROGRAMS` is unchanged):
  - New names: `DONE`, `SEPARATION=1.05`, `MARK=3.0`, `done_tone` (THE RULE in integer half-up), `done_rows`, `not_the_rule`, `short_inks`, `unseen_marks`, `darker_tones`, `PAIRS`, `DARKER_IN_DAYLIGHT`.
  - Tests 1-6 from the brief: `test_the_sheets_carry_a_done_tone_for_every_hue_of_every_view`, `test_each_done_tone_is_the_rule_applied_to_its_hue_and_ink[<view>-<n>]` (70 ids), `test_every_text_inside_a_bar_reaches_4_5_to_1_on_its_done_tone_too`, `test_the_done_tone_is_told_apart_from_its_bar`, `test_the_done_mark_is_seen_against_its_bar_and_its_tone`, `test_which_done_tones_are_lighter_than_their_bar`.
  - Four in-memory twins, each built by string replacement on the sheet text:
    - D6's mix on Bright hue 5 → named `lodestar:bright-5`, ink 2.82:1
    - tone set equal to its hue → named `polaris:console-4`
    - tone set equal to its ink → named `lodestar:dark-2`
    - daylight lane 1 moved toward white → it drops out of the darker census, and its white ink falls under 4.5

## Red / green
- RED: the final test file run against the HEAD sheets (copy at `$B/scratch/D2t/head`): `python -u -m pytest tests/web/test_onepager_bar_ink.py -q -p no:cacheprovider` → "79 failed, 12 passed in 1.32s". The 12 old tests pass; every new test fails (KeyError: no token).
- GREEN in the worktree: "91 passed in 0.50s".

## Mutants
Each was one line in a copy of the sheets plus the test file, under `$B/scratch/D2t/m1..m3`:
- **M1:** contrast-3 tone set to its hue `#86B9FF` → "4 failed, 87 passed". Test 4 failed with `{'lodestar:contrast-3': 1.0}`. Test 2 failed on `[lodestar:contrast-3]`. The D6 twin and test 6 also failed (both compare whole sets).
- **M2:** bright-5 moved toward its ink `#125A33` → "5 failed, 86 passed". Test 2 `[lodestar:bright-5]` failed first in collection order, then tests 3 and 5, the ink twin and test 6.
- **M3:** dark-1 set to `#7AEADE` (Python `round`'s blue 222) → "2 failed, 89 passed". Of the 70 test-2 ids only `[lodestar:dark-1]` failed; the D6 twin also failed.

## Tones as built (from the sheets, each equal to the rule; the planner's lists match exactly)

| view | tones |
|---|---|
| lodestar:dark | #7AEADF #FFDD95 #9FC2FF #C7B4FF #85E4B0 #FF9F9F |
| lodestar:bright = print | #62C0B9 #E1B66D #87AFF9 #B39CF5 #6BB48D #F48585 |
| lodestar:contrast | #8DF3EB #FFE28B #B0D2FF #DCD0FF #94FFC0 #FFA9A9 |
| lodestar:console | #82F0E4 #FFDD95 #A1CCFF #DCD0FF #8BF0BD #FFA1A1 |
| polaris:console | #94BFF5 #F5B789 #97D7A9 #CEB1F0 #EFD889 #88D9D9 #EC9DB3 #BFD194 #ACC5EB #DCC1A2 |
| polaris:daylight | #1E3C64 #D99464 #26512C #502967 #D1B060 #6DB3B3 #682133 #37461F #30486B #5B472E |
| polaris:apollo | #9EC6FF #FFC194 #A1E0B3 #D8BFFF #FFE295 #94E3E3 #FFABBF #CCDE9E #B9D0F5 #E6CCAF |
| polaris:jarvis | #8DE1FF #FFCE94 #97EDC2 #DBB4FF #FFEB9C #94EDED #FFB6CC #D1EB9E #B4DBFF #EBD6B6 |

Per view, the lowest value of each measure (printed by the tests with `-rP`):

| view | ink on tone | bar vs tone | done mark | darker hues |
|---|---|---|---|---|
| lodestar:dark | 10.06 | 1.149 | 7.11 | none |
| lodestar:bright | 8.54 | 1.462 | 4.85 | none |
| lodestar:contrast | 11.50 | **1.067** | 8.37 | none |
| lodestar:console | 9.97 | 1.132 | 7.07 | none |
| lodestar:print | 8.54 | 1.462 | 4.85 | none |
| polaris:console | 8.74 | 1.211 | 5.73 | none |
| polaris:daylight | 8.37 | 1.564 | **4.78** | 1, 3, 4, 7, 8, 9, 10 |
| polaris:apollo | 10.87 | 1.125 | 7.89 | none |
| polaris:jarvis | **6.57** | 1.094 | 5.17 | none |

The tie channels as built use half-up: dark-1 B=223, bright-3 B=249, print-3 B=249, apollo-7 G=171.

## Other tests and the gate
- Every must-hold file passed, one run at a time:

| test file | result |
|---|---|
| test_target_and_theme | 22 passed |
| test_static_cache | 4 passed |
| test_home_shell | 10 passed |
| test_hud_layer | 16 passed |
| test_lodestar_launch | 5 passed |
| test_intake_manifest | 12 passed |
| test_lodestar_server | 197 passed |
| test_lodestar_page_hygiene (extra) | 13 passed |
| test_accessibility (extra) | 12 passed |

- `test_lodestar_pyz`:
  - Before a rebuild: "2 failed, 34 passed" (`test_committed_pyz_is_byte_identical_to_a_fresh_build`, `test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim`).
  - After `build_lodestar.py` in my tree: "36 passed".
  - I then put the pyz back to HEAD's bytes (`git show HEAD:… >`, sha 22e13190…).
  - **REBUILD NEEDED** (`lodestar_tokens.css` is in the archive).
- The gate: `ruff check .` → "All checks passed!"; `ruff format --check .` → "1814 files already formatted"; `mypy src/` → "Success: no issues found in 195 source files"; bandit exit 0.
- I did not run D2p's browser readers: `tests/web/test_axis_titles_visual.py` and `tests/lodestar/test_lodestar_frame_browser.py`.

## What my QC-3 checks found
- Items 1, 3, 4 and 5 held.
- Item 2 held for every HUE but not for every INK: polaris:jarvis's 10 inks are `rgba(7,25,40,.80)`, which is translucent. The rule handles this because it picks the pole with `_over`, and the brief's STOP applies only to a translucent hue, so I did not stop.
- There are SIX exact `.5` ties. Python's `round` differs from half-up on exactly the four the brief names. The other two (contrast-3 G=210, daylight-10 B=46) come out the same either way.
- D6's "2.83:1 in Bright" is confirmed: an unrounded 35 % mix on Bright's green gives 2.827. Written as an integer literal it gives 2.82, which is the value the twin pins.
- My own probe (`claims.py`) finds that only 24 of the 70 pairs could keep both 3:1 bar-vs-tone and the 4.5 ink. plan9's "35 of 80" counts a different set of pairs, so I did not reuse it. Test 4's docstring cites 24/70.

## Not built
- I did not build the two daylight alternatives the brief rules out, (b) and (c).
- I deviated on mutant setup: the brief asks for a `cp -r` of the tree. I used minimal copies instead, holding just the test file and the two sheets, because that test reads only those files.

## For the lead
- **NUMBERS lines (stage E):** every tone above; the 1.05 floor and the 3.0 floor; the darker census, which is `polaris:daylight` 1, 3, 4, 7, 8, 9, 10 and none in every other view (operator Q3: darker shade, L-14).
- **LAW 1 lines:** none.
