# R12-FIX3 — lane R R1+R2 fix loop 3 (Opus high): X1 refusal words in reports/xlsx_read.py + R12-RV2's unrun items
Start 21:20Z 2026-12-17. T = $B/wt/R12. Read WHOLE: S19-ROUND2.md, LEAD-RULINGS-A185 (R-175..R-187), R12-BUILD.md, R12-RV2.md + planmode.
$R = $B/scratch/R12-FIX3. PRE = cp -a of T (src tests lodestar tools pyproject; pycache dropped) 21:21Z: "PRE==T"; T `git diff | sha256sum` 33811768… (14 status lines, HEAD f197e168).
NOTE on that sha: R12-RV2 recorded 27501c39… for T at 17:51Z; T's tracked files were not touched by me before this read. Whether something changed T between 17:51Z and 21:21Z is UNVERIFIED from this sha alone (RV2's sha may have been taken with a different diff command); the loop-2 witnesses are re-run below on this T.

## QC-3 — the plan and its premises, attacked on PRE before the first edit
PLAN (X1, src TEXT only, reports/xlsx_read.py::_row_number + _ref_column): (a) the first row of a sheet (previous == 0) is named as "the first row of a
sheet", never "row 0"; (b) r="0" (digits whose value is 0) is said as a row numbered 0 (rows start at 1), not "cannot be read"; (c) every row number in a
refusal is written with separators (`:,`) like the "(1,048,576)" beside it. Order of the checks and what is refused: UNCHANGED (words only).
P1 "follows row 0" occurs, and only for the first row: words.py on PRE 21:22Z — first r=word / r=0 / r=000 -> "a row number that cannot be read follows row 0";
   first r=1048577 / 98765432101 -> "a row past Excel's last row (1,048,576) follows row 0". SURVIVED. previous == 0 iff no row accepted yet: every accepted
   number is >= 1 (implicit previous+1 >= 1; explicit passes `int(ref) < 1`), so `previous == 0` IS "the first <row> of the sheet". SURVIVED (by the code's
   invariant; the witness below exercises a first and a later row for each refusal).
P2 r="0" is called unreadable: "first r=0" / "later r=0" -> "a row number that cannot be read follows row 4". SURVIVED.
P3 two number formats: "implicit past" -> "a row past Excel's last row (1,048,576) follows row 1048576"; "rows out of order: row 12345 follows row 20000";
   "a cell reference that cannot be read is on row 123456". SURVIVED (the 3 messages carrying a number >= 1,000 all print it bare).
P4 the words are built only in xlsx_read.py (grep src for "follows row|is on row|rows out of order": only xlsx_read.py; consumers wrap `{exc}` as
   "Could not read that file: {exc}" — onepager_actions l.225 / l.729, onepager_risks l.418; app.py SRA routes l.7302 / 7347). No consumer parses the words. SURVIVED.
