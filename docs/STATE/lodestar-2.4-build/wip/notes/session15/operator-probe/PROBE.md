# PROBE notes (operator's file / deck / screenshot) — head c664873d
Started 2026-12-10. Status per step below; updated as I go.
- [ ] 1 screenshot  - [ ] 2 file  - [ ] 3 head's LODESTAR  - [ ] 4 Q14  - [ ] 5 deck vs deck  - [ ] 6 work stoppage

## 1 SCREENSHOT (done) — scripts py/shot_crop.py, py/shot_ticks.py, py/shot_bars.py; png copy out/msproject.png
Calibration: weekly ticks (Sundays) on header row y=241, 52 ticks, tick0 x=770 = Sun 2024-06-02; least squares
x = 769.483 + 23.4357*week => 3.348 px/day, max residual 0.52 px. So 1 px = 0.30 day. Reading error I state: +-1 day
(left edges land within 0.5 px of "Start 08:00"; right edges are drawn ~+1.5..2 px = ~+0.5 day past "Finish 17:00").
Red line: one column x=1610 (tinted 1609, 1611). 2025-02-07 17:00 -> x=1608.8 ; 2025-02-08 00:00 -> 1609.8. Red line = Fri 2025-02-07
end of day (+-0.5 day). Toolbar also shows "2/7/25". Ribbon: "Summary Tasks" box UNCHECKED (Show/Hide), Flag13 column has a filter icon.
Rows (ID | UID | Flag13 | Swimlane | % | Dur | Start | Finish), "Summary" column = No on all 15:
1238 6997 Yes TEST 51% 49d 11/1/2024 3/14/2025 | 1240 6533 0% 32d 3/3/2025 4/15/2025 | 1241 6532 same | 1242 6534 same | 1243 6535 same
1245 6530 100% 19d 10/8/2024 11/1/2024 | 1246 6531 45% 64d 12/27/2024 3/31/2025 | 1247 5542 90% 154d 7/22/2024 3/3/2025
1248 5541 95% 104d 7/22/2024 3/3/2025 | 1249 5540 88% 116d 7/22/2024 3/3/2025 | 1250 5543 90% 153d 7/22/2024 3/3/2025
1252 6998 79% 70d 11/18/2024 3/3/2025 | 1253 5571 0% 21d 3/17/2025 4/14/2025 | 1254 5738 0% 5d 4/15/2025 4/21/2025 | 1255 5739 0% 1d 4/22/2025 4/22/2025
Missing IDs in the run 1238..1255: 1239, 1244, 1251 (three rows hidden).
DISAGREEMENTS WITH THE LEAD'S TRANSCRIPTION: none (all 15 rows, and the four split bars, agree).
Bars (pixel runs, x inclusive; D = dark progress line, B = bar body, dotted = split gap):
6997: B 1279-1282 (D 1279-1281) = Fri 2024-11-01 (one day) | dotted 1283-1499 | B 1500-1727 = Mon 2025-01-06 .. Fri 2025-03-14 ; D 1500-1608 then the red line -> progress ends AT the red line 2025-02-07
6530: B 1199-1282, D 1199-1281 (whole bar) -> 2024-10-08 .. 2024-11-01
6531: B 1467-1783, D 1467-1608 -> progress ends at the red line 2025-02-07
5542: B 938-1689, D 938-1608 -> red line 2025-02-07
5541: B 938-1282 (to Fri 2024-11-01) | dotted 1283-1392 | B 1393-1516 (Thu 2024-12-05 .. Fri 2025-01-10) | dotted 1517-1666 (crosses the red line) | B 1667-1689 (Tue 2025-02-25 .. 2025-03-03). D 938-1281 and 1393-1516 -> progress ends Fri 2025-01-10 (+-1 d)
5540: B 938-1131 (to Tue 2024-09-17) | dotted 1132-1218 | B 1219-1516 (Mon 2024-10-14 .. Fri 2025-01-10) | dotted 1517-1619 (crosses the red line) | B 1620-1689 (Tue 2025-02-11 .. 2025-03-03). D 938-1131 and 1219-1516 -> progress ends Fri 2025-01-10 (+-1 d)
5543: B 938-1516 (to Fri 2025-01-10) | dotted 1517-1526 | B 1527-1689 (Tue 2025-01-14 .. 2025-03-03). D 938-1516 and 1527-1608 -> red line 2025-02-07
6998: B 1336-1689, D 1336-1608 -> red line 2025-02-07
0% rows: no D anywhere. 6533/6532/6534/6535 B 1688-1834 ; 5571 B 1735-1830 ; 5738 B 1831-1853 ; 5739 B 1855-1857.

