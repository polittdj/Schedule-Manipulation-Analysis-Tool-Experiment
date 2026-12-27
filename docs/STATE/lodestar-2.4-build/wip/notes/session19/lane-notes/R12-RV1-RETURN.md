# R12-RV1 RETURN — re-verify of R12-FIX1 (Opus high) — 2026-12-17 16:19-16:38Z
status: FINDINGS (FIX1's own work verified; 1 PRODUCT pre-existing, found attacking N4's premise)   lead_ruling_needed: F1
notes: $B/notes/R12-RV1.md   scratch: $B/scratch/R12-RV1 (PRIS = f197e16, PRE = R12-B's tree == V1's G, POST == T, mut/, probes/, ARCH/)

## FIX1 VERIFIED
1. Diff PRE -> T read whole ($R/FIX.diff, 192 lines): src = intake.py docstring + 2 comments in session_payload.py (AST, docstrings
   dropped, EQUAL to PRE for both; teeth: a 65-depth copy -> False); tests = encoding (+T3), schedule_read (X5 docstring), bounds (X2/X3
   docstrings, W16b +2 ids, +T2, +N4). Nothing else.
2. Anti-weakening: removed lines = docstrings + the one ids= line (old 4 ids kept verbatim); collect-only "in PRE not in POST": none;
   assert + pytest.raises count 14->17, 30->33, 315->315, "missing from POST: 0".
3. New witnesses (T's tests): src f197e16 "6 failed" (T3 "[('aliases', 'read'), …]"; T1/T2 "DID NOT RAISE"; N4 ImportError — a pin);
   src PRE "6 passed"; src T "6 passed".
4. Own mutator ($R/bin/mut.py), each with T's tests then PRE's: H9 -> W16b[the wide row second] + [the largest row number first] | PRE
   22 passed; H10 and my H10b -> [the largest row number first] | 22 passed; H11 and my H11b -> T2[20 x 1,048,576] | 22 passed; H12 ->
   T2[16,385 wide] | 22 passed; E13 (CP1252) and my MAC-ROMAN / KOI8-R / utf_8 / utf-8-sig / CP65001 variants -> test_w1_every_codec_name…
   | PRE 23 passed each; N4 RESTORE_COLUMNS 20 -> test_n4_… | 22 passed; 19 -> 27 passed (the exact boundary); my H9b, N4c also red.
5. Texts measured: X1 TRUE (reader alone on UTF-16 no mark: Café REFUSED NOT_UTF8, ASCII READ names right; product garbles; my U+A3C3
   edge reads RIGHT); X2 3.13 9,998 / 3.12 9,997 reproduced, 3.10/3.11 993-995 by stack depth (N1); X3 TRUE — W13's own body on
   3.11 / 3.12 / 3.13 vs D14 (check after the parser): "3.11.18 … W13 FAILED", 3.12 / 3.13 PASSED; D14 on a rebuilt archive -> py310
   "FAILED …test_w10_w12…[W10 record 1,100 deep]"; X4 TRUE; X5 TRUE (_G14_OVERRULED + its twin).
6. T3 population independently rebuilt: 606 on 3.13 (594 on 3.11 / 3.12, subset present); the 37 all-digit aliases it leaves out are
   each refused by expat ("XML declaration not well-formed": EncName starts with a letter) — no reachable acceptance hidden.
7. Gate: ruff "All checks passed!", format "2505 files already formatted", bandit exit 0, mypy "Success: no issues found in 195 source
   files" (in T, no caches). POST == T: encoding 24p, bounds 27p, intake 38p, restore_api 20p, test_schedule_read WHOLE 420p;
   archive rebuilt in a COPY: py310 "23 passed", pyz "36 passed". T's LODESTAR.pyz not rebuilt -> REBUILD NEEDED (lead).

## FINDINGS
F1 PRODUCT (PRE-EXISTING; R2's H1 / A-3 do not reach the Excel carrier; refutes R12-V1 N4's premise, on which R-184's N4 pin rests):
   xlsx_read._row_number caps a row number only where r= is GIVEN; a <row> with no r= is previous + 1 and an empty row adds 0 padded
   cells. Real door ($R/probes/excel_rows.py, the program's own workbook export, 1,048,600 empty <row/> then its last row r=-less,
   14,507 B): T "restore -> 200 'Restored from export.xlsx'"; that session's own PowerPoint restored back -> "Nothing restored from
   back.pptx: the record's list rows are numbered outside a sheet's rows." (one record, two answers by carrier); workbook export
   "200 13,685,684 B in 10.1s; peak RSS 1136 MB", "last r=1,048,605" (a sheet past Excel's last row). Pristine f197e16: the same
   restore 200 (pre-existing). Control: the same row with r="1048577" -> refused by name. By arithmetic (UNVERIFIED at scale, not run):
   ~3.4 M empty rows (~20 MB XML, tens of KB zipped; member budget 500 MiB) ask the export for > 20,000,000 cells — A-3 via a third carrier.
F2 TEXT (FIX1's new text; follows F1): test_n4_…'s docstring "the grid budget is kept by arithmetic alone: RESTORE_COLUMNS x 1,048,576
   rows" — true of columns, false of rows on that carrier. The pin itself does what R-184 asked (red at 20, green at 19).
N1 NOTE: X2's 3.10 (994) vs 3.11 (993) figures move with the caller's stack depth (993-995 on BOTH); attributed to R12-V1 as R-184
   ordered; "about 1,000" / "about 10,000" true.
N2 NOTE: T3's population includes 3 module names that are no codec ('aliases', 'mbcs', 'oem'; harmless) and its docstring does not say
   why all-digit names are left out (XML's EncName; measured above).
N3 NOTE (pre-existing, outside the diff, LAW-1-adjacent): _row_number echoes the r= attribute's text into its error and the restore
   toast ("unreadable row number r='ZZSECRETCELL' after row 3"; T and f197e16). Stage E backlog candidate.

## UNVERIFIED
F1 at the 20,000,000-cell scale (arithmetic from one measured point); browser and layout batteries, the whole suite, Windows/macOS
(not in this re-verify's scope). For memory: nothing new about the user; no memory note used.
