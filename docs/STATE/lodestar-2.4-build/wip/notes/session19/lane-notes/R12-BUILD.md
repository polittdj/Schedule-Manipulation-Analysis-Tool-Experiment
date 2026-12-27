# Lane R — sub-stages R1 + R2 BUILD ROUND (session 19, lead A185): ONE builder, then the first verifier (Fable)

THE DESIGN: $B/R-design/DESIGN-R-v2.md (read WHOLE; where it says `$B/lanes/R-design/` read `$B/R-design/`), ruled for R1 + R2 by
R-177 (session19/LEAD-RULINGS-A185.md, in /home/user/b738/docs/STATE/lodestar-2.4-build/wip/notes/session19/). Testimony that fed
it: $B/R-design/DESIGN-R.md, ATTACK-R.md, $B/notes/R-D.md, R-A.md, R-F.md (+ RETURNs). The prototype $B/R-design/R-proto-v2.patch
covers R1-R4 on ba09ff5 (== 35bb85e code): take ONLY its R1 + R2 hunks (DESIGN-R-v2 §9's table names the functions) as a STARTING
POINT, not evidence. R3 (E-11 headings) and R4 (N3 dates) are NOT in this round (they wait for DD: two measured conflicts).
$B = /tmp/claude-0/s/288750596897/scratchpad/build. T = $B/wt/R12 = #738's head f197e16 (detached, pristine). Lane P is being
fixed in $B/wt/PB at the same time (do not touch it; your files are disjoint from P's, measured). Make a pristine COPY for RED runs.
IMPORT TRAP: the machine's editable install points at /home/user/b738/src. Every run sets `PYTHONPATH=<tree>/src:<tree>/tests`;
print `schedule_forensics.__file__` once. Python 3.10: `uv python find 3.10` (LODESTAR_PYTHON310 for test_lodestar_py310.py).
RULES: QC-1/2/3 (CLAUDE.md). Times from `date -u`. Every heredoc QUOTED. No tool call longer than ~4.5 min (long suites in the
background, output on disk, polled). Mutants in COPIES only. Do NOT rebuild lodestar/LODESTAR.pyz in T (the lead does at carry-in;
the lockstep reds are "REBUILD NEEDED"); build it in a COPY when you need the archive. Commit nothing; push nothing. LAW 1: no
schedule content in a log or an error; a refusal's words are fixed, never the input echoed. The machine has 4 CPUs and lane P's
browser batteries run beside you: keep your own runs serial (one pytest at a time) and re-run a browser timeout ALONE once.

ITEMS (R1 + R2 only): E-08-F2 (an MSPDI whose text is not UTF-8 is refused by name; a non-UTF-8 DECLARATION refused, Q1 + Q2),
E-20-F1 (a SCHEDULE read on Python 3.10 by a test CI runs; per-member digests, not zip bytes), R-110 D1 + D2 (one nesting bound
checked before any parser recurses, the LINEAR scan of A-1 — prove linear time on the 200 KB / 60 KB / PDF cases that hung v1),
R-110 H1 + A-3 (Q15: row number outside a sheet; a row wider than 16,384 cells; a grid over 20,000,000 cells — refused by name).
Q7 and Q14 are BACKLOG (not built). Words marked "default words, the operator's to change".

## STEP 1 — R12-B, the BUILDER (Opus high). Notes $B/notes/R12-B.md; RETURN $B/notes/R12-B-RETURN.md.
QC-3 first: list the premises R1 + R2 rest on and attack each on pristine T (f197e16) — each item RED through the real door (the
upload / each carrier's restore / the JSON API) on 3.13 AND 3.10 where the archive runs, printed line in your notes; an item that
does not reproduce is a finding for the lead. Then build R1 then R2 in T, each witness seen RED on a pristine copy first, GREEN
after; the design's mutants for R1 + R2 (E8-M1..M4, D-M1..M6, H-M1..M3 / M5, A1, A3 — §12 says they were designed, not run) each
RED BY NAME in copies; the census (every tracked schedule through `lodestar.intake.take`: 71 READ before and after, diff empty but
for path lines); the pins that move (§8, R1 + R2 rows only) BY NAME, the old line kept in a comment with R-177 as the reason.
GATE: ruff check . / ruff format --check . / mypy src/ / bandit -q -r src (exit code); every test file naming a thing you changed
(one per run); test_lodestar_py310.py with LODESTAR_PYTHON310 set on an archive rebuilt in a COPY; test_lodestar_pyz.py on that copy.
Return the files changed, witnesses red->green, mutants, census, gate lines, UNVERIFIED.

## STEP 2 — R12-V1, the FIRST VERIFIER (FABLE, effort high; ADR-0564's strongest-available first verifier). Notes $B/notes/R12-V1.md;
RETURN $B/notes/R12-V1-RETURN.md. Edits nothing tracked. Verify against DESIGN-R-v2 and R-177, NOT against the builder's notes
(read them after your own campaign is written): (1) `git -C T diff` WHOLE — only R1 + R2's files and functions; (2) every witness
red on a pristine f197e16 copy and green on T, 3.13 and 3.10; (3) your OWN mutant hunt on each refusal and bound (what can be
dropped, off-by-one'd or reordered with no test going red?), in copies; (4) A-1's linear time re-measured (and a case of your own
that might be super-linear); (5) a refusal never echoes input (LAW 1) — read every new message and grep the logs; (6) the census;
(7) the moved pins read one by one (anti-weakening); (8) the gate. Each finding PRODUCT / TEETH / TEXT / NOTE with reproducer and
printed line. lead_ruling_needed = one-line list of PRODUCT / TEETH ids, else empty.

## FIX LOOP (R-184) — R12-FIX1 (Sonnet 5.5, anti-weakening) -> R12-RV1 (Opus high) -> R12-V2 (FABLE high, the NUMBERS second verifier)
Read notes/R12-V1.md + R12-V1-RETURN.md WHOLE (probes $B/scratch/R12-V1/probes/, mutant trees $B/scratch/R12-V1/mut/).
- R12-FIX1 (tests + text ONLY; no src code line): T1 — W16b gains the two separating ids (the wide row SECOND:
  [[1,["h"]*5],[2,["a"]*300],[100000,["b"]]]; the largest row number FIRST: [[1048576,["b"]],[1,["a"]*20]]); mutants H9 / H10 RED BY
  NAME (in copies). T2 — the risk register's width and grid refusals witnessed (two ids); H11 / H12 RED BY NAME. T3 — a POPULATION
  case: every codec alias Python's `encodings` knows that is not spelled UTF-8 (case-insensitively, with or without the hyphen per
  Q2's ruling) is refused by OTHER_ENCODING_REFUSED; E13 RED BY NAME. N4 — a pin that RESTORE_COLUMNS x 1,048,576 stays under the
  grid budget (MAX_PADDED_CELLS), so a wider restore sheet cannot reopen A-3 in silence; a mutant widening RESTORE_COLUMNS past 19
  RED BY NAME. TEXT: X1 lodestar/intake.py's module docstring l.26-29 (the reader now refuses, it does not garble — make it true);
  X2 the "about 20,000" levels -> the measured figures (3.13 9,998; 3.12 9,997; 3.11 993; 3.10 994 — say measured where); X3 the W13
  docstring says truthfully which interpreters its recursion-limit emulation bites on (3.11 only) and that py310's W10 holds the
  rest; X4 the three _check_rows sentences marked "default words, the operator's to change" in src (a comment, like the others);
  X5 test_schedule_read.py's "Seen red" paragraph made true. Anti-weakening: no existing assert deleted or changed; R12-B's and
  R12-V1's killed mutants stay red. STOP on any behaviour change. Notes $B/notes/R12-FIX1.md; RETURN R12-FIX1-RETURN.md.
- R12-RV1 (Opus high): re-verify (diff since R12-B's tree whole; each new witness red on the pre-fix tree where it should be, green
  after; T1/T2/T3/N4 mutants red by name with YOUR OWN mutator; the texts true; anti-weakening). RETURN R12-RV1-RETURN.md.
- R12-V2 (FABLE high): the NUMBERS second verifier on the final tree, STEP 2's list (1)-(8), BLIND to R12-B / R12-V1 / R12-FIX1 /
  R12-RV1 notes until your own campaign is written. Notes $B/notes/R12-V2.md; RETURN R12-V2-RETURN.md.

## FIX LOOP 2 (R-185) — R12-FIX2 (OPUS high: a src behaviour change) -> R12-RV2 (Opus high) -> R12-V2 (FABLE, as above)
Read notes/R12-RV1.md + R12-RV1-RETURN.md WHOLE (probe $B/scratch/R12-RV1/probes/excel_rows.py).
- F1 (PRODUCT, pre-existing; R-110 H1 / A-3's class through the Excel carrier): `reports/xlsx_read._row_number` caps a row number
  only where `r=` is given; a `<row>` without `r=` is numbered previous + 1 without bound, so the restore door takes a record the
  PowerPoint door refuses and the export writes past Excel's last row. FIX: the implicit number is bounded exactly as the explicit
  one (past 1,048,576 -> refused); then show, through the REAL restore door, that the excel_rows.py workbook is REFUSED (not 200),
  that the same record through PowerPoint is refused too (one record, refused at every carrier — say which words each carrier
  shows; different carriers may keep their own fixed sentence, as R12-B's N2 measured), that a legitimate own-export workbook at
  1,048,576 rows still restores, and that the grid budget then holds on the Excel carrier BY ARITHMETIC (RESTORE_COLUMNS x 1,048,576
  < MAX_PADDED_CELLS — the N4 pin's docstring (F2) becomes TRUE; re-read it and make it say exactly what holds). Witness red on T
  first, green after; mutant (the implicit bound dropped) RED BY NAME. 3.10 = 3.13 on a rebuilt archive (copy).
- N3 (refusal words echo input): `_row_number` / `_ref_column` (and every other XlsxError in xlsx_read whose text interpolates
  file content) put the file's own text into a message the restore toast shows. Make each such message FIXED words (a position
  number the code computed may stay; the file's string may not). Grep the module for every f-string XlsxError; witness: a
  workbook whose bad `r=` is a sentinel string -> the toast does not contain the sentinel; mutant restoring the echo RED BY NAME.
  Pins that quote the old messages move BY NAME (old line in a comment, R-185).
- STOP if the fix needs a file other than xlsx_read.py + tests. Notes $B/notes/R12-FIX2.md; RETURN R12-FIX2-RETURN.md.
- R12-RV2 (Opus high): re-verify loop 2 (diff since R12-FIX1's tree whole; witnesses red -> green; your own mutants; the census of
  every tracked .xlsx through read/restore unchanged — none of the committed workbooks may become refused: run them ALL; the N3
  sentinel; anti-weakening). RETURN R12-RV2-RETURN.md.
- Then R12-V2 (Fable) as above, on the final tree.