P5 pins that move: grep tests for the words -> test_xlsx_read_numbered.py l.303 ("follows row 1048576"), l.337 ("follows row 0"), test_lodestar_restore_api.py l.475
   ("follows row 1048576"). Small-number pins (row 1..5) unchanged by `:,`. tests/reports/test_session_payload_schedule.py:1002 "rows out of order" is a
   _check_rows case id (session_payload's own words), not this reader. SURVIVED.
P6 IMP-005 strict xfail: _row_number('²', 0) -> ValueError on PRE (isdigit True, int() raises); '٣' -> 3. The split keeps `ref.isdigit()` then `int(ref)`
   in that order, so '²' still raises a bare ValueError. To be re-measured after the edit. 
P7 LAW 1: the new words carry only `previous` / `number` / `row` (ints the reader counted or read as a number) and the literal 0 — no file string. The
   r=0 sentence names 0, an int read as a number (module doc's rule: "only a row number the reader counted or read as a number").
NOT CHANGED (out of X1's scope, recorded): r="-1" / "+5" / " 5" stay "cannot be read" — the isdigit gate never reads them as numbers (IMP-005's gate,
byte-for-byte), so "cannot be read" is true of them.
RESOLVED (21:24Z): T's `git diff` == the lead's saved session19/wip/R12-build-on-f197e16.patch byte-for-byte (cmp SAME; sha 33811768…), and every
modified file's mtime is <= 17:14:05Z (xlsx_read.py the latest) — T is untouched since R12-FIX2; RV2's 27501c39 was a different diff command.
## BUILD (in T), 21:22-21:24Z — src: reports/xlsx_read.py ONLY (text of refusals + docstrings; what is refused and the check order unchanged)
- `_row_refused(previous, first, later)`: previous == 0 -> "the first row of a sheet <first>"; else "<later> follows row {previous:,}".
- `_row_number`: the isdigit() gate split from the zero test (isdigit -> int(ref) -> `< 1`), same order, so "²" still raises the bare ValueError (IMP-005).
  Words: unreadable "the first row of a sheet has a number that cannot be read" / "a row number that cannot be read follows row N";
  zero "the first row of a sheet is numbered 0 (rows start at 1)" / "a row numbered 0 (rows start at 1) follows row N";
  past "the first row of a sheet is past Excel's last row (1,048,576)" / "a row past Excel's last row (1,048,576) follows row N";
  "rows out of order: row {number:,} follows row {previous:,}"; "_ref_column": "… is on row {row:,}". All under the existing comment
  "Default words, the operator's to change" (l.135-137). Module docstring + read_xlsx_numbered docstring: + "a row numbered 0", separators, first row.
- words.py on T 21:23Z ($R/words_T.txt): every shape as above; "²" -> ValueError, "٣" -> 3 (unchanged).
- tests: MOVED PINS (old line kept as a comment, reason R-187 / R12-RV2 X1): unit test_f1_…[both ids] "follows row 1048576" -> "1,048,576";
  unit _ECHOES["a row number past the last row"] "follows row 0" -> "the first row of a sheet is past Excel's last row (1,048,576)";
  door test_f1_one_record… "follows row 1048576" -> "1,048,576". ADDED: unit test_x1_a_row_refusal_names_no_row_0_and_writes_every_row_number_one_way
  (10 cases x 2 widths: exact words + no "row 0" + no bare 4-digit run + no sentinel); door test_x1_the_restore_toast_names_a_first_row_as_one_and_0_as_a_number
  [a first row numbered 0 / a first row past the last row / a later row numbered 0].
## witnesses (T's tests; src PRE vs T; 3.13.18; module path printed) — $R/w_unit.txt, $R/w_door.txt
- unit 21:24Z: PRE "23 failed, 67 passed" (20 x1 ids + test_f1 x2 + n3[a row number past the last row]) | T "90 passed".
- door 21:24Z: PRE "4 failed, 25 passed" — "+ Could not read that file: a row number that cannot be read follows row 0" (first r=0),
  "+ … a row past Excel's last row (1,048,576) follows row 0", "+ … a row number that cannot be read follows row 4" (later r=0), test_f1 "…follows row 1048576" | T "29 passed".
- ADDED after the mutant run (X1-first-row-off-by-one was red only via test_f1's "follows row 1"): x1 case "a later row numbered 0, after row 1 (row 1 is no
  first row's stand-in)". Unit now: PRE "25 failed, 67 passed" | T "92 passed" (21:28Z).
## mutants (copies $R/mut/<name>/src; one exact replacement, count==1 asserted; module path checked; T's tests: xlsx_read_numbered + restore_api + session_payload_bounds
## + xml_part_parser_corpus + audit_20260923_imp = 163 tests), 21:25-21:29Z, $R/mut/results.jsonl — 9 of 9 RED BY NAME; IMP's 9 xfailed held in every run
- X1-first-row-branch-dropped (`if False:`): 11 red — n3[a row number past the last row], x1 [first word / first 0 / first 000 / first past] x2 widths, door x1 [first 0, first past].
- X1-first-row-off-by-one (`previous <= 1`): 4 red — test_f1 x2 + x1[a later row numbered 0, after row 1 …] x2 (re-run after the added case).
- X1-row-refused-bare-number (`{previous}`): 9 red — test_f1 x2, x1 [later word large / later 00 large / later past large] x2, door test_f1_one_record.
- X1-zero-called-unreadable (old gate `not isdigit() or int(ref) < 1`): 10 red — x1 [first 0 / first 000 / later 0 / later 00] x2, door x1 [first 0, later 0].
- X1-zero-branch-never (`number < 0`): the same 10.
- X1-order-bare-numbers / X1-order-bare-previous: 2 red each — x1[rows out of order, both large] x2.
- X1-cellref-bare-row: 2 red — x1[a cell reference that cannot be read, on a large row] x2.
- X1-zero-first-says-unreadable (first-row zero words swapped for the unreadable ones): 5 red — x1 [first 0 / first 000] x2, door x1[a first row numbered 0].
## LAW 1 after X1: RV2's sentinel probe ($B/scratch/R12-RV2/probes/sentinel.py, 3 real doors x 14 placements) on T 21:28Z -> "ECHO toast=False body=False" 42 of 42,
stderr 0 bytes ($R/sentinel_T.txt). The new sentences carry the literal 0 and ints only.
## 3.10 == 3.13 for the words: words.py (reader from T's src) on 3.10.20 and 3.13.18 -> `diff` EMPTY "3.10 == 3.13 (words)" (21:29Z).
## R12-RV2's UNRUN ITEMS, run now
- GATE STATICS in T (no caches; $R/gate/), 21:29:18-21:29:40Z, on the final tree (last edit 21:28:24Z): ruff check . "All checks passed!" exit 0;
  ruff format --check . "2505 files already formatted" exit 0; mypy src/ (2.3.1, --cache-dir=/dev/null) "Success: no issues found in 195 source files" exit 0;
  bandit -q -r src exit 0 (nosec warnings only). mypy 2.5.0 (isolated venv scratchpad/mypy25) 21:31Z: "Success: no issues found in 195 source files" exit 0.
- BATTERY ($B/scratch/R12-RV2/bin/battery.sh copied unchanged: 30 files, one pytest each, 3.13.18, module path printed = T), 21:31:32-21:33:21Z, $R/battery.txt:
  29 files green (xlsx_read_numbered 92p, restore_api 29p, session_payload_bounds 27p, audit_20260923_imp "9 xfailed" (IMP-005 still a strict xfail),
  audit_findings 21p, change_log_complete 6p, unique_id 5p, exports 17p, onepager 45p, onepager_compare 39p, completion 78p, layout_detect 80p, links 66p,
  review_findings 27p, onepager_risks 90p, session_payload 18p, session_payload_schedule 94p, zip_bomb 3p, xml_part_parser_corpus 8p, margin_band_and_risk 8p,
  margin_dashboard_view 14p, onepager_change_log_complete 12p, compare_page 18p, links_page 41p, onepager_page 10p, surface_uid 29p, window_page 11p,
  sra_excel_templates 17p, standing_rules 7p); test_pdf_export "2 failed, 40 passed" — both pdfdetach (this image's pdfdetach wrapper prints names quoted:
  "1: 'lodestar-session.json'"), the SAME 2 red with src = PRE ($R/pdf_export_PRE.txt) — pre-existing, the machine's (R-184).
  Scope note: grep of tests/ for the reader or its doors names 70 files; the battery is RV2's 30. Every test quoting the moved words is in it (grep of tests/ for
  "follows row|is on row|rows out of order" and "Could not read that file": the other 5 hits are prefix checks, all in battery files). The 41 others UNRUN here.
- F1 THREE-CARRIER PROBE ($B/scratch/R12-RV2/probes/f1_three.py, unchanged): make on RV2's PRE (pre-loop-2 src, F1 present), take on T, 21:35:40-21:35:52Z, $R/f1_three.txt, stderr 0 B:
  make: "restore 200 Restored from export.xlsx …"; "session max row 1048600"; "pptx 200 10446"; "pdf 200 4061".
  take (T): "export.xlsx: 200 … toast=\"Could not read that file: a row past Excel's last row (1,048,576) follows row 1,048,576\" | 3.0s | untouched=True";
  "back.pptx: 200 … \"Nothing restored from back.pptx: the record's list rows are numbered outside a sheet's rows.\" | untouched=True"; back.pdf the same. One record, refused at all three carriers.
  take on 3.10 from src: NOT RUN — the src tree does not import on this 3.10 (no uvicorn); 3.10 is covered by the archive below.
- ARCHIVE REBUILT IN A COPY ($R/ARCH = cp of T + .githooks + intake symlink): "wrote lodestar/LODESTAR.pyz (1,963,199 bytes, 59 members)", --check "is current";
  differs from T's own pyz -> T: REBUILD NEEDED (the lead, at carry-in). test_lodestar_py310.py (LODESTAR_PYTHON310 = 3.10.20) on ARCH: "23 passed in 36.98s";
  test_lodestar_pyz.py on ARCH: "36 passed in 18.47s" (first run without .githooks in the copy: 2 hook tests red — a copy artifact, gone with .githooks copied).
## ANTI-WEAKENING ($R/FIX3.diff, 243 lines, sha aabc5307…, PRE -> T: 3 files — xlsx_read.py, test_xlsx_read_numbered.py, test_lodestar_restore_api.py)
Removed test lines = exactly the 3 moved pins, each kept verbatim in a comment with "R-187 (R12-RV2 X1) moved this pin". assert / pytest.raises: numbered 21/12 -> 26/13;
restore_api 75/1 -> 78/1. collect-only over the 2 files: PRE 96 ids, T 121; "in PRE not in T": none. No other test file touched. FIX2's / RV2's killed mutants: the
witnesses they name are all still present and green on T (battery); not re-run as mutants here.
T after: `git diff | sha256sum` b4380d8d…, 14 status lines (unchanged set), HEAD f197e168. Nothing committed or pushed.
## NOTES for the lead / ADR (not fixed: outside X1)
- NOTE-1 (from RV2, still true): POLARIS's SRA import (web/app.py read_xlsx) shares _col_index — its words for a past-XFD reference changed in loop 2; X1 changes
  only read_xlsx_numbered's row words (read_xlsx has no row numbers), so POLARIS's words are not changed further by X1.
- NOTE-2 (from RV2): ADR-0552 l.171 quotes the old encoding words — a dated record; the lane's ADR should say they changed (loop 2) and that X1 changed the row words.
- NOTE-3: r="-1" / "+5" / " 5" remain "a row number that cannot be read" — true (the isdigit gate never reads them as numbers; IMP-005's gate kept).
End 21:41Z.
