# D2b-fix-v2 RETURN — status FIXED (3 of 3 defects real, 3 fixed; tests only)

RE-RUN FIRST. Scratch copy `$B/scratch/D2b-fix-v2/t`, runner `mut.py`. On the unchanged worktree, mutants none, O1, O2 and O4 each read `26 passed`, so all three defects are real. None was refuted.

BUILT. All new tests are in `tests/reports/test_onepager_progress_oracle.py` (an owned file). No oracle change, no `src/` change.
1. `test_progress_x_a_span_off_by_more_than_a_millionth_of_a_point_is_named` (S1 UID 1). The expected end is worked by hand: 138.838710 + 0.428571 × 187.870968 = 219.354758. A span 1e-5 pt past or short of it is named `{'progress_x'}`. A span 5e-7 pt past it is clean.
2. `test_progress_x_a_whole_bar_a_billionth_short_of_its_end_is_named[s5-complete-relocated-1 / s1-data-date-3-1-4]`: setting `x1 − 1e-9` gives `{'progress_x'}`.
3. `test_slack_legend_an_entry_naming_only_spaces_is_named`: a name of three spaces passes the test's own copy of the regex, then gives `{'slack_legend'}`.

RED (a mutated scratch copy of the oracle) → GREEN (the worktree):
- O1, tolerance 1/100: `1 failed, 29 passed`. Red: test 1 (`assert set() == {'progress_x'}`).
- O1b, tolerance 1e-7: `1 failed, 29 passed`. Red: test 1's 5e-7 half (`assert {'progress_x'} == set()`). The tolerance is now pinned from both sides.
- O2, `==` dropped: `2 failed, 28 passed`. Red: both parameters of test 2.
- O4, `.strip()` dropped: `1 failed, 29 passed`. Red: test 3.
- Worktree: progress file `30 passed in 1.17s`.

GATE. `test_onepager_page_space.py` `187 passed in 70.74s` (unchanged). ruff clean. Format `1851 files already formatted`. mypy `no issues found in 195`. bandit exit 0. No pin moved, nothing skipped or loosened. No `src/` change and no archive module touched, so NO REBUILD NEEDED. The tripwire was not re-run: no layout, exporter or record was touched.

NUMBERS / LAW 1 FOR STAGE E: the 1e-6-pt tolerance (both sides), exact `== x1` at part 1, and the hand value 219.354758 (NUMBERS). The `slack_legend` non-blank check (LAW 1).

UNVERIFIED: browser users and `proto.py`, as in v2.
