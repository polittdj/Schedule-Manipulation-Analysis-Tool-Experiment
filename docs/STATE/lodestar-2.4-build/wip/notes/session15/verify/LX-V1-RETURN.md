# LX-V1 RETURN — FAIL: 0 PRODUCT in the lane's code; 1 TEETH on a LAW 1 guard; 1 TEXT set; REBUILD NEEDED
CHECKED (scratch/LX-V1/; no tracked file edited):
1. ORIGINAL DEFECT GONE. Archive built in a copy, python3.10 -I, my own zip reader: 54 LODESTAR exports (Excel list K=1/6, schedule
   K=1/7, Compare; cui/unclassified/cui). pre: all ADR-0113. post: 36 CUI byte-identical to pre, 18 UNCLASSIFIED carry the sentence on
   every sheet; only `<headerFooter>` moved. POLARIS: 42 `_export_response` call sites (41 routes) reached in both markings; CUI 34/34
   identical, UNCLASSIFIED all the sentence. LibreOffice prints them on 52/52 pages.
2. SMALLEST FIX: yes (42+/8-, R-92's lines only; no sink, file, program, socket: strace 0 connect).
3. CLASS: no other workbook writer; the example list is never served. .docx (item 4): CUI banner in BOTH markings, 28 exports.
4. Hostile feed reaches no header; browser JS on/OFF, start-up flags, 12 restores fine.
FINDINGS
- T1 TEETH (LAW 1): POLARIS marking "read once at create_app" survives the 5 test files that can see it; re-marked CLASSIFIED by POST /settings,
  page says CUI, workbook still "Unclassified". The new test never changes the marking after create_app.
- X1 TEXT: the tour ("the Excel exports always keep it"), lodestar/README.md :196, README.md :401, the switch title, DESIGN-SYSTEM —
  false now; none is lane X's file.
- N1: on E-14-F1/F2's ground the workbook said CUI before; now "Unclassified" (measured both). Carry in with lane S.
- N2 blank marking prints nothing (unreachable). N3, N4: see the JSON.
MUTANTS: builder's 11 red by name; mine 13: 10 red; V7, V11 survive (T1); V13 equivalent.
GATE: ruff, format, mypy (195), bandit rc=0; 31 files: 30 green; test_lodestar_pyz 2 lockstep reds (expected).
UNVERIFIED: real Excel; V7 on the whole suite.
lead_ruling_needed: T1 (tests-only fix); who rewrites X1; N1 carry-in order.
