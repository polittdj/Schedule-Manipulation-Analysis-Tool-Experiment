# SPL-RV1-RETURN — re-verify 1, SECOND pass (after R-111), lane SPL (C', LAW 2) — REOPEN. REBUILD NEEDED. 2026-12-11T03:47Z
HELD (R-111 built for the class it names): H-A, H-A2, H-F, H-D now WITHHELD; MPXJ (GapSplits) SPLITS each (a real stop).
My own mutants of each condition red BY NAME in test_schedule_splits.py: (1) task cal not built, (2) project_unbuilt off,
(3) derived, (3') week, (4) exceptions + 4b-4e; over-withhold (no pause; every calendar) and no-calendar-file red. The
predecessor's 28 (V1's 24 incl. T1-T3, R-109 N1-N3, MF15) 28/28 red. Nothing else moved: table DIFFS 0 (sha unchanged);
reader before vs after R-111: only the note's words (9 files); guard 3 vs e0a0c215 OTHER 0; HOURS_UNREAD 0 on 72 files; my L1
rule vs reader vs table 0/0/0; C' by hand 274 = code, 0 done parts moved. (a): one pin moved by name (note words), none loosened.
Gate: 123/331/22/28/109/167/30 passed; pyz 2 lockstep reds; ruff/format/mypy/bandit clean; 3.10 ok.
STILL STANDS (hunt, hand-built MSPDI; no committed file reaches any — census):
- F2 PRODUCT: project CalendarUID absent/dangling while the file HOLDS calendars -> Mon-Fri default judged as known (R-111 (2)
  says default only when NO calendar). MPXJ uses "Standard"/the file's calendar, splits; reader () '', _done_part 0.727273.
- F3 PRODUCT: duplicate calendar UID — reader takes the last, MPXJ the first: hidden stop (task and project calendar).
- F4 PRODUCT: working recurrence with Occurrences and no ToDate — MPXJ works it, the reader treats it as "read exactly": hidden stop.
- T1 TEETH: `_held` numeric match (UID "07" vs 7) removed survives every lane test; then () '' shaded, MPXJ splits.
- NOTE: plain working exception with no ToDate: MPXJ throws (no oracle); the reader judges, does not withhold.
UNVERIFIED: MS Project's own reading of the hand-built shapes; operator file (R-101); MS Project's drawing of 187/269.
Notes: notes/SPL-RV1.md ("second re-verify"); scratch/SPL-RV1/rv2/.