## 2 THE FILE (done) — out/Large_Test_File.xml (+ .views.json), py/mspdi_read.py -> out/flagged.json, py/mspdi_tp.py, py/SplitProbe.java -> out/splitprobe.txt
sha256 mpp b196f7b42bb9ebd391701c435aa383d7f7c9f4dadae84c2e471dc812be3c88bf ; pptx c071ca64a700… ; webp 1c936d4efe95…
MPXJ 16.2.0 one-shot convert: 3.5 s, 23.2 MB XML. Project StatusDate 2025-02-07T17:00:00 ; CurrentDate = the conversion clock (2026-12-10, MPXJ writes "now") ;
MinutesPerDay 480 ; SplitsInProgressTasks 1 ; 2126 tasks ; 2115 assignments. Flag13 = FieldID 188743974 (no alias) ; Text4 = FieldID 188743740 alias "Swimlane".
Flag13 true on 18 tasks, ALL Text4 = "TEST": 15 non-summary + 3 SUMMARY (Summary=1): ID 1239 UID 6446 (0%, 3/3/2025-4/15/2025), ID 1244 UID 6528 (58%, 10/8/2024-3/31/2025),
ID 1251 UID 5570 (33%, 11/18/2024-7/30/2025). MS Project hides exactly those three (IDs 1239, 1244, 1251 are the gaps in the screenshot) -> its ribbon box "Summary Tasks" is unchecked.
EVERY screenshot row == the file (UID, %, duration = Duration/8h, Start, Finish): 15 of 15, no difference.
Stop / Resume in the file: 6997 2025-02-07 17:00 / 02-10 08:00 ; 6530 2024-11-01 17:00 (=Finish) ; 6531 02-07 / 02-10 ; 5542 02-07 / 02-10 ;
5541 2025-01-10 17:00 / 2025-02-25 08:00 ; 5540 2025-01-10 17:00 / 2025-02-11 08:00 ; 5543 02-07 / 02-10 ; 6998 02-07 / 02-10.
SPLITS in the converted XML: no task-level split element exists in MSPDI. The task carries only Stop / Resume. The split lives in the ASSIGNMENT's
<TimephasedData> (the converter turns setWriteTimephasedData(true) on, ADR-0491): Type 2 (actual work) blocks, a block with NO <Value> = a zero-work gap; Type 1 = remaining work.
  6997: T2 11/01 8h | T2 11/04..2025-01-03 NONE | T2 2025-01-06..02-07 192h | T1 02-10..03-14 192h
  5541: T2 7/22..11/01 592h | T2 11/04..12/04 NONE | T2 12/05..2025-01-10 200h | T1 2025-02-25..03-03 40h  (Stop->Resume gap 01-13..02-24 is NOT a block: it is the hole between the last T2 and the T1)
  5540: T2 7/22..9/17 328h | T2 9/18..10/11 NONE | T2 10/14..2025-01-10 488h | T1 2025-02-11..03-03 112h   (hole 01-13..02-10)
  5543: T2 7/22..2025-01-10 960h | T2 01-13 NONE (one day) | T2 01-14..02-07 144h | T1 02-10..03-03 120h
MPXJ ITSELF (javap: Task.getWorkSplits() -> List<LocalDateTimeRange>; also ResourceAssignment.getWorkSplits(), Task.getCompleteThrough()):
  6997 [11/01 08:00-11/01 17:00] [2025-01-06 08:00 - 03-14 17:00]
  5541 [7/22 - 11/01] [12/05 - 2025-01-10] [2025-02-25 - 03-03]
  5540 [7/22 - 9/17] [10/14 - 2025-01-10] [2025-02-11 - 03-03]
  5543 [7/22 - 2025-01-10] [2025-01-14 - 03-03]
  every other flagged leaf: ONE range = Start..Finish. Summaries: 0 ranges. Whole file: 34 tasks with more than one work split.
  => MPXJ's segments equal my pixel reading of the screenshot TO THE DAY on all four split bars (9 segments).
  MPXJ's getCompleteThrough() is NOT what MS Project draws (6997: 2024-12-09 ; 5541: 2024-12-10 ; 5540: 2024-12-16) — it ignores the splits. Do not use it.
MS Project's dark progress line ends at the file's Stop date on all eight tasks (see step 4).

