# POLARIS critical-path audit: fix list for Claude Code

**Repository:** `polittdj/Schedule-Manipulation-Analysis-Tool-Experiment`, `main` at `ad6bfeb` (v1.0.319, 2026-12-11).
**Audit date:** 2026-12-17. **Mode:** read-only. Nothing was pushed, branched, commented or opened on GitHub. Every fix below was applied only to a throwaway copy of `src/` and tested there.
**Files in this package:** this report; `tests/test_polaris_cp_audit.py` + `tests/pytest.ini` (the pass/fail evidence); `sandbox-fixes.patch` (the exact sandbox changes, against HEAD's `src/`).

## How Claude Code should use this report

1. Treat every finding as a claim to re-verify on the current `main` before changing code: run `tests/test_polaris_cp_audit.py` first and confirm the `finding` tests fail.
2. Follow the repo's own rules in `CLAUDE.md` (draft PR, ADR, version bump, QC-1/2/3, never commit CUI). One finding per PR.
3. Copy the test file into `tests/audit/` (or split it per finding), keep the `finding` tests as the red-first tests, apply the fix, and confirm they pass. The `open` tests are strict xfail: the fixing PR removes the marker.
4. The real-file tests need the operator's two `.mpp` files and two SSI exports (they are not in the repo, and they differ from the repo's own `Large Test File*.mpp` by hash). Point `POLARIS_AUDIT_DATA` at a folder holding `V1.mpp` (Large Test File, status 2025-02-07), `V2.mpp` (Large Test File2, status 2025-03-10), `V1_ssi.txt`, `V2_ssi.txt`. Without it those tests skip.

## Top findings

