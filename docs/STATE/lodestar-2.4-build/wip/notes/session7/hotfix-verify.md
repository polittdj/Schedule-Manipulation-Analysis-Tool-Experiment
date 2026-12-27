VERDICT: MERGE-WITH-NOTES — PR #754 @ e7fa023d (written 19:06Z 2026-12-04). The FIX is true and safe (refutation failed on
every executed attack); the DOCUMENTS carry three imprecise sentences (N1 HANDOFF "by the operator" x2 — the one a strict
reading of "a document untrue" would call blocking; N2 an ADR pointer + a misquote) that can be corrected in the next work
commit, as the repo did for #745's two wrong sentences. The lead decides; nothing here makes the fix false or unsafe.

## DEFECTS / NOTES (all severity `note`; evidence lines are in the EVIDENCE LOG below)
- N1 HANDOFF.md:16-19 says #747 and #746 were "squash-merged by the operator"; main's own squash messages (a4ac3e56,
  34fdf5a4) say "Merged by the merge coordinator (session A172) at the operator's standing request". Times, SHAs, parents
  and tree identities are right. FIX: "by the merge coordinator (session A172), at the operator's standing request" (x2).
- N2 ADR-0563:95-96 "Suites — recorded in the handoff and the session log with their counts, in two environments": those
  two documents carry ONE count and "NOT measured on this head" for the other (the second, 2951 passed / 3 failed /
  3 skipped, lives only in the PR description, edited ~18:48Z). ADR-0563:42 + LESSONS:447 quote the 2026-12-02 handoff as
  "bound `fastapi<0.142` first"; the archive reads "bound fastapi first, then let the guard walk the resolved closure".
- N3 constraints/known-good.txt:22-25 (untouched) still answers the starlette risk with "fastapi ... is bounded below a 1.0"
  — the premise ADR-0563 decision 3 calls measured-false; pyproject.toml was corrected, this twin was not.
- N4 the ceiling test probes ONE version: `>=0.110.2,!=0.142.0,<1` and `...,!=0.142.*,<1` pass all 8 bounds tests while
  admitting opentelemetry-carrying fastapi. And nothing reads the embedded wheel's Requires-Dist: nine installers rebuilt
  from a wheel that says `fastapi<1` (same version, same package bytes) give the same tests/installer result as the
  control. A resolved-closure guard would also catch: any OTHER edge (starlette, uvicorn, pydantic, anyio ... adding a
  forbidden distribution), a 0.141.x patch that adds it, a forced/constraint-driven resolution outside the declared range
  (P10 step 1: net_guard passes there), and it would run on the operator's machine at every start, not only in CI.
- N5 UPGRADE PATH: the v1.0.313 installer's pip lines over an existing install repair serving (fastapi 0.141.1, 200) but
  leave `opentelemetry-api` on disk (pip keeps orphans); not imported, invisible to net_guard. "Carries no
  opentelemetry-api" holds for FRESH installs only; say so to the operator (uninstall first for a clean venv), or have
  the installer remove it.
- N6 FOR THE LEAD, live since 18:48:35Z: #748's head e3e940f5 also declares v1.0.313 (pushed after #754). After #754
  merges it must renumber to 1.0.314 (#751 -> 1.0.315, #753 -> 1.0.316, as #754's documents say); git will merge the
  identical version line cleanly, so nothing mechanical stops two different builds named 1.0.313.
- N7 residual class: fastapi is now frozen at 0.141.1, whose `starlette>=0.46.0` has no ceiling, and the installers
  resolve at install time — a future starlette that 0.141.1 cannot run on breaks fresh installs at RUNTIME and no fastapi
  inside the ceiling can fix it. ADR-0563 calls the starlette risk test-only (TestClient); starlette 1.10.0 also ships an
  opt-in `starlette/middleware/opentelemetry.py` (imports nothing unless added). The operator's ruling on the ceiling
  should weigh this.
- pre-existing, not this PR's: pyproject's `ignore:...:DeprecationWarning` filter no longer matches starlette 1.10.0's
  StarletteDeprecationWarning (a UserWarning); NEXT-SESSION-PROMPT.md:261 (a merged PR's section) still says "Reported, not
  fixed: ... fastapi 0.165.0 (an unbounded resolution) pulls the opentelemetry-api it forbids".
- NEW environment-only red in this container's dev environment (red on pristine main too; green in CI's browser job):
  tests/web/test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis].


