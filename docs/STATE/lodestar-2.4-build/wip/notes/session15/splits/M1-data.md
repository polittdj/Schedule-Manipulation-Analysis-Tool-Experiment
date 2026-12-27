# M1 — THE DATA LAYER for split tasks (work stoppage), .mpp -> LODESTAR model
Mapper, read-only. Tree: /tmp/claude-0/s/563901153162/scratchpad/wt-738 (branch claude/nice-fermi-vwsjau). Started 2026-12-10.
Status: COMPLETE — see section 6 for traps.

## 0 Inputs read (whole)
- LEAD-RULINGS-A181.md R-78 (read).
- splitprobe.txt (read whole): MPXJ Task.getWorkSplits() on the operator's file; 34 tasks with >1 split in the file.
  KEY FACT FOR (c): Stop/Resume name only ONE gap and not necessarily the real one:
  - UID 6997: splits [11/01] [2025-01-06..03-14]; Stop 2025-02-07 17:00 / Resume 2025-02-10 08:00 (a weekend, NOT the
    Nov-Jan gap). Stop/Resume cannot see 6997's split at all.
  - UID 5543: splits [7/22..2025-01-10] [01-14..03-03]; Stop/Resume 02-07/02-10 (again weekend): the one-day gap 01-13 is invisible.
  - UID 5541: three splits; Stop 2025-01-10 / Resume 2025-02-25 = the LAST gap only; the 11/04..12/04 gap is invisible.
  - UID 5540: same shape as 5541 (Stop 01-10 / Resume 02-11); the 9/18..10/11 gap is invisible.
- PROBE.md (read as far as written: steps 1, 2 done; 3 in progress). It states the converted XML already carries
  assignment <TimephasedData> (converter turns setWriteTimephasedData(true), "ADR-0491") — to be verified below in the code.
- msproject.webp (Read): MS Project draws 6997, 5541, 5540, 5543 as segments joined by a dotted line; progress (dark) runs
  through the segments up to the Stop date.

## 1 The converter (tools/mpxj/) — CHECKED
- Contents: `tools/mpxj/MpxjToMspdi.java` (Java SOURCE is present), `classes/MpxjToMspdi.class`, `lib/*.jar` (22 jars incl.
  `mpxj-16.2.0.jar`), `setup.sh`, `setup.ps1`. Build line (comment, MpxjToMspdi.java:34):
  `javac -cp 'lib/*' --release 17 -d classes MpxjToMspdi.java` -> class file version 61 (bridge pins MIN_JAVA = 17,
  mpp_bridge.py:177, "The bridge's tests read that file and hold this number to it").
- MPXJ version: 16.2.0 (jar name; MpxjToMspdi.java:31 "Verified against MPXJ 16.2.0").
- `MpxjToMspdi.convert` (MpxjToMspdi.java:91-103): `new MSPDIWriter()`, **`writer.setWriteTimephasedData(true)`** (line 100,
  ADR-0491 / R-60), `writer.write(project, output)`, then `writeUtf8(output + ".views.json", viewsJson(project))` (line 102).
  Comment lines 93-99: setGenerateMissingTimephasedData stays OFF (NPE in 16.2.0 on Large_Test_File).
  => TIMEPHASED DATA IS ALREADY WRITTEN TODAY. Option (b)'s "turn it on in the writer" is DONE; no converter change needed for it.
- The `.views.json` sidecar: written by `MpxjToMspdi.convert` -> `viewsJson` (MpxjToMspdi.java:152-182): ONLY saved task/resource
  FILTERS (name, isTaskFilter, showRelatedSummaryRows, promptCount, criteria tree) and GROUPS (name, showSummaryTasks, clauses).
  Nothing per task, nothing about splits. Read by the PRODUCT only: `importers/mpp_mpxj.py:1207-1213` `parse_mpp` ->
  `msp_views.parse_views_json_text`. LODESTAR's bridge never reads it: `lodestar/mpp_bridge.py:1412-1472` `_run_converter`
  returns `output.read_bytes()` of `converted.xml` only; the sidecar dies with the private folder.
