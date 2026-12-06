# D3-map-msp — WHERE MS PROJECT ENDS THE FINISHED PART OF A BAR (ruling 24) — map, 2026-12-05 (written 23:5xZ)

Tree: main tree at `e9b7dca7`, archived to `$B/scratch/D3-map-msp/tree` (`git archive e9b7dca7 src tests tools pyproject.toml lodestar`);
import proven: `PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` →
`/tmp/claude-0/s/422178489013/scratchpad/build/scratch/D3-map-msp/tree/src/schedule_forensics/__init__.py`.
Probes (all in `$B/scratch/D3-map-msp/probes/`, run from `.../tree` with `PYTHONPATH=$PWD/src python -u ../probes/<p>.py ../xml/ltfN.xml`):
`stop_census.py`, `actual_gaps.py`, `stop_mismatch.py`, `five.py`; Java probe `$B/scratch/D3-map-msp/jprobe/BarStyles.java` (output `barstyles.txt`).
Aggregate counts only below; Unique IDs only in §5/§6.

## 1. THE RULE — Microsoft's own words (Microsoft Learn MCP; support.microsoft.com is NOT reachable from this session:
`WebFetch https://support.microsoft.com/...` → `getaddrinfo ENOTFOUND support.microsoft.com` — no support-page sentence is quoted here)

| field | sentence (verbatim) | page title — address |
|---|---|---|
| Stop | "For a Task, Stop is the date that represents the end of the actual portion of a task." | Stop Element — https://learn.microsoft.com/office-project/xml-data-interchange/stop-element?view=project-client-2016 |
| Resume | "For a Task, Resume is the date the remaining portion of a task is scheduled to resume." | Resume Element — https://learn.microsoft.com/office-project/xml-data-interchange/resume-element?view=project-client-2016 |
| Resume (VBA) | "Gets or sets the date that the remaining portion of the task is scheduled to resume after you enter any progress." / "If no progress is entered on the task, the **Resume** property is "NA"." | Task.Resume property (Project) — https://learn.microsoft.com/office/vba/api/project.task.resume |
| Complete Through | "Read-only. It is calculated as the sum of **TASK_ACT_START** and **TASK_ACT_DUR**." (WebSvcStatusing); "**TASK_COMPLETE_THROUGH** is calculated from the TASK_ACT_DUR after the TASK_ACT_START." (WebSvcProject) | ProjectDataSet.TaskRow.TASK_COMPLETE_THROUGH Property — https://learn.microsoft.com/dotnet/api/websvcstatusing.projectdataset.taskrow.task_complete_through?view=office-project-server and https://learn.microsoft.com/dotnet/api/websvcproject.projectdataset.taskrow.task_complete_through?view=office-project-server |
| completeThrough / stop (Project for the web) | "The date and time for end of actual duration." / "The date that represents the end of the actual portion of a task." | Export Project Content Definition — https://learn.microsoft.com/project-for-the-web/export-project-content-definition |
| % Complete | "The percentage of the task duration completed." ; Task table: "The current status of a task, expressed as the percentage of the task's duration that has been completed." | PercentComplete Element — https://learn.microsoft.com/office-project/xml-data-interchange/percentcomplete-element?view=project-client-2016 |
| % Complete formula | "**TASK_PCT_COMP** = (TASK_ACT_DUR / TASK_DUR) \* 100" ; "If the % Complete field is set to a value greater than zero, the Actual Start field is set to the scheduled start date if you have not yet entered an actual start date. If the % Complete field is set to 100, the Actual Finish field is set to the scheduled finish date." | ProjectDataSet.TaskRow.TASK_PCT_COMP Property — https://learn.microsoft.com/dotnet/api/websvcproject.projectdataset.taskrow.task_pct_comp?view=office-project-server |
| Actual Duration | "The span of actual working time for a task so far, based on the scheduled duration and current remaining work or percent complete." | ActualDuration Element — https://learn.microsoft.com/office-project/xml-data-interchange/actualduration-element?view=project-client-2016 |
| Physical % Complete | "The physical percent of the total work on a task that has been completed." / "PhysicalPercentComplete can be used as an alternative for calculating BCWP" | PhysicalPercentComplete Element — https://learn.microsoft.com/office-project/xml-data-interchange/physicalpercentcomplete-element?view=project-client-2016 |
| elapsed | "Elapsed time counts all time, including non-working time specified in the project, resource, or task calendar." | DurationFormat Element — https://learn.microsoft.com/office-project/xml-data-interchange/durationformat-element?view=project-client-2016 |
| Bar Styles From/To | *From*: "The name of a date field specifying the start of the Gantt bar." *To*: "The name of a date field specifying the end of the Gantt bar." | Application.GanttBarStyleEdit method (Project) — https://learn.microsoft.com/office/vba/api/project.application.ganttbarstyleedit |