1. **F1 (high): the driving path includes tasks that do not drive.** `compute_driving_slack` marks any task with less than one working day of driving slack as DRIVING. SSI's Path 01 is exactly zero slack. On Version 2 POLARIS shows 63 path tasks where SSI shows 60: UIDs 906, 7406 and 7447 carry 100, 379 and 325 working minutes of slack. With the strict rule POLARIS matches SSI exactly on both versions (60/60 and 76/76).
2. **F2 (high): the version comparison reports the wrong finish movement, and F1 makes it report a false path change.** With a target UID, `compute_path_evolution` reports the project finish move (+204 days) instead of the target's (+930 calendar days for UID 152), and reports 1 task joined and 14 left where the truth is 0 joined and 16 left.
3. **F3 (high, omission): POLARIS cannot produce the CP Comparative Analysis.** No module computes CP volatility, path change ratio, near-critical bands against an endpoint, float-band distributions, driver attribution, or writes that report. Section 6 is the full specification. The driving-slack engine (after F1) already reproduces the report's path, near-critical and volatility numbers exactly, so the report can be built on it.
4. **F4 (medium): calendars with different hours on different weekdays are mis-measured, silently.** A Saturday of 7 hours is counted as 8. On Version 2 this puts UID 1549 8 calendar days early (2025-03-06 11:48 for MS Project's 2025-03-14 09:48).
5. **F5 (medium): printed dates for instants are wrong.** Milestones and completed tasks print the end-of-day spelling of their offset (Fri 17:00) where MS Project stores the next working morning (Mon 08:00), including completed milestones whose recorded actual is Monday. Fixed in the sandbox with a display helper: stored-date reproduction rises from 96.2% to 98.5% (V1) and 92.7% to 94.3% (V2).
6. **F6 (medium, XER only): Primavera level-of-effort activities are scheduled as ordinary activities.** A stale LOE duration extends the project finish and puts the LOE on the critical path.

Already recorded by the repo's own 2026-09-23 audit and **re-confirmed still open at HEAD on the operator's files** (Section 4): unassigned-placeholder work splits, including started tasks (V1 UID 6565 finishes 35 working days early); the booking leveling delay on V2 UID 5307 (89 downstream tasks wrong); elapsed link lags read as working time; ALAP collapsed to ASAP; and the printed project finish one day early.

## 1. Scope, sources and method

**Code read:** `engine/cpm.py` (3,322 lines: structure, link bounds, constraints, progress rules, output contract), `engine/driving_slack.py`, `engine/driving_path.py`, `engine/path_evolution.py`, `engine/path_trace.py`, `model/{task,relationship,calendar,schedule}.py`, `importers/mspdi.py` (calendars, links, lags, constraints), `importers/mpp_mpxj.py` (the `.mpp` route: MPXJ 16.2.0 converts to MSPDI, then `parse_mspdi`), `importers/xer.py` (LOE, constraints), plus `docs/STATE/AUDIT-2026-09-23-*` and `tests/audit/*` to separate known defects from new ones.

**Inputs:** the operator's two uploaded `.mpp` files (V1 = Large Test File, 2,126 tasks / 2,702 links, status 2025-02-07; V2 = Large Test File2, 2,125 / 2,698, status 2025-03-10), both read through POLARIS's own `parse_mpp` with the bundled MPXJ converter; the two SSI Directional Path exports for UID 152 (V1 76 rows, V2 60 rows); the delivered `CP_Comparative_Analysis_UID152.docx` and `CP_UID152_Analysis_Data.xlsx`.

**Oracles, in order of authority:** MS Project's stored dates, slack and Critical flags in the files; SSI's exports; the repo's own committed SSI goldens (`tests/fixtures/golden/ssi_*`); hand arithmetic on synthetic schedules for cases the files lack; the independent engine behind the UID 152 report (used only as a cross-check, see Section 5).

**Not done, and why:** the web layer, exports and the repo tests that import `fastapi` were not run (the package is not installed here and installing a project dependency needed the operator's say-so). MS Project itself was not available, so behaviour that only MS Project can settle is marked as such.

## 2. Findings with proven fixes

### F1. Driving-path membership uses "under one working day" instead of zero driving slack

- **Where:** `src/schedule_forensics/engine/driving_slack.py:159` (`_classify`: `if whole_days <= 0: return PathTier.DRIVING`) and `:396` (`on_driving_path=_whole_days(slack, per_day) <= 0`). Every consumer inherits it: `driving_path()`, `driving_path_between()` (`engine/driving_path.py`), `_target_path_set()` (`engine/path_evolution.py:365`), the /path page, the tiers, and the evolution page.
- **What is wrong:** a task with 1 to 479 working minutes of driving slack is labelled DRIVING and put on the driving path. SSI's Path 01, which is what the operator's reports and the repo's own goldens treat as the driving path, is zero (or negative) slack only; sub-day slack goes to Path 02 or 03.
- **Evidence:**
  - V2, focus UID 152: POLARIS path 63, SSI 60. The extras are UID 906 (100 min), 7406 (379 min) and 7447 (325 min), which are exactly the three near-critical tasks the UID 152 report lists at 0.21, 0.79 and 0.68 working days.
  - V1: POLARIS 76 = SSI 76 (no sub-day ties there).
  - The repo's own SSI goldens say the same: `tests/fixtures/golden/ssi_hardfile_uid155/case.json` (`_note`: "Path 01 is the strict 0-day driving path ... SSI puts those [sub-day] in Path 02/03") and `ssi_uid152_leveled/case.json` (UID 7405 at 0.3604 d is in SSI's Path 02, not Path 01).
  - The existing test `tests/engine/test_driving_slack.py:272` `test_subday_slack_is_driving_like_ssi_displays_it` pins the wrong rule. Its premise ("a real file read 4 driving tasks where SSI showed ~66") was a date-basis problem fixed separately (ADR-0116/0117/0118: stored dates, segment-aware offsets, successor calendar). With those fixes the strict rule matches SSI exactly.
- **Failing tests on HEAD:** `test_f1_sub_day_slack_is_not_on_the_driving_path`, `test_f1_real_driving_path_equals_the_ssi_export[V2-60]`, `test_f1_f2_real_path_change_and_endpoint_move`.
- **Fix (proven in the sandbox):**

  ```python
  # engine/driving_slack.py, _classify
  if slack_minutes <= 0:
      return PathTier.DRIVING
  whole_days = _whole_days(slack_minutes, minutes_per_day)
  if whole_days <= secondary_max_days:      # a positive sub-day slack lands here (SECONDARY)
      return PathTier.SECONDARY
  ...
  # compute_driving_slack, building each result
  on_driving_path=slack <= 0,
  ```

  Update the `PathTier.DRIVING` docstring and the module docstring ("< 1 working day") to "zero or negative driving slack (SSI Path 01)". Rewrite `test_subday_slack_is_driving_like_ssi_displays_it` and `tests/engine/test_driving_slack_daygrid.py::test_ragged_span_chain_stays_on_the_driving_path` to assert the opposite: a task with positive sub-day slack is SECONDARY. Keep the day display as it is (whole days floored); only membership and tier change.
- **Passing tests after the fix:** the three tests above, and `test_report_metrics_reproduce_the_uid152_comparative_analysis` (path 76/60, near-critical 38/45, 13/11 in 10-20 wd, volatility 21.1%, all equal to the report).
- **Risk:** any page that counts DRIVING tasks will show fewer. On a file whose stored dates are ragged to the minute, a chain could show 1-2 minutes of slack where SSI shows 0. On the operator's files the strict rule matched 136 of 136 SSI rows with no tolerance. If a tolerance is ever needed, make it at most 1 working minute and pin it with a test, never a whole day.

### F2. Path evolution with a target reports the project finish, not the target's

- **Where:** `src/schedule_forensics/engine/path_evolution.py:422` (`finish = offset_to_datetime(sch.project_start, cpm.project_finish, ...)`) and `:440` (`finish_delta = ...`). `CriticalSnapshot` has no field for the target's own finish.
- **What is wrong:** when `target_uid` is given, the path is the target's driving path, but the "finish" and "finish moved by" are the whole project's CPM finish. For an endpoint analysis the headline is the endpoint's forecast. It also inherits CPM-001 (the axis date prints a day early: V1 prints 2028-09-28 where the file stores 2028-09-29 08:00).
- **Evidence (V1 → V2, target 152):** POLARIS `finish_delta_days = 204`; UID 152's stored finish moves from 2026-10-02 12:00 to 2029-04-19 10:06, which is +930 calendar days. With F1 unfixed, the same call reports entered = {7447} and 14 left; the truth (and the UID 152 report) is 0 entered and 16 left.
- **Failing tests on HEAD:** `test_f2_path_evolution_reports_the_target_finish_move_not_the_project_finish`, `test_f1_f2_real_path_change_and_endpoint_move`.
- **Fix (proven in the sandbox; additive, the existing fields keep their meaning):** add `target_finish: str | None` and `target_finish_delta_days: int | None` to `CriticalSnapshot`. Compute the target's finish as its stored `finish` when present (what MS Project and SSI show), else the CPM `early_finish_wall`, else the axis date. The delta is the calendar-date difference from the prior version. Show it on /evolution beside the project finish whenever a target is set. The exact code is in `sandbox-fixes.patch`.
- **Passing tests after the fix:** both tests above (delta 7 on the synthetic pair, 930 on the real pair; entered 0, left 16 once F1 is in).

### F3. Omission: no CP Comparative Analysis report, and no volatility or attribution metrics

- **Where:** nothing in `engine/` computes CP volatility (`grep -ri volatil engine` finds only a docstring), path change ratio, endpoint-relative near-critical bands or a float-band histogram, and nothing in `reports/` writes a comparative endpoint report.
- **What to build:** a new `engine/cp_comparative.py` (pure computation, cited to file + UID, like the rest of the engine) and a `reports/cp_comparative_docx.py` + `reports/cp_comparative_xlsx.py` that write the report and workbook exactly as specified in Section 6.
- **What already works (verified):** after F1, `compute_driving_slack(schedule, 152)` reproduces the report's numbers on both files: 783 tasks feeding UID 152 in each version; path 76 and 60; near-critical (0 < RF ≤ 10 wd) 38 and 45; 10 < RF ≤ 20 wd 13 and 11; 16 left, 0 joined; volatility 21.1%. Float bins for V2 match exactly [60, 25, 20, 11, 17, 302]; V1 gives [76, 28, 10, 13, 32, 294] where the report shows [76, 29, 9, 13, 33, 293] (see Section 5, not a POLARIS defect).
- **Acceptance test:** `test_report_metrics_reproduce_the_uid152_comparative_analysis` (passes now on the engine numbers; the report generator must print these same values).

### F4. Calendars: one day length for every working weekday

- **Where:** `src/schedule_forensics/importers/mspdi.py:575-667` (`_parse_calendar`: collects each weekday's total, keeps only `dominant_day_minutes(day_totals)` at `:650` and that total's segment layout at `:653`); `src/schedule_forensics/model/calendar.py:31` and `:53` (one `working_minutes_per_day`, one `day_segments` for the whole calendar). The `.mpp` route goes through the same parser.
- **What is wrong:** a calendar whose weekdays have different hours (Saturday 08:00-15:00 beside Mon-Fri 08:00-12:00/13:00-17:00; a 4x10 week with a short Friday; a half-day Friday) is modelled as the dominant day on every working weekday. No import note says so. (The repo's audit recorded the related case of a working *exception's* own hours, F1-IMP-H3; the weekday pattern itself is not recorded.)
- **Evidence:**
  - V2 UID 1549 (moved to "Overtime Schedule Calendar " in V2; Mon-Fri 8 h, Saturday 7 h): duration 152,338 working minutes. Measured on POLARIS's calendar, MS Project's stored span reads 155,578 minutes, 3,240 too many (54 Saturdays × 60 minutes). POLARIS finishes it 2025-03-06 11:48; MS Project stores 2025-03-14 09:48. Total float 218,504 against the stored 210,764.
  - Synthetic: 48 h on that calendar from Mon 2027-01-04 08:00 must finish Mon 2027-01-11 09:00 (40 h Mon-Fri, 7 h Saturday, 1 h Monday). POLARIS finishes it Sat 2027-01-09 17:00. `import_notes` is empty.
- **Failing tests on HEAD:** `test_f4_interim_unequal_weekday_hours_are_disclosed` (proven fix); `test_f4_a_seven_hour_saturday_is_counted_as_seven_hours` and `test_f4_real_uid1549_finish` (strict xfail: full fix not built).
- **Interim fix (proven in the sandbox):** `_unequal_weekday_notes(root)` in `importers/mspdi.py` adds an import note naming each calendar whose working weekdays declare different hour layouts. The note says dates and float on tasks using that calendar can be off on the shorter or longer days. See the patch.
- **Full fix (specified, not built here):**
  1. `model/calendar.py`: add `weekday_segments: tuple[tuple[int, tuple[tuple[int, int], ...]], ...]` (weekday → blocks). Keep `working_minutes_per_day` as the file's declared minutes-per-day (display only) and `day_segments` as a derived default for old JSON saves. Bump `SCHEMA_VERSION` and the JSON writer/reader.
  2. `importers/mspdi.py`: store every working weekday's own blocks, not only the dominant one.
  3. `engine/cpm.py`: make `_Ruler`, `_count_working_days_r`, `_advance_working_days_r`, `offset_to_datetime`, `datetime_to_offset` and the wall helpers (`_advance_wall`, `_retreat_wall`, `_snap_to_working`) read the day's own blocks. The integer working-minute axis stays, but a "working day" is no longer a constant 480. Count cumulative minutes per day, as the UID 152 oracle's `Cal.cum/start/finish` does with one segment list per calendar.
  4. Re-run the whole parity gate: the committed corpus has 0 such calendars per the repo's census, so goldens should not move. The operator's V2 file is the witness.

### F5. Printed instants: milestones and completed tasks print the wrong spelling

- **Where:** rendering contract `TaskTiming.*_wall or offset_to_datetime / span_start_datetime` (`engine/cpm.py:614-718`), used by every page and export that prints a task date. A zero-duration task's offset at a day boundary is always spelled at the end of the previous working day.
- **What is wrong:**
  - A completed milestone prints the end-of-day form of its offset instead of its recorded actual. V1/V2 UID 1248 is recorded at Mon 2023-08-07 08:00 and prints Fri 2023-08-04 17:00; 23 completed tasks per file print off their recorded dates.
  - A milestone held by a Start-No-Earlier-Than or Must-Start-On at 08:00 prints 17:00 the evening before (V1 UIDs 3734, 6077, 155, 7184, 7547 and the MSO UID 7550). This overlaps the repo's known A0923-CPM-027.
  - A milestone on its own calendar driven by a predecessor's 17:00 finish prints 08:00 the next morning (V1 UIDs 5214, 5218, 5222, 5294).
- **Why it matters for CP reporting:** the Comparative Analysis prints start/finish to the minute for every path task (Appendices A/B) and compares them to SSI. Friday 17:00 versus Monday 08:00 is a different date in every table.
- **Failing tests on HEAD:** `test_f5_completed_milestone_prints_its_recorded_actual`, `test_f5_snet_milestone_prints_its_constraint_instant`, `test_f5_real_completed_tasks_print_their_recorded_dates[V1|V2]`.
- **Fix (proven in the sandbox):** `engine/cpm.py::display_dates(schedule, result) -> {uid: (start, finish)}`, used by every place that prints a task date. Rules, in order:
  1. A completed task with both actuals prints its actuals.
  2. Otherwise, a task with wall instants prints its walls.
  3. A zero-duration task prints the latest clock instant among its binding drivers: a start-type constraint date, its own actual start, a lag-0 FS/FF predecessor's printed finish, or a lag-0 SS/SF predecessor's printed start. A driver binds when its offset (`datetime_to_offset`) equals the task's early start. This is MS Project's rule (keep the driving instant; on a tie the later spelling wins), the same rule as root cause 6 of the UID 152 report.
  4. Otherwise, the existing axis spellings.

  The offsets are not touched, so no float moves.
- **Measured effect (sandbox, every non-summary task, start and finish to the minute vs the file):** V1 1,657/1,723 (96.2%) → 1,698/1,723 (98.5%); zero-duration mismatches 39 → 2; completed 23 → 0. V2 1,597/1,722 (92.7%) → 1,623/1,722 (94.3%); zero-duration 33 → 11; completed 23 → 0. The remaining mismatches are Section 4's known causes and their propagation.
- **Follow-up:** when the remaining instants are fixed, route `path_evolution._early_finish_dates`, the /path grid and the exports through `display_dates`, and print the project finish from the driving task's displayed finish (this also closes A0923-CPM-001).

### F6. XER level-of-effort activities are scheduled as ordinary activities

- **Where:** `src/schedule_forensics/importers/xer.py:685` sets `is_level_of_effort=task_type == "TT_LOE"`, and nothing in `engine/cpm.py` reads it (`_scheduled_tasks`, `:311`, keeps LOE in the network with its stored duration).
- **What is wrong:** in Primavera an LOE's dates come from its start predecessor and finish successor, it never drives another activity, and it is never on the longest path. POLARIS gives it its own duration, so a stale LOE duration extends the project finish and the LOE shows critical with zero float.
- **Evidence (synthetic, hand arithmetic):** A 5 d → C 5 d; L (LOE, stored 20 d) with A SS→L and C FF→L. Expected: project finish 10 d, L not critical. POLARIS: project finish 20 d, L on the critical path.
- **Test:** `test_f6_level_of_effort_never_extends_the_project_or_goes_critical` (strict xfail).
- **Fix (specified, not built):** in `compute_cpm`, schedule LOE activities after the forward pass. ES is the latest start-type bound from its predecessors and EF is the latest finish-type bound (FF/SF) from them. Use its duration only when nothing bounds the finish. Exclude LOE from `project_finish`, from `critical_path` and from every successor's bound (an LOE's outgoing links never drive). Report LOE UIDs on a new `CPMResult.loe_derived`. Re-run the XER tests and the DCMA metrics that exclude LOE.

