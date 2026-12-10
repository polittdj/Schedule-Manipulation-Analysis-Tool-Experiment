# LX-B RETURN (third run: re-verified the second run's build by running; no source edited by run 3) — DONE, REBUILD NEEDED
BUILT (second run, kept — every claim re-run in scratch/LX-B/run3/): `render_xlsx(tableset, *, marking=None)` + `_header_footer`
(reports/xlsx.py): None = today's bytes (ADR-0113 words); a marking = `&C` + sentence, '&'->'&&', XML-escaped, every sheet's
oddHeader+oddFooter. Call sites hand `htmlkit.UNCLASSIFIED_MARKING` ONLY in an UNCLASSIFIED session: lodestar/server.py `_get`
(risks-template + the `_EXPORT_MEDIA` loop) and web/app.py `_export_response`. New tests/reports/test_workbook_marking.py (10).
RED/GREEN: pristine 2c32671f copy 7 failed/3 passed; T 10 passed; _TODAY_SHA == pristine render_xlsx bytes.
PINS: none moved. test_record_2_2 22, test_onepager_deck_exports 30, test_exports 17 green on T.
ROUTES: POLARIS² all 41 xlsx routes through `_export_response` reached in both markings (82/82 200): CUI 41/41 byte-identical
to pristine, UNC 41/41 carry the sentence on every sheet (pristine: ADR-0113 words — reproduced). LODESTAR 24/24: CUI 12 identical,
UNC 12 worksheets-only moved, every sheet the sentence. 3.10: scratch archive, onepager-template + risks-template follow the marking.
MUTANTS (11, copies): CUI hard-wired, UNC hard-wired x3, wrong field x2, sheet-1 only, no &&, no XML escape, CUI session handed strip
sentence x2 — each red by name.
ITEM 4 (.docx, unchanged): reports/docx.py `_CUI_BANNER` -> word/header1.xml + footer1.xml 'CONTROLLED UNCLASSIFIED INFORMATION (CUI)'
in BOTH markings (measured /export/docx/onepager-template).
GATE: ruff check + format --check clean; mypy Success (195); bandit 0; 123 named test files one per run: 120 green; reds = env-only pdfdetach x2, [jarvis], and lockstep test_lodestar_pyz x2 (REBUILD NEEDED).
UNVERIFIED: real Microsoft Excel's print (LibreOffice prints right).
NOTE (R-94 N6): proxy refused 3 www.google.com:443 connects during a TestClient-only probe while ANOTHER agent's Chromium ran; not attributed.
lead_ruling_needed: none.
