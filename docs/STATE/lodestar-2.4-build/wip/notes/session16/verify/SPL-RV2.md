# SPL-RV2 — re-verifier after fixer 2, lane SPL (C', LAW 2), lead A182. Started 2026-12-11T11:52Z (date -u).
T = build/wt/SPL (HEAD e0a0c215; `git diff HEAD | sha256sum` ede3c57c… at start = fixer 2's end). Scratch build/scratch/SPL-RV2/.
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md, LEAD-RULINGS-A182.md (R-101..R-125), lanes/SPL.md (R-121/123/124
amendments), SPL-V2.md / .json / RETURN, SPL-FIX2.md / RETURN, the RETURN files of S0, S1, C2A, V1, FIX1, RV1.
## status: in progress
Import proof: T -> build/wt/SPL/src/schedule_forensics/__init__.py; copy -> scratch/SPL-RV2/m/src/schedule_forensics/__init__.py.
## (a) THE FIX'S DIFF (11:53Z) — pre = `git archive e0a0c215` + scratch/SPL-FIX2/start_diffHEAD.patch (sha 126b8854… = SPL-V2's tree)
- vs T: only schedule_read.py, test_schedule_splits.py, test_schedule_read.py differ (the 8 other lane files cmp-equal).
- test_schedule_read.py: +6 lines (one _WITHHELD_CASES entry, T-B), 0 removed. test_schedule_splits.py: removed lines = 7 docstring
  lines (re-written longer), `_YEARLY_21` (re-added verbatim above), no assert line. The ONE moved pin: _ALLOWED -> _NOT_ALLOWED
  "two exceptions that give one date alike: a holiday range and a holiday in it", same document (24..26 occ 3 + 25), R-124 comment.
- src: `except (_NotAllowed, OverflowError)` in `_CalendarFile.read` (F1); `_gives`, `_RECURRENCE_REACH`, `_one_entry_a_date` called
  last in `_read_calendar` (F2 form B, R-124); docstrings/comments (TX-A, TX-B). Nothing beyond R-121/R-124.
- `_DayHours` takes ONE record; derived calendars are not allowed; every record passes `_one_entry_a_date` -> M33 (two working
  entries disagreeing) unreachable: EQUIVALENT by construction (tested below by the double mutant D33).
## (b) MUTANTS — scratch/SPL-RV2/mut.py execs SPL-V2's MUT table VERBATIM (all 31 patterns found exactly once in T) on copy
## scratch/SPL-RV2/m (diff -rq src/tests clean at copy time); + D33 (M33 x the R-124 rule removed), D00 (the rule removed alone).
CONTROL 11:54-11:58Z: splits 243, read 420, stopped 22, schedule 28, layout 109, exports 167, deck 30 passed -> GREEN.
RESULTS (out/mut.jsonl, 11:58-12:24Z; copy restored, diff -rq src/tests vs T clean after): 30 of 31 RED BY NAME, M33 SURVIVED.
 M1 M2 M4 M7 [each_committed_mpp: Hard_File_updated / Hard_File / Hard_File_updated2]; M3 M14 M22 [twins_committed_xml]; M5 M12
 [cannot_read_faithfully]; M8 M9 M11 M15 [day_whose_hours_are_not_read]; M10 [unread_time_..._any_date]; M16 M18 M19 [stops_before_its_drawn_done_point];
 M17 [unshaded_bars_are_the_tables[twin]]; M20 [compare_names_the_current[current]]; M21 [date_window_leaves_off]; T1 M24 M31
 [stoppage_rule_on_a_hand_written_schedule]; T2 [judged_case_withholds_no_task]; T3 [shaded_to_its_whole_length]; M25 [test_schedule_read
 withheld_task_is_named_by_its_reason[work…]]; M30 [unread_recurring_holiday_can_only_add_a_stop].
 FULL NAMES of the four V2 survivors (names.py, splits file, no -x; out/names1.out, names2.out):
 - T-A M6: RED "…hand_written_schedule[no work from 08:00 one working day to 08:00 the next is a stop]" + "[…Friday 08:00 to Monday 08:00…]" (2 failed, 241 passed)
 - T-B M13: RED "…hand_written_schedule[a Value with more digits than a span can mean withholds the task and refuses no file]" (1 failed)
 - T-C M23: RED "test_a_judged_case_withholds_no_task[a pause on the last day a date can name is judged with no date stepped past it]" + hand_written (2 failed)
 - T-D M33: SURVIVED all 5 reader files = EQUIVALENT: D00 (the R-124 rule removed) 19 failed; D33 (M33 x rule removed) 21 failed = D00's 19 +
   EXACTLY "test_a_pause_beside_a_day_whose_hours_are_not_read_withholds_the_task[a pause on a day two working exceptions give different hours]"
   and "[… two working DayType-0 entries give different hours]". So the T-D tests have teeth on M33 the moment the rule that makes it unreachable goes.
   demo33.py on T: mutant == unmutated (both withheld). Accepted per R-123 ("T-D equivalent after F2 (shown)"); re-shown here.
## (c) V2's REPRODUCERS on T (copies in scratch/SPL-RV2/v2, outputs v2/out/)
- F1 overflow.py head: PAUSED O1/O2/O5 withheld HOURS_UNREAD, ONE RUN O1-O5 "segments 0 withheld ''": NO RAISE (base reads all). overflow_route.py:
  "intake.take -> schedule" (V2: RAISED OverflowError). GONE.
- F2 overlap.py (MPXJ P2.java re-run): V1 reader WITHHELD, MPXJ STOP (V2: reader NO = hidden). GONE. V2/V3/V4 WITHHELD where MPXJ NO
  (the accepted over-withhold, R-123/R-124); V5/V6 controls NO = MPXJ.
- fixer 2's 8 fuzz survivors (survivors.py, MPXJ re-run by me): T "HIDDEN 0 of 8" (all withheld, MPXJ STOP each); the pre-fix tree "HIDDEN 8 of 8".
- MY ATTACK on form B's key (samekey.py): two/three entries the reader keys ALIKE but MPXJ may hold as one range vs one-day expansions
  (Type 1 no Period / Period 1 / no Type, same dates, holiday) over a pause covering only those days: 15 cases, reader NO = MPXJ NO, "HIDDEN 0 of 15".
## (d) LAW 2 GUARDS
- (3) dump.py base (git archive e0a0c215, basechk) vs head, 72 committed schedules (SPL-V2's bridged cache, 29 .mpp + 43 MSPDI):
  "files 72 tasks compared 28173 | refused base 0 head 0 | files with the one new note 9 | OTHER differences 0"; 47 unsplit = base.
  head dump BYTE-IDENTICAL to SPL-V2's head dump (cmp) -> fixer 2 moved no committed task (= its PRE vs NOW 0). withheld 10, split 695.
  AST base == head (docstring apart): _refuse_unread_assignments, _build_calendar, _exception_range, _read_task, _parse_document; pin 6a146113…
  present; test_schedule_read.py's only removed line vs base is one docstring line (G14 pin unedited).
- (4)+(6) hand_c.py on T: {'files': 12, 'tasks': 11626, 'unshaded_hand': 124, 'unshaded_code': 124, 'mismatch': 0}; Hard_File_updated2 187:
  table split 08-12T08:00 / 08-12T17:00, complete, _done_part None (UNSHADED).
- (5) + unstopped exports byte-identical + built route: NOT RE-RUN by the archive (web files unchanged since SPL-V2; reader output on
  every committed file byte-identical to SPL-V2's) — carried from SPL-V2; test_lodestar_stopped_tasks in the gate.
- (1)/(2) in the gate: test_schedule_splits.py 243 passed, 0 SKIP with -rs (test_the_table_regenerates_from_the_committed_mpp_files ran:
  Java present, table DIFFS 0 asserted); reader == table on every committed .mpp + the twin's XML; withheld by class in test_schedule_read.
## (e) GATE on T (12:31-12:41Z; gate/run.sh -> gate/SUMMARY.txt, one file per run, -rs)
splits 243 · read 420 · stopped_tasks 22 · lodestar_schedule 28 · progress_layout 109 · progress_exports 167 · deck_exports 30 · mpp_bridge 263 ·
intake 38 · bounds 12 · session_payload_schedule 94 passed; test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (lockstep: REBUILD NEEDED). Only test_schedule_splits.py names a
changed function (grep). ruff check . "All checks passed!"; ruff format --check . "2253 files already formatted"; mypy src/ "Success: no issues
found in 195 source files"; bandit -q -r src exit 0. CPython 3.10.20 -I -S -B: overflow.py output == 3.13's; survivors "HIDDEN 0 of 8";
schedule_read imports nothing outside the std-lib.
HYGIENE: one git-ignored schedule_read.cpython-313.pyc (12:31:19Z, during my runs) found under T/src and removed. T after: git status 11 files,
`git diff HEAD | sha256sum` ede3c57c… (as at start).
## UNVERIFIED: MS Project's own reading of nested / duplicate / overlapping exceptions (MPXJ is the oracle); the operator's file (R-101);
the built archive not re-driven (web unchanged, reader output byte-identical on committed files: carried from SPL-V2); the bridged XML cache
is SPL-V2's (not re-bridged by me); the fuzz (13,200 files) not re-run whole — its 8 survivors re-run with MPXJ re-run.
## STATUS: PASS — 2026-12-11T12:37Z. REBUILD NEEDED. Findings that stand: none (M33 EQUIVALENT, shown by D33). N1-N3 stay stage F's named limits.