## 3. Coverage: scheduling cases and what tests exist

Census of the two operator files (POLARIS import):

| Case | V1 | V2 | Test here | HEAD result |
|---|---|---|---|---|
| FS / SS / FF links | 2,568 / 75 / 59 | 2,565 / 74 / 59 | `test_link_types` | pass |
| SF links | 0 | 0 | `test_sf_link_bounds_the_successor_finish_by_the_predecessor_start` (synthetic) | pass |
| Leads (negative lag) | 1 | 1 | `test_link_types[FS -1d]` | pass |
| Positive lags | 11 | 11 | `test_link_types[SS+1d]` | pass |
| Elapsed lag (LagFormat 4/6/8/10/12/20) | 0 | 0 | `test_known_imp006_an_elapsed_lag_is_wall_clock_time` (MSPDI) | **fails** (known IMP-006: FS+2ed read as 6 working days) |
| Percent lag | 0 | 0 | none built (repo has IMP-008 artifact-gated) | n/a |
| SNET / FNET / MSO | 84 / 1 / 1 | 0 | `test_mso_later_than_logic_holds_the_task_at_its_date`, `test_mso_violated_by_logic_shows_negative_float_on_the_pinned_task`, F5 SNET milestone | pass (dates); F5 print fails |
| SNLT / FNLT / MFO | 0 | 0 | not pinned: the semantics under HonorConstraints=1 need one MS Project run (repo ASK-12, A0923-CPM-009) | n/a |
| ALAP | 0 | 0 | known A0923-IMP-007 (collapsed to ASAP, no note) | known open |
| Deadline | 1 | 1 | `test_deadline_before_the_early_finish_drives_negative_float` | pass |
| Out-of-sequence progress | 0 FS links | 2 FS links | `test_out_of_sequence_started_task_resumes_after_its_predecessor` | pass |
| In-progress tasks (Resume/Stop) | 108 | 92 | real-file census (Section 4) | split subset fails (known CPM-002) |
| Leveling delay | 0 | 12 | real-file census | pass except UID 5307 (known CPM-029) |
| Task calendars in use | 3 | 4 | real-file census, F4 | V2 UID 1549 fails (F4) |
| Different hours per weekday | none | Overtime Schedule Calendar | F4 tests | **fails** |
| Manually scheduled | 1 | 1 | known CPM-049 (started manual task) | not exercised by these files |
| Summary-task logic | 0 links | 0 links | known CPM-030/032/045 | not exercised |
| Inactive tasks | 0 | 0 | engine drops them (ADR-0128) | by design |
| LOE (XER) | n/a | n/a | F6 | **fails** |
| Tied parallel driving branches | yes (V1) | no | `test_tied_parallel_branches_both_stay_on_the_driving_path`, real V1 76/76 | pass |
| Project options | HonorConstraints 1, CriticalSlackLimit 0, MultipleCriticalPaths 0, SplitsInProgressTasks 1, ScheduleFromStart 1 | same | known A0923-CPM-048..051: none are read; all at default here | latent |

