# SPL-FIX2-RETURN — fixer 2 of lane SPL (C', LAW 2), whole step (R-121, R-123 stop, R-124). 2026-12-11T11:53Z. STATUS: DONE. REBUILD NEEDED.
R-121 (carried; its mutants re-run below): F1, F2, T-A/B/C, T-D equivalent, TX-A/B.
R-123: STOPPED rightly (form A moved 1,401 committed tasks) -> R-124.
R-124 BUILT (schedule_read.py): `_one_reading_a_date` -> `_one_entry_a_date`, FORM B: no date covered by two DIFFERENT entries
(range first/last or reading); exact duplicates and a recurrence occurrence equal to a one-day exception allowed (MPXJ
getExpandedExceptions read by javap). No day enumeration (strict.py: 5.5 s per two long entries).
Docstrings made true.
- Red first: r123 survivors "HIDDEN 8 of 8" -> "HIDDEN 0 of 8"; 11 new _NOT_ALLOWED cases "11 failed" on START's reader, green now.
- Pin moved BY NAME: _ALLOWED -> _NOT_ALLOWED "two exceptions that give one date alike: a holiday range and a holiday in it" (R-124).
- 4 new _ALLOWED duplicate cases. MPXJ (P2.java) on all 16 new docs: t1/t2 split, t3 one run.
- Mutants: 22 of 22 RED BY NAME (MB1 form B removed: all 11; MB4 form A; MB5; MB6 red on committed LTF files too; R-121's re-run).
- Census: 72 files / 28,173 tasks, PRE vs NOW 0 differ (vs START and vs fixer 2's PRE); calendars 634: refused 0, form A would 403.
- Fuzz 13,200 files: HIDDEN 8 -> 0; +676 judged->withheld only (+433 where MPXJ finds no stop; prototype +339 — the 94 were already
  START's span-meeting refusals). hostile.py verdicts identical.
Gate: splits 243, read 420, stopped_tasks 22, lodestar_schedule 28, progress_layout 109, progress_exports 167, deck_exports 30,
mpp_bridge 263 passed; pyz 2 lockstep reds (REBUILD NEEDED); ruff check/format clean; mypy clean; bandit 0. 3.10 = 3.13.
Files: src/schedule_forensics/reports/schedule_read.py, tests/reports/test_schedule_splits.py (+ fixer 2's test_schedule_read.py).
UNVERIFIED: MS Project's own reading (MPXJ only); the operator's file.
lead_ruling_needed: none.
