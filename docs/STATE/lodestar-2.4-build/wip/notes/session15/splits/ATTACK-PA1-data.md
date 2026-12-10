# ATTACK-PA1 — the DATA RULE premises (P1, P2, P3, P12, P13; P10 as far as the tree allows)
Plan attacker PA1, 2026-12-10. Tree `build/wt/OP` (detached c664873d, read only; `git status` clean). Every probe lives in
`build/splits/probes/PA1/` (Java `AllSplits.java`, Python `rule_probe.py`, `hole_census.py`, `split_table.py`,
`cmp_splits.py`, `synth/mk.py`); every one is a PROBE (docstring says so), none is the build. Python ran as
`cd build/wt/OP && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=…/OP/src:…/OP/tests python …`; printed
`schedule_forensics from /tmp/claude-0/s/563901153162/scratchpad/build/wt/OP/src/schedule_forensics/__init__.py`.
The operator's .mpp/.xml were read in place by scripts kept outside their folders; nothing was copied into the tree.
Committed fixtures were decompressed into `probes/PA1/fx/` and `probes/PA1/hf/`.

## 0 What MPXJ's rule actually IS (javap -c on tools/mpxj/lib/mpxj-16.2.0.jar — the oracle's own bytecode)
- `ResourceAssignment.getWorkSplits()`: iterate `getRawTimephasedActualRegularWork()` THEN `getRawTimephasedRemainingRegularWork()`
  (file order, not sorted). A block whose total is 0 closes the run. A positive block EXTENDS the open run when
  `run.end.isEqual(block.start)` OR `getEffectiveCalendar().getWork(run.end, block.start, HOURS) == 0` (no working MINUTE in the
  hole); otherwise it opens a new range.
- `ResourceAssignment.getEffectiveCalendar()`: task calendar, COMBINED with the resource's calendar when the resource is
  time-based and the task does not ignore resource calendars (`CombinedCalendar`); manual tasks wrap it.