## 4. Known defects re-confirmed open at HEAD on these files

These are in the repo's own register (`docs/STATE/AUDIT-2026-09-23-*`). "Re-confirmed" means I reproduced the effect on the operator's files at `ad6bfeb`, not only read it.

| Id | Effect on the operator's files (measured here) | Repo unit |
|---|---|---|
| A0923-CPM-002, placeholder splits | V1 UID 6565 (76%, no resources) finishes 2025-03-11 17:00 vs stored 2025-04-30 17:00, 35 working days early; UID 7262 3 wd early; UIDs 5669, 7260 and 5376 off in both files; 17 V1 tasks inherit the error. The repo's planned fix (U23) covers **unstarted** tasks only and calls the started subset "UNVERIFIED how". | U23 |
| A0923-CPM-029, a booking's leveling delay longer than the task | V2 UID 5307 finishes 2026-05-21 14:18 vs stored 2026-05-22 15:08:12; 89 downstream V2 tasks wrong (e.g. 6880/6881/168, 1,490 minutes early). | U47 |
| A0923-IMP-006, elapsed lag | Synthetic MSPDI FS+2ed: successor 6 working days late. No elapsed lag in these files. | U29 |
| A0923-IMP-007, ALAP | Documented collapse with no note; none in these files. | U31 |
| A0923-CPM-001, project finish printed a day early | V1 path evolution prints 2028-09-28 where the file stores 2028-09-29 08:00. | U22 |
| A0923-CPM-048..051, options never read | All five options at default in both files, so no effect here. | per register |

