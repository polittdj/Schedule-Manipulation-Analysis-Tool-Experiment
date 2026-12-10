# LX-B RETURN (second run, after R-92) — DONE, REBUILD NEEDED
BUILT: `render_xlsx(tableset, *, marking=None)` (reports/xlsx.py `_header_footer`): None = today's block (ADR-0113 words); a marking is
`&C` + sentence, '&'->'&&' (Excel codes) then XML-escaped, on EVERY sheet's oddHeader+oddFooter. Call sites: lodestar/server.py `_get`
(risks-template + the `_EXPORT_MEDIA` loop: onepager / onepager-compare / onepager-template) and web/app.py `_export_response` — each hands
`htmlkit.UNCLASSIFIED_MARKING` (via `marking()` / `_cui_marking()`) ONLY when the session is UNCLASSIFIED. New tests/reports/test_workbook_marking.py (10).
RED/GREEN: untouched src 7 failed/3 passed -> 10 passed. Pins: test_record_2_2 22, test_onepager_deck_exports 30, test_exports 17 — green
before and after, NONE moved. probe_hash.py (184 exports, 144 HTTP 200, both programs, both markings): CUI 92 exports byte-identical
per member; .docx unchanged; UNC xlsx 43/43 changed only in worksheets, every sheet the sentence. POLARIS routes via `_export_response`
(31 xlsx shown in both markings; 10 more not reached with the probe's params — same function, UNVERIFIED individually).
MUTANTS (copies), all red by name: CUI hard-wired, UNC hard-wired (LS, POL), wrong field (LS, POL), sheet-1 only, no && , no XML escape, risks-template unmarked.
ITEM 4 (.docx, not changed): reports/docx.py `_CUI_BANNER` 'CONTROLLED UNCLASSIFIED INFORMATION (CUI)' -> word/header1.xml + footer1.xml in BOTH markings.
GATE: ruff check / format --check clean; mypy Success; bandit 0; 114 test files green but env-only (pdfdetach x2, [jarvis]) and
test_lodestar_pyz.py lockstep x2 (REBUILD NEEDED). 3.10: xlsx.py + server.py export lines executed from a scratch pyz.
UNVERIFIED: real Microsoft Excel's print of the header (LibreOffice prints it right, & literal).
lead_ruling_needed: none.