- `Task.calculateWorkSplits()`: summary -> empty; else `reduce` over the assignments' lists with `reduceWorkSplits` /
  `addWorkSplit` (merge when touching, intersecting, or no working minute between, on the TASK's effective calendar).
So MPXJ's hole test is minute-level and resource-aware; the design's is whole-working-day on the task calendar.

## P1 — MPXJ getWorkSplits = MS Project's drawn segments on the four bars — SURVIVED
- Probe: `java -cp "jc:tools/mpxj/lib/*" AllSplits <operator .mpp>` -> `probes/PA1/op_mpp.txt` (`# tasks 2126 | with >1 work split: 34`);
  then a hand conversion of PROBE §1's pixel runs with its calibration (x = 769.483 + 23.4357·week from Sun 2024-06-02).
- Printed: `6997 px 1279 1282 -> 2024-11-01 .. 2024-11-02 | MPXJ 2024-11-01 08:00 .. 2024-11-01 17:00`,
  `6997 px 1500 1727 -> 2025-01-06 .. 2025-03-15 | MPXJ 2025-01-06 08:00 .. 2025-03-14 17:00`, … `segments 10`.
  All 10 segments (2+3+3+2 — CHECK's correction of the design's "9" stands) equal to the day (right edge = end of MPXJ's last day).
- The same 10 ranges come out of MPXJ on the COMMITTED `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` (see P3).

## P2 — a calendar-aware std-lib rule reproduces MPXJ on EVERY split task, to the day — FELL
Probe: `rule_probe.py <xml> <MPXJ-on-.mpp dump> <MPXJ-on-XML dump>`. Rule "design" = the design's words: per booking, Type 1+2
blocks sorted by start; a zero block closes the run; a positive block extends it unless the hole holds a WORKING DAY of the
task's calendar (LODESTAR's own `SchedCalendar` from `read_mspdi`; days strictly between); unassigned bookings included; task =
union of its bookings' runs. Rule "mpxjport" = a port of the bytecode above with an hour-level calendar built in the probe.
(Red first: my first union step re-applied the hole rule inside one booking and printed `rule-split 27 … only-oracle [621, 732,
5259, 5766, 5767, 7376, 7378]` — the diff can and does fail.)
- Operator XML: `[design vs MPXJ-on-.mpp] rule-split 32 oracle-split 34 both 32 | only-rule [] | only-oracle [7376, 7378] |
  both-but-days-differ [5259] | both-but-minutes-differ 1` -> to the MINUTE on 31 of 34. M1's "33" is not reproduced.
  * 7376, 7378 (MPXJ "split", rule one segment): the actual block runs to 2025-02-10 17:00 while the remaining block starts
    2025-02-10 08:00 (`ACT 2019-04-15T08:00 .. 2025-02-10T17:00`, `REM 2025-02-10T08:00 ..`); MPXJ's `getWork(later, earlier)`
    is non-zero so it opens a second range that OVERLAPS the first by a day. No gap exists: an MPXJ artefact; merging is right,
    but it is not "= MPXJ".
  * 5259 (segments differ): the .mpp holds sub-second actual-work blocks (`ACT 2024-01-03T13:00 .. 14:45:36 0.008m`, 0.002m …);
    the converted XML writes them `PT0H0M0S` (line 507214 of the XML). XML-derived: [11/30..2024-01-03 12:00][01-04..02-21];
    MPXJ on the .mpp: [11/30..03-15][03-18 13:00..03-22 12:00]. Irreducible from the XML (MPXJ reading the XML agrees with the rule).
- The class beside the case (other committed files, MPXJ on each intake .mpp as oracle):
  * `fuse_ltf/Large_Test_File` (43 split): `both-but-days-differ [5259, 5270]`. 5270 (0 %, four bookings, resources working
    afternoons): the union leaves a 12:00-13:00 lunch hole between two bookings -> an extra segment MPXJ does not have.
  * Hard_File family: `only-rule [200]` (Hard_File, _updated, _updated2), `only-rule [188, 200]` (_updated3), `only-rule [188, 200,
    398]` (_updated4_24h) — FALSE GAPS: multi-booking tasks whose resources sit on different calendars (UID 200: rule
    [08-20 20:00..08-21 00:00][08-21 08:00..12:00], MPXJ one range). MPXJ closes the 00:00-08:00 hole because no working minute
    is in it on the task calendar.
  * Re-run with the union ALSO using the whole-working-day test (`PA1_UNION_HOLE=1`): the false gaps go, but true MPXJ splits are
    lost: `only-oracle [398]` (Hard_File), `[302]` (_updated3, _updated4_24h), `[5270, 5317, 5324, 7376, 7378]` (fuse_ltf),
    `[5270, 5273, 5307, 5308, 5317, 5324]` (LTF2). Neither reading of "union" matches: the hole test must be minute-level.
  * Synthetic MSPDI (`probes/PA1/synth/`, MPXJ reading them): `intraday_hole` (actual to Tue 12:00, remaining from Wed 13:00)
    MPXJ `2` ranges, design rule 1 (`only-oracle [1]`); `zero_weekend` (zero block Fri 17:00 -> Mon 08:00) MPXJ-on-MSPDI 1,
    design 2 (`only-rule [1]`) — but MPXJ on the .mpp splits that shape (621 class), so MPXJ disagrees with itself here;
    `weekend_hole`, `holiday_hole` (task-calendar holiday Thu), `zero_ends` agree. Population count of the intraday class in
    committed files (`hole_census.py`): `hole day=True min=True` 5 / 5 / 90, `day≠min` 0 — latent only.
  * `mpxjport` (minute test, combined resource calendars, act-then-rem order) vs MPXJ-on-.mpp: Hard_File ×5 all exact,
    Project2/5 exact (0 splits), fuse_ltf / LTF2 / operator exact except 5259 (data loss), 7376/7378 (overlap; the port does not
    copy MPXJ's reversed-range quirk) and Hard_File_updated3 UID 403 (the fixture XML is not the same revision as the intake
    .mpp: port = MPXJ-on-XML there).
- WHAT IS TRUE INSTEAD: the operator file passes (31/34 to the minute; the three misses explained: 2 MPXJ overlap artefacts, 1 XML
  precision loss). The rule AS SPECIFIED is not MPXJ's rule and fails on the committed population in two directions (false gaps
  on multi-calendar bookings; missed intraday gaps). Matching MPXJ needs a minute-level hole test on the task calendar combined
  with each time-based resource's calendar — which LODESTAR's `SchedCalendar` (whole days, one dominant day pattern,
  `schedule_read.py:189-200`, `_build_calendar` 722-801) cannot express, and which reads `<Resources>` calendars it does not read
  today. CHANGES: B1 is not "a reader rule": it needs an hour-level calendar reader (new numbers surface, Fable-verified), OR the
  lead rules a NON-MPXJ rule (see P13) and the oracle becomes "MPXJ, minus named classes". Either way the oracle must be MPXJ on
  the .mpp, never MPXJ on the fixture XML (N2).

