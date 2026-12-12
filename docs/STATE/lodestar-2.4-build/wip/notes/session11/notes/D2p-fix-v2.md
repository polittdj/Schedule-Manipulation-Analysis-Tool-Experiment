# D2p-fix-v2 notes (fixer of D2p-v2's one defect: MV9 survives T2)
- worktree wt/D2p HEAD 524351421257 (= 52435142) + D2p diff; scratch scratch/D2p-fix-v2/
- read: _COMMON-R2, LEAD-RULINGS-A176, A177 (R-1..R-26), brief G3/D2p.md, D2p-v2-RETURN, D2p-v2.md (MV9 lines)
- the defect: MV9 = delete `.lss-done-mark{fill:var(--bar-ink,var(--accent-contrast))}` -> mark falls to SVG default black;
  T2 runs in Bright only (`_served(browser)` default view) where the inside ink is #000 too.
- import proved: wt/D2p/src/schedule_forensics/__init__.py; mutant copy prints scratch/D2p-fix-v2/mv9/src/...
- DEFECT 1 RE-RUN (real): MV9 copy (cp -a of wt, rule `.lss-done-mark{fill:var(--bar-ink,var(--accent-contrast))}` deleted, diff 400d399)
  + the OLD test: `-k done_mark` "2 passed, 25 deselected in 3.88s" -> SURVIVES (confirmed).
- FIX (tests only, OWNED file): T2 `test_the_slide_paints_one_done_mark_per_bar_done_short_of_its_end` parametrized over VIEWS
  (dark, bright, contrast, console) and `_served(browser, view=view)`; docstring states why.
- RED (MV9 + new test): "4 failed, 4 passed" — FAILED [timeline-dark] [timeline-console] [compare-dark] [compare-console];
  printed "Wide in progress: mark in rgb(0, 0, 0), the bar's ink is rgb(7, 11, 17)" (Dark #070B11) and "... rgb(2, 17, 15)" (Console
  #02110F). bright/contrast pass under MV9: their inside ink is rgb(0,0,0) = SVG default (equivalent there, stated in docstring).
- RED on HEAD src (archive 52435142 + build tests): `-k done_mark` "8 failed" (no marks).
- GREEN worktree: progress file "33 passed in 16.91s" (was 27; +6 params).
- gate: ruff "All checks passed!"; format "1938 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.
  No src touched by this fix; no .js touched by this fix (node --check not needed).
- no other numbered defect in D2p-v2-RETURN (findings R-3 / tone table are records, not defects).
