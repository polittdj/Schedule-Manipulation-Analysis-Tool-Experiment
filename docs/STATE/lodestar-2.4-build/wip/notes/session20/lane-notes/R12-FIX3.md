# R12-FIX3 — X1 refusal words in reports/xlsx_read.py + R12-RV2's unrun items — Opus — notes as I go
Start 21:35Z 2026-12-17 (date -u). T = $B/wt/R12 (f197e16 + R12 build staged, uncommitted). $B = /tmp/claude-0/s/633146967856/scratchpad/build.
Read WHOLE: S19-ROUND2.md, LEAD-RULINGS-A185 (R-175..R-187), R12-RV2-planmode.md, R12-RV2.md, R12-FIX2-RETURN.md, R12-BUILD.md.
## QC-3 premises, attacked on T before any edit (~21:37Z, 3.13.18, module path printed = T's)
Probe $B/runs/R12-FIX3/probes/x1_words.py (14 row/cell cases through read_xlsx_numbered(…, 13)). PRE = T: "X1 FAILS: 10", exit 1:
- P1 row 0 named: 'a row number that cannot be read follows row 0' (first row unreadable); "a row past Excel's last row (1,048,576) follows row 0" (first row past); r=0 first row.
- P2 a read 0 called unreadable: r="0" after 4 -> 'a row number that cannot be read follows row 4'; r="000" after 2000 likewise.
- P3 two number formats: "…(1,048,576) follows row 1048576"; 'rows out of order: row 5000 follows row 12000'; '…is on row 70000'.
- P5 consumers: src grep — the words reach the user only as text (onepager_actions l.224/728 + onepager_risks l.417 put str(exc) in "Could not read that file: …"; l.274 drops it); no code matches on them. app.py's SRA path uses read_xlsx (no _row_number; _ref_column not on its path) — its words do not change.
- P7 previous == 0 only at a sheet's first row: previous starts 0; every accepted number >= 1 (isdigit & >= 1, or previous + 1). Survived (by code; witnessed below by the first-row cases).
- P8 "{n:,}" is locale-independent (format spec ',' is not 'n'): printed 1,048,576 under C (de/fr locales absent here) — the spec is documented locale-free.
- NOTE seen: r= of 5000 digits -> raw ValueError ("Exceeds the limit (4300 digits)…"), NOT XlsxError — pre-existing (R-184 N8); door behaviour measured below.
## THE FIX (src: reports/xlsx_read.py only; words only — every accept/refuse decision unchanged)
- `_which_row(previous)`: "the sheet's first row" when previous == 0, else f"the row after row {previous:,}".
- `_row_number`: `not ref.isdigit()` -> "{where} has a row number that cannot be read"; `int(ref) < 1` (a READ 0) -> "{where} is numbered 0,
  and Excel's rows start at 1"; past -> "{where} is past Excel's last row (1,048,576)"; order -> "rows out of order: row {n:,} follows row {p:,}".
  The isdigit()/int() gate keeps its order (int(ref) still runs only after isdigit(), once): "²" and 5000-digit r= raise exactly what they raised.
- `_ref_column`: "…is on row {row:,}". The comment above _PAST_LAST_COLUMN says the two rules (no row 0; separators). Default words, the operator's.
## after (probe, 3.13.18 AND 3.10.20 on T's src): "X1 FAILS: 0" — e.g. "the sheet's first row is past Excel's last row (1,048,576)";
  "the row after row 1,048,576 is past Excel's last row (1,048,576)"; "the row after row 4 is numbered 0, and Excel's rows start at 1";
  'rows out of order: row 5,000 follows row 12,000'; 'a cell reference that cannot be read is on row 70,000'.
## pins moved BY NAME (old line kept in a comment, "R12-RV2 X1 moved this pin")
- unit test_f1_a_row_counted_on_past_excel_s_last_row_is_refused_like_a_named_one: the two `str(...) ==` asserts (…follows row 1048576 / …follows row 1).
- unit _ECHOES["a row number that is a word"] and ["a row number past the last row"] (the "follows row 0" one) -> new words; test asserts unchanged.
- door test_f1_one_record_…_at_every_carrier: the toast == (old in comment); test_n3_the_restore_toast…[a row number]: words (old in comment).
- not moved: test_rows_out_of_order… match="row 3" (still matches "rows out of order: row 3 follows row 5"); cell-reference pins on rows < 1,000 unchanged.
## witnesses ADDED
- unit test_x1_the_row_words_name_no_row_0_and_write_one_number_format x7 (first row unreadable / after 12,345 / first row past / first row 0 /
  000 after 2,000 / out of order past 1,000 / cell ref on 70,000): exact words + no "row 0" + no 4-digit run + "numbered 0" never "cannot be read".
