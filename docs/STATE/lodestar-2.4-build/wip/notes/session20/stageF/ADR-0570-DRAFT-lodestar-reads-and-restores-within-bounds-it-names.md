# ADR-0570 — LODESTAR reads a schedule only as UTF-8, restores a record only within the bounds of a sheet and a nesting depth, heads each side of a comparison by its own file, and draws only the dates a slide can draw — every other input refused by name (lane R: R1 + R2 + R3 + R4)

> DRAFT by STAGE-F-DRAFT, 2026-12-18. Number: the next after lane P's draft (0569); see that draft's note on numbering.
> **R3 + R4 are NOT final at this writing:** their tests-only loop (R34-FIX1 Sonnet -> R34-RV1 Opus -> R34-V2 FABLE second
> verifier, wf_4939646c-c30, launched 05:50Z, R-193) is running, and R3 + R4 are not carried onto #738 (HEAD 781091f has
> no `FIRST_DRAWN` in `reports/onepager.py`, tree). Every `{{R34 …}}` placeholder below is filled from that loop's returns.

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0557 (the XER decoder establishes the encoding or
refuses by name — the MSPDI twin, for LODESTAR's reader), ADR-0423 (row numbers), ADR-0544 (every export restores its
slide) · **Rulings:** R-89, R-91, R-110 (D1, D2, H1, N3; backlog H2, P1), R-177 (Q1, Q2, Q5, Q7, Q11, Q14, Q15),
R-178 (answer 5 = R Q8), R-180 (Q3, Q4, Q6, Q9, Q10, Q10b, Q12, Q13, Q16), R-184, R-185, R-189, R-190, R-192, R-193 ·
**Version:** LODESTAR {{LODESTAR_VERSION}} / package {{PKG_VERSION}}

## Context — the defects, red on #738 through the real door (DESIGN-R-v2 §0)

| Item | Red on T (printed) |
| --- | --- |
| E-08-F2 | a windows-1252 / ISO-8859-1 / Latin-1 MSPDI read as "16 tasks" with 37-45 U+FFFD on the page; `Caf� se�al` |
| E-11-F1 | Compare page and workbook headed PRIOR's values `Prior Phase (Text2)` when PRIOR's file heads Text2 "Stage"; no word |
| E-11-F2 | `9.5 d` beside `7.6 d` for ONE stored 4,560 minutes (8 h vs 10 h day), no day named |
| E-20-F1 | E-20's M2 (the reader calling `date.fromisoformat("20270101")`) survived the 3.10 module ("11 passed") |
| R-110 D1 | a record nested 1,100+ deep: 3.13 restores it, 3.10 says "the record is not JSON" (false) — one input, two answers |
| R-110 D2 | alt text / `/api/title` / PDF attachment 1,100-3,000 deep: HTTP 500 on 3.10 |
| R-110 H1 (+A-3) | a record row number 10**400 restored, then the workbook export never answers and `/quit` times out; a 60 KB record 20,000 cells wide, last row 100,000: export OOM-killed |
| R-185 F1 (pre-existing) | `xlsx_read._row_number` bounded only an explicit `r=`: the program's own export with its last restore row moved past 1,048,600 empty rows RESTORED (200) and wrote past Excel's last row (13.7 MB, 10.1 s, 1.1 GB peak) |
| R-185 N3 | refusal words echoed the file's text ("unreadable row number r='…'", "unknown encoding: ZZSENTINEL") into the toast |
| R-110 N3 (+A-2) | a window, a list cell, a risk row, a schedule task, a typed / restored data date in year 9999 (near the data) or year 1: every door 500 |

## Decision

**R1 — the reader** (`reports/schedule_read.py`): an MS Project XML is read as UTF-8 only. Bytes that are not UTF-8 ->
`NOT_UTF8_REFUSED`; a declaration naming another encoding (even over all-ASCII bytes, Q1; `UTF8` without the hyphen, Q2)
-> `OTHER_ENCODING_REFUSED` (tree :689-697). The 3.10 module now reads a schedule (E-20, member digests, not zip bytes).

