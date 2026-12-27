# DESIGN-v2 — split tasks ("work stoppage") in LODESTAR — designer, second pass, READ-ONLY
Tree attacked: `build/wt/OP` (detached c664873d; `git status --short --ignored` empty before and after; no tracked file
edited). 2026-12-10. Status: COMPLETE. Nothing is built.
Read WHOLE: DESIGN-OPTIONS.md, ATTACK-PA1-data.md, ATTACK-PA2-reader.md, ATTACK-PA3-layout-record.md, M1..M4,
LEAD-RULINGS-A181.md (R-74..R-80), PROBE.md, CHECK.md, splitprobe.txt.
My probes (each a PROBE, docstring says so) live in `build/splits/probes/D2/`: `GapSplits.java` (MPXJ's splits + MPXJ's
OWN calendar verdict per gap), `run_all.sh` (every committed intake .mpp + the operator's .mpp through the vendored
converter, then GapSplits), `stop_probe.py` (the v2 data rule vs MPXJ), `edge_census.py`, `c_population.py`,
`p4_header.py`; outputs `run_all.log`, `stop_all.txt`, `edge_census.txt`, `rerun_p2_op.txt`, `p15_rerun.txt`.
Python ran as the brief says; every run printed
`schedule_forensics from /tmp/claude-0/s/563901153162/scratchpad/build/wt/OP/src/schedule_forensics/__init__.py`.
RE-RUN BEFORE BUILDING ON THEM (an attack is testimony): P2's FELL (`rerun_p2_op.txt`, same line as PA1), P13's FELL
(re-derived with MPXJ's own calendar, `stop_all.txt`), P4's FELL (`p4_header.py`, in memory), PA2-N1 (V refuses, re-run
of PA2's swap on the one pinned case), P15's wording FELL (`p15_rerun.txt`, PA3's copy, restored to v1 after),
PA3's RESTORE_COLUMNS (grep: `web/onepager_actions.py:125 RESTORE_COLUMNS = 13`). javap -c of
`ResourceAssignment.getWorkSplits` re-read by me: `LocalDateTime.isEqual` then `ProjectCalendar.getWork(LocalDateTime,
LocalDateTime, TimeUnit)` on `getEffectiveCalendar()` — PA1's description of MPXJ's rule stands.

## 1 PREMISES — verdict and the printed line

| # | premise | verdict | printed line (probe) |
|---|---|---|---|
| P1 | MPXJ getWorkSplits = MS Project's drawn segments on the four bars | SURVIVED | `6997 px 1500 1727 -> 2025-01-06 .. 2025-03-15 \| MPXJ 2025-01-06 08:00 .. 2025-03-14 17:00` … `segments 10` (PA1; 10 segments, not 9 — CHECK's count) |
| P2 | the design's std-lib rule (zero block closes; day-hole per booking; union) = MPXJ on every split task | **FELL** | `[design vs MPXJ-on-.mpp] rule-split 32 oracle-split 34 both 32 \| only-rule [] \| only-oracle [7376, 7378] \| both-but-days-differ [5259]` (PA1, re-run by me, identical) + Hard_File family false gaps `only-rule [200]` (PA1) |
| P2' | (REPLACEMENT, mine) the STOPPAGE RULE of §3 = MPXJ getWorkSplits with every gap MPXJ's own calendar counts zero working dates in merged ("MPXJ_W"), to the MINUTE, on every task of every committed .mpp + the operator's | SURVIVED with ONE named exception | `OPERATOR_Large_Test_File.mpp.xml: mpxj-split 34 mpxj_W-split 27 rule-split 27 \| only-rule [] \| only-mpxjW [] \| days-differ [] \| minutes-differ []`; the same `[] [] [] []` on all 30 files (Large_Test_File 27, Large Test File 29, LTF2 / SRA ×3 100, Leveled 27, Hard_File ×6 0-1, 24Hour 7, Project*/TP4/Jacked 0) EXCEPT `mpp_24Hour_Calendar.mpp.xml: … days-differ [21] \| minutes-differ [21]` (a block that ends 21 days before it starts — §3 refusal R-a). RED FIRST: mutant "every hole splits" → `rule-split 151 \| only-rule [605, 621, 631, …]` |
| P3 | the committed intake carries the four split tasks | SURVIVED, corrected | `Large_Test_File.mpp: split A 34 split B 34 both 34 … same ranges 34 differ []` (PA1). Twin fixture = `ssi_uid152/Large_Test_File.mspdi.xml.gz`, NOT fuse_ltf (= `Large Test File.mpp`, 43 MPXJ splits). My rule on both fixtures: `SEGS 6997 [('2024-11-01T08:00','2024-11-01T17:00'), ('2025-01-06T08:00','2025-03-14T17:00')]` = operator file |
| P4 | a one-segment task moves no byte of any export or digest | **FELL** | PA3 v2c: `large-test-file-Plng Pkg xlsx cc4e0c2963d5 -> a7a4dbe72cd0` (no split task in it); mine: `HEAD restore-sheet headings: 12 ('Value 6', 'Done part')` / `PATCHED restore-sheet headings (no row has a 13th cell): 13 ('Done part', 'Segments')` |
| P5 | R1 (shade = [start, done point] ∩ segments) = MS Project's dark line on the four bars | SURVIVED, conditional | `6997 seg1 2024-11-01 (i) 370.42..370.42 w=0.00` — needs a floor (PA3) |
| P6 | a drawn-day convention matches ±1 day and keeps the done point on a segment end | SURVIVED for (i) + floor; FELL for (ii) | `(i) progress_x = x(2025-01-10) = 517.49 = seg2's drawn end 517.49`; (ii) leaves 2.11 pt unshaded past the done point (PA3) |
| P7 | 13 cells refused by name at head; format 4 refused by 2.4.0; blank 12th + 13th survives the trim | SURVIVED (+ a false premise beside it) | `H1 JSON 13 cells (12th = '0.5'): a values row … is wider than twelve cells`; `parse_payload REFUSED: the record is format 4`; BUILD SIM `H fourteen xlsx door: RESTORED … the 14th cell 'X' silently dropped` (PA3) |
| P8 | the bridge's XML already carries the TimephasedData | SURVIVED | `TimephasedData: 5,158 total; 3,377 under ResourceUID<0`; `IDENTICAL_MODULO_CURRENTDATE` (PA2) |
| P9 | reading unassigned bookings raises no new refusal on the committed population | SURVIVED (lenient reading only) | `files 72 mpp 29 mspdi 43 head_refused 0 V_refused 0 L_refused 0` (PA2); but V (validate them) inverts a pinned test — re-run by me: `FAILED …test_a_bad_value_where_the_product_passes_over_it_refuses_nothing[an assignment of no resource, whose work is not a span]` / `1 failed, 22 passed` |
| P10 | MS Project's own Save-as-XML writes Type 1/2 blocks for an unassigned task | UNDECIDED | no MS-Project-saved split XML in the tree (PA1 census: every file with blocks is MPXJ-written). Missing: one .xml the operator saves from MS Project |
| P11 | parsing the extra blocks keeps upload time acceptable | SURVIVED | `head: median 0.837s … L: median 0.891s` (PA2) |
| P12 | split tasks at 0 % exist | SURVIVED | `pct==0: [7262, 7265]` (PA1); mine under the v2 rule: `pct==0 (never shaded): [7262, 7265]` |
| P13 | many-gap bars are real splits | **FELL** | `no W gap (only m/n/-): [621, 732, 5259, 5766, 5767, 7376, 7378]` (PA1); re-derived with MPXJ's OWN calendar: `mpxj splits with NO working-day gap (merged by the rule): [621, 732, 5259, 5766, 5767, 7376, 7378]` |
| P14a | every place the reader is documented as "as the product reads it" is listed | SURVIVED as a census; the design's doc list FELL (PA2 N2) | schedule_read.py:5, 9-13, 76-80, 1114-1115, 1121 falsified by any variant |
| P14b | importer and engine need no edit | SURVIVED | `git diff --stat` importers/engine empty; diff against the merge-base, not origin/main (PA2) |
| P15 | Compare withholding reachable from the item alone, no record change | SURVIVED as mechanism; wording FELL | re-run by me: `RESTORED via xlsx: {'2': ((…segments…), None)}` / `RESTORED with no 13th cell (JSON): {'2': ((), 0.5)}` |
| N-R80 | (not in the design's list) "if the operator says later, ship D (today's continuous shading + a README sentence)" | **FELL** | LEAD-RULINGS-A181.md R-80: "RULED … a picture that says 'work done' over days the file says had none is a LAW 2 defect … 2.5.0 does not ship it." The design read only R-74..R-79 (DESIGN-OPTIONS.md:4) |
| N-C | (not listed) option C's "a COMPLETE task keeps its whole shading" is compatible with R-80 | **FELL** | `complete (part 1.0): [629, 4642, 5236, 7113]` — each holds a stop inside its shaded span (`C' unshades … [629, …, 4642, 5236, …, 7113 …]`) |
| N-W | (not listed) "every Type 1/2 block is well-formed and inside its task's span" | **FELL** | `rev all 1 \| among rule-split [21]` and `out all 2 \| … [21, 33]` (24Hour Calendar); `rev all 1 … [210]` (Hard_File_updated3 / _updated4) |
| N-E | (not listed; PA1 N5) "worked segments run from the bar's Start to its Finish" | FELL as a universal; ABSENT among split tasks | `lead all 1 … [7197]`, `trail all 3 … [614, 5259, 5770]`, `among rule-split []` on all four Large-family files |
| N-10 | (design §0b) "10 complete split bars are shaded across their gaps" | FELL | under the v2 rule: 4 (`[629, 4642, 5236, 7113]`); 621/5259/5766/5767 hold no working-day stop |
| N-cal | (PA2 N3) "the reader's calendar is right for the gap rule" | UNDECIDED (no instance) | the rule (LODESTAR's SchedCalendar) and the oracle (MPXJ's `isWorkingDate`) agree on every gap of 30 files; recurring exceptions stay unread, so other files may differ |

## 2 WHAT FELL — what is true instead, and how A, B, C change

### 2.1 P2 fell; P13 fell -> the data rule is the STOPPAGE RULE (§3), and "= MPXJ" becomes "= MPXJ_W"
TRUE INSTEAD: MPXJ's rule is minute-level and resource-calendar-aware (javap); a port of it matches MPXJ on the .mpp
(PA1 "mpxjport") but needs an hour-level, resource-combined calendar LODESTAR's reader does not have, and MPXJ's raw
output still disagrees with itself (MPXJ on the XML drops night/weekend zero blocks: 621 326 vs 164 segments) and
contains artefacts (7376/7378 overlapping ranges; 5259 the XML's sub-second precision loss). MPXJ's gaps split in two
classes: those holding a whole working day (W, a STOP of working time — every gap MS Project draws on the operator's
four bars is W) and those holding none (2-minute holes, night/weekend/holiday zero blocks, overlaps). The stoppage rule
(merge every hole/zero stretch that holds no whole working day of the task's calendar) reproduces the W class EXACTLY,
to the minute, on the whole committed population plus the operator's file, with LODESTAR's existing whole-day
SchedCalendar — no hour-level calendar, no resource calendars (P2' above). The design's earlier "zero block closes the
run" is what produced the 621-class "splits"; the v2 rule treats a zero block like a hole.
WHY a non-W gap is drawn whole (LAW 2 argument, to be ruled — §6 L1): every bar LODESTAR and MS Project draw crosses
nights, weekends and holidays solid; a "stop" that holds no working day is indistinguishable from the calendar's own
non-working time, and a sub-day hole is below the slide's resolution (the head already places every bar end and done
point up to 17 h early — ruling 24 / PROBE §4). Whether MS Project draws 621/5767 dotted at every weekend is UNVERIFIED
(none is on the operator's screenshot) — operator check Q8.
CHANGES: A1 / B1 / C1 implement §3 (not "the design's rule", not an MPXJ port); the oracle is MPXJ_W built from
MPXJ on the .mpp with MPXJ's OWN calendar verdicts (never MPXJ on a fixture XML — PA1 N2); the named exception class is
refused (R-a). Size: unchanged from the design (no calendar reader work); the "minimum-gap rule" the design owed for
many-gap bars is GONE (no many-gap bar survives the rule: no W stop is narrower than 2 drawn days).

### 2.2 P4 fell -> the record heading is a decision made BEFORE A3/B3's first edit
TRUE INSTEAD: `payload_tables` writes `Table(SCHEDULE_SHEETS[slot], VALUES_HEADERS, values)` for every derived list
(session_payload.py:858), so a 13th heading moves the "Schedule (restore)" sheet of EVERY schedule workbook, split or
not (F3: 4 schedule cases' xlsx digests, 3 with no split). The restore reader skips row 1 (`if n != 1`, :1066), so a
conditional heading costs the reader nothing.
CHANGES: A3 / B3 pick one (ruling L4): (a) heading written only when some row carries a 13th cell — "no byte moves for
an unsplit schedule" then holds, F3 moves only on Honeycutt (3948); or (b) unconditional, as G1's "Done part" heading is
(measured: 12 headings over rows `[12, 12, 11, 11]`) — F3 xlsx moves on 4 cases with a lead note naming them. Either way
F3's expectation widens from "3948, if drawn" to "pptx/pdf/xlsx the moment 3948's segments are recorded". C: no record
change, P4 is moot; F3 moves because 3948 LOSES its shading (12th cell and Done part shapes gone) — a lead note.

### 2.3 P7's neighbour fell -> RESTORE_COLUMNS rises with VALUES_WIDTH
TRUE INSTEAD: with VALUES_WIDTH 13, a 14-cell values row arriving by Excel is cut to 13 by `RESTORE_COLUMNS = 13`
(onepager_actions.py:125) and RESTORED silently, while the JSON doors refuse it. CHANGES: A3/B3 raise RESTORE_COLUMNS
to 14 (and its comment "the links sheet is the widest") in the same edit; the inverted refusal test
(test_session_payload_done_part.py:267, "wider than thirteen cells") runs through the EXCEL door too. C: n/a.

### 2.4 P9's companion fell (PA2 N1) -> read unassigned bookings LENIENTLY
TRUE INSTEAD: applying the head's assignment refusals to ResourceUID < 0 bookings refuses a file POLARIS² reads and
inverts the pinned G14 case. CHANGES (all options, ruling L2 default L): the reader reads ONLY Type 1/2 Start/Finish/Value
of an unassigned booking, for segments; a block it cannot read WITHHOLDS that task's segments (refusal R-c, by name, no
file refusal); `_refuse_unread_assignments` and the G14 pin stay byte-identical. The docstrings PA2 N2 lists
(schedule_read.py:5, 9-13, 76-80, 1114-1115, 1121) change in the same commit as the reader, and name the departure:
"reads more than the product (the unassigned booking's work blocks), derives segments from them, refuses nothing more".
A0923-CPM-002 (tests/audit/test_audit_20260923_cpm.py:216-300, strict xfail) is named in the ADR: if the product ever
reads -65535 bookings, its `_timephased_pieces` (zero-block rule: 2 pieces on 5541/5540) and LODESTAR's stoppage rule
(3) differ on the same blocks — the ADR says LODESTAR's drawing rule stays §3 and the CPM's stays its own.

### 2.5 P5/P6 survived only with additions -> three drawing rules become part of R1 (A2/B2 only)
- FLOOR: a segment drawn x(d1)..x(d2) (the bar's convention (i)) is floored to the bar's own 3 pt (`max(xe, xs+3)`),
  clipped at the next segment's start; a floored segment is shaded when the done point lies past it (6997: yes).
  Population (PA3's table less the four the v2 rule merges): 3948, 4616, 4617, 6997 carry a one-day segment.
- DONE MARK AT A SEGMENT END (5541, 5540, 3948): ruling L5 — default: no 1-pt mark when the done point equals a
  segment's drawn end (MS Project draws none; the gap shows where done ends).
- WINDOW: `shade_shows` (onepager.py:3315) and Compare's `current_shade` become segment-aware (a window wholly inside
  6997's gap shows no "Shaded" legend entry and no span; PA3 executed the head's wrong answer: `window 2024-12-01
  2024-12-31 | today shade_shows: True | R1 shaded days in window: []`).
- GONE: PA3's "same-day gaps no whole-day convention can draw" (7376/7378) — the v2 rule does not split them.

### 2.6 P15's wording fell -> Option B's Compare-withholds rides on B3
TRUE INSTEAD: a restored Compare withholds only because the 13th cell is on the CURRENT list; without it the restore
shades where the live slide withheld. CHANGES: B's sub-stage order puts the Compare-withholds rule in B3 (with the
record), not in B2; the record carries the PRIOR list's segments too (shared writer) — a LAW 1 sentence beside the done
part's (session_payload.py:97-101) is owed.

### 2.7 N-R80 and N-C fell -> the "later" answer is C' (R-80's own (B)), not D
TRUE INSTEAD: R-80 ruled 2.5.0 does not ship shading across a recorded stop; D is off the table. R-80's (B) is "a task
with a stoppage UNSHADED and says so by name": option C, but C kept COMPLETE split tasks shaded across their stops
(4 on the operator's file). CHANGES: C becomes C' — every non-summary task whose §3 segments put a stop BEFORE its done
point is drawn unshaded (done_part None: no span, no mark, 11-cell record row), complete ones included (their Complete
check stays — ruling L6, default yes); named in the studio notes (`doc.notes`) and the README; no gap drawn. Measured
population on the operator's file: 23 of the 27 split tasks (`C' unshades … 23`), 4 of the operator's 8 progress bars
(6997, 5541, 5540, 5543); 2 in-progress split tasks keep their shading (all stops after the done point: 3951, 3981).

### 2.8 N-W and N-E -> two refusals and one statement the design did not have (§3)

## 3 THE DATA RULE (the "stoppage rule") — precise enough to build from
SCOPE: LODESTAR's reader (`reports/schedule_read.py`) only. The product importer, `Assignment.work_pieces`, the CPM,
`tools/mpxj/**`, the bridge and the nine installers do not move.
INPUTS (all already in the XML LODESTAR receives — P8): per `<Task>`: UID, Summary, Milestone, Start, Finish,
CalendarUID; per `<Assignment>` of that task, WHATEVER its ResourceUID (the unassigned -65535 booking included):
every `<TimephasedData>` of Type 1 (remaining work) and Type 2 (actual work): Start, Finish, Value.
WHO GETS SEGMENTS: a non-summary, non-milestone task with at least one Type 1/2 block. Summaries and milestones get none
(draw as today; L-1 "no summary shaded" unchanged).
THE CALENDAR: the task's calendar as `read_mspdi` builds it (`SchedCalendar` of `calendar_uid`; the project calendar
when the task names none or -1). A date d is a WORKING DAY iff `d in working_days or (d.weekday() in work_weekdays and d
not in holidays)` — the product's `Calendar.is_worked` (model/calendar.py:115-119), field for field.
THE RULE:
1. A block is WORKED iff its Value parses and is > 0 minutes. A block with no Value, or a zero Value, is NOT worked — it
   neither closes nor opens anything (it is a hole like any other).
2. Take every worked block of every booking of the task; sort by (Start, Finish).
3. Walk them: the first opens a segment [Start, Finish]. Each next block JOINS the open segment iff its Start <= the
   segment's end, OR no date d with `seg_end.date() < d < block_start.date()` is a working day; joining sets the
   segment's end to max(end, block Finish). Otherwise it opens a new segment.
4. One segment (or none) -> the task has NO segments (`()`): it draws exactly as today. Two or more -> `segments` = the
   list of (start, end) instants; the drawing works on their DATES (convention (i)).
REFUSALS — each WITHHOLDS the task's segments (never the file) and is named in `doc.notes` with the task's name and UID:
- R-a REVERSED OR OUTSIDE: any Type 1/2 block of the task whose Finish is before its Start, or any worked block starting
  before the task's Start or ending after its Finish by more than one minute (24Hour Calendar UID 21 and 33;
  Hard_File_updated3/4 UID 210). Measured: the only task where the rule differs from MPXJ_W (UID 21) is in this class.
