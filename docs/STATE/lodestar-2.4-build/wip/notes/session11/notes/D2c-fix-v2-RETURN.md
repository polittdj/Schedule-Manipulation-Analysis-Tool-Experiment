# D2c-fix-v2 RETURN — status FIXED (test-only; src untouched). Worktree $B/wt/D2c @ e3c2e81 + builder's diff; notes $B/notes/D2c-fix-v2.md

DEFECT 1 (radius / 8-per-arc unpinned) — REAL. v2's probe re-run on build: `worst 0.0072 bad 0`. FIX: NEW
`test_done_span_points_follow_the_bars_rounded_edge[48 ids]` in tests/reports/test_onepager_progress_exports.py: RADIUS_F 0.16667 and
11.25-degree steps TYPED; every vertex off the clip ON a side (1e-9) or at exactly r and k*11.25 deg in a corner; chord midpoints
<= 0.01 pt; 28 interior arc steps on the unclipped outline. Build `48 passed`. Red by name (whole file): V8 r*0.2 `44 failed`,
V10 _ARC_STEPS 1 `32 failed`, V7 _ARC_STEPS 7 (my own; survives a 0.01 tolerance alone) `44 failed`.

DEFECT 2 (V15, PDF clip pad 0) — REFUTED as a defect, by raster (pdftoppm 2400 dpi, TL first bar): build vs V15 `pixels differing
5147`, `max channel delta 3` (of 255), only on the stroke's outer anti-aliased row, which the bar's own white 0.5 stroke already
paints. Same check's teeth: build vs VL (span line=None) `max channel delta 225`, `60873` pixels. No pad pin (implementation detail).
ADJACENT (verifier-1 finding 1, the same white edge, visible): NEW
`test_the_pdf_span_restrokes_the_bars_white_edge_on_the_bars_own_path[TL|CMP|SSI-T|SSI-C]`: build `4 passed`, VL `4 failed`, V15 `4 passed`.

Whole file: `154 passed in 10.19s` (was 102). Tripwire record_2_2 `22 passed`. Pins moved: none. Gate: ruff clean, format clean,
mypy "no issues found in 195 source files", bandit exit 0. Files changed: only tests/reports/test_onepager_progress_exports.py.
REBUILD NEEDED: unchanged from the builder (archive members pptx.py/pdf.py; I touched no archive member).
Renders: PDF rasters only (scratch/D2c-fix-v2/out), measured by script, not looked at by eye.
NUMBERS for stage E: radius 0.16667 and 8 per arc now pinned exactly. UNVERIFIED: PPTX span has no outline (R-3, by eye);
LibreOffice/PowerPoint drawing of custGeom.
