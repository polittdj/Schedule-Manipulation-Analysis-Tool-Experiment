# D2p-fix-v2 RETURN (fixer of D2p-v2), wt/D2p @ 52435142 + D2p diff. uptime 04:54, load 1.8
STATUS: FIXED (the one numbered defect).

DEFECT 1 (MV9 survives T2) — REAL, re-run first: a cp -a copy of wt/D2p with `.lss-done-mark{fill:var(--bar-ink,var(--accent-contrast))}`
deleted (diff "400d399"), old test `-k done_mark`: "2 passed" (survives).
FIX (tests only, owned file `tests/lodestar/test_lodestar_progress_browser.py`): T2
`test_the_slide_paints_one_done_mark_per_bar_done_short_of_its_end` now runs in every view (`@parametrize("view", VIEWS)`,
`_served(browser, view=view)`); docstring says why.
RED/GREEN:
- MV9 + new T2: "4 failed, 4 passed" — red by name [timeline-dark], [timeline-console], [compare-dark], [compare-console]:
  "Wide in progress: mark in rgb(0, 0, 0), the bar's ink is rgb(7, 11, 17)" (Dark --viz-N-contrast = #070B11) and
  "... rgb(2, 17, 15)" (Console #02110F). Bright / High contrast stay green under MV9: their inside ink IS rgb(0,0,0), SVG's default
  fill — MV9 is equivalent there (stated).
- HEAD src (archive 52435142) + new test: "8 failed" (no marks).
- worktree: progress file "33 passed in 16.91s" (27 -> 33: six new params).
Expected values: the view's own resolved `--viz-N-contrast` token (probe rect), independent of the mark's CSS rule.

GATE: ruff "All checks passed!"; format "1938 files already formatted"; mypy "no issues found in 195"; bandit exit 0. No src or
.js changed by this fix. Files changed by this fix: test_lodestar_progress_browser.py only. REBUILD NEEDED stays (D2p's
lodestar_slide.js / lodestar_studio.css), unchanged by this fix.
Mutants: 1 (MV9, scratch/D2p-fix-v2/mv9). OWNS-CHANGE: none.
NUMBERS / LAW 1 for stage E: the mark's ink == `--viz-N-contrast` in all four views (Dark rgb(7,11,17), Console rgb(2,17,15),
Bright / High contrast rgb(0,0,0)); D2p-v2's whole NUMBERS / LAW 1 list stands unchanged.
UNVERIFIED: paper print (as D2p-v2).
