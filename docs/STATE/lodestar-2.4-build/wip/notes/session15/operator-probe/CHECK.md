# CHECK notes (independent checker of PROBE.md) — head c664873d
Started 2026-12-10. Own scripts in py/check/, own outputs in out/check/. Probe scripts NOT reused.
- [x] a screenshot read  - [x] b own conversion + own reader + hand arithmetic  - [x] c PNG + PPTX EMU  - [x] rulings

## a SCREENSHOT (done) — own scripts py/check/shot.py, crops.py, px2.py, px3.py; own PNG out/check/shot-full.png (2000x1088), crops out/check/c-*.png, runs out/check/px3.txt
Read by eye (c-table.png): 15 rows, all Summary=No, Flag13=Yes, Swimlane=TEST. The five asked:
 1238/6997 51% 49 days 11/1/2024 3/14/2025 | 1246/6531 45% 64 days 12/27/2024 3/31/2025 | 1248/5541 95% 104 days 7/22/2024 3/3/2025
 1249/5540 88% 116 days 7/22/2024 3/3/2025 | 1252/6998 79% 70 days 11/18/2024 3/3/2025. Other ten rows read too; ID gaps 1239, 1244, 1251.
Ribbon (c-ribbon.png): Show/Hide "Summary Tasks" box EMPTY (also "Outline Number", "Project Summary Task" empty). Toolbar date box "2/7/25". Flag13 header has the funnel.
Own calibration (px2.py, header row y=241): 52 weekly ticks 769.5 .. 1965.0, steps 23.0-24.0 px; tick0 = Sun 2024-06-02 (label "2" under Jun '24) -> 3.3487 px/day.
Red line: columns 1610 (+1611 tint) -> 2025-02-07 23:45 .. 02-08 06:55 = end of Fri 2025-02-07 (Stop 17:00 would be x 1609.1). Reading error +-1 px = +-0.3 day.
Dark progress line (px3.py, centre row of each bar; x inclusive; date of the column AFTER the last dark one):
 6997: D 1279-1281 (11/1) | dotted | D 1500-1608 -> ends 2025-02-07 16:35, the red line follows; light body to 1727 (3/14-15)
 6531: D 1467-1608 -> ends 2025-02-07 16:35 at the red line; light body to 1783 (3/31)
 5541: D 938-1281 (7/22..11/1) | dotted | D 1393-1516 (12/5 .. ends 2025-01-11 05:14 = end of Fri 1/10 +0.5 d) | dotted across the red line | light 1667-1690 (2/25..3/3), no dark
 5540: D 938-1131 (7/22..9/17) | dotted | D 1219-1516 (10/14 .. end of 1/10) | dotted across the red line | light 1620-1690 (2/11..3/3), no dark
 6998: D 1336-1608 -> ends 2025-02-07 16:35 at the red line; light body to 1690 (3/3)
 (also 6530 D 1199-1281 whole bar; 5542 D 938-1608; 5543 D 938-1516 | gap 1517-1526 | D 1527-1608)
=> my pixel runs equal the probe's runs column for column on all eight (found independently, own classifier).

## b OWN CONVERSION + OWN READER (done) — out/check/ltf.xml (23,167,488 B, my own java run), py/check/rd.py -> out/check/rd.txt, flagged-check.json
StatusDate 2025-02-07T17:00:00 ; CurrentDate 2026-12-10T16:01:30 (= my conversion clock) ; MinutesPerDay 480 ; 2126 tasks ; 2115 assignments (1918 ResourceUID<0).
Flag13 = 188743974 (no alias), Text4 = 188743740 alias "Swimlane". Flag13=1 on 18 tasks, all Text4 "TEST": 15 Summary=0 + 3 Summary=1 (1239/6446, 1244/6528, 1251/5570).
UID  | Start            | Finish           | Stop             | Resume           | %
6997 | 2024-11-01 08:00 | 2025-03-14 17:00 | 2025-02-07 17:00 | 2025-02-10 08:00 | 51
6531 | 2024-12-27 08:00 | 2025-03-31 17:00 | 2025-02-07 17:00 | 2025-02-10 08:00 | 45
5541 | 2024-07-22 08:00 | 2025-03-03 17:00 | 2025-01-10 17:00 | 2025-02-25 08:00 | 95
5540 | 2024-07-22 08:00 | 2025-03-03 17:00 | 2025-01-10 17:00 | 2025-02-11 08:00 | 88
6998 | 2024-11-18 08:00 | 2025-03-03 17:00 | 2025-02-07 17:00 | 2025-02-10 08:00 | 79
Hand arithmetic (py/check/hand.py -> out/check/hand.txt; literals typed from rd.txt; days and whole days counted on the calendar by me first, the script asserts them):
 6997: days 133 (30+31+31+28+13) ; Stop-Start 98 d 9 h = 98.375 ; Finish-Start 133.375 ; 98.375*133/133.375 = 98.0984 -> k 98 ; 98/133 = 0.736842 ; start+98 = 2025-02-07
 6531: days 94 ; 42.375 / 94.375 * 94 = 42.2066 -> k 42 ; 42/94 = 0.446809 ; 12/27 + 42 = 2025-02-07
 5541: days 224 ; 172.375 / 224.375 * 224 = 172.0869 -> k 172 ; 172/224 = 0.767857 ; 7/22 + 172 = 2025-01-10
 5540: same dates and Stop as 5541 -> k 172, 0.767857, 2025-01-10
 6998: days 105 ; 81.375 / 105.375 * 105 = 81.0854 -> k 81 ; 81/105 = 0.771429 ; 11/18 + 81 = 2025-02-07
 (5542 / 5543: k 200 of 224 = 0.892857 -> 2025-02-07 ; 6530 100 % -> 1.0.) L-16 does not bite: no date window chosen (record "window": null).
 = the probe's numbers, digit for digit.
Timephased (assignment, ResourceUID -65535 on every flagged leaf): 6997 T2 11/1 8h | T2 11/4..1/3 no Value | T2 1/6..2/7 192h | T1 2/10..3/14 192h ;
 5541 T2 7/22..11/1 592h | T2 11/4..12/4 none | T2 12/5..1/10 200h | T1 2/25..3/3 40h ; 5540 T2 7/22..9/17 328h | 9/18..10/11 none | 10/14..1/10 488h | T1 2/11..3/3 112h ;
 5543 T2 7/22..1/10 960h | 1/13 none | 1/14..2/7 144h | T1 2/10..3/3 120h. No task-level split element in the XML (grep below).
 Whole file: 29 ASSIGNMENTS carry >= 1 valueless Type-2 block, 27 of them unassigned; the valueless Type-2 BLOCKS number 449 by my count (see 'rulings': the probe's final
 text says "27 of the file's 29 zero-work blocks" — its own PROBE.md says assignments; the final sentence's unit is wrong).

## c OWN RUN OF THE HEAD'S ARCHIVE + EMU (done) — py/check/drive.py (http.client, port 8951) -> out/check/mine/ ; py/check/pz.py, emu.py, cmp.py, rec.py
Archive: wt/OP/lodestar/LODESTAR.pyz sha256 ae3c69fb…, `build_lodestar.py --check` -> "is current (1,848,003 bytes)"; worktree clean before and after.
Console banner (my server.log): "LODESTAR 2.4.0 — One-Pager Studio". Upload name "Large Test File.mpp"; lane 'Swimlane (Text4)' ext:188743740; include 'Flag13' ext:188743974.
No data date chosen: state dataDate 2026-12-10, "the computer's date"; nodate.pptx has 150 shapes and NO 'Data date' shape. With today=2025-02-07: deck.pptx 157 shapes.
EMU (emu.py -> out/check/emu-mine.txt): 13 month lines Jul 1 2024 (1,422,400) .. Jul 1 2025 (11,161,632), 26,682.83 EMU/day = 2.10101 pt/day, all 13 on the line (residual 0).
 UID  | Activity x .. x+cx            | Done part end | x(Stop date) | diff  | cx ratio
 6997 | 4,704,388 .. 8,253,204 (11/1 .. 3/14) | 7,319,305 | 7,319,305 | 0 EMU  | 0.736842
 6531 | 6,198,626 .. 8,706,812 (12/27 .. 3/31)| 7,319,306 | 7,319,305 | +1 EMU | 0.446809
 5541 | 1,982,739 .. 7,959,693 (7/22 .. 3/3)  | 6,572,185 | 6,572,186 | -1 EMU | 0.767857
 5540 | same                                   | 6,572,185 | 6,572,186 | -1 EMU | 0.767857
 6998 | 5,157,996 .. 7,959,693 (11/18 .. 3/3)  | 7,319,306 | 7,319,305 | +1 EMU | 0.771429
 (5542 / 5543 -1 EMU, 0.892857 ; 6530 whole bar, 1.000000.) 1 EMU = 1/26683 day. Data date line x = 7,319,305 = 2025-02-07.
 Each Done part is ONE custGeom shape starting at the bar's left edge (left-edge diff 0): continuous, no gap. 8 Done part, 7 Done mark (none on 6530), 3 summaries: none.
Operator deck vs my head deck (cmp.py): 17 of 19 members sha-equal; slide1.xml and customXml/item1.xml differ. 139 vs 157 shapes: +8 Done part, +7 Done mark, +2 Legend, +1 Legend text.
 Activity / Label / Start date / Finish date / Source / Subtitle: 0 EMU and no text difference. 'Legend: data date', 'Legend: TEST' and their texts moved +143.18 pt.
 Record: inner format 4 in both, derived "schedule", today 2025-02-07; operator's value rows 11 cells; mine 12 cells on 8 rows = 0.736842, 1.0, 0.446809, 0.892857, 0.767857, 0.767857, 0.892857, 0.771429.
 docProps app/core: Application LODESTAR, title One-Pager, creator LODESTAR — no version; sha-equal between the two decks.
My deck vs the probe's dd deck: same 157 shapes, 0 EMU everywhere; only the Source text ("Large_Test_File.mpp" in the probe's) differs.
State: done_part per uid = the hand values; takeaway "1 swimlanes, 0 milestones and 18 activities on one slide — 2024 to 2025."
PNG read (c): the probe's out/lodestar-2.5-slide.png, lodestar-2.5-studio-slide-small.png and operator-deck-slide.png, and my own out/check/mine/pdf-1.png (my deck.pdf, pdftoppm 144 dpi):
 what the probe says it saw IS there — dark from the bar's start to the red line on 5542, 5543, 6997, 6998, 6531; dark to ~1/10/25 with a thin white tick on 5541, 5540; 6530 whole dark
 + the check; the three summaries (LROLn…=6528, MuDwS…=5570, XvbSt…=6446) plain; every bar ONE solid rectangle; legend "Shaded: work done through the Stop date". The operator's own deck: no shading at all.
 My pixel runs on my PDF render (py/check/slidepx.py): dark ends 575.0 pt (5542, 5543, 6997, 6998), 516.0 pt (5541, 5540) vs done-part end 576.32 / 517.49 pt: 1.3-1.5 pt = 0.6-0.7 day
 (the 1-pt white Done mark sits on the last point; 2.10101 pt/day). No dark run on a summary row.

## d THE REST, each by my own run
- MPXJ splits (py/check/j/ChkSplits.java, my own; out/check/splits-check.txt): 6997 [11/1][1/6..3/14] ; 5541 [7/22..11/1][12/5..1/10][2/25..3/3] ; 5540 [7/22..9/17][10/14..1/10][2/11..3/3] ;
  5543 [7/22..1/10][1/14..3/3] ; other flagged leaves 1 range ; summaries 0 ; 34 tasks with > 1 split ; getCompleteThrough 6997 = 2024-12-09T16:55 (5541 12-10, 5540 12-16).
  That is TEN segments on the four split bars (2+3+3+2), each equal to my pixel runs to the day. The probe's sentence says "all 9 segments": a count slip, 10 is right.
- Zero-work blocks (py/check/tp.py): 29 ASSIGNMENTS carry a valueless Type-2 block, 27 of them unassigned; the BLOCKS are 432 valueless (428 in unassigned assignments) + 17 explicit PT0H.
  The probe's two final sentences say "27 of the file's 29 zero-work blocks": wrong unit (its own PROBE.md line 119 says assignments). Direction unchanged.
- No split element: 71 distinct <Task> child tags, none a split; the only tags with "plit" in the file are LevelingCanSplit and SplitsInProgressTasks.
- Screenshot rows vs file: my by-eye transcription of 15 rows == my reader, 15 of 15; flagged IDs not shown: 1239, 1244, 1251 (the three Summary=1).
- Code lines: importers/mspdi.py:1277 `resource_uid < 0: continue` ; reports/schedule_read.py:1119-1120 same skip, _refuse_unread_assignments only raises on unreadable time-phased values ;
  web/lodestar_shell.py:34 VERSION = "2.4.0" ; web/onepager.py:776 f"{drawn} swimlanes, …" ; tools/mpxj/MpxjToMspdi.java:100 setWriteTimephasedData(true) ;
  status_date: parsed at schedule_read.py:1461/1509, no reader of it in web/lodestar*.py or reports/onepager*.py ; "2025-02-07" occurs 0 times in my state-nodate.json and page-unmapped.html.
- Builds (my own `git show <c>:lodestar/LODESTAR.pyz` into out/check/builds/, my driver, LODESTAR_MPXJ = the head's tools/mpxj, which is unchanged ab48e3e..HEAD):
  origin/main (54c5c96): 54 members, no mpp_bridge, no lodestar_schedule, no schedule_read. ab48e3e (2026-12-05 13:08Z, the archive commit just before e3c2e81): deck 13,487 bytes,
  19 of 19 members sha-equal to the operator's deck. e3c2e81 (2026-12-06, G1): 13,614 bytes, slide1.xml and customXml/item1.xml differ. All three archives carry VERSION "2.4.0".
- Axis counterfactual (out/check/ltf-no5570.xml = my XML with UID 5570's Flag13 set to 0, uploaded to the head archive): 17 items, month labels Jul..Apr (10), not Jul..Jul (13). So 5570 does stretch the axis.
- Tests touching the done part: `grep -rl done_part tests` = 12 files; with "Done part|done part" too = 18. The probe's "16" is not reproduced by either pattern (an estimate, not load-bearing).
- CONTRACT ruling 24 (CONTRACT.md:147): "the finished part ends where MS Project's own Gantt progress bar ends" — it speaks of the END only.

## RULINGS (all steps done; worktree clean, HEAD c664873d…)
q14 CONFIRMED · eighteen_vs_fifteen CONFIRMED · rows CONFIRMED (segment count is 10, not 9) · splits: data / reach CONFIRMED, "27 of 29 blocks" REFUTED as worded (assignments), SIZE UNDECIDED (a judgement)
findings 1, 2 facts CONFIRMED (class is the lead's) · 3 CONFIRMED but for the unit · 4 CONFIRMED · 5 CONFIRMED · 6 CONFIRMED · 7 CONFIRMED · 8 CONFIRMED · 9 CONFIRMED · 10 CONFIRMED
