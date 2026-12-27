# CUI-rule notes (lead ruling 1 on R-56: jarvis scanline off the paper)
W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/cui @ a31525e3 (+ uncommitted). Scratch: .../scratch/CUI-rule/
QC-3 on the lead's witness ("text present per sheet by the module's PDF reader"): FELL. On W, jarvis /help bg-off has
  the SAME per-sheet char counts as with the rule (text operators are in the PDF; they are painted over). Mechanism
  (dissected): per sheet a form drawn under ExtGState /BM /Screen holding `1 1 1 rg ... re f` over the whole content
  area — one opaque white rectangle painted AFTER the content. With backgrounds ON the same form fills with a /Pattern
  (the gradient) and the sheet shows (raster confirmed: W bg1 visible, W bg0 blank).
Witness used instead: reader keeps paint order (runs, paints) + fill solidity (rg/g vs Pattern cs/scn) + opacity (gs /ca),
  graphics state inherited into forms; a content-area glyph run is SHOWN unless a later opaque solid fill covers its
  baseline origin. Measured (Letter, bg off/on): every theme every sheet >= 0.644 shown (/help), >= 0.939 (/onepager
  empty window); W jarvis bg0 <= 0.011 every sheet; W jarvis bg1 0.69 (reader agrees with raster). Threshold 0.5.
Independent raster (pdftoppm, ink<200 share): W jarvis bg0 sheets 2-20 0.004 each; final 0.011-0.075.
RED on W (no rule): test_a_jarvis_print_shows_its_content_on_every_sheet [/help] and [/onepager?empty-window] FAILED,
  every sheet named (e.g. "sheet 3 of 21: shows 25 of 1838 runs"); screen tests x4 passed.
Rule: base.css, inside the R-56 @media print block: html[data-theme=jarvis] body::after{display:none} (hud.css sets no
  display on it; base.css loads first but no conflict). Screen: body::after computed display stays block on screen.
_SNAPSHOT now includes html/body ::before/::after computed styles (element walk could not see the overlay); _TOGGLE takes
  an anchor. Twins: rule removed -> 21/21 sheets red by name (bg on: none); rule leaked outside print -> "the screen
  changes" (anchor body::after).
GREEN: whole module 25 passed (77 s). ruff check . 0; ruff format --check . 0 (1483); state_docs+standing_rules+doc audit
  13 passed 16 xfailed; CSS-reading selection (11 modules) 109 passed 9 xfailed; wheel 1.0.317 rebuilt (2,185,081 B);
  nine installers SF_MPXJ_REF=163d1942...; tests/installer/test_installers.py 75 passed; LODESTAR --check current.
Stale, NOT edited (outside the three docs named): docs/STATE/NEXT-SESSION-PROMPT.md:45 still lists "jarvis prints
  near-blank pages" under Next (lead rulings); ADR/HANDOFF/SESSION-LOG earlier lines still say "21 tests" (my sentence
  says 25).
