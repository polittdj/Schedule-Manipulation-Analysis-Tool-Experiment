# Attack on the stage-C plan — lens `law2` (numbers). Skeptic SKC2, session 7 (A173)

Started 2026-12-04 20:06Z (`date -u`). I did not write the plan. Tree attacked: `$B/wt/Cmaps` (detached `0fa9be0a`), read-only —
`git status --short` empty after every probe. Probes and outputs: `$B/scratch/skc-law2/` (B = `/tmp/claude-0/s/145695053445/scratchpad/build`).
Every python probe ran as `cd $B/wt/Cmaps && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/wt/Cmaps/src python -u <probe>` and asserts the
import path is inside the worktree. Java probes: `javac` / `java -cp "$B/wt/Cmaps/tools/mpxj/lib/*:classes"` (the vendored MPXJ 16.2.0,
the converter every `.mpp` passes through).

Read in full for it: COMMON-S7, briefs/C-plan.md, STAGE-C-PLAN.md, the twelve plan briefs (C-COMMON, C0 … C10), the CONTRACT
(1,042 lines), map C-M3 (all), the planner's probes q1 / q2 / q4 and C-M3's `fullcal.py` / `corpus.py`.

STATUS (kept current — a successor resumes here): DONE 2026-12-04 20:37Z (`date -u`). Ten findings (SKC2-01 … SKC2-10), every one EXECUTED
but the parts marked "read"; what held is listed after them; UNVERIFIED closes the file.

| id | one line | severity |
|---|---|---|
| SKC2-01 | the stored element is days × 4,800, not tenths of a minute: the plan's differential is red on a right figure wherever the declared day is not 480 | changes a sub-stage (C3; C4 / C7 / C9's oracle tests) |
| SKC2-02 | O2 asks MS Project about two confounded rows (both of UID 14's figures are ties; on both rows MS Project's own Duration is not the task-calendar count) and reads the answer as one of two | changes a sub-stage (the question that rules L2) |
| SKC2-03 | 465 figures are shown whose rule is unverified, where the plan's own rule 7 says refuse by name | changes a sub-stage (C3; L2's default) |
| SKC2-04 | on Compare the PRIOR's figure is headed by the CURRENT file's label (pairing by key alone) | changes a sub-stage (C7; C9) + the lead (B6) |
| SKC2-05 | slack and the new figure are both "(working days)" of different lengths where a file declares 8 h on a longer calendar | note → C7 |
| SKC2-06 | a file that declares no day: the plan divides by the calendar's day, the converter by 480 | note → C3 |
| SKC2-07 | "equal as shown" certifies the rounding by itself; 197 rows are exact ties | note → C3, stage F |
| SKC2-08 | every date field is offered, one is validated; 35 rows print one date twice beside a non-zero figure | note → C9, stage F |
| SKC2-09 | the `recurring` refusal passes an unexpanded recurrence beside any other dated day off: 2.00 d shown for 1.00 d | changes a sub-stage (C3) |
| SKC2-10 | four recurring exceptions are described two ways by the converter; 11 rows cross the disputed day | note → C3, O2 + the lead |

Nothing here BLOCKS stage C: no finding says the count is wrong on the corpus. Three change what C3 builds (01, 03, 09), one what
C7 builds (04), one the operator's question (02).

## Findings

### SKC2-01 — the oracle's unit: the stored `<FinishVariance>` is NOT "tenths of a minute"  ·  changes a sub-stage (C3; the oracle tests of C4, C7, C9; stage F's sentence)

