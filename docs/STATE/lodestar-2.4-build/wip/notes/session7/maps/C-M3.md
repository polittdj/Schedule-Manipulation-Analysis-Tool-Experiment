# C-M3 — ruling 16: the delta basis (MS Project's Finish Variance) and its parity experiment

Mapper C-M3, session 7 (A173). READ-ONLY. Tree read: `$B/wt/Cmaps` (detached at `0fa9be0a`).
Probes: `$B/scratch/C-M3/`. Started 2026-12-04 18:52Z. Every claim: file:line or a command run.

STATUS (kept current — a successor resumes here):
- [x] COMMON-S7.md, briefs/C-maps.md (preamble + C-M3), CONTRACT-with-S7-amendments.md read in full (1,042 lines)
- [x] 1. Microsoft's documentation of Finish Variance (section 1 below; fetched 2026-12-04 18:53-18:55Z)
- [x] 2. What the files hold (section 2)
- [x] 3. THE PARITY EXPERIMENT (section 3; probes in `$B/scratch/C-M3/`)
- [x] 4. The path a value would travel (section 4)
- [x] 5. Edge cases to put to test (section 5; `edge_cases.py` executed)
- DONE 2026-12-04 19:19Z. Read-only: no tree was edited; the only writes are this file, `$B/notes/C-M3.md` and
  `$B/scratch/C-M3/` (probes `corpus.py census.py fullcal.py fv_parity.py datefields.py conv_compare.py
  edge_cases.py`, `java/FvProbe.java FvOne.java FvControl.java`, `javap/*.txt`, `conv/*.xml` = four scratch
  conversions, `mpxj-jar/` = the vendored jar unpacked for grep; outputs `*.out`, `*.json`).


## 1. What MS Project's Finish Variance IS — Microsoft's own pages (fetched with `microsoft_docs_fetch` / `tavily_extract`, quoted)

Tools: `mcp__Microsoft_Learn__microsoft_docs_search` / `_fetch` (learn.microsoft.com AND support.microsoft.com);
`mcp__Tavily__tavily_search` (include_domains support/learn.microsoft.com) found the support URLs; `WebFetch` cannot
reach learn.microsoft.com from this session (ENOTFOUND — outside the allowed network), so every quote below came
through the two MCP tools. Nothing here is from memory.

