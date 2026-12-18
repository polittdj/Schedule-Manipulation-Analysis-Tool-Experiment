# Ps-v1-r1 RETURN — FIX-NEEDED · 2026-12-07 19:37Z · wt/Ps @ 584fba9b (read and run only)

PRODUCT: nothing wrong found; six files, all R-42's, every line read. Ps-v1's D1 CLOSED (V4, V4t re-run: both PDF ids red by name); D2's comment true.

LENS A (own probes, lines TYPED BY HAND)
- 24 exports byte-identical H vs build: Polaris² pptx/xlsx, 6 sessions; LODESTAR pptx/pdf, schedule + pair (window, whole) + Excel K 3.
- Page word == line read from the pptx == typed: both kinds, K 1 and K 3, window, after each of 22 state-changing routes; no slide, no word.
- Seven hostile file names on both pages, five marks at K 3: census == plain, attribute reads back whole.
- Python 3.10, scratch pyz: sites == typed.

LENS B
- H + new file: "12 failed, 1 passed"; census with H's TABLE "1 failed, 109 passed".
- M1 PDF sites ignore `generator`: KILLED, record_2_2 "3 failed". M2 `compare_source` miscounts: KILLED, record_2_2 "3 failed", deck_exports "2 failed".
- **M3, M4 SURVIVE.**

DEFECTS (tests / docstring only)
1. K>=2 page, window count unheld | M3 `timeline_source(view if k < 2 else doc, …)`: test_onepager_source "13 passed", deck_page "19 passed"; K 3 page "150 items", slides "140 items" | `[timeline-2]`, `[compare-2]` lists hold rows WINDOW leaves off (typed by hand); red under M3 and its Compare twin.
2. LAW 1 held at K 1 only | M4 `#opcHost` `_e(source) if k < 2 else source`: "13 passed", compare_page "18 passed"; five-marks pair at K 3 reads 'Prior: Area & ', census != plain | the LAW 1 test also on a K>=2 deck, both kinds; red under M4 and its Timeline twin.
3. `timeline_source` docstring "on every page and printed sheet that shows the slide" | studio pages: no data-source; no sheet prints it | true at this head.

RE-RUN: source "13 passed"; census "109 passed"; tripwire "22 passed"; deck_exports "30 passed"; Z1-3 "99 passed"; twelve POLARIS² "313 passed"; lodestar_server "197 passed"; guards green; browser 4, 9, 45; lockstep reds (pyz 2, installer 1) = REBUILD NEEDED. GATE clean.

UNVERIFIED: page_space_browser; released-reader run; print.