**The Bar Styles dialog's "Progress" row is NOT on any Microsoft page I could reach.** It IS in the operator's own files: MPXJ reads the
`.mpp`'s saved Gantt views (`org.mpxj.mpp.GanttChartView.getBarStyles()` → `GanttBarStyle.getFromField/getToField/getShowForTasks`).
`java -cp ".:tools/mpxj/lib/*" BarStyles "<mpp>"` on both files → 30 Gantt views (15 + 15); in EVERY one of the 30:
`STYLE 'Progress' from=Actual Start to=Complete Through row=1 showFor=[Normal, Not Manually Scheduled]` (30×),
`STYLE 'Manual Progress' from=Actual Start to=Complete Through row=1 showFor=[Normal, Manually Scheduled]` (30×),
`STYLE '*Rolled Up Progress' from=Start to=Complete Through ... showFor=[Normal, Rolled Up, Not Summary]` (30×);
`STYLE 'Summary' from=Start to=Finish ... showFor=[Summary, Active, Not Manually Scheduled]` (30×) and NO style whose To is Complete
Through shows for Summary (`grep STYLE barstyles.txt | grep -E "Complete Through|Actual|Stop|Resume" | sort | uniq -c` → only the three
rows above). Every view: `roundBarsToWholeDays=true showBarSplits=true` (`grep -c roundBarsToWholeDays=false` → `0`).
So, in these files, MS Project draws the finished part FROM Actual Start TO **Complete Through**, on normal (non-summary) tasks only.

NOT FOUND in Microsoft's pages (say so to the operator): the Bar Styles "Progress" row's default; what "Normal" in Show For
excludes (milestones? — UNVERIFIED); whether Complete Through follows a split in the DONE part (the Project Server sentence says
"ActStart + ActDur", silent on splits); what is drawn at 0 % / 100 % / on a milestone / an elapsed task / a summary; the calendar
Complete Through is walked in (task calendar? — UNVERIFIED); whether "Complete Through" can be inserted as a column. `Complete Through`
is NOT an MSPDI element (no "CompleteThrough" child in the Task Element table; `grep -c "<CompleteThrough>" xml/ltf1.xml` → `0`).

## 2. THE CONVERTER (tools/mpxj, read)
- jars: `tools/mpxj/lib/mpxj-16.2.0.jar` + 23 dependency jars; no MPXJ documentation is vendored (only `MpxjToMspdi.java`, `setup.sh`,
  `setup.ps1`, `classes/MpxjToMspdi.class`).
- `MpxjToMspdi.convert`: `new MSPDIWriter()`, `writer.setWriteTimephasedData(true)` (ADR-0491), `writer.write(project, output)`, plus a
  `<output>.views.json` sidecar (filters/groups only — NOT bar styles). So per task it writes whatever MSPDIWriter writes: Stop, Resume,
  ActualStart, ActualDuration present on every in-progress task (§3); CompleteThrough never (no such element).
- MPXJ's OWN Complete Through (`javap -p -c org.mpxj.Task`, method `calculateCompleteThrough`): `int pct = NumberHelper.getInt(getPercentageComplete())`;
  `pct == 0` → null; `pct == 100` → `getActualFinish()`; else `getEffectiveCalendar().getDate(getActualStart(), Duration(getDuration() * pct / 100))`,
  then `getNextWorkStart` when `ProjectConfig.getCompleteThroughIsNextWorkStart()`. That is MPXJ's approximation (integer percent, total
  duration, contiguous walk) — not Microsoft's, and not written to the XML.
