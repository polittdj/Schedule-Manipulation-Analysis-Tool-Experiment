# Brief — run the WHOLE test suite once on the hotfix branch in a fresh environment (the local mirror of CI's `test`)

Read `$B/COMMON-S7.md` first (B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `hotfix-suite`. Notes:
`$B/notes/hotfix-suite.md`. You change nothing and push nothing.

1. `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment fetch origin claude/hotfix-fastapi-otel-bound`,
   then `git -C /home/user/Schedule-Manipulation-Analysis-Tool-Experiment worktree add --detach $B/wt/hotfix-suite
   FETCH_HEAD` (exists already? a predecessor died: read your notes, resume).
2. A clean venv `$B/scratch/hotfix-suite/venv`; inside the worktree `pip install -e '.[dev]'` (what CI's `test` job
   does). Record `pip list` for fastapi, starlette, pydantic, uvicorn, opentelemetry*.
3. ONE process, the whole suite, exactly: `cd $B/wt/hotfix-suite || exit 1; $B/scratch/hotfix-suite/venv/bin/python
   -u -m pytest -q -p no:cacheprovider > $B/notes/hotfix-suite.log 2>&1; echo "exit=$?" >> $B/notes/hotfix-suite.log`
   (this exception to "never the whole suite" is this brief's). It can take 60-100 minutes: run it in the
   background of your shell and poll the log's tail every few minutes; write the percentage in your notes as you go.
4. Triage EVERY failure and error: re-run the failing test alone; then decide `change` (caused by this branch: the
   same test is green on `origin/main` `34fdf5a4` in an environment that differs only by the branch's change — for
   that comparison use a second venv with `pip install -e . 'fastapi<0.142'` of a `main` worktree, since `main`
   fresh is broken), `environment` (the known list in COMMON-S7 or one you prove red on main the same way),
   `pre-existing`, or `unknown`. Never call anything a flake without a second run that shows it.
Return: the summary line verbatim, the exit code, the duration, the failures with cause and evidence, UNVERIFIED.
Under 300 words.