## P3 — the committed, non-CUI intake carries the same four split tasks — SURVIVED, with corrections
- Probe: AllSplits on all five intake files under `00_REFERENCE_INTAKE/mpp/` with "Large" in the name (only FOUR names START with
  "Large"; the fifth is `SRA Large Test File2.mpp`) + `cmp_splits.py` against the operator's dump.
  Printed: `Large_Test_File.mpp: split A 34 split B 34 both 34 … same ranges 34 differ []` — all four (6997/5541/5540/5543)
  `EQUAL`, to the minute. `Large Test File.mpp`: 43 split, the 34 `same ranges 34` + 9 more. `Large Test File Leveled.mpp` 45,
  `Large Test File2.mpp` 120, `SRA Large Test File2.mpp` 120: the four present but with DIFFERENT segments (e.g. 6997 Leveled
  ends 2025-03-19 08:25; LTF2 has three ranges incl. 2027-09-09).
- Not the same file: sha256 differs (operator b196f7b4…, intake 96ceb7d1…); 64 non-split tasks' ranges differ; the operator's XML
  is `<Revision>8` (saved 2026-12-10, title changed, Flag13 on 19 fields, Text4 alias "Swimlane"); the committed twin is
  Revision 4 with NO Flag13 / Swimlane definitions — the operator's 18-row selection cannot be rebuilt from committed files;
  a test must select 6997/5541/5540/5543 by UID.
- Fixtures: both carry TimephasedData. `fuse_ltf/Large_Test_File.mspdi.xml.gz` (named in A0) has 5,634 blocks and is the
  conversion of `Large Test File.mpp` (spaced; MPXJ-on-it = 43 splits, Revision 1), NOT of `Large_Test_File.mpp`. The exact twin
  is `ssi_uid152/Large_Test_File.mspdi.xml.gz` (5,158 blocks = the operator XML's count; 34 splits; the four tasks' Type 1/2
  blocks `IDENTICAL` to the operator XML; design rule on it = the same 32/34 result).

## P12 — split tasks at 0 % exist — SURVIVED
- Probe: `split_table.py <operator XML> op_mpp.txt` -> `pct==0: [7262, 7265]` (`pct==100: [621, 629, 732, 4642, 5236, 5259,
  5766, 5767, 7113]`, 23 in progress). Both 0 % rows: remaining-only blocks with one-day zero blocks (`REM 2025-02-25 … 0.0m`),
  gaps of kind W, Stop null. Others on the population: fuse_ltf/LTF2 5270 (0 %, multi-booking), Hard_File_updated3 403 (0 %).
  A row with segments and no done part is a real case.

## P13 — many-gap bars are real splits, not a writer artefact — FELL (as stated)
- Probe: `split_table.py` classifies every MPXJ gap on the task's calendar: W holds a whole working day; m working minutes but no
  working day; n no working minute (night/weekend/holiday, only via a zero block); - negative. Printed:
  `621 | 100 | cal 3 | 1 booking -65535 | 326 segs | mnmnmn… | drawn 34 stretches [4.2, 4.2, …]`,
  `732 … 6 | mnmnm | 1 [6.3]`, `5766 … 5 | mnmn | 1 [4.2]`, `5767 … 47 | nmnm… | 5 [6.3, 4.2, …]`, `5259 … 2 | m | 1 [6.3]`;
  `no W gap (only m/n/-): [621, 732, 5259, 5766, 5767, 7376, 7378]`; `gap kind totals: m 192, n 189, W 59, - 2`.