**How the started subset of CPM-002 can be solved (from the UID 152 engine, `cp-analysis-uid152/engine/cpm2.py`; it reproduces 1,723/1,723 and 1,722/1,722 stored dates on these files):**

1. Read the task's work-split pattern: MPXJ `Task.getWorkSplits()`, or the Type-1 timephased blocks of every assignment including the ResourceUID −65535 placeholder. Convert it to a list of (work, gap) pairs in task-calendar working minutes. Snap a last split end that is 1 second short of the assignment finish.
2. For a started, not finished task, lay the full pattern from `actual_start`. That gives the stored finish when nothing pushes.
3. Compute the push on the remaining work: for each predecessor link, start-type links (FS/SS) measure the reference against `Resume`, and finish-type links (FF/SF) measure it against the bar end. If the largest push is positive, move the finish by it.
4. Unstarted tasks lay the pattern from the logic start (a bar span equal to the sum of work and gaps, not the Duration). An FF/FNET bound subtracts the full bar span.
5. Leveling delay is elapsed time added to the logic-driven start, then rolled to working time.
6. A task with no work keeps the exact driving instant; a task with work rolls to the next working minute.

The repo's v1 sketch of U23 broke 5 SSI SRA parity pins because the SRA's remaining-duration override re-applied consumed gaps. Applying rule 3 (the push is measured against Resume, and the pattern is consumed from the actual start) avoids re-applying them. Prove it against those pins before merging.

## 5. Open question: relative float off the driving path

Path membership and path dates agree exactly between POLARIS (after F1), SSI and the UID 152 engine. Away from the path, POLARIS and the UID 152 engine disagree on relative float for 37 incomplete V1 tasks and 34 V2 tasks, for two reasons:

- **Cross-calendar links** (e.g. UID 5344 and 5264 on "ZIN Project Calendar" feeding Dynetics Standard tasks: 149.5 vs 144.5 wd). POLARIS measures each link's free float on the successor's calendar (ADR-0118, validated 783/783 against SSI's all-dependencies export on the repo's Leveled file). The UID 152 engine expressed float on the task's own calendar.
- **SS links from an in-progress predecessor** (V1 UID 5535, 83%: UID 152 engine 24 wd, POLARIS 79 wd).

