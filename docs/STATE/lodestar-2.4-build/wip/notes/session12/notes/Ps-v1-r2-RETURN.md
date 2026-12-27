# Ps-v1-r2 RETURN — FIX-NEEDED · 2026-12-07 20:28Z · wt/Ps @ 584fba9b (read and run only) · notes/Ps-v1-r2.md

PRODUCT: nothing wrong found. Six files, all R-42's; every line read; every R-42 item built. Ps-v1-r1's D1–D3 closed.

LENS A (own probes; lines TYPED BY HAND, read from the export BYTES)
- 32 exports byte-identical H vs build (Polaris² pptx/xlsx, LODESTAR pptx/pdf; six K 3 decks).
- Page word == every slide's line == typed: Polaris² real routes and clock, 8 sessions (window, none, marks, K 1, K 3); LODESTAR's four routes on a schedule, pair, Excel list, deck.
- Chromium: `dataset.source` == pptx line; DOM census marks == plain, K 1 and K 3.
- Python 3.10, scratch pyz: four sites == typed.

LENS B
- H + new file: "14 failed, 1 passed" by name. Census: build + H TABLE "1 failed, 109 passed".
- Mutants (4): X1 K>=2 Timeline page without the word KILLED `[timeline-2]`; X3 word on a Compare page with no slide KILLED (control); X4 pair PDF route dated by the data date KILLED `[…compare_deck_pdf]`; **X2 SURVIVES**.

DEFECTS
1. A second producer of the line is unseen | X2 (`onepager_pptx` on a private f-string, "1 item" for one item): source "15 passed", record_2_2 "22 passed", deck_exports "30 passed", 29 more files green; one-item list: page "1 items", pptx "1 item" (H: "1 items") | tests only: each site's `source=` and each page's word held to the shared function's own return, or a ONE-item list / ONE-row comparison typed in H's words; red by name under X2.
2. (minor, comments) `onepager.py` :839, `onepager_compare.py` :955 "what a printed sheet of this page says"; `onepager_common` docstring "every export carries" | real print, 8 pages: "in the printed PDF's text: False"; xlsx "'generated ' in any part: False" | true at this head.

RE-RUN: source "15 passed"; census "109 passed"; tripwire "22 passed"; deck_exports "30 passed"; Z1–3 "99 passed"; twelve POLARIS² "313 passed"; lodestar_server "197 passed"; guards green; browser 4, 9, 45, 42, caption env-only; lockstep reds (pyz 2, installer 1): REBUILD NEEDED. GATE clean.

UNVERIFIED: released-reader run (byte-identical exports only); X2's five twins.
