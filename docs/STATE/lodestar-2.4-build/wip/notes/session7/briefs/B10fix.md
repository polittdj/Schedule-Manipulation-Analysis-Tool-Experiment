# Brief B10fix — TESTS ONLY: the three test gaps B10's verifier found (V1, V2/V2b, V3/V11)

Read $B/COMMON-S7.md first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `B10fix`. Notes: $B/notes/B10fix.md. Scratch: $B/scratch/B10fix/.
YOUR CHECKOUT: $B/wt/B10fix (detached at 0fa9be0a). You OWN only B10's test files (find them: the tests B10 added in
commit f508df14 — `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment show f508df14 --stat`); you change NO file under src/. If a gap cannot be closed without
a src change, STOP on that gap and report it (the lead rules).

Read: docs/STATE/lodestar-2.4-build/wip/notes/session6/B10-verify.md (the verifier's notes: every gap with its mutant and its real-route proof),
docs/STATE/lodestar-2.4-build/wip/notes/session6/B10.md (the builder's), CONTRACT.md G31 / G36 (the caps and the four-schedule bound).
The gaps, as session 6 recorded them (TESTIMONY: reproduce each mutant's SURVIVAL on the unchanged tests first — that
is your red):
- V1: the cap sentences at their REAL values — "200,000" / "5,000,000" lose the thousands separator under the mutant,
  and no test sees it because the tests patch the caps to 3 / 50.
- V2 / V2b: the task cap on an MSPDI whose <Project> has NO XML namespace (the reader and the importer both read one;
  the census of tasks under the cap must count there too).
- V3 / V11: the four-schedule bound's walk must look at EVERY document of a two-document Compare cache key (five
  schedules alive, every test green under the mutant).
For each: (1) apply the verifier's mutant in a scratch COPY and see today's tests stay green (record the command and
summary line); (2) write the test, by a name that says the claim; (3) see it RED under the mutant and GREEN on the
tree; (4) see the whole of B10's test files green on the tree. Then one more mutant of your own per test.
Gate: your test files + tests/reports/test_record_2_2.py (tripwire) + tests/lodestar/test_lodestar_server.py, one
pytest at a time; whole-tree `ruff check .`, `ruff format --check .`; `python -m mypy src/` (unchanged src: exit 0).
RETURN (under 200 words): per gap the mutant, the red line, the green line, the test's name; files changed; anything
that needed src; UNVERIFIED.
