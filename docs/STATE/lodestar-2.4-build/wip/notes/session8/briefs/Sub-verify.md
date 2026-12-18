# Brief — independent verification of ONE sub-stage of the rest of stage C. You did not build it. Try to REFUTE it, by execution.

Read $B/COMMON-S8.md first (B=/tmp/claude-0/s/422178489013/scratchpad/build). Your id is `<SUB>-verify` (the sub-stage `<SUB>` is in
your prompt). Notes: $B/notes/<SUB>-verify.md. Scratch: $B/scratch/<SUB>-verify/.
THE BUILT SIDE is the worktree $B/wt/<SUB> — READ-ONLY to you: `cp -r` its src, tests, tools, lodestar and pyproject.toml into your
scratch (`built/`) and work there with PYTHONPATH=<built>/src. THE PRISTINE SIDE: `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment
archive <HEAD in your prompt> src tests tools lodestar pyproject.toml | tar -x -C <scratch>/pristine`.
READ: the sub-stage's brief $B/plan8/briefs/<SUB>.md (its IN list is what you judge; what it lists OUT is no defect), the lead's
rulings $B/plan8/LEAD-RULINGS-8.md, the builder's notes $B/notes/<SUB>.md and its return (in your prompt — TESTIMONY).
DO, each by execution:
1. OWNERSHIP: `git -C $B/wt/<SUB> status --short` — every changed file must be one the brief says the sub-stage OWNS
   (`lodestar/LODESTAR.pyz` aside: a test artifact). A file outside it is a blocking defect.
2. RED THEN GREEN: every test the brief names (and every test the builder added or re-pinned): run it on `pristine/` with the
   builder's test file copied in (it must FAIL there, for the reason the brief gives) and on `built/` (it must pass). A test green on
   the pristine side that the brief calls red is a defect (a test that cannot fail).
3. MUTANTS, 6 to 10, in a scratch copy of `built/` (never in the worktree): break each IN item in the most plausible way; each must be
   killed BY NAME by a test of the gate. A survivor that changes what a person, a client or an export sees is a `gap`; show the
   difference by running, as the lead will re-run it.
4. THE ITEMS MARKED "LAW 1": with SENTINEL names (hand-built MS Project XML, as the C-core test file's `plan()`): nothing page-only in
   an export, the record, a log label, a toast that names it, a print; no response lists the schedule's tasks; every new response
   says `Cache-Control: no-store`; raw requests through tests/lodestar/lodestar_probe.py for anything about origins or headers.
5. THE BRIEF'S GATE, re-run on `built/` (its named files, ONE pytest at a time), the tripwire tests/reports/test_record_2_2.py,
   whole-tree ruff check / ruff format --check, mypy src/, bandit -q -r src, node --check for a touched script, the archive rebuilt
   in YOUR copy with tests/lodestar/test_lodestar_pyz.py and (LODESTAR_PYTHON310 set) tests/lodestar/test_lodestar_py310.py.
6. What a person sees, where the brief has renders: render the states the brief names once (Dark; scripting on and off) through
   tests/web/browser_chrome.chrome_kwargs() and LOOK at no more than four pictures.
VERDICT: PASS / PASS-WITH-ISSUES / FAIL. Each defect: id (`<SUB>V-n`), severity (blocking | gap | note), the exact command and the line
it printed, the fix you propose. Say what you did NOT reach. The detail goes in your notes.