- UNVERIFIED: whether MPXJ's MPP reader copies `Stop` from the file's stored field or computes it (I did not read MPXJ's MPP reader).

## 3. THE FILES (converted: `java -cp tools/mpxj/classes:tools/mpxj/lib/* MpxjToMspdi "<mpp>" xml/ltfN.xml`; 3.4 s, 4.2 s)
Read with the tree's importer `importers.mspdi.parse_mspdi`; working-time walk with the tree's `engine.cpm._advance_wall(actual_start,
ActualDuration minutes, cal, project_start tod)` (cal = `Schedule.calendars[task.calendar_uid]` else `Schedule.calendar`); working-minute
size of a difference with `engine.cpm.working_minutes_between`. (`_advance_wall` is private; no public forward walker exists in cpm.py.)

| | Large Test File (`ltf1`) | Large Test File2 (`ltf2`) |
|---|---|---|
| tasks / status date | 2126 / 2025-02-07 17:00 | 2125 / 2025-03-10 17:00 |
| 0<%<100, not summary: n | 108 | 92 |
| … carrying Stop / Resume / ActualStart / ActualDuration | 108 / 108 / 108 / 108 | 92 / 92 / 92 / 92 |
| … ActualDuration/Duration×100 within 0.5 of % Complete | 106 (2 not) | 92 |
| … **Stop == walk(ActualStart + ActualDuration)** exactly | **86** | **70** |
| … Stop LATER than the walk (wall): 1–5 d / >5 d | 1 / 19 | 1 / 19 |
| … Stop EARLIER than the walk: >5 d | 2 | 2 |
| … mismatches with a zero-work actual block (Type 2) inside the done part | 17 of 22 | 17 of 22 |
| … matches whose last worked actual block ends at Stop | 86 of 86 | 70 of 70 |
| … Start == ActualStart | 108 | (not run) |
| … Start ≤ Stop ≤ Finish | 108 | (not run) |
| … Stop–Resume gap in working time: 0 / >1 day | 100 / 8 | 0 / 92 |
| … manual / elapsed / milestone | 0 / 0 / 0 | 0 / 0 / 0 |
| … percent×calendar-length point (D2's rule) vs Stop: within 1 h / beyond 1 d | 5 / 93 | 0 / 92 (89 later >5 d) |
| 0<%<100 SUMMARIES: n; Stop==walk; Stop earlier >5 d | 162; 4; 149 | 164; 3; 158 |
| 100 % tasks: n; Stop==ActualFinish; ActualFinish==Finish | 699; 699; 699 | 724; 724; 724 |
| 100 % summaries: n; Stop==ActualFinish | 117; 26 | 116; 26 |
| 0 % tasks carrying ActualStart/Stop/Resume | 3 of 1040 | 3 of 1029 |
| partial milestones | 0 | 0 |

Commands → lines: `stop_census.py ../xml/ltf1.xml` → `Stop - walk(ActualStart, ActualDuration) [wall minutes] {'0': 86, 'earlier >5 d': 2, 'later 1-5 d': 1, 'later >5 d': 19}`;
`… ltf2.xml` → `{'0': 70, 'earlier >5 d': 2, 'later 1-5 d': 1, 'later >5 d': 19}`; `actual_gaps.py ../xml/ltf1.xml` → `mismatch zero block inside done part 17`,
`match last worked actual block ends at Stop 86`. Of the 5 mismatches with no inner zero block (ltf1): UIDs 6565, 4136 have a TRAILING zero block
(worked part ends before Stop); 7376, 7378 one block that ends 2025-02-10 17:00, one working day AFTER Stop (= status date); 5669 unexplained (UNVERIFIED).
ltf2: 83 of 92 have Stop 2025-02-07 17:00 and all 92 Resume ≥ the status date (80 at 2025-03-11 08:00): the remaining work was moved past the
status date, so MS Project draws a SPLIT on each of them (showBarSplits=true); the slide draws one solid bar.

## 4. THE TREE (read at e9b7dca7)
- `reports/schedule_read.py::_CATALOGUE` lists `_Standard("Resume", "Resume", "date")`, `_Standard("Stop", "Stop", "date")`,
  `ActualStart`, `ActualDuration`; `_read_task` appends EVERY catalogued field the task carries to `SchedTask.values` — on every task,
  not only when chosen as an extra. Run: `read_mspdi(ltf1 bytes)` → task 6997's std keys include `'std:Actual Start'`, `'std:Actual Duration'`,
  `'std:Resume'`, `'std:Stop'`; `value(t, 'std:Stop')` → `2025-02-07T17:00:00`, `display(...)` → `2/7/25`; partial 108, `has std:Stop 108`.
  Keys are MS Project's names: `std:Stop`, `std:Resume`, `std:Actual Start`, `std:Actual Duration` (NOT `std:ActualDuration`, which reads "").
  `SchedTask` typed fields: uid, id, name, start, finish (datetimes), percent, milestone, summary, active, manual, calendar_uid, … — no stop.
- `reports/onepager.py::OnePagerItem`: lane, name, start: dt.date, finish: dt.date, row, complete, key, uid, percent, shape, extras, slack_days —
  NO date of progress. Built for a schedule in `web/lodestar_schedule.py::document` (`percent=task.percent`, dates by `_stored_dates` →
  `start.date(), finish.date()`); the doc also holds `schedule=schedule` (in memory, not in the record).
- record format 4 (`reports/session_payload.py`): list rows `(lane, uid, name, start iso, finish iso, "")` (LIST_WIDTH 6) and a values row of
  `VALUES_WIDTH = 11`: `Row, Unique ID, Percent complete, Shape, Driving slack (working days), Value 1-6` (`_values_row`). No progress date.
  A restore rebuilds items by position (`replace(it, percent=…, shape=…, extras=…, slack_days=…)`) WITHOUT the schedule (G10) — so a
  progress date not in the record is LOST on restore.
- Layout x of a date: `x_of(d) = x0 + (d - t0).days / total * (x1 - x0)` (onepager.py, day granularity); bars `xs, xe = x_of(start), x_of(finish)`,
  `xe = max(xe, xs + 3)`; `when_drawn` puts a file-marked milestone at its finish; `item_done` = `percent >= 100`.
- LODESTAR's pyz carries `reports/schedule_slack.py` (its own `_Ruler`), NOT `engine/cpm.py` (`tools/lodestar/build_lodestar.py` line listing
  `schedule_forensics/reports/schedule_slack.py`; grep for `cpm` → none). A rule that walks a calendar would need code LODESTAR does not carry; the Stop rule needs none.
- SMALLEST CHANGE (proposal, not built): `OnePagerItem.done_through: dt.date | None = None` (last, default = Excel list unchanged); set in
  `lodestar_schedule.document` from `value(task, "std:Stop")` by §5's rule; carried into `CompareRow` from the CURRENT item (where D2 planned
  `current_percent`); the layout's one `progress_x` takes `x_of(done_through)` (clamped to the drawn bar) instead of percent; the record's
  values row gains ONE cell ("Done through", ISO date) — VALUES_WIDTH 11 → 12 (moves the format-4 pins; the 2.5.0 record is unreleased).
