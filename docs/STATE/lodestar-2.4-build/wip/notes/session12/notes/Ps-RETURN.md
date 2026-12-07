# Ps RETURN (G5a, R-42) — BUILT · 2026-12-07 18:41Z · worktree wt/Ps @ 584fba9b · notes notes/Ps.md

BUILT: `onepager_common.timeline_source(doc, made, generator)`, `compare_source(doc, made, generator)`, `PAGE_GENERATOR`; the four call sites of `onepager_actions` call them; `#opHost` / `#opcHost` carry `data-source="{_e(source)}"` at every K (attribute: no pin moved, no element).

RED / GREEN
- NEW `tests/web/test_onepager_source.py`: H "13 failed" (no data-source; LODESTAR ids pass the typed route strings, then AttributeError; one red was my test bug, a control) → "13 passed".
- Words census: without TABLE lines "1 failed, 109 passed" (`…compare_source` not typed) → "109 passed".
- Export bytes: 112 exports hashed on H and on the build: identical. Tripwire "22 passed"; deck_exports "30 passed"; Z1/Z2/Z3 "99 passed".

PINS MOVED (TABLE only): −`web.onepager_actions.compare_pptx`, −`compare_pdf`, +`web.onepager_common.compare_source` (all SLIDE_ROWS; the literal moved; census calls 22, charged None).

MUTANTS (4, scratch copy, red by name): data date for clock "6 failed"; compare_pdf on its old f-string "1 failed" (`…[render_onepager_compare_deck_pdf]`); unescaped "2 failed" (LAW 1 ids); prov chip "8 failed".

GATE: ruff, format, mypy ("no issues found in 195"), bandit clean. Twelve POLARIS² "313 passed"; deck_page + links_resume "48 passed"; browser 4 / 9 / 45 / 42 passed, caption env-only [3]/[40]; lodestar_server "197 passed"; guards all green; 13 census files "210 passed, 3 skipped"; pdf_export env-only pdfdetach x2. REBUILD NEEDED: pyz lockstep x2, installer lockstep x1. Python 3.10.20, scratch pyz: both functions == the handed strings.

QC-3: nothing fell. Learned: POLARIS² has no PDF route (the PDF sites tested through LODESTAR); the census un-types the two old entries.

LAW 1 (stage E): the attribute holds file names, counts, the CLOCK's date ("generated 2026-03-09", data date 2026-03-04) and the program; a five-marks file name arrives escaped, element/attribute census equal to a plain name's; no slide, no word.

UNVERIFIED: PLAN-R / CONTRACT not read whole; whole directories and LODESTAR browser files not run; a browser's multipart file name; print.

FINDINGS: (1) H's: a SCHEDULE pair's line says "4 rows". (2) every slide says the document's count. (3) `PAGE_GENERATOR` twins app.py's literal (frozen). (4) D2e: `timeline_source(onepager_view(st)[0], made, NAME)`; Pj: `host.dataset.source`.
