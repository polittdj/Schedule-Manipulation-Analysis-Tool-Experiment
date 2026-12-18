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
