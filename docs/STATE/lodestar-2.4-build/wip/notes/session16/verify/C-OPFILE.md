# C-OPFILE — operator-file probe of C' (lead A182). Notes as I go.
Started 2026-12-11T13:33:31Z. T = $B/wt/JOIN2 (f258dcdc + C' staged, no unstaged edits: git diff empty).
Read: _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181 (whole), LEAD-RULINGS-A182 (whole), lanes/SPL.md; C-REVIEW.md (partial: interaction read).
Scratch S = $B/scratch/C-OPFILE. Operator's file read ONLY from $B/scratch/operator/ (never copied; outputs only under S).

## Build
- copy: git archive HEAD | tar -x into S/copy; the 11 staged files written from the INDEX (git show :f) -> each cmp-equal to T's file.
- python tools/lodestar/build_lodestar.py in copy: "wrote lodestar/LODESTAR.pyz (1,931,148 bytes, 59 members)"; sha256 31b29c4d…627d; --check current.

## QC-3 assumptions (to attack)
A1 archive == T's staged tree (above: HOLDS by construction + cmp).
A2 the archive's bridge finds copy/tools/mpxj and Java 21 converts the operator's .mpp under 3.10 and 3.13 (test: the upload succeeds).
A3 the Text4 / Flag13 keys are what the studio's own form offers (read the option values from the served page, not guessed).
A4 the eight R-80 bars are DRAWN items under Text4 / Flag13 on this re-saved file (R-126: not the bytes of 12-10).
A5 the state's done_part is what the PPTX/PDF draw (cross-check: "Done part" shapes in the PPTX by item).
A6 the oracle is independent of the code: hand R-90 on the reader's segments + stored dates by my own arithmetic, AND the raw XML's
   assignment TimephasedData read by my own parser (worked days per task) for the gaps.

## QC-3 results (13:30-13:38Z)
- A1 HOLDS (copy's 11 staged files cmp-equal to T; T has no unstaged diff; archive --check current).
- A2 HOLDS: upload 200 under 3.10 (-I) and 3.13, 2,126 tasks; the bridge found copy/tools/mpxj (HOME, TMPDIR pointed into S).
- A3 HOLDS: the studio's own form offers lane `ext:188743740` "Swimlane (Text4)" (29 options) and include `ext:188743974` "Flag13" (18).
- A4 HOLDS: 18 drawn items, all eight R-80 UIDs among them (+ summaries 6446 / 6528 / 5570 drawn unshaded, R-84 (2)).
- A5 HOLDS: the PPTX and PDF "Done part:" shapes are exactly the items whose state done_part is not None (both True).
- A6: oracle = scripts/oracle.py: my own MSPDI parse (Start/Finish/Stop/%; assignment TimephasedData Type 1/2 with Value>0 merged
  into worked runs; holes holding a Mon-Fri date) + R-90's done point by Fraction arithmetic (half-up k of the drawn days); the
  predicate applied to the READER's segments; the raw runs as a calendar-free cross-check.
- RED FIRST (teeth of the probe): the BASE archive (git archive HEAD, no C', built in S/base: 1,860,692 bytes) driven the same way:
  `state_eq_hand_all_drawn False | notice_count 0 | notice_eq_hand False`; base done parts 6997 0.736842, 5541 0.767857,
  5540 0.767857, 5543 0.892857 (the shading R-80 faults); the four kept ones identical to C' (5542 .892857, 6531 .446809,
  6998 .771429, 6530 1.0). Then GREEN on C' (below). The undrawn-name detector's pattern finds each DRAWN name on the page (4/4).

## (a) the eight bars (reader + hand; out/oracle-313.json; dates per R-80's precedent, no names)
| UID | % | Stop | hand done point | reader segments (count) / stop before done pt | state done_part | hand |
| 6997 | 51 | 2025-02-07 | 2025-02-07 | 2: ends 2024-11-01, resumes 2025-01-06 -> stop | None | None |
| 5541 | 95 | 2025-01-10 | 2025-01-10 | 3: 11-01 / 12-05, 01-10 / 02-25 -> first stop before | None | None |
| 5540 | 88 | 2025-01-10 | 2025-01-10 | 3: 09-17 / 10-14, 01-10 / 02-11 -> first stop before | None | None |
| 5543 | 90 | 2025-02-07 | 2025-02-07 | 2: ends 2025-01-10, resumes 01-14 (Mon 13th) -> stop | None | None |
| 6530 | 100 | — | 2024-11-01 | () | 1.0 | 1.0 |
| 6531 | 45 | 2025-02-07 | 2025-02-07 | () | 0.446809 | 0.446809 |
| 5542 | 90 | 2025-02-07 | 2025-02-07 | () | 0.892857 | 0.892857 |
| 6998 | 79 | 2025-02-07 | 2025-02-07 | () | 0.771429 | 0.771429 |
withheld '' on all eight. Raw runs agree: the four have a hole holding a weekday before the done point; the kept four none.
The gaps equal R-80's (6997 11-04..01-03; 5541 11-04..12-04; 5540 09-18..10-11; 5543 01-13). All 18 drawn: state == hand (True).
Data date set to 2025-02-07 (the file's StatusDate): done parts identical before/after (True).

## (b) notice: one "unshaded" notice, "4 bars are drawn without shading: …", items Unique ID 6997, 5541, 5540, 5543 == the hand set
among the drawn (True). 23 undrawn tasks have >=2 segments or a withhold: none named on the page (UID pattern or name: []).

## (c) exports: pptx 14,379 B, pdf 7,323 B, xlsx 8,249 B (3.13 == 3.10 byte-identical). Done part shapes (PPTX and PDF alike):
5542, 6530, 6531, 6998; Done marks 5542, 6531, 6998 (6530 complete: check). Notice words in pptx/pdf/xlsx: none.
LOOKED (Read) at render/pptx-slide-1.png (LibreOffice of the PPTX) and render/pdf-slide-1.png (pdftoppm of the PDF): rows 1-3 (5541,
5540, 5543) and row 6 (6997) are plain single-tone bars with no dark part and no mark; row 0 (5542), row 7 (6998), row 9 (6531)
dark from their start to the red data-date line (Feb 7) then light; row 4 (6530) dark whole with the check. Legend unchanged
("Shaded: work done through the Stop date"), no new words on the slide. CROP: scratch/C-OPFILE/render/crop-pptx-eight-bars.png.

## (d) restore (fresh server each) from the xlsx, the pptx and the pdf: 200; drawn set same; every done_part same (four None,
four as before); notice 0; page has no "Bars drawn without shading"; re-export slide XML identical to the first export; no notice
words. Nothing invented.

## (e) 3.10 (-I) == 3.13: result.json identical key for key; the three exports byte-identical; the studio page HTML identical;
the oracle/reader JSON identical.

## LAW 1 / disk: server logs carry no task name (False). HOME/TMPDIR in S; S/tmp empty after; nothing written to T (status: the 11
staged files only). NOTE: Java writes its own /tmp/hsperfdata_root perf counters (JVM, ignores TMPDIR; binary counters, no schedule
content) — pre-existing bridge behaviour, not C'.
UNVERIFIED: MS Project's own screen for this re-save (no screenshot of it); Windows / real PowerPoint.
