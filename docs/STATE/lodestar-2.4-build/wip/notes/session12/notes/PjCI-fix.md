# PjCI-fix notes (worktree d5935f66)
## A. reproduce
- CI fonts (fc config scratch/PjCI-fix/fc/fonts-ci.conf: liberation, freefont, ipa-gothic, loma, unifont, wqy, noto-emoji, X11 Type1; NO Carlito/Inter/DejaVu)
  -> translator test RED, IDENTICAL numbers: (1, 'texts run off the slide', 2, 'of', 157, 13.3594970703125). Default fonts: green.
  -> name-cap ids GREEN (held 1 == 1). +ipafont-mincho (deb from archive.ubuntu.com, scratch only) +DejaVu: still green. Full chrome 158 instead of headless shell: still green.
  -> CI differs also by Chrome 159 (cdn.playwright.dev blocked here). Held-mismatch NOT reproduced by fonts alone.
- Root mechanism for (1)(2) reproduced by render scale alone: probe_held.py, CI fonts, viewport 1700 -> screen holds [2,3], sheet [3] (MISMATCH); 1500 -> [3]/[3].
## B. root cause
- Calibri -> Carlito locally (metric alias), -> Liberation Sans (via Arial) on CI.
- getComputedTextLength depends on render scale: title (cell 930) natural 929.936 @1.225 (screen) vs 928.528 @0.998 (off-screen 960-px sheet). Margins of 0.06..1.1 units on a 930 cell -> the squeeze decision (> w+0.02) flips with scale. Sheet decided at 0.998, screen at 1.225..1.45.
- No product cut for (1)(2): unheld sheet texts at every print shape end <= cell (worst -0.367 units, CI fonts). CI's own _on_paper passed for those sheets.
- (3): painter fits once at paint + once on fonts.ready; NEVER after the translator rewrites a text. Whether a translated label is held is a race: screen slide1 0/117 held -> 3 labels past viewBox (16.1, 9.39, 3.76 units, CI fonts); screen slide2 65 held -> 0; sheet0 75 held -> 0; sheet1 34 held -> 2 past viewBox (8.55, 6.07). SAME overrun on screen (pre-existing). svg overflow hidden -> cut on screen and on paper.
## C/D. test fix for (1)(2) (applied in W: tests/web/test_onepager_deck_browser.py only)
- `held` count equality (lines 1525 and 1686) -> `_held_alike`: per text, held on both / neither, or differing only where the text's own length on BOTH sides is within _HAIR=0.5 % of its cell.
- red-before-green: viewport 1700 + CI fonts (scratch copies rg/test_old_w1700.py, rg/test_new_w1700.py): OLD red at :1686 ('A4', 1, 2) (CI's shape); NEW green.
- teeth: mutant M1 (sheet holds every text) -> NEW 10/10 red "held apart"; OLD 10/10 red. M2 (sheet holds nothing) -> NEW 2 red (via _on_paper), OLD the same 2 red (latin ids + print test hold nothing on screen either: 0==0 vacuous in old too).
## (3) product: proposed (NOT applied) - MutationObserver on the slide svg re-running fitAll after a text changes: prototype scratch/PjCI-fix/P1/src.
