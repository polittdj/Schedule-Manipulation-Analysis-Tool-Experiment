# D2c-v2-r1 RETURN — FIX-NEEDED (test-only; src output correct). $B/wt/D2c @ e3c2e81, never edited.

DEFECTS
1. Brief item 6 places and sizes the slack legend glyph `Legend: driving slack` (cell `(e.x, cy-3.5, 10, 7)` at `lay.legend_pt`). No test checks its PDF position, or its size in either exporter. Run with `pytest tests/reports/test_onepager_progress_exports.py`, mutant X11 (PDF glyph moved 40 pt right) printed `154 passed in 9.32s`. Mutant X5 (PDF glyph fixed at 5.0 pt) printed `154 passed in 8.75s`. The build itself is right: deck `sz="650"`, PDF `6.5 Tf`, legend_pt 6.5. Fix: assert the PDF `Tm` x and `Tf` size, and the deck `sz`.

RAN
- Red/green: HEAD src `142 failed, 12 passed` (the 12 are PINs), build `154 passed`. Span/mark counts: TL 4/2, CMP 4/3, SSI-T 5/4, SSI-C 5/4, SLK 1/0, INS 0/0. LANE_TONE gives the ten values; ink:tone min 8.37, mark:hue min 4.78.
- LENS A (`scratch/D2c-v2-r1/probes/lensA.py`, my own deck-XML and inflated-PDF readers): every span, mark, fill, extent and paint order matches Placed and the by-hand values. TL1 sits 8e-5 pt from 3/7 day because D2a's part has 6 places. Each of these draws nothing: a done point on the window's first day (and a lone one adds no legend), a part that rounds to 0, and a 50 % summary with a Stop. Daylight's `--lane-K-done` equals LANE_TONE. Z0 TL/CMP and the no-Stop exports are byte-equal to HEAD. Z1/Z2/Z3 `10 passed`.
- Mutants (11): X1-3 and X6-10 red by name. Survivors: X5 and X11 (defect 1). X4 (slack run before the delta) also survives, but no fixture row has both a delta and a slack, so it is equivalent there. LAW-1 teeth: selecting Stage sends the sentinel check red on 4 tests.
- Tripwire `22 passed`. Must-hold files all green except 2 pdfdetach (environment-only) and 2 pyz lockstep (REBUILD NEEDED). Pa's 6 skips unchanged. No pin moved. Gate clean. py3.10 probe OK.

UNVERIFIED: how LibreOffice and PowerPoint draw the custGeom span; the R-3 by-eye items. NUMBERS and LAW 1 still need stage E.
