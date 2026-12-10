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
