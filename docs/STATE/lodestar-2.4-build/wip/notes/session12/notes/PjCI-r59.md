# PjCI-r59 RETURN - FIXED (test only; M2 caveat below)
W = wt/PjCI (10bf48f9). Only file changed: tests/web/test_onepager_deck_browser.py (uncommitted). No src, no git writes.
## What changed
- _held_alike(sheet, screen, at) now = R-59 per-sheet self-consistency (screen-vs-sheet held/not comparison DROPPED). Both call sites (print test ~1581, name-cap test ~1742) unchanged in shape.
- New _held_to_its_cell(texts, cells, at), run on the sheet's list AND the screen's list: own length > 0; held text: own length > cell*(1-_HAIR) (not inside its cell); unheld text with a known cell: own length <= cell*(1+_HAIR). Cell known = the text's own textLength, else the cell the OTHER side holds that same text to. Plus: a text held on both sides is held to the SAME cell (equality). Count assert kept. _HAIR and its comment kept; docstrings rewritten (true at this head).
- Deviation from R-59's words, on purpose: "held exactly when length exceeds cell by more than the hair" taken literally would fail a legitimately held text at 929.94/930 (the scale-flip band, the very CI case); so held is tested one-sided to -hair, unheld to +hair. Same property, no flake.
## Proof (scratch: scratch/PjCI-r59/; mutants M1/M2 = scratch copies of src, squeeze `if(true)` / `if(false)` in onepager.js + onepager_compare.js)
- Whole deck file: default fonts 58 passed (2m14s); CI fonts (fonts-ci3.conf) 58 passed (2m14s).
- M1 (sheet+screen hold every text): red 10/10 under BOTH font sets, BY NAME "held inside its cell", at both call sites (5 print-test params + 5 name-cap params).
- M2 (hold nothing): red only on name-cap [compare-full-width-k1], [compare-full-width-k3], both font sets - via the existing _on_paper "texts run off the slide" (the new check cannot: no side holds the text, so its cell is unobservable). NOT red at the print test or the other 3 name-cap params, under either font set: PROVEN EQUIVALENT MUTANT there - a probe of the pristine tree shows 0 texts held on screen AND sheet in all 5 print-test params and 3 name-cap params, both font sets (the squeeze never fires, so M2's DOM == pristine's). The old check was equally vacuous (0 == 0). R-59's "M2 red by name on both call sites" is not attainable by any check; stated, not hidden.
- Unit probe of _held_alike on synthetic lists: CI shape (sheet unheld 869.1, screen held 930/935) passes; reverse passes; hair flip 928.53/929.94 passes; held-inside, unheld-past-cell, length 0, two cells, count mismatch each red BY the right message.
- ruff check . : clean. ruff format --check . : 2133 files already formatted. (No JS touched; no node --check.)
## UNVERIFIED
- CI itself (Chrome 159 + runner fonts): not reproducible here; the CI failure shape is covered by the synthetic probe only.
