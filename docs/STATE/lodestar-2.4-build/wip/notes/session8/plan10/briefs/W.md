# Brief W — where the finished part ends: `PROGRESS_END`, `walk_through`, `done_through`, `done_part` (PLAN 10, ruling 24; REVISED [P10T-01])

Your id: `W`. Group G1 with P1 and D2t (no shared file). Read `$B/plan10/briefs/_COMMON-10.txt` (part of this brief) WHOLE first.
Design: `$B/plan10/PLAN-10.md` b.2 (EVERY sentence of it: NUMBERS — the lead's model checks this). Also read `$B/maps10/D3-map-msp.md`
§1, §3, §5, §6. Never end your turn on a run.

## You OWN
`src/schedule_forensics/reports/schedule_slack.py`; NEW `tests/reports/test_schedule_progress_end.py`.

## IN (anchors by name: `schedule_slack._Ruler` (`offset`, `_contiguous`, `worked_before`), `driving_slack` (how it picks a task's
## calendar and the project start — READ, copy the rule, do not call it), `schedule_read.SchedTask`, `SchedCalendar`, `Schedule`
## (`calendar`, `calendars`, `project_start`), `schedule_read.value`; the product engine's `engine.cpm._advance_wall` (TESTS ONLY — an
## independent oracle: LODESTAR does not carry `engine/`))
1. `PROGRESS_END = "stop"` — ONE named switch; the other value is `"walk"`; any other value is refused by name (`ValueError`).
2. `walk_through(calendar, project_start, start, minutes) -> dt.datetime`: the EARLIEST instant `t >= start` with
   `ruler.offset(t) - ruler.offset(start) >= minutes`, `ruler = _Ruler(calendar, project_start)` — so a walk that ends with a working
   day ends at that day's end (17:00), as MS Project's `Stop` does. The planner's probe (`$B/scratch/D3-plan/probes/p_walk.py`, a
   minute bisection on `offset`) equals `engine.cpm._advance_wall` on 108/108 and 92/92 in-progress tasks of the two real files. Write
   it without the probe's 3,660-day cap if you can (a day step, then the day's segments); keep it std-lib, Python 3.10.
3. REVISED [P10T-01] — `done_through(task, schedule, rule=PROGRESS_END) -> dt.datetime | None`, an INSTANT: summary or milestone →
   None; percent ≤ 0 → None; percent ≥ 100 → `task.finish` (the instant); "stop" → `value(task, "std:Stop")` parsed; "walk" →
   `walk_through(<the task's calendar, else the project's>, schedule.project_start, Actual Start, Actual Duration minutes)` read from
   `std:Actual Start` / `std:Actual Duration` (an ISO duration `PTnHnMnS`); any field missing or unreadable → None (never a guess).
4. REVISED [P10T-01] — `done_part(task, schedule, rule=PROGRESS_END) -> float | None`: None when `done_through` is None; 1.0 when percent
   ≥ 100; else `f = (done_through − task.start) / (task.finish − task.start)` in wall-clock seconds; `f <= 0` → None; `f >= 1` → 1.0
   (0 such tasks in either real file); a zero-length task → 1.0 when `done_through >= finish`, else None; the result `round(f, 6)`.
   Why: the slide draws a bar from its start DATE to its finish DATE, so a date-granular `done_through` drew a 90 % task with its Stop
   at 13:00 on its last day WHOLE (`$B/scratch/P10-truth/probes/r24_false.py` → `shaded fraction of bar 1.0`) and a 20 % task with its
   Stop at 17:00 on its first day as NOT STARTED (`None`); MS Project's progress bar ends at the Stop INSTANT on a time-linear bar, so the
   same FRACTION of LODESTAR's bar is MS Project's look. Nothing else: no layout, no record (S and D2a1/D2a2 call these).

## OUT
`OnePagerItem`, `lodestar_schedule`, the record (S); the layout (D2a1, D2a2); `format_value_days` (D2a2, G5 — a later group owns this file then).

## Red first (`test_schedule_progress_end.py`)
- Hand-built MSPDI (`_task`, `_mspdi`, `_doc` builders; `_task` has NO hook for more children (READ): add `Stop`, `ActualStart`, `ActualDuration` by
  `_task(...).replace("</Task>", "<Stop>…</Stop></Task>")` — UNVERIFIED that the reader takes them out of the schema's order: check first): a 5-day task at 40 % with `Stop` Wednesday 17:00 → "stop" gives Wednesday; with Actual Start Monday 08:00 and
  `PT16H0M0S` → "walk" gives Tuesday; a holiday inside the walk moves it one working day; a 24-hour calendar; 0 %, 100 %, summary,
  milestone, missing Stop, unreadable duration → as the rule says. RED on the unchanged tree (missing names).
- THE ORACLE ON THE REAL FILES (convert both into your scratch; counts and Unique IDs only): for every non-summary task with
  0 < % < 100, "walk" == `engine.cpm._advance_wall(...)`'s date (expect 108/108 and 92/92), and "stop" == the `Stop` field's date;
  "stop" ≠ "walk" on exactly 22 and 22 tasks (P10-revise re-ran `$B/scratch/P10-truth/probes/r24_census.py`: `stop==walk (instant)`
  86 / 70 and `(date)` 86 / 70 of 108 / 92). Unique ID 6997 of `Large Test File.mpp` (the file WITH spaces — `Large_Test_File.mpp` is a
  DIFFERENT file): "stop" 2025-02-07 17:00, "walk" 2024-12-09 17:00, `done_part` 0.7376 (P10-revise `$B/scratch/P10-revise/probes/p_frac.py`
  → `UID 6997 … frac 0.7376`); UID 4593 (1 %, Stop 9 hours after its Start) → `done_part` 0.0026 (a sliver, not None). Over both files:
  Stop ≤ Start 0, Stop ≥ Finish 0 (`p_frac.py`). MUTANT (scratch copy): `walk_through` drops the start's own partial day → red by name;
  a second: `done_part` from DATES (`.date()`) → the 90 %-on-its-last-day case red by name.
- `PROGRESS_END == "stop"` pinned by a test NAMED for the default (`test_the_default_ends_at_the_files_stop`), so flipping the switch
  moves exactly that test.

## Gate
Your files; `tests/reports/test_schedule_slack.py` (must stay green); ruff, format, mypy, bandit; the 3.10 probe of `walk_through` and
`done_through`. REBUILD NEEDED (archive member).
