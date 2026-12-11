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
