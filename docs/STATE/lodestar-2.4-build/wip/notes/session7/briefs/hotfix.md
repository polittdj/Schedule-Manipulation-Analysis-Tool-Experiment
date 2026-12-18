# Brief — HOTFIX: bound fastapi below 0.142 (POLARIS; `main` is red until this lands)

You are the BUILDER of one small, urgent pull request against `main`. Read `$B/COMMON-S7.md` first
(B=/tmp/claude-0/s/145695053445/scratchpad/build). Your id: `hotfix`. Notes: `$B/notes/hotfix.md`.

## Why
`opentelemetry-api` 1.46.0 reached PyPI on 2026-12-04 (session 6 read 17:20:17Z — re-verify). `pyproject.toml`
declares `fastapi>=0.110.2,<1`; a fresh install resolves fastapi 0.165.1, whose "native telemetry" calls
opentelemetry's logs API in a way 1.46.0 no longer accepts. Every request answers HTTP 500. `main`'s
installer-smoke `linux` job is red on `34fdf5a4`, and every open pull request's CI will be. Separately,
`opentelemetry-api` is on `net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS` (Law 1), but that guard reads only the
DECLARED dependencies, so the transitive one passed (ADR-0547 reported it, "not fixed here"; the recorded plan:
bound `fastapi<0.142` first).

## What the lead already measured (TESTIMONY — re-run it; never copy a figure you did not see)
- RED, `$B/venv/red` (a clean venv, `pip install -e .` of `main` @ `34fdf5a4`, 18:13Z): fastapi 0.165.1,
  opentelemetry-api 1.46.0, starlette 1.10.0, pydantic 2.14.4, uvicorn 0.55.0. `$B/venv/red/bin/python
  $B/notes/probe500.py` (run from the worktree): `/`, `/static/app.js`, `/upload`, `/api/state` all HTTP 500;
  traceback `fastapi/applications.py:1229 _native_telemetry` -> `fastapi/telemetry/_asgi.py:332
  _logs.get_logger("fastapi", ..., schema_url=...)` -> `TypeError: get_logger() takes 1 positional argument but 3
  positional arguments (and 1 keyword-only argument) were given`.
- GREEN, `$B/venv/green` (`pip install -e . 'fastapi<0.142'`): fastapi 0.141.1, NO opentelemetry-api; `/` 200,
  `/static/app.js` 200 (`/upload` 405 and `/api/state` 404 are the routes' own answers to a GET).
- The system Python is NOT a fresh install (fastapi 0.165.1 + a pre-installed opentelemetry-api 1.45.0, which works).

## Your checkout
`$B/wt/hotfix` — a worktree detached at `origin/main` `34fdf5a4`. First: `cd $B/wt/hotfix || exit 1; git switch -c
claude/hotfix-fastapi-otel-bound`. In THIS brief git add / commit / push are YOURS, on that branch only.
Build your own gate environment, as CI does: `python -m venv $B/venv/hotfix`, then inside the worktree
`$B/venv/hotfix/bin/python -m pip install -e '.[dev]'` AFTER the bound is in (so it is a fresh install of the fixed
tree). Run every gate command with `$B/venv/hotfix/bin/python -m ...` from the worktree; print
`schedule_forensics.__file__` once (it must be inside the worktree).

## The plan — attack it before the first edit (QC-3), record what fell
1. `pyproject.toml`: `fastapi>=0.110.2,<0.142`, with a comment that states the MEASURED reason. Measure first which
   fastapi release first requires `opentelemetry-api` (read the wheels' METADATA for 0.141.x and 0.142.0 and a few
   later ones — `pip download --no-deps`, or `pip index versions`; do not trust "0.142" until you have seen it).
2. Tests, each SEEN red on the pristine tree / in the red environment, by name:
   a. the declared bound (where the repo pins bounds: `tests/test_dependency_bounds.py`, `constraints/*.txt` and
      whatever else pins the string — grep for `fastapi>=0.110.2`);
   b. a RESOLVED-CLOSURE guard: starting from the project's declared runtime dependencies, walk the INSTALLED
      distributions' requirements transitively (marker-aware, extras off) and fail BY NAME, printing the chain
      (`fastapi 0.165.1 -> opentelemetry-api`), if any member of `net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS` is
      reachable. It must be RED in `$B/venv/red` (install pytest there, or run its core as a probe) and GREEN in
      `$B/venv/hotfix`. Decide by reading `net_guard.py` and `tests/guards/` whether the walk belongs in the test
      tree or in `net_guard` itself; choose the smallest true change and say why. It must not fire on a
      distribution that is merely installed but unreachable from the declared dependencies (this container has an
      orphan opentelemetry-api 1.45.0 in the system Python).
   c. if nothing already holds it: the BUILT wheel's `Requires-Dist` for fastapi carries the new bound (the nine
      installers embed that wheel; a fresh machine resolves from it).
