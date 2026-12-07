# JOIN-v-r1 RETURN (A177): FIX-NEEDED (1 defect, waiting on R-16)
I never edited wt/G2: its status md5 was f0b81c62 at start and at end. Scratch is `$B/scratch/JOIN-v-r1/`. Every tree's import path was printed.

DEFECTS
1. The MUST-HOLD deck test is red. `test_onepager_deck.py` (wt) gives "1 failed, 47 passed", with 0 skipped: `c3-ssi-compare-window {'slide_pair': 20}`. My own window test gives `(prior touches, current touches, drawn)`: `{(F,T,'-/cur'): 12, (T,F,'ghost/-'): 8}`. That is R-16's premise. `_d19_slide_pair` has not been changed yet.

FINDINGS (not defects)
- F1, the oracle names the wrong row. With only "Pour (phase 2)"'s entry and rows `[Pour, Pour (phase 2)]`, it prints `item_missing 'Pour (phase 2)'`. The count is right. Fixing it means tightening `_names_row`'s tail. Lead to rule.
- F2, NUMBERS. My model fits one more size step (+0.5 pt) on 11 of the 164 decks with K≥2; the product does not. The product's own fill at that size needs K+1 slides. For compare-024 the cause is that the deck gives a 3-line name 3 rows, where the old seam's filled pitch gives it 2. The cause in the other 10 is UNVERIFIED.

RAN
- **R-1.** `schedule_cases()` has 33 cases and the d2b family has 33, the same idents in order. Population counts: population 648, d2b 33, deck23 49, schedule 31. Pre-join gives "AttributeError … 'files'". On the d2b deck pages, no summary is shaded (45 summaries checked) and 81 parts equal the case's.
- **Red before green.**
  - Pre words test file: "1 failed, 110 passed". Joined: 111.
  - Rules on pre: 5 new tests FAILED by name. Joined: 29.
- **R-13.** The producers are onepager.py:4379 and onepager_compare.py:2170.
  - My twin is Crane / Tower Crane. Joined: clean. The pre-join oracle and the SUBSTR mutant: RED. The Timeline-only mutant: RED.
  - MA gives "1 failed, 28 passed" by name.
- **Mutants.** MUT-A, B, C, J, D, E, G, m13 and MB were each red by name.
  - m13: compare 252/324, schedule 5/64.
  - MB: compare 221/324, schedule 5/64.
  - There were no survivors.
- **LENS A** (HEAD, ladder cut at (7.0,5.0), chips kept, one gutter):
  - One page or not: 0 of 761 disagree. K: 0 of 164 disagree.
  - 526 are byte-equal, and the five AT_THE_FLOOR cases are at 5.0.
  - Every unit is drawn once. There is one label size per deck.
  - "(continued)" appears only in lanes' name, lines and legend.
  - The old seam is the same as HEAD in 761 of 761.
- **The K sentence**, by kind: a list says "row of the list", a schedule "flagged task", a pair "compared task", and a mixed pair (K=7) "compared row".
- **LAW 1.** 181 exported pages: 0 hits, the marks are always text, and the marking and source line are on every page. The planted sentinel is caught.
- **R-9.** LP11 min 0.742 s; stress min 4.508 s. Load was 0.88–0.94.
- **Must-hold:**
  - 22 passed
  - 111 passed
  - 34, 167, 100, 203, 29 and 23 passed
- **pyz.** 2 lockstep reds: REBUILD NEEDED.
- **Gate.** Clean; mypy checked 195 files.
- **Python 3.10.** All 6 modules compile. With the archive's `web/__init__` stub, 11 decks give the same digest on 3.10 as on 3.13.

UNVERIFIED: F2's cause in 10 decks.
