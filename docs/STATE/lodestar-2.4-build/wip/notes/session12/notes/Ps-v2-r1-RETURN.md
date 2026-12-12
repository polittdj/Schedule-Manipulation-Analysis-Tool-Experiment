# Ps-v2-r1 RETURN — FIX-NEEDED · 2026-12-07 22:14Z · wt/Ps @ 584fba9b (read and run only) · notes/Ps-v2-r1.md

PRODUCT: nothing wrong found. Six files, all R-42's; every line read; every R-42 item built. Ps-v2's D1, D2 closed.

MY CAPTURE (renderers wrapped BY IDENTITY; clock frozen; lines typed by hand; five marks in every file name AND a swimlane; unselected sentinel; windows; extras)
- 36 exports (12 pptx, 8 pdf, 12 xlsx, 4 docx) byte-identical H vs build: Polaris² routes (Excel timeline, pair), LODESTAR routes (Excel, schedule, schedule pair), K 1 and K 3.
- 20 handed sources == typed == every slide's and PDF page's line.
- Page word == typed, 8 of 8; page == H's once the ONE attribute is cut.
- LAW 1, chromium, 12 pages: census plain == marked == H's; attribute names differ by `data-source` only; `dataset.source` == typed; sentinel nowhere.

MUTANTS (3): a tripwire; **MA, MB SURVIVE**.

DEFECTS
1. On a DECK the two PDF sites are held by nothing | MA (`onepager_pdf`: whole list when K >= 2), MB (`compare_pdf`: data date when K >= 2): source "21 passed", deck_exports "30 passed", painters_render "46 passed", census "109 passed", painters "100 passed"; PsX2's file "33 passed"; my capture: four K 3 PDFs move, "154 items" (typed 150) | tests only: the four sites through LODESTAR's routes on a K >= 2 list and pair under WINDOW (137 whole, 130 typed), K asserted; `[render_onepager_deck_pdf]` red under MA, `[render_onepager_compare_deck_pdf]` under MB; docstring "All four call sites" made true. Prototype `scratch/Ps-v2-r1/probes/test_proto_deck_sites.py`: build "4 passed"; MA, MB "1 failed, 3 passed".
2. (minor, text) "never the data date" (onepager.py, onepager_compare.py comments; `timeline_source` docstring) | `_onepager_body(st, DATA)`: "generated 2026-06-15 … says the data date: True" | say: the clock's on every route; with no `prepared`, the date given as `today`.

RE-RUN: source 21, census 109, tripwire 22, deck_exports 30, Z1–3 99, twelve 313, lodestar_server 197, guards green, browser green (caption env-only). Red on H "20 failed, 1 passed". Lockstep reds (pyz 2, installer 1): REBUILD NEEDED; scratch rebuild: pyz 36, py310 11 passed. GATE clean.

UNVERIFIED: released-reader run (inputs byte-identical); wheel rebuild; whole directories; mutant twins.