No SSI value exists for these tasks in the provided exports, so neither side is proven. This is why the report's Figure 5 V1 bins differ from POLARIS by one task in two pairs of bands. **Recommendation:** ask the operator for SSI "Get all dependencies" exports for UID 152 on both files, add them as goldens, and pin the rule both ways. Until then, POLARIS's successor-calendar rule is the better-supported one.

## 6. Specification: the CP Comparative Analysis report POLARIS must deliver

Reproduce `CP_Comparative_Analysis_UID152.docx` and its workbook. Every number comes from the engine and is cited (file + UID + task name, as POLARIS already does). Version 1 is the earlier status date. All dates print as the file records them (local time); durations print in working days of the file's minutes-per-day (480 here).

### 6.1 Page and type

- US Letter portrait, 0.9 in margins, no header or footer text. Body font Calibri 10.5 pt.
- Title "Critical Path Comparative Analysis": Calibri 24 pt, bold, colour #1F3A5F.
- Subtitle "Endpoint: Unique ID {uid}  |  {project title}": 14 pt, colour #555555.
- Headings use Word styles Heading 1 / Heading 2; lists use List Bullet; tables use Table Grid with the header row shaded #1F3A5F (white text).
- Date formats: tables "Mon DD, YYYY HH:MM" (e.g. "Oct 02, 2026 12:00"); path tables "Mon DD, YYYY" where the report shows only the day; prose "Oct 2, 2026". Durations 2 decimals; percentages 1 decimal.

### 6.2 Front matter (before Section 1)

- **Table 0 (8×3): Item | Version 1 (earlier) | Version 2 (later).** Rows: Source file; Project title (file property); Status date; Revision number (file property); Last saved (file property); Tasks (incl. summaries) / links; Project finish (stored).
- **Report line:** "Report date: {date}. All dates are as recorded in the schedule files (schedule local time). Durations are in working days of {h} hours ({mpd} minutes per day, per the files' project settings)."

### 6.3 Section 1, Executive Summary

