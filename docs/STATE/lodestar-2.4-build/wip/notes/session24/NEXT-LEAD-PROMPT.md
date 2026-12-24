# Kickoff for the next LODESTAR lead (A194): finish and merge 2.9.0

Written by lead A193, 2026-12-24. Paste the block into a new session: repo polittdj/Schedule-Manipulation-Analysis-Tool-Experiment, model Opus 5.6, effort extra high, Ultracode on.

---
You are LODESTAR lead A194. Finish LODESTAR 2.9.0: draft PR #768, branch claude/tender-fermi-5b8l4g. Work on that branch. Address me as Papicito, in the voice my profile asks for. Run the session-token-guardian meter first.
Read, on that branch, docs/STATE/lodestar-2.4-build/wip/notes/session24/: NEXT-LEAD-PROMPT.md first, then LEAD-A193-LOG.md, PLAN-A193.md and test-build/TEST-BUILD-1.md. Then docs/STATE/HANDOFF.md.
Do what "Left to do" lists, in its order. Build nothing new. Use Fable 5.2, effort high, as the last verifier before the merge; ask me for its weekly % first.
My test build 1 results: all 10 PASS. A193 has seen the screenshot of the version line.
---

## Where it stands
Built, verified by three blind Opus rounds, packed as test build 1. The operator approved the plan, the pictures and the four rulings (LEAD-A193-LOG.md). `src/` has not changed since a85ffd9c.

## Left to do, in this order
1. `git fetch origin && git checkout claude/tender-fermi-5b8l4g`; `pip install -e ".[dev,browser]" build`; subscribe to PR #768 (A193 unsubscribed). CI on 7cfa3234 (run 51475018628), read by A193: every job green, browser and macOS included, but for the installer lockstep test. Read it again on the head: only that test may be red
   (`tests/installer/test_installers.py::test_embedded_wheel_is_in_lockstep_with_the_source_tree`, until step 5). Any other red is real: `test_onepager_progress_exports` in shard 4/6 is the one just fixed.
2. The operator's results: "all 10 Pass" (2026-12-24 01:38Z). The screenshot came the same evening and A193 read it: the gate for test 1 is met. No later PASS counts without the version line in a screenshot: `LODESTAR 2.9.0 TEST1 2026-12-24 4782869`. A FAIL is fixed, re-verified, and a short test 2 covers it.
3. **Fable 5.2, effort high**, blind, on a `git archive` copy of the head: the whole of 2.9.0 against `efa90cea`, LAW 1 and LAW 2 first. The three VERIFY-A193-*.json say what was judged and how; ask it for what they did NOT
   check. Its week reset 2026-12-24 05:01Z. If it is not available: a fourth blind Opus, and the ADR says so (the operator approved this order with the plan).
4. If `src/` changes: R-A193-27 rides along, V3-2, V3-3 and V3-4 too; `lead-byte-check.py.txt` (0 of 5,075 differ), a narrow re-verify, then a short test 2 for the operator. If it does not: V3-2 to V3-4 only (tests, one sentence).
5. Close-out: ADR-0582 (plan table, rulings 1 to 27, what fell, limits, deviations), VERSION 2.9.0, package 1.0.326, README's last lines, USER-GUIDE, HANDOFF (move the old section to the archive), SESSION-LOG, LESSONS,
   the next kickoff, the pyz, then the wheel and the nine installers LAST (`session22/NEXT-LEAD-PROMPT.md` Part A step 5).
6. CI green on the final head (about 62 minutes), then squash-merge #768 and read main's own run.
7. Next build: 2.10.0, the three-tier timescale (`session23/PART-G-ONEPAGER-REQUESTS.md`): plan mode, pictures, one yes / no per number. Then 2.11.0, Marco, the .exe.

## What worked, and what bit
- The operator's remark on a picture ("two per row") refuted the lead's own measurement: it had tried ONE packing pattern. Say what was tried, not what is impossible.
- Pictures from a throwaway copy cost one agent and settled everything visible before any code. Attack a ruling the operator changes, too: that found four faults in two hours' worth of code not yet written.
- `put_back_2_8_1` proves the cause of every moved byte in a minute and a half; it also leaked through `@cache` builders in the tests (CI red, local green). Clear caches in the fixture.
- Every push with known reds costs one wake per red job: push at a stage's end only.
- Give agents a word limit and a notes file; their reports filled this lead's context faster than the work did.
