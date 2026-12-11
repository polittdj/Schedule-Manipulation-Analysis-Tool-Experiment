# SPL-RV1 — re-verifier after fixer 1 of lane SPL (C', LAW 2), lead A182 — NOTES AS I GO
Started 2026-12-11T01:35:12Z. T = build/wt/SPL (HEAD e0a0c215; 11 files: index = SPL.patch state, unstaged = fixer successor + R-109).
Import proof: schedule_forensics -> T/src/schedule_forensics/__init__.py. I edit no tracked file. Scratch: build/scratch/SPL-RV1/.
Read WHOLE: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-110), lanes/SPL.md,
S0/S1/C2A notes + RETURNs, SPL-V1.md/.json/RETURN, SPL-FIX1.md/RETURN.
## DONE (2026-12-11T01:48:32Z)
- (e) lane files on T, one per run (scratch/SPL-RV1/gate/SUMMARY.txt): splits "89 passed"; read "321 passed"; stopped_tasks
  "22 passed"; lodestar_schedule "28 passed"; progress_layout "109 passed"; progress_exports "167 passed"; deck_exports
  "30 passed"; test_lodestar_pyz "2 failed, 34 passed" (the two lockstep tests: REBUILD NEEDED).
- (d1)/(ii) TABLE: GapSplits.java re-run by me on the 25 .mpp (gen/new.txt), compared by my own cmp_table.py (sha by
  hashlib): "files 25 MPXJ_W 12 NO_SPLIT 13 tasks listed 300 literals 1578 missing [] DIFFS 0". The FIRST generator RE-CREATED
  from its description (gen/GapSplitsOld.java: isWorkingDate on the dates strictly between): 295 S lines (= SPL-V1's base 295)
  and DIFFS 5 = HF_updated 187, HF_updated2 187 + 269, HF_updated3 187, HF_updated4 24h 187 — nothing else. Each explained by
  R-99 by MPXJ's own calendar (gen/RawSplits.java, re-created from SPL-V1's description; gen/raw187.txt): every one of the
  five gaps "task-cal work in gap (hours): 8.0h" = the whole of that day's 8.0h (187: Wed 2026-08-12 08:00-17:00; 269: Tue
  2026-10-13 00:00-18:00, project calendar Standard, 0 %). Matches the fixer's list exactly.
- (i) MY OWN L1 implementation (my_rule.py: own XML walk, per-weekday inheritance, work weeks, dated AND recurring exceptions
  expanded by me; UNKNOWN where my calendar cannot tell), on 72 schedules = 43 tracked MSPDI + 29 tracked .mpp converted by
  the vendored MpxjToMspdi (xml/): "TOTAL files 72 with_blocks 42 tasks_with_blocks 19681 mine_split 695 reader_split 695
  mine_unknown 0 dis_reader 0 dis_table 0 reader_vs_table 0" (compare.out). Teeth of MY oracle: its strictly-between mutant
  drops [187, 269] on HF_updated2 (as written: [187, 269]).
- (d3) GUARD 3, base e0a0c215 (git archive -> scratch/base) vs head, 72 schedules, 28,173 tasks, field by field:
  only task.segments (695), task.segments_withheld (10), schedule.notes (9, exactly one added counting sentence); OTHER 0;
  refused 0 / errors 0 on both. Census of withheld: reversed 9, outside 1, HOURS_UNREAD 0 (all 72 files).
- (c) F1 reproducers re-created (c_repro.out): RawSplits 187 "8.0h" (above); 187 on the five fixtures: split, STOPPED,
  _done_part None (HF_updated 60 %: split, kept 0.5 — the stop starts after its done point, R-90); edges E1b / E1c / E6 now
  split, unshaded (were shaded 0.75 / 0.571 / 0.75 in SPL-V1). F1 GONE.
