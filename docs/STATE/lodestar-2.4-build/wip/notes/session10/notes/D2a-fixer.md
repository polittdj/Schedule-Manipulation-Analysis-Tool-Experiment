# D2a FIXER notes (A176, G1) — tree $B/wt/D2a (detached cc165f5 + builder's uncommitted diff)
Scratch: $B/scratch/D2a/fx/
## Plan
- D1 TEST GAP (verifier): record test lacks a COMPLETE summary + in-progress summary in CURRENT (brief + L-1.5). Fix: add both
  to the record test's fixture in test_session_payload_done_part.py only; assert none carry a part live AND restored and no progress_x.
  Red under the L-1 mutant (task.summary dropped from >=100 path) and M2 (summary dropped from first guard).
- D2 browser timeout in full run: measure the CURRENT-load step old vs new (alone), and the server-side drop time.
## Log
- import proved: .../wt/D2a/src/schedule_forensics/__init__.py
- D1 DONE: test_session_payload_done_part.py gains _summaries() (flagged UID 13 complete summary, UID 14 40 % summary with Stop;
  by hand they'd be 1.0 / 0.5 as tasks) + summaries kwarg on _stopped_timeline/_stopped_pair; record test uses them, asserts
  both are items, carry no part, and no progress_x live AND restored. Builder copy: fx/test_session_payload_done_part.py.builder.
  green: fx/done_part_new.txt "58 passed"; old src (fx/old): "6 failed" (AttributeError done_part);
  mutant L1 (summary dropped from >=100 path): "6 failed, 52 deselected" assert (1.0, None) == (None, None);
  mutant M2 (summary dropped from in-progress path): "6 failed" assert (None, 0.5) == (None, None);
  mutant SP1 (restore: missing complete part -> 1.0): "7 failed, 51 passed" (record x6 + eleven-cell).
- D2 REFUTED as a D2a defect: probes fx/probes/time_loads.py, hang_rate.py run the test's own _session_loads (plain + mutant patch)
  in one browser, waits widened. OLD src (cc165f5 archive, fx/old): time_old.txt hung "timed out: CURRENT loaded" at 60 s on its
  first round; hang_old.txt 30 rounds 0 hangs; hang_old2.txt "rounds 50 ok 47 hangs 3" all "CURRENT loaded" (15 s).
  D2a tree: time_new.txt 10 rounds, CURRENT 0.02 s max; hang_new.txt "rounds 30 ok 28 hangs 2" all "CURRENT loaded" (15 s).
  A normal CURRENT load takes ~0.02 s; the failure is a HANG (>=60 s), not slowness; same rate on old and new (~4-7 %).
  Pre-existing race in the test helper (not a D2a-owned file): left, reported.
- RETURN written: notes/D2a-fixer-RETURN.md (verdict FIXED)
