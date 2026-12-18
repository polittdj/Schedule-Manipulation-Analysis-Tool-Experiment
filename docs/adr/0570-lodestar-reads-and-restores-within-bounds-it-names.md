# ADR-0570 — LODESTAR reads a schedule only as UTF-8, restores a record only within the bounds of a sheet and a nesting depth, heads each side of a comparison by its own file, and draws only the dates a slide can draw — every other input refused by name (lane R: R1 + R2 + R3 + R4)

**Status:** Accepted · **Date:** 2026-12-18 · **Extends:** ADR-0557 (the XER decoder establishes the encoding or
refuses by name — the MSPDI twin, for LODESTAR's reader), ADR-0423 (row numbers), ADR-0544 (every export restores its
slide) · **Part of:** ADR-0575 (LODESTAR 2.5.0, the unit) · **Rulings:** R-89, R-91, R-110 (D1, D2, H1, N3; backlog
H2, P1), R-177 (Q1, Q2, Q5, Q7, Q11, Q14, Q15), R-178 (answer 5 = R Q8), R-180 (Q3, Q4, Q6, Q9, Q10, Q10b, Q12, Q13,
Q16), R-184, R-185, R-189, R-190, R-192, R-193, R-194, R-195, R-196, R-197, R-198, R-199 (RVT), R-202 · **Version:**
LODESTAR 2.5.0 (`lodestar/LODESTAR.pyz` of the frozen head 419c1e0, sha256 `4f34c4f2…cf1b`) · package: 1.0.321, set
by the close-out (R-202 (b); `main` reads 1.0.320 on 2026-12-18; 419c1e0 still reads 1.0.320)

> Rulings and agents as ADR-0569's note says; RETURNs under `session19/lane-notes/` and `session20/lane-notes/`. Tree
> facts marked "(tree)" were checked by the writer against 419c1e0.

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
-> `OTHER_ENCODING_REFUSED`. The 3.10 module now reads a schedule (E-20, member digests, not zip bytes).

**R2 — the record** (`reports/session_payload.py`, `pptx_read`, `pdf_read`, `xlsx_read`, `lodestar/server.py`):
- one nesting bound, `MAX_JSON_DEPTH = 64` (tree: session_payload.py :170), checked by a flat scan BEFORE any parser
  recurses, at every door (record, alt text, `/api/title`, PDF attachment): "the record is nested deeper than any
  LODESTAR record";
- the scan's string token is bounded at `_ESCAPES_PER_MATCH = 256` escapes per match (tree :176), the rest continued by
  `_JSON_STRING_REST` (R-190 F-MEM, R12-FIX4);
- a record's rows: numbered inside 1 … 1,048,576 (`LAST_ROW`), no wider than 16,384 cells (`LAST_COLUMN`), grid
  (last row x widest) <= 20,000,000 cells (`MAX_PADDED_CELLS`) — the workbook door's own numbers, one source (Q15);
  refusals "numbered outside a sheet's rows" / "wider than a sheet" / "make a larger sheet than LODESTAR reads";
- the workbook reader's implicit row number is bounded like the explicit one (R-185 F1), and every reader refusal is
  fixed words, never the file's text (R-185 N3; R12-FIX3's row words: "the sheet's first row" / "the row after row N").

