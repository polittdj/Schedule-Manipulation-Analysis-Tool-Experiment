# PjCI-fix RETURN — PARTLY (test fix for (1)(2) applied in W; (3) is a product defect: STOPPED)
W = /tmp/claude-0/s/140378229121/scratchpad/build/wt/PjCI (d5935f66). Only file touched: tests/web/test_onepager_deck_browser.py (uncommitted).

## A. Reproduce
- CI font set via fontconfig in scratch: scratch/PjCI-fix/fc/fonts-ci.conf. It lists liberation, freefont, ipa-gothic, loma, unifont, wqy, noto-emoji and X11 Type1, and leaves out Carlito/Inter/DejaVu/JetBrains. fonts-ci3.conf adds ipafont-mincho (a public Ubuntu deb, unpacked in scratch only) and DejaVu.
- (3) REPRODUCED EXACTLY: (1, 'texts run off the slide', 2, 'of', 157, 13.3594970703125). Build-machine fonts: green.
- (1)(2) NOT reproduced by fonts alone (any of the 3 configs, headless shell or full chrome 158). CI also runs Chrome 159 (cdn.playwright.dev is blocked here). I reproduced the MECHANISM by changing only the render scale: CI fonts plus a 1700-px viewport gives OLD red at :1686 ('A4', 1, 2), the same shape as CI ('A4', 2, 3).

## B. Root cause (measured: scratch/PjCI-fix/probe_held.py, probe_tr.py)
- The svg font is Calibri. Locally that resolves to Carlito (metric alias); on CI it falls through to Arial = Liberation Sans, which is wider.
- (1)(2): getComputedTextLength depends on the scale a text is rendered at. The title (cell 930) measures 929.936 on screen (scale 1.225) and 928.528 on the off-screen 960-px sheet (0.998). The squeeze rule (> w+0.02) therefore flips for texts within about 0.15 % of their cell. The sheet decides at 0.998; the screen decides at 1.2-1.45.
  - No print defect: at every print shape, no text the sheet leaves unheld ends past its cell (worst -0.367 units, CI fonts), and on CI _on_paper passed for those sheets.
- (3): the painter fits twice, at paint and on fonts.ready, and NEVER after the translator rewrites a text. Whether a translated label is held is a race:
  - screen slide 1: 0 of 117 held, 3 labels past the viewBox (16.1 / 9.39 / 3.76 units)
  - screen slide 2: 65 held, 0 past
  - sheet0: 75 held, 0 past
  - sheet1: 34 held, 2 past (8.55 / 6.07 units)
  - So the SCREEN has the same overrun (pre-existing H5). The svg has overflow:hidden, so the text is cut on screen and on paper. With Carlito the overrun stays inside the svg only because Carlito is narrower.

## C/D. Test fix (1)(2), applied
- `sheet["held"] == held` (count) at :1686 and at :1525 (same fragile class, green on CI only by luck) is replaced by `_held_alike(sheet, screen)`. It compares text by text: held on both, on neither, or different only where the text's own length on BOTH sides is within _HAIR = 0.5 % of its cell. `_SHEETS.held` and `_HELD` now return [cell-or-null, natural length] per text (`_FIT_JS` lifts textLength for one measurement and then restores it).
- Property kept (fix-v1-r3 D3): the sheet is laid out, so its painter measures and holds texts exactly as the screen does, up to rounding.
- Red→green: viewport 1700 with CI fonts: OLD red ('A4', 1, 2), NEW green.
- Teeth, against scratch mutant copies of src (M1, M2):
  - M1 (sheet holds every text): NEW 10/10 red, by name "held apart"; OLD 10/10 red.
  - M2 (sheet holds nothing): NEW and OLD kill the same 2 (via _on_paper). The other 8 hold nothing on screen either, so OLD's 0 == 0 was equally vacuous.
- Whole test_onepager_deck_browser.py:
  - build-machine fonts: 57 passed
  - CI fonts: 56 passed, 1 failed = (3) only
- ruff check and ruff format: clean. No JS touched, so no node --check was needed in W.

## (3): STOPPED. Proposed product change (NOT applied; Pj's OWNS)
- In onepager.js and onepager_compare.js, after the fonts.ready line in paint():
  `if (window.MutationObserver) new MutationObserver(function () { if (svg.isConnected) fitAll(fits); }).observe(svg, { childList: true, subtree: true, characterData: true });`
  squeeze only touches attributes, so the observer cannot loop.
- Prototype: scratch/PjCI-fix/P1/src. With CI fonts plus the test fix, the whole file passes 57/57. Every svg (screen 1 and 2, sheets 0 and 1) has 0 texts past the viewBox; screen slide 1 goes from 3 to 0.
- NOT run with P1: the rest of the suite, and LODESTAR's byte-identity check (rebuild the pyz if it carries these files).
- Unverified: CI's exact font set (the runner image's preinstalled fonts are not all listed) and Chrome 159.
