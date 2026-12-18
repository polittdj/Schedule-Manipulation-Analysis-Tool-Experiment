# D2c-v2 RETURN — status FIX-NEEDED (test-only; no product defect found). Worktree $B/wt/D2c @ e3c2e81, never edited.

DEFECTS
1. NUMBERS left unpinned: the brief names "radius 0.16667, 8 per arc" as NUMBERS, but no test checks either one. My mutants V8 (`r = min(w, h) * 0.2` in `done_span_points`) and V10 (`_ARC_STEPS = 1`), each run with `pytest tests/reports/test_onepager_progress_exports.py`, both print `102 passed`. The cause: `test_done_span_points_stay_inside_the_bar` only checks that points are inside the bar, not that the outline follows its edge. The fix: also assert that every vertex and segment midpoint not on a clip edge lies on the bar's rounded-rect boundary within 0.01 pt. I ran that check (probes/boundary.py): on the build `worst 0.0072 bad 0`, V8 `bad 724`, V10 `bad 104`, V1 `bad 15`.
2. Minor survivor: V15 (PDF `clipped` pad = 0) still prints `102 passed`. It clips the span's white edge. Visual only; it goes to D2e/Pe.

WHAT I RAN (one process at a time)
- Red before green: the new file against HEAD's src printed `90 failed, 12 passed` (the 12 are the brief's PINS). The reds fail for the right reasons. Against the build: `102 passed`.
- LENS A (probes/readback.py, my own XML and inflated-stream parsers): TL, 2 windows, CMP, SLK, NEG, SSI-T and SSI-C give `bad 0`. Every span, mark, fill, x and z-order matches Placed and the hand values (3/7, 0.75, 0.5, 1.0). Also checked: summaries at 50 % and 100 % draw nothing, a k=0 part draws nothing, a same-day bar is whole or nothing, and a done point on the window's first day draws nothing. LANE_TONE equals daylight `--lane-K-done` (hues 1 and 2 checked by hand). LAW 1: no sentinel or Stage hit in any zip member or PDF byte, and no slack in any descr. Z: TL0, CMP0 and 54 Excel cases are byte-equal to HEAD.
- LENS B: 8 mutants. Red by name: V1, V4, V5, V14, V16. Survivors: V8, V10, V15. No existing test was edited. Tripwire record_2_2 `22 passed`. progress_layout 99. painters 100. Every must-hold file is green. pdf_export has 2 pdfdetach failures (environment-only). pyz has 2 lockstep failures: REBUILD NEEDED.
- py3.10 probe: OK. Gate: ruff, format, mypy and bandit are all clean.

UNVERIFIED: how LibreOffice and PowerPoint draw the custGeom span; the R-3 by-eye items.
