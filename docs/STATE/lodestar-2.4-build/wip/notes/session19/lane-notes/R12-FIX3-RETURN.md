# R12-FIX3 RETURN (Opus high) — lane R R1+R2 loop 3: X1 refusal words + R12-RV2's unrun items. 21:20-21:41Z 2026-12-17. Notes: $B/notes/R12-FIX3.md
STATUS: DONE. lead_ruling_needed: (empty). T = $B/wt/R12 (f197e168 + builds, uncommitted); nothing committed/pushed; T's LODESTAR.pyz: REBUILD NEEDED.
X1 (src TEXT, reports/xlsx_read.py only; what is refused and the check order unchanged; default words, the operator's to change):
- first row (previous == 0): "the first row of a sheet has a number that cannot be read" / "… is numbered 0 (rows start at 1)" / "… is past Excel's last row (1,048,576)".
- later rows: "a row number that cannot be read follows row N" / "a row numbered 0 (rows start at 1) follows row N" / "a row past Excel's last row (1,048,576) follows row N";
  "rows out of order: row N follows row M"; "a cell reference that cannot be read is on row N" — every N written with separators (1,048,576).
- r="0": now "numbered 0", not "cannot be read". "²" still a bare ValueError (IMP-005 strict xfail held: 9 xfailed).
Pins: 3 moved BY NAME (old line in a comment, R-187): unit test_f1_…[both ids], unit n3[a row number past the last row], door test_f1_one_record…. Added: unit
test_x1_a_row_refusal_names_no_row_0_and_writes_every_row_number_one_way (11 cases x 2 widths), door test_x1_the_restore_toast_names_a_first_row_as_one_and_0_as_a_number (3).
Witnesses: unit PRE 25 failed / T 92 passed; door PRE 4 failed / T 29 passed (3.13.18). 3.10 == 3.13 for the words (reader alone).
Mutants (copies, own mutator, 163 tests): 9 of 9 RED BY NAME (first-row branch dropped / off-by-one, bare numbers x4, zero called unreadable, zero branch never, first-zero words swapped).
LAW 1: RV2's sentinel probe, 3 real doors x 14 placements on T: 42 of 42 no echo, stderr 0 B.
RV2's unrun items: gate statics in T — ruff check / format --check (2505) / mypy 2.3.1 + 2.5.0 (195 files) / bandit: all exit 0. Battery (30 files, one per run): 29 green,
test_pdf_export 2 red = pdfdetach, same 2 red on PRE (the machine's). F1 three-carrier probe (make pre-loop-2 -> 200, max row 1,048,600; take on T): xlsx refused
"…follows row 1,048,576", pptx + pdf "…list rows are numbered outside a sheet's rows.", session untouched x3. Archive rebuilt in a COPY: py310 23 passed, pyz 36 passed.
Anti-weakening: removed test lines = the 3 moved pins only (kept as comments); asserts 21->26 / 75->78; no test id lost (96 -> 121).
UNVERIFIED: the F1 take through the archive on 3.10 (src does not import on this 3.10; py310's 23 archive tests passed); the 41 other test files naming the doors (not in RV2's battery).
NOTES: POLARIS read_xlsx words unchanged by X1 (row words are numbered-reader only); ADR-0552 l.171 quotes old words (dated) — ADR to say loops 2+3 changed them; r="-1" stays "cannot be read" (true).