# hotfix-verify — independent review of PR #754 (claude/hotfix-fastapi-otel-bound @ e7fa023d)

Reviewer id: hotfix-verify. Started 18:33:50Z 2026-12-04 (date -u). I change nothing in any worktree, push nothing, post nothing.
Worktree (detached, read-only use): /tmp/claude-0/s/145695053445/scratchpad/build/wt/hotfix-verify @ e7fa023d7d35d4c995189dd3adfd153321fbbf5a
Scratch: /tmp/claude-0/s/145695053445/scratchpad/build/scratch/hotfix-verify/
Base: origin/main 34fdf5a4bd82352f186f1ce8e6670dc609c23109 (fetched 18:33:55Z); HEAD is ONE commit on it (rev-list --count = 1).

## DONE (command + summary line)
- 18:34Z read COMMON-S7, brief, ADDENDUM (addendum wins), builder-of-this-session's partial notes (testimony), lead notes.
- 18:34Z fetched; worktree created at e7fa023d; merge-base = 34fdf5a4; 1 commit ahead.

## IN PROGRESS
- 19:06Z: only the background dev-environment run of the web selection (logs/t-web-devenv.log); everything else done.

## (defects are listed at the top)

## UNVERIFIED

## NEXT STEP
Read the full diff and the PR body; then build fresh venvs (3.11 / 3.13 / 3.14) from the embedded wheel.

## EVIDENCE LOG (appended as measured; times by date -u)
- 18:36Z nine installers: ONE distinct embedded wheel, sha256 29846b8bd362ccc2…90875, 2,184,252 bytes, Version 1.0.313,
  `Requires-Dist: fastapi<0.142,>=0.110.2`, no opentelemetry Requires-Dist. (tools/extract_wheels.py; my own regexes.)
  main's nine: one wheel 11787289d0889ac3…, 2,184,249 bytes, Version 1.0.312, `fastapi<1,>=0.110.2`.
- 18:37Z PyPI census (tools/pypi_census.py, per-release JSON): 177 non-pre fastapi releases >= 0.110.2; 122 WITHOUT base otel
  (0.110.2..0.141.1), 55 WITH (0.142.0..0.165.1), max(without) < min(with) True, none yanked; the only base string is
  `opentelemetry-api>=1.44.0`. 0.141.1 uploaded 2026-07-29T17:18:04Z, 0 vulns, `starlette>=0.46.0` (no ceiling);
  0.142.0 uploaded 2026-09-29T17:56:37Z. => `<0.142` is the tightest true ceiling. ADR P1/P4 and "55 of 55" HOLD.
