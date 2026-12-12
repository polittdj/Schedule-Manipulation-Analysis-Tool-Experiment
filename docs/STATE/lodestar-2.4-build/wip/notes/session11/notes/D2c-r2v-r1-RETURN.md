# D2c-r2v-r1 RETURN — PASS (worktree $B/wt/D2c @ e3c2e81 + uncommitted; never edited)
Scratch `$B/scratch/D2c-r2v-r1/` (probes/, out/). Imports printed for every tree.

DEFECTS: none.

RAN
- Red/green: new file in HEAD copy `155 failed, 12 passed in 12.36s`. The 12 that pass are the PINs (INS span×2, SLK/INS mark×4, no-run×2, alt-text×4). The other reads fail for the right reasons. Worktree: `167 passed in 9.01s`.
- LENS A (`probes/lensA.py`, my own XML / inflate readers): `TOTAL BAD 0`.
  - TL by hand: 3/7, 3/4, whole ×3 (incl. a same-day 5 h of 9). These draw nothing: 0 %, a complete summary, a 50 % summary with a Stop, k=0, a same-day 4 h of 9.
  - Window from 3/5 (the done point): no span and no legend. From 3/4: a span.
  - CMP 4/3; SSI-T and SSI-C 5/4; runs SLK 4, NEG 4 (with U+2212 as /F3), INS 2 (inside ink), SSI-C 9.
  - Legend glyphs: x, size, fill and lp all match.
  - TONE by hand = LANE_TONE = daylight `--lane-K-done` (only daylight's, as intended). min 8.37 / 4.78.
- LAW 1: the sentinel and Stage reach no zip member and no inflated stream. Its teeth: selecting Stage gives hits. No `DS`/slack in any descr.
- Z: Z0-TL, a windowed copy, NOSTOP, Z0-CMP and 72 Excel cases are byte-equal to HEAD. Only CHAIN-CMP differs (a 100 % task: progress_x 1). D2a's Z1/Z2/Z3: `10 passed`.
- Earlier survivors re-run: V8 44, V10 32, X4 2, X4p 2, X5 2, X11 2, each red by name. V15 is EQUIVALENT: a non-anti-aliased 1200-dpi raster is pixel-identical (bbox None) on TL, CMP and LONG. The raster's teeth: the VL mutant changes 74637 pixels.
- Mutants of my own (20): G1–G9 (legend glyphs) and N1–N8, N10, N11 are each red by name. N9 (`len(ring)<1`) survives: equivalent, because painters only ever give `px ≤ x1` and `left < px < x1`. G3's Timeline half is unreachable: slack legend entries are made only at onepager_compare.py:1842.
- Tripwire `22 passed`. Must-hold files all green, except `pdf_export` 2 pdfdetach (also red at HEAD) and `pyz` 2 lockstep (pdf.py, pptx.py): REBUILD NEEDED. onepager_deck `42 passed, 6 skipped`; painters `100 passed`.
- No existing test was touched; no skip; no `assert` in src.
- py3.10: 8 layouts render byte-identical to 3.13; py_compile OK.
- Gate: ruff, format, mypy (195) and bandit 0 are all clean.

UNVERIFIED: how PowerPoint and LibreOffice draw the custGeom span; the R-3 by-eye items. NUMBERS and LAW 1 still need stage E.