- door test_x1_the_restore_toast_names_no_row_0_and_calls_a_read_0_a_0 x2 (list sheet's first row r="0"; row 5 r="0") — toast exact, session untouched.
## red -> green (T's tests; src PRE = $B/runs/R12-FIX3/pre/xlsx_read.py in a copy $B/mut/R12-FIX3/PRE; module path printed = the copy's)
- unit: PRE "11 failed, 66 passed" (test_f1 x2, _ECHOES x2, test_x1 x7) -> T "77 passed".
- door -k "f1 or n3 or x1": PRE "4 failed, 4 passed" (test_f1_one_record, n3[a row number], x1 x2: "+ Could not read that file: a row number
  that cannot be read follows row 0" / "…follows row 4") -> T "8 passed, 20 deselected". ($B/runs/R12-FIX3/unit_red_green.txt, door_red_green.txt)
## mutants (copies of T's src+tests, one exact replacement, count==1 asserted, module path asserted; $B/runs/R12-FIX3/probes/mut.py ->
   mut_results.jsonl), 21:39-21:41Z — 8 of 8 RED BY NAME:
- m1 row 0 back (_which_row always "after row N"): 5 red — x1[first row unreadable/past/0], _ECHOES[past the last row], door x1[the first row numbered 0]
- m2 _which_row without separators: 5 — test_f1 x2, x1[after 12,345], x1[000 after 2,000], door test_f1_one_record
- m3 order without separators: x1[rows out of order past 1,000]
- m4 cell row without separators: x1[a cell reference … on row 70,000]
- m5 a read 0 called unreadable again: 4 — x1[first row 0], x1[000 after 2,000], door x1 x2
- m6 0 accepted (`number < 0`): the same 4
- m7 past-last words name row 0 again: x1[a first row past], _ECHOES[past the last row]
- m8 unreadable words name row 0 again: x1[a first row whose number cannot be read]
- the structural asserts have their own teeth (copy: src AND the table put back to the old zero words): x1 red "assert not <re.Match … 'row 0'>"
  and "… '2000'>" — a future edit of the expected words cannot re-admit row 0 or an unseparated number in silence.
- FIX2-class mutants re-run on the final tree (same runner): F1 implicit bound dropped -> test_f1 x2 + door test_f1_one_record (3 red);
  N3 row word echo -> _ECHOES[a row number that is a word] + x1 x2 + door n3[a row number] (4); N3 ref echo -> test_rows_out_of_order (moved pin)
  + _ECHOES[a cell reference…] + x1[…70,000] + door n3[a cell reference] (4). All still RED BY NAME.
## GATE in T (21:41Z; $B/runs/R12-FIX3/gate/): ruff check --no-cache . "All checks passed!" exit 0; ruff format --check --no-cache . first
  "1 file would be reformatted" (my door pin's string split) -> `ruff format` on that file (a join) -> "2505 files already formatted" exit 0;
  mypy (2.3.1) --cache-dir=/dev/null src/ "Success: no issues found in 195 source files" exit 0; bandit -q -r src exit 0 (nosec warnings only).
  mypy 2.5.0 not installed here: UNVERIFIED on 2.5.0 (the change adds one str-returning helper; no new type shapes).
## BATTERY (one file per pytest, 3.13.18, T's src printed; $B/runs/R12-FIX3/battery.sh -> battery.log), 21:41:52-21:43:47Z: 34 files
  = every test file naming xlsx_read/read_xlsx/XlsxError + R12-FIX2's 33-file list (helpers xml_part_attacks.py / onepager_twin.py dropped).
  32 green (e.g. xlsx_read_numbered 77p, restore_api 28p, session_payload_bounds 27p, test_audit_20260923_imp "9 xfailed", onepager_risks 90p,
  sra_excel_templates 17p, session_payload_schedule 94p). 2 files red, both NOT this change:
  - test_lodestar_pyz.py 2 failed (byte-identical / allowlist: "members that differ: …intake.py, server.py, pdf_read.py, pptx_read.py,
    schedule_read.py, session_payload.py, xlsx_read.py") = REBUILD NEEDED (T's pyz is f197e16's; the lane's 7 src files).
  - test_pdf_export.py 2 failed (pdfdetach): this image's /usr/local/bin/pdfdetach prints "Only "pdfdetach -list FILE.pdf" works in this
    image. Saving is switched off" and quotes the name ('lodestar-session.json') — environment (R-184 recorded the same 2).
## ARCHIVE in a COPY ($B/mut/R12-FIX3/ARCH = tar of T without .git): "wrote lodestar/LODESTAR.pyz (1,962,718 bytes, 59 members)", --check "is
  current"; test_lodestar_pyz.py "36 passed"; test_lodestar_py310.py (LODESTAR_PYTHON310 = 3.10.20) "23 passed in 27.72s". The X1 probe from
  the ARCHIVE on 3.10.20 == from src on 3.10.20 == 3.13.18 but for CPython's own int-limit ValueError text (pre-existing, not ours).
## F1 THREE-CARRIER PROBE (independent; $B/runs/R12-FIX3/probes/f1_three.py), 21:44Z
  make (src copy with the r-less bound removed = pre-R-185 F1): "make restore: 200 Restored from export.xlsx", "make max row: 1048605",
  back.pptx 10,446 B, back.pdf 4,062 B.
  take (T, 3.13.18, fresh server, Timeline loaded):
  "take export.xlsx: 200 \"Could not read that file: the row after row 1,048,576 is past Excel's last row (1,048,576)\" | 2.5s | session untouched: True"
  "take back.pptx: 200 \"Nothing restored from back.pptx: the record's list rows are numbered outside a sheet's rows.\" | session untouched: True"
  "take back.pdf: 200 \"Nothing restored from back.pdf: the record's list rows are numbered outside a sheet's rows.\" | session untouched: True"
  "take edge: 200 Restored from edge.xlsx | max row 1,048,576". One record refused at all three carriers; the edge restores.
  3.10 door: not run in-process (3.10 has no pytest to import the door helpers) — covered by test_lodestar_py310 on the rebuilt archive.
## NOTE (pre-existing, measured on PRE and T alike, $B/runs/R12-FIX3/bigdigits*.txt): a row r= of 5,000 digits (past CPython's 4,300-digit
  int limit) or "²" -> 500 "LODESTAR hit an unexpected error." (int() raises a bare ValueError, not XlsxError) — no echo, session untouched.
  4,300 digits -> refused by name ("the row after row 4 is past Excel's last row (1,048,576)"). IMP-005's class (strict xfail); R-184 N8's
  "both refuse" is a 500, not a refusal by name. Not fixed: a behaviour change beyond X1's words.
## CENSUS (every tracked ZIP with xl/workbook.xml, 98, through read_xlsx_numbered / at 13 / read_xlsx; $B/runs/R12-FIX3/census_*.tsv), 21:49-21:53Z:
  PRE and T each "98 numbered READ / 98 numbered13 READ / 98 read_xlsx READ"; `diff` -> "CENSUS IDENTICAL" (digests included). None newly refused.
## ANTI-WEAKENING: removed test lines = exactly the 6 moved pins (4 unit, 2 door), each kept verbatim in a comment "R12-RV2 X1 moved this pin";
  assert+raises: unit 33 -> 38, door 76 -> 79; collect-only over the 2 files: PRE 96 ids, T 105; "in PRE not in T": none (9 new: x1 x7, door x1 x2).
## PATCH: $B/patches/R12-final-on-f197e16.patch (copy of T without .git; `git add -A` against a COPY of the worktree's index — T's own index
  sha 9b60364d… unchanged before/after; `git diff --cached --binary HEAD`): 103,604 B, sha256 992d409e…; == `git -C T diff --binary HEAD` (cmp);
  `git apply --check` CLEAN on a `git archive f197e16 src tests`, and once applied == T's src and tests (diff -rq empty).
T at the end: HEAD f197e16, diff sha 992d409e2ee8, 14 status lines (xlsx_read.py, test_xlsx_read_numbered.py, test_lodestar_restore_api.py now MM).
End 21:54Z.