**R3 — the headings** (`reports/onepager_compare.py`, `reports/schedule_read.py`, `web/lodestar_schedule.py`,
`web/lodestar_studio.py`): each side of a Compare is headed by ITS OWN file's label (`Prior Stage (Text2)` / `Current
Phase (Text2)`); the Compare page carries a "Fields headed differently" notice (`HEADED_DIFFERENTLY`) only while the two
files head a field they BOTH chose differently (A-4: the day suffix is not a difference); a duration extra's LABEL carries
the day it is counted in — `Duration (d = 8 h)` — on the page, the workbook, the slide's extras run and the record (Q3).
Two refinements from the last src loop (R-195 … R-197):
- **P1** — `duration_day` (tree: schedule_read.py :2773) answers `""` when the day cannot be written to two decimals
  (`except ArithmeticError`, tree :2786): a `<MinutesPerDay>` of 6e27 or more names no day, where R3 as first built
  answered HTTP 500 at the mapping and upload doors (R34-V2 P1, R-195 remedy (a); no new refusal).
- **X2 as re-ruled (R-196, R-197 (1))** — a PRIOR column for a field the PRIOR does not choose keeps the pre-lane contract
  G34 ("Prior <CURRENT's label>", pinned by
  `test_lodestar_schedule_card.py::test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card`) and
  drops ONLY the day R3 added: "Prior Work", not "Prior Work (d = 10 h)" (`onepager_compare.extras_headers`,
  `_DAY_SUFFIX`, tree: onepager_compare.py :2797, :2814). A day borrowed from the other file is a false statement; the label contract stays.

**R4 — the dates** (`reports/onepager.py` `FIRST_DRAWN` / `LAST_DRAWN` / `can_draw` (tree :382-384), `onepager_risks`,
`web/onepager_actions`, `reports/session_payload`, `lodestar/intake`, `lodestar/server._preview`): a slide draws dates
from **0002-01-01 to 9998-12-31** only (Q9: the narrowest range that removes every measured 500). Outside it: a list row
or risk row is skipped by name; a schedule is refused at the door (task dates and its StatusDate, Q10b); the window and a
typed / proposed data date are not applied ("Date window not applied — …", "Data date not applied — …"); a record's data
date, window, rows and DD's `status_date` key are refused, the session untouched. Two refinements from the last loop:
- **X1** — a list row SKIPPED for its date keeps no note of how it would have been drawn (`_read_sheet`: the row's note
  is appended below the bound; R34-V2 X1, SRC-FIX item C).
- **P2 (pre-existing, NUMBERS)** — the page's scripts build a date with `new Date(0)` + `setUTCFullYear`, never
  `Date.UTC`, which reads a year below 100 as 1900 + y (tree: `lodestar_studio.js` :606-608 `addDays`,
  `lodestar_slide.js` :485-487 `days`): the data-date scrubber no longer commits a date 1,900 years off on a slide of
  years 0002-0099, inside the range R4's sentence names (R34-V2 P2; R-195: fix the JS, not "raise FIRST_DRAWN", which
  would move a ruled sentence to hide a defect).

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
| R12-FIX4 | Opus | F-MEM fixed (`_ESCAPES_PER_MATCH`); in-process 1 MiB TB +59.9 MiB / T +0.0 MiB (3.13); differential 6,046,617 exhaustive texts + 179,404 scan checks, 0 disagreements; 14 of 14 mutants red by name; T-A … T-E witnessed; it REJECTED the other verifier's remedies (B) and (E) on measurement: each moves a decision on damaged texts (R-192) |
| R12-RV3 (re-verify) | **Fable** | HOLDS: 0 decisions / 0 sentences moved over 12,093,235 exhaustive texts (length 0-9) + 246 door cases, 3.13 == 3.10; a 32,674 B PDF's restore peak 2,069 MB (TB) -> 121 MB (= f197e16); under RLIMIT_AS 1,500 MB TB "500", T "200 … larger than any slide's"; alt60.pptx (60 MiB alt text) T 312 / 307 MB (R-192) |
| Lead (carry-in f135412) | — | pyz 1,974,651 B; CI on f135412 12 of 12 success (R-193) |
| R34-B (R3 + R4 builder) | Opus | 47 witnesses (37 drawn_dates + 10 compare_headings) red on pristine ("33 failed, 4 passed"; 9 of 9 + W5b), green after; 41 of 42 mutants red by name, 1 equivalent (N-M6b); census 818 lines, `diff` 0; archive "1,998,458 bytes, 60 members", 3.10 == 3.13 DIGEST 85da0467… (R34-B RETURN) |
| R34-V1 (R3 + R4 first verifier) | **Fable** | 0 PRODUCT; 23 hostile dates x 72 doors: HEAD 159 of 1,656 cases (745 routes) answer 500, T 0 — 495 refusals in 8 fixed sentence forms, the hostile date echoed in 0; archive 662 cases 3.13 == 3.10; LAW 2: 360 of 360 exports byte-identical HEAD vs T (72 schedules), 117 carriers 525 door results 0 differ; 83 mutants 65 red, 18 survive (T1-T6, equivalents); DD's census on T == committed (R34-V1 RETURN, R-193) |
| R34-FIX1 (tests + one comment) | Sonnet | all 13 R34-V1 survivors (N8b N15b N15c N15d N14c N13b N12b N3b S7b F6 F10 F18 F19) red by name on their mutant, each by exactly the NEW witness; 19 new tests; the four witness modules 118 -> "137 passed"; X1 (the `FIRST_DRAWN` comment) rewritten, AST-proved equal; 0 lines removed (R34-FIX1 RETURN) |
| R34-RV1 (re-verify) | Opus | FIX1 HOLDS: 0 of 195 src files' AST differ; 20 mutants (V1's 13 + 7 of its own) 20 RED BY NAME, 0 survived; final patch 14 files, +1,426 / -25, sha256 `6afc6162…5078e` == T (R34-RV1 RETURN) |
| R34-V2 (second verifier) | **Fable** | R4's bound holds at every door it found: 0 HTTP 500 on T over **2,734 sessions and restores** (404 + 672 + 650 + 1,008) outside P1; pristine 525 + 3,458 x 500 on the two matrices that carry undrawable dates; nothing echoed; 3.13 == 3.10 through the rebuilt archive; decks without a duration extra byte-identical (122 / 122). FOUND: **P1** (created by R3: a `<MinutesPerDay>` of 6e27+ -> HTTP 500 at the mapping and upload doors, pristine 200 / 303), **P2** (pre-existing: `Date.UTC` maps a year below 100 to 1900 + y — "year-0050 … committed server today: 1950-02-27"), X1 (TEXT), T1-T6 (TEETH; 12 survivors, 5 answering 500 at the door), N1-N6; 35 mutants, 21 red by name, 2 equivalent, 12 survive. X2 of its draft WITHDRAWN to NOTE N6 (R-196) (R34-V2 RETURN) |
| SRC-FIX (the last src loop) | Opus | A (P1): RED on T "4 failed, 2 passed" -> module "19 passed"; the archive on 3.10.20 / 3.13.18: 6e27 -> '' heading. B (P2): every `Date.UTC` / `new Date(y, …)` in LODESTAR's five served scripts found (two sites, fixed); node: `addDays(+1)` over 3,651,000 days from 0002-01-01 == ms arithmetic (0 differ); browser witness `test_lodestar_scrub_years_browser.py` "4 failed, 4 passed" on T's scripts, "11 passed" after. C (X1): "2 failed" -> "2 passed". D (X2 narrowed): `'Prior Duration (d = 10 h)' != 'Prior Duration'` -> green, G34's pin still green. E (T1-T6): every V2 survivor red by name. 27 of 27 mutants red by name. Gate: 6,322 passed, 4 failed (the four known reds, red on pristine too), 4 skipped; archive in a copy 2,002,708 B, 60 members, 59 passed (SRC-FIX RETURN) |
| SRC-RV (re-verify, NUMBERS) | **Fable** | 0 PRODUCT; 0b4dac7 + FREEZE == T (3,826 files, 0 differ). A: 288 values, 82 digit lengths, **25,056 requests 0 x 500**, 0 headings wrong; red first on TB: **522 x 500**; the archive on 3.13.18 / 3.10.20 `-I` 0 x 500, outputs `diff`-empty. B (real Chromium 158): 786 slider steps 0 wrong (TB **394 wrong**), 44 keyboard commits 0 wrong (TB 24), the script's red line vs the server's x 66 / 0 wrong. D: the four re-headed headings exactly. LAW 2: 72 schedules x 2 mappings = 144 uploads, 3,456 state / export pairs: every difference ONLY a ruled wording, no slide count moved, UNEXPLAINED 0. DD's census == committed. T-1 / T-2 / T-3 TEETH (SRC-RV RETURN, R-198) |
| RVT-FIX / RVT-RV (tests only) | Sonnet / Opus | SRC-RV's T-1 (rvF5b: a part rounded to three places survives; Large Test File2's UID 7376, 78 %, a 2,762-day bar), T-2 (rvD5: a one-decimal day suffix), T-3 (rvC1: note order) each RED BY NAME in the folded tests, 200 older tests all survive each; +132 / -0 lines; 208 passed (RVT-RV RETURN, R-199) |
| Lead (aba695c, then 96097ce, then 419c1e0) | — | R3 + R4 + the last src loop carried in the freeze candidate aba695c (pushed 10:17Z), RVT's tests in 96097ce, the frozen head 419c1e0 (R-197, R-199, R-201) |

## What fell (QC-3)

- "Bounding `parse_date` itself" FELL (header detection) -> `can_draw` where a read date becomes drawn.
- "The data date needs no bound" FELL (A-2: a list ending 9998-12-31 + data date 9999-06-30 -> [500 x5]) -> Q10 flipped.
- "A flat scan, linear" (v1 regex) FELL (A-1 quadratic) -> v2's linear scan; then "v2's scan is flat in memory" FELL
  (F-MEM, A185's Fable R12-V2, R-190) -> the 256-escape cap. Two blind Fable second verifiers of one round disagreed on
  F-MEM (n = 2 for "one Fable second verifier is not exhaustive", R-190).
- "Bounding the row NUMBER closes H1's class" FELL (A-3 width x rows) -> the width and grid bounds (Q15).
- "R12-V1 N4: every row is bounded, so the grid's arithmetic holds" FELL to R12-RV1's F1 (the implicit row number).
- "The notice's words are true" FELL (fired on the day suffix) -> `_file_labels` (A-4).
- "R3 + R4 can run before DD" FELL (two FAILED hunks) -> after DD (Q11).
- "R-184 N8: both refuse" (3.10.0-3.10.6's int-digit difference) FELL: it is a 500 (R-189 N-2, below).
- R34-B: "the lower edge 0001-12-31 crashes" FELL (it drew; rows of 0001-03-01 crash) and "a 9999 finish on any task
  crashes" FELL (task 0, the summary, is never drawn) — the witnesses moved to what is true, the ruled bound kept (R-193).
- The card's "the R3 + R4 prototype applies with -3, no conflict" did NOT hold for the builder (`git apply -3` rc=1, the
  page_model hunk placed by hand after DD's W6 block) — the lead had run `--check`, not the apply (R34-B, R-193).
- **R3's heading as first built** FELL to R34-V2 P1 (a 500 the lane created) and to N6 (a borrowed day over an empty
  PRIOR column).
- **"The range 0002-01-01 … 9998-12-31 is sound"** held for the SERVER's arithmetic (R34-V1) and FELL for the PAGE's
  scripts (R34-V2 P2, `Date.UTC`): fixed in the scripts, the ruled range kept.
- **THE LEAD'S ERROR (R-196): R-195 was ruled from a DRAFT of R34-V2's return** (the file was on disk at 07:24Z; the agent
  notified ~07:50Z). What the final return changed: "0 HTTP 500 in 4,700+ cases" is WRONG -> 2,734 sessions and restores;
  X2 is WITHDRAWN as a TEXT finding (G34 pins the label; only the DAY is R3's); T5 is m32 alone; 35 mutants, 21 red by
  name. RULE from then: a RETURN is read only after its agent's notification.
- **R-195's X2 "BUILD" (with the brief's "or the CURRENT file's label" half)** FELL to G34: narrowed to the day only
  (R-196, R-197 (1)).
- Survived: E-08's mechanism / seam / one answer; "no committed schedule moves" (census, every run); "R1 + R2 are
  file-disjoint from DD and P" (measured); SRC-RV's LAW 2 population (every difference a ruled wording).

## DISCLOSED LIMITS (accepted and disclosed)

1. **R-184 N3 — the cell budget is per row set.** A Compare record carries three row sets, so a crafted record can hold
   the one lock about 3 x the 22.7 s Q15 was ruled on (memory does not add). A total budget would over-refuse the
   program's own maximal Compare export (6 + 6 + 8 columns x 1,048,576 = 20.97 M).
2. **R-189 N-2 — a workbook row number of 4,301+ digits, or a non-ASCII digit (`r="²"`), answers HTTP 500** "LODESTAR hit
   an unexpected error." at three doors (restore, list upload, risks upload), 3.13 == 3.10, no echo, session untouched —
   pre-existing (A0923-IMP-005's strict xfail; ADR-0423's `isdecimal` remedy does not close the digit-count shape, since
   `"9" * 4301` is decimal and `int()` raises). Also read, not refused: `r="٣"` / `r="３"` as row 3. R-184 N8's "both
   refuse" is CORRECTED to "a 500". Ruled OUT of 2.5.0 (R-194, R-8).
3. **R-189 N-1 — a record KEY is echoed, 20 characters**: "Nothing restored from export.pptx: the record's list slot
   'ZZSENTINELZZSENTINEL' is not one." Pre-existing, outside the diff. Ruled OUT of 2.5.0 (R-194, R-7).
4. **R-189 N-5 — one Compare record names its files in another ORDER by carrier** ("…from April.xlsx and March.xlsx"
   from a deck / PDF, "…from March.xlsx and April.xlsx" from a workbook; seen again on the hand-over by DELIVERY-PROBE,
   roles right); a record whose rows repeat a number or run backwards restores from a deck where the workbook reader
   refuses "rows out of order". Pre-existing. Ruled OUT of 2.5.0 (R-194, R-9).
5. **R-192 — the scan's cost on text outside a string**: any non-bracket text outside a string (letters, digits, spaces
   — a pretty-printed record's indentation) scans 3.1-3.6x slower per byte than before (8 MiB of letters 0.065 -> 0.235 s
   on 3.13); never the worst family. At the door, a 60 MiB alt text of letters: f197e16 0.44 s / T 2.46 s (R12-RV3 NOTE-1).
6. **R-184 N2 / Q14 — the PowerPoint and PDF doors' constant-factor cost**: a 60 MiB alt text of bracket pairs 0.46 s
   (f197e16) / 9.74 s (T); one 32 MiB PDF attachment 1.48 s -> 4.63 s; 64 candidates ~5 min (EXTRAPOLATED). Bounded by
   `pptx_read`'s 64 MiB and `pdf_read`'s 32 MiB caps (Q14: the cap unchanged).
7. **R-184 N5 — a 3,000-deep alt text restores 3 of 4 items with no word** (pre-existing toast gap). Ruled OUT of 2.5.0
   (R-194, R-10).
8. **Q1 — a schedule that declares US-ASCII or ISO-8859-1 over all-ASCII bytes is refused**, though it reads right today
   (0 of 42 tracked Project XML declare it). Fidelity first: a refusal by name beats a possible misreading.
9. **R4's ruled over-refusals** (R34-B N3, R34-V1 N2): a task whose START alone is in 9999 loaded and drew before and is
   refused now; year-1 dates from 0001-07-03 drew before and are skipped / refused now; a typed 9999-06-30 was set (0
   routes 500) and is refused; a record window 0001-12-31 … 0002-01-28 was taken and is now silently not taken. None of
   72 READ files reaches them. **R-96 / OLD-3**: a record whose window cannot be read restores with no window and the page
   does not say so — ruled OUT of 2.5.0 (R-194).
10. **The measured cost of the ruled Q3** (R-193 N1, R34-V2 N1, R-195; not in front of R-180 when it ruled): a chosen
    duration extra's label gains the day ("Duration (d = 8 h) 9.5 d") — **+10 characters per duration extra on EVERY bar
    label** (the run's total over R34-V2's population 306,428 -> 356,858 characters with one extra) — the slide is laid out
    again, and the slide count moves 2 -> 3 on 3 of 58 files under R34-V1's mapping (24Hour Calendar.mpp,
    Hard_File_updated3.mpp, Hard_File_updated3.mspdi.xml.gz; sum K 371 -> 374; placement differs on 53 of 58; a workbook
    column's width 10 -> 20); under another mapping (one swimlane per level-1 summary) 122 uploads moved 0 slide counts
    (R34-V2 N1). Decks with no duration extra are byte-identical. On the operator-sized files of the hand-over probe the
    count did not move (Timeline 1 -> 1, Compare 2 -> 2, DELIVERY-PROBE §7). **ASKED of the operator as question 3
    (default: keep as ruled); UNANSWERED at R-201 and at the hand-over; R-202 (d): it stands on its default, the day kept**
    — a "table headings only" answer would have re-opened the byte freeze (R-195). The operator's request for the next
    build moves added fields to the Excel export only (`session20/NEXT-BUILD-REQUEST.md`, the lead's reading 10), which
    takes these labels off the slide in that build.
11. **Q7 (backlog)**: a REAL workbook with a stray cell at row 1,048,576 builds the dense restore sheet on export (width 5:
    10.8 s, 13.7 MB). **R-110 H2 / OLD-1 (ruled OUT of 2.5.0, R-194)**: the render is quadratic in a register cell's
    length (32,767 characters 71 s). **R-110 P1 / OLD-2 (ruled OUT, R-194; UNVERIFIED by the lead)**: a POST with neither
    fetch metadata nor Origin switches the marking — what the verifier says IE 11 and Firefox before 70 send from another
    site; neither is a supported browser. **OLD-4 (ruled OUT)**: a record's data date that is a JSON number silently
    means the computer's date. **OLD-5 (ruled OUT, to be measured first in the follow-up)**: the risks upload answers 500
    on a 400-digit figure — status UNVERIFIED.
12. **The X-3 recursion figures** the bound rests on: 9,998 on 3.13 and 9,997 on 3.12 at four call depths; on 3.11 / 3.10
    994 at a script's top level, 973 from 20 frames deeper (R12-RV3; R12-RV1 saw 993-995 with stack depth, R-185) —
    "about 1,000". `MAX_JSON_DEPTH` 64 is far
    below every one.
13. **SRC-RV N-2 — item D strips the day by the label's WORDS** (the reports layer holds labels only): a crafted file
    whose text field is named `Text2 (d = 5 h)` (no alias) is headed `Prior Text2` over the empty column beside `Current
    Text2 (d = 5 h)`. No MS Project file writes such a name.
14. **A year of 0002-0099 is drawn with an m/d/yy label that reads as 20yy, and one typo reads two ways** — found AFTER
    the freeze by DELIVERY-PROBE (its item 2, PRODUCT, a NUMBERS display): a list cell "0026-03-28" or "Mar 28 0026" is
    read as year 26, drawn inside R4's range, and labelled "3/28/26" (caption "3/1/26 – 3/31/28", takeaway "— 26 to
    2028"), while "3/28/0026" is read as 2026 with no word. **Ruled OUT of 2.5.0 by R-202 (a) and DISCLOSED as a known
    issue**: told to the operator with the hand-over (`session20/test-build/TEST-BUILD.md`), who took the build with it
    listed; a fix is a src change, a follow-up item (the operator's next-build request does not name it). Whether the
    released 2.4.0 does the same: YES for all three spellings, measured after the hand-over — WP-4 measured a text cell
    "1/15/0099" read as 2099-01-15 by `reports.onepager.parse_date` on the released 2.4.0 archive and on this tree
    (WP4-RETURN, its NOTE); WP4-V ran the released 2.4.0 (bb33bd2) as a program and saw the ISO ("0026-03-28") and
    "Mar 28 0026" cells read as year 26 and labelled "3/28/26", exactly as 2.5 does (WP4-V-RETURN); the ADRs' verifier
    read the same at the parser on both archives. DELIVERY-PROBE itself had not run 2.4.0 on this input, so the hand-over
    note's "both also in the released 2.4.0" was unproven for two spellings when it was written, and true as measured.
15. **R34-4 — `web/lodestar_actions.today_or`** (an unbounded `date.fromisoformat`) has no caller: dead code, ruled OUT of
    2.5.0 (R-194).

## Default words, the operator's to change

The encoding refusals (`NOT_UTF8_REFUSED`, `OTHER_ENCODING_REFUSED`); `TOO_DEEP`; the three row-set sentences; the
reader's row words (R12-FIX3: "the sheet's first row", "the row after row N", "is numbered 0, and Excel's rows start at
1", "is past Excel's last row (1,048,576)", "rows out of order: row N follows row P"); `HEADED_DIFFERENTLY` and its
title "Fields headed differently"; the heading form "(d = 8 h)"; `OUTSIDE_DRAWN` "a slide draws dates from 0002-01-01 to
9998-12-31 only" (tree: onepager.py :384) and its eight sentence forms (R34-B N2: the record-key and record-row words are
the builder's, DDR-A left them unworded).

## POLARIS behaviour changes (R Q8 / R-178 answer 5; R-193 X2)

R4 changes POLARIS² through **FOUR** shared modules, not the two the ruling named (measured by R34-V1: `import
schedule_forensics.web.app`, then `sys.modules`):
- `reports/onepager.py` / `reports/onepager_risks.py`: a list row / a risk row dated outside 0002-01-01 … 9998-12-31 is
  skipped with a problem line on POLARIS's One-Pager too; and (SRC-FIX C) such a skipped row keeps no "drawn across the
  whole month" / "read as" note there either;
- `web/onepager_actions.py`: POLARIS's own routes call `set_today` and `parse_window` — a typed data date or a window
  outside the range is now refused on POLARIS too;
- `reports/session_payload.py`: a record's data date outside the range is refused and its window not taken on POLARIS's
  restore too.
`onepager_compare.py` (a defaulted field and parameter; item D's `_DAY_SUFFIX` strip, which bites only a label LODESTAR
added a day to) and `schedule_read.py` (two new functions, a refactor; `duration_day`) change nothing measured for
POLARIS. R1 + R2's `session_payload` / `xlsx_read` bounds and fixed words also reach POLARIS's One-Pager restore and
list readers (same modules). POLARIS One-Pager sample on R34's T: "444 passed in 213.44s" (R34-V1 §11). POLARIS's own
pages were not driven by R34-V2 or SRC-RV (paused; judged through the shared functions at LODESTAR's doors): UNVERIFIED
on POLARIS's pages. POLARIS's own static scripts (`timescale.js`, `gantt.js`, `drift.js`, `sra_jcl.js`) were read by
SRC-FIX for the `Date.UTC` class and NOT changed (out of brief; not in LODESTAR's archive).

## Consequences

- LODESTAR.pyz grows (1,962,306 -> 1,974,651 B at R1 + R2; 2,016,613 B, 60 members at the frozen head, which also holds
  DD, the icon and PRT).
- `tests/lodestar/test_lodestar_lane_s_dates.py` moved by name (Q16): edges 0002-01-01 / 9998-12-31, the old edges their
  own refused cases; asserts 23 -> 25. New: `test_lodestar_drawn_dates.py`, `test_lodestar_compare_headings.py`,
  `test_lodestar_scrub_years_browser.py`; RVT's three witnesses in `test_onepager_progress_layout.py` and its neighbours.
- Stage E backlog: `session20/stageF/STAGE-E-BACKLOG.md` R-1 … R-16, R34-1 … R34-7 (R34-1 … R34-3 since closed by
  R34-FIX1 / SRC-FIX); RVT-RV's X-a / X-b / X-c docstring wordings -> WP-3 (R-199).

## UNVERIFIED

- Windows / macOS (CI's runners hold the member-digest witness); Python 3.11 / 3.12 for P1's fix (Decimal's default
  context is the same; the archive was driven on 3.10.20 and 3.13.18); P2's fix in Firefox / Safari (chromium 158 only);
  the operator's own files (not in the container).
- TB's own peak for the 60 MiB alt text (not run; ~3.9 GB extrapolated).
- The browser batteries and the whole suite on R3 + R4's tree: CI is the judge (CI on 419c1e0 had not finished when
  this was written — read 17:26Z: 9 of 11 check runs success, `test (3.11)` / `test (3.13)` running; CI's final word is
  read off the pull request).
- R34-V2's N1 on the 11 Large Test File schedules in its one-lane condition (its run of them was not completed).
