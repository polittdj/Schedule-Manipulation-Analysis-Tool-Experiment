# hotfix — builder notes (id `hotfix`)

Worktree: /tmp/claude-0/s/145695053445/scratchpad/build/wt/hotfix
Branch:   claude/hotfix-fastapi-otel-bound (created 18:19:58Z 2026-12-04 from origin/main 34fdf5a4bd82352f186f1ce8e6670dc609c23109)
Scratch:  /tmp/claude-0/s/145695053445/scratchpad/build/scratch/hotfix/
Gate venv (to build AFTER the bound is in): /tmp/claude-0/s/145695053445/scratchpad/build/venv/hotfix

## !!! COLLISION FOUND 18:29Z — READ FIRST !!!
The branch name my brief told me to CREATE already exists on origin, with an open DRAFT PR, built by ANOTHER session:
- `gh api .../pulls?state=open` 18:29:33Z: **#754** `claude/hotfix-fastapi-otel-bound` head `e7fa023d7d35d4c995189dd3adfd153321fbbf5a`,
  base main `34fdf5a4`, draft, created 2026-12-04T18:25:56Z, title "HOTFIX ADR-0563: fastapi bounded below 0.142 - a fresh install
  answered HTTP 500 on every request · v1.0.313". 1 commit, 18 files.
- commit e7fa023d: committer time 18:25:39Z; trailer `Claude-Session: https://claude.ai/code/session_01DbUKyxqAg2gPoLpruaexbx`
  (NOT my lead's session_01DbUKywQsQ3ikcG5K6FBcK4), `Co-Authored-By: Claude Opus 5.5`. Body says: "Authorised by the operator through
  the merge coordinator's session (A172, ~18:00Z: 'Start it now, A173 merges it')".
- It takes ADR-0563 and v1.0.313, rebuilds the wheel + nine installers, adds ONE test
  (tests/test_dependency_bounds.py::test_fastapi_stays_below_the_first_release_that_requires_opentelemetry), fixes two comments.
  It says explicitly NOT in it: the resolved-closure walk ("its own pull request"). `constraints/` unchanged.
- MY WORKTREE: local branch claude/hotfix-fastapi-otel-bound still at 34fdf5a4, NO edits, NOTHING pushed by me.
  `git fetch origin claude/hotfix-fastapi-otel-bound` done 18:30Z (remote-tracking ref origin/claude/hotfix-fastapi-otel-bound = e7fa023d).
- I will NOT force-push, NOT open a second PR claiming ADR-0563 / v1.0.313, and NOT push onto #754 on my own authority
  (it restarts the urgent PR's CI and collides with a live session). Lead told via SendMessage(main) 18:3xZ.

## STATE (update as I go)
- [x] 18:19Z read COMMON-S7 + brief; loaded skills session-close, full-gate, prove-able-to-fail, cui-guard
- [x] 18:19Z branch created (no edits yet)
- [ ] QC-3 attack on the plan (premises) — IN PROGRESS
- [ ] edits (pyproject bound, tests, docs)
- [ ] close-out (ADR-0563, v1.0.313, state docs, wheel + nine installers LAST)
- [ ] gate
- [ ] commit / push / draft PR

## QC-3 — assumptions under attack (fill in: tested how, survived / fell)
MEASURED SO FAR (all by me, 2026-12-04):
- A1 HELD 18:20Z. `$B/venv/red/bin/python $B/notes/probe500.py` (cwd = worktree): fastapi 0.165.1, starlette 1.10.0,
  opentelemetry-api 1.46.0, pydantic 2.14.4, uvicorn 0.55.0 -> `/`, `/static/app.js`, `/upload`, `/api/state` all `HTTP 500`;
  traceback fastapi/applications.py:1229 `_native_telemetry` -> fastapi/telemetry/_asgi.py:332 `_logs.get_logger(...)`
  TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were given.
  GREEN venv (lead's, fastapi 0.141.1, otel ABSENT): `/` 200 23967, `/static/app.js` 200 76354, `/upload` HTTP 405, `/api/state` HTTP 404.
  NOTE both lead venvs are EDITABLE installs of MY worktree (pip list shows the worktree path).
- A1 witness HELD 18:23Z: `gh api .../commits/34fdf5a4.../check-runs`: `linux` completed failure 17:46:13Z-17:47:33Z (job 145242409534);
  its log (scratch/hotfix/linux-job-145242409534.log): Python 3.14.4, 30x `curl: (22) The requested URL returned error: 500`,
  `static asset: HTTP 500`, `##[error]Process completed with exit code 22.` `windows` = success (17:38-17:42) because its smoke
  step only IMPORTS (installer-smoke.yml:71-80), it never requests a page. floor = success. test (3.11)/(3.13)/browser in_progress at 18:23Z.
- A2 HELD 18:22Z. 9 wheels downloaded (`pip download --no-deps`, scratch/hotfix/wheels) METADATA read with scratch/hotfix/tools/read_meta.py:
  0.140.13 / 0.141.0 / 0.141.1: NO opentelemetry, no fastapi/telemetry/ files; 0.142.0 / 0.142.4 / 0.143.0 / 0.150.0 / 0.165.0 / 0.165.1:
  `Requires-Dist: opentelemetry-api>=1.44.0` + 4 files fastapi/telemetry/*. Census over PyPI JSON (scratch/hotfix/tools/pypi_census.py):
  177 non-pre releases >= 0.110.2; 122 WITHOUT (0.110.2..0.141.1), 55 WITH (0.142.0..0.165.1); max(without) < min(with): True; none yanked.
  Upload times: fastapi 0.141.1 2026-07-29T17:18:04Z; 0.142.0 2026-09-29T17:56:37Z; 0.165.1 2026-12-03T13:11:38Z;
  opentelemetry-api 1.45.3 2026-12-01T09:38:07Z; 1.46.0 2026-12-04T17:20:17.953809Z (latest, not yanked).
- NOTE fastapi 0.141.1 requires `starlette>=0.46.0` with NO upper bound (0.165.x: `starlette>=1.6.0`): the fastapi bound does not bound
  starlette. pyproject.toml:346 + known-good.txt:23-25 say fastapi's bound "gates the starlette" — false at 0.141.1; rewrite truthfully.
- A4 (brief's "orphan opentelemetry-api 1.45.0 in the system Python"): SUSPECT — system Python has fastapi 0.165.1, which REQUIRES
  opentelemetry-api, so there it is REACHABLE, not an orphan. To execute. Consequence if so: the closure guard is RED in the system Python
  (truthfully) until that env is re-resolved inside the new bound.
- #751 held v1.0.313 per main's HANDOFF.md:35 — re-check open PRs' versions/ADRs before numbering.

## RED/GREEN pairs (command + summary line)

## PINS MOVED

## UNVERIFIED

## NEXT STEP
Measure the premises: (1) red venv really 500s today; (2) which fastapi release first requires opentelemetry-api.
