# Ps-v2 RETURN — FIX-NEEDED · 2026-12-07 21:04Z · wt/Ps @ 584fba9b (read and run only) · notes/Ps-v2.md

PRODUCT: nothing wrong found. Six files, all R-42's; every line read; every R-42 item built.

MY CAPTURE (renderers patched by SIGNATURE; clock frozen 2027-01-15; lines typed by hand; marks in file names AND a swimlane; unselected sentinel; extras chosen)
- 54 exports (18 pptx, 10 pdf, 18 xlsx, 8 docx) byte-identical H vs build: Polaris² routes, LODESTAR (schedule, pair, Excel), K 1 and K 3, windowed and not.
- 28 handed sources == typed == every slide's and PDF page's line.
- Page word == handed == typed, 8 of 8. Polaris² pages == H's once the ONE attribute is cut (16); LODESTAR pages and state byte-equal (20).
- LAW 1, chromium: marks in the file name: DOM census == plain; with the swimlane: `<b>` equal, element counts == H's; sentinel nowhere.

MUTANTS (3): MU1 (Timeline PDF site on the data date) KILLED `[render_onepager_deck_pdf]`. **MU2, MU3 SURVIVE.**

DEFECTS
1. ONE item, ONE row held nowhere | MU2 (`compare_pdf` "1 row"): source "15 passed", record_2_2 "22 passed", deck_exports "30 passed", lodestar_server "197 passed"; PDF hands "1 row" (H, build "1 rows"). MU3 (Timeline page "1 item"): source "15 passed", deck_page "19 passed"; "page == pptx: False" | tests only: a ONE-item list and ONE-row comparison typed in H's words, both pages and all four sites; red by name under MU2, MU3, Ps-v1-r2's X2.
2. (minor) false text | onepager.py :839, onepager_compare.py :955 "what a printed sheet of this page says": printed PDF "False" x4; module docstring "every export carries": 26 xlsx and docx "carry the typed source line: 0"; `timeline_source` "the count is the slide's": K 3, each slide "150 items" | text only, true at this head.

RE-RUN: source 15, census 109, tripwire 22, deck_exports 30, Z1–3 99, twelve 313, guards green, browser green (caption [3], [40] env-only). Lockstep reds (pyz 2, installer 1): REBUILD NEEDED; rebuilt in scratch: pyz "36 passed", py310 "11 passed". GATE clean.

STAGE E: the line says the CLOCK's date.

UNVERIFIED: released-reader run (inputs byte-identical); wheel rebuild; whole directories; mutant twins.
