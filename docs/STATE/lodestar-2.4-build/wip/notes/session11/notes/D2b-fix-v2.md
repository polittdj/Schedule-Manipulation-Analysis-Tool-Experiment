# D2b-fix-v2 notes (fixer of D2b, v2 RETURN's three defects) — A177 G2
- worktree $B/wt/D2b at e3c2e81 (rev-parse checked). Owned files only: tests/reports/test_onepager_progress_oracle.py (the twins go here).
- Defects (v2 RETURN): 1 PROGRESS_TOL unpinned (O1), 2 whole-bar `==` unpinned (O2), 3 slack_legend `.strip()` unpinned (O4).
- import proven: .../wt/D2b/src/schedule_forensics/__init__.py
- RE-RUN first (scratch copy $B/scratch/D2b-fix-v2/t, runner mut.py): none/O1/O2/O4 each `26 passed in ~1.1s` -> all three defects REAL.
- Added to tests/reports/test_onepager_progress_oracle.py (owned): 
  test_progress_x_a_span_off_by_more_than_a_millionth_of_a_point_is_named (S1 UID1, hand want 219.354758; +-1e-5 named, +5e-7 clean)
  test_progress_x_a_whole_bar_a_billionth_short_of_its_end_is_named[s5-complete-relocated-1 / s1-data-date-3-1-4] (x1-1e-9 named)
  test_slack_legend_an_entry_naming_only_spaces_is_named (name "   " passes the test's own regex copy; named slack_legend)
- RED (mutants, scratch): O1 tol 1/100 `1 failed, 29 passed` red: ..._millionth_... (assert set() == {'progress_x'});
  O1b tol 1e-7 `1 failed, 29 passed` same test (assert {'progress_x'} == set(), the +5e-7 half);
  O2 drop `==` `2 failed, 28 passed` both params of ..._a_billionth_short_...; O4 drop strip `1 failed, 29 passed` ..._only_spaces_...
- GREEN worktree: progress `30 passed in 1.17s`; page_space `187 passed in 70.74s`; ruff clean; format `1851 files already formatted`;
  mypy `no issues found in 195`; bandit exit 0. No src change, no oracle change, no rebuild.
