# SPL-FIX1-RETURN — the whole fixer step (R-99 + R-102 + R-109 + R-111), lead A182 — DONE 2026-12-11T03:04Z. REBUILD NEEDED.
R-99 (carried; table re-verified by SPL-RV1 and green here). TABLE DIFF vs base, TASK BY TASK (old: not listed = one run; why: a
whole working day of MPXJ's calendar lies inside the gap):
- Hard_File_updated.mpp 187 -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-17T08:00 (Wed 2026-08-12 unworked)
- Hard_File_updated2.mpp 187 -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-18T17:00 (same day)
- Hard_File_updated2.mpp 269 -> 10-12T22:15/10-13T00:00 ; 10-13T18:00/10-14T00:15 (Tue 10-13 08-17, project cal; 0 %)
- Hard_File_updated3.mpp 187 and Hard_File_updated4 24 hour calendar.mpp 187: as updated2.
R-109 and R-111 changed NO table entry (splits_oracle.py / GapSplits.java untouched; regeneration test green).
R-102 (carried): docstring direction + …never_hide_one[the boundary rule]; now also says it holds for an IGNORED, not a MIS-read, shape.
R-109 (carried, green).
R-111 BUILT (src: schedule_read.py only): a pause is judged only on a calendar read FAITHFULLY, else SEGMENTS_HOURS_UNREAD — task's /
project's calendar in the file but not built; derived; week not the seven DayTypes once; an exception MPXJ reads as a recurrence
that the reader would take as a range (unless one day its pattern falls on) or a working unread one whose pattern misses its
FromDate. No project calendar at all: today's default kept. A task with no pause: judged as ever.
Reproduced H-A/H-A2/H-F/H-D first (MPXJ GapSplits split, reader "() ''"). RED: 10 cases + 8 one-day rows + words test on the old
reader (19 failed). 16 mutants red by name. Census: pre vs now 72 files / 28,173 tasks DIFFERENCES 0 (note words only);
HOURS_UNREAD 0; guard 3 vs e0a0c215 OTHER 0; bridge census unchanged.
PIN MOVED: test_schedule_read.py::test_a_withheld_task_is_named_by_its_reason_and_no_file_is_refused (note words).
WORDS: SEGMENTS_HOURS_UNREAD -> "its recorded work pauses, and its calendar cannot be read in full".
GATE: splits 123, read 331, stopped 22, schedule 28, layout 109, exports 167, deck 30; pyz 2 lockstep reds; ruff/format/mypy/bandit clean; 3.10 ok.
UNVERIFIED: operator-file probe (R-101, not attempted); MS Project's own reading of the hand-built calendars (MPXJ used;
Saturday-only week: no oracle); MS Project's drawing of 187/269. Notes: notes/SPL-FIX1.md; scratch/SPL-FIX1/r111/.
