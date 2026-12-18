# D2a FIXER RETURN (A176, G1) — tree $B/wt/D2a (cc165f5 + builder diff + this fix), nothing committed

VERDICT: FIXED (defect 1 fixed in the test; defect 2 refuted as a D2a defect; it is an older race in the test helper).
Import proved: .../wt/D2a/src/schedule_forensics/__init__.py. Every line below was printed by a run under $B/scratch/D2a/fx/.

## Defect 1: TEST GAP (CONFIRMED, FIXED)
Re-checked: `_plan` has no summary ITEM (UID 0 is left out as the project, UID 5 is not flagged), so the record test restored no summary.
Fix: only in tests/reports/test_session_payload_done_part.py (patch: fx/fixer.patch; the builder's copy: fx/test_session_payload_done_part.py.builder):
- new `_summaries(data)` adds two FLAGGED summaries, both 3/2 08:00 to 3/6 17:00 (4 drawn days): UID 13 at 100 %, and UID 14 at 40 % with
  Stop 3/4 12:00. Worked by hand as if they were tasks: 13 -> 1.0; 14 -> 187200/378000*4 = 1.98, so k = 2 of 4 -> 0.5.
- `_stopped_timeline(*, summaries=False)` and `_stopped_pair(*, summaries=False)`. Other tests are unchanged. The record test uses summaries=True and asserts:
  both are items (percent 100.0 / 40.0); both have done_part None; and in the live AND restored layouts neither has a progress_x
  or a done_part (L-1.5). Timeline and Compare, at all three doors.
Red/green:
- Fixed tree: "58 passed" (fx/done_part_new.txt). With the tripwire: "80 passed in 3.15s".
- Old src (cc165f5 archive + these tests): "6 failed, 52 deselected" (AttributeError: no done_part) (fx/old_record.txt).
- Mutant L1 (task.summary dropped from the >=100 path): "6 failed, 52 deselected": `assert (1.0, None) == (None, None)` (fx/mut_L1.txt).
- Mutant M2 (task.summary dropped from the in-progress path only): "6 failed": `assert (None, 0.5) == (None, None)` (fx/mut_M2.txt).
- Mutant SP1 (verifier's restore mutant, a missing part on a complete row read as 1.0): "7 failed, 51 passed". The record test x6 now
  catches it through summary 13, and so does the eleven-cell test (fx/mut_SP1.txt). Before this fix only the eleven-cell test caught it.

## Defect 2: browser timeout (REFUTED as a D2a defect; left alone: the file is not D2a's)
Probes fx/probes/time_loads.py and hang_rate.py drive the test module's own `_session_loads` (plain, and with `_NO_SCHEDULE_VERBS`)
in one browser, with the waits widened:
- D2a tree: CURRENT load "max 0.02" s over 10 rounds (time_new.txt); "rounds 30 ok 28 hangs 2", both "timed out: CURRENT loaded" at 15 s (hang_new.txt).
- OLD src cc165f5: the first round HUNG "timed out: CURRENT loaded" even with a 60 s wait (time_old.txt); then "rounds 30 ok 30 hangs 0"
  (hang_old.txt); then "rounds 50 ok 47 hangs 3", all "CURRENT loaded", in both the mutant and the plain helper (hang_old2.txt).
A normal load takes about 0.02 s. The failure is a HANG, not a slow load, and it happens at about the same rate on the old code
(4 in 87 rounds) and on D2a (2 in 40). The full runs' 2-of-2 reds were bad luck with an older race. The race's mechanism is UNVERIFIED.
My guess: `set_input_files('#lsFileCurrent')` fires as soon as the server's step count moves, before the page has finished redrawing.
For the lead: the test helper's flake belongs to whoever owns tests/lodestar/test_lodestar_schedule_page_browser.py. A carry-in run may hit it.

## Not defects (verifier's own words, unchanged)
- test_lodestar_pyz lockstep x2: EXPECTED. REBUILD NEEDED (the src is unchanged by me).
- FINDING (L-1.3): the cc165f5 reader refuses a D2a export that has any complete task ("wider than eleven cells"). The 2.4.0 binary is UNVERIFIED.

## Gate (fixed tree)
ruff check . "All checks passed!"; ruff format --check . "1816 files already formatted"; mypy src/ "Success: no issues found in 195 source files".
src/ was not touched by the fixer (bandit / Python 3.10 / pyz unaffected by a test-only edit).

## Files changed
tests/reports/test_session_payload_done_part.py (only).
Notes: $B/notes/D2a-fixer.md. Memory: none used.
