# Ps-fix-v2 RETURN — FIXED (D1, D2) · 2026-12-07 21:28Z · wt/Ps @ 584fba9b · notes/Ps-fix-v2.md · scratch/Ps-fix-v2/

Files changed (4, R-42's): `tests/web/test_onepager_source.py` (15 → 21 tests); `web/onepager.py`, `web/onepager_compare.py` (one comment each); `web/onepager_common.py` (two docstrings).

QC-3: nothing fell; neither defect refuted. H hands "1 items" / "1 rows" on my one-item probe (four LODESTAR export sha256 equal, H vs build).

**D1 FIXED (tests only).** A ONE-item list and ONE-row comparison (whole list == 1, asserted), lines typed by hand: `test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words[timeline|compare]` (page word == typed == pptx route's source) and `test_each_export_route_of_lodestar_says_one_item_and_one_row_in_the_frozen_words[4 sites]`.
- Old file: X2, X2t, MU2, MU2t, MU3, MU3t each "15 passed".
- Build "21 passed"; H's code "20 failed, 1 passed".
- X2 (onepager_pptx) "2 failed, 19 passed": page `[timeline]`, `[render_onepager_deck_pptx]`.
- X2t (onepager_pdf) "1 failed": `[render_onepager_deck_pdf]`.
- MU2 (compare_pdf) "1 failed": `[render_onepager_compare_deck_pdf]`.
- MU2t (compare_pptx) "2 failed": page `[compare]`, `[render_onepager_compare_deck_pptx]`.
- MU3 (Timeline page) "1 failed": page `[timeline]`. MU3t (Compare page) "1 failed": page `[compare]`.
Six mutants, all the brief's; scratch copy, restored.

**D2 FIXED (text).** Probe `d2_text.py` (real print ×4; 18 exports' bytes; K 3 per-slide counts) against the tree's text: before "VERDICT: RED (4 of 4)", after "GREEN (0 of 4)". (a) the attribute is what G5's print (Pj, R-44) is to read; no sheet says it until then; (b) "every exported slide and PDF page"; (c) the DOCUMENT's count, "every slide of a deck says the same count". AST: both page modules equal as is, `onepager_common` equal with docstrings blanked (3.13, 3.10). 62 digests (42 exports, 20 pages) identical before/after; MU2 moves one, by name.

RE-RUN: census "109 passed"; tripwire "22 passed"; deck_exports "30 passed"; Z1–3 "99 passed"; twelve POLARIS² "313 passed"; lodestar_server "197 passed"; 13 source-text readers and guards (17 files) green; browser 4 / 9 / 45; pdf_export env-only ×2. Lockstep reds (pyz 2, installer 1): REBUILD NEEDED.
GATE: ruff, format, mypy ("no issues found in 195 source files"), bandit clean.

UNVERIFIED: page_space_browser, LODESTAR browser files, whole directories, released-reader run (digests identical); rebuild.

FOR THE LEAD: the same three classes also made true in the test file's own docstrings (text only; listed in notes). Memory: none used.