## 3 THE HEAD'S LODESTAR (in progress) — py/drive_head.py ; archive lodestar/LODESTAR.pyz sha256 ae3c69fb… ("is current" per build_lodestar.py --check, 1,848,003 bytes)
Run 1 (no data date chosen), port 8931, system python 3.13: upload 303 in 6.9 s; lane option ('ext:188743740', 'Swimlane (Text4)'), flag option ('ext:188743974', 'Flag13');
mapping 303. State: 18 items, 1 swimlane TEST, 0 milestones; the THREE SUMMARIES ARE IN (6528, 5570, 6446) drawn as plain bars, done_part None.
takeaway "1 swimlanes, 0 milestones and 18 activities on one slide — 2024 to 2025." ; subtitle "Prepared 2026-12-10 · 18 items · 1 swimlane · 0 milestones · 18 activities" ;
dataDate 2026-12-10, dataDateChosen false ("the computer's date") -> the head does NOT take the file's StatusDate 2025-02-07 by itself.
The console banner of the head's archive says "LODESTAR 2.4.0 — One-Pager Studio" (version string not bumped: cannot tell the operator's build from the head by that word).
done_part from /api/state: 5542 0.892857 | 5541 0.767857 | 5540 0.767857 | 5543 0.892857 | 6530 1.0 (done true) | 6997 0.736842 | 6998 0.771429 | 6531 0.446809 | all else None.
Legend has a "Shaded: work done through the Stop date" entry. x scale: t0 2024-07-01 x=112 .. t1 2025-08-01 x=944 (2.10101 pt/day); a bar runs x(start date) .. x(finish date) (start of the finish day).
Outputs: out/head-state.json, head-onepager.pptx (14,401 B), head-onepager.pdf (7,378 B), head-onepager-list.xlsx, head-page-mapped.html.
Run 2 (data date 2025-02-07 set by the /onepager/today form, port 8932) -> out/dd/ (head-state.json, head-onepager.pptx 14,641 B, head-onepager.pdf 7,489 B, xlsx, pages).
Subtitle "Prepared 2026-12-10 · data date 2025-02-07 · 18 items · 1 swimlane · 0 milestones · 18 activities" (= the operator's deck's words).
Renders: out/lodestar-2.5-slide.png (the head's PPTX -> LibreOffice -> pdftoppm 144 dpi, 1921x1080), out/lodestar-2.5-slide-pdf.png (the head's own PDF export, pdftoppm 144 dpi),
out/lodestar-2.5-studio.png + -studio-slide.png (Chromium through chrome_kwargs(), 2x, console theme), -studio-slide-small.png.
WHAT I SEE (PPTX and PDF agree; the studio agrees with the tones inverted for the dark theme):
 5542, 5543: dark from 7/22/24 to the red data-date line (2/7/25), lighter from there to 3/3/25. 5541, 5540: dark from 7/22/24 to ~1/10/25 (a thin white tick), lighter to 3/3/25.
 6530: whole bar dark + the Complete check. 6997: dark 11/1/24 -> red line, lighter to 3/14/25. 6998: dark 11/18/24 -> red line. 6531: dark 12/27/24 -> red line, lighter to 3/31/25.
 The three summaries (6528, 5570, 6446) are plain bars with no shading. EVERY bar is one solid rectangle: NO gap is drawn anywhere.
 Legend entry "Shaded: work done through the Stop date". Pixel check (py/slide_px.py): dark runs end 574.7-575.0 pt (PPTX/PDF) vs layout progress_x 576.32 (1 pt white Done mark + the red line) ; 516.0-516.2 vs 517.49.
(3) DONE.

## 4 Q14 (done) — py/q14.py (hand arithmetic from out/flagged.json; the deck's own 'Done part' shapes from out/deck-shapes.json)
UID   | head shading ends | file Stop        | MS Project dark line ends (+-1 d) | verdict
6530  | 2024-11-01 (whole bar, 100 %) | 2024-11-01 17:00 | 2024-11-01 | SAME
6997  | 2025-02-07 (k 98 of 133 = 0.736842)  | 2025-02-07 17:00 | 2025-02-07 (at the red line) | SAME
6531  | 2025-02-07 (k 42 of 94 = 0.446809)   | 2025-02-07 17:00 | 2025-02-07 | SAME
5542  | 2025-02-07 (k 200 of 224 = 0.892857) | 2025-02-07 17:00 | 2025-02-07 | SAME
5541  | 2025-01-10 (k 172 of 224 = 0.767857) | 2025-01-10 17:00 | 2025-01-10 | SAME
5540  | 2025-01-10 (k 172 of 224 = 0.767857) | 2025-01-10 17:00 | 2025-01-10 | SAME
5543  | 2025-02-07 (k 200 of 224 = 0.892857) | 2025-02-07 17:00 | 2025-02-07 | SAME
6998  | 2025-02-07 (k 81 of 105 = 0.771429)  | 2025-02-07 17:00 | 2025-02-07 | SAME
Every hand value == the state's done_part == the deck's 'Done part' width / 'Activity' width (6 places) == the record's 12th cell.
Convention note: LODESTAR puts a date at the START of its day (a bar ends at x(finish date)); MS Project ends the line at Stop 17:00 — a constant <= 17 h, inside my +-1 day.
THE END POINT is the same; what is BETWEEN start and end is not (step 6): MS Project's line is BROKEN at each split gap, the head's shading is continuous.

