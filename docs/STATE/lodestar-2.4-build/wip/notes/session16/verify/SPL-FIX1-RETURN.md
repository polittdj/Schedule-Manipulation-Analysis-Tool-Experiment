# SPL-FIX1-RETURN — whole fixer step (R-99, R-102, R-109, R-111, R-114), lead A182 — DONE 2026-12-11T05:05Z. REBUILD NEEDED.
CARRIED (re-run once, green, not redone): R-99/R-102/R-109/R-111 — lane files 123/22/28/109/167/30/331 at start.
TABLE DIFF vs base (R-99; R-109/R-111/R-114 moved NO entry; splits_oracle.py/GapSplits.java untouched, regeneration green):
- Hard_File_updated.mpp 187: one run -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-17T08:00 (Wed 08-12 unworked, 8.0 h in gap)
- Hard_File_updated2.mpp 187: one run -> 08-05T08:00/08-12T08:00 ; 08-12T17:00/08-18T17:00 (same)
- Hard_File_updated2.mpp 269: one run -> 10-12T22:15/10-13T00:00 ; 10-13T18:00/10-14T00:15 (Tue 10-13 08-17 inside, 0 %)
- Hard_File_updated3.mpp 187, Hard_File_updated4 24 hour calendar.mpp 187: as updated2.
R-114 BUILT (schedule_read.py): an ALLOWLIST before any pause is judged — closed element lists, each once, exact forms, DayWorking<=>times,
range cap where read as a range, pattern elements per Type, DayType-0 days must equal the Exceptions' (MPXJ reads only those), file-level
(1) one Calendars/CalendarUID, integer unique UIDs, project resolves; consulted calendar built from that very element (integer compare);
task names its calendar once. R-111's checks folded in (_read_faithfully/_held removed); R-109's working-recurrence period kept, its
work-week/past-cap branches removed (now not allowed).
REPRODUCED first: F2, F3, F4, T1, N-a. NEW hidden stops found and closed: DayType-0 holiday vs Exceptions, holiday exception with times,
DayWorking twice, two TimePeriods, two Calendars/CalendarUID, CalendarUID twice on a task (MPXJ splits, reader "() ''").
RED: 42 + 3 + 1 new tests red on the old tree. 49 mutants red BY NAME. CENSUS: 72 files, 1868 paused tasks, 0 not allowed (teeth: 1716).
PRE vs NOW 0 differences; guard 3 OTHER 0; HOURS_UNREAD 0.
PINS (inputs only, no assert changed): PeriodFrequency->Period in two helpers; two CASES calendar 4 -> 8; one CASE project=77 -> bare.
DEVIATION: SEGMENTS_HOURS_UNREAD words kept (R-114's quoted words false for allowed-calendar hours withholds).
UNVERIFIED: MS Project's own reading of hand shapes; operator file (R-101). Notes: notes/SPL-FIX1.md; scratch/SPL-FIX1/r114/.