- 621/732/5766/5767: actuals recorded 06:00-08:00 and 17:00-18:00 against "Dynetics Standard" (08-12, 13-17), with a zero-value
  block 11:59-12:00 every day and zero blocks over every night/weekend (`ACT 2023-01-19T18:00 .. 2023-01-20T06:00 0.0m`; in the
  XML at line 463722). MPXJ-on-.mpp = the rule's count (326 / 6 / 5 / 47): the blocks are in the file, not invented by the
  writer — but NOT ONE gap stops working time: they are 2-minute holes and night/weekend/holiday zero blocks. MPXJ's own MSPDI
  reader DROPS those zero blocks (MPXJ on the same XML: 164 / 4 / 3 / 24), so MPXJ disagrees with itself.
- 5259 IS a writer artefact (P2: sub-second values written as zero).
- What a slide draws (design rule + P6's candidate convention, 2.10101 pt/day): 621 = 34 dotted stretches of 4.2 pt, one per
  weekend, along a 243-day bar (a dashed bar); 5767 five, 732 one (6.3 pt over a weekend + holiday Monday), 5766 one; intraday
  m-gaps vanish at day resolution; 5259 a 2.1 pt gap at 2024-01-03 and 2024-02-22..03-22 covered by no segment.
- Whether MS Project draws 621-class bars split: UNVERIFIED (none is in the operator's screenshot). CHANGES: "a minimum-gap
  rule" is the wrong lever; the choice is MPXJ-faithful (dashed weekend bars on complete tasks) vs a stoppage rule (a gap counts
  only if it holds a working day: 27 tasks on this file, = every split the operator's four bars show). Both are LAW 2 rulings.

## P10 — MS Project's own "Save as XML" writes Type 1/2 blocks for an unassigned task — UNDECIDED
- Probe: census of every tracked MSPDI file (writer hints, `<TimephasedData>` count, `-65535` count). Every file with blocks is
  MPXJ-written (`<SaveVersion>14`, `<Name>project.xml`, `standalone="yes"`); the hand-authored TP*.xml carry none. No
  MS-Project-saved split XML is in the tree. Missing: an XML the operator saves from MS Project with a split task.
- Usable facts: MPXJ-written files WITHOUT blocks exist and are committed (EVM1/2, jacked_up_schedule_*, Project5_FX0x,
  TP4_DataCenter_v3_FX0x: TP=0) — the "no blocks -> draw as today" fixture needs no new file. And (P13) MPXJ's MSPDI reader
  itself discards zero-value blocks in non-working time, so an .xml route and MPXJ disagree on that class whatever MS Project writes.

## Premises the design rests on that are NOT in its list, found false
- N1 "MPXJ's 34 is the population of gaps to draw": 2 are overlap artefacts (7376, 7378), 5 hold no working day (621, 732, 5259,
  5766, 5767); 27 have a gap holding a working day.
- N2 "MPXJ on the committed fixture XML is the A0 oracle": MPXJ-on-XML != MPXJ-on-.mpp on 621, 732, 5259, 5766, 5767 (all
  fixtures and the operator XML). The oracle must come from the .mpp.
- N3 "the converted XML carries everything the .mpp holds about a split": sub-second work is written as PT0H0M0S (5259).
- N4 "the task's calendar decides a hole": MPXJ uses task ∩ time-based resource calendar per booking (Hard_File 200/188/398), at
  minute resolution; LODESTAR's SchedCalendar has neither.
- N5 "worked segments run from the bar's Start to its Finish": not on 5259 (XML segments end 2024-02-21, Finish 2024-03-22) nor
  5767 (first segment starts 17:00 of the Start day); the design must say what the uncovered stretch draws.
- N6 "fuse_ltf/Large_Test_File.mspdi.xml.gz is the operator's schedule": it is `Large Test File.mpp` (43 splits); the twin is
  `ssi_uid152/Large_Test_File.mspdi.xml.gz`.
- Note for P6's attacker (not my premise): under the candidate "x(d1)..x(d2) like the bar", a gap is drawn one day wider than
  MS Project draws it (5543: MS Project 1517-1526 px = Sat..Mon, 3 days; x(01-10)..x(01-14) = 4 days; 7113's one zero day = 4.2 pt).

## Not tested (class absent from every committed file)
Elapsed-duration split tasks (the only elapsed task, Hard_File UID 146, is not split); intraday working holes inside one booking
(0 occurrences; synthetic only).
