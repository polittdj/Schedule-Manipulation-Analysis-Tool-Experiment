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
