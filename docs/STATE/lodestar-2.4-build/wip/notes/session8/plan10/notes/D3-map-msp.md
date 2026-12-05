# D3-map-msp notes

Started 2026-12-05T23:47:21Z. PART msp. Nothing done yet.

## (1) MS docs found so far (Microsoft Learn MCP search, 23:50Z)
- Stop Element (MSPDI): "For a Task, Stop is the date that represents the end of the actual portion of a task." https://learn.microsoft.com/office-project/xml-data-interchange/stop-element?view=project-client-2016
- Task Element child table: Resume "Date the remaining portion of a task is scheduled to resume."
- Project for the web export def: completeThrough "The date and time for end of actual duration."; stop "The date that represents the end of the actual portion of a task." https://learn.microsoft.com/project-for-the-web/export-project-content-definition
- ActualDuration Element: "The span of actual working time for a task so far, based on the scheduled duration and current remaining work or percent complete..."
- PercentComplete Element: "The percentage of the task duration completed." (Task element table: "...percentage of the task's duration that has been completed.")
- TASK_PCT_COMP (Project Server): "TASK_PCT_COMP = (TASK_ACT_DUR / TASK_DUR) * 100" + Actual Start/Finish set rules.
- PhysicalPercentComplete: "The physical percent of the total work on a task that has been completed."
- GanttBarStyleEdit: From/To = "The name of a date field specifying the start/end of the Gantt bar."
- DurationFormat: elapsed counts all time.
NEXT: support.microsoft.com pages (Complete Through field, Stop field, Bar Styles progress row), then MPXJ.

## done ~23:50Z
- support.microsoft.com: WebFetch → "getaddrinfo ENOTFOUND support.microsoft.com" (host not allowed). Only Learn pages used.
- Learn: TASK_COMPLETE_THROUGH (WebSvcStatusing) "Read-only. It is calculated as the sum of TASK_ACT_START and TASK_ACT_DUR." (WebSvcProject) "calculated from the TASK_ACT_DUR after the TASK_ACT_START."
- Task.Resume (VBA) "...scheduled to resume after you enter any progress... If no progress is entered on the task, the Resume property is "NA"."
- Bar Styles Progress row: NOT on Learn. BUT the files' own views (MPXJ GanttChartView.getBarStyles, probe scratch/D3-map-msp/jprobe/BarStyles.java → barstyles.txt): 30 Gantt views (15/file), every one: STYLE 'Progress' from=Actual Start to=Complete Through showFor=[Normal, Not Manually Scheduled]; 'Manual Progress' same from/to showFor=[Normal, Manually Scheduled]; '*Rolled Up Progress' from=Start to=Complete Through. No progress style for Summary in any view. roundBarsToWholeDays=true in all 30, showBarSplits=true in all 30.
- MPXJ 16.2.0 Task.calculateCompleteThrough (javap): pct int 0 → null; 100 → ActualFinish; else effectiveCalendar.getDate(ActualStart, Duration*int(pct)/100) (+ getNextWorkStart if ProjectConfig.completeThroughIsNextWorkStart). Not used by MSPDIWriter (UNVERIFIED: check xml has no CompleteThrough).
NEXT: archive tree e9b7dca7 to scratch/tree, convert 2 files, count.

## (3) census DONE 23:50-23:55Z (scratch/D3-map-msp/probes/stop_census.py, actual_gaps.py, five.py; run from scratch/D3-map-msp/tree with PYTHONPATH=$PWD/src)
- conversion: java -cp tools/mpxj/classes:tools/mpxj/lib/* MpxjToMspdi <mpp> xml/ltfN.xml (3.4 s / 4.2 s); grep -c "<CompleteThrough>" ltf1.xml → 0
- ltf1 partial non-summary n=108: Stop/Resume/ActualStart/ActualDuration 108 each; Stop==walk(_advance_wall) 86; diffs: later>5d 19, later1-5d 1, earlier>5d 2 (wall) ; 17/22 mismatches have zero-work Type-2 block inside done part; 86/86 matches: last worked actual block ends at Stop
- ltf2 n=92: walk==Stop 70; later>5d 19, later 1-5 d 1, earlier>5d 2; 17/22 zero-block
- summaries: Stop mostly EARLIER >5 d than walk (ltf1 149/162, ltf2 158/164)
- 100 %: tasks Stop==ActualFinish 699/699 (ltf1) 724/724 (ltf2); summaries Stop==ActualFinish 26/117, 26/116
- 0 %: 3 tasks carry ActualStart/Stop/Resume (each file)
- five examples printed (UIDs 6997 5376 7376 7260 605 631)
NEXT: part (4) tree reading: schedule_read.py, OnePagerItem, record.

## (4) DONE 23:53Z (date -u)
- schedule_read: SchedTask.values keeps every catalogued std field the task carries: task 6997 keys include std:Stop, std:Resume, std:Actual Start, std:Actual Duration; raw std:Stop '2025-02-07T17:00:00', display '2/7/25'; partial 108, has std:Stop 108.
- OnePagerItem fields: start/finish are dt.date; percent; shape; extras; slack_days. No Stop. lodestar_schedule.document builds items (percent=task.percent). record values row VALUES_WIDTH=11 (Row, UID, Percent complete, Shape, Driving slack, Value1-6).
- ltf2: all 92 partial resume-stop gap >1 working day; Stop==2025-02-07 17:00 for 83; Resume>=status 92 (remaining rescheduled past status date). ltf1: gap 0 for 100, >1 d for 8. 0 manual, 0 elapsed, 0 milestones among partial (both).
NEXT: write map maps10/D3-map-msp.md, return.

## FINISHED 23:54:20Z — map written to maps10/D3-map-msp.md; no process left running.
