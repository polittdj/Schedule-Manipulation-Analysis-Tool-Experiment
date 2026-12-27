# D2p-v1 RETURN: independent verify of D2p's G3 build (wt/D2p @ 52435142 + diff). Uptime 03:39, load about 2.3
STATUS: PASS. No product defect. Findings for the lead are below.

RED/GREEN, run by me in copies under scratch/D2p-v1: build = cp of the worktree; red = HEAD src + the build's tests. The import printed each copy's own path.
- progress: red "22 failed, 5 passed" (the 5 are T4 absence tests). Build "27 passed".
- page_space T11 + twin: red "23 failed, 12 passed". Build file "76 passed".
- studio: "80 passed".
- R-23 reverted (V14): 6 c2 cases red `label_on_glyph … 'DS' … on legend`.
- Old sweep restored (V13): `…old_sweep_could_not_see_is_named` red.

LENS A (my own Chromium probes: probes/lensA.py, lensA2.py, ds.py)
- 37 layouts (D2b's 33 + the pair, plain and with extras) × dark/bright/contrast/console/print: 0 problems.
  - 55 spans, 36 marks and 31 runs, all checked against `progress_x`. The tone token is checked, and the mark ink is the inside label's ink.
  - The run is the last tspan of its label. Contrast is 4.5 or better over both the tone and the bar.
  - Both legend glyphs are checked. The sentinel and `<b>` are nowhere. No DS or "Shaded" in a title or aria-label.
- Against HEAD: 800 problems.
- F-2: an 11-lane slide plus every page of deck14 and deck23: 0. HEAD: 155.
- D2c's pptx: 39 spans and 24 marks match the same `progress_x`.

LENS B: no assertion removed. `_SVG_SWEEP` was moved by name and made stricter; the old sweep is kept verbatim. No skips added.
My mutants:
- Red by name: V3 legend tone 5 pt; V5 one serial per page load; V6 aria-hidden dropped; V8 inside run left in the muted ink; V10 mark in `--accent-contrast`.
- Survived:
  - V1 (mark clip without `max(x0, …)`): paints the same pixels. No population has px − x0 < 1 (the minimum is 1.5), so the clip's x is never tested.
  - V12 (run before the delta): no shipped difference, because `LABEL_VARIANCE` is False. With the flag on, it paints `[' DS…', ' +3 cal d']` (probes/order.py). D2c tests this order; the browser has no twin.

GATE: ruff, ruff format ("877 files"), mypy ("no issues in 195"), bandit (exit 0) and node --check: all clean.
- Tripwire: "22 passed". Guards: "493 passed, 2 skipped".
- REBUILD NEEDED: lodestar_slide.js, lodestar_studio.css. Installer: wheel lockstep red. Pyz: 2 lockstep reds.
- Must-hold files: all green.
- `test_r10_performance_contract.py::…[jarvis]` is red on pristine HEAD too. It is not in the known environment-only list.

FINDINGS
- The 1-pt mark runs through an inside label's "(" ("Long two", shots/pair-compare-*.png). This is R-3's by-eye item.
- The browser DS baseline is cy + 0.35·pt; the PDF uses 0.36·pt. Both are centred within 0.01 pt.

UNVERIFIED: the clip under the reveal's scaleX; paper print (only emulated media was checked).
NUMBERS / LAW 1 for stage E: as in the builder's list, plus V1 and V12 above.
