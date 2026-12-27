# D2c-r2v RETURN — FIX-NEEDED (tests only; the exported output is correct). $B/wt/D2c @ e3c2e81, never edited

DEFECTS (mutants in scratch/D2c-r2v/m, run with `probes/mut.py <id>` = pytest on the new file)
1. No test checks that the legend's `progress` box is a roundRect, in either exporter, although the brief's TESTS line says "a roundRect 2E5C9A 10 × 5". L14 (pptx `prst="rect"`) printed `162 passed in 8.67s`. L13 (the pdf twin) printed `162 passed in 8.80s`. The build is right (lensA: pptx prst roundRect; py3.10: `pdf legend box has curves (roundRect): True`).
2. The mark's "strict <" is checked only where the two are equal. N3 (`if px < p.x1 - 0.5`) printed `162 passed in 9.00s`: no fixture has a mark within 1 pt of its bar's end. That case is reachable once a day is drawn under 1 pt wide.
3. Minor: no test checks that the PDF legend's tone part has no stroke. L10 (`line=_WHITE`) printed `162 passed in 9.65s`.

PROVEN EQUIVALENT
- V15 (pad 0): I rasterised it at 600 dpi. Over the span, V15's edge row equals the bar's own unshaded edge (`119 149 189` both). The build's pad paints white twice on that one anti-aliased row (`167 186 212`; CMP max delta 52).
- N18: the mark ink computed from the tone instead of the hue gives the same result: `all equal True` on all ten.
- L15 (Timeline deck slack-glyph ink): that branch is unreachable, because the Compare layout (onepager_compare.py:1842) is the only place that makes a slack legend entry.

RAN
- Red on HEAD: `150 failed, 12 passed` (the 12 are PINs), each failing for the right reason. Green on the build: `162 passed`.
- LENS A (`probes/lensA.py`, my own readers): `TOTAL BAD 0`. Spans, marks, runs and glyphs match `Placed` and the by-hand values. These draw nothing: a summary at 50 % with a Stop, k = 0, a same-day bar at 4 h of 9, and a done point on the window's first day (no legend entry either).
- `--lane-K-done` matches daylight only. No sentinel or unselected value reaches any part, and no alt text changes.
- Byte checks: TL0, CMP0×2, the no-Stop schedule and 66 Excel lists are byte-equal to HEAD.
- Earlier survivors, each now red by name: V8 44, V10 32, X4 2, X5 2, X11 2. 22 of my own mutants are red by name.
- Tripwire `22 passed`; Z1/Z2/Z3 `10 passed`.
- Must-hold files all green except the 2 pdfdetach (environment-only, also red at HEAD) and 2 pyz (REBUILD NEEDED).
- py3.10 output is byte-identical to 3.13. Gate clean.

UNVERIFIED: ATK-P-RETURN.md does not exist. Not checked: how LibreOffice and PowerPoint draw the span, and the R-3 by-eye items.