- 18:37-18:38Z FRESH INSTALLS from the EMBEDDED WHEEL, as the installers do it (venv; pip --upgrade; pip install
  --force-reinstall <wheel>; --no-cache-dir; empty cwd; logs scratch/hotfix-verify/logs/fresh-*.log):
  GREEN 1.0.313 on 3.13.18 / 3.11.18 / 3.14.6: fastapi 0.141.1, starlette 1.10.0, pydantic 2.14.4, uvicorn 0.55.0,
    opentelemetry* NONE, `pip check` "No broken requirements found", GET / 200 (23967 b), /static/app.js 200 (76354 b),
    /launch 200, /groups 200 (/upload 405, /api/state 404 = the routes' own answers to GET). installed ∩ FORBIDDEN = NONE.
  RED 1.0.312 (main's embedded wheel) on 3.13.18: fastapi 0.165.1 + opentelemetry-api 1.46.0; every route HTTP 500;
    traceback fastapi/applications.py:1229 -> fastapi/telemetry/_asgi.py:332 `TypeError: get_logger() takes 1 positional
    argument but 3 positional arguments (and 1 keyword-only argument) were given`; net_guard.assert_local_only() PASSED there
    with opentelemetry-api installed (runtime_requirement_names = the five declared). Premise STILL RED today.
- 18:41Z DOC CHECK (HANDOFF.md:16-19): "#747 ... squash-merged by the operator at 15:43:32Z" and "#746 ... squash-merged by
  the operator at 17:38:05Z" — REFUTED by main's own squash messages: `git log -1 --format=%B a4ac3e56` and `... 34fdf5a4`
  both say "Merged by the merge coordinator (session A172) at the operator's standing request, after ... checks passed on
  <head>". (API merged_by = polittdj for both, via_app none — the API cannot tell the operator from a session.) The times,
  squash SHAs, parents and tree identities HOLD (API + git: a4ac3e56 parent 5b907599 tree 730340b6 = fd5d0882's;
  34fdf5a4 parent a4ac3e56 tree 3ecd3b9c = 748d5cbd's). SESSION-LOG's entry carries no attribution (fine). -> defect D1.
- 18:40Z rotation: main's HANDOFF section (lines 1-207) == HANDOFF-ARCHIVE lines 3-209 after demoting the heading; the rest
  of the archive and the pointer section byte-identical to main's. HANDOFF.md 11,042 bytes, one `# (prior)`.
- 18:40Z known-good.txt:22-25 (UNCHANGED by the PR) still says starlette is handled because "fastapi (which is what actually
  pulls it) is bounded below a 1.0 in pyproject.toml" — the premise ADR-0563 decision 3 declares measured-false, and the
  range it names is no longer the declared one. -> note N-kg.
- 18:38Z RED on main's embedded wheel also on 3.11.18 and 3.14.6 (same closure + opentelemetry-api 1.46.0, 6/6 routes 500,
  TypeError at telemetry/_asgi.py:332). So 3 Pythons x {RED main wheel, GREEN hotfix wheel} all as the PR says. (The ADR's
  UNVERIFIED "Python 3.12 and 3.14 fresh installs ... not measured": 3.14.6 now measured GREEN here; CI's installer-smoke
  #894 linux leg measured it on 3.14.4 — job 145267384470: `<!doctype html>`, `static asset: HTTP 200`, `uninstall OK`.)
- 18:40-18:41Z EDITABLE `.[dev]` as CI's test job (scratch tree copies via git archive; logs/editable-*.log), 3.11.18:
  hotfix: fastapi 0.141.1, ruff 0.16.10, mypy 2.4.1, pytest 9.2.0, no opentelemetry*; pip check clean; probe GREEN;
    `pip-audit --progress-spinner=off` exit 0 "No known vulnerabilities found".  (= HANDOFF's figures.)
  main:   fastapi 0.165.1 + opentelemetry-api 1.46.0; probe RED (6x TypeError).
  NB in a .[dev] env installed ∩ FORBIDDEN = httpcore, httpx, requests, urllib3 (dev-only, unreachable from the base
  requirements) — a future closure guard must walk reachability, not list installed dists.
- 18:42Z API (gh api): installer-smoke #891 run 47389112603 on 34fdf5a4 = failure (linux failure attempt 1 17:38:12-17:39:21
  and attempt 2 17:46:13-17:47:33; windows success); logs: 1x curl (7), 31x `curl: (22) ... 500` (29 loop + head + static),
  `static asset: HTTP 500`, exit 22; installer banner v1.0.312, Python 3.14.4. CI #2136 run 47389113724 = failure,
  completed 18:30:38Z: test (3.11) failure (log: `1188 failed, 6454 passed, 605 skipped, 52 xfailed, 4 warnings, 675 errors
  in 2928.24s`; `get_logger() takes 1 positional argument` x4340; fastapi-0.165.1 opentelemetry-api-1.46.0), test (3.13)
  failure, browser failure, floor success (fastapi 0.110.2 installed; no opentelemetry in its install line; 8263 passed),
  cui-guard + 3 lodestar success. CI #2131 run 47367985243 on a4ac3e56 = success. PR body's figures all HOLD.
  On e7fa023d: installer-smoke #894 run 47397662244 success (windows + linux); CI #2145 run 47397662254 in progress 18:42Z.
- 18:43Z fresh .[dev] 3.11 env, cwd = my worktree, PYTHONPATH=<wt>/src (printed: inside the worktree; 1.0.313):
  `pytest tests/test_state_docs.py tests/test_standing_rules.py tests/test_dependency_bounds.py tests/guards/test_egress.py
  tests/installer/ tests/audit/test_audit_20260923_doc.py::test_a0923_doc_014_... -q` -> `118 passed, 3 skipped` (the 3 =
  "pin 163d1942… not dereferenceable in this clone — tree-equality leg unavailable"; the PR says 121 passed / installer
  75 passed 0 skipped in a clone that holds the pin: 118+3 = 121, consistent; the pin's tree leg is UNVERIFIED locally).
  `pytest tests/ai/test_txlog_law1.py tests/guards tests/web/test_airgap.py tests/test_packaging_license.py -q` ->
  `563 passed, 2 skipped` exit 0. Collect-only of the PR's "web selection": 2796 tests + 33 module-level skips = 2829 =
  2469 + 360 (the PR's totals reconcile). Full run of that selection started 18:45Z in the background (logs/t-web.log).
- 18:45Z TEETH (tools/mutants.py, scratch copy mut/work, fresh .[dev] 3.11; logs/mutants.log):
  M0 control `8 passed`; M1 `<1` and M1b main's whole pyproject -> `1 failed, 7 passed`, FAILED
  tests/test_dependency_bounds.py::test_fastapi_stays_below_the_first_release_that_requires_opentelemetry with
  "dependencies declares fastapi<1,>=0.110.2, which admits fastapi 0.142.0+ and with it opentelemetry-api" (the ADR's quote,
  exact); M2 `<=0.142.0`, M3 `<0.143`, M3b `<0.142.1`, M8 (a second declaration in an extra), M9 (FastAPI[standard]) -> red
  by the same name; M4 `<0.141` -> FAILED test_known_good_pins_satisfy_the_declared_ranges; M5 no ceiling -> FAILED
  test_the_only_unbounded_requirements_are_the_named_exemptions + the new test; M11 `==0.141.1` -> floor-pin test red.
  HOLES (note N-test): M6 `>=0.110.2,!=0.142.0,<1` and M7 `>=0.110.2,!=0.142.*,<1` -> `8 passed` although both admit
  opentelemetry-carrying fastapi (0.142.1.. / 0.143.0.. up to 0.165.1): the test probes ONE version (0.142.0).
- 18:46Z MPXJ pin: 163d1942… in all nine (6 sh/command + 3 ps1), same as main's; API: its tools/mpxj tree ce261eff… ==
  HEAD:tools/mpxj; parent 66d98c33; it is the last commit touching tools/mpxj on main. (This clone does not hold the pin.)
- 18:47Z REPRODUCIBILITY: (a) build_installers.build() run on a scratch copy with the embedded wheel + that pin -> all NINE
  regenerated installers byte-identical to the committed ones (identical=9 different=0). (b) my own `python -m build
  --wheel` of the fixed tree's build inputs (3.11, setuptools 84.2.1) -> 2,184,252 bytes, 288 members, EVERY member
  byte-identical to the embedded wheel's (METADATA/RECORD included; only the zip's timestamps differ).
- 18:47Z scope: tree hashes of lodestar/, src/, tools/, constraints/, .github/, .githooks/ identical on HEAD and
  origin/main; `build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (1,275,244 bytes)"; `1.0.312` survives only
  in docs (history); the only mode line in the diff is the new ADR (100644).
- 18:48Z CUI guard, exactly CI's call, in an ISOLATED scratch clone (scratch/hotfix-verify/clone-cui; the script moves refs
  and HEAD, so never in a shared tree): `bash tools/ci_cui_guard.sh 34fdf5a4… pull_request` -> "18 file(s) ... the
  blocklist found nothing in this diff" exit 0; `--self-test` exit 0; TEETH: a planted `.xer` committed in that clone ->
  "::error file=planted_probe.xer ... (blocked extension)" exit 1.
- 18:49Z floor job's world (3.11): `pip install --dry-run -e '.[dev]' -c constraints/known-good.txt` exit 0 (fastapi
  0.141.1); `pip install -e . -c constraints/floor.txt pytest pytest-cov httpx` exit 0 -> fastapi 0.110.2, starlette
  0.37.2, pydantic 2.6.0, uvicorn 0.29.0, no opentelemetry; pip check clean; probe GREEN at the floor.
- 18:50Z CLASS BESIDE THE CASE (tools/closure_walk.py: greedy-newest closure from PyPI metadata, marker-aware, extras off,
  12 environments = linux/win32/darwin x py3.11-3.14; FORBIDDEN read from net_guard.py by AST). RED control (main's
  pyproject): 17 dists, `fastapi 0.165.1 -> opentelemetry-api 1.46.0` in all 12. PR's pyproject: 16 dists, FORBIDDEN
  reachable NONE in all 12. The walker's Linux closures equal pip's real fresh installs (17 / 16 dists). So no OTHER
  declared range pulls a forbidden distribution today. (Windows/macOS: metadata only, not installed there.)
- 18:50Z mechanism read from installed code (venvs/red-py313): fastapi 0.165.1 applications.py:1229 `_native_telemetry`;
  telemetry/_asgi.py:332-337 `_logs.get_logger("fastapi", __version__, config["logger_provider"], schema_url=_SCHEMA_URL)`;
  opentelemetry-api 1.46.0 `get_logger(name, *, version=None, schema_url=None, attributes=None, logger_provider=None)`;
  PyPI: 1.46.0 uploaded 2026-12-04T17:20:17.953809Z, latest, not yanked; 1.45.3 2026-12-01T09:38:07Z.
- 18:50Z P10 re-run (venvs/p10, 3.13): bounded wheel GREEN -> `pip install fastapi==0.165.1` pulls opentelemetry-api 1.46.0
  -> RED (500/500) -> `opentelemetry-api==1.45.3` -> GREEN -> `fastapi<0.142` + uninstall otel -> GREEN, pip check clean.
- 18:51Z THE REAL INSTALLER end to end (CI's linux leg, locally; scratch tree copy, HOME and SF_INSTALL_ROOT in scratch,
  BROWSER=true, port 8321 checked free): `SF_INSTALLER_SMOKE=1 bash installer/install-tier1.sh` exit 0, banner v1.0.313,
  venv Python 3.13.18, fastapi 0.141.1, 0 opentelemetry dists; GET / 200 (`<!doctype html>`), static asset 200, /launch 200;
  stop -> down; uninstall OK. (= the ADR's claim, figure for figure.)
- 18:52Z API: open PRs now 7 (#738 #748 #750 #751 #752 #753 + #754) => "6 open pull requests" before #754 HOLDS; remote
  branches now 24 (23 + the hotfix branch) => "23 remote branches" HOLDS; docs/adr per branch (git trees API): 0563 ONLY on
  the hotfix branch; main 0555 0556 0557 0559; #748 0558; #752 0560; #753 0561; #751 0562 — the PR body's "Numbers" HOLD.
- 18:53Z !!! LIVE COLLISION (not a defect of #754; for the lead): #748's head moved to e3e940f5 (committer 18:12:29Z,
  pushed ~18:48:35Z = its CI #2147 / installer-smoke #895 creation; #895 = failure, it inherits the red) and its
  pyproject.toml says `version = "1.0.313"` — the hotfix's number. At #754's push (18:25:56Z) #748 was still 36704bc2 at
  v1.0.310, so HANDOFF's "#748 (ADR-0558, v1.0.310)" and P9's "v1.0.313 free" were TRUE when written. After #754 merges,
  #748 must renumber to 1.0.314 (as #754's documents say) — and git will NOT flag it: both sides changed the version line
  to the same text, so a merge of main into #748 is clean on that line. Versions at heads now: #738 1.0.312, #748 1.0.313,
  #750 1.0.312, #751 1.0.314, #752 1.0.312, #753 1.0.315, #754 1.0.313.
- 18:54Z misquote (note N-quote): ADR-0563:42 and LESSONS:447 quote the 2026-12-02 handoff as "bound `fastapi<0.142` first";
  the archived text (HANDOFF-ARCHIVE, 2026-12-02 (c) section) reads "bound fastapi first, then let the guard walk the
  resolved closure (its own pull request)" — the `<0.142` inside the quotation marks is not in the source (same meaning).
- 18:54Z TestClient (tools/tc_probe.py): main fresh .[dev] -> both GETs RAISED TypeError; hotfix fresh .[dev] -> 200 / 200.
- 18:54Z gate pieces on the PR tree (fresh .[dev] 3.11 tools, --no-cache): `ruff check .` "All checks passed!" (ruff
  0.16.10); `ruff format --check .` "1479 files already formatted"; `node --check` 69 ok, 0 failed. starlette newest on
  PyPI = 1.10.0; no `import starlette` under src/; `python3 lodestar/LODESTAR.pyz --version` -> LODESTAR 2.4.0.
- 18:55Z UPGRADE PATH (note N-upgrade; venvs/upgrade313): a venv installed today by the v1.0.312 wheel (fastapi 0.165.1 +
  opentelemetry-api 1.46.0), then the v1.0.313 installer's own two pip lines over it (`--upgrade pip`; `--force-reinstall
  <1.0.313 wheel>`): fastapi 0.141.1, GET / 200 (repaired) — but `opentelemetry-api==1.46.0` STAYS installed (pip never
  removes an orphan); pip check clean; net_guard.assert_local_only() PASSED; no opentelemetry module imported after
  serving a request. So "carries no opentelemetry-api" is true of a FRESH install only; README-DISTRIBUTABLE's documented
  update path (re-run the new installer over the old install) leaves the forbidden distribution on disk, inert.
- pre-existing, not this PR's (N-filter): starlette 1.10.0's StarletteDeprecationWarning subclasses UserWarning, not
  DeprecationWarning, so pyproject's `ignore:...:DeprecationWarning` filter no longer matches (1 warning shown; same on
  main's fresh env).
- 18:58Z web selection re-run in my fresh .[dev] 3.11 env on the PR tree: `2469 passed, 360 skipped, 3 warnings in 745.58s
  (0:12:25)` exit=0; skips = 357 playwright + 3 by design. EXACTLY the PR's figure (logs/t-web.log).
- 18:58Z `python -m mypy src/` -> "Success: no issues found in 190 source files" (mypy 2.4.1) exit 0; `bandit -q -r src`
  exit 0 (nosec warnings only). `tests/installer` alone here: `72 passed, 3 skipped` (the pin's tree leg; 75 in all).
- 18:58Z STALE-WHEEL demo (note N-wheel; scratch/hotfix-verify/stale): a wheel built from the PR's build inputs with only
  the fastapi line reverted to `<1` (Version 1.0.313, `Requires-Dist: fastapi<1,>=0.110.2`), the nine installers
  regenerated from it while pyproject.toml keeps `<0.142`: `pytest tests/installer` gives the SAME result as the control in
  that git-less copy (`4 failed, 71 passed`, the same four git-dependent tests) — no test reads the embedded wheel's
  Requires-Dist, so a bound edited without a rebuild (or a rebuild from a stale wheel) ships green at the same version.
- 19:01Z !! PR BODY EDITED during the review (~18:48Z; body 6252 -> 6733 bytes): (1) "only floor ..., cui-guard and the three
  LODESTAR Python 3.10 jobs were green" (HOLDS: job list of run 47389113724); (2) the development-environment run now has
  a figure: "2951 passed, 3 failed, 3 skipped", the 3 = the two onepager-caption `[3]`/`[40]` (COMMON's known env reds) +
  `tests/web/test_r10_performance_contract.py::test_panelkit_click_drives_a_performance_tile[jarvis]`, "fail the same way
  on a pristine export of main". CHECKED 19:02Z, system Python (fastapi 0.165.1 + otel 1.45.0 + playwright 1.65.3):
  that r10 test -> `1 failed, 1 passed` with `where 2 = len([20, 19])` at :399 on the PR tree AND on my pristine export
  of main @34fdf5a4 — environment-only, not this change. Collect-only in the dev env: 2957 = 2951 + 3 + 3 (reconciles).
  Full dev-env run started 19:03Z in the background (logs/t-web-devenv.log).
  The TREE's HANDOFF/SESSION-LOG still say "NOT measured on this head" (true at the push).
- 19:01Z state now: main still 34fdf5a4 (PR up to date); #754 draft, mergeable_state blocked (checks); check-runs on
  e7fa023d: browser SUCCESS (18:56:25Z; it failed on main), cui-guard, linux, windows, 3x lodestar success; floor,
  test (3.11), test (3.13) in progress. CI is the lead's to read.
- 19:00Z for the lead (#738 after this merges): in-memory `git merge-tree c153ff6c e7fa023d` (scratch clone) -> ONE
  conflict, docs/STATE/LESSONS-LEARNED.md; tests/ai/test_txlog_law1.py and pyproject.toml merge clean.
- docs additive as claimed (numstat): ARCHIVE +207/-0, SESSION-LOG +39/-0, LESSONS +22/-0, ADR +126, NEXT-SESSION-PROMPT
  +23/-4 (two headings marked MERGED, the closing line), pyproject +21/-9 (version, the bound, three comments), txlog +2/-1,
  bounds test +20. No `@@` marker in any added line; the only "follow-up"/"placeholder" hits sit in the rotated archive text.
- 19:04Z fastapi wheels downloaded (`pip download --no-deps`) and their METADATA read: 0.141.0 / 0.141.1 base = starlette,
  pydantic, typing-extensions, typing-inspection, annotated-doc, 0 telemetry files; 0.142.0 / 0.142.4 / 0.165.1 add
  `opentelemetry-api>=1.44.0`, 4 telemetry files. Inside the ceiling the installed fastapi has no `telemetry/` package.
- 19:05Z Python 3.12.3 fresh install from the embedded wheel: fastapi 0.141.1, no opentelemetry*, pip check clean, GREEN.
  => 3.11.18, 3.12.3, 3.13.18, 3.14.6 all GREEN from the embedded wheel; 3.11 / 3.13 / 3.14 all RED on main's.
- 19:07Z the background dev-environment run of the web selection was STOPPED by me at ~9 % (pids 25805/25807, cwd = my
  worktree) so the verdict reaches the lead early; its full figure stays unverified (see UNVERIFIED).

## UNVERIFIED (said, not silent)
- "2951 passed, 3 failed, 3 skipped" (PR description, dev environment): NOT re-run to the end here. What holds: the dev
  env collects 2957 = 2951 + 3 + 3; the third failure is red on pristine main too; the other two are COMMON's known reds.
- "Authorised by the operator ... 'Start it now, A173 merges it'" (ADR, HANDOFF, PR body): another session's testimony.
- The builder's own clone facts: the pin's commit present, `.git/shallow` md5 unchanged, "75 passed, 0 skipped" (here: 72
  passed + 3 skipped, the pin object is not in this clone; the pin's tools/mpxj tree was checked through the API instead).
- Times of the builder's runs (17:57Z, "in 15:54").
- A fresh install SERVING on Windows or macOS (metadata walk only: same 16-dist closure, nothing forbidden).
- Who clicked merge on #745 / #749 (the API shows the operator's account for every merge).
- The whole suite on this head: CI's (#2145, in progress at 19:01Z) and the hotfix-suite agent's — not mine.

## FINAL STATE 19:07Z
Nothing changed in any worktree (my worktree: `git status --short` 0 lines; tests ran with PYTHONDONTWRITEBYTECODE=1 and
-p no:cacheprovider; ruff --no-cache; mypy cache in scratch). Nothing pushed, nothing posted. Scratch holds: venvs/, trees/
(git archive exports of both commits), clone-cui/ (isolated clone; it carries one probe commit of mine, never pushed),
logs/, api/ (REST answers and job logs), tools/ (my scripts). Git commands used: fetch, worktree add --detach (brief's),
and clone / checkout / commit / reset --soft ONLY inside scratch/hotfix-verify/clone-cui.