**R2 — the record** (`reports/session_payload.py`, `pptx_read`, `pdf_read`, `xlsx_read`, `lodestar/server.py`):
- one nesting bound, `MAX_JSON_DEPTH = 64`, checked by a flat scan BEFORE any parser recurses, at every door (record,
  alt text, `/api/title`, PDF attachment): "the record is nested deeper than any LODESTAR record" (tree :165, :192);
- the scan's string token is bounded at `_ESCAPES_PER_MATCH = 256` escapes per match, the rest continued by
  `_JSON_STRING_REST` (R-190 F-MEM, R12-FIX4) (tree :171, :187);
- a record's rows: numbered inside 1 … 1,048,576 (`LAST_ROW`), no wider than 16,384 cells (`LAST_COLUMN`), grid
  (last row x widest) <= 20,000,000 cells (`MAX_PADDED_CELLS`) — the workbook door's own numbers, one source (Q15; tree
  xlsx_read.py :64-72); refusals "numbered outside a sheet's rows" / "wider than a sheet" / "make a larger sheet than
  LODESTAR reads";
- the workbook reader's implicit row number is bounded like the explicit one (R-185 F1), and every reader refusal is
  fixed words, never the file's text (R-185 N3; R12-FIX3's row words: "the sheet's first row" / "the row after row N").

