# SPL-FIX1 — fixer of V1's F1 (R-99), T1, T2, T3, TX1-TX3 — notes as I go
Started 2026-12-10. T = wt/SPL. Read: common brief, STAGE-RULES, rulings (whole), DESIGN-v2 §3/§4 common, SPL-V1.json/RETURN.
## status
- in progress: reproduce F1, T1, T2, T3
## reproduced (on T, unmutated, and in mutant copies scratch/SPL-FIX1/m_T1..T3 made by mkmut.py)
- F1: RawSplits 187 Hard_File_updated2.mpp: "gap 2026-08-12T08:00 -> 2026-08-12T17:00 task-cal work in gap (hours): 8.0h";
  reader on fuse_hardfile/Hard_File_updated2.mspdi.xml.gz: "187 ... segments () | withheld '' | _done_part 1.0". REPRODUCED.
- T1 (max->finish): demo MB unmutated "segments [] done_part 0.5"; mutant "segments ['03-03 08:00/03-04 17:00', '03-13..'] done_part None". REPRODUCED
- T2 (registry[...]): mutant "MV ... RAISED KeyError: KeyError(99)". REPRODUCED
- T3 (k>=days -> start.date()): mutant "MY ... done_part 1.0" vs unmutated None. REPRODUCED
- TX1/TX2/TX3: sentences found by grep in schedule_read.py docstring (:16, :125, :133-ish, :144), splits_oracle header, GapSplits header. REPRODUCED
## QC-3 plan assumptions (to attack before editing)
A1 L1-words rule changes MPXJ_W only on few tasks (187-like). A2 reader can read boundary hours on every committed file (no new withhold there).
A3 reader == regenerated table on all committed files. A4 C2A's table-derived tests move only where the table moves.
A5 existing hand cases hold. A6 weekday hours come from the same chain member _build_calendar takes the pattern from.
Census: tracked XML have unread recurring exceptions (Occurrences>1 != days) on many calendars (LTF cal 3 to 2019, cal 94 to 2029) and WorkWeeks on LTF cal 97 (2018-12-17/18).
## F1 built (in progress)
- gen/GapSplits.java (scratch first): merge only when MPXJ getWork(day) == getWork(window of the hole on that day), day by day
  from the hole's first date to its last, both included. Regenerated 25 files: diff vs old = ONLY Hard_File family:
  187 split in Hard_File_updated / _updated2 / _updated3 / _updated4 24h; 269 split in Hard_File_updated2 (task cal Standard,
  booked on Logistics: hole 10-13 00:00..18:00 holds Tue's 08-17). A1 HOLDS (no LTF / 24Hour / SRA change).
- reader: SEGMENTS_HOURS_UNREAD (4th reason); _is_worked; _DayHours (boundary-day hours from the calendar XML chain;
  None for unread recurrence / past-cap / WorkWeek periods, unstated or bad times, disagreeing entries, no XML);
  _a_whole_working_day_in; _stoppage withholds on None. V1 edges after: E1b, E1c, E6 now split; E2/E4/E5/E9.. unchanged.
- Unread periods narrowed to WORKING recurrences / past-cap working exceptions / WorkWeeks: the first cut (every
  recurrence) withheld 122 tasks of the twin (LTF cal 3 has a yearly Christmas recurrence 2011..2025) — a behaviour change
  far past the finding. Reason recorded in the module docstring: a non-working exception only removes time, so ignoring
  it can only find a stop the file would not, never hide one (R-99 (iii)'s concern). Census after: 0 HOURS_UNREAD on the
  tracked fixtures; tracked withholds = 5 reversed (as before).
- table regenerated in T (splits_oracle.py, 5 tasks added, header says so); cmp: "tasks listed 300 literals compared 874 DIFFS 0"
- RED/GREEN: new table vs OLD reader (scratch r1): 4 failed (bridge Hard_File_updated / 2 / 3 / 4 24h) ; T: 56 passed.
  OLD generator vs new table: regeneration test red "split in the table only: [187]".
- test_schedule_read.py: +4 _WITHHELD_CASES (HOURS_UNREAD), note pin moved (4th reason), population oracle -> whole day;
  320 passed.
- tests added: splits CASES +11 (187 shape + its holiday twin; two days; midnight pause; minute short / minute past;
  exception hours; pause ending at midnight needs no next-day hours; whole day strictly inside w/o hours; recurring
  holiday judged as working (named limit); T2 calendar 99; T1 enclosed block); HOURS_UNREAD 4 cases + test;
  stopped_tasks +1 (T3, k = days). All green (splits 71 items, read 320, stopped 21).
- overflow guard: verdict no longer steps past a date (before_whole; minutes compared as timedeltas). Probe 9999-12-31: no raise.
- mutant campaign (mutants.py, 15 mutants) relaunched after that edit (first launch stopped before any result: T was edited).
## next: read mut/run.log; population-oracle red check; C2A downstream files; gate; operator-file scratch probe; RETURN.

# ===== SPL-FIX1 (SUCCESSOR, session 16, lead A182) — started 2026-12-11T00:05:26Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-104), lanes/SPL.md,
S0/S1/C2A notes + RETURNs, SPL-V1.md/.json/RETURN, the predecessor's notes above. The predecessor's scratch is GONE.
Import proof: schedule_forensics -> /tmp/claude-0/s/194192913051/scratchpad/build/wt/SPL/src/schedule_forensics/__init__.py
T at start: HEAD e0a0c215, 11 files staged, nothing unstaged (git diff empty). Scratch: build/scratch/SPL-FIX1/.
## GREEN re-run on T (unmutated, 00:09:39Z) — scratch/SPL-FIX1/green0/SUMMARY.txt
splits "82 passed in 44.46s"; stopped_tasks "21 passed"; lodestar_schedule "28 passed"; progress_layout "109 passed";
progress_exports "167 passed"; deck_exports "30 passed"; test_schedule_read "320 passed in 92.45s".
## VERIFIED the predecessor's build by RUNNING (00:13:30Z)
- F1 / the table: the CURRENT generator re-run on the 25 committed .mpp (scratch/SPL-FIX1/gen/new.txt) vs the committed table
  (cmp_table.py, my own, sha recomputed by hashlib): "files 25 tasks listed 300 literals 1578 DIFFS 0" (my literal count =
  every start and end string; V1 counted differently). The FIRST generator RE-CREATED from its description (S0 / SPL-V1:
  isWorkingDate on the dates strictly between; scratch/SPL-FIX1/gen/GapSplitsOld.java): "tasks listed 295 DIFFS 9" against the
  table = exactly the 5 tasks below (+4 count lines); its 295 = the base table's 295 (SPL-V1), so the re-creation reproduces
  the base. TABLE DIFF, task by task (old = not listed: one run):
  * Hard_File_updated.mpp 187 -> 2026-08-05T08:00/2026-08-12T08:00 ; 2026-08-12T17:00/2026-08-17T08:00
  * Hard_File_updated2.mpp 187 -> 2026-08-05T08:00/2026-08-12T08:00 ; 2026-08-12T17:00/2026-08-18T17:00
  * Hard_File_updated2.mpp 269 -> 2026-10-12T22:15/2026-10-13T00:00 ; 2026-10-13T18:00/2026-10-14T00:15 (project calendar
    UID 1 (CalendarUID -1); Tue 2026-10-13 08-17 lies wholly in the 00:00-18:00 gap)
  * Hard_File_updated3.mpp 187 -> as updated2 ; Hard_File_updated4 24 hour calendar.mpp 187 -> as updated2
  why (187): no work 08:00-17:00 Wed 2026-08-12, MPXJ's calendar works it 08-12 + 13-17 (getWork(day) == getWork(gap part)).
- C' on the fixtures (probe_hf.py): 187 UNSHADED (done_part None, STOPPED) on HF_u2, u3, u3_24hr, ssi u3, u4_24h; KEPT 0.5 on
  HF_updated (60 %, done point 08-11, the stop begins after it: R-90); 269 is 0 % (no shading either way).
- T1 / T2 / T3 cases present in CASES / stopped_tasks; their reds re-created in the campaign below (MF11, MF12, MF13).
## R-102
- docstring rewritten: "A NAMED LIMIT, and which way it errs" — an unread recurring holiday can only find a stop the file
  would not, never hide one; withholds nothing. And the TRUE other half: unread ADDED time (working recurrence, work week)
  withholds on a pause's two days, and on a day STRICTLY BETWEEN it is not read and could hide a stop.
- NEW test_schedule_splits.py::test_an_unread_recurring_holiday_can_only_add_a_stop_never_hide_one[the boundary rule /
  the dates strictly between] (three calendars: project / dated holiday read / recurring holiday unread). GREEN "2 passed".
  RED (copy, MF7 = non-working recurrence counted unread): "FAILED …[the boundary rule]" "1 failed, 1 passed".
- R-102 (b) HUNT (probe_hidden.py, hand-built, T unmutated): a pause Fri 03-07 17:00 -> Mon 03-10 08:00 over a Saturday the
  calendar WORKS 08-17: DATED exception (read) -> split; ALTERNATE WORK WEEK over Sat-Sun (unread) -> () withheld '' = A HIDDEN
  STOP; recurring working Saturdays -> withheld only because the period reaches the Monday boundary. => PRODUCT-class per
  R-102 (b), but R-99 (ii) orders "dates strictly between stay as they are": NOT FIXED — lead_ruling_needed.
## test_lodestar_stopped_tasks.py: + hard-file-updated2 case of test_a_reference_schedules_unshaded_bars_are_the_tables
  (_WITNESSES: twin SHOWN, LTF (3948,), HARD2 (187,)); GREEN "3 passed" (HARD2 unshaded [187, 210]).
## MUTANT CAMPAIGN — RE-CREATED from the predecessor's description and R-99 / R-102 (its 15-mutant script is GONE; this is
my own set, scratch/SPL-FIX1/mutants.py, copy scratch/SPL-FIX1/m, results mut/results.jsonl; copy restored, diff -rq clean)
M0 control: splits / stopped_tasks rc 0. 19 mutants, 18 RED BY NAME, 1 survivor (MF15):
- MF1 boundary rule removed (F1 back): splits 12 (bridge [Hard_File_updated / 2 / 3 / 4 24 hour], the R-99 cases,
  …can_only_add_a_stop_never_hide_one[the boundary rule]); read 4; stopped …unshaded_bars_are_the_tables[hard-file-updated2].
- MF2 / MF3 the pause's ends strict: splits 8 each (the four Hard_File bridges + hand cases).
- MF4 / MF5 hours-unread taken as no stop / as a stop: splits 4 + read 4 (every HOURS_UNREAD case).
- MF6 a working exception's own hours ignored: …[a working exception's own hours decide its day; …].
- MF7 NON-working recurrence counted unread (the predecessor's first cut): splits 10 (twin xml, 5 LTF-family bridges, four
  bars, …[a recurring holiday …], …never_hide_one[the boundary rule]); read 7 (…withholds_no_task, withheld-as-table x5, …).