3. Make every sentence that this change turns false TRUE (grep, do not guess): `constraints/known-good.txt` and
   `floor.txt` comments, `tests/ai/test_txlog_law1.py` (~:354 names a measured closure with opentelemetry-api),
   `docs/STATE/NEXT-SESSION-PROMPT.md` (~:243 "Reported, not fixed"), README / docs that state the fastapi range.
4. The close-out, by the `session-close` skill (load it; also `full-gate`, `cui-guard`, `prove-able-to-fail`):
   version 1.0.312 -> **1.0.313** everywhere the repo pins it; **ADR-0563** (verified free at 18:16Z: `main` holds
   0555 0556 0557 0559; open PRs hold 0558 #748, 0560 #752, 0561 #753, 0562 #751 — re-check with `git fetch origin`
   and the open PRs right before you number; keep the ADR's file name SHORT — a Windows checkout fails past 260
   characters of path); HANDOFF.md rotated (the current section moves to the TOP of HANDOFF-ARCHIVE.md, demoted to
   `# (prior) Handoff`; HANDOFF.md keeps exactly one `# (prior)` pointer and stays <= 64 KB); SESSION-LOG.md
   appended; LESSONS-LEARNED.md Part VIII gets a dated 2026-12-04 entry (newest first — read how the last entries
   sit); NEXT-SESSION-PROMPT.md refreshed; the wheel and the nine installers rebuilt LAST.
   The documents must be TRUE AT THE FIRST PUSH and stand alone: no "follow-up" promise, no `@@...@@` marker; a
   figure you did not measure is said to be not measured (the whole suite is run by CI on this PR and by a second
   agent after your push — say exactly that, do not claim a whole-suite figure). Who merges: the merge coordinator
   (session A173) at the operator's standing request (see how `main`'s current HANDOFF.md, written for #746, says
   it). State also what the hotfix does NOT do (it does not make `net_guard`'s runtime check walk the closure unless
   you built that; it does not pin opentelemetry; fastapi releases from 0.142 on stay excluded until someone rules
   on fastapi's native telemetry — the operator's ruling).
5. Your gate before the push (all in `$B/venv/hotfix`, from the worktree): `ruff check .`, `ruff format --check .`,
   `mypy src/`, `bandit -q -r src` (only a non-zero EXIT fails), `node --check` on each `web/static/*.js`,
   `pip-audit --progress-spinner=off` (a finding against fastapi 0.141.1 / starlette is a BLOCKER to report, not to
   silence), then pytest on NAMED files only: every test file you touched, `tests/test_dependency_bounds.py`,
   `tests/test_state_docs.py`, `tests/test_standing_rules.py`, `tests/guards`, `tests/installer`,
   `tests/web/test_airgap.py`, `tests/ai/test_txlog_law1.py`, `tests/test_version*.py` if present, and
   `tests/web/test_monolith_split_contract.py`. Then the probe: `$B/venv/hotfix/bin/python $B/notes/probe500.py`.
   Then one clean-room proof that the WHEEL fixes a fresh machine: a new venv, `pip install <the built wheel>`
   (not editable), `pip list` shows fastapi < 0.142 and no opentelemetry-api, the probe serves 200s.
6. Commit (explicit message file, `git commit -F <file>`; never `--amend` after a push). The message ends with
   exactly these two lines (and names no model anywhere else):
   `Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>`
   `Claude-Session: https://claude.ai/code/session_01DbUKywQsQ3ikcG5K6FBcK4`
   `git fetch origin` immediately before the commit; if `origin/main` moved past `34fdf5a4`, STOP and report.
   Push: `git push -u origin claude/hotfix-fastapi-otel-bound` (on a network error retry up to 4 times: 2 s, 4 s,
   8 s, 16 s). Open the DRAFT pull request through REST only (`gh pr` is refused here):
   `gh api repos/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/pulls -f title='<title>' -f
   head=claude/hotfix-fastapi-otel-bound -f base=main -F draft=true -F body=@<body file>`.
   Title: `Hotfix: fastapi bounded below 0.142 — a fresh install serves pages again and carries no opentelemetry
   (ADR-0563) · v1.0.313`. Body: first line `HOTFIX — the merge coordinator (session A173) merges this after CI and
   an independent review.`; then what broke, the measured red/green pairs, what changed, what was NOT run locally,
   what it does not do; it ends with exactly:
   `🤖 Generated with [Claude Code](https://claude.com/claude-code)` / a blank line /
   `https://claude.ai/code/session_01DbUKywQsQ3ikcG5K6FBcK4`.
   Post no comment on GitHub. Do not mark the PR ready. Do not merge.

## Return (structured)
status (`pushed` | `blocked`), pr_number, head_sha, the measured red/green pairs (command + summary line each),
the gate lines, every pin moved (file::test, old, new, why), what fell in your QC-3 attack, deviations from this
brief and why, UNVERIFIED items, notes path. Under 400 words; the detail lives in your notes.
