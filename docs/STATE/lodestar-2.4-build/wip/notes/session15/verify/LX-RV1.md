# LX-RV1 notes (re-verifier after fixer 1, lane LX) — 2026-12-10
Read: _COMMON, LEAD-RULINGS (R-77, R-89, R-91, R-92, R-97), lanes/LX.md (+R-92, R-97 amendments), LX-V1.json/RETURN, LX-FIX1.md/RETURN.
Import trap: PYTHONPATH=T/src:T/tests -> .../wt/LX/src/schedule_forensics/__init__.py (proved).
## in progress: (b) all 24 of LX-V1's mutants vs a copy of the fixed T (scratch/LX-RV1/post), 3 test files incl. the new per_request module
## (a) DIFF — done
- Fixer vs LX-V1's post: src differs ONLY in xlsx.py comment above _CUI_BANNER (no byte of _CUI_HEADER_FOOTER), lodestar_shell title, the
  tour sentence; tests: frame_browser (SWITCH_TITLE literal + module docstring; _title_problem / _OVERCLAIM untouched) + NEW per_request
  module; docs README.md, lodestar/README.md, DESIGN-SYSTEM.md. pyz == HEAD (not rebuilt). No assert deleted/loosened. No behaviour change
  beyond T1/X1 (server.py/app.py identical to LX-V1's post).
## (b) MUTANTS — done (scratch/LX-RV1/mutants.log): 24 of LX-V1's mutants on a copy of the fixed T, 3 files incl. the new module:
  23 RED by name; V7 and V11 now RED by name in BOTH per_request tests; V13 survives (equivalent on reachable inputs: N2, unchanged).
## (c) T1 reproducer v7_behaviour.py on T: both directions follow (UNC->CLASSIFIED: ADR0113; CUI->UNC: UNC sentence).
## (d) LX-B probe_hash.py on T vs LX-B hash-before.json (pristine 2c32671f), cmp_hash.py: 184 exports; CUI 92/92 byte-identical
  (every member sha); UNC xlsx 43/43: only xl/worksheets/sheetN.xml moved, every sheet header+footer "&C"+UNC (pre: ADR0113); 49 other
  UNC (docx/pptx/non-200) identical.
## in progress: (e) gate subset (scratch/LX-RV1/gate-results.txt), then statics, 3.10 probe
## (e) GATE — done (scratch/LX-RV1/gate-results.txt): 21 files one per run: 20 rc=0 (workbook_marking 10, per_request 2, exports 17,
  record_2_2 22, deck_exports 30, frame_browser 49, studio_browser 80, server 197, page_hygiene 13, surface_uid 26, py310 11, audit doc/cui/web,
  operator_kit 6, packaging 4, sra_excel_templates 17, monolith 88, app 32, airgap 5); test_lodestar_pyz 2 failed = expected lockstep (REBUILD NEEDED).
  ruff rc0; format rc0 (2289); mypy Success 195; bandit rc0.
- 3.10: archive built in the COPY (post): probe310.py under 3.10.20 -I: None/UNC/hostile markings -> every sheet as typed (True x3); new title,
  new tour served. ls_archive.py (LX-V1's) on that archive, port 18761: 54 exports, 36 CUI = ADR0113, 18 UNC = the sentence; CUI round trip []; exit 0; no files left.
## extra mutant X1-revert (tour + lodestar/README back to "always keep"): frame_browser 49, surface_uid 26, schedule_words 109, studio_browser 80 ALL
  PASS -> TEETH (text, backlog): nothing pins the corrected sentences except the switch title. Restored.
## STATUS: PASS — return written.