| # | page (URL) | what it says, verbatim |
|---|---|---|
| D1 | "Finish Variance fields" — https://support.microsoft.com/en-us/project/finish-variance-fields (Applies to: Project Online Desktop Client, 2024, 2021, 2019, 2016) | "The Finish Variance field contains the amount of time that represents the difference between the baseline finish date of a task or assignment and its current finish date." · "**Data Type**: Duration" · "**Entry Type**: Calculated" · "**How Calculated**: The Finish Variance field contains \"0 days\" until the finish date varies from the baseline finish date. Project then calculates finish variance as follows: Finish Variance = Finish - Baseline Finish" · "**Remarks**: If the Finish Variance is a negative number, the task is scheduled to finish earlier than planned, as shown in the baseline. If the Finish Variance is a positive number, the task is scheduled to finish later than planned. If the Finish Variance is zero, the task is scheduled to finish exactly when planned." · "the Variance table includes the Finish Variance field by default." |
| D2 | "Start Variance fields" — https://support.microsoft.com/en-us/project/start-variance-fields | "Start Variance = Start - Baseline Start"; same Data Type (Duration), Entry Type (Calculated), "0 days" sentence and sign remarks. |
| D3 | "Create or update a baseline or an interim plan in Project desktop" — https://support.microsoft.com/en-us/project/create-or-update-a-baseline-or-an-interim-plan-in-project-desktop | "You might not have set a baseline. The variance is the baseline value compared with the actual value for a field. If there is no baseline, Project calculates this difference by using a 0 value for the baseline fields, resulting in variances that are as large as the scheduled field itself. For example, suppose that you have a scheduled cost of $60 for a task. If no baseline is set, the baseline cost is $0. The **Cost Variance** field therefore shows $60." · "You might have set multiple baselines, but Project uses only the initial baseline values (that is, the values for the **Baseline** field, and not the values for **Baseline1** through **Baseline10**) when calculating variance." · "You might have added new tasks to a project but not added them to the baseline plan. In this case, you might see variances that are equal to the scheduled values." |
| D4 | VBA `Task.FinishVariance` — https://learn.microsoft.com/office/vba/api/project.task.finishvariance | "Gets the variance (in minutes) between the baseline finish date and the finish date of a task. Read-only **Variant**." |
| D5 | MSPDI "FinishVariance Element" — https://learn.microsoft.com/office-project/xml-data-interchange/finishvariance-element?view=project-client-2016 | "For a Task, FinishVariance is the amount of time that represents the difference between a task's baseline finish date and its current finish date." · `<FinishVariance> IntegerValue </FinishVariance>` · Occurrences "Minimum: 0 Maximum: 1". NO unit on this page. ("StartVariance Element", same site: "the difference between a task's baseline start date and its currently scheduled start date", IntegerValue, no unit.) |
| D6 | "XML Schema for the Tasks Element" (mspdi_pj12.xsd's own annotations) — https://learn.microsoft.com/en-us/office-project/xml-data-interchange/xml-schema-for-the-tasks-element?view=project-client-2016 | "The variance of the task start date from the baseline start date as minutes x 1000." · "The variance of the task finish date from the baseline finish date as minutes x 1000." · (beside them: "The amount of free slack." / "The amount of total slack." — and the TotalSlack element page says "Time is in tenths of a minute.") |
| D7 | Project Server PSI `ProjectDataSet.TaskRow.TASK_FINISH_VAR` — https://learn.microsoft.com/dotnet/api/websvcproject.projectdataset.taskrow.task_finish_var?view=office-project-server | "The task finish variance is the difference between task finish date and the baseline finish date." · "**TASK_FINISH_VAR** = TASK_FINISH_DATE - TB_FINISH" · "The duration is indicated in tenths of minutes. For example, a value of 100 indicates 10 minutes." |
| D8 | VBA `Application.DateDifference` — https://learn.microsoft.com/office/vba/api/project.application.datedifference | "Returns the duration between two dates in minutes, for an automatically scheduled task." · *Calendar*: "A resource or task base calendar object. The default value is the calendar of the active project." · Remarks: "To get a difference between two dates for a manually scheduled task, which uses an effective calendar that can include non-working time, use the **EffectiveDateDifference** property." |
| D9 | "Project functions for custom fields in Project desktop", `ProjDateDiff` — https://support.microsoft.com/en-us/project/project-functions-for-custom-fields-in-project-desktop | "Returns the duration between two dates in minutes." · "calendar  Optional; String. The calendar to use when calculating the date difference. If calendar is not specified, the default for the current resource is the resource calendar, or for the current task, the task calendar (or the standard calendar if there is no task calendar)." |
| D10 | "How Project schedules tasks: Behind the scenes" — https://support.microsoft.com/en-us/project/how-project-schedules-tasks-behind-the-scenes | "Project calculates the duration of automatically scheduled tasks based on the definitions of the duration units (Select File > Options > Schedule). … By default, when Project calculates duration units, one day equals 8 hours, one week equals 40 hours, and one month equals 20 working days." |
| D11 | MSPDI "MinutesPerDay Element" — https://learn.microsoft.com/office-project/xml-data-interchange/minutesperday-element?view=project-client-2016 | "The default number of minutes per day." (child of Project; IntegerValue) |

What the pages SETTLE:
- **Formula**: Finish Variance = Finish − Baseline Finish (D1; D7 gives the same subtraction for the server). Start
  Variance = Start − Baseline Start (D2).
- **Sign**: positive = later than the baseline, negative = earlier, zero = on plan (D1).
- **Type / unit shown**: a DURATION field ("0 days" is the page's own example of its text) — so it is shown in the
  project's duration units, whose day is the Options > Schedule definition (D10: "one day equals 8 hours" by
  default), which the XML carries as `MinutesPerDay` ("The default number of minutes per day", D11) — i.e. the
  DECLARED day, not the calendar's working day. (Inference from D1 + D10 + D11; no page says "Finish Variance is
  divided by Hours per day" in one sentence — marked I1 below.)
- **Which baseline**: only "Baseline" (Baseline 0), never Baseline1-10 (D3).
- **Unit in the file**: Microsoft says three different things in three places — the XSD annotation "minutes x 1000"
  (D6), the VBA property "(in minutes)" (D4), the server dataset "tenths of minutes" (D7); the element page (D5)
  names none. What the tracked files actually hold is section 3's measurement.

What the pages do NOT settle (each is the experiment's to answer, or UNVERIFIED):
- **The calendar** it counts on. No Finish Variance page names one. The two neighbouring functions disagree on their
  DEFAULT: `Application.DateDifference` defaults to "the calendar of the active project" (D8); the formula function
  `ProjDateDiff` defaults to "the task calendar (or the standard calendar if there is no task calendar)" (D9). And D8
  says a manually scheduled task "uses an effective calendar that can include non-working time".
- **No baseline**. D1: the field "contains \"0 days\" until the finish date varies from the baseline finish date";
  D3: with no baseline "Project calculates this difference by using a 0 value for the baseline fields, resulting in
  variances that are as large as the scheduled field itself" — its example is a COST. For a DATE variance the two
  sentences do not agree with each other on their face, and neither says what the Finish Variance cell of an
  un-baselined task shows. Section 3 reports what the files store for such tasks.
- I1 (inference, UNVERIFIED against MS Project itself — none here): the day a variance is SHOWN in.

## 2. What the files hold

### 2.1 The stored variance — and WHOSE number it is (the finding the plan must not get wrong)

**F-1. Every `<FinishVariance>` / `<StartVariance>` in the tracked corpus is MPXJ's own calculation, not MS
Project's number.** Three executed proofs:
- *The converter's reader holds none.* `$B/scratch/C-M3/java/FvProbe.java` (compiled against `tools/mpxj/lib/*`,
  MPXJ **16.2.0**) reads all **29** tracked `.mpp` (`git ls-files | grep -i '\.mpp$'`) and asks each task for
  `getCachedValue(TaskField.FINISH_VARIANCE)` BEFORE any getter runs: **17,402 tasks, cached Finish Variance 0,
  cached Start Variance 0** (17,275 tasks hold a Baseline Finish; 16,001 then CALCULATE a non-zero variance).
  Output: `$B/scratch/C-M3/java/fvprobe-all.out`. CONTROLS (`FvControl.java` -> `fvcontrol.out`, the same 29
  files): the same call sees a field the reader DID read (cached FINISH 17,397, cached BASELINE_FINISH 17,275) and
  sees the variance once it is calculated (cached FINISH_VARIANCE 0 before any getter, 17,402 after
  `getFinishVariance()`) — so "0 cached" is a finding, not a blind probe.
- *The calculation, from the bytecode* (`javap -p -c`, kept in `$B/scratch/C-M3/javap/`):
  `Task.calculateFinishVariance()` = `LocalDateTimeHelper.getVariance(getEffectiveCalendar(),
  getBaselineFinish(), getFinish(), projectProperties.getDefaultDurationUnits())` (Task.txt:6107-6121; the Start
  twin :6090-6104); `getVariance` returns `calendar.getWork(date1, date2, format)` when all three are non-null and
  `Duration.getInstance(0, format)` otherwise (LocalDateTimeHelper.txt:159-175). Both fields sit in
  `CALCULATED_FIELD_MAP` (Task.txt:8143-8148), and `AbstractFieldContainer.get` calculates whenever nothing is cached.
- *The writer.* `MSPDIWriter` writes both with `DatatypeConverter.printDurationInIntegerTenthsOfMinutes`
  (MSPDIWriter.txt:3217-3219, :3527-3529), which returns null — NO element — for a null or ZERO duration and
  otherwise `(long)(minutes x 10)`, a truncation of a double (DatatypeConverter: `dcmpl / ifeq`, `bipush 10`, `d2l`).
So the "file's stored FinishVariance" is the vendored converter's working-time count on ITS reading of the calendar.
It is an oracle for "what MPXJ computes", and only testimony about MS Project (MPXJ's author's belief).

**F-2. What the corpus stores** (`$B/scratch/C-M3/census.py` -> `census.out`; population = the reader's own
`_tracked_schedules()` rule, tests/reports/test_schedule_read.py:2192-2209): **43** tracked MSPDI (29 under
`tests/fixtures`, 14 under `00_REFERENCE_INTAKE`), **35 distinct by content** (8 intake copies of TP1-TP4 are
byte-identical to their fixtures). In the 35: 10,623 tasks; 10,621 store a Finish; **10,411 store a Baseline (0)
Finish and a Finish**; **9,259 store a `<FinishVariance>`**, 8,588 a `<StartVariance>`; every stored value is a
whole number, none is 0 (Finish: 8,764 > 0, 495 < 0; Start: 7,966 > 0, 622 < 0).
- *Unit:* TENTHS of a minute. Project5 UID 8: Baseline Finish 2026-03-24T17:00, Finish 2026-05-04T17:00 ->
  `<FinishVariance>139200</FinishVariance>` = 13,920 min = 29 x 480 (the file's own text; MPXJ printed `29.0d`).
  This contradicts Microsoft's XSD annotation "minutes x 1000" (D6) and agrees with the server page's "tenths of
  minutes" (D7). MPXJ's own MSPDI READER parses the element with `parseDurationInTenthsOfMinutes`
  (MSPDIReader.txt:2644-2646) — while it writes and reads `WorkVariance` in thousandths. What MS Project's own
  "Save As XML" writes is UNVERIFIED (no MS-Project-written XML is tracked: of the 35 distinct files, 24 carry
  `SaveVersion` 14 and no `BuildNumber`, 11 open with a comment and carry neither — the hand-authored ones, which
  store no variance at all).
- *The fixtures' values ARE today's conversion's* (`$B/scratch/C-M3/conv/`, the vendored `MpxjToMspdi` run on four
  tracked `.mpp` into scratch): Project5.mpp -> 145 of 145 tasks carry the fixture's `<FinishVariance>` and
  `<StartVariance>` (golden/project2_5); Hard_File_updated3.mpp -> 142 of 142 (golden/ssi_hardfile_24h_uid155);
  Large Test File2.mpp -> 2,125 of 2,125 (golden/fuse_ltf); Large_Test_File.mpp -> 2,126 of 2,126
  (golden/ssi_uid152). Two fixtures are OTHER saves of a schedule (golden/fuse_hardfile's Hard_File_updated3: 9
  finishes differ; golden/fuse_ltf's Large_Test_File: 145) and their variances differ on exactly those tasks.
- *No baseline:* no element. Of 1,152 tasks with both dates and NO `<FinishVariance>`, 985 are in MPXJ-written
  files and ALL 985 compute to exactly zero; 167 are in the hand-authored files, which store no variance at all
  (61 of those compute non-zero). **No task without a Baseline Finish stores a variance** (0 of 212) — MPXJ's
  "zero when a date is missing" is written as nothing.
- *Classes the corpus does NOT exercise:* manual (4 tasks) and inactive (1) never reach the compared set; elapsed
  5; a `Manual` task's "effective calendar that can include non-working time" (D8) is untested here.

### 2.2 The date fields the reader reads today (`reports/schedule_read.py`)

A task's fields are TEXT in `SchedTask.values` (`(key, stored)`), only `start` / `finish` are parsed to datetimes
(:1249-1250). Keys of kind `date`:
| group | key | source element | where |
|---|---|---|---|
| standard | `std:Start`, `std:Finish` | Start, Finish | `_CATALOGUE` :325-326 |
| standard | `std:Actual Start`, `std:Actual Finish` | ActualStart, ActualFinish | :327-328 |
| standard | `std:Early Start`, `std:Early Finish`, `std:Late Start`, `std:Late Finish` | Early*/Late* | :329-332 |
| standard | `std:Constraint Date`, `std:Deadline` | ConstraintDate, Deadline | :346-347 |
| standard | `std:Created`, `std:Resume`, `std:Stop` | CreateDate, Resume, Stop | :353-355 |
| baseline | `bl:<n>:Start`, `bl:<n>:Finish`, n = 0..10 ("Baseline Finish", "Baseline3 Finish") | `<Baseline><Number>n` | :371-373, :1206-1217, labels :1321-1326 |
| custom | `ext:<FieldID>` whose FieldName is `Date<n>`, `Start<n>`, `Finish<n>` (also `Enterprise …`, `Enterprise Project …`) | `<ExtendedAttribute>` | `_CUSTOM_FAMILY_RE` :376-380, `_CUSTOM_KIND` :381-391 |
- **`StartVariance` / `FinishVariance` are NOT in the catalogue** (:317-356: "An element that is not here is not
  offered: its meaning has not been established, so it is not shown") — the reader neither reads nor offers them;
  `grep -n Variance src/schedule_forensics/reports/schedule_read.py` is empty.
- A date is shown `m/d/yy` (`_show_date` :1568-1574); a year before 1985 is "not set" (`_parse_datetime` :441-444;
  shown ""). `_parse_iso` / `_parse_datetime` are PRIVATE; nothing public turns a field's text into an instant.
- A task offers a field only if some task carries it (`_fields` :1312-1330); a custom field also when the file
  defines it in the task block though no task holds a value (4 files offer `Finish4` / `Start4` with 0 values).
- On the corpus (35 distinct files; `$B/scratch/C-M3/datefields.py` -> `datefields.out`): `bl:0:Finish` 31 files / 10,411 tasks;
  `std:Actual Finish` 28 / 3,984; `std:Early Finish`, `std:Late Finish` 24 / 10,330; `std:Deadline` 13 / 13;
  `std:Constraint Date` 21 / 508; `bl:1:Finish` 4 / 492, `bl:9` 4 / 216, `bl:10` 4 / 1,376; custom `Finish1`
  4 / 8,151, `Finish2` 8,387, `Finish3` 6,239, `Finish6` 6,231, `Enterprise Project Date1` 7 / 994; no `Date1-10`
  anywhere. 0 unread, 0 pre-1985 in any date key. Times of day are NOT all 17:00: `bl:0:Finish` 17:00 x 9,212,
  12:00 x 611, 08:00 x 197, 15:00 x 147; `std:Finish` 17:00 x 6,834, 12:00 x 322, 08:00 x 243.
- The primary baseline: the READER's `bl:0:*` is the block numbered exactly 0 (:1206-1214); the product's importer
  takes "the first numbered 0, else the FIRST of any number" (`importers/mspdi.py:873-902`). They differ on a file
  whose only baseline is Baseline3 (none tracked): the product would call it THE baseline, the reader `bl:3:Finish`.

### 2.3 What the product's importer reads of them (`importers/mspdi.py`)
Start, Finish (:821-822), ActualStart, ActualFinish (:823-824), Stop, Resume (:827-828), ConstraintDate (:776),
Deadline (:815), the primary baseline's Start / Finish (:895-896) — onto `model/task.py` :127-160. NOT read:
Early* / Late* dates, CreateDate, Baseline1-10 as such, and no variance (`grep -n "Early\|Late\|Variance"
importers/mspdi.py` is empty). The product has its own "finish variance (wd)":
`engine/metrics/evm.py::compute_schedule_variance` (:801-864) = `to_offset(actual_finish) - to_offset(baseline_finish)`
on the PROJECT calendar (`metrics/_common.py:243-247` -> `engine/cpm.datetime_to_offset`), over the calendar's day,
1 dp, a float half-up — ACTUAL minus baseline, completed tasks only. It is NOT ruling 16's number (current Finish,
any chosen field) and section 3 measures how far its ruler is from MPXJ's.

## 3. THE PARITY EXPERIMENT (run 2026-12-04 19:01-19:18Z)

Probe: `$B/scratch/C-M3/fv_parity.py` (+ `corpus.py`, `fullcal.py`), run as
`cd $B/wt/Cmaps && PYTHONPATH=$B/wt/Cmaps/src PYTHONDONTWRITEBYTECODE=1 python -u $B/scratch/C-M3/fv_parity.py finish`
(and `start`); it asserts the import path is inside `wt/Cmaps`. Outputs: `fv_parity_finish.out` / `.json`,
`fv_parity_start.out` / `.json`. For each task it asserts the reader's `bl:0:Finish` and `finish` equal the raw XML's.

Rulers (each = signed working time FROM the baseline date TO the current date):
- **F** — an INDEPENDENT full-fidelity calendar written for the probe from the raw XML (`fullcal.py`: each
  weekday's own working times, each dated exception's own times, work weeks, the base chain), in seconds.
  `F_task` on the task's own calendar where `CalendarUID >= 0`, else the project's; `F_proj` on the project's.
- **R** — LODESTAR's existing std-lib ruler, `reports/schedule_slack.py::_Ruler` (:167-253; private), as
  `offset(finish) - offset(baseline)`; `R_task` / `R_proj`. (= the engine's `driving_slack._stored_offset`:
  `P_so` below: 0 of 10,411 rows differ.)
- **P_dto** — the product's `engine/cpm.datetime_to_offset` difference on the project calendar (what the EVM
  variance uses); **P_wmb** — the product's `engine/cpm.working_minutes_between`, signed by swapping the ends.

**Finish Variance — 9,259 tasks compared** (10,411 hold both dates; 1,152 store no element, see F-2):
| ruler | equal to the stored tenths | equal to the whole minute | equal as shown (days of the declared day, 2 dp half-up) | worst gap |
|---|---|---|---|---|
| F_task — full calendar, the TASK's calendar | 9,179 | **9,259 (all)** | 9,256 | under 1 min |
| F_proj — full calendar, the PROJECT calendar | 8,734 | 8,794 (465 off) | 8,791 | 67,584 min |
| R_task — LODESTAR's `_Ruler`, the task's calendar | 8,909 | **9,256 (3 off)** | 9,242 (17 off) | 3,060 min |
| R_proj — LODESTAR's `_Ruler`, the project calendar | 8,591 | 8,794 (465 off) | 8,784 (475 off) | 67,584 min |
| P_dto — product `datetime_to_offset`, project calendar | 8,580 | 8,647 (612 off) | 8,734 | 67,584 min |
| P_so — product `_stored_offset`, project calendar | 8,591 | 8,794 | 8,784 | (= R_proj) |
| P_wmb — product `working_minutes_between`, task calendar | 8,900 | 9,247 (12 off) | 9,233 | 3,060 min |
| P_wmb — the same, project calendar | 8,580 | 8,783 | 8,773 | 67,584 min |

**Start Variance — 8,588 compared:** F_task 8,588 to the minute (8,532 to the tenth); R_task 8,587; F_proj and
R_proj 8,195 (393 off); P_dto 8,066; P_wmb task 8,568.

**Which rule reproduces the stored number: (b), the task's own calendar where it has one, else the project
calendar — working time between the two INSTANTS through each day's own hours.** (Exactly MPXJ's bytecode, F-1.)
- (a) the project calendar misses **465 of 9,259 (5.0 %)** at the minute, and EVERY ONE of the 465 is a task whose
  own calendar is not the project's (class `own-calendar`: 666 compared, 201 equal under (a), 666 under F_task,
  663 under R_task). Gaps reach 67,584 min (140.8 days of 480). Example the operator can read in MS Project:
  Hard_File_updated3 UID 94, calendar "Standard+Sat.", Baseline Finish 2026-07-23 17:00, Finish 2026-08-12 17:00:
  15,810 min on its own calendar (MPXJ: 32.9375 d) against 6,720 min (14.00 d) on the project calendar. The 465
  by calendar: "ZIN Project Calendar" 447 (the Large Test File family: the same hours as the project's "Dynetics
  Standard", other holidays), "24 Hours" 11, "Standard+Sat." 6, "Overtime Schedule Calendar" 1; by file: 448 in
  three Large Test File fixtures, 17 in five Hard_File fixtures.
- The 80 sub-minute differences under F_task are MPXJ's truncation of a double (instants that carry seconds or a
  time inside a block: stored 189,576 where the exact count is 189,577 tenths) — an artefact of the converter.