- R-c UNREADABLE: a Type 1/2 block of any booking whose Start, Finish or Value does not parse (0 on the population;
  PA2's prototype counted them, `tasks_withheld_unreadable: 0`).
WHAT A WITHHELD TASK DRAWS: it is not known to be unsplit, so under every option it is drawn whole and UNSHADED (done
part None; Complete check unchanged), with the note — never shaded across a stretch the rule could not judge (R-80).
(Ruling L3, default yes.)
WHAT A TASK WITH NO TIMEPHASED BLOCKS DRAWS: exactly as today (`()`; done part as today). This covers an .xml saved by
MS Project if it carries no blocks (P10, UNVERIFIED), every Excel list (no schedule), every hand-authored fixture without
blocks (Z_DIGESTS' plans) and the MPXJ-written files committed without blocks (EVM1/2, jacked_up_schedule_*,
Project5_FX0x, TP4 — PA1).
THE BAR'S OUTER ENDS stay the task's Start and Finish. A leading or trailing stretch the worked blocks do not cover is
NOT a gap (MPXJ gives such tasks one range; on the population the class is 4 tasks — 7197 lead, 614/5259/5770 trail —
none of them split). Statement owed in the ADR; no drawing for it.
KNOWN NOT TO MATCH RAW MPXJ (and what the slide does — LAW 2: equal to MPXJ_W, or refused by name):
| class | tasks (operator file / committed) | MPXJ | the rule / the slide |
|---|---|---|---|
| non-working-time stops (zero blocks over nights/weekends/holidays, 1-2-minute holes) | 621, 732, 5766, 5767 (op); + LTF2 5265, 5269, 5270, 5273, 5278, 5280, 5286, 5307, 5308, 5316, 5317, 5320, 5324, 5341, 5342; Hard_File 14, 187, 188, 269, 302, 321, 398, 401; 24h 33, 94-97, … | split (on the .mpp; fewer on the XML) | one segment, drawn as today — EQUAL to MPXJ_W; vs MS Project UNVERIFIED (Q8) |
| overlap artefact | 7376, 7378 | two overlapping ranges | one segment — EQUAL to MPXJ_W (no gap exists) |
| XML precision loss | 5259 | split on the .mpp (sub-second work) | one segment (its gap holds no working day) — EQUAL to MPXJ_W |
| corrupt blocks | 24h 21 (rev + outside), 33 (outside); Hard_File 210 | reversed range | R-a: withheld, unshaded, named |
| calendar the reader cannot read (recurring exceptions, exception working times) | none found on 30 files | — | rule uses the reader's calendar; UNVERIFIED on other files (§5) |
DONE POINT: unchanged — `_done_part` (lodestar_schedule.py:794-835), its k, its 12th cell, every L-15/L-15a/L-16 pin.

## 4 SUB-STAGES PER OPTION
Model rules (CLAUDE.md, ADR-0564): builder Opus, effort high; first verifier the strongest model (Fable); second verifier
Fable high on a NUMBERS / LAW 1 stage, else Opus high; a fix touching only text/tests Sonnet 5.5 under the
anti-weakening check; re-verify Opus when the fix touches src/ or a LAW guard, else Sonnet; chores Sonnet. Every changed
assert carries a lead note. The .pyz is rebuilt (`python tools/lodestar/build_lodestar.py`) in every sub-stage that edits
a carried module; the 3.10 job must stay green. One verify loop per verifier.

### Common first two (owed under EVERY answer, A, B and C')
S0 ORACLES (red first; no src change)
- Files owned: tests/fixtures/splits/ (NEW: the MPXJ_W table by UID for `Large_Test_File.mpp`, `Large Test File.mpp`,
  `Large Test File2.mpp`, Hard_File family, `24Hour Calendar.mpp`; its generator `GapSplits.java` + the regeneration
  command in a README beside it); synthetic MSPDI fixtures (hand-written, non-CUI): zero-weekend, holiday hole, intraday
  hole, worked block on a non-working Saturday, reversed block (R-a), worked block outside the span (R-a), unreadable
  Value in an unassigned booking (R-c), two bookings on different resource calendars (Hard_File 200 shape), one-day
  segment, done point on a segment end, no blocks at all; a test module tests/reports/test_schedule_splits.py.
- Independent oracle: MPXJ 16.2.0 on the committed .mpp (never on a fixture XML), MPXJ's own calendar for the gap
  verdict; for the four operator bars also the screenshot pixel table (PROBE §1, hand literals, ±1 day).
- Red-first witness: on HEAD the reader has no segments, so `segments(ssi_uid152 fixture, 6997)` == the table fails
  (AttributeError) — and the mutant "every hole splits" (`rule-split 151`) must be red BY NAME against the table.
- Builder Opus high; first verifier Fable; second verifier Fable (numbers oracle).
S1 DATA (NUMBERS, LAW 2)
- Files owned: reports/schedule_read.py (`SchedTask.segments` LAST field default `()`; the §3 reader beside
  `_refuse_unread_assignments`, which stays byte-identical; the docstrings of §2.4), web/lodestar_schedule.py
  (`document` passes segments; under C' `_done_part` consults them), tests/reports/test_schedule_read.py,
  tests/lodestar/test_lodestar_schedule.py.
- Oracle: S0's table (all tasks of all fixtures: equal to the minute; UID 21 / 33 / 210 withheld by name).
- Red-first: S0's tests go green only with the reader; mutants (zero block closes; per-booking only; no calendar;
  validate unassigned) each red by name; the G14 pin unchanged.
- Builder Opus high; first Fable; second Fable.

### Option A — gaps on the Timeline AND Compare, record carries segments (2.5.0)
S0, S1, then:
A2 TIMELINE — onepager.py (`OnePagerItem.segments` LAST; `Placed` solid/shaded/gap runs LAST, in ADDED_2_5_ITEMS; pack/
  draw clip to the window; floor; `shade_shows` segment-aware; inside labels/dates only on a solid run via the `solid`
  seam; legend entry for the dotted stretch; done-mark rule L5; `doc.notes` for withheld tasks), lodestar_slide.js
  (bar clipped by a multi-rect clipPath so the bar stays ONE first `.lss-glyph`; span clipped to shaded runs; gap
  `<line>` after the mark, before badge/dates/label, not `lss-shaft`), lodestar_studio.css (`.lss-gap`, tokens only),
  pptx.py (one `Activity:` shape, one multi-path `Done part:` freeform, `hline` + `dash`, both legend loops), pdf.py
  (union clip, `hline` + `dash`, `_DASHES` preset, `_legend_glyph`), page_space_oracle.py.
  Oracle: page-space oracle taught the segment DATES from S0's table (never the layout's runs) + the screenshot pixel
  table. Red-first: on HEAD 6997's Done part spans x 370.42..576.32 across the gap (PROBE §6) — a "no shaded x inside a
  gap" assert is red there. Render-verify in all four views. Builder Opus high; first Fable; second Fable.