## 5 THE OPERATOR'S DECK vs THE HEAD'S (done) — py/pptx_diff.py -> out/deck-shapes.json
Same 18 items, same names, same dates, same geometry: every 'Activity' / 'Label' / 'Start date' / 'Finish date' shape equal (0.01 pt). 139 shapes vs 157.
Only in the head: 8 'Done part: <name>' + 7 'Done mark: <name>' (not 6530: complete), the legend entry 'Shaded: work done through the Stop date' (2 shapes + 1 text), and the record's
12th cell on the 8 progress rows ("0.736842" …). Legend 'data date' / 'TEST' entries moved right by 143.18 pt to make room. Source line: "Large Test File.mpp" (theirs) vs "Large_Test_File.mpp" (my upload's name) — not a build difference.
docProps: Application LODESTAR, title One-Pager, creator LODESTAR — NO version in either deck (app.xml and core.xml byte-identical between the two).
Record customXml/item1.xml: wrapper format="1", inner "format":4 in BOTH ; derived "schedule", lane ext:188743740, include ext:188743974, today 2025-02-07, marking cui, 18 rows; theirs has 11-cell value rows (percent only: 51, 58, 100, 45, 90, 95, 88, 90, 33, 79).
WHICH BUILD: not "2.4" as released. origin/main's archive (LODESTAR 2.4.0, bb33bd2, 2026-12-03) has no mpp_bridge and no lodestar_schedule (54 members): it cannot read a .mpp or write derived:"schedule".
Executable check: archives pulled read-only with `git show <c>:lodestar/LODESTAR.pyz` into out/builds/, same file, upload name "Large Test File.mpp", data date 2025-02-07:
  ab48e3e (2026-12-05, stage C group 5 = the last archive before G1): ALL 19 members byte-equal to the operator's deck (the zip container differs only in its compressed bytes; same size 13,487).
  e3c2e81 (2026-12-06, G1): differs — slide1.xml carries the Shaded legend entry and the record the 12th cell.
  => the operator's deck is what a LODESTAR 2.5 DEVELOPMENT archive of 2026-12-05 (stage C) makes. Every one of these archives, the head's included, prints "LODESTAR 2.4.0" on its console.

## 3b the head's item table (run 2, /api/state?page=timeline) — sorted by start, as the slide rows
5542 7/22/24-3/3/25 90 % part 0.892857 | 5541 same dates 95 % 0.767857 | 5540 88 % 0.767857 | 5543 90 % 0.892857 | 6530 10/8/24-11/1/24 100 % 1.0 (Complete check)
6528 SUMMARY 10/8/24-3/31/25 no part | 6997 11/1/24-3/14/25 51 % 0.736842 | 6998 11/18/24-3/3/25 79 % 0.771429 | 5570 SUMMARY 11/18/24-7/30/25 no part
6531 12/27/24-3/31/25 45 % 0.446809 | 6446 SUMMARY 3/3/25-4/15/25 | 6533 6532 6534 6535 3/3/25-4/15/25 | 5571 3/17/25-4/14/25 | 5738 4/15/25-4/21/25 | 5739 4/22/25
Headline (studio takeaway): "1 swimlanes, 0 milestones and 18 activities on one slide — 2024 to 2025." (sic: "1 swimlanes", web/onepager.py:777) ; data date line at x 576.32 = 2025-02-07.
The summary 5570 (finish 7/30/2025) is what stretches the slide's axis to Jul 2025: the latest non-summary finish is 4/22/2025.

## 6 WORK STOPPAGE (done; nothing built)
The head draws NOTHING at a split. Deck: one 'Activity: <name>' roundRect per item (18 for 18), one 'Done part' freeform from the bar's left end to progress_x. No layout item carries segments
(item keys: x0, x1, progress_x, done_part …). 6997: Activity x 370.42..649.86 = 2024-11-01 .. 2025-03-14 SOLID; Done part x 370.42..576.32 = 2024-11-01 .. 2025-02-07 SOLID.
MS Project on the same row: one day (11/1), a DOTTED gap Mon 11/4/2024 .. Fri 1/3/2025, then the bar from Mon 1/6/2025; its dark line is drawn on the two worked pieces only.
Gaps the file records for the flagged tasks (assignment timephased, = MPXJ getWorkSplits, = the screenshot):
 6997 11/4/24..1/3/25 (61 calendar days, before Stop -> SHADED by the head) ; 5541 11/4..12/4/24 (31 d, shaded) and 1/13..2/24/25 (after Stop: drawn as light "remaining" bar) ;
 5540 9/18..10/11/24 (24 d, shaded) and 1/13..2/10/25 (light bar) ; 5543 1/13/25 (1 d, shaded).
LAW 2 question: on UID 6997 the head shades 2024-11-01 -> 2025-02-07 under the legend "Shaded: work done through the Stop date", yet the file records no work from 2024-11-04 through
2025-01-03 (25 working days done, ActualDuration PT200H) — does the shading claim work on days the file says had none?
WHAT REACHES LODESTAR TODAY: the converter already writes the split (MpxjToMspdi sets setWriteTimephasedData(true), ADR-0491) and the bridge hands the XML over whole. The reader
(reports/schedule_read.py) keeps per task: Start, Finish, percent, and Stop / Resume as text values; it walks <TimephasedData> ONLY to refuse a value it cannot read
(_refuse_unread_assignments: "none of it feeds a number here") and SKIPS every assignment with ResourceUID < 0 — as the product importer does (importers/mspdi.py:1277).
All four flagged split tasks hold their split in the UNASSIGNED assignment (ResourceUID -65535): 27 of the file's 29 assignments with a zero-work block are unassigned ones
(1,918 of 2,115 assignments are unassigned). So even the product's own model (Assignment.work_pieces) never sees these splits.
From what the reader keeps today only the LAST gap can be known (Stop -> Resume: 5541 1/10 -> 2/25, 5540 1/10 -> 2/11), and without a calendar it cannot be told from a weekend
(Stop Fri 2/7 17:00 -> Resume Mon 2/10 08:00 on the five unsplit tasks). 6997's gap is in no task field at all.
MODULES a split would pass through (named from the code read):
 1 tools/mpxj/MpxjToMspdi.java — nothing (data already written) ; lodestar/mpp_bridge.py — nothing.
 2 reports/schedule_read.py — a new reading rule (worked segments per task from Type 2 + Type 1 blocks, INCLUDING the unassigned assignment: a departure from the product's skip -> a ruling),
   a new SchedTask field, refusals for blocks it cannot order / that overlap / several assignments on one task (39 tasks here have more than one).
 3 web/lodestar_schedule.py — document(): segments onto the item; _done_part (does the share stay "to Stop", or become the worked pieces up to Stop?).
 4 reports/onepager.py — OnePagerItem, the laid-out item (+ ADDED_2_5_ITEMS census / digests), bar and label fit (6997's name sits INSIDE the bar exactly over the gap), date-window cuts,
   shade_shows / progress_x, the legend (a "no work" entry) ; reports/onepager_compare.py — the same for the Compare rows (current bar and ghost).
 5 painters: web/static/lodestar_slide.js (studio; POLARIS²'s pages share the layout: web/static/onepager.js, onepager_compare.js), reports/pptx.py (_done part, the Activity shape -> pieces + dotted connectors),
   reports/pdf.py (its twin).
 6 the record: reports/session_payload.py (a new cell or part; format 4 -> 5?), and every restore door (record, reports/pptx_read.py rebuild-from-shapes), the Excel list export.
 7 tests: 16 files touch the done part today (tests/reports/test_onepager_progress_{layout,oracle,exports}.py, deck_oracle.py, page_space_oracle.py, test_session_payload_done_part.py,
   tests/lodestar/test_lodestar_progress_browser.py, test_lodestar_page_space_browser.py, round_site_ledger …) + new hand-built split fixtures + the py3.10 job + the archive rebuild.
SIZE: LARGE — about the size of the finished-part feature itself (which took groups G1-G3: D2a, D2b, D2c, D2p, D2t): a reader rule that needs a LAW 2 ruling, the item model, two layouts,
three painters, the record and its doors, the label / page-space proofs and their oracles. A "small" variant does not exist that is also true: Stop -> Resume alone misses 6997.
ALL SIX STEPS DONE. Nothing tracked was edited (git status clean, HEAD c664873d…).
- out/operator-deck-slide.png: the operator's own deck rendered the same way (LibreOffice -> pdftoppm 144 dpi) for a before / after pair.
