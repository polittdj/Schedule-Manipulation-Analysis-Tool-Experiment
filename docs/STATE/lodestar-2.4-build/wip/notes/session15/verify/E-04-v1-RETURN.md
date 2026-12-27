# E-04 v1 RETURN — the source line on every sheet (head c664873d, 2026-12-10 15:35Z)

COUNTS: 12 entries — HOLDS 11 · FAILS 1 (LAW1-S01, scoped) · MOOT 0 · UNVERIFIED 0. Findings: PRODUCT 1 · TEETH 0 · TEXT 2 · NOTE 2.
Mutants: 22 product + 1 test-side, all red by name, 0 survived.

PRODUCT
- **E-04-F1 (LAW 1).** A LODESTAR DECK (K >= 2) printed on paper shorter than Letter / A4 (Executive, B5, A5, Statement), or on
  A4 at 103 % / Letter at 110 % scale, puts each WHOLE SLIDE on a sheet with NO marking strip and no source line.
  `probe5.py`: "Executive landscape: 7 physical sheets; strips/sheet [1, 0, 1, 0, 1, 0, 1]" (`out/exec-2.png`). Cause:
  `lodestar_studio.css` `.ls-print-page{height:7.3in}`. K = 1 and POLARIS² (A5) are fine. Known only as a page count (ATTACK-347); never ruled.

TEXT
- T1: `test_no_surface_of_a_schedule_session_calls_it_a_list_or_its_tasks_rows` and TABLE's reason for `compare_source` are false of a schedule pair's line ("121 rows").
- T2: `test_the_slides_and_the_sheets_carry_the_marks_as_text` says "K = 1, on both pages"; no Compare K = 1 id.

NOTE
- N1: a real Chromium upload spells a quote in a file name `%22` on the line (both programs; LAW 1 holds).
- N2: POLARIS² has no One-Pager PDF route; the empty studio prints a blank sheet; NUM-396's "22 calls" is 76 today.

HELD (hand counts by my own window rule; PDFs read with pdftotext): line == state == boot block == pptx == export pdf == every
printed sheet, ONE per sheet, 2 strips, K = 1 and K = 3, window and none, Letter and A4, both programs; names cut at 120 whole on
Letter / A4 / Legal; preview / demo at print; the clock's date; sentinel nowhere; list-005 110 on 58/52; compare-068 97 on
35/30/32; pair 41/41/39 vs 45/45/31; the real SSI pair 185 / 31 / 29.

UNVERIFIED: the literal "783 -> 320" (mapping, window unrecorded); a real printer / dialog / Firefox / Safari; F1 on
POLARIS² beyond A5; log / disk sinks of a hostile file name.

DO NOT REPEAT: probes 1-10 (`scratch/E-04/`) and the 23 mutants. A second verifier attacks F1 only.
