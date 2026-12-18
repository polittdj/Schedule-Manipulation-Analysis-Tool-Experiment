# Ps-fix-v2-r1 RETURN — FIXED (D1, D2) · 2026-12-07 22:36Z · wt/Ps @ 584fba9b · notes/Ps-fix-v2-r1.md · scratch/Ps-fix-v2-r1/

Files changed (4, R-42's): `tests/web/test_onepager_source.py` (21 → 25 tests); `web/onepager.py`, `web/onepager_compare.py` (one comment each); `web/onepager_common.py` (`timeline_source`'s docstring).

QC-3: nothing fell; neither defect refuted. Ps-v2-r1's UNVERIFIED twins were RUN: all four mutants survive the old file ("21 passed" ×4).

**D1 FIXED (tests only).** Fixture `lodestar_deck` (the file's `_LONG` list and pair, WINDOW on both slots) and `test_on_a_deck_each_export_route_of_lodestar_hands_the_windows_count_and_the_computers_date[4 sites]`: lines typed by hand ("Source: long.xlsx · 130 items · generated 2026-03-09 by LODESTAR"; Compare "130 rows"); controls: whole 137 (list, change log), deck K >= 2, K sheets counted in the exported bytes. Docstring: new bullet "All four call sites ON A DECK".
- Build "25 passed"; H "24 failed, 1 passed".
- MA "1 failed, 24 passed": `[render_onepager_deck_pdf]` ("137 items" != "130 items").
- MB "1 failed": `[render_onepager_compare_deck_pdf]` ("2026-03-04" != "2026-03-09").
- MAt (compare_pdf, whole comparison) "1 failed": `[render_onepager_compare_deck_pdf]`. MBt (onepager_pdf, data date) "1 failed": `[render_onepager_deck_pdf]`.
- MP (mine: both PowerPoint sites, deck only) "6 failed": both new pptx ids by name.
Five mutants (four the brief's), scratch copy, restored.

**D2 FIXED (text).** Now: the line carries ``prepared`` whenever given — every route of both programs gives it, and gives the computer's date — and, with no ``prepared``, the date given as ``today``. Probe `d2_text.py` (eight routes served, clock frozen; eight src calls; no-`prepared` calls): start text "VERDICT: RED (3 of 3)", after "GREEN (0 of 3)". AST equal as is (page modules), equal with that docstring blanked (`onepager_common`), 3.13 and 3.10. 72 digests (48 exports, 24 pages) identical; MA moves one, by name.

RE-RUN: census "109 passed"; tripwire "22 passed"; deck_exports "30 passed"; Z1–3 "99 passed"; twelve POLARIS² "313 passed"; lodestar_server "197 passed"; 13 source-text readers, guards (17 files) green; browser 4 / 9 / 45; pdf_export env-only ×2. Lockstep reds (pyz 2, installer 1): REBUILD NEEDED.
GATE: ruff, format, mypy ("no issues found in 195 source files"), bandit clean.

UNVERIFIED: page_space_browser, LODESTAR browser files, whole directories, released-reader run (digests identical); rebuild.

FOR THE LEAD: one same-class inline comment of the test file also corrected ("never in this line"). Memory: none used.