- MF8 work weeks not read: …[a pause beside a day of an alternate work week]. MF9 midnight start: …[a pause from one midnight
  to the next …]. MF10 next day's hours consulted at midnight: test_a_judged_case_withholds_no_task[a pause that ends at
  midnight …]. MF11 (T1) max -> finish: …[a block of a second booking inside a longer one …]. MF12 (T2) registry[...]:
  …[a task naming a calendar the file does not hold …] x2. MF13 (T3) k = days at start date:
  test_an_in_progress_bar_shaded_to_its_whole_length_is_judged_at_its_finish_date. MF14 unread periods ignored: 2 + 2.
  MF16 every positive pause a stop: test_every_tracked_schedule_reads_with_no_new_refusal_and_well_formed_segments (the
  population oracle's teeth, after its pin move) + 11 more. MF17 working recurrence not marked: …[… recurring working
  exception may work]. MG1 the FIRST generator's rule / MG2 the hole's first date skipped:
  test_the_table_regenerates_from_the_committed_mpp_files (each).
- extra: _a_working_day_between -> False: …never_hide_one[the dates strictly between] RED (the second param's own red).
- SURVIVOR MF15 (no calendar XML taken as known): changes answers only on a partial day the DEFAULT calendar does not work,
  where () is the rule's own answer (the default's working DAYS are known, only its hours are not); the tree withholds there
  (the conservative side). Not killed: a test would pin an over-withhold. NOTE for the lead / second verifier.
