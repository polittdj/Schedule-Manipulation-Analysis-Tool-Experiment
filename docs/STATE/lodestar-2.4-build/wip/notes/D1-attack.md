# D1-attack notes (independent attack on the dates-at-the-bar unit)

Started 2026-12-02T03:55Z (date -u). Model: Opus 5.5. No predecessor notes existed.
Rule: edit NO repository file. Scratch under build/D1-attack/ only. S = the scratchpad.
Worktree hashes at start: build/D1-attack/hashes-start.txt (pptx 1fa2bf48, pdf 9f409639, oracle d1c41631,
page_space_painters 56e92805 = P1's final; JS/CSS = P2's).

## Read (03:55-04:10Z)
CONTRACT.md, STAGE-RULES.md, D1-measure, D1-L, D1-O, D1-R, D1b-P1, D1b-P2 notes; the diffs of onepager.py,
onepager_compare.py, pptx.py, pdf.py, lodestar_slide.js, the CSS/tokens.
Testimony note: D1b-P1.md's clock stamps run ~1h20m AHEAD (it writes 04:59Z; file mtime 03:36Z, now 03:58Z).

## Plan (my own instruments; the oracle and the stages' tests are NOT my instrument)
A PDF (pdfplumber = pdfminer, independent reader): bars by fill rects, words by chars; relations, inks, overlaps.
B PPTX XML (lxml) + Carlito widths; LibreOffice render of a few.
C Browser DOM (playwright): LODESTAR 4 views, POLARIS2 4 themes; bbox relations, computed inks, overlap, z-order.
D Switch OFF = main: my own src-off copy; layout JSON, export bytes, DOM incl. computed fills, page sentences.
E Record + restore on my own sample.  F milestones one date.  G Compare ghost / REMOVED.
H D1-measure numbers on my own sample vs L's per-slide JSON.  I three moved pins at random.
Sample: seed "D1-attack-2026-12-02", 20 Timeline + 20 Compare population cases (+ hand-built window case).

## Status
- [done] step 0 read.
- [in progress] step 1: harness (sample + exports), then A.

## Next exact step
write build/D1-attack/sample.py (choose + build the sample, write layouts, decks, PDFs to build/D1-attack/out/).