1. **Finish movement paragraph:** endpoint forecast finish V1 → V2, slip in calendar days and working days (on the endpoint's calendar, named), and the days between status dates.
2. **Path volatility paragraph:** path sizes V1/V2, "matching the SSI Tools directional path exports task for task" (only when the check passes), shared/left/joined counts, CP Volatility (membership) %, path change ratio %. Then one bullet describing *how* the path changed: narrowed, moved or widened; tied parallel branches named by their first and last UID; side links named.
3. **Biggest drivers paragraph** with one bullet per attribution step (Section 5 of the report), "+N days: {what changed}", the residual as the last bullet, and the note on sequential attribution.
4. **Schedule integrity paragraph** with one bullet per observation of Section 7 that has High or Medium effect.
5. **Figure 1** (waterfall, 6.6 × 2.88 in).
6. **Key metrics table (Table 1, 11×4): Metric | Version 1 | Version 2 | Change.** Rows: endpoint forecast finish (change "+X cd / +Y wd"); endpoint stored total slack (change "to project finish"); driving path length (tasks); tasks with zero relative float to the endpoint (= driving path, incl. tied branches); near-critical tasks (0 < RF ≤ 10 wd); tasks feeding the endpoint (all logic ancestors); Critical Path Volatility (membership) (Change column only); path change ratio (Change column only); independent recalculation matches stored dates ("n/N (p%)" each version, change "all tasks, to the second"); driving path matches SSI Tools export ("n/n / all", change "exact, both versions"). The last two rows appear only when SSI exports were loaded; otherwise print "not checked".

### 6.4 Section 2, Sources, Version Order and Method

Paragraphs, in order:

- **Version order:** by status date, cross-checked against the revision counter and last-saved. Flag when last-saved contradicts the order.
- **Data extracted:** list of the fields read.
- **Independent recalculation:** with bullets for completed, in-progress, split bars, not-started, link evaluation (lag calendar), relative float method, and driving-path trace rule (every zero-slack predecessor; tied branches kept; stops at completed tasks).
- **Validation:** recalculation versus stored dates, and the trace versus SSI.
- **Definitions:** with bullets: driving path; near-critical (0 < RF ≤ 10 wd); CP volatility = 1 − |P1∩P2| / |P1∪P2|; path change ratio = share of V2 path tasks that are new to the path, or whose original duration, % complete or predecessor set differs from V1.
- **Limitations.**

POLARIS must print the method it actually used. Where it relies on stored dates, as `compute_driving_slack` does, say so.

### 6.5 Section 3, Endpoint

- **Table 2 (10×3): Field | Version 1 | Version 2.** Rows: ID / WBS; Name; Type (milestone/task, auto/manual, active); Forecast finish (stored and recalculated); Baseline finish; Variance to baseline (calendar days); Stored total slack / critical flag; Only predecessor(s) (UID, type, lag); Constraint / deadline.
- Then one sentence: the endpoint exists, is active and is not a summary in both versions (or stop with a clear refusal naming which check failed), and whether its own definition and predecessors changed.

### 6.6 Section 4, Critical Path Volatility and Changes

- **Figure 4** (membership bar, 5.2 × 2.08 in).
- **"Where the path changed"** paragraph: joined/left counts; tied branches by UID range and task count; side links; whether any logic link between these tasks changed. The cause must be classified as duration/date change versus re-wiring, from a link diff.
- **Figures 3 and 2** (alignment network 6.8 × 1.88 in; side-by-side Gantt 6.8 × 4.82 in), then a sentence on Figure 2.
- **Heading 2 "Tasks that left and joined the path". Table 3: Change | UID | V2 ID | Name | V1 dur (d) | V2 dur (d) | RF in other version (wd)**, one row per left/joined task. Then a note sentence.
- **Heading 2 "Changes on tasks that stayed on the path".** Figure 6 (dumbbell, 5.6 × 5.23 in), then **Table 4: UID | V1 dur | V2 dur | Δ dur | % (V1/V2) | V1 start | V2 start | Logic ("same"/"changed")**, one row per shared path task in V2 path order. Then a summary sentence counting duration changes and predecessor-set changes.

### 6.7 Section 5, What Moved the Endpoint: Driver Attribution

- Method paragraph. The loop is:
  1. Recalculate V2 and find the first task of the endpoint's driving path.
  2. If that task's progress or duration fields differ materially from V1 (changed % complete; actual dates; a Resume moved beyond the status-date roll-forward; duration change over 25% and over 5 days), restore those fields to V1's values. Where a restored Resume falls before V2's status date, roll it to the status date.
  3. Recalculate, record the endpoint finish and the new path start.
  4. Stop when the path starts at a task with no material change.
- **Table 5: Step | Finish change | {endpoint} finish | Path then starts at.** The first row is "Version 2 as recorded"; the last is "Version 1 as recorded" with the residual.
- Two paragraphs: the residual, and "Why this matters" (layered drivers).
- A sensitivity note.

This needs a CPM that reproduces MS Project. Until Section 4's split causes are fixed, POLARIS must print a warning naming how many tasks its recalculation does not reproduce.

### 6.8 Section 6, Near-Critical Paths and Float Erosion

- **Figure 5** (grouped bars, 5.8 × 2.63 in), then a paragraph with the 0-10 and 10-20 counts per version.
- **Heading 2 "Version 1 near-critical tasks (0 < relative float ≤ 10 working days)". Table 6: UID | ID | Name | Start | Finish | Dur (d) | % | RF (wd)**, sorted by RF then start.
- Same for Version 2 (Table 7).
- **Heading 2 "Largest float erosion (tasks feeding UID {n} in both versions)". Table 8: UID | Name | RF V1 (wd) | RF V2 (wd) | Change (wd)**, the 15 most negative changes. Then a note sentence.

### 6.9 Section 7, Logic, Constraint and Data-Integrity Observations

Intro sentence, then **Table 9: Observation | Version 2 | Version 1 | Effect on {endpoint}** (High/Medium/Low/Information plus a short reason). Rows, each computed:

- actual dates after the status date;
- Resume dates moved far beyond the status date;
- duration inflation with % complete reversal;
- bulk duration changes (count changed of not-started tasks in both, median and mean change, count of durations not whole hours);
- % complete decreased;
- actuals removed;
- actual starts moved earlier;
- constraints (by type; removed; how many fed the endpoint);
- not-started work scheduled before the status date;
- logic changes (deleted-and-bridged tasks; links removed; new open ends);
- calendar changes;
- open ends (no predecessor / no successor);
- baselines and task names (difference counts).

Most of these already exist in `engine/manipulation.py`; reuse them and cite their findings.

### 6.10 Section 8, Validation

- **Background paragraph:** how many stored dates the recalculation reproduces.
- **Heading 2 "Root causes of the earlier date differences". Table 10: Root cause and fix | V1 tasks | V2 tasks** with a Total row. POLARIS fills this from its own disclosures (`CPMResult.split_driven`, `leveling_driven`, `booking_span_driven`, `date_driven`, and so on) plus a "not reproduced, cause unknown" row.
- **Heading 2 "Automated tests":** what was run and the result.
- **Heading 2 "Match against SSI Tools directional path exports". Table 11: Check | Version 1 | Version 2**, rows: tasks in SSI export; tasks on traced driving path; in SSI but not traced / traced but not in SSI; start and finish equal (to the minute); relative float on every path task.
- A closing paragraph.

### 6.11 Appendices

- **Appendix A**, "Version 1 Driving Path to UID {n}". Intro sentence, then **Table 12: UID | ID | Task name | Start | Finish | Duration (d) | % complete | RF (wd)**, in chronological order (start, then finish). Rows not on the other version's path are shaded. Dates as "Nov 01, 2024 08:00".
- **Appendix B**, the same for Version 2 (Table 13).
- **Appendix C**, a paragraph listing the workbook's contents.

### 6.12 Figures (matplotlib-style, white background, light grey grid, colours V1/left = #F37430 orange, V2/joined = #2A7DE1 blue, shared = #9B9B9B grey, endpoint total bar = #666666)

1. **Figure 1. "Movement of the UID {n} forecast finish, V1 → V2 (calendar days)":** waterfall.
   - First bar: the V1 forecast label at 0.
   - Then the residual (blue), then each attribution step (orange) in reverse attribution order, each labelled "+N d" with a two-line category label (what changed, old → new).
   - Final grey total bar labelled "+total d" in bold.
   - Y axis: "Calendar days later than V1 forecast".
2. **Figure 2. "Driving path to UID {n}, side by side (same time scale)":** two Gantt panels titled "V1 driving path (status D Mon YYYY)" / "V2 …".
   - Y axis "Unique ID (path order)"; shared x axis in years.
   - Dashed vertical "status date" line.
   - Bars grey if on both paths, orange if V1 only, blue if V2 only; milestones as black diamonds.
   - Legend below.
3. **Figure 3. "Path alignment network: where the V2 path diverges from and rejoins the V1 path (start → UID {n})":** two horizontal rows of dots (V1 path, V2 path) in path order.
   - Grey dots for shared tasks (joined by vertical lines), orange for V1-only, blue for V2-only.
   - UID labels on the divergence and rejoin points, the first task and the endpoint.
4. **Figure 4. "Path membership change":** one stacked horizontal bar: Left (V1 only, orange) | Stayed (grey) | Joined (V2 only, blue), counts in white bold. X axis "Unique tasks on either path".
5. **Figure 5. "Float distribution of incomplete tasks that feed UID {n}":** grouped bars V1/V2 over the bins 0 (driving), 0–5, 5–10, 10–20, 20–60, >60 working days (right-closed). Counts above the bars. X axis "Relative float to UID {n} (working days)"; Y axis "Incomplete tasks".
6. **Figure 6. "Duration change on tasks that stayed on the path":** a dumbbell per shared path task (V2 path order, top to bottom), orange V1 and blue V2 dots joined by a grey line. X axis "Original duration (working days)".

Document order of the figures as delivered: 1, 4, 3, 2, 6, 5. Keep that order and those numbers if exact reproduction is the goal. Otherwise renumber them in order of appearance (recommended; ask the operator).

### 6.13 Workbook (`CP_{endpoint}_Analysis_Data.xlsx`), one sheet each

1. **V1 driving path** and **V2 driving path:** UID, ID, Name, WBS, Calc start, Calc finish, Stored start, Stored finish, Dur (d), Rem dur (d), % complete, Relative float (wd), Driver, On driving path, Stored critical, Stored total slack, Calc = stored, Complete.
2. **V1 all feeders of {n}** and **V2 all feeders of {n}:** same columns, every logic ancestor.
3. **Path membership:** UID, Status (Both / V1 only / V2 only).
4. **Shared path changes:** uid, name, durA, durB, pctA, pctB, startA, startB, finA, finB, predsA, predsB.
5. **Attribution steps:** finish, start, start_driver, pathlen, fix.
6. **Integrity observations:** Observation, Detail.
7. **V1 SSI comparison** and **V2 SSI comparison:** UID, Task name, SSI start, SSI finish, SSI driving slack, Engine start, Engine finish, Engine relative float (wd), Result.
8. **Root causes by task:** Version, UID, Task name, Primary cause, All causes found.
9. **Test results:** one line per test output line, with JVM noise stripped.

### 6.14 Inputs, guards and refusals

- Inputs: two versions plus an endpoint UID; optional SSI exports per version.
- Refuse with a named reason when the endpoint is missing, a summary or inactive in either version, or has no predecessors.
- Order versions by status date and print the order evidence.
- Where SSI exports are absent, drop the SSI rows and say "not checked" rather than "match".
- CUI: the report carries task names, so it inherits the tool's CUI marking (ADR-0568 prints the marking on every page).

## 7. Test results

Run: `POLARIS_SRC=<src> POLARIS_AUDIT_DATA=<data> SF_MPXJ_HOME=<mpxj> python -m pytest tests/test_polaris_cp_audit.py -v`

| Tree | Result |
|---|---|
| HEAD `ad6bfeb` | 9 failed (every `finding` test), 12 passed (`coverage`), 4 xfailed (`open`) |
| Sandbox with `sandbox-fixes.patch` | 21 passed, 4 xfailed |

**Repo's own suite, run without the `fastapi` modules** (`tests/engine tests/importers tests/model tests/parity`; 7 modules not collected because they import fastapi):

- HEAD: 2,096 passed, 0 failed.
- Sandbox (all fixes): 2,094 passed, 2 failed. Both failures are tests that pin F1's wrong rule and must be rewritten with it, not kept:
  - `tests/engine/test_driving_slack.py::test_subday_slack_is_driving_like_ssi_displays_it` (30 minutes of slack asserted DRIVING);
  - `tests/engine/test_driving_slack_daygrid.py::test_ragged_span_chain_stays_on_the_driving_path` (A finishes Tue 12:00, B starts Tue 14:00: one real working hour of slack asserted DRIVING; SSI computes from the same stored dates, so it reports that hour too).
- The first sandbox run also failed `tests/importers/test_mspdi.py::test_unreadable_calendar_degrades_to_the_default_not_an_error`. The F4 note helper read a malformed `<DayType>`; the patch now skips unreadable weekdays, and that test passes.

## 8. Recommended order for Claude Code

1. F1 (one-line rule plus one test rewrite; unblocks correct path, tiers and evolution).
2. F2 (additive fields).
3. F5 (display helper; route printing through it).
4. F4 interim note, then the full calendar model.
5. Section 4's CPM-002 started subset using the method above, together with CPM-029. These are what Section 5 of the comparative report needs to be trustworthy.
6. F3, the report generator, built on 1–5, with `test_report_metrics_reproduce_the_uid152_comparative_analysis` as its numeric acceptance test.
7. F6 (XER LOE).
