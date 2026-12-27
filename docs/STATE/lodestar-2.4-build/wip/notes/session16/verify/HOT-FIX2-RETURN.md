# HOT-FIX2 RETURN — fixer after verifier 2 (Opus 5.5), POLARIS print hotfix, lead A182. 14:44Z.
STATUS: DONE. All 9 HOT-V2 findings handled per R-128; notes `notes/HOT-FIX2.md`.
- S1 PRODUCT: red re-measured on T in the real dialog (Ctrl+P, Selection only: n 2, every sheet unmarked, None and Default). NEW: a selection in a TEXT BOX (/analysis find box) offers the box too (n 1 unmarked). FIX printguard.js: `getSelection().removeAllRanges()` on beforeprint. Green in the dialog: the box not offered (selAvail False), whole page marked: /help None 26, Default 37, text box 12, selection + scrolled 1380 A4 Min-hf 11, mouse-drag selection 26, window.print 26. CI witness = the EVENT (2 tests + twin mSel); mutants selNoClear / selAsync red by name.
- T-ci2 + T-ci3 (7 + 2 of my own): 3 new wiring tests; each of the 9 mutants red by name, harmless control green.
- T-pg1/T-pg2: same-evaluate read (_PRINT_EVENTS) + a 1 px scroll test; pgAsync 3 red, pgSmall 1 red.
- vHscreen: dock-on-screen test + twin; red by name.
- TEXT: X-ci (ci.yml comment + guard docstring: N-ci1 quoted, what `needs` buys), X-q7a (base.css), X-q7b: Q7's list lives in DESIGN-H-v3/ADR-0568 (lead's) — corrected wording in my notes.
PINS MOVED: floor 205 -> 211 (MIN_PASSED + ci.yml; 89 + 122), red first. The full-screen scroll test's read moved into the dispatch's evaluate (R-128).
GATE: 41 files green; installers wheel lockstep red = expected close-out rebuild. Statics clean. No LODESTAR rebuild.
UNVERIFIED: Selection only with scripting OFF (driver hung; expected to stand: disclose); Firefox/Safari's print-selection; physical printer.
LEAD: none.