- **By class** (compared | minute-equal under F_task, F_proj, R_task, R_proj, P_dto, P_wmb task):
  summary 1,792 | 1,792, 1,716, 1,792, 1,716, 1,674, 1,791 · milestone 783 | 783, 758, 783, 758, 733, 780 ·
  negative 495 | 495, 487, 495, 487, 475, 484 · finish inside a working block (not at a day's start or end) 2,978 |
  2,978, 2,682, 2,975, 2,682, 2,535, 2,966 · instants with seconds 316 | 316, 173, 316, 173, 37, 316 · baseline on a
  non-working day 81 | 81, 77, 81, 77, 77, 81 · finish on a non-working day 62 | all 62 · finish at a day's FIRST
  minute (08:00) 120 | 120, 113, 120, 113, 113, 120 · baseline at a day's first minute 125 | 125, 125, 125, 125,
  121, 125 · elapsed 5 | all 5 · a calendar the reader holds as ONE block 11 | 11, 0, 9, 0, 0, 11 · manual 0 ·
  inactive 0 (not in the corpus's compared set).

**Is the existing function exact for this? No — exact only on the reader's single-pattern calendars.** The only
std-lib function that counts working time between two stored instants is the private `schedule_slack._Ruler.offset`
(a copy of the engine's `_stored_offset`: on the project calendar the two give the SAME minutes on all 10,411
rows measured, 0 differ); its 3 minute-level misses on the task's calendar are two mechanisms:
1. **A one-block calendar** (the reader keeps `day_segments` only when a day has MORE than one block:
   `schedule_read.py:787-788`, so a 24-hour or a single-shift calendar loses its start time) is measured on the
   engine's CONTIGUOUS ruler, anchored at the PROJECT START's time of day (`_contiguous` :217-233): UID 389 on
   "24 Hours" (Hard_File_updated3_24hr, _updated4_24h), 2026-10-22 17:00 -> 2026-11-13 01:00 = 30,720 elapsed
   minutes (MPXJ stores 307,200 tenths); `_Ruler` answers 31,140 — the 01:00 finish, before the 08:00 project
   start's time of day, is clamped to that day's zero. 10 of the 55 calendars built in the corpus are one-block
   ("24 Hours" in 8 files; the hand-built NEGFLOAT 08:00-16:00; a defaulted one).
2. **A calendar whose days are not all one shape**: UID 1549 on "Overtime Schedule Calendar" (Large_Test_File2;
   two day shapes: 08-12 / 13-17 and 08-15): 143,448 stored, 146,508 from `_Ruler` (+3,060 min, 6.4 days). The
   single-pattern model (one day length, one set of blocks, an exception a whole day of that length:
   `schedule_read.py:54-58`) cannot count it. Also in the corpus: 2 dated working days with their own hours on
   "Dynetics Standard" (1,960 tasks on it; no compared span was changed by them: class
   `calendar-models-differ-in-span` = 1 task, the UID 1549 one).
A ruler that is exact needs the file's full calendar (per-weekday times, per-exception times, work weeks) — a
reader the product itself does not have (G14: "not read there and not read here").

**Days — which day length:** every tracked file declares `MinutesPerDay` equal to its project calendar's day
(480 / 480 in 33, 600 / 600 in TP2, none declared in 1), so NO fixture can tell the declared day from the project
calendar's. They CAN tell the task calendar's day: MPXJ prints UID 389's 30,720 minutes on the 1,440-minute
"24 Hours" calendar as **64.0 d** (`$B/scratch/C-M3/java/FvOne.java`: `calMinutesPerDay=480`) — minutes over the
project's declared 480, not over the calendar's own day (21.33). Microsoft's pages point the same way (D1 "Data
Type: Duration" + D10 "one day equals 8 hours" by the Options definition + D11 `MinutesPerDay`): the DECLARED
day, which is `display()`'s day for a duration (`schedule_read.py:1578`: `declared_minutes_per_day or
minutes_per_day`, G35's named exception) and is NOT the slack's `SlackTable.per_day` (`Schedule.minutes_per_day`,
G23). Rounding: G18's half-up to 0.01; MS Project's own rounding of a shown duration is UNVERIFIED. At 2 dp the
whole-minute ruler differs from MPXJ's sub-minute value on 14 further rows (17 - 3): a half-minute at a
hundredth's edge (0.01 d = 4.8 min).

**The oracle that is left.** None on this machine speaks for MS Project: (i) Microsoft's formula and sign (D1) —
with the calendar, the no-baseline cell and the shown rounding undocumented; (ii) MPXJ's calculation, in every
tracked file and in every `.mpp` LODESTAR will ever convert (testimony, exact to reproduce: F_task); (iii) the
product's own EVM variance — another definition on a ruler that misses MPXJ's number on 612 rows. Acumen's reports
in the intake carry only COUNTS over its own `FINVAR` field at 30 / 60-day thresholds (`NASA Metrics_Complete_
20260708.aft`: "Completed Delayed (<=30 days)" = `Sum((FINVAR<=30)*1)`): no per-task figure. **What would settle
it: MS Project itself** — the operator opens a tracked `.mpp` (say `Hard_File_updated3.mpp`), adds Unique ID,
Baseline Finish, Finish and Finish Variance to a table and exports it (or "Save As XML"): 465 rows discriminate
(a) from (b), UID 94 / UID 14 / UID 389 at a glance, and the XML's own `<FinishVariance>` settles the unit.

Rows for that check (Baseline Finish -> Finish; days = minutes / 480, 2 dp half-up; from `fv_parity_finish.json`):
| file (the tracked `.mpp` of the same name) | UID | task calendar | on the TASK's calendar (= MPXJ) | on the PROJECT calendar |
|---|---|---|---|---|
| Hard_File_updated3 | 94 | Standard+Sat. | 15,810 min = **32.94 d** | 6,720 min = **14.00 d** |
| Hard_File_updated3 | 14 | 24 Hours | 57,420 min = **119.63 d** | 13,260 min = **27.63 d** |
| Hard_File_updated4 24 hour calendar | 389 | 24 Hours | 30,720 min = **64.00 d** (`_Ruler`: 31,140 = 64.88) | 7,200 min = **15.00 d** |
| Large Test File2 | 5227 | ZIN Project Calendar | 96,000 min = **200.00 d** | 96,480 min = **201.00 d** |
| Large Test File2 | 5294 | ZIN Project Calendar | 44,641 min = **93.00 d** | 44,161 min = **92.00 d** |
| Large Test File2 | 1549 | Overtime Schedule Calendar | 143,448 min = **298.85 d** (`_Ruler`: 146,508 = 305.23) | 117,708 min = **245.23 d** |
On the 465 rows the two rules differ by 0.12 to 140.8 days of 480 minutes — median 2.00, exactly one day on 104.

## 4. The path a value would travel if built (nothing of ruling 16 is built: `grep -rn -i "variance\|basis" src/schedule_forensics/reports/schedule_*.py src/schedule_forensics/web/lodestar_*.py` finds no such code)

Format 4 is NOT released: the released readers are 2.2.1, 2.2.2 and 2.4.0, and 2.4.0's `FORMATS = (1, 2)`
(`git show bb33bd23:src/schedule_forensics/reports/session_payload.py`, :64) refuses any format-4 record by its
number before it reads a key. So the record's format-4 shape can still change with no reader in the field to
break — only this branch's own pins move.

| stop | what is there today (file:line) | what a delta value needs there |
|---|---|---|
| the ruler | `reports/schedule_slack.py::_Ruler` (:167-253), private, single-pattern, project-start-anchored | a PUBLIC std-lib "working minutes from A to B on calendar C" — and section 3's verdict on whether `_Ruler` may be it. A new module is a 60th archive member: `tools/lodestar/build_lodestar.py` `MODULES` (:56-58), and `tests/lodestar/test_lodestar_pyz.py::test_the_archive_holds_exactly_59_members_adr_0539_0541_0543_0544_0545_and_lodestar_2_5` (:590-599) moves by name; put inside `schedule_slack.py` it moves no count |
| the dates | `SchedTask.finish` is a datetime; every other date is TEXT under its key (`schedule_read.py:1196-1214`); `_parse_datetime` is private (:441) | the basis instant = the reader's own parse of `value(task, key)` (pre-1985 and unread forms = none), so a public accessor in the reader |
| the mapping | `FieldMapping(lane, include, extras)` (`schedule_read.py:267-282`), per slot; the `mapping` action takes `lane`, `include`, `extra1…` and "the body is the whole mapping" (`web/lodestar_actions.py:458-535`, `_EXTRA` :77); `_check` refuses any key that is not a field of the file (`web/lodestar_schedule.py:427-442`; executed: `var:bl:0:Finish` -> "1 of the extra fields chosen is not a field of this schedule."); `reuse_mapping` carries a mapping to the other slot by KEY (:309-323) | a NEW key naming the basis date field (a 4th `FieldMapping` field, default `""`, LAST: tests hold 82 `FieldMapping(` call sites) — or a pseudo-field among the six extras. With a 4th field, a form that posts no basis CLEARS it ("the whole mapping") — every mapping form must send it. `_FORM_ROUTES` has no `mapping` route yet (`lodestar/server.py:212-228`): C-M1's |
| the item | `OnePagerItem` 12 fields, 2.5's last four `percent, shape, extras, slack_days` (`reports/onepager.py:526-537`); `__repr__` prints a 2.5 field only off its default (:464-496) | a NEW field, e.g. a `Decimal | None = None` as shown, set in `document()` beside `extras=` (`web/lodestar_schedule.py:146-158`) — default prints nothing, so B0's Excel-list pins hold |
| the document | `OnePagerDoc` 19 fields (`:590-609`): `extra_fields` (key, label), `mapping`, `slack` | the basis's key AND label once per document (a restore has no schedule to ask for the label), and the DAY it is shown in (the two-units rule below) |
| the comparison | `CompareRow` 24 fields: `prior_slack_days`, `current_slack_days`, `slack_change_days`, `prior_extras`, `current_extras` (`reports/onepager_compare.py:260-273`); `CompareDoc.extra_fields` is the CURRENT slot's selection (:357, :958); `same_slack_day` / `slack_day_note` (:376-393) refuse a change across two day lengths | a prior / current pair (and a change, if ruled); `compare_json` (:1128-1137) converts Decimals by NAME — a new Decimal field must be listed there (pinned: `tests/reports/test_onepager_schedule_tables.py::test_the_comparison_as_plain_data_dumps_whole_with_each_slack_a_float`) |
| the tables | LODESTAR's two drawers (`web/lodestar_studio.py:890-937` Timeline, `_compare_rows` :963-1000); the shared Timeline tableset (`reports/onepager.py:3826-3877`: one "<label>" column per extra, TEXT cells); the shared Compare tableset (`reports/onepager_compare.py:2385-2450`: three slack columns as plain floats, then "Prior <label>" / "Current <label>" TEXT pairs; `SLACK_HEADERS` :2367-2371 name the unit) | columns that NAME their unit — Compare already prints its start / finish moves "in calendar days" (:2360), so a working-day variance beside them must say "(working days)" as the slack headers do |
| the record | per list: `derived, lane, include, extras, values, left_out` (+ `slack` on Compare) (`reports/session_payload.py:217-238`); a values row is ELEVEN cells — row, Unique ID, percent, shape, slack, value 1-6 (`VALUES_WIDTH`, `VALUES_HEADERS` :96-104; `_values_row` :241-254); the reader pads to eleven and refuses a longer row (`_values_of` :673-739) and does not refuse an unknown list key (`schedule_from_record` :466-521 reads named keys) | (i) as an extra: nothing changes — the value is one of value 1-6, its key and label in `extras`; (ii) as its own value: a 12th cell (still inside `RESTORE_COLUMNS = 13`, `web/onepager_actions.py:111`) plus the basis key / label / day as list keys and as settings rows `"{slot} …"` (`_schedule_settings` :857-883, read back by `_schedule_from_sheets` :993-1057) |
| the exports | Excel: `onepager_workbook` / `compare_workbook` (`web/onepager_actions.py:1158-1207`) = the tableset + `payload_tables`; PowerPoint and PDF: the record (custom XML part / attachment) and the alt text, which carries `shape` and `percent` ONLY (`_facts` :966-974; G27: no extra value, no slack in any alt text) | Excel: the table's columns and the record's sheets; PowerPoint / PDF: the RECORD carries it (as slack: G38) — nothing is painted unless ruled; a deck that lost its record loses it, and the fallback's sentence names what was lost (`web/onepager_actions.py:634-638`: "Any extra fields and the driving slack were in the record this deck has lost") |
| the restore | `schedule_from_record` rebuilds items from the record; the schedule is NOT held after it (`schedule=None`) | the value comes back AS SHOWN (text -> Decimal, like slack's `_DAYS` :459, `-0.00` refused :727); it cannot be recomputed; changing the basis "needs the file again" (G10; `_NOT_HELD`, `web/lodestar_schedule.py:98-101`) |
| the released readers | 2.2.1 / 2.2.2 / 2.4.0 refuse format 4 by number | unchanged |

**Pins that move, by name** (each only under the design named):
- a new field on `OnePagerItem` / `OnePagerDoc`:
  `tests/reports/test_onepager_schedule_model.py::test_an_excel_lists_document_and_items_are_what_they_were`
  (:187-197 asserts the EXACT field lists `[*ITEM_2_4, *NEW_ITEM]`, `[*DOC_2_4, *NEW_DOC]`);
- a 12th values cell: `tests/reports/test_session_payload_schedule.py::test_a_row_is_padded_to_its_width_and_a_longer_one_refused`
  (:573; the sentence "wider than eleven cells" :597) and `::test_a_values_row_is_eleven_cells_where_its_last_extra_is_blank` (:1424);
- new table columns: `tests/reports/test_onepager_schedule_tables.py` — `::test_the_three_slack_columns_follow_the_existing_ones_and_name_their_unit`
  (:413), `::test_each_selected_field_is_a_prior_and_current_pair_matched_by_key` (:767),
  `::test_a_schedules_tables_carry_no_row_column_and_an_excel_lists_keep_theirs` (:952) pin today's column sets;
- a new module: the member-count test above. None of B0's (`tests/reports/test_record_2_2.py`: the eight
  carriers, the six exports) moves while every new field stays at its default for an Excel list.
- Carried as ONE OF THE SIX EXTRAS (a pseudo-field the reader offers and `display()` computes), no pin above
  moves — the cost is the rule "an extra is a field of the file" (`_check`), one of the six slots, a TEXT cell
  where slack is a number, and D6's rule that an extra is DRAWN beside the item (` · <label> <value>`).

**What "in the tables and every export" can mean on a COMPARE slide** (the operator's words are ruling 16's
alone — "the analyst picks a date field of the same schedule … in the tables and every export"; the kickoff's
line B repeats them, `wip/notes/session6/A173-KICKOFF.md:12`; nothing else is known):
1. *Each side's own variance* — "Prior <name>" / "Current <name>": prior Finish − prior basis on the PRIOR file,
   current − current on the CURRENT file (how the extras are paired today; a REMOVED row has only the prior,
   an ADDED row only the current). Each side's basis is its own slot's mapping; the same field key where both
   files carry it.
2. *The pair and its change* — as slack: current variance − prior variance of the two SHOWN values, signed,
   missing when the two files count a day differently (`same_slack_day`'s rule on THIS value's day).
3. *The current side only.*
(Not ruling 16: current Finish − prior Finish. Compare already shows that move, in CALENDAR days.)
Open with it: one basis for the pair or one per slot; whether the slide paints it (ruling 16 names tables and
exports only); whether it is offered on a Timeline slide (one schedule: yes by the ruling's words).

## 5. The edge cases to put to test (each with what is known; `$B/scratch/C-M3/edge_cases.py` executed on `_Ruler`)

| case | known | 
|---|---|
| no baseline (the task stores no basis date, or a pre-1985 "NA") | MPXJ: zero, written as NO element (985 of 985); Microsoft: "0 days" until it varies (D1) / "a 0 value for the baseline fields" (D3). LODESTAR's own rule is an em dash / empty cell, never a made-up figure — if MS Project shows "0 days" there, that is a NAMED difference to rule. 212 tasks of the corpus hold no Baseline Finish |
| a baseline on a non-working day | 81 compared: 81 under F_task and R_task, 77 on the project calendar. Executed: Saturday 12:00 -> Monday 17:00 = 480 |
| a finish at 08:00 against 17:00 | executed: Friday 17:00 -> Monday 08:00 = **0** (one working instant, three calendar days apart); the SAME date 17:00 -> 08:00 = **−480 = −1.00 d** though the page prints both as one date (`m/d/yy`, no time). Real: Large_Test_File UID 0 / 1249, Baseline Finish 2028-09-29 17:00, Finish 2028-09-29 08:00 -> MPXJ −1.0 d. 120 compared tasks finish at a day's first minute |
| a milestone | 783 compared, all equal under F_task / R_task (758 on the project calendar). G42 draws a file-marked milestone at its FINISH: the variance is the finish's |
| a summary | 1,792 compared, all equal under F_task / R_task; 76 summaries are on a calendar that is not the project's (1,716 equal on the project calendar). Task 0 is never drawn (G51) |
| an inactive task; an undated one | never DRAWN (`select()` leaves them out: `schedule_read.py:1710-1721`), so never in a table; none in the compared set |
| a task calendar | THE discriminating case: 666 compared, 663-666 equal on its own calendar, 201 on the project's. Also: a task naming a calendar the file does not define (the slack's "calendar" note, `schedule_slack.py:462-468`) |
| a one-block calendar (24 Hours; one shift) | `_Ruler` is NOT exact. Executed (project start 08:00): 24 h, 17:00 -> next day 01:00: 900 (true 480); 24 h, 01:00 -> 07:00: 0 (true 360); a 07:00-15:00 shift, 07:30 -> 14:30: 390 (true 420); 15:00 -> next day 07:00: 60 (true 0). Real: UID 389 |
| a calendar whose days differ, or a dated working day with its own hours | the reader takes the dominant day in silence; real: UID 1549 (+3,060 min) |
| an elapsed duration | 5 compared, all equal under every ruler (the count is between two instants; the duration's format never enters). Whether MS Project shows such a variance in elapsed days is UNVERIFIED |
| a manual task | 0 compared (4 in the corpus, none with a stored variance). D8: its dates may lie in non-working time |
| instants with seconds (16:59:59, 14:05:30) | `_Ruler` rounds an instant to the minute: 17:00 -> 16:59:59 next day = 480; 14:05:30 -> 306 where the working time is 305.5 (MPXJ keeps tenths). 316 compared; at 2 dp 14 rows land on the other side of a hundredth |
| negative, and near zero | 495 negative compared. −1 and −2 minutes are `Decimal("-0.00")` at 2 dp (executed) — G40's normalisation; half-up on a negative rounds AWAY from zero |
| a basis before the project start | `_Ruler` switches to its contiguous mode for that one operand (:242); executed on the standard calendar: 2025-12-01 17:00 -> 2026-03-13 17:00 = 35,520 = 74 days. LTF2's 2017 finishes against 2023-25 baselines all match MPXJ |
| a basis with no time of day | `_parse_iso("2026-05-04")` is 00:00 (executed) — before the day's first block, so the whole day counts |
| a basis that is not a finish | "a date field I pick": Baseline Start, Actual Start, Created (wall-clock 06:10, 13:57 …), Resume / Stop, Early / Late dates, Constraint Date, Deadline (13 files, all 17:00), custom Start<n> / Finish<n> / Date<n>, Baseline1-10 — MS Project's own Finish Variance exists for "Baseline" alone (D3) |
| different day lengths in a pair | each side in its own day; a change between them is two units (G35). No fixture has declared != calendar day; a hand-built twin must |
| the divisor | 900 minutes: 1.88 on a declared 480, 1.50 on a 600-minute calendar day (executed). MPXJ and Microsoft's pages: the DECLARED day; the slack uses the project calendar's |
| a restore | the value as shown, from the record; no schedule to recompute on |
| the Excel cell | a plain number under General (G34: `12.0` shows "12"), an EMPTY cell where missing |

## UNVERIFIED (nothing below was settled; each with what would settle it)
- **Which calendar MS Project's own Finish Variance counts on** for a task with its own calendar, a manual task
  or an elapsed one; **what it shows with no baseline**; **how it rounds a shown duration**. Settled by MS Project
  itself on a tracked `.mpp` (the operator's machine): 465 corpus rows discriminate task calendar from project
  calendar (UID 94, 14, 389 of the Hard_File family at a glance).
- **The unit of `<FinishVariance>` in MS Project's own XML** (XSD: minutes x 1000; PSI: tenths; MPXJ reads and
  writes tenths). Settled by one "Save As XML" from MS Project.
- Whether the `.mpp` binary stores MS Project's variance at all (MPXJ's reader holds none; no other parser here).
- I1: that the shown day is the declared `MinutesPerDay` — inferred from D1 + D10 + D11 and MPXJ; no fixture has
  a declared day that differs from its project calendar's.
- `fullcal.py`'s base-chain rule (an exception of a BASE calendar reaching a derived one) is exercised by no
  compared task: every task calendar in the corpus is itself a base calendar.
- The product's `working_minutes_between` misses 12 (Finish) / 20 (Start) rows, most by exactly 480 minutes on
  negative spans — seen, not diagnosed (the product's, not LODESTAR's).
- Not run: any test of the tree (read-only map; nothing was changed). Nothing was rendered in a browser.

## RECOMMENDATION (for the planner; the operator's and the lead's to rule)
1. Do not write "equal to the file's stored FinishVariance" as proof of MS-Project parity: it proves agreement
   with the vendored MPXJ. Say so in the plan and the ADR, and put the calendar question to the operator WITH the
   10-minute MS Project check — before the picker ships if it can be had, as a named UNVERIFIED if not.
2. Count on the TASK's calendar (own, else project) unless that check says otherwise — it is MPXJ's rule, the
   formula function's documented default (D9), and what every `.mpp`-derived file LODESTAR reads stores. That
   AMENDS D5's "WORKING days of the file's project calendar" (`$B/plan/CONTRACT-with-S7-amendments.md:904-907`): on the corpus the project
   calendar gives another figure on 465 of 9,259 rows.
3. Do not build it on `_Ruler` unmodified: either a fuller calendar in the reader (per-weekday and per-exception
   hours, work weeks — the probe's `fullcal.py`, 206 lines, reproduces all 9,259 to the minute and all 985 zeros) with the
   stored element as the red-first differential, or `_Ruler` plus a REFUSAL BY NAME for a task whose calendar is
   one-block or not one shape — which the reader cannot detect today (it drops that knowledge at
   `schedule_read.py:786-788`).
4. Show it in days of the DECLARED day (`display()`'s day), two decimals half-up, zero as 0.00, missing as an
   em dash / empty cell; name the unit in every header; never read the stored element as the value.
