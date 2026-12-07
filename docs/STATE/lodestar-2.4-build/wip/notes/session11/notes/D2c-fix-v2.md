# D2c-fix-v2 notes (fixer of D2c-v2-RETURN defects 1, 2). Worktree $B/wt/D2c @ e3c2e81 (+ D2c builder's uncommitted diff).
- Import proven: `/tmp/.../build/wt/D2c/src/schedule_forensics/__init__.py`.
- Re-run defect 1 probe (v2's boundary.py) on build: `worst 0.0072 bad 0`.
- PDF bar painted `prst="roundRect", line=_WHITE` (default 0.5) in both pdf slides -> V15 (pad 0) may be an EQUIVALENT mutant: the clipped outer half of the span's re-stroke lies on the bar's own outer stroke half. To be settled by rasterising (pdftoppm present).
- DEFECT 2 (V15, PDF clip pad 0) re-run by RASTER (pdftoppm, probes/raster.py + pixdiff.py + where.py, out/): build vs V15
  `TL-crop (2400 dpi) pixels differing 5147`, `max channel delta 3 hist(/32) {0: 5147}`, rows only y 114.83-114.98 / 142.40-142.55 pt
  (bar 115.09..142.29: the stroke's OUTER anti-aliased row, which the bar's own white 0.5 stroke already paints). TEETH of the same
  check: build vs VL (span line=None) `max channel delta 225`, `pixels differing 60873`. => V15 is an equivalent mutant to the eye
  (<= 3/255): defect 2 REFUTED as a defect; no pad pin (it would pin an implementation detail). The span's re-STROKE (VL) is visible
  and unpinned (verifier-1's finding 1): pin it by a stream test (adjacent, not defect 2).
- DEFECT 1 re-run: v2 probe boundary.py on build `worst 0.0072 bad 0` (stands as described). FIX (test only):
  NEW `test_done_span_points_follow_the_bars_rounded_edge[48 ids]` (RADIUS_F / ARC_STEP_DEG typed; vertices on sides 1e-9, corner
  vertices at exactly r and k*11.25 deg, chord midpoints <= 0.01 pt, 28 interior steps on the unclipped outline).
  `pytest … -k follow_the_bars_rounded_edge`: build `48 passed`; V8 (r*0.2) `44 failed, 4 passed`; V10 (_ARC_STEPS 1)
  `32 failed, 16 passed`; V7 (_ARC_STEPS 7, my own, survives a 0.01 tolerance alone) `44 failed, 4 passed`.
- ADJACENT (verifier-1 finding 1, the span's white edge): NEW `test_the_pdf_span_restrokes_the_bars_white_edge_on_the_bars_own_path
  [TL|CMP|SSI-T|SSI-C]`: build `4 passed`; VL (span line=None) `4 failed`; V15 (pad 0) `4 passed` (deliberately not pinned).
- IN PROGRESS: whole file + gate.
- DONE. Whole file on build `154 passed in 10.19s` (was 102). Mutants, whole file, red BY NAME: V8 `44 failed` (all
  follow_the_bars_rounded_edge), V10 `32 failed` (same), V7 `44 failed`, VL `4 failed` (all restrokes_…), V15 `154 passed` (refuted).
- Gate: ruff `All checks passed!` (fixed B905/RUF007 with itertools.pairwise), format `1851 files already formatted`, mypy
  `no issues found in 195 source files`, bandit exit 0. Tripwire record_2_2 `22 passed`. src/ NOT touched by me (diff stat unchanged).
