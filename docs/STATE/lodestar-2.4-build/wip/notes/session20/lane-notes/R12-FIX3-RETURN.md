# R12-FIX3 RETURN — R12-RV2 X1 (refusal words) + R12-RV2's unrun items — Opus — 2026-12-17 21:35-21:54Z
status: DONE   lead_ruling_needed: (empty)   notes: $B/notes/R12-FIX3.md   runs: $B/runs/R12-FIX3/   patch: $B/patches/R12-final-on-f197e16.patch
T = $B/wt/R12 (f197e16 + R12 build, uncommitted). Files changed by this loop: src/schedule_forensics/reports/xlsx_read.py (words only),
tests/reports/test_xlsx_read_numbered.py, tests/lodestar/test_lodestar_restore_api.py. Nothing committed or pushed; LODESTAR.pyz not rebuilt in T.

## X1 (TEXT) — FIXED. Default words, the operator's to change.
- New helper `_which_row(previous)`: "the sheet's first row" (previous == 0: a sheet has no row 0) else "the row after row {previous:,}".
- `_row_number`: unreadable -> "<where> has a row number that cannot be read"; a READ 0 -> "<where> is numbered 0, and Excel's rows start at 1";
  past -> "<where> is past Excel's last row (1,048,576)"; order -> "rows out of order: row {n:,} follows row {p:,}". `_ref_column` -> "…on row {row:,}".
  Every accept/refuse decision unchanged (the isdigit()/int() gate keeps its order; census identical).
- PRE probe (14 cases) "X1 FAILS: 10": "a row number that cannot be read follows row 0", "…(1,048,576) follows row 0", r="0" -> "…cannot be read
  follows row 4", "…(1,048,576) follows row 1048576", "rows out of order: row 5000 follows row 12000". After: "X1 FAILS: 0" on 3.13.18 and 3.10.20,
  and from the archive rebuilt in a copy on 3.10.20 (identical words).
- Pins moved BY NAME (old line kept in a comment): unit test_f1_… x2 asserts, _ECHOES["a row number that is a word"], ["a row number past the
  last row"] (the "row 0" one); door test_f1_one_record_… toast, test_n3_…[a row number] words.
- Witnesses added: unit test_x1_the_row_words_name_no_row_0_and_write_one_number_format x7; door test_x1_the_restore_toast_names_no_row_0_and_calls_a_read_0_a_0 x2.
- Red -> green: unit PRE src "11 failed, 66 passed" -> T "77 passed"; door -k "f1 or n3 or x1" PRE "4 failed, 4 passed" -> T "8 passed".
- Mutants (copies, one replacement, module path asserted): 8 of 8 RED BY NAME (row 0 back; separators dropped x3 sites; a read 0 called
  unreadable; 0 accepted; row 0 back in the past / unreadable words alone). FIX2-class mutants (F1 bound dropped; N3 row / ref echo) still red.
  The structural asserts (no "row 0", no 4-digit run) go red on their own when the expected words are put back.

## R12-RV2's unrun items
- GATE in T: ruff check "All checks passed!"; ruff format --check "2505 files already formatted" (after `ruff format` joined my one split door
  string); mypy 2.3.1 "Success: no issues found in 195 source files"; bandit exit 0.
- BATTERY (34 files, one pytest each, 21:41:52-21:43:47Z): 32 green; test_lodestar_pyz 2 failed = REBUILD NEEDED (7 members differ: the lane's
  7 src files); test_pdf_export 2 failed = this image's pdfdetach ("Saving is switched off"; quoted name) — environment, as R-184 recorded.
- ARCHIVE in a copy: 1,962,718 B, 59 members, --check current; test_lodestar_pyz "36 passed"; test_lodestar_py310 (3.10.20) "23 passed".
- F1 THREE-CARRIER (make on a src copy without the r-less bound: "200 Restored from export.xlsx", max row 1048605; take on T):
  export.xlsx 200 "Could not read that file: the row after row 1,048,576 is past Excel's last row (1,048,576)", untouched True;
  back.pptx / back.pdf 200 "Nothing restored from back.<ext>: the record's list rows are numbered outside a sheet's rows.", untouched True;
  edge (counted on to 1,048,576) "200 Restored from edge.xlsx | max row 1,048,576".
- CENSUS: 98 tracked workbooks x 3 readers, PRE vs T "CENSUS IDENTICAL" (98/98/98 READ).
- Anti-weakening: only the 6 moved pins removed (each kept as a comment); asserts 33->38, 76->79; ids 96->105, none lost.

## FINDINGS
- TEXT X1 — fixed (above).
- NOTE (pre-existing, PRE == T): a row r= of 5,000 digits (past CPython's 4,300-digit int limit) or "²" reaches the restore door as a bare ValueError
  -> 500 "LODESTAR hit an unexpected error." (no echo, session untouched); 4,300 digits is refused by name. IMP-005's class (strict xfail); R-184 N8's
  "both refuse" is a 500, not a refusal by name. Not fixed (a behaviour change beyond X1). Candidate for the stage E backlog.
- NOTE: expat's own "line N, column M" (kept by the ExpatError branch) prints its numbers without separators — CPython's words, not this module's.
- NOTE: POLARIS's SRA import (web/app.py, read_xlsx) does not reach _row_number / _ref_column: its words do not change with X1.
## UNVERIFIED
mypy 2.5.0 (not installed; CI runs it); the 3.10 restore door in-process (3.10 has no pytest here — covered by test_lodestar_py310 on the rebuilt
archive); the browser batteries and the whole suite (not run: shared box); Windows / macOS.
For memory: nothing new about the user; no memory note used.
