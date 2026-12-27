# LX-V2 notes (verifier 2 of 2, lane LX, lead A181) — 2026-12-10
T = build/wt/LX (detached 2c32671f; M README.md, docs/DESIGN-SYSTEM.md, lodestar/README.md, lodestar/server.py, reports/xlsx.py,
web/app.py, web/lodestar_shell.py, web/lodestar_studio.py, tests/lodestar/test_lodestar_frame_browser.py; ?? the two new test modules).
I edit no tracked file. Scratch: build/scratch/LX-V2/.
## done
- read _COMMON, STAGE-RULES, LEAD-RULINGS-A181 WHOLE (R-77, R-92, R-97), lanes/LX.md + both amendments, LX-B / V1 / FIX1 / RV1 notes
  and returns (testimony), V1's JSON, the whole diff, both new test modules, xlsx.py whole.
- import trap: PYTHONPATH=T/src:T/tests -> .../wt/LX/src/schedule_forensics/__init__.py (printed).
- tools here: openpyxl 3.1.5 (an INDEPENDENT parser of Excel's header codes), LibreOffice, pdftotext, python3.10.
## in progress
- copies pre (git archive 2c32671f) / post (T's tree), an archive built in each
## ITEM 1 — the original defect, my reproducer on THE OPERATOR'S ROUTE through the archive (python3.10 -I)
(`scratch/LX-V2/ls_v2.py` + my reader `hf.py`; logs ls-pre.log / ls-post.log; archives built in copies: pre sha ae3c69fb… == the
committed pyz == 2c32671f's; post 693da9cb…). Inputs V1 did not use: the operator's own native .mpp (scratch evidence, read only)
through the Java bridge with Text4 = swimlane / Flag13 = include, uploaded under a file name holding the five marks and the
sentinel; two Excel lists written by OPENPYXL (Compare at K=1); a Compare of two 400-task schedules (K=7).
- PRE: 24 workbook exports; the 11 of the UNCLASSIFIED session ALL say ADR-0113's CUI words (strip there: 'Unclassified • no CUI
  controls asserted') — DEFECT REPRODUCED on the operator's route.
- POST: the 11 say the UNCLASSIFIED sentence; each sheet's WHOLE headerFooter block equals the block I typed (nothing else in it);
  13 of 13 CUI exports are byte-identical to pre's (every member's sha); in the 11 only xl/worksheets/* moved. PPTX and PDF of the
  same session carry the same marking (pdftotext / slide XML) in all 4 steps cui -> unc -> cui -> unc. exit 0, nothing in cwd / HOME.
- a LODESTAR export dropped on the LIST drop zone is refused by name (pre and post alike), session untouched.
- RESTORE (restore_probe.py -> restore-post.log, the real /onepager/restore/upload and /onepager-compare/restore/upload): 12 of 12 —
  .mpp list, Compare of openpyxl lists, Compare of two schedules (K=7) x workbook cui / unclassified x session cui / unclassified:
  HTTP 200, the record's marking is applied, the strip follows, and the NEXT workbook is byte-identical to the restored file
  (so the header and the record's own `marking` row never disagree after a restore).
## in progress: LibreOffice print -> pdftotext (lens), openpyxl's independent reading of the header codes