**R3 — the headings** (`reports/onepager_compare.py`, `reports/schedule_read.py`, `web/lodestar_schedule.py`,
`web/lodestar_studio.py`): each side of a Compare is headed by ITS OWN file's label (`Prior Stage (Text2)` / `Current
Phase (Text2)`); the Compare page carries a "Fields headed differently" notice (`HEADED_DIFFERENTLY`) only while the two
files head a field they BOTH chose differently (A-4: the day suffix is not a difference); a duration extra's LABEL carries
the day it is counted in — `Duration (d = 8 h)` — on the page, the workbook, the slide's extras run and the record (Q3).

**R4 — the dates** (`reports/onepager.py` `FIRST_DRAWN` / `LAST_DRAWN` / `can_draw`, `onepager_risks`, `web/onepager_actions`,
`reports/session_payload`, `lodestar/intake`, `lodestar/server._preview`): a slide draws dates from **0002-01-01 to
9998-12-31** only (Q9: the narrowest range that removes every measured 500). Outside it: a list row or risk row is skipped
by name; a schedule is refused at the door (task dates and its StatusDate, Q10b); the window and a typed / proposed data
date are not applied ("Date window not applied — …", "Data date not applied — …"); a record's data date, window, rows and
DD's `status_date` key are refused, the session untouched.

## What was measured (figures as the returns print them)

| Agent | Model | What |
| --- | --- | --- |
| R12-B (builder) | Opus | 18 premises survived on pristine (3.13 + 3.10); encoding 13f -> 23p; bounds 18f -> 22p; restore_api W15 4f -> 20p; py310 6f -> 23p on a rebuilt copy (R-184) |
| R12-V1 (first verifier) | **Fable** (ADR-0564 met) | diff only §9's R1 / R2 functions; 3.10 == 3.11 == 3.12 == 3.13 digests; A-1 linear (8x size -> 4.4-13x time, 8 MiB worst 2.35 s / 3.28 s); fuzz 6,000 docs 0 disagreements; census 103 files READ 72 / REFUSED 31 identical (R-184) |
| R12-FIX1 / R12-RV1 | Sonnet / Opus | T1-T3 (606 codec names on 3.13), N4 pin, X1-X5; every new check red by name; RV1 F1 PRODUCT (pre-existing) + N3 (R-185) |
| R12-FIX2 / R12-RV2 | Opus / Opus | F1: one record in three carriers — xlsx refused by the reader's sentence, pptx / pdf "the record's list rows are numbered outside a sheet's rows", session untouched; N3: 8 of 8 "ECHO in: none" at three doors (R12-FIX2 RETURN) |
| R12-FIX3 | Opus | X1 words: PRE probe "X1 FAILS: 10" -> "X1 FAILS: 0" on 3.13.18 and 3.10.20 and from the archive; 8 of 8 mutants red by name |
| R12-V2 (second verifier, this run) | **Fable** | 0 PRODUCT; census 922 lines f197e16 vs T `diff` 0; 72 schedules READ; 368 MSPDI byte forms: READ only UTF-8 bytes declaring UTF-8 or nothing; one digest 35c922447f4b… on 3.10.20 == 3.11.18 == 3.12.3 == 3.13.18; LAW 1: 80 sentinel placements, 1 echo (N-1, pre-existing), 0 statuses >= 500; T-A … T-E (R-189) |
| R12-V2 (A185's blind run) | **Fable** | F-MEM: the depth scan kept one regex repeat frame per escape — a 31 KB PDF peaked the server at 2,065 MB (pristine 137 MB); under a 1,500 MB limit a named refusal became a 500 (R-190) |
| R12-FIX4 | Opus | F-MEM fixed (E5); in-process 1 MiB TB +59.9 MiB / T +0.0 MiB (3.13); differential 6,046,617 exhaustive texts + 179,404 scan checks, 0 disagreements; 14 of 14 mutants red by name; T-A … T-E witnessed |
| R12-RV3 (re-verify) | **Fable** | HOLDS: 0 decisions / 0 sentences moved over 12,093,235 exhaustive texts (length 0-9) + 246 door cases, 3.13 == 3.10; a 32,674 B PDF's restore peak 2,069 MB (TB) -> 121 MB (= f197e16); under RLIMIT_AS 1,500 MB TB "500", T "200 … larger than any slide's"; alt60.pptx (60 MiB alt text) T 312 / 307 MB (R-192) |
| Lead (carry-in f135412) | — | pyz 1,974,651 B; CI on f135412 12 of 12 success (R-193) |
| R34-B (R3 + R4 builder) | Opus | 47 witnesses (37 drawn_dates + 10 compare_headings) red on pristine ("33 failed, 4 passed"; 9 of 9 + W5b), green after; 41 of 42 mutants red by name, 1 equivalent (N-M6b); census 818 lines, `diff` 0; archive "1,998,458 bytes, 60 members", 3.10 == 3.13 DIGEST 85da0467… (R34-B RETURN) |
| R34-V1 (R3 + R4 first verifier) | **Fable** | 0 PRODUCT; 23 hostile dates x 72 doors: HEAD 159 of 1,656 cases (745 routes) answer 500, T 0 — 495 refusals in 8 fixed sentence forms, the hostile date echoed in 0; archive 662 cases 3.13 == 3.10; LAW 2: 360 of 360 exports byte-identical HEAD vs T (72 schedules), 117 carriers 525 door results 0 differ; 83 mutants 65 red, 18 survive (T1-T6, equivalents); DD's census on T == committed (R34-V1 RETURN, R-193) |
| R34-FIX1 / R34-RV1 / R34-V2 | Sonnet / Opus / **Fable** | {{R34 loop: T1 (seven door-500 survivors), T2-T6, X1 — each red by name; the second verifier's verdict}} |
| Lead (carry-in of R3 + R4) | — | {{commit, pyz size / members, installers' pin, CI 12/12}} |

## What fell (QC-3)

- "Bounding `parse_date` itself" FELL (header detection) -> `can_draw` where a read date becomes drawn.
- "The data date needs no bound" FELL (A-2: a list ending 9998-12-31 + data date 9999-06-30 -> [500 x5]) -> Q10 flipped.
- "A flat scan, linear" (v1 regex) FELL (A-1 quadratic) -> v2's linear scan; then "v2's scan is flat in memory" FELL
  (F-MEM, A185's Fable R12-V2, R-190) -> the 256-escape cap.
- "Bounding the row NUMBER closes H1's class" FELL (A-3 width x rows) -> the width and grid bounds (Q15).
- "R12-V1 N4: every row is bounded, so the grid's arithmetic holds" FELL to R12-RV1's F1 (the implicit row number).
- "The notice's words are true" FELL (fired on the day suffix) -> `_file_labels` (A-4).
- "R3 + R4 can run before DD" FELL (two FAILED hunks) -> after DD (Q11).
- "R-184 N8: both refuse" (3.10.0-3.10.6's int-digit difference) FELL: it is a 500 (R-189 N-2, below).
- R34-B: "the lower edge 0001-12-31 crashes" FELL (it drew; rows of 0001-03-01 crash) and "a 9999 finish on any task
  crashes" FELL (task 0, the summary, is never drawn) — the witnesses moved to what is true, the ruled bound kept (R-193).
- The card's "the R3 + R4 prototype applies with -3, no conflict" did NOT hold for the builder (`git apply -3` rc=1, the
  page_model hunk placed by hand after DD's W6 block) (R34-B N1, R-193).
- Survived: E-08's mechanism / seam / one answer; "no committed schedule moves" (census, every run); "R1 + R2 are
  file-disjoint from DD and P" (measured).

## DISCLOSED LIMITS (accepted and disclosed)

1. **R-184 N3 — the cell budget is per row set.** A Compare record carries three row sets, so a crafted record can hold
   the one lock about 3 x the 22.7 s Q15 was ruled on (memory does not add). A total budget would over-refuse the
   program's own maximal Compare export (6 + 6 + 8 columns x 1,048,576 = 20.97 M).
2. **R-189 N-2 — a workbook row number of 4,301+ digits, or a non-ASCII digit (`r="²"`), answers HTTP 500** "LODESTAR hit
   an unexpected error." at three doors (restore, list upload, risks upload), 3.13 == 3.10, no echo, session untouched —
   pre-existing (A0923-IMP-005's strict xfail; ADR-0423's `isdecimal` remedy does not close the digit-count shape, since
   `"9" * 4301` is decimal and `int()` raises). Also read, not refused: `r="٣"` / `r="３"` as row 3. R-184 N8's "both
   refuse" is CORRECTED to "a 500". Re-measured at f197e16's own door by R12-RV3 (NOTE-3).
3. **R-189 N-1 — a record KEY is echoed, 20 characters**: "Nothing restored from export.pptx: the record's list slot
   'ZZSENTINELZZSENTINEL' is not one." Pre-existing, outside the diff (tree: session_payload.py :541; R12-V2 cited :502
   on its tree).
4. **R-189 N-5 — one Compare record names its files in another ORDER by carrier** ("…from April.xlsx and March.xlsx"
   from a deck / PDF, "…from March.xlsx and April.xlsx" from a workbook); a record whose rows repeat a number or run
   backwards restores from a deck where the workbook reader refuses "rows out of order". Pre-existing.
5. **R-192 — the scan's cost on text outside a string**: any non-bracket text outside a string (letters, digits, spaces
   — a pretty-printed record's indentation) scans 3.1-3.6x slower per byte than before (8 MiB of letters 0.065 -> 0.235 s
   on 3.13); never the worst family. At the door, a 60 MiB alt text of letters: f197e16 0.44 s / T 2.46 s (R12-RV3 NOTE-1).
6. **R-184 N2 / Q14 — the PowerPoint and PDF doors' constant-factor cost**: a 60 MiB alt text of bracket pairs 0.46 s
   (f197e16) / 9.74 s (T); one 32 MiB PDF attachment 1.48 s -> 4.63 s; 64 candidates ~5 min (EXTRAPOLATED). Bounded by
   `pptx_read`'s 64 MiB and `pdf_read`'s 32 MiB caps (Q14: the cap unchanged).
7. **R-184 N5 — a 3,000-deep alt text now restores 3 of 4 items with no word** (pre-existing toast gap).
8. **Q1 — a schedule that declares US-ASCII or ISO-8859-1 over all-ASCII bytes is refused**, though it reads right today
   (0 of 42 tracked Project XML declare it). Fidelity first: a refusal by name beats a possible misreading.
9. **R4's ruled over-refusals** (R34-B N3, R34-V1 N2): a task whose START alone is in 9999 loaded and drew before and is
   refused now; year-1 dates from 0001-07-03 drew before and are skipped / refused now; a typed 9999-06-30 was set (0
   routes 500) and is refused; a record window 0001-12-31 … 0002-01-28 was taken and is now silently not taken (R-96's
   "say so" is backlog). None of 72 READ files reaches them.
10. **R-193 N1 — the measured cost of the ruled Q3** (not in front of R-180 when it ruled): a chosen duration extra's
    label gains the day ("Duration (d = 8 h) 9.5 d"), the slide is laid out again, and the slide count moves 2 -> 3 on 3 of
    58 files (24Hour Calendar.mpp, Hard_File_updated3.mpp, Hard_File_updated3.mspdi.xml.gz; sum K 371 -> 374); placement
    differs on 53 of 58; a workbook column's width 10 -> 20. Decks with no duration extra are byte-identical (360 of 360).
    ASKED of the operator (question 3, default: keep as ruled) — {{the operator's answer}}.
11. **Q7 (backlog)**: a REAL workbook with a stray cell at row 1,048,576 builds the dense restore sheet on export (width 5:
    10.8 s, 13.7 MB). **R-110 H2 (backlog)**: the render is quadratic in a register cell's length (32,767 characters 71 s).
    **R-110 P1 (backlog, UNVERIFIED by the lead)**: a POST with neither fetch metadata nor Origin switches the marking —
    what the verifier says IE 11 and Firefox before 70 send from another site; neither is a supported browser.
12. **The X-3 recursion figures** the bound rests on: 9,998 on 3.13 and 9,997 on 3.12 at four call depths; on 3.11 / 3.10
    994 at a script's top level, 972-973 from 20 frames deeper (R12-RV3) — "about 1,000". `MAX_JSON_DEPTH` 64 is far
    below every one.

## Default words, the operator's to change

The encoding refusals (`NOT_UTF8_REFUSED`, `OTHER_ENCODING_REFUSED`); `TOO_DEEP`; the three row-set sentences; the
reader's row words (R12-FIX3: "the sheet's first row", "the row after row N", "is numbered 0, and Excel's rows start at
1", "is past Excel's last row (1,048,576)", "rows out of order: row N follows row P"); `HEADED_DIFFERENTLY` and its
title "Fields headed differently"; the heading form "(d = 8 h)"; `OUTSIDE_DRAWN` "a slide draws dates from 0002-01-01 to
9998-12-31 only" and its eight sentence forms (R34-B N2: the record-key and record-row words are the builder's, DDR-A left
them unworded).

## POLARIS behaviour changes (R Q8 / R-178 answer 5; R34-V1 X2)

R4 changes POLARIS² through **FOUR** shared modules, not the two the ruling named (measured: `import
schedule_forensics.web.app`, then `sys.modules`):
- `reports/onepager.py` / `reports/onepager_risks.py`: a list row / a risk row dated outside 0002-01-01 … 9998-12-31 is
  skipped with a problem line on POLARIS's One-Pager too;
- `web/onepager_actions.py`: POLARIS's own routes call `set_today` (web/app.py :4359, :4454) and `parse_window` — a typed
  data date or a window outside the range is now refused on POLARIS too;
- `reports/session_payload.py`: a record's data date outside the range is refused and its window not taken on POLARIS's
  restore too.
`onepager_compare.py` (a defaulted field and parameter) and `schedule_read.py` (two new functions, a refactor) change
nothing for POLARIS. R1 + R2's `session_payload` / `xlsx_read` bounds and fixed words also reach POLARIS's One-Pager
restore and list readers (same modules). POLARIS One-Pager sample on R34's T: "444 passed in 213.44s" (R34-V1 §11).

## Consequences

- LODESTAR.pyz grows (1,962,306 -> 1,974,651 B at R1 + R2; R3 + R4's copy 1,998,458 B, 60 members).
- `tests/lodestar/test_lodestar_lane_s_dates.py` moved by name (Q16): edges 0002-01-01 / 9998-12-31, the old edges their
  own refused cases; asserts 23 -> 25.
- Stage E backlog: STAGE-E-BACKLOG.md R-1 … R-16.

## UNVERIFIED

- Windows / macOS (CI's runners hold the member-digest witness); the operator's own files (not in the container).
- A date-STYLED numeric Excel cell at the calendar's edges (serial 2,958,465): a workbook written by Excel itself with
  12/31/9999 would settle it (R34-V1 §10).
- TB's own peak for the 60 MiB alt text (not run; ~3.9 GB extrapolated).
- The browser batteries and the whole suite on R3 + R4's tree: CI is the judge.