- probes (probes.py -> probes/*.xml; reader probes_reader.out; MPXJ truth = GapSplits.java run on the same XML):
  R-102 (a) a1 boundary / a2 strictly-between, recurring (weekly Wed) holiday unread: MPXJ: task on that calendar NOT split;
  reader: SPLIT (both rules), withheld '' -> the verdict moves toward a stop the file does not have (bar unshaded), never
  hides one. CONFIRMED direction.
  R-109: b1 work week Sat+Sun / b2 weekly working Saturday / b4 working exception past the cap: MPXJ split; reader
  WITHHELD HOURS_UNREAD; b3 dated control: split in both. HOLDS.
  R-102 (b) HUNT — survivors (MPXJ: split; reader: () '' = a hidden stop):
   H-A a task calendar the file holds that the reader cannot BUILD (default week with no working day; working days by dated
     exceptions, a working Saturday among them) -> _try_calendar None -> judged on the PROJECT calendar, hours read and
     "known": tasks 1 (Fri 17:00 -> Mon 08:00) and 2 (Sat 00:00 -> Sun 00:00) () ''; with 60 % / Stop 03-11: _done_part
     0.727273 = shaded across the worked Saturday with no work (control b3: None).
   H-A2 the PROJECT calendar of that shape -> defaulted Mon-Fri; a midnight-bounded pause over the working Saturday: () '',
     0.727273.
   H-F a recurring holiday with NO Occurrences element -> read as a holiday RANGE (removes time): pause over a worked Thursday
     -> () '' (my own rule shares this blind spot; MPXJ splits). UNREACHABLE through the bridge: all 11,955 exceptions of the
     29 converted .mpp carry Occurrences.
   H-D a derived task calendar listing only Saturday -> pattern from that member only (Mon-Fri lost): () ''. UNREACHABLE via
     the bridge: every task / project calendar of the 29 converted files is a base calendar with all 7 entries.
## IN PROGRESS: mutant campaign (mutants.py, copy scratch/SPL-RV1/m, mut/run.log, mut/results.jsonl).
## MUTANTS (2026-12-11T02:11:06Z; mutants.py, copy scratch/SPL-RV1/m, mut/results.jsonl; copy restored, diff -rq clean)
SPL-V1's 24 RE-CREATED from their descriptions (none NOT RE-RUN) + R-109's N1-N3 + MF15: 28 of 28 RED BY NAME on the fixed tree.
- survivors first: T1 MB (max -> finish): test_the_stoppage_rule_on_a_hand_written_schedule[a block of a second booking inside
  a longer one ...]; T2 MV (registry[...]): test_a_judged_case_withholds_no_task[a task naming a calendar ...] + the hand case;
  T3 MY (k >= days -> start date): test_an_in_progress_bar_shaded_to_its_whole_length_is_judged_at_its_finish_date.
- S1's M1-M5 and V1's MC, MD, ME, MH1, MH2, MI, MJ, MO, MW: red in test_schedule_splits.py (twin XML, the bridge per file, hand
  cases), M4 in test_lodestar_stopped_tasks.py (8). C2A-MP/MT/MQ/MU: stopped_tasks (6-9 each, incl.
  test_a_reference_schedules_unshaded_bars_are_the_tables[hard-file-updated2] for MQ); MR: test_a_bar_a_date_window_leaves_off_
  the_slide_is_neither_named_nor_counted; MS: test_compare_names_the_current_schedule_s_bars_only[current]; MX:
  test_the_page_lists_at_most_the_left_out_cap_and_counts_the_rest.
- R109-N1 (strictly-between check off): 4 x test_unread_time_a_calendar_adds_on_any_date_of_a_pause_withholds_the_task; N2
  (non-working recurrence unread): 10 (twin XML, bridges, ...); N3 (first date only): [...the Sunday only ...]; MF15 (no
  calendar XML known): test_a_pause_beside_a_day_whose_hours_are_not_read_withholds_the_task[a pause between two days off ...].
## (d4) C' BY HAND (hand_c.py, my own done point from Start/Stop/Finish seconds, my own rule's segments; base vs head done parts,
72 schedules): "shaded_base 8962 unshaded_head 274 expected 274 wrong 0" — every other task's done part equal to base's. HF
family now [187, 210] (u2, u3) / [187, 210, 403] (24h) — 187 is R-99's only addition.
## (a) the fix's diff: test counts reconcile exactly (splits 56 -> 89 = +11 CASES +11 JUDGED +5 HOURS_UNREAD +4 R-109 +2
never_hide_one; read 316 -> 321 = +5 HOURS_UNREAD/MF15 via _WITHHELD_CASES; stopped 20 -> 22): no test removed. Asserts changed:
(1) the note-sentence pin (twice, by name, reasons beside it: 4th reason; "beside" -> "over"); (2) the population oracle
(test_every_tracked_schedule_...) moved from "a working day strictly between the dates" to "a whole working day in the
instants" — a superset by construction, ordered by R-99 (187 must pass), stated in its docstring; MF16 still kills it (fixer);
(3) stopped_tasks witness set via _WITNESSES (adds 187; old two unchanged). Behaviour beyond the findings: none found — src
change is schedule_read.py only (_DayHours, _a_whole_working_day_in, R-109 check, HOURS_UNREAD, docstrings/notes words).
TX1-TX3: the false sentences are gone (grep).
## GATE: ruff "All checks passed!"; format "2253 files already formatted"; mypy "Success: no issues found in 195 source files";
bandit exit 0; 3.10.20 -I -S on a copy (web/__init__ emptied as the archive does): HF_u2 187 split, done None, withheld {210};
b1/b2/b4 HOURS_UNREAD; a1 split; non-stdlib []; 3.10 ast+compile of the three archive members ok. T: 11 files, untouched.
## FINDINGS
- SPL-RV1-F1 PRODUCT (LAW 2; R-102 (b) survivor; R-109's principle): a task's OWN calendar that the file holds but the reader
  cannot BUILD (_build_calendar -> None: a default week with no working weekday, working days by exceptions / work weeks) is
  replaced by the PROJECT calendar, its hours "known"; a project calendar of that shape is replaced by the Mon-Fri default and
  a midnight-bounded pause is judged on it. Neither is withheld. Probe h_a / h_a2: MPXJ (GapSplits on the same XML) SPLITS at
  the worked Saturday; reader () ''; _done_part 0.727273 (shaded over the Saturday; the buildable twin b3: None). Reachable
  through the bridge only if MS Project / MPXJ write such a calendar: no committed file has one (every task / project
  calendar of 29 .mpp: base, 7 entries, >= 5 working); whether MS Project accepts a default week with no working day is
  UNVERIFIED. Smallest fix in the rule's terms: a task whose calendar UID is in the file but not built (or a project
  calendar present but not built) is WITHHELD (HOURS_UNREAD) when it has a pause, never judged on another calendar.
- N1 NOTE: H-F (a recurrence with no <Occurrences> read as a holiday RANGE: removes time, hides a stop; my own rule shares it)
  and H-D (a derived task calendar listing one weekday) also hide a stop, but neither is reachable through the bridge
  (11,955 of 11,955 exceptions carry Occurrences; no task uses a derived calendar). Direct .xml only (operator: not now).
- N2 NOTE (R-102 (c)): Hard_File_updated4 24h 187 is "stopped" on its TASK calendar (Standard 08-17) while its booking worked
  06:00-08:00 and 17:00-23:00 that Wednesday (MPXJ getWorkSplits) — the page's "the file records that work on them stopped for
  a working day or more" is LODESTAR's reading there; the bar is unshaded (safe direction).
- N3 NOTE: the proxy refused www.google.com:443 ~29 times during my runs (python/java std-lib only; no browser of mine).
## UNVERIFIED: MS Project's own drawing of 187 / 269; whether MS Project accepts / writes an unbuildable calendar (F1's reach);
the operator-file probe (R-101: file gone); export byte-identity through the server for unstopped schedules NOT RE-RUN (done
parts equal on 8,688 tasks; F3 digests green).
STATUS: REOPEN (F1). 2026-12-11T02:11:06Z

# ===== second re-verify (SPL-RV1, second instance, after R-111) — started 2026-12-11T03:04:33Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-113, R-111
whole), lanes/SPL.md, SPL-FIX1.md (all four instances) + RETURN, my predecessor's notes above. S0/S1/C2A/V1 carried through the
predecessor's reading (its mutants.py re-creates V1's 24 from SPL-V1.json). Import proof: schedule_forensics ->
.../wt/SPL/src/schedule_forensics/__init__.py. T: HEAD e0a0c215, the same 11 files; R-111's delta = T vs (index +
scratch/SPL-RV1/unstaged.diff of 01:35Z) rebuilt in scratch/SPL-RV1/rv2/pre: ONLY schedule_read.py, test_schedule_read.py,
test_schedule_splits.py moved (splits_oracle.py, GapSplits.java, lodestar_schedule.py, lodestar_studio.py, stopped_tasks SAME).
Scratch: scratch/SPL-RV1/rv2/.
## H-A / H-A2 / H-F / H-D (probes.py re-run on T, rv2/probes_reader.out; MPXJ GapSplits.java on the same XML, rv2/probes_mpxj.out)
- reader NOW: h_a uid 1 + 2, h_a2, h_d, h_f -> segments [] withheld 'its recorded work pauses, and its calendar cannot be
  read in full' (were () '' at 02:11Z). MPXJ: h_a S 1 + S 2, h_a2 S 1, h_d S 1, h_f S 1 = a stop in each. WITHHELD where
  MPXJ stops: HOLDS. b1/b2/b4 still withheld, b3 control split = MPXJ; a1/a2 (recurring holiday ignored): reader split, MPXJ
  (task 1 on cal 5) not split -> R-102's direction unchanged.
## NOTHING ELSE MOVED (03:06-03:12Z; rv2/)
- (a) R-111's test delta (rv2/r111_tests.diff): ONE existing assert line changed = the note-sentence pin of
  test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused ("over a day whose working hours are not read" -> "on a
  calendar this program cannot read in full"), by name, reason beside it, old line in the comment chain (R-111 ordered the words
  widened); one docstring sentence extended. Every other line ADDED (_WITHHELD_CASES += splits.UNFAITHFUL). No assert deleted
  or loosened. src delta = schedule_read.py only (rv2/r111_src.diff): _recurrence_falls_on, _read_exactly, _lenient_uid, _held,
  _read_faithfully, _stoppage(faithful=), _worked_segments(project_unbuilt=), the reason's / note's / docstrings' words.
- TABLE: splits_oracle.py sha 3800ab29... == pre-R-111; cmp_table on the generator's output: "files 25 MPXJ_W 12 NO_SPLIT 13
  tasks listed 300 literals 1578 missing [] DIFFS 0" (the regeneration TEST re-runs Java below).
- head2.pkl (the reader now, 72 schedules, "refused 0 errors 0") vs head.pkl (before R-111): only schedule.notes on 9 files,
  each exactly the counting sentence's new words; OTHER 0. Withheld census now: reversed 9, outside 1, HOURS_UNREAD 0.
- GUARD 3 vs base e0a0c215 (compare2.py): "files 72 tasks compared 28173 {task.segments 695, schedule.notes 9,
  task.segments_withheld 10} OTHER [] 0". MY OWN L1 rule vs reader vs table: "tasks_with_blocks 19681 mine_split 695
  reader_split 695 mine_unknown 0 dis_reader 0 dis_table 0 reader_vs_table 0".
- C' BY HAND (hand_c2.py on dp_head2.pkl): "shaded_base 8962 unshaded_head 274 expected 274 wrong 0"; done parts before R-111
  vs now: 72 files, moved 0.
## MUTANTS (03:08-03:40Z; rv2/mutants2.py imports the predecessor's mutants.py, copy rv2/m fresh from T, results
rv2/mut/results.jsonl; control "123 passed"; copy restored, diff -rq src/tests clean). 41 mutants, 40 RED BY NAME, 1 SURVIVOR.
- The predecessor's 28 (V1's 24 re-created incl. T1-T3, R109-N1..N3, MF15): 28 of 28 RED, by the same names as at 02:11Z
  (e.g. T1 …hand_written_schedule[a block of a second booking…]; T2 …judged_case_withholds_no_task[a task naming a calendar…]
  + now also …cannot_read_faithfully…; T3 …shaded_to_its_whole_length_is_judged_at_its_finish_date; MF15 …beside_a_day…[a
  pause between two days off…]). None NOT RE-RUN.
- MINE for R-111's four conditions, each red BY NAME in test_schedule_splits.py:
  R111-1 (1) task calendar held/not built -> project's: …cannot_read_faithfully_withholds_the_task[a task's calendar the file
  holds that the reader cannot build]; R111-2 (2) project_unbuilt=False: …[a project calendar the file holds that the reader
  cannot build]; R111-3 (3) derived taken as faithful: …[a derived calendar that lists all seven days]; R111-3b week check off:
  …[a calendar whose week lists Saturday only] + […no week at all]; R111-4 (4) every exception exact: the exception cases;
  R111-4b/4c/4d/4e (sub-parts of (4)): red (4d also on the twin / LTF bridges); R111-5 withhold with NO pause: every task-3
  assert; R111-6 every calendar unfaithful: twin + bridges (over-withhold); R111-7 no-calendar file withholds:
  …judged_case_withholds_no_task[a file with no project calendar…].
- SURVIVOR R111-8: `_held` matching UID by TEXT only (drop the numeric match): splits/read/stopped all green. BEHAVIOUR (hunt
  x10, task CalendarUID 7, its calendar written <UID>07</UID>, working Saturday): mutant -> () '' _done_part 0.727273 (shaded);
  tree -> withheld; MPXJ (GapSplits / EffCal: task cal 7 "C07", Sat 8.0 h) SPLITS. A hidden stop on a LAW 2 guard: TEETH.
## HUNT (R-102 (b) / R-111, rv2/hunt.py -> rv2/hunt/*.xml; reader rv2/hunt_reader.out; MPXJ GapSplits rv2/hunt_gapsplits.out
and EffCal.java (default + each task's effective calendar, hours/day) rv2/hunt_effcal.out; C' rv2/hunt_c.out with 60 % and
Stop 03-11 17:00). Pause Fri 17:00 -> Mon 08:00 (or Sat 00:00 -> Sun 00:00 "b") over Saturday 03-08:
- P1 PRODUCT: the project's CalendarUID ABSENT or DANGLING while the file HOLDS calendars -> the reader uses the Mon-Fri default
  and judges it as known (absent = faithful). MPXJ's default is the file's "Standard" (x1b, x2b) or its only calendar "Night"
  (x3b): Saturday 8.0 h -> SPLIT. Reader x1b/x2b/x3b: () '' -> _done_part 0.727273, unshaded_why '' = shaded over a worked day
  with no work. (x1/x2/x3, Fri 17:00 -> Mon 08:00: withheld only because the default's HOURS are unknown, MF15's path.)
  R-111 (2)'s own words: "the Mon-Fri default is used only when the file holds NO calendar at all" — the build keeps it whenever
  the project's calendar is not in the file. Control x12 (no calendar at all): MPXJ "Standard" Mon-Fri, no split = reader.
- P2 PRODUCT: two <Calendar> with ONE UID — the reader keeps the LAST (_calendars_by_uid), MPXJ the FIRST: x4 (task's cal 5,
  first works Saturday) and x6 (project's cal 1): MPXJ SPLIT, reader () '' -> 0.727273 shaded. (x5, reversed order: reader
  split, MPXJ not = the safe direction.)
- P3 PRODUCT: a WORKING weekly recurrence (Saturday) with a FromDate, Occurrences 3 and NO ToDate (x7): MPXJ expands it (Sat
  03-08 9.0 h) and SPLITS; the reader reads none of it (no period -> nothing unread, _read_exactly True "neither reads a day of
  it" — FALSE: MPXJ reads it) -> () '' -> 0.727273 shaded. (SPL-FIX1's Q1 "From or To absent -> MPXJ drops it" is refuted for
  this shape.)
- N-a NOTE: a PLAIN working exception with no ToDate (x8): MPXJ 16.2.0 THROWS (NullPointerException in getException) — no
  oracle; the reader ignores it and judges () '' (a guess, not a withhold).
- x9 control (dated DayType-0 working Saturday): reader split = MPXJ split. x10/x11 (UID 07 / 01): reader withholds, MPXJ
  splits — safe (conservative).
- REACH: census rv2/hunt_census.py on the 72 committed schedules: no dangling project CalendarUID, no duplicate calendar UID,
  0 of 19,312 exceptions missing From/To; one file without CalendarUID (tests/fixtures/mspdi/commercial_construction.xml) holds
  NO calendar (the default is right there). Hand-written / other-tool MSPDI only — the same reach R-111 ruled for H-A..H-D.
## GATE (03:40-03:46Z, rv2/gate/SUMMARY.txt; one file per run on T): splits "123 passed"; read "331 passed"; stopped_tasks
"22 passed"; lodestar_schedule "28 passed"; progress_layout "109 passed"; progress_exports "167 passed"; deck_exports
"30 passed"; test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build,
test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (lockstep: REBUILD NEEDED). ruff "All checks passed!";
format "2253 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0.
3.10.20 -I -S -B on a copy (rv2/py310, web/__init__ emptied as the archive does): HF_u2 187 split as the table, done None,
withheld {210}; b1/b2/b4 withheld; a1 split; h_a / h_a2 / h_d / h_f withheld; non-stdlib []; the three archive members compile.
T: the same 11 files; one ignored .pyc written by my gate run (03:43Z) removed.
## FINDINGS (second re-verify)
- SPL-RV1-F2 PRODUCT (LAW 2, R-102 (b) / R-111 (2)): project CalendarUID absent or dangling while the file holds calendars ->
  Mon-Fri default judged as known; MPXJ uses "Standard" / the file's calendar and splits (x1b, x2b, x3b); 0.727273 shaded.
- SPL-RV1-F3 PRODUCT (LAW 2, R-111 class): duplicate calendar UID — reader last, MPXJ first (x4 task, x6 project): hidden stop.
- SPL-RV1-F4 PRODUCT (LAW 2, R-111 (4) class): a working recurrence with no ToDate (Occurrences given) — MPXJ expands it, the
  reader reads nothing and calls it "read exactly" (x7): hidden stop.
- SPL-RV1-T1 TEETH (LAW 2 guard): R111-8 (_held by text only) survives every lane test; behaviour x10: () '' 0.727273 vs tree
  withheld, MPXJ splits.
- N-a NOTE: a plain working exception with no ToDate: MPXJ throws (no oracle); the reader judges () '' (not withheld).
- HELD: H-A/H-A2/H-F/H-D withheld and MPXJ stops in each; R-111's four conditions + the over-withhold mutants red by name;
  the predecessor's 28 red; table DIFFS 0; guard 3 OTHER 0; census HOURS_UNREAD 0; C' 274 = hand; nothing else moved;
  (a) one pin moved by name (note words, R-111), no assert deleted or loosened, src beyond the findings: none.
- No committed file reaches F2-F4 / T1 (census: hunt_census.py). UNVERIFIED: MS Project's own reading of every hand-built
  shape (MPXJ is the oracle); operator file (R-101); MS Project's drawing of 187 / 269.
STATUS (second re-verify): REOPEN (F2, F3, F4, T1). 2026-12-11T03:47Z

# ===== third re-verify (R-114) — SPL-RV1, third instance — started 2026-12-11T05:05:51Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A182.md (R-101..R-115, R-114 whole), A181's R-78..R-99 lane rulings
(R-80, R-83, R-85, R-86, R-90, R-95, R-99), lanes/SPL.md, SPL-FIX1.md (R-114 instance whole; earlier instances through this
file's predecessors) + RETURN, my two predecessors' notes above. Scratch: scratch/SPL-RV1/rv3/. Lens: R-114's last bullet.
Import proof: schedule_forensics -> /tmp/claude-0/s/194192913051/scratchpad/build/wt/SPL/src/schedule_forensics/__init__.py. T snapshot: rv3/lane_head.diff, rv3/unstaged.diff (sha above in shell).
## LENS (i) — the reader's calendar code read line by line against the check (05:12Z)
Read: _calendars_by_uid, _exception_range, _build_calendar, _try_calendar, _DayHours (+_spans/_read/_exception/on),
_a_whole_working_day_in, _recurrence_falls_on, _read_exactly, the R-114 block (_children, _leaf, _whole, _allowed_period,
_allowed_times, _dated_days_agree, _allowed_shape, _allowed_calendars), _stoppage, _worked_segments, _read_task's CalendarUID,
read_mspdi's registry / sources / named_twice; MPXJ by javap (scratch/SPL-FIX1/r114/MSPDIReader.javap: getTaskCalendar =
getCalendarByUniqueID(BigInteger.intValue()), no special case for -1; readCalendar setUniqueID(NumberHelper.getInteger(BigInteger))).
CONSULTED BUT NOT COVERED (each built, rv3/hunt3.py -> rv3/hunt/*.xml; reader rv3/hunt3_reader.out; MPXJ GapSplits.java
rv3/hunt3_gapsplits.out + controls rv3/hunt3_c.out). Pause Fri 03-07 17:00 -> Mon 03-10 08:00 over Saturday (unless said):
 U1 the task's CalendarUID < 0 is mapped to "the project's" BEFORE the check (_read_task) — MPXJ looks the number up:
    y1 (task -2, calendar -2 works Sat), y1b (task -1, calendar -1, no BaseCalendarUID elements): MPXJ SPLIT; reader "() ''",
    _done_part 0.727273 (60 %, Stop 03-11). Control z1 (task 2): both split.
 U2 UIDs compared as UNBOUNDED integers; MPXJ takes BigInteger.intValue() (32-bit wrap) for a calendar's UID and a task's
    CalendarUID: y2 (task 4294967303 -> MPXJ calendar 7, works Sat), y2b (calendar UID 4294967303, task 7), y2d (calendar
    4294967303 then 7): MPXJ SPLIT, reader "() ''" 0.727273. (y2c, the other order: both no split.)
 U3 an Exception's <Name> is in the closed list but never checked as a leaf; _build_calendar / _DayHours read Exceptions and
    WorkingTimes with RECURSIVE iter(): y3 (a Saturday holiday nested in another exception's Name, on a Mon-Sat calendar),
    y4 (a WorkingTime 17:00-18:00 nested in a working Saturday's Name; pause Fri 17:00 -> Sat 17:30): MPXJ SPLIT (it reads
    neither), reader "() ''" 0.727273. Controls z3 / z4 (plain Name): both split.
 U4 _leaf / _text STRIP the text before the exact-form match; MPXJ does not parse a padded date or time and drops it:
    y6 (a Saturday holiday whose dates are padded): MPXJ SPLIT; y7 (Saturday 08-12 and " 13:00:00 "-17:00; pause Fri 17:00 ->
    Sat 12:30): MPXJ SPLIT (its Saturday 08-12); reader "() ''" 0.727273 each. Controls y8c / z7 (unpadded): both no split.
 U5 _allowed_period checks DATES; _exception_range compares DATETIMES: a one-date period whose ToDate time is before its
    FromDate time is read as NOTHING, and not as unread: y8 (working Saturday From 03-08T12:00 To 03-08T08:00): MPXJ SPLIT,
    reader "() ''" 0.727273. Control y8b (00:00 / 23:59): both split.
 Agreed (no finding): y5 / y5b xsi:nil on <Exceptions> / <TimePeriod>: MPXJ reads the holiday (no split) = reader.
 REACH (rv3/census3.py on the 72 committed schedules): U1 0 (4,371 task CalendarUIDs are negative, ALL -1, and no calendar has a
 negative UID); U2 0 (no UID outside 32 bits); U3 0 (no exception Name holds an element); U4 107 padded leaves, ALL <Name>
 (no working time); U5 0 (45,495 periods). So no committed file reaches U1-U5: hand-written / other-tool MSPDI only — the same
 reach as F2-F4. NOT covered by the lens and NOT hunted further (R-114: stop chasing shapes): the non-calendar first-vs-last
 reads the fixer named (<Tasks>, <Assignments>, a task's <UID>) — NOTE only.
## (ii) INSIDE THE ALLOWLIST: the predecessor's hunt re-run on T (05:17Z; rv3/rv2hunt_reader_now.out)
 F2 x1/x2/x3 + x1b/x2b/x3b, F3 x4/x6 (and x5), F4 x7, T1 x10, x11 (01), N-a x8: each WITHHELD (SEGMENTS_HOURS_UNREAD),
 _done_part None at 60 % (was 0.727273). MPXJ (rv2/hunt_gapsplits.out, re-run x8 / x9 alone now): x1..x4, x6, x7, x10, x11 SPLIT
 = a stop; x8 THROWS (NPE); x5 no split (withheld: conservative). Controls: x9 split = reader split; x12 (no calendar) no split =
 reader judged (shaded 0.727273, as MPXJ). HOLDS. My own hand cases (lens (i)): the allowed controls z1 / z3 / z4 / y8b split in
 both, y8c / z7 / y2c no split in both; the U1-U5 cases are the disagreements above.
## (iii) CENSUS (fixer's census_r114.py read whole, run by me on T): "TOTAL files 72 | tasks with a pause 1868 | rejected 0 |
 HOURS_UNREAD by the reader 0"; teeth (census_teeth.py, <Name> out of the list): "rejected 1716". HOLDS.
## (iv) NOTHING MOVED ON AN ALLOWED CALENDAR: head3.pkl (T now) vs rv2/head2.pkl (after R-111): 72 files, 0 differing. GUARD 3 vs
 base e0a0c215: "GUARD3 files 72 tasks compared 28173 {task.segments 695, schedule.notes 9, task.segments_withheld 10} OTHER [] 0".
 MY OWN L1 rule vs reader vs table: "tasks_with_blocks 19681 mine_split 695 reader_split 695 mine_unknown 0 dis_reader 0
 dis_table 0 reader_vs_table 0". C' BY HAND (hand_c3.py): "shaded_base 8962 unshaded_head 274 expected 274 wrong 0".
 splits_oracle.py sha 3800ab29... (= before R-111 and R-114); GapSplits.java, splits_oracle.py, lodestar_schedule.py,
 lodestar_studio.py: no unstaged diff. Regeneration test: in the gate below.
## (a) R-114's diff (rv3/r114_*.diff = (index + SPL-FIX1's start_unstaged.patch, rebuilt in rv3/pre114) vs T now; the index
 sha = start_index.patch's): tests — 15 removed lines in test_schedule_splits.py, ALL inputs (the _mspdi signature, the
 <PeriodFrequency> helper text -> <Period>, calendar=4 / _UNSTATED_WEDNESDAY -> calendar=8 / _recurring(8, working=True),
 project=77 -> bare=True), each expected value unchanged and the reason beside it; test_schedule_read.py: +4 lines only
 (NOT_ALLOWED, FILE_NOT_ALLOWED into _WITHHELD_CASES); stopped_tasks: no change. No assert deleted or loosened. src: schedule_read.py
 only. Behaviour beyond the findings on the population: none (head3 == head2). DEVIATION carried for the lead (the fixer's):
 SEGMENTS_HOURS_UNREAD's words not changed to R-114's quoted words.
## GATE (05:19Z; rv3/gate/SUMMARY.txt, one file per run on T): splits "184 passed" (regeneration test ran, no skip:
 table DIFFS 0 by the lane's guard 1); read "380 passed"; stopped_tasks "22 passed"; lodestar_schedule "28 passed";
 progress_layout "109 passed"; progress_exports "167 passed"; deck_exports "30 passed"; test_lodestar_pyz "2 failed, 34 passed"
 = test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim
 (lockstep: REBUILD NEEDED).
## in progress: mutants3.py all (18 of mine for R-114's named conditions + the predecessors' 28) on copy rv3/m -> rv3/mut/.
## (v) MUTANTS (rv3/mutants3.py, copy rv3/m, rv3/mut/results.jsonl + run.log; copy restored, diff -rq src/tests clean):
 46 of 46 RED BY NAME, 0 NOT RE-CREATED. MINE for R-114's named conditions, R1-R18 (two <Calendars>; CalendarUID twice; duplicate
 UID; dangling project UID read as no calendar; built-identity check off; INTEGER compare -> TEXT (T1) ->
 …not_allowed_withholds_the_task[a calendar the task names 70 …]; check skipped for the project calendar; for a base (derived
 allowed); element outside the lists; element twice; date form; pattern elements; working day with no times; WorkWeeks listed;
 over-withhold with no pause; _read_exactly off; DayType-0 agreement off; named-twice off): each red in test_schedule_splits.py
 by its R-114 / R-111 case (names in run.log). The predecessors' 28 (V1's 24 incl. T1-T3, R109-N1..N3, MF15): 28 of 28 RED by
 the same names as at 02:11Z / 03:40Z.
## STATICS: ruff "All checks passed!"; format "2253 files already formatted"; mypy "Success: no issues found in 195 source files";
 bandit exit 0. 3.10.20 -I -S -B on a copy (rv3/probe310.out): every y / z / x hand case = 3.13's answer (U1-U5 hidden stops too);
 HF_u2 187 split, done None, withheld [210]; non-stdlib ['__main__']. T untouched (git diff HEAD sha = start; same 11 files).
## FINDINGS (third re-verify)
- SPL-RV1-U1..U5 PRODUCT (LAW 2; R-114's lens (i): the allowlist is NOT complete — the reader consults five things the check
  does not cover; each a hidden stop, MPXJ splits, the reader "() ''", C' 0.727273 shaded): U1 a negative task CalendarUID mapped to
  the project's before the check (MPXJ looks the UID up); U2 UIDs beyond 32 bits (MPXJ intValue wraps); U3 an Exception's <Name>
  not leaf-checked while iter() reads nested Exception / WorkingTime; U4 padded dates / times stripped then passed (MPXJ drops
  them); U5 a one-date period whose ToDate time precedes FromDate's: allowed by dates, read as nothing (not as unread).
  REACH: none on the 72 committed files (census3). Fix in R-114's own terms ((1) integer compare as MPXJ's; (3) every leaf
  exact, unpadded, element-free; the period read as it is checked). Constraint for the fixer: the 4,371 committed task
  CalendarUID -1 must stay allowed (no calendar of the population has a negative UID).
- HELD: (ii) F2/F3/F4/T1/N-a withheld, MPXJ stop or throw; (iii) census rejected 0 (teeth 1716); (iv) head3 == head2, guard 3
  OTHER 0, my L1 rule 0/0/0, C' 274 = hand, table regen green; (v) 46/46; (a) inputs-only pins, no assert loosened.
- NOTE: SEGMENTS_HOURS_UNREAD words kept (fixer's deviation, lead's at carry-in). NOTE: non-calendar first-vs-last reads
  (<Tasks>, <Assignments>, task <UID>) not covered by R-114's scope (fixer's own note) — not hunted.
UNVERIFIED: MS Project's own reading of the hand shapes (MPXJ is the oracle); operator file (R-101); MS Project's drawing of 187/269.
STATUS (third re-verify): REOPEN (U1-U5). 2026-12-11T05:43:44Z

# ===== fourth re-verify (R-117) — SPL-RV1, fourth instance — started 2026-12-11T07:24:15Z =====
Read whole: _COMMON-S16.md, STAGE-RULES.md, LEAD-RULINGS-A181.md (R-74..R-100), LEAD-RULINGS-A182.md (R-101..R-118, R-117 whole),
lanes/SPL.md, SPL-FIX1.md R-117 section + RETURN, my three predecessors' notes above (S0/S1/C2A/V1 carried through them).
Import proof: schedule_forensics -> /tmp/claude-0/s/194192913051/scratchpad/build/wt/SPL/src/schedule_forensics/__init__.py.
T: HEAD e0a0c215, same 11 files; index sha 351c78b1 == SPL-FIX1 r117/start_index.patch (index untouched since); git diff HEAD
sha 126b8854…; snapshot rv4/schedule_read.NOW.py. Scratch: scratch/SPL-RV1/rv4/.
## (a) R-117's diff (rv4/pre117 = index + SPL-FIX1 start_unstaged.patch; its schedule_read.py sha b24fc73d = the fixer's PRE):
 test_schedule_read.py +2 lines (READ_APART into _WITHHELD_CASES); test_schedule_splits.py +273 / -7, the 7 removed lines = the
 `_task(calendar:)` and `_file(...)` signatures (int -> int | str, `over=` added, default unchanged), one comment
 (_allowed_shape -> _read_calendar), `names` typed, `_shapes` over `over` (default = _OVER_SATURDAY) — NO assert removed or changed;
 stopped_tasks: no change. src: schedule_read.py only (+484 / -331).
## LENS (i) ONE TRAVERSAL — executable, three ways (rv4/trace4.py -> trace4.out; teeth rv4/trace4_teeth*.py -> *.out)
 A STATIC (AST call graph from _worked_segments, 43 functions reachable): the only ElementTree calls in it are
   _calendar_file findall x3 (root's Calendars / CalendarUID, a calendar's UID — direct children), _leaf .text,
   _text (find/.text: on TimephasedData blocks only, see B), _worked_segments (Assignments / TimephasedData). Product calendar
   functions reachable (_calendars_by_uid, _build_calendar, _try_calendar, _exception_range, _bool, _int): NONE.
   Iteration over an element (not a call) happens only in _children, _allowed_times, _read_calendar (WeekDays,
   Exceptions) and _calendar_file (direct children; each closed-list / leaf checked) — read line by line.
 B DYNAMIC (sys.setprofile while _worked_segments runs; 72 committed + 81 hand-built XML = 153 inputs, refused 0): every
   calendar element touched is touched by _allowed_period, _calendar_file, _children, _leaf, _read_calendar,
   _read_exception, _uid — "calendar-element touches OUTSIDE the validated set: 0". TEETH (in-memory mutant: _judged_on
   judges on _build_calendar of the source element): OUTSIDE = _build_calendar / _text / _int / _bool / _exception_range on
   Calendar, WeekDay, Exception, TimePeriod, WorkingTime (millions) -> RED.
 C CONTENT (every SchedCalendar _build_calendar returns replaced by other weekdays / no holidays, same uid): judgement moved
   on 0 of 153 inputs; replacing the RECORD's week instead moves 29. TEETH (same mutant as B): moved on 30 -> RED.
 => the product path (_calendars_by_uid / _build_calendar / _try_calendar, still reading the XML with strip + iter) is
   consulted by the judgement ONLY as a gate (registry membership + element IDENTITY in _judged_on), which can only
   WITHHOLD; the judgement's content comes from the record alone. HOLDS. (SPL-FIX1's stated scope, measured.)
 Shape hunted only as a check of (i): NAMESPACES (the parse strips every namespace — is that MPXJ's walk?) rv4/hunt/ns1-3
   (y8c's Saturday holiday moved into a foreign ns / xmlns="" / a prefixed container) + ns5 control (no ns at all): reader
   () '' 0.727273, MPXJ GapSplits "no split" on all four = AGREE (MPXJ normalises namespaces too). No finding.
## (ii) U1-U5 (rv3/hunt/*.xml re-run on T now: rv4/reader_cases.out; MPXJ: GapSplits.java compiled by me from T into rv4/jcls,
 one JVM per file: rv4/mpxj_cases.out): y1, y1b (U1), y2, y2b, y2d (U2), y3, y4 (U3), y6, y7 (U4), y8 (U5): WITHHELD
 SEGMENTS_HOURS_UNREAD, done60 None (were "() ''" 0.727273); MPXJ SPLITS each (a stop). y2c withheld, MPXJ no split
 (conservative). Agreed, unchanged: y5 / y5b / y8c / z7 "() ''" = MPXJ no split; y8b / z1 / z3 / z4 split = MPXJ split.
## (iii) CENSUS (SPL-FIX1 census_r117.py read whole, run by me on T): "files 72 | tasks with a pause 1868 | rejected 0 |
 HOURS_UNREAD by the reader 0"; teeth a (<Name> out of the exception list): "rejected 1716" AND the reader's own HOURS_UNREAD
 1716 (the census's count = the reader's output). GUARD 3 (rv4/compare4.py: T now vs base e0a0c215): "files 72 tasks compared
 28173 {task.segments 695, schedule.notes 9, task.segments_withheld 10} OTHER [] 0"; head4.pkl == rv3/head3.pkl (before R-117)
 on 72 of 72 files. MY OWN L1 rule vs reader vs table: "tasks_with_blocks 19681 mine_split 695 reader_split 695 mine_unknown 0
 dis_reader 0 dis_table 0 reader_vs_table 0". C' BY HAND (rv4/hand_c4.py): "shaded_base 8962 unshaded_head 274 expected 274
 wrong 0"; done parts vs before R-117: moved 0. Withheld census: reversed 9, outside 1, HOURS_UNREAD 0.
## in progress (iv): rv4/mutants4.py all on MY copy rv4/m (control "204 passed, 1 deselected") -> rv4/mut_run.log, mut/results.jsonl.
 NOTE: the proxy refused www.google.com:443 (16 + 1) during my python runs — std-lib only, no browser of mine: not this lane.
## (iv) MUTANTS (07:46-08:25Z; rv4/mutants4.py on MY copy rv4/m — src + tests copied from T, the rest symlinked; control
 "204 passed, 1 deselected"; the runner restores and byte-checks after each; final diff -rq m/src|tests vs T: clean;
 results rv4/mut/results.jsonl, table rv4/mut_table.txt). 69 mutants: 68 RED BY NAME, 1 SURVIVED (K1), 0 NOT RE-CREATED.
 - The predecessors' 28 (V1's 24 incl. survivors T1, T2, T3; R109-N1..N3; MF15): 28 RED (T1 …hand_written_schedule[…];
   T2 …judged_case_withholds_no_task[a task naming a c…]; T3 …shaded_to_its_whole_length_is_judged_at_its_finish_date;
   MF15 …beside_a_day_whose_hours_are_not_read_withholds_the_task[a…]; C2A-* in test_lodestar_stopped_tasks.py). MW, T2,
   R109-N2, MF15 re-anchored (SPL-FIX1's anchors, read by me against the new code: same meaning).
 - R-114's R1-R18 (re-created on the new code): 18 RED. R-117's U1a..U5 (14): 14 RED.
 - MINE, one per R-117 condition, written from R-117's words: K2 time leaves stripped -> …could_part…[a working time that is
   padded]; K3 period dates stripped -> […a holiday whose dates are padded]; K4 Name/GUID not leaves -> …not_allowed…[a leaf
   element that holds an element] + 2; K5 period order not judged -> […an exception whose ToDate is before its FromDate] + 1;
   K6 bound 2**63 -> …could_part…[a task naming 2**32 + 7] + 2; K7 padded task reference -> […a task's CalendarUID padded];
   K8 project CalendarUID lenient -> […the project's CalendarUID padded]; K9 flag "01" -> […a weekday's DayWorking written 01].
 - K1 SURVIVED (the judgement's day sets taken from the PRODUCT's _try_calendar of the source element — the second traversal):
   EQUIVALENT, shown (rv4/k1_equiv.py): on 157 inputs (72 committed + 85 hand-built) K1 in memory moves the judgement on 0;
   for 20,389 judged tasks the record's day sets == the product calendar's (0 differ); by construction too (read line by line):
   an allowed calendar has one member (BaseCalendarUID -1 / none, no negative UID to chain to), exact unpadded leaves, no
   nested element (every container closed-listed, every leaf leaf-checked), From <= To, ranges under the cap — on which
   _build_calendar's day sets and _judging_calendar's are the same formula on the same days; a not-allowed calendar never
   reaches the line (read None). NOTE (not TEETH: no behaviour moves): no test pins "one traversal" itself; trace4's B/C are
   the instrument that does, and they go red on K1's twin (above).
## R-102 / R-109 / R-111 / R-114 hand cases re-run on T (rv4/reader_probes.out; MPXJ rv4/mpxj_probes.out)
 b1, b2, b4 (R-109 hidden stops), h_a, h_a2, h_d, h_f (R-111), x1-x4, x6, x7, x10, x11 (R-114): WITHHELD; MPXJ splits each.
 x5 withheld, MPXJ none (conservative); x8 withheld, MPXJ THROWS. b3, x9 split = MPXJ; x12 "() ''" = MPXJ none.
 The pass-1 probes a1 / a2 now withhold task 1 (their <PeriodFrequency> is not in the schema list — R-114). R-102 (a) REBUILT
 in an ALLOWED shape (<Period>1</Period>; rv4/hunt/r102_*): task 1 (calendar 5, an unread weekly Wednesday HOLIDAY) — reader
 SPLITS on both the boundary rule (a1: pause Wed 08:00 -> 17:00) and the strictly-between rule (a2: Tue 17:00 -> Thu 08:00);
 MPXJ does NOT split task 1 (it reads the holiday): the verdict moves toward a stop the file lacks (bar unshaded), never hides
 one. Task 2 (project calendar, no holiday): split by both. R-102's direction HOLDS.
## (e) GATE on T (08:28-08:33Z, rv4/gate/SUMMARY.txt, one file per run, -rs): splits "205 passed" (no skip: the Java
 regeneration ran — table DIFFS 0 asserted; splits_oracle.py sha 3800ab29 unchanged); read "396 passed"; stopped_tasks "22
 passed"; lodestar_schedule "28 passed"; progress_layout "109 passed"; progress_exports "167 passed"; deck_exports "30 passed";
 test_lodestar_pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build,
 test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (schedule_read / lodestar_schedule / lodestar_studio
 differ: REBUILD NEEDED). ruff "All checks passed!"; format "2253 files already formatted"; mypy "Success: no issues found in
 195 source files"; bandit exit 0 (nosec warnings only). 3.10.20 -I -S -B on rv4/py310 (web/__init__ emptied): 130 lines
 (every hand case's segments + withheld, HF_u2 187 split / done None / withheld [210]) IDENTICAL to 3.13 on T; non-stdlib
 ['__main__']. Table: Hard_File_updated / 2 / 3 / 4-24h 187 split in MPXJ_W; 187 unshaded by hand = by the code on every HF file.
 T: 11 files, git diff HEAD sha 126b8854 (= start), index 351c78b1 (= start); one ignored .pyc a gate subprocess wrote at
 08:29:31 (reports/__pycache__/schedule_read.cpython-313.pyc) removed.
## FINDINGS (fourth re-verify) — none PRODUCT, none TEETH
- HELD (i): ONE traversal for the pause judgement — static 0 product-calendar functions reachable, dynamic 0 calendar-element
  touches outside the validated reading on 153 inputs, product content replaced moves 0 (each instrument red on the K1 twin).
  The product calendar path still reads the XML for every other number (SPL-FIX1's stated scope): consulted by the judgement
  only as an identity gate that can only withhold.
- HELD (ii) U1-U5 withheld, MPXJ splits each (y2c: none, conservative). (iii) census rejected 0 / 1,868 paused (teeth 1,716),
  table DIFFS 0, guard 3 OTHER 0, C' 274 by hand = code. (iv) 68 of 69 red by name; K1 survivor EQUIVALENT (shown).
- NOTE K1: "one traversal" is held by structure, not by a test (equivalent today: no test can see it). If the product path is
  ever changed, nothing would show the judgement re-coupled to it; trace4.py B/C is the check that would.
- NOTE carried: SEGMENTS_HOURS_UNREAD keeps its words, not R-114's quoted ones (fixer's deviation, lead's at carry-in); R-111 N2.
- NOTE: proxy refusals to www.google.com:443 during my runs: not mine (std-lib python / java only, no browser).
UNVERIFIED: MS Project's own reading of the hand-built shapes (MPXJ is the oracle; it throws on x8); the operator's file (R-101);
MS Project's drawing of 187 / 269; the export byte-identity through the server for unstopped schedules (done parts equal).
STATUS (fourth re-verify): PASS. 2026-12-11T08:34Z