A3 RECORD (LAW 1 + NUMBERS) — session_payload.py (VALUES_WIDTH 13, heading per L4, `_values_row` blank 12th when no done
  part, `_values_of` + validation mirroring the done part's: sorted, ≥ 2, inside [start, finish], text as written),
  onepager_actions.py (RESTORE_COLUMNS 14; the fallback line :814 stays gap-less), LAW 1 sentence for both lists.
  Oracle: the live slide's item segments vs each door's restore (pptx / pdf / xlsx), and released 2.4.0 refusing format
  4 by name. Red-first: 13 cells refused at HEAD (measured); 14 cells by Excel restored silently in the build sim
  (measured) until RESTORE_COLUMNS moves. Builder Opus high; first Fable; second Fable.
A4 COMPARE — onepager_compare.py (`CompareRow.current_segments` LAST; `_compare.shape`/draw runs on the current bar;
  `current_shade` segment-aware; ghost decision Q3; split-change status Q5). Oracle: the same S0 table through a
  Compare pair. Red-first: HEAD's Compare shades 6997 across its gap. Builder Opus high; first Fable; second Fable.
A5 DOCS + ARCHIVE + 3.10 — CONTRACT D6 + R-78/R-80 entries, lodestar/README.md, the 2.5 ADR section (what fell: this
  table), LESSONS, schedule_read docstrings checked; Sonnet for text under anti-weakening; Opus re-verify (.pyz).
SIZE: 7 sub-stages (S0, S1, A2-A5). Honest range 4-7 working days (the finished-part feature G1-G3 took ~1 day for its
build and more for its re-check; this adds a reader, a record cell, three painters and Compare).

### Option B — Timeline complete, Compare honest but plain (2.5.0)
S0, S1, then: B2 = A2 (Timeline only); B3 = A3 + the Compare-withholds rule (current_shade None when the CURRENT row's
segments put a stop before its done point; `CompareRow.current_segments` LAST — it cannot ship before the 13th cell,
§2.6); B4 = A5. Oracle/red-first/models as A2/A3/A5; B3's extra witness: PA3's control (no 13th cell -> restore shades)
must be red.
SIZE: 5 sub-stages (S0, S1, B2, B3, B4). Honest range 3-6 working days.

### Option C' — 2.5.0 draws no gap and shades no stopped task (R-80's (B); gaps in a later version)
S0, S1 (with `_done_part` returning None for a task whose segments put a stop before its done point; R-a/R-c tasks the
same), then C2 DOCS + ARCHIVE: README sentence ("a task whose recorded work stopped for a working day or more before its
Stop date is drawn unshaded until LODESTAR draws the gaps"), CONTRACT note, ADR section, `doc.notes` wording.
No OnePagerItem field, no layout, painter, record or Compare change; the record writes 11 cells on those rows (no format
change). Tests that move: F3_DIGESTS Honeycutt (3948 loses its shading: pptx/pdf/xlsx — a lead note),
test_onepager_schedule_model.py, tests/lodestar/test_lodestar_schedule.py; no ADDED_2_5 pin.
Oracle: S0's table + the done point (k) by hand. Red-first: on HEAD 6997's done_part is 0.736842 (measured) — C's
assert "None" is red there.
SIZE: 3 sub-stages (S0, S1, C2). Honest range 1-2 working days.

## 5 STILL UNVERIFIED — and what would settle it
- U1 What MS Project draws for the non-working-time class (621, 732, 5766, 5767) and the overlap pair (7376, 7378): the
  operator opens those UIDs in MS Project (Q8). The four bars on the screenshot are the only MS Project oracle.
- U2 P10: whether MS Project's own Save-as-XML writes Type 1/2 blocks for an unassigned task: one .xml saved by the
  operator from MS Project with a split task (Q6).
- U3 The reader's calendar on files whose stop verdict depends on an unread recurring exception or exception working
  time: none of 30 files; settles only on more files (the S0 table is the guard for the committed ones).
- U4 PowerPoint vs LibreOffice rendering of a multi-path custGeom and a PDF union clip (M3 §12): render the S0 fixture's
  deck in both (only LibreOffice is here; PowerPoint is the operator's).
- U5 Whether `doc.notes` survives a record restore (read `schedule_from_record` before S1's note is written; a restored
  deck may then lose the "withheld / unshaded" note while keeping the unshaded bar).
- U6 PA3's list of other tests that load split-bearing real files (test_onepager_deck_layout.py:755 LTF2,
  test_onepager_progress_layout.py LTF2/SSI pair, test_onepager_page_space.py:1008 Leveled, tests/lodestar/
  test_lodestar_schedule_page.py / _actions.py): not run; S1's builder runs each named file before and after.
- U7 What MS Project draws for a summary over split children (Summary Tasks unchecked on the screenshot).
- U8 Wall-clock size: a judgement calibrated on G1-G3, not a measurement.

## 6 RULINGS THE LEAD MUST MAKE (yes / no, with my default)
- L1 The data rule is the stoppage rule of §3 (a stop must hold a whole working day of the task's calendar), and its
  oracle is MPXJ_W, not raw MPXJ — so 621-class and overlap tasks draw whole? DEFAULT YES.
- L2 Unassigned bookings are read leniently (Type 1/2 blocks only; an unreadable block withholds that task's segments,
  never refuses the file), keeping G14's pin and `_refuse_unread_assignments` byte-identical? DEFAULT YES.
- L3 A withheld task (R-a, R-c) is drawn whole AND unshaded (Complete check kept), named in the studio notes? DEFAULT YES.
- L4 Is the record's 13th heading written ONLY on a list where some row carries segments (so no unsplit schedule's
  workbook moves)? DEFAULT YES (conditional) — the G1 precedent (unconditional) is the alternative; one of the two
  before A3/B3's first edit.
- L5 When the done point equals a segment's drawn end (5541, 5540, 3948), is the 1-pt done mark omitted? DEFAULT YES
  (ruling 22 is the operator's — if the lead reads this as changing it, it goes to the operator instead).
- L6 Under C', does a COMPLETE task with a stop also lose its shading (R-80 read literally; 4 tasks on the operator's
  file)? DEFAULT YES.
- L7 Is S0 + S1 started now, before the operator answers WHEN (R-78), since A, B and C' all stand on them? DEFAULT YES.
- L8 Does the MPXJ_W oracle table live in tests/fixtures/splits/ with its Java generator and a regeneration command
  (generated by MPXJ, never by our reader), rather than running Java in CI? DEFAULT YES.
- L9 If the operator answers "later": ship C' (not D, which R-80 forbids)? DEFAULT YES.

## 7 THE OPERATOR'S QUESTIONS (kept as they were unless an attack changed one)
Q1 Gaps in 2.5.0 (about three to six more working days) or the next version? Default: the next version. (Range changed
   from "two to four" by the attacks' additions.)
Q2 CHANGED by R-80: "Until the gaps are drawn, a bar whose work stopped part-way (like 6997) will be drawn without its
   shading, with a note saying why — the shading would otherwise claim work on weeks the file records none. Is that
   acceptable for 2.5.0?" Default: yes. (The old default, "keep the shading and say so", is no longer available: R-80.)
Q3 Compare shows the gaps at the same time as the Timeline? Default: Timeline first; Compare's such bars unshaded until then.
Q4 Should the key explain the dotted stretch, and in what words? Default: yes, "Dotted: work stopped".
Q5 A gap that appeared, moved or closed between versions with unchanged dates — listed as changed? Default: no.
Q6 Do you ever give LODESTAR a schedule saved from MS Project as .xml? Default: no (such a file with no work blocks is
   drawn as today).
Q7 May saved PowerPoint/PDF/Excel files remember where work stopped, so reopening redraws the gaps? Default: yes.
Q8 NEW (U1): "In MS Project, do tasks 621, 5767, 7376 and 7378 show dotted gaps? (Their recorded work stops only over
   nights and weekends, or overlaps by a day.)" Default if unanswered: drawn as one bar, with that rule in the README.