- Modes: one-shot, `--server` (batch, used by the product's `_MpxjServer`, mpp_mpxj.py:941+), `--eval` (filter parity oracle).
- javap on `lib/mpxj-16.2.0.jar` (names from javap only):
  - `org.mpxj.Task`: `getWorkSplits()` -> `List<LocalDateTimeRange>`; `getStop()`, `getResume()`, `getResumeValid()`,
    `getCompleteThrough()`, `getLevelingCanSplit()`; computed series `getTimephasedActualWork(List<LocalDateTimeRange>, TimeUnit)`,
    `getTimephasedRemainingWork(...)`, `getTimephasedWork(...)` etc.
  - `org.mpxj.ResourceAssignment`: `getWorkSplits()`; raw series `getRawTimephasedActualRegularWork()`,
    `getRawTimephasedRemainingRegularWork()`, `getRawTimephasedPlannedWork()`, overtime / baseline / budget variants -> `List<TimephasedWork>`.
  - `org.mpxj.mspdi.MSPDIWriter` public API: `setMicrosoftProjectCompatibleOutput`, `setWriteTimephasedData`,
    `setGenerateMissingTimephasedData`, `setSaveVersion`, `write(...)`. NO writer switch for "work splits" as such: MSPDI has
    no task-level split element; the writer's only split-bearing output is assignment TimephasedData.
  - `org.mpxj.ProjectProperties`: `getSplitInProgressTasks()` / `setSplitInProgressTasks(boolean)`.
  - HOW `getWorkSplits()` computes its ranges: NOT seen (no MPXJ source vendored; javap gives signatures only) — UNVERIFIED.

## 2 Who calls the converter — CHECKED
- PRODUCT: `src/schedule_forensics/importers/mpp_mpxj.py`: `parse_mpp` (1182-1218) -> `_convert` (1165) -> one-shot
  `_convert_one_shot` (1127) with `_build_command` (893-924: `java -Djava.io.tmpdir=<work> -cp <classes>:<lib/*> MpxjToMspdi in out`)
  or the batch `_MpxjServer` (`--server`, 941+); then `parse_mspdi_text` (importers/mspdi.py:142) and the views sidecar.
  Java judgments: `_find_java` (195), `_java_version_key` (179), `_portable_jre_dir` (186), `probe_mpp_capability` (743),
  owner/ACL judgments `_changeable_by_others` (515), `_java_changeable_by_others` (606), `_links_on_the_way` (533).
- LODESTAR: `src/schedule_forensics/lodestar/mpp_bridge.py` (std-lib sibling; carried in the .pyz per
  tools/lodestar/build_lodestar.py:81). `convert(data, name)` (1475-1519): one conversion at a time (`_CONVERTING` lock), OLE2
  magic check, `capability()` (1102), refuses `_JAVA_OPTIONS` setting java.io.tmpdir, `_private_dir()`; `_run_converter`
  (1412-1472): argv `[java, -Xmx512m, -Djava.io.tmpdir=tmp, -cp classes:lib/*, MpxjToMspdi, tmp/input.mpp, tmp/converted.xml]`,
  `CONVERT_TIMEOUT_S = 180`, size cap `MAX_SCHEDULE_BYTES = 64 MiB` (schedule_read.py:127) checked before reading, returns the
  XML BYTES ONLY. Java judgments: `MIN_JAVA = 17` (177) — every candidate asked `java -version` (`_ask_version` 1036, `_java_major`
  1013); pins LODESTAR_MPXJ / SF_MPXJ_HOME / LODESTAR_JAVA / SF_JAVA; owner/ACL judgment of everything on `-cp` (`_loaded_from` 700,
  `_foreign_writer` 632). Called from `lodestar/intake.py` (UNVERIFIED which line: not read).
- LOCKSTEP TESTS between the two copies: `tests/lodestar/test_lodestar_mpp_bridge.py`:
  - ~862-875 (G22): `mpp_mpxj._links_on_the_way` and `mpp_bridge._links_on_the_way` held BYTE-IDENTICAL in text.
  - 4556-4583: `_WINDOWS_JAVA_ROOTS`, `_POSIX_JAVA_GLOBS` equal; lists inside `mpp_mpxj._find_java` read out of its source by ast;
    `_java_version_key` agree.
  - `tests/lodestar/test_lodestar_pyz.py:142`: LODESTAR.pyz byte-identical to a fresh build of src (rebuild
    `python tools/lodestar/build_lodestar.py`).
  None of these hold the ARGV or the converter's output; an argv change (e.g. a new flag to MpxjToMspdi) would have to be made in
  BOTH `_run_converter` and `_build_command` / `_server_argv` by hand (no test forces it) — trap.

## 3 The readers — CHECKED
### 3a Product: `src/schedule_forensics/importers/mspdi.py`
- Task: `stop=parse_datetime(_text(task_el, "Stop"))`, `resume=...("Resume")` (mspdi.py:827-828) -> `model/task.py:153` `Task.stop`,
  `:160` `Task.resume`; `percent_complete` (task.py:131), `start`/`finish` (144-145), `actual_start`/`actual_finish` (146-147).
- Assignments: `_parse_assignments` (mspdi.py:1241-1404). **Skips every assignment with `ResourceUID < 0`** (line 1276-1277:
  `if task_uid is None or resource_uid is None or resource_uid < 0: continue`). Per booking: `_timephased_pieces` (1184-1213)
  -> `Assignment.work_pieces: tuple[WorkPiece, ...]` (model/assignment.py:66-79, `WorkPiece` class at assignment.py:24).
- `_timephased_pieces` rule: Types 1 and 2 (`_WORK_SERIES`, 1144), sorted; a block with Value <= 0 CLOSES a run; positive blocks
  EXTEND the open run whatever the hole between them; < 2 runs -> `[]`.
- CONSUMERS of work_pieces: the CPM (`engine/cpm.py:823-824` `_worked_windows`, `cpm.py:875`), and the Save .json
  (`importers/json_schedule.py:278-282, 596-604`). It is a CPM INPUT (ADR-0491), not a drawing datum.
### 3b LODESTAR: `src/schedule_forensics/reports/schedule_read.py` (std-lib; `read_mspdi` 1427)
- `_read_task` (1149-1262) -> `SchedTask` (203-222): `start`, `finish` (datetime), `percent` (float, from PercentComplete clamped
  0..100, 1176-1184), milestone/summary/active/manual, `duration_minutes`, `values` (every catalogue field as stored text).
  **Stop / Resume have NO field of their own**: they are catalogue entries `_Standard("Resume"...)`, `_Standard("Stop"...)`
  (schedule_read.py:354-355) and land in `SchedTask.values` as `("std:Stop", text)` / `("std:Resume", text)`.
- Assignments are NOT read into the model at all: `_refuse_unread_assignments` (1113-1146) only REFUSES what the product would
  refuse (it mirrors mspdi.py's skip of `resource_uid < 0`, line 1119-1120). There is no assignment / timephased type in
  `Schedule` (240-255) or `SchedTask`.
- The one consumer of Stop today: `web/lodestar_schedule.py:794-835` `_done_part(task)` reads `value(task, "std:Stop")`
  -> `OnePagerItem.done_part` (reports/onepager.py:544; item built in `lodestar_schedule.document` 180-224, line 221).
  `OnePagerItem` has no segment field; `ADDED_2_5_ITEMS = ("progress", "progress_x", "slack", "done_part")` (onepager.py:1657).

### 3c MEASURED on the operator's converted XML (out/Large_Test_File.xml, 23,167,488 bytes; read-only python probes)
- Every split task of the probe sits on an UNASSIGNED booking: UIDs 6997, 5541, 5540, 5543, 6530 all have `ResourceUID -65535`.
  File-wide: 2,115 assignments, 1,918 with ResourceUID < 0; 1,649 carry TimephasedData, **1,458 of those have ResourceUID < 0**.
  => BOTH readers drop the split data today: product `_parse_assignments` (mspdi.py:1276) and LODESTAR
  `_refuse_unread_assignments` (schedule_read.py:1119) skip `resource_uid < 0`.
- Timephased types present: assignment Types 1 (1,095), 2 (3,593), 3 (1), 4 (469). NO task-level TimephasedData. Project
  `SplitsInProgressTasks` = 1, `StatusDate` 2025-02-07T17:00:00.
- Product `_timephased_pieces` run directly on those four bookings (bypassing the resource filter):
  6997 [11/01 08-17] [2025-01-06 .. 03-14]  == MPXJ
  5543 [7/22 .. 2025-01-10] [01-14 .. 03-03] == MPXJ
  5541 [7/22 .. 11/01] [12/05 .. **2025-03-03**]  != MPXJ (MPXJ: [12/05..01-10] [02-25..03-03]) — 2 pieces, not 3
  5540 [7/22 .. 9/17] [10/14 .. **2025-03-03**]   != MPXJ — 2 pieces, not 3
  CAUSE (read in the code, mspdi.py:1203-1208 and confirmed by the blocks): the Stop->Resume hole (last Type-2 block ends
  2025-01-10 17:00, Type-1 block starts 2025-02-25 08:00) is a HOLE BETWEEN blocks, not a zero-Value block; the rule only
  splits at zero blocks, so it merges across it. The rule as written cannot reproduce MS Project's third segment.
- Population (tasks with >1 segment; MPXJ says 34):
  - product zero-block rule, any resource: 31 tasks (36 bookings: 28 with ResourceUID<0, 8 >=0)
  - Stop->Resume hole containing a weekday (non-summary): 8; union with the zero-block set 33 (6 in both)
  - zero blocks + ANY hole between consecutive blocks with Mon-Fri 08-17 time in it: **66** (over-reports: naive calendar)
  - zero blocks + hole containing a working DAY of the task's calendar (product Calendar.is_worked, whole days only): **33**
  None reproduces 34 exactly; the four probe UIDs agree with MPXJ under the last two rules. Which task is the 34th, and
  whether an intraday hole or a multi-booking task explains it: UNVERIFIED (settle: dump MPXJ's 34 UIDs with the probe's
  SplitProbe.java and diff against a calendar-aware Python rule).

## 4 What MS Project's own XML carries about a split (Microsoft Learn, quoted)
- Stop element (learn.microsoft.com/office-project/xml-data-interchange/stop-element): "For a Task, Stop is the date that
  represents the end of the actual portion of a task. For an Assignment, it is the date that the assignment was stopped."
  Occurrences max 1.
- Resume element (.../resume-element): "For a Task, Resume is the date the remaining portion of a task is scheduled to resume.
  For an Assignment, it is the date that the assignment resumed." Occurrences max 1.
  => ONE Stop and ONE Resume per task: at most one gap can be named, and it is the actual/remaining boundary.
- TimephasedData element (.../timephaseddata-element): "information about a task, resource, or assignment that is distrubuted
  over time"; children Type, UID, Start, Finish, Unit, Value (Value optional). Parents: Task, Resource, Assignment, Baseline.
- Type element, TimephasedData table (.../type-element-multiple-parents): "1 Assignment Remaining Work", "2 Assignment Actual
  Work", "3 Assignment Actual Overtime Work", "4 Assignment Baseline Work", "5 Assignment Baseline Cost", ... "11 Task Percent
  Complete", ... "76 Physical Percent Complete". There is NO task-level actual/remaining WORK type: a split's work lives only
  on the assignment's Types 1/2.
- SplitsInProgressTasks element (.../splitsinprogresstasks-element): "Indicates whether in-progress tasks can be split." (Project).
- NOT FOUND in Microsoft's pages (UNVERIFIED): (i) that MS Project's own "Save as XML" WRITES assignment TimephasedData at all,
  and for an unassigned task (ResourceUID -65535); (ii) that a split is written as a block with no <Value> (that convention is
  MPXJ's writer as measured here, not a documented MS Project one); (iii) any task-level split element (none exists in the
  schema pages read). The only committed MSPDI files with TimephasedData (tests/fixtures/golden/project2_5/Project2.mspdi.xml,
  Project5.mspdi.xml) look MPXJ-written (`<Name>project.xml</Name>`, standalone="yes", 4-space indent) — provenance UNVERIFIED;
  no MS-Project-saved XML with a split is in the tree to test against.

## 5 Ways split segments could reach LODESTAR
### (a) The `.views.json` sidecar the converter already writes
- It carries NO task data (section 1). Using it = a converter change (new content) — see (d1). As it stands: nothing to read.
### (b) MSPDI timephased data (writer already ON) + gaps derived in Python  — RECOMMENDED SHAPE
- Converter: NO change (setWriteTimephasedData(true) already, MpxjToMspdi.java:100). tools/mpxj untouched -> no SF_MPXJ_REF move,
  no installer manifest change from the converter.
- Touches: `reports/schedule_read.py` (new: read Type 1/2 blocks of the task's bookings INCLUDING ResourceUID < 0 into a new
  per-task field, e.g. segments on `SchedTask` or a side table on `Schedule`; derive segments with a CALENDAR-AWARE hole rule,
  using `SchedCalendar` (190-200) of the task (`calendar_uid`) — see 3c); `web/lodestar_schedule.py` `document` (221) to put the
  segments on `OnePagerItem`; `reports/onepager.py` `OnePagerItem` (+ field, `ADDED_2_5_ITEMS` 1657, `_repr_since_2_4`);
  `reports/session_payload.py` `_values_row` (250-265) / restore (513) if segments must survive a record restore.
- Works for an MSPDI the operator saved from MS Project: ONLY IF MS Project's own XML writes assignment Types 1/2 for the task
  — UNVERIFIED (section 4). Where it writes none, the task must draw exactly as today (no blocks = no segments, never a guess).
- Primavera: LODESTAR takes no XER (intake.py:3, 30: .xlsx, .mpp, .xml only); Excel lists have no schedule (`OnePagerItem`
  defaults) -> unchanged if the new field defaults to "none".
- Risks: the product reader must NOT be changed to include ResourceUID<0 bookings for this (work_pieces is a CPM input:
  cpm.py:823-824/875) — that would move CPM numbers for 28+ tasks of this file (LAW 2, parity goldens). LODESTAR's reader is
  std-lib and separate, so the change can stay there. `_refuse_unread_assignments` docstring says it mirrors the product's
  refusals (1113-1114); reading MORE than the product reads breaks that "same as the product" frame — the lead must rule.
  Size: the XML is already the +7 % timephased form (MpxjToMspdi.java:95-97); parse cost of 4,689 extra blocks unmeasured.
### (c) Stop / Resume alone
- Can say: at most ONE gap per task, [Stop, Resume], only when Resume is later than the next working instant after Stop
  (needs the calendar: 6997's 02-07 17:00 -> 02-10 08:00 is a weekend, not a gap). It is the actual/remaining boundary, i.e. the
  gap at the progress line — usually at the status date.
- Cannot say: any gap INSIDE the actual work. On the operator's file it misses 6997's only gap (Nov 4 - Jan 3), 5543's only gap
  (Jan 13), and the first gap of 5541 and of 5540. 8 of MPXJ's 34 split tasks have a Stop->Resume gap at all.
- No converter change; works for any MSPDI with Stop/Resume (MS Project's own included: the elements are documented); XER/Excel
  unchanged. Verdict: cannot match "like MS Project does" on the operator's own four split bars (draws 2 of 7 gaps).
### (d1) Converter writes MPXJ's own `Task.getWorkSplits()` into a new sidecar (or into the views sidecar)
- Exact MPXJ answer (matches the screenshot to the day on 9 segments, PROBE.md step 2).
- Changes `tools/mpxj/MpxjToMspdi.java` AND `classes/MpxjToMspdi.class` (javac --release 17). FORCES: commit+push tools/mpxj
  first, then regenerate all NINE installers (`tools/installer/build_installers.py` `mpxj_ref()` 61-133 pins the last commit
  touching tools/mpxj; `build` 185-245 embeds `{{MPXJ_REF}}` and `{{MPXJ_MANIFEST}}`); `tests/installer/test_installers.py`
  `test_mpxj_manifest_covers_every_vendored_file_with_a_matching_hash` (263-276, x3 families) goes red until regenerated, and the
  pin/tree-equality test (~490-530) needs the pinned commit's tools/mpxj tree == HEAD's (SF_MPXJ_REF in a shallow clone).
  Every converter already installed in the field (older installers, LODESTAR found beside an old tools/mpxj) writes no sidecar ->
  must degrade to "draw as today".
- Bridge: `mpp_bridge._run_converter` must read `converted.xml.<sidecar>` too (today it returns the XML only); the product's
  `parse_mpp` reads sidecars already. Output-size cap and the private-folder cleanup cover the new file automatically (same dir).
- Does NOT work for an MSPDI the operator saved from MS Project (no converter runs) — LODESTAR would draw splits for .mpp and
  not for the same schedule saved as .xml: a visible inconsistency.
### (d2) Task-level TimephasedData Type 11 (% complete): not written by the converter on this file (0 task-level blocks); not a path.
### (d3) Run MPXJ on the MSPDI too (convert .xml through the bridge to reach getWorkSplits): the bridge refuses non-OLE2 input
  (`convert` 1497-1501) and MPXJ reading MSPDI sees only what the XML holds (same data as (b)) — no gain. UNVERIFIED whether MPXJ's
  MSPDI reader reconstructs splits from TimephasedData (not run).
- Pins checked: OLE2 refusal `mpp_bridge.convert` line 1497; class-file version test
  `tests/lodestar/test_lodestar_mpp_bridge.py:1529-1534` (`header[6:8] - 44 == MIN_JAVA == 17`) — a recompiled class must stay
  --release 17 or this goes red; `tests/lodestar/test_lodestar_mpp_bridge.py:3937` holds a table of classes the real converter
  throws (a converter change can add new ones).

## 6 TRAPS (for a builder)
1. The ResourceUID < 0 filter: both readers skip unassigned bookings (mspdi.py:1276, schedule_read.py:1119). On the operator's file
   ALL four split bars are unassigned. A segment reader that copies the product's loop finds NOTHING and a green test on a
   resource-assigned fixture would never notice.
2. Do not "fix" it in the PRODUCT: `Assignment.work_pieces` feeds the CPM (cpm.py:823-824, 875) and the Save .json
   (json_schedule.py:278, 596-604). Changing the product's filter or piece rule moves CPM dates/float (LAW 2, parity gate).
3. The product's `_timephased_pieces` is NOT MS Project's split rule: it merges across the Stop->Resume hole (5541, 5540: 2 pieces
   where MS Project draws 3). Reusing it for drawing reproduces 7 of 9 segments of the probe and silently loses the gap that
   crosses the status date.
4. A hole rule without the task's calendar over-reports (66 tasks vs MPXJ's 34 with a Mon-Fri rule): weekends, holidays and
   20 calendars in this file. A whole-day calendar rule gets 33; the 34th is UNVERIFIED (intraday hole? multi-booking task?).
5. Multi-booking tasks: a task's segments are the UNION over its bookings (2 of the 33 have >1 booking); MPXJ's task-level
   `getWorkSplits` semantics for several bookings are UNVERIFIED (no source, javap only).
6. Today's shading (`_done_part`, lodestar_schedule.py:794-835) is one span start->Stop; on 6997 it shades Nov 4 - Jan 3, where the
   file records ZERO work (Type-2 block with no Value). With segments, "done" must be the worked runs up to Stop, not the span.
7. `OnePagerItem` new field: Excel items must keep the default (draw as today); `session_payload._values_row` writes a positional
   row (11 cells, a 12th only with a done part, "byte for byte as LODESTAR 2.4.0") — a segments cell changes the record format,
   and restore (`session_payload.py:~490-515`) rebuilds items WITHOUT the schedule, so segments must travel in the record or be
   lost on restore. Exports (xlsx/pptx/pdf) gain split dates: same class of data as Start/Finish (LAW 1 local-only), but name it.
8. LODESTAR.pyz lockstep: any edit to `schedule_read.py`, `lodestar_schedule.py`, `onepager.py`, `session_payload.py` requires
   `python tools/lodestar/build_lodestar.py` (tests/lodestar/test_lodestar_pyz.py:142) and LODESTAR must run on Python 3.10.
9. Converter route (d1): tools/mpxj change -> SF_MPXJ_REF / nine installers / manifest tests; plus every field converter is old.
   And the .mpp vs saved-.xml inconsistency.
10. MS Project's own XML: whether it writes assignment Types 1/2 (and for -65535 bookings) is UNVERIFIED; an operator-saved .xml
   with no blocks must draw exactly as today, and that case needs its own fixture.
11. `MpxjToMspdi` CurrentDate = conversion clock (PROBE.md): irrelevant to splits but do not use CurrentDate as a status date.

Status: COMPLETE (mapper A, data layer). Map ends here.