- LAW 1: the date is a drawn task's stored date, like its start/finish (which already leave in every export and the record); R-L1's
  page-only list (left-out names, an undrawn target's name, field labels) does not contain it. It TRAVELS — the shading in the pptx/pdf
  reveals it anyway. Lead to confirm (R-L1 is the lead's ruling).

## 5. PROPOSED RULE (exact words) — the lead's to adopt
"The finished part of a schedule task's bar runs from the bar's start to the date in the task's **Stop** field (MS Project's 'end of the
actual portion of a task'), placed exactly as the bar's finish date is placed, and never past the bar's ends." Edge cases:
- 0 % → none (even when the file carries a Stop: 3 tasks per file). 100 % → the whole bar (Stop == Actual Finish == Finish on 699/699 and 724/724).
- no Stop in the file (or unreadable) with 0 < % < 100 → NO finished part, never a percent×length guess (Law 2); the notes say how many.
  (Both real files: 0 such tasks.)
- Stop before the bar's start → none; Stop after the bar's finish → the whole bar (ltf1: Start ≤ Stop ≤ Finish on 108/108; ltf2 not run).
- a window that cuts the bar: the part from the visible left edge to Stop; none when Stop lies before the window.
- milestone → none (no partial milestones in either file). SUMMARY → none: in all 30 saved views MS Project draws no progress on a summary, and
  a summary's Stop is not its rolled-up actual (Stop earlier >5 d than the walk on 149/162 and 158/164). Lead's/operator's call.
- manually scheduled → same rule ('Manual Progress' row has the same From/To). Elapsed → same rule (Stop is a date). Both: 0 in-progress cases.
- an Excel list → none (no percent, no Stop) — unchanged from 2.4.0.
- the time of day: Stop 17:00 = end of that day = the finish convention; a mid-day Stop (e.g. 14:45) rounds to its date (MS Project's views all
  say roundBarsToWholeDays=true).
Five tasks of `Large Test File` (`five.py ../xml/ltf1.xml 6997,5376,7376,7260` and `605,631`), Stop | ActualStart+ActualDuration walked | percent × calendar length:
- UID 6997 (2024-11-01 → 2025-03-14, 51 %): **2025-02-07 17:00** | 2024-12-09 17:00 | 2025-01-08 08:30
- UID 5376 (2023-08-07 → 2025-07-01, 74 %): **2025-02-07 17:00** | 2024-04-23 17:00 | 2025-01-02 04:06
- UID 7376 (2019-04-15 → 2026-09-08, 79 %): **2025-02-07 17:00** | 2025-02-10 17:00 | 2025-02-17 23:59
- UID 605 (2021-11-08 → 2025-02-28, 98 %): **2025-02-07 17:00** | 2025-02-07 17:00 | 2025-02-04 12:58
- UID 631 (2025-02-04 → 2025-02-11, 67 %): **2025-02-07 17:00** (Fri) | 2025-02-07 17:00 | 2025-02-09 06:35 (Sun)
OPEN (Law 2): Microsoft says Complete Through = Actual Start + Actual Duration; the file's Stop disagrees with that walk on 22 of 108 / 22 of 92,
17 of them tasks whose actual work is SPLIT. Which of the two MS Project's bar ends at on a split task is not in Microsoft's pages — §6 settles it.
If the eye says "the walk", the rule becomes "Actual Start + Actual Duration in the task's calendar" (needs a forward walker in LODESTAR: `schedule_slack._Ruler` has none today — UNVERIFIED).

## 6. THE OPERATOR'S TWO-MINUTE CHECK
Open `Large Test File.mpp` in MS Project, Gantt Chart view; find Unique ID **6997** (Find: field "Unique ID", equals, 6997); zoom the timescale to
months. Its bar runs 1 Nov 2024 → 14 Mar 2025, 51 % complete. Read where the thin dark PROGRESS line inside the bar ends:
about **7 Feb 2025** (Stop — the proposed rule), about **9 Dec 2024** (Actual Start + Actual Duration), or about **8 Jan 2025** (percent × length).
Optional: add the columns Stop and Actual Duration to the table — Stop should read 2/7/25.

## Not verified
Any render; the Bar Styles default in a fresh MS Project; "Normal" in Show For; Complete Through on split tasks (§6); MPXJ's MPP reader's Stop
(stored or computed); UID 5669's mismatch; ltf2's Start==ActualStart and Start≤Stop≤Finish (not run); calendars other than the task's own
(resource calendars) for the walk; whether 2.2.x/2.4.0 restore a 12-cell values row (G44 says the reader refuses a LONGER row — so a 2.5.0
record would not open in 2.4.0's reader: UNVERIFIED by run).