## CENSUS + COSTING (probe_census.py, in-process, T untouched) — 00:59:12Z
AS BUILT, 43 tracked MSPDI + 25 .mpp through the bridge: withheld = 5 reversed (xml) / 4 reversed + 1 outside (.mpp); NO
HOURS_UNREAD anywhere (the predecessor's census claim HOLDS); split 196 (xml) / 299 (.mpp).
COSTING for the lead (R-102 (b) survivor): a rule that also withholds where unread ADDED time (working recurrence, work week)
lies on a day STRICTLY BETWEEN a pause's dates would withhold 0 pauses on all 68 files — it moves nothing committed.
9999-12-27..31 probe: reads, no raise ('9999-12-27T08:00/9999-12-29T08:00', '9999-12-30T00:00/9999-12-31T17:00').
## GATE (successor, 01:06:06Z) — scratch/SPL-FIX1/gate/SUMMARY.txt
splits "84 passed" (re-run after the docstring rewrap: "84 passed in 73.83s"); stopped_tasks "22 passed"; test_schedule_read
"320 passed in 102.49s"; lodestar_schedule 28; progress_layout 109; progress_exports 167; deck_exports 30;
test_lodestar_pyz "2 failed, 34 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim = the lockstep reds: REBUILD NEEDED.
ruff check . "All checks passed!" (after rewrapping TWO over-long lines the PREDECESSOR left: schedule_read.py _DayHours
docstring, test_schedule_splits.py module docstring — text only); ruff format --check "2253 files already formatted";
mypy src/ "Success: no issues found in 195 source files"; bandit exit 0.
3.10.20 -I -S -B probe (scratch/SPL-FIX1/probe310.py): HF_u2 split 2, withheld {210: reversed}, 187 split as the table;
twin split 27, withheld {}; non-stdlib modules []. 3.10 compile of the three archive members: ok. No .pyc left in T.
T: git status 11 files (as at start; my edits unstaged on top of the index).
## UNVERIFIED / NOT ATTEMPTED
- the operator-file scratch probe of the predecessor's "next" line: NOT ATTEMPTED (R-101: the file is gone).
- what MS Project draws for 187 / 269 (no screen of them); MS Project's Save-as-XML block shape (P10).
- the source of the www.google.com:443 / redirector.gvt1.com refusals seen during my runs (not traced; no browser of mine).
- the predecessor's own 15 mutants: NOT RE-RUN (script gone); replaced by my 19 above.
## STATUS: DONE. Next: lead rules on the R-102 (b) survivor (strictly-between unread ADDED time hides a stop).

# ===== R-109 — SPL-FIX1 (third instance, lead A182) — started 2026-12-11T01:08:57Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A182.md (R-101..R-109), lanes/SPL.md, this file, SPL-FIX1-RETURN.md.
A181's rulings: read for R-99 / R-102 context through this file and the lane brief (R-109 is the order; nothing else is built).
Import proof: schedule_forensics -> .../wt/SPL/src/schedule_forensics/__init__.py. T at start: HEAD e0a0c215, 11 staged, 3 with
unstaged edits (the successor's; snapshots scratch/SPL-FIX1/r109/start_index.patch, start_unstaged.patch).
The successor's scratch SURVIVED (same container): probe_hidden.py, mutants.py, probe_census.py, run_files.sh reused.
## in progress: lane files re-run on T as found (r109/green0), probe of R-109's cases on the unchanged tree.
## lane files re-run on T AS FOUND (01:09-01:15Z, r109/green0/SUMMARY.txt) — the tree is as the notes say
splits "84 passed"; stopped_tasks "22 passed"; test_schedule_read "320 passed"; lodestar_schedule "28 passed";
progress_layout "109 passed"; progress_exports "167 passed"; deck_exports "30 passed".
## QC-3 (R-109 plan) — assumptions attacked on the unchanged tree
P1 the hidden stop exists in more than probe_hidden's shape: r109/probe_r109.py (hand-built, dated-exception twin as the
   control = the file's own answer) on T unchanged: A work week Sat+Sun, B weekly working-Saturday recurrence (a dated week
   off keeps the weekdays off; period wholly strictly between), C a working exception past the 366-day cap (unread 03-08..09),
   D a work week over the Sunday only: READ twin splits in all four, UNREAD twin "() ''" in all four. HELD (4 hidden stops).
P2 `_DayHours.unread` holds exactly the add-capable unread shapes (working recurrence, past-cap working days, work weeks,
   an unplaceable work-week period) and no non-working one (non-working returns before marking): read in the code; N2 below.
P3 a True verdict needs no withhold (an unread shape can only add time on a day the pause covers whole, which cannot
   unmake a whole working day; a work week that REMOVES a day only finds a stop the file would not = R-102's direction).
P4 0 committed pauses move (the successor's costing): re-measured AFTER the change by the census (below). HELD.
P5 MF15's case is reachable: project=77 (no calendar XML), pause Sat 10:00 -> Sun 10:00: tree withholds (HOURS_UNREAD);
   MF15 (known=True) joins it into one run. HELD (red below).
## R-109 BUILT (01:12-01:15Z)
- schedule_read.py `_a_whole_working_day_in`: after the partial days, where no stop is found and nothing was unread, a day
  the pause covers WHOLE (strictly after `before_whole`, strictly before start.date()) inside any `hours.unread` period ->
  None (SEGMENTS_HOURS_UNREAD). Compared without stepping a date (no overflow; 9999 probe still reads).
- TEXT: module docstring's NAMED LIMIT paragraph (R-102 direction kept; the "could hide a stop … errs both ways" sentence,
  made false by this change, replaced by R-109's withhold); SEGMENTS comment, the Schedule.notes sentence and _DayHours /
  _a_whole_working_day_in docstrings: "beside a day" -> "over a day" (a day strictly between is not "beside" the pause).
  SEGMENTS_HOURS_UNREAD's own words ("a day its recorded work pauses on") already cover every date: UNCHANGED.
- PIN MOVED BY NAME: test_schedule_read.py::test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused — the note
  sentence "…a pause in it beside a day whose working hours are not read…" -> "…over a day…" (reason above; the pin was
  this lane's own, added by SPL-FIX1 for R-99 (iii); the lead reads it).
- TESTS (test_schedule_splits.py): NEW test_unread_time_a_calendar_adds_on_any_date_of_a_pause_withholds_the_task
  [4 cases A-D = probe_r109's, each with the dated-exception control asserting the file's stop BY HAND]; NEW HOURS_UNREAD
  case "a pause between two days off of a project calendar that is not in the file" (MF15's pin; it flows into
  test_schedule_read's _WITHHELD_CASES too, so the note count is pinned for it).
- RED (T before the src edit, 01:13Z): "4 failed, 5 passed" — the four R-109 cases fail at the withhold assert (task 1's
  control asserts passed); GREEN after: the same selection + never_hide_one + hand_written + judged "47 passed".
  probe_r109 after: all four UNREAD twins withheld HOURS_UNREAD; READ twins split as before.
## CENSUS after R-109 (01:15Z, r109/census.log; in-process, T untouched) — IDENTICAL to the successor's before:
files 68: xml reversed 5, split 196; mpp reversed 4, outside 1, split 299; HOURS_UNREAD 0 everywhere. 9999 probe reads.
## in progress: mutant campaign r109/mutants_r109.py (copy scratch/SPL-FIX1/m refreshed from T, diff -rq clean), log
r109/mut/run.log. Then: the full gate, RETURN rewrite.
## MUTANT CAMPAIGN R-109 (01:16-01:27Z, r109/mutants_r109.py, copy scratch/SPL-FIX1/m, r109/mut/results.jsonl;
copy restored after each, diff -rq src/tests clean at the end). N0 control: splits rc 0. ALL RED BY NAME:
- N1 strictly-between check removed: splits 4 = test_unread_time_a_calendar_adds_on_any_date_of_a_pause_withholds_the_task
  [all four] (read file green: none of its cases reaches it — the splits file holds it).
- N2 the check applied to NON-working recurrences too (their period marked unread): splits 10 —
  …never_hide_one[the boundary rule], …hand_written_schedule[a recurring holiday …], …judged_case[a recurring holiday …],
  the twin's xml, the 5 LTF-family bridges, …four_bars…; read 7 (…twins_committed_xml_withholds_no_task, withheld-as-table
  x5, …still_skips_the_booking…). [the dates strictly between] param stays green under N2 (a True from the built calendar
  returns before any withhold — by design, P3).
- N3 the check limited to the first strictly-between date: splits 1 = …[an alternate work week over the Sunday only (not
  the first date between)] (the case built for it).
- MF15 no calendar XML taken as known: splits …not_read_withholds_the_task[a pause between two days off of a project calendar
  that is not in the file]; read test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused[same]. KILLED (was the
  successor's lone survivor; pinned per R-109).
- re-run beside them (anchors re-made for the new text): MF4b boundary hours-unread -> no stop: 5 HOURS_UNREAD cases; MF7
  non-working exception unread: 10 (as before); MF14 unread periods ignored by on(): 2 boundary cases.
- The successor's other 15 (MF1-3, 5, 6, 8-13, 16, 17, MG1-2): carried, NOT re-run this step (their code is untouched by
  R-109; the gate's lane files are green on T).
## GATE (01:28-01:33Z, r109/gate/SUMMARY.txt)
splits "89 passed" (84 + 4 R-109 + 1 MF15 case; table regeneration ran with Java, not skipped); stopped_tasks "22 passed";
test_schedule_read "321 passed" (+1: the MF15 case via _WITHHELD_CASES); lodestar_schedule 28; progress_layout 109;
progress_exports 167; deck_exports 30; test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_
fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim: the lockstep reds, REBUILD NEEDED.
ruff check . "All checks passed!"; ruff format --check . "2253 files already formatted"; mypy src/ "Success: no issues found
in 195 source files"; bandit -q -r src exit 0.
TABLE: cmp_table.py (re-run now) on the current generator's saved output (gen/new.txt, made 00:09Z by the successor; the
generator unchanged since) vs the table: "files 25 tasks listed 300 literals 1578 DIFFS 0"; vs the re-created FIRST
generator's output (gen/old.txt): "tasks listed 295 … DIFFS 9" = the same 5 tasks (+4 count lines). The table and
GapSplits.java carry NO change from R-109 (worktree == index).
3.10.20 -I -S -B: the four R-109 case files (made from the test's own helpers) read under 3.10: task 1 split 2, task 2
withheld HOURS_UNREAD, in all four; probe310.py: HF_u2 187 split as the table, twin split 27 withheld {}; non-stdlib [];
3.10 compile of schedule_read.py ok. One .pyc my gate wrote in T removed (4 older ones not mine left).
## UNVERIFIED (R-109 step)
- the operator-file scratch probe: NOT ATTEMPTED (R-101). What MS Project draws for 187 / 269: no screen.
- the Java generator itself not re-run by hand this step (its output is carried from 00:09Z; the regeneration TEST re-ran it).
- www.google.com:443 refusals during the gate run: not mine to trace (no browser of mine; another agent shares the machine).
- MS Project's own reading of the four hand-built R-109 calendars (work week / recurrence / past-cap) — the expectations
  are by hand from R-83 L1's words with a dated twin as control; no MPXJ/MS Project run of them.
## STATUS: DONE 2026-12-11T01:34Z. REBUILD NEEDED.

# ===== R-111 — SPL-FIX1 (fourth instance, lead A182) — started 2026-12-11T02:12:41Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-111), lanes/SPL.md,
S0/S1/C2A notes + RETURNs, SPL-V1.md/RETURN, SPL-RV1.md/RETURN, this file, SPL-FIX1-RETURN.md.
Import proof: schedule_forensics -> .../wt/SPL/src/schedule_forensics/__init__.py. T at start: HEAD e0a0c215, 11 files, 4 with
unstaged edits (the predecessors'); snapshots scratch/SPL-FIX1/r111/start_index.patch, start_unstaged.patch.
## in progress: reading the reader's calendar code; reproducing H-A, H-A2, H-F, H-D on the unchanged tree.
## R-111 reproducers (on T unchanged, 02:21Z) — scratch/SPL-FIX1/r111/probes.py = SPL-RV1's probes.py, OUT moved (its XML
re-written by me); MPXJ truth = tests/reports/GapSplits.java run on the same XML (probes_mpxj.out); reader probes_tree.out:
- H-A (task calendar 10: no working weekday, days by dated exceptions): MPXJ S 1 03-03..03-07 ; 03-10..03-14 and S 2 split at
  the Saturday; reader uid 1 / 2 "segments [] withheld ''". REPRODUCED (hidden stop).
- H-A2 (project calendar of that shape): MPXJ S 1 03-03..03-08T00:00 ; 03-09T00:00..; reader "[] ''". REPRODUCED.
- H-F (weekly-Wednesday holiday, no <Occurrences>): MPXJ S 1 03-03..03-05T17:00 ; 03-07..; reader "[] ''" (the range 03-05..03-26
  read as holidays: Thursday 03-06 lost). REPRODUCED.
- H-D (derived calendar 11 listing Saturday only, base 1): MPXJ S 1 03-03..03-04 ; 03-06..; reader "[] ''". REPRODUCED.
- controls as RV1: a1 / a2 (recurring holiday ignored): reader splits, MPXJ (task 1) not -> R-102's direction; b1 b2 b4 withheld,
  b3 split.
## QC-3 for R-111 — the plan's premises, attacked (scratch/SPL-FIX1/r111/)
- Q1 how MPXJ reads an <Exception> (javap -c MSPDIReader readException / readRecurringData / getRecurrenceType, and the schema
  class's propOrder: EnteredByOccurrences, TimePeriod, Occurrences, Name, Type, Period, DaysOfWeek, MonthItem, MonthPosition,
  Month, MonthDay, DayWorking, WorkingTimes): Type -> RECURRENCE_TYPES [null, DAILY, YEARLY, YEARLY, MONTHLY, MONTHLY, WEEKLY,
  DAILY], anything else (absent too) -> null = a PLAIN RANGE; DAILY with Period absent or 1 -> a plain range; From or To absent
  -> the exception is dropped. NOTE: the element is <Period>, not <PeriodFrequency> (the lane's tests and RV1's probes write
  PeriodFrequency, which MPXJ ignores — harmless there).
- Q2 MPXJ bounds a recurrence by ToDate, not by Occurrences (CalDays.java, my probe, MPXJ getWork per day): p1 weekly-Wed,
  From = To = 03-05, Occurrences 3 -> only 03-05 off. HELD. So the reader's "occurrences > 1 and != days -> not read" leaves
  exactly MPXJ's FromDate..ToDate unread (R-109's period is the right bound).
- Q3 the reader MIS-reads a recurrence it takes as a range: p2 weekly-Wed over 03-05..03-11, Occurrences 7 (= days): MPXJ only
  03-05 off, reader all 7 days off; p3 daily every 2nd day, no Occurrences: MPXJ 3, 5, 7 off, reader 3..7 off. HELD (H-F's class
  is wider than "no Occurrences": any recurrence the reader takes as a range). p5 (no Type, Occurrences 3 over 5 days): MPXJ the
  whole range, reader nothing — IGNORED, not mis-read (R-102 / R-109 hold). p6 daily, Period 1, Occurrences 1 over 3 days: equal.
- Q4 the week: p7 (a base listing Mon-Fri entries only) and p8 (Saturday only): MPXJ 16.2.0 throws NullPointerException
  (getCalendarDayType null) — no oracle at all; p9 (no <WeekDays>): MPXJ works NO day, the reader Mon-Fri; p10 (a derived calendar
  listing all seven, base holiday Thu 03-06): MPXJ applies the base's holiday. => a calendar whose week does not list the seven
  days once each is not read faithfully (base or derived); a derived one is outside what the reader merges.
- Q5 census of the committed population (shape_census.py: 43 tracked MSPDI + the 29 .mpp SPL-RV1 converted with the vendored
  MPXJ): 116 used calendars (project's + every task's), 0 not built, 0 derived, 116 list the seven days, 0 with WorkWeeks;
  2,262 exceptions: MPXJ-range/reader-range 2,185, recurrence/reader-none 66 (ignored: R-102), recurrence READ AS A RANGE 11 =
  one-day yearly (Type 2, Occurrences 1, LTF family calendar 3, 2018-09-03) — a naive "recurrence read as a range" rule would
  withhold on 11 committed files: FELL as a rule. Refined: a one-day recurrence is read exactly when its pattern yields that
  day (Type 2: Month 0-based + MonthDay). To be proved against MPXJ (Q6) and on the census (Q7).
- Q6 a recurrence's pattern on one day, my PROTOTYPE (r111/proto.py yields / read_exactly) vs MPXJ (CalDays.java) on 20 one-day
  probes of Types 1, 2, 3, 4, 5, 6, 7 (falling / not falling on the day; MonthItem 1, 2 = MPXJ throws): "disagreements 0"
  (check_yields.out). Two more facts it showed: MPXJ may put a recurrence's FIRST day after its ToDate (t2_m2d6_05: period 03-05,
  MPXJ's day off 03-06), and a WORKING yearly recurrence whose period its pattern misses (first_occ_yearly.xml: period 03-04..05,
  Month 2 MonthDay 8, Occurrences 3) makes MPXJ work Saturday 03-08 — GapSplits splits the Fri 17:00 -> Mon 08:00 pause, the
  reader "() ''": R-109's unread period (FromDate..ToDate) does not bound it. A HIDDEN STOP of the same class; in the rule.
  Bounded when the pattern falls on FromDate (yearly_bounded: 2025-03-08 only, not 2026/2027): HELD.
- Q7 the prototype's faithful() on the committed population (proto_census.py): "files 72 used calendars in file 116 unfaithful 0".
- PLAN (survived Q1-Q7): the reader judges a pause only on a calendar it reads FAITHFULLY; else SEGMENTS_HOURS_UNREAD on the first
  pause met (a task with no pause is judged as today). Not faithful = (1) the task's calendar is in the file but not built;
  (2) the project's calendar (the fallback) is in the file but not built — a project calendar NOT in the file keeps today's answer
  (the Mon-Fri default; whole days judged on it, a partial day's hours unread -> withheld, R-109 MF15); (3) the calendar judged on
  names a BaseCalendarUID (derived: the reader does not merge a base the way MS Project does — H-D, p10); (3') its week does not
  list DayType 1..7 once each (p7 / p8: MPXJ throws; p9: no week = MPXJ works nothing, the reader Mon-Fri); (4) one of its
  <Exception>s that MPXJ reads as a RECURRENCE (Type 2-6; Type 1 / 7 with a Period other than 1) is MIS-read: the reader takes it
  as a range (Occurrences absent / <= 1 / = days) unless it is ONE day its pattern falls on; or it is a WORKING one the reader does
  not read whose pattern does not fall on its FromDate. An IGNORED non-working recurrence stays R-102's named limit.
- WORDS: SEGMENTS_HOURS_UNREAD "the working hours of a day its recorded work pauses on cannot be read" is FALSE for (3) / (4) when
  the pause is far from the shape -> "its recorded work pauses, and its calendar cannot be read in full" (true for R-99, R-109,
  MF15 and R-111); the constant's NAME kept (tests name it). The note sentence moves with it (a pin BY NAME).
## R-111 RED FIRST (02:28Z) — tests/reports/test_schedule_splits.py, NEW
test_a_pause_on_a_calendar_the_reader_cannot_read_faithfully_withholds_the_task [10 cases: H-A, H-A2, H-D, a derived calendar
listing all seven, H-F, a weekly holiday with Occurrences = days, every-2nd-day holiday with no Occurrences, a working yearly day
outside its period, a week listing Saturday only, no week at all]; each: task 1 the pause on a calendar the reader reads (the
file's stop, by hand), task 2 the same pause on the unfaithful calendar (withheld), task 3 that calendar with no pause (judged).
RED on T (src unchanged): "10 failed" — every one at the task-2 assert (task 1's control asserts passed): "((), '')" in 8,
split on the reader's own week in 2 (all seven derived; no week). MPXJ on the same files (r111/cases/, cases_mpxj.out,
GapSplits.java): tasks 1 AND 2 split in c00-c07 exactly as the test's task-1 expectation (so task 2's "()" was a HIDDEN stop in
all 8); c09 (no week): MPXJ does not split task 2 (no working day) — the reader's split was a stop the file has not; c08
(Saturday-only week): MPXJ 16.2.0 throws (no oracle; MS Project's answer UNVERIFIED). Task 3: never split.
## R-111 BUILT (02:39Z) — src/schedule_forensics/reports/schedule_read.py only
- _read_faithfully(uid, by_uid) (not in the file / derived / week not DayType 1..7 once each / an exception not _read_exactly);
  _read_exactly(exception) and _recurrence_falls_on(exception, day) (MPXJ's Type table; one-day period its pattern falls on;
  a WORKING unread recurrence must fall on its FromDate; an IGNORED non-working one stays R-102's); _lenient_uid, _held.
- _worked_segments(..., project_unbuilt): faithful per calendar key (a project calendar NOT in the file = today's default, kept),
  a task naming a calendar the file holds but not built = unfaithful; _stoppage(..., faithful=): on the FIRST pause met
  (start > end) and not faithful -> ((), SEGMENTS_HOURS_UNREAD); a task with no pause is judged as before.
- read_mspdi passes project_unbuilt = calendar_defaulted and _held(project_uid).
- WORDS: SEGMENTS_HOURS_UNREAD -> "its recorded work pauses, and its calendar cannot be read in full"; the SEGMENTS comment; the
  counting note "(... or a pause in it on a calendar this program cannot read in full)"; module docstring: the rule paragraph,
  R-102's limit now says it holds for an IGNORED shape, not a MIS-read one; a new R-111 paragraph (the four conditions, the
  no-calendar default kept, a task with one run judged as ever); _worked_segments / _stoppage docstrings.
- PIN MOVED BY NAME: test_schedule_read.py::test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused — the note
  "over a day whose working hours are not read" -> "on a calendar this program cannot read in full" (reason beside it).
- test_schedule_read.py _WITHHELD_CASES += splits.UNFAITHFUL (the 10 cases: the note's count pinned on them).
- GREEN: R-111 test "10 passed" (selection 57 passed); splits "99 passed in 49.41s" (89 + 10; the regeneration test ran);
  stopped_tasks 22; lodestar_schedule 28; test_schedule_read "331 passed" (321 + 10); progress_layout 109; progress_exports 167;
  deck_exports 30.
- CENSUS: guard_pre_head.py (the reader as at my start, rebuilt in r111/pre from the index + start_unstaged.patch, vs now; 72
  schedules = 43 tracked + SPL-RV1's 29 converted .mpp): "files 72 tasks 28173 split 695 withheld reversed 9 outside 1 ...
  DIFFERENCES 0" (9 files: only the counting sentence's words); HOURS_UNREAD 0. census_bridge.py (the predecessor's census,
  68 files through intake.take): identical to before (xml reversed 5 split 196; mpp reversed 4 outside 1 split 299; no
  HOURS_UNREAD); 9999 probe reads. guard3_base.py (e0a0c215's reader, SPL-RV1's archive copy, sha = git show): "files 72
  tasks 28173 segments 695 withheld 10 counting note 9 OTHER 0". TABLE: splits_oracle.py and GapSplits.java untouched by R-111
  (no unstaged diff); the regeneration test green ("DIFFS 0" as asserted by it).
## R-111 more tests (02:43Z) — test_schedule_splits.py
- CASES + JUDGED += "a file with no project calendar judges a day a pause covers whole on the default week" (R-111 (2) kept:
  split; MPXJ on the same file splits identically, onedays/j0) and "an ignored holiday whose day falls outside its period
  withholds nothing" (R-102 direction for an IGNORED shape: reader splits; MPXJ takes Thu 03-06 off, no split, onedays/j1).
- NEW test_a_one_day_recurrence_is_read_only_where_its_pattern_falls_on_that_day [19 rows, Types 1-7, MPXJ's MEASURED answer as
  literals: dump_onedays.py wrote each test schedule exactly as built, CalDays.java read it: 19 of 19 literals = MPXJ
  (onedays_mpxj.out)].
- NEW test_the_reasons_a_task_is_withheld_are_fixed_words (the closed set word for word).
- splits whole: "123 passed in 50.20s". RED on the reader as at my start (PYTHONPATH = r111/pre/src, proven by __file__):
  "19 failed, 11 passed" = the 10 faithful cases, the 8 one-day rows MPXJ does not take as that day (and the throw row), the
  words test; the 11 one-day True rows pass there (today's reading, kept). (red_pre.out)
## in progress: mutant campaign r111/mutants.py (copy r111/m, results r111/mut/results.jsonl, log r111/mut/run.log).
## R-111 MUTANT CAMPAIGN (02:42-03:00Z; r111/mutants.py on the copy r111/m — src+tests copied, tools/ and the intake symlinked;
results r111/mut/results.jsonl; the copy restored from sr.ORIG.py after each, cmp equal). N0 control "123 passed". ALL 16 RED BY NAME:
- N1 (1) off: …cannot_read_faithfully_withholds_the_task[a task's calendar the file holds that the reader cannot build]
- N2 (2) off: …[a project calendar the file holds that the reader cannot build]
- N3 (3) derived off: …[a derived calendar that lists all seven days] (the one-weekday case is also held by (3'))
- N3b (3') week check off: …[a calendar whose week lists Saturday only], …[a calendar with no week at all]
- N4 (4) off: 12 = the four exception cases + 8 one-day rows
- N5 the withhold applied to a task with NO pause: 10 = every case's task-3 assert
- N6 every calendar unfaithful (over-withhold): splits 74 (twin XML, every bridge file, hand cases), stopped_tasks 18
- N7 a file with no project calendar unfaithful: …[a file with no project calendar judges a day a pause covers whole …] x2
- N8 a calendar NOT in the file counted as not built: …[a task naming a calendar the file does not hold is judged …] x2
- N9 the counting note's words put back: test_schedule_read 22 (…withheld_task_is_named_by_its_reason… every case)
- N10 the reason's words put back: test_the_reasons_a_task_is_withheld_are_fixed_words
- N11 a one-day recurrence its pattern falls on taken as mis-read: 18 (twin XML, the LTF-family bridges — committed Labor Day
  2018 —, the one-day True rows)
- N12 the pattern check True always: 9 ([a working yearly day outside its own period] + 8 one-day False rows)
- N13 an IGNORED non-working recurrence counted as mis-read: …[an ignored holiday whose day falls outside its period …] x2
- N14 Sunday bit taken for Monday: one-day [weekly on Wednesday, a Wednesday] / [a Thursday]
- N15 'last' as the fifth: one-day [the last Wednesday of March, 03-26]
- N16 a WORKING unread recurrence taken as bounded whatever its pattern: …[a working yearly day outside its own period]
After the campaign: text-only edits in T (docstrings: "MS Project writes all seven" -> "every committed schedule lists all
seven" — MS Project's own writer is UNVERIFIED; "as MS Project's do" -> "as MPXJ does"; ruff rewraps).
## GATE (03:00-03:03Z, r111/gate/): splits "123 passed"; stopped_tasks "22 passed"; lodestar_schedule "28 passed";
progress_layout "109 passed"; progress_exports "167 passed"; test_schedule_read "331 passed"; deck_exports "30 passed";
test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim: lockstep, REBUILD NEEDED.
ruff check . "All checks passed!"; ruff format --check . "2253 files already formatted"; mypy src/ "Success: no issues found
in 195 source files"; bandit -q -r src exit 0. 3.10.20 -I -S -B (a copy, r111/py310): the 10 case files read — task 1 split 2,
task 2 withheld, task 3 judged in all ten; twin split 27 withheld 0; non-stdlib ['__main__'] only. One .pyc my runs wrote in T
removed; git status = the same 11 files.
## UNVERIFIED (R-111 step)
- MS Project's OWN reading of every hand-built calendar (MPXJ is the oracle used; c08 a Saturday-only week: MPXJ throws, so no
  oracle at all — withheld by the rule, "never a guess"); whether MS Project writes a derived task calendar or a week with fewer
  than seven entries (every committed schedule: none).
- The operator-file probe: NOT ATTEMPTED (R-101). Recurrence types beyond the 19 measured one-day rows (e.g. Period > 1 on
  monthly / weekly over multi-day periods) — treated as not read exactly unless one day the pattern falls on (conservative).
- www.google.com:443 proxy refusals during my runs: not mine (std-lib python and java only; no browser of mine).
STATUS R-111: DONE 2026-12-11T03:04Z. REBUILD NEEDED.

# ===== R-114 — SPL-FIX1 (fifth instance, lead A182) — started 2026-12-11T03:48:17Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-114, R-114 whole),
lanes/SPL.md, S0/S1/C2A notes + RETURNs, SPL-V1.md/.json/RETURN, SPL-RV1.md (both passes) + RETURN, this file (four instances) + RETURN.
Import proof: schedule_forensics -> .../wt/SPL/src/schedule_forensics/__init__.py. T at start: HEAD e0a0c215, the same 11 files
(schedule_read.py, test_schedule_read.py, test_schedule_splits.py, stopped_tasks with unstaged edits); snapshots
scratch/SPL-FIX1/r114/start_index.patch, start_unstaged.patch. Scratch: scratch/SPL-FIX1/r114/ (SPL-RV1's rv2/ survives: hunt.py etc).
## in progress: lane files re-run on T as found; reproducing F2, F3, F4, T1, N-a.