- **The plan's claim.** C3's brief, "What is known": the converter's variance is "written in TENTHS of a minute … your oracle … Say so in
  the module's docstring"; its first test holds the count "equal to the whole minute on EVERY task that stores one"; plan §2.3 and §6:
  "agreeing with the converter's figure on 9,259 of 9,259 tracked values to the minute". Section 7 leaves the divisor UNVERIFIED ("A day
  length declared apart from the project calendar's: no fixture has one; C3 builds a twin, whose expected value is arithmetic").
- **Executed.** `java/J1Unit.java` builds ten projects IN the converter (declared day 480 / 600 / 420, a 480- or 600-minute calendar,
  duration unit days / hours / weeks), asks it for the variance and the working minutes, and lets its own MSPDI writer store the element
  (`java/J1Unit.out`, `java/out/*.xml`); `p03_unit_on_twins.py` then reads those files with the tree's reader and applies the planner's
  own comparison (`q2_rowlevel.py`'s two tests, copied) — `p03.out`:

  | converter-written file | working minutes (converter = the count) | converter's variance | stored element | the plan's rule `count == stored / 10` | LODESTAR's figure (count ÷ declared day) |
  |---|---|---|---|---|---|
  | declared 480, calendar 480 | 480 | 1.0 d | 4800 | equal | 1.00 |
  | declared 600, calendar 480 | 480 | 0.8 d | **3840** | **RED** (384) | 0.80 |
  | declared 600, calendar 600 | 600 | 1.0 d | **4800** | **RED** (480) | 1.00 |
  | declared 600, calendar 600, 3 days | 1800 | 3.0 d | **14400** | **RED** (1440) | 3.00 |
  | declared 420, calendar 420 | 420 | 1.0 d | **4800** | **RED** (480) | 1.00 |
  | declared 480, calendar 600 | 600 | 1.25 d | 6000 | equal | 1.25 |
  | declared 480, weeks, a 1,920-minute week | 1440 | 0.75 w | **18000** | **RED** (1800) | 3.00 |

  The element is the variance in the file's default duration unit × a FIXED 480 (days) / 2,400 (weeks) × 10, truncated — tenths of a
  minute only where the declared day is 480. On every such file LODESTAR's figure is RIGHT (it equals the converter's own days) and the
  plan's differential is RED. The corpus cannot see it: all 19 files that store a variance are `DurationFormat` 7, `MinutesPerDay` 480,
  `MinutesPerWeek` 2400 (`p04_census.py` → `p04.out`). A schedule on a 10-hour declared day is an ordinary file (TP2 is one; it stores
  no variance only because it is hand-authored).
- **What it also settles (in the plan's favour).** The divisor IS the declared day for the converter: 480 minutes on a declared 600 is
  0.8 d; 600 minutes on a 600-minute calendar declared 480 is 1.25 d. Plan §7's UNVERIFIED on the divisor can be closed against the
  converter today (it stays open against MS Project).
- **Correction.** (1) C3's docstring and tests state the unit as it is and compare in DAYS — `stored / 4800` against `count / declared
  day` — never `stored / 10` against minutes. (2) The corpus test asserts its population's unit facts (every file that stores a
  variance: `DurationFormat` 7), so a fixture in weeks or hours is red BY NAME instead of mis-compared. (3) The converter-written twins
  (`$B/scratch/skc-law2/java/out/B_decl600_cal480_days.xml`, `C_decl480_cal600_days.xml`, `D_…`, `H_…`; synthetic, a task each) go in as
  fixtures, so the divisor's oracle is the converter and not arithmetic written by the builder; red first under the mutant "divide by
  the calendar's day" (C: 1.00 for 1.25) and under "minutes = stored / 10" (D). (4) Stage F's sentence says "in days", not "to the minute".

### SKC2-02 — the operator's check (O2) is asked on two confounded rows, and reads its answer as one of two  ·  changes a sub-stage (the question that rules C3's ONE function, L2; C9's sentence)

- **The plan's claim.** O2: "tell us what Finish Variance says for Unique ID 94 and Unique ID 14 … We expect 32.94 days and 119.63 days
  if MS Project counts on the task's own calendar, 14 days and 27.63 days if it counts on the project's." C3: a test named
  `test_six_rows_the_operator_can_read_in_ms_project`.
- **Executed** (`p04_census.py`, `p08_duration.py`, `p09_o2_rows.py`; outputs beside them).
  1. **Both of UID 14's figures are EXACT TIES**: 57,420 / 480 = 119.625 and 13,260 / 480 = 27.625. What MS Project prints there depends
     on how it rounds a shown duration — which the plan itself lists as UNVERIFIED. A "119.62" matches neither expectation as written.
  2. **On both rows MS Project's OWN stored `<Duration>` is not the working time on the task's calendar between its own Start and
     Finish.** (That Duration is MS Project's, read from the `.mpp` and not calculated by the converter: `java/J3Cached.java` on the
     tracked `Hard_File_updated3.mpp` — cached before any getter on 142 of 142 tasks, Finish Variance on 0.) UID 94 (calendar
     "Standard+Sat."; one resource, "Customer Service Team", with a calendar of its own; `ignoreResourceCalendar=false`): Duration
     480 = the PROJECT calendar's count; the task calendar's is 510. UID 14 ("24 Hours", the same resource, resource calendars
     honoured): Duration 1,440 against 5,220 on its calendar and 480 on the project's — NEITHER. So MS Project demonstrably does not
     count these two tasks on their own calendar alone. An answer of "14 days" fits "the project calendar" AND "the task's calendar
     where its resource also works" — and the plan would read it as the first and reverse L2 for all 465 rows.
  3. Of the 142 own-calendar tasks whose Start → Finish count differs between the two calendars, MS Project's Duration equals the
     TASK-calendar count on 104 (ZIN Project Calendar 100, 24 Hours 3, Overtime 1), the PROJECT-calendar count on 7 (every one is UID
     94, in seven files), neither on 31. **No row of the Hard_File family that tells the two rules apart is clean** (0 of 17); the Large
     Test File family has 46 / 21 / 25 clean rows (13 / 5 / 8 with no resource assigned) — clean = the two rules show different
     figures, neither a tie, and MS Project's Duration equals the task-calendar count.
  4. Classes the question never reaches though C-M3 §2.1 names them as untested: an ELAPSED duration (5 stored rows, all UID 146 of the
     Hard_File family — `Hard_File_updated3` UID 146: 26.50 working days here, 37.21 elapsed days between the same two instants) and a
     MANUALLY scheduled task (4 in the corpus, none with a stored variance; Microsoft's `DateDifference` page: "for an automatically
     scheduled task"). Neither is in the plan's UNVERIFIED list (§7), refused, or asked.
- **Correction.** O2 asks, in one sitting, for FIVE cells and "the figure whatever it is, with its unit as printed": (a) a CLEAN row for
  the calendar — `Large Test File2.mpp` Unique ID 6459 (400.21 on its own calendar, 399.21 on the project's), 6467 (95.94 / 91.94) or
  5246 (108.00 / 111.00); (b) `Hard_File_updated3.mpp` UID 94 — now a question of its own: does a resource's calendar enter (32.94 /
  14.00)?; (c) UID 14 as the ROUNDING probe (119.63, or 119.62 if MS Project rounds a tie the other way — on a 24-hour task with a
  resource, so not evidence for the calendar); (d) UID 146, elapsed (26.50 or 37.21); (e) a task with no baseline. The plan says what
  each outcome does — including the THIRD one (a figure that is none of those listed: the feature is held, O2 (c)). Rename C3's test:
  it pins the converter's figures, not what an operator will read.

### SKC2-03 — the plan shows 465 figures whose rule is unverified, where it could refuse them by name  ·  changes a sub-stage (C3; L2's default)

- **The plan's claim.** C-COMMON rule 7: "LAW 2: a number shown equals its reference, or is REFUSED BY NAME"; plan §3's close: "No
  sub-stage builds on a row marked UNVERIFIED without refusing by name"; and §2.3: the count is on "the TASK's own, else the
  project's … Until then the claim 'as MS Project's Finish Variance' is UNVERIFIED" — yet every row is SHOWN ("9,259 shown, 0 refused").
- **Executed.** `q4_projcal.py` re-run and `p09_o2_rows.py`: the two candidate rules give the same minute on 8,794 of 9,259 rows and a
  DIFFERENT shown figure on 465 (5.0 %; by file 1 + 2 + 4 + 5 + 5 + 223 + 112 + 113), by up to 140.8 days. Which of the two MS
  Project prints is exactly what O2 has not answered — and SKC2-02 shows the answer may be neither.
- **Correction (the safe default until O2 is answered).** A figure is shown only where the task's own calendar and the project calendar
  count the same; the 465 are refused under a kind of their own (say `calendar`: "N tasks are on a calendar of their own: their
  figure is not shown until it is checked against MS Project"). Then no SHOWN number depends on L2, the 8,794 shown are the
  converter's under either rule, and O2's answer only ever ADDS rows. Cost: the count runs twice per task. Elapsed and manual tasks
  (SKC2-02 point 4) take the same treatment or a line in §7. If the lead keeps "show all", the plan should say that it sets rule 7
  aside for these rows, and why.

### SKC2-04 — on Compare the PRIOR's figure is headed by the CURRENT file's label (pairing by key alone)  ·  changes a sub-stage (C7; C9's line) — and a finding for the lead on B6's extras

- **The plan's claim.** §2.3 "On Compare": "paired by the CURRENT slot's basis key as the extras are (G34)"; C7: "Prior finish minus
  <label> (working days)" … "the prior's cell holds a figure only where PRIOR's mapping names the SAME key".
- **Executed** on the pairing the tree already has (`p10_pair_by_key.py` → `p10.out`): two files define ONE field id (Date1) under two
  aliases — PRIOR "Contract Finish", CURRENT "Forecast Finish"; each document's own label is right (`extra_fields`), and the Compare
  table heads the pair `('Prior Forecast Finish (Date1)', 'Current Forecast Finish (Date1)')` over `('3/4/26', '3/20/26')`. For an
  extra the cell is at least the raw date; for ruling 16 the heading IS the number's definition: "Prior finish minus Forecast Finish
  (Date1) (working days)" over a figure measured from PRIOR's Contract Finish. C2's own brief knows the hazard (B8: "an id may mean
  another thing in another project").
- **Correction.** C7 pairs on key AND label (each side's record carries its own label: C8) — where they differ the prior's cell is
  empty and PRIOR's card says why (C9's line already exists for "another date") — or heads the prior's column with PRIOR's own label.
  A red-first test with this twin. Baseline fields are safe (their labels are fixed). B6's extras head the prior's VALUE the same way
  today: the lead's to rule.

### SKC2-05 — two "(working days)" of different lengths in one row, with no note  ·  note → C7 (one sentence)

- **The plan's claim.** §2.3: the figure is in days of the DECLARED day, "NOT the slack's `per_day`"; C7's note covers PRIOR against
  CURRENT only ("Two day lengths: each side's figure is in ITS OWN file's declared day").
- **Quoted + executed.** CONTRACT G23: the slack's day is "`Schedule.minutes_per_day`, the project calendar's day … NEVER
  `declared_minutes_per_day`". On a converter-written file that declares 480 on a 600-minute calendar the tree's reader gives
  `declared_minutes_per_day` 480 and `minutes_per_day` 600 (`p03.out`, row C) — so in ONE row "Current driving slack (working days)"
  divides by 600 and "Current finish minus … (working days)" by 480: 600 minutes read 1.00 and 1.25 under one unit name. Hours-per-day
  left at 8 over a longer calendar is a common MS Project state; no tracked file has it (all 35: equal, or none declared).
- **Correction.** Where a document's two days differ, C7's ONE note names both ("driving slack in days of 10 h — the project
  calendar; finish minus … in days of 8 h — the file's own day"), red first on the twin; or the heading carries the day.

### SKC2-06 — a file that declares NO day length: the plan divides by the calendar's day, the converter by 480  ·  note → C3

- **The plan's claim.** C3: the day is "`declared_minutes_per_day or minutes_per_day`, `display()`'s day".
- **Executed** (`java/J2Default.java` → `J2Default.out`; the reader on the same file): a converter-written file with `<MinutesPerDay>`
  removed, on a 600-minute project calendar: the converter reads `minutesPerDay=480` and answers 1.25 d for 600 minutes; the tree's
  reader gives declared None, calendar's 600 → the plan shows 1.00. One tracked file declares none (`commercial_construction.xml`)
  and its calendar's day is 480, so the corpus is blind to it. Reached only by an XML dropped directly (a converted `.mpp` always
  declares it); MS Project's own default on such a file is UNVERIFIED.
- **Correction.** C3 does not fall back in silence: with no declared day it either refuses by name or shows in days of 8 hours and SAYS
  so in the basis's notes — one twin, one test. (The same fallback already sits under G35's duration extras: the lead's.)

### SKC2-07 — "equal as shown: 9,256" certifies the rounding by itself; 197 rows hang on a tie  ·  note → C3's test and stage F's sentence

- **The plan's claim.** §2.3: "9,256 equal as shown (the 3: the converter truncates a double …)"; "two decimals half-up (G18)".
- **Executed** (`p04.out`). The oracle stores a number of minutes, never a shown figure: "as shown" is the plan's rounding of its count
  against the plan's rounding of the stored element — it cannot refute the rounding rule. 197 of the 9,259 rows are EXACT ties at two
  decimals (a half-hundredth of the declared day: any odd number of hours is one); on 115 of them half-even would show another
  figure; 8 are negative (half-up goes AWAY from zero). The "three rows" are ONE pair of instants on three tasks of ONE file
  (`Large_Test_File2` UIDs 6277, 5785, 5775: 2026-07-07 17:00 → 2027-01-12 08:36 = 61,476 min = 128.075 d → 128.08 here; the stored
  614,759 gives 128.07) — an exact tie that the converter's truncation fell under. The mechanism the plan names holds (the 80 rows off
  by a tenth: +1 on 76, −1 on 4).
- **Correction.** C3's test names the three by that fact (one tie, three tasks) and asserts the COUNT of tie rows, so a change of
  rounding is red by name; stage F's sentence says the rounding is LODESTAR's own (G18) and unchecked against MS Project on tie rows;
  O2 (c) of SKC2-02 settles it.

### SKC2-08 — "every field of kind date … but Finish" is offered with ONE of them validated  ·  note → C9's line / the README

- **The plan's claim.** §2.3 "Offered: every field of kind `date` the file carries, but Finish itself (33 on the largest file)", under a
  heading "Finish minus <label> (working days)".
- **Executed for the one validated basis; read for the rest** (`p15_same_date.py` → `p15.out`; C-M3 §2.2, §5). Only two pairs have any
  oracle: (Baseline Finish → Finish) and (Baseline Start → Start). The figure is working time between two INSTANTS while every table
  prints dates without a time: under Baseline Finish itself 35 of 10,409 rows print the SAME date twice beside a figure that is not
  0.00 (11 of them a whole day or more — `Hard_File_updated` UID 385: 8/18/26 and 8/18/26, 1.00), and 3 print two dates beside 0.00.
  A basis that holds a start-of-day time (a constraint date, a custom Start or Date field) does it on every on-time row. MS Project
  itself has such a figure for Baseline alone (C-M3 D3).
- **Correction.** C9's one line under the picker says it for a basis that is not a baseline finish ("counted from the time of day each
  date holds"), or the drawer shows the basis date with its time; stage F's sentence limits the converter claim to Baseline Finish.

### SKC2-09 — the `recurring` refusal lets an unexpanded recurrence through beside any other dated day off  ·  changes a sub-stage (C3: the kind's rule)

- **The plan's claim.** §2.3 and C3 build 1: a row is refused for "a recurring exception with no dated entry inside its period
  (`recurring`)"; "exact or refused BY ROW"; QC-3 row 5 HELD ("228 of 228 recurring occurrences have a dated entry").
- **Executed** (`p14_recurring_hole.py` → `p14.out`), with the planner's own rule (`q2_rowlevel.facts` and its refusal test, verbatim)
  and the count it trusts, on a calendar a writer did NOT expand — a yearly 4 July, 2024-2027, four occurrences, no dated entry for
  any — over Thursday 2025-07-03 17:00 → Monday 2025-07-07 17:00 (true: 480 minutes, 1.00 d):

  | calendar | refused | shown |
  |---|---|---|
  | the recurrence alone | `recurring` | — |
  | the same + ONE unrelated dated day off inside its period (25 December 2025) | **no** | **2.00 d** |

  What was MEASURED (each occurrence mirrored by a dated entry: 228 of 228) is not what the brief BUILDS (any dated entry in the
  period). A calendar that holds a recurring holiday AND a one-off day off inside its years is ordinary — the corpus's own "Dynetics
  Standard" is one (seven recurring exceptions, and at least seven dated one-offs: the Thanksgivings of 2020-2026) — so the rule as worded passes the very file it
  exists for, were its writer not to expand. How MS Project's own "Save As XML" writes a recurrence is UNVERIFIED (plan §7): this
  kind is the only guard.
- **Correction.** C3's `recurring` is the measured rule: a span is refused when a recurring exception's period overlaps it and ANY date
  its rule gives inside the span has no dated entry of that calendar — and when the recurrence is a type the count cannot expand
  (the corpus holds Type 2 and Type 3 alone: 28 of 28). The hand-built twin is the second row above, red first under the brief's
  wording. On the corpus the stronger rule still refuses 0 rows.

### SKC2-10 — four recurring exceptions the converter describes two ways; 11 compared rows cross the disputed day  ·  note → C3 (same kind) and O2; a finding for the lead beyond stage C

- **The plan's claim.** QC-3 row 5: "HELD — shown 9,259, refused 0 …". Its probe's own output carries the line "exceptions whose
  Occurrences differs from the expansion's count: 4"; the plan does not mention it.
- **Executed** (`p12_recurring.py`, `p13_disputed_day.py`, `p13b_any_date.py`). "Dynetics Standard" — the Large Test File family's
  PROJECT calendar — holds `Thanksgiving`: `EnteredByOccurrences` 1, `Occurrences` **8**, period 2011-11-24 … 2019-11-28, the fourth
  Thursday of November: its rule gives **9** dates in that period and the converter wrote a dated day off for all nine (the other six
  recurring exceptions of that calendar agree with their counts: 9, 9, 9, 15, 5, 1). Entered as eight occurrences, one of the nine is
  not a day off in MS Project — which one cannot be told here. 11 compared rows (all `Large_Test_File2`, e.g. UID 1490: −1563.11 as
  counted, −1564.11 if 2019-11-28 worked) cross a date of it; the stored element agrees with the count because the SAME expansion
  wrote both. The same shape sits on four more calendars of that family and on "16 Hour Work Days" of the Hard_File family (no
  compared row crosses those).
- **Correction.** The same `recurring` kind refuses a span that holds a date of a recurring exception whose `Occurrences` disagrees
  with the dates its rule gives in its period (11 of 9,259 rows) — or the plan names the class in §7. O2 gains one look, ten seconds:
  "In Change Working Time, calendar Dynetics Standard, exception Thanksgiving: its Start, its Finish, 'End after … occurrences' —
  and is 11/28/2019 a working day?" FOR THE LEAD: the tree's reader and the product's importer take the same dated entries
  (`reports/schedule_read.py`, `importers/mspdi.py`: a recurring `<Exception>` is skipped, a dated entry is an exception), so this day
  is in the driving slack's ruler and the product's CPM as well — the converter's expansion, never checked against MS Project.

## What I attacked and it HELD (so the reviser need not re-run it)

- **QC-3 row 8, an Excel list's world under the three new fields** — widened. The planner's sandbox put `OnePagerDoc.basis` BEFORE
  `schedule`; C4's brief says "every new field LAST". My scratch copy (`sbxB/src`: `variance_days` last on the item, `basis` after
  `schedule_digest`, `FieldMapping.basis` last) under FOURTEEN test files — `test_record_2_2`, `test_onepager_schedule_model`,
  `test_session_payload_uid`, `test_session_payload_schedule`, `test_onepager_schedule_tables`, `test_deck_fallback_schedule`,
  `test_schedule_task0`, `test_schedule_read`, `test_schedule_slack`, `test_onepager_date_run_rules`, `test_onepager_page_space`,
  `test_onepager_date_runs`, `tests/lodestar/test_lodestar_schedule`, `test_lodestar_schedule_actions`: **"1 failed, 910 passed, 1
  skipped in 248.88s"** (`sbxB_run.out`); the one red is `test_an_excel_lists_document_and_items_are_what_they_were` ("Left contains
  one more item: 'variance_days'"), the pin the plan moves by name. HELD at either placement. Not run: the browser files, the
  archive's lockstep, the whole suite.
- **"A twelfth cell … still inside `RESTORE_COLUMNS = 13`"** (`p11_sheet_width.py`, the real writer and the real restore read): a sheet
  12 wide reads back 12 wide, its twelfth cell intact, also where it is the row's only tail cell; at 14 wide the fourteenth is dropped
  in silence (G26's old defect, not reached). HELD.
- **The released readers and a 2.5 export with a basis** — NOT executed by me (nothing is built to export): held by reading only —
  the format number stays 4 and 2.4.0's `FORMATS = (1, 2)` refuses by number before a key is read (C-M3 §4). C8 runs the archives.

- **"Nothing on this machine speaks for MS Project" (plan §2.3, QC-3 row 1).** Attacked on a WIDER population than the maps':
  every tracked file under `00_REFERENCE_INTAKE` and `tests/fixtures` (779 files), sniffed by BYTES — 4,065 zip parts and
  gunzipped streams, 55 OLE2, UTF-16 as well as ASCII — for the words a table of MS Project's own variance would carry
  (`p01_msp_oracle_search.py` → `p01.out`), and the text of the 25 PDFs (`pdftotext`). 93 parts hit; every one is a metric
  DEFINITION (Acumen's `FINVAR = ACT(ActualFinish) - ACT(BaselineFinish)`, the `.aft` library, design mock-ups, this product's own
  pages) or a converter-written MSPDI. No per-task Finish Variance written by MS Project, SSI or Acumen exists here
  (`p02_afw_peek.py`: an Acumen workbook holds the formulas, no activity rows). HELD for the VARIANCE. (MS Project's own `<Duration>`
  IS here and does speak for how it counts a task's working time: SKC2-02.) NOT searched: the pixels of the 248 `.png` / `.jpg`
  (no OCR here) — a screenshot of an MS Project table would be invisible to this search. UNVERIFIED for those.
- **The corpus figures of §2.3 / QC-3 rows 2, 5, 6** re-run with my own harness over the same count (`p04_census.py` → `p04.out`):
  35 distinct files, 9,259 compared, 9,259 minute-equal on the task's calendar, 3 rows differ as shown, 80 not tenth-equal. The six
  rows C3 names and O2's two give the plan's figures under both calendars. HELD — on files that declare 480 (SKC2-01).
  One caution for C3's brief: `q2_rowlevel.py` and C-M3's F_task are ONE implementation (`fullcal.py`, imported by both), not two
  witnesses; the independent witness is the stored element alone.
- **The corpus's calendars against the four refusal kinds** (`p05_shapes.py` → `p05.out`): all 54 calendars in use are base calendars
  (`BaseCalendarUID` −1), declare all seven weekdays, and none has a working day without times or a work week (4 UNUSED calendars
  have work weeks; 653 unused ones are derived). So `derived`, `times`, `workweek` refuse nothing on the corpus — and are exercised by
  nothing but the twins C3 writes. `commercial_construction.xml` has no calendar at all: every row of it is `times` by the brief's
  rule, which is deliberate. NOT covered by the brief: a base calendar that declares SOME weekdays (none tracked) — say which rule.
- **The seconds the instants carry** are multiples of 6 (tenths of a minute: 0, 6, …, 54) on all 9,259 rows: counting in seconds is
  exact for them.
- **Both populations, in the unit-true comparison** (`p16_start_and_zero.py` → `p16.out`; days: `stored / 4800` against `count /
  declared day`): Finish 9,259 of 9,259 and Start 8,588 of 8,588 within ONE TENTH of a minute; no element → zero on 828 of 828
  (Finish) and 1,499 of 1,499 (Start). HELD — and tighter than the plan states it: C3's differential can pin "equal to the tenth, or
  one tenth toward zero (the converter's truncation: 80 rows, counted)" instead of "equal to the whole minute", which a half-minute
  mutant survives.

## Unsaid in C3's brief (each one sentence to add; none executed as a defect)

- A BASE calendar that declares some weekdays and not others (none tracked): `fullcal.py` gives an undeclared Monday-Friday 08-12 /
  13-17 — hours the file never states; the brief's "the count never invents hours" names only "no weekday pattern at all". Say
  which: `times`, or the reader's own default, by name.
- `derived`: the planner's probe tests the ELEMENT (`q2_rowlevel.py`: `base not in (None, "-1")`); the tree's reader walks the chain
  by what the file DEFINES (`reports/schedule_read.py::_build_calendar`: a `BaseCalendarUID` that names no calendar ends the chain).
  A writer that puts another sentinel there (0, say — MS Project's own XML is UNVERIFIED) would have every row refused under the
  probe's test and none under the reader's. C3 uses the reader's chain.
- The converter-written twins of SKC2-01 are ready to adopt: `$B/scratch/skc-law2/java/out/*.xml` (one task each, synthetic).

## UNVERIFIED (mine)

- Everything about MS Project itself: no finding above says what MS Project prints. SKC2-02's reading of `<Duration>` shows how MS
  Project COUNTED two tasks' working time, not which calendar its Finish Variance uses.
- That MS Project prints two decimals and rounds a tie half-up (my recollection of "0.13 days" for one hour is memory, not evidence).
- The 248 images of the intake were not searched for a screenshot of an MS Project table.
- The released archives were not run on an export with a basis (none can be made yet); the whole suite, the browser files and the
  archive's lockstep were not run on the scratch copy.
- SKC2-10: which of Thanksgiving's nine dates MS Project leaves working — or whether the converter misreads the count.
- SKC2-08's claim about start-of-day bases is read from C-M3, executed only for Baseline Finish.
