# Hotfix notes — fastapi<0.142 bound (opentelemetry-api 1.46.0 breaks fresh installs)
Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/hotfix  branch claude/hotfix-fastapi-otel-bound  base origin/main 34fdf5a4 (v1.0.312)
Started 2026-12-04.
## Log
### Step 1 RED (2026-12-04 ~17:57Z) — PROVEN
- venv build/hotfix/red311 (CPython 3.11.18), `pip install --no-cache-dir <worktree @ 34fdf5a4>`, fresh resolution:
  fastapi 0.165.1, opentelemetry-api 1.46.0, starlette 1.10.0, pydantic 2.14.4, uvicorn 0.55.0 (schedule-forensics 1.0.312).
- Installed server (`python -I -c "...launcher main(port=18431, open_browser=False, manage_ollama=False)"`): GET / 500,
  /static/app.js 500, /launch 500; server log: fastapi/applications.py:1229 `_native_telemetry` -> fastapi/telemetry/_asgi.py:332
  `_logs.get_logger("fastapi", __version__, config["logger_provider"], schema_url=...)` ->
  `TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were given`.
- otel 1.46.0 opentelemetry/logs/_internal/__init__.py:500 `def get_logger(name, *, version=None, schema_url=None, attributes=None, logger_provider=None)`.
- fastapi 0.165.1 METADATA: `Requires-Dist: opentelemetry-api>=1.44.0` (unconditional).
- TestClient probe (probe/tc_probe.py, + httpx 0.29.0, PYTHONPATH=wt/src): GET /static/app.js and / RAISE the same TypeError. PROBE RED exit 1.
- CI evidence: installer-smoke run 47389112603 linux "Smoke-run tier1 end-to-end": curl (22) 500 x30, `static asset: HTTP 500`, exit 22.
- Note: `pip install <dir>` builds IN-TREE (build/, src/*.egg-info, gitignored) — removed; install from a scratch copy next time.
### QC-3 — the plan's load-bearing assumptions (attacked before the edit)
- P1 SURVIVED (PyPI JSON, per-version requires_dist): fastapi 0.141.0/0.141.1 base requires = starlette>=0.46.0, pydantic>=2.9.0,
  typing-extensions, typing-inspection, annotated-doc — NO opentelemetry; 0.142.0 adds `opentelemetry-api>=1.44.0` (base). 0.142.0 uploaded 2026-09-29T17:56:37Z.
- P4 SURVIVED: newest <0.142 = 0.141.1 (2026-07-29T17:18:04Z), not yanked, PyPI `vulnerabilities` [] for 0.141.0/0.141.1.
- otel-api 1.46.0 upload 2026-12-04T17:20:17.953809Z (PyPI JSON) — matches the reported time.
- P9 SURVIVED: ADR-0563 + v1.0.313 free: main ADRs up to 0559 (+0556); open PRs #748 0558 (v1.0.310), #752 0560, #753 0561 (v1.0.315),
  #751 0562 (v1.0.314), #750 (0556, into #746), #738 none; 23 remote branches checked for docs/adr/05(5[6-9]|6x).
- TO TEST: P2 no otel in fresh closure (base + .[dev]); P3 code runs on 0.141.1 + newest starlette (0.141.1 leaves starlette unbounded above);
  P5 pip-audit clean on fresh .[dev] (CI test job runs it); P6 bounds tests green; P7 wheel METADATA carries the bound;
  P8 version bump touches nothing LODESTAR carries; P10 the bound is the cause of green (mutation: force fastapi 0.165.1 into the bounded venv -> red).
### Step 2 BOUND (edit made): pyproject.toml `"fastapi>=0.110.2,<0.142"` + a Law-1-ceiling comment; the `<1` paragraph reworded for uvicorn.
### Step 3 GREEN (2026-12-04 ~18:02Z) — PROVEN
- Scratch copy of the bounded tree's build inputs (git ls-files pyproject.toml README.md LICENSE src -> build/hotfix/src-green; no in-tree build).
- venv build/hotfix/green311 (3.11.18), `pip install --no-cache-dir src-green`: fastapi 0.141.1, starlette 1.10.0 (NOT gated by fastapi 0.141.1:
  `starlette>=0.46.0` has no ceiling), pydantic 2.14.4, uvicorn 0.55.0; `pip list | grep -ci opentelemetry` = 0 (whole closure listed in log).
- Installed server port 18432: GET / 200, /static/app.js 200, /launch 200, /groups 200 (/analysis 404 = route is /analysis/{name}); 0 tracebacks; shutdown via POST /api/shutdown 200.
- TestClient probe: GET /static/app.js 200, / 200, PROBE GREEN.
- P10 mutation (venv mut311, bounded tree): M0 bounded GREEN; M1 force fastapi==0.165.1 -> pulls otel-api 1.46.0 -> PROBE RED (the TypeError);
  M2 fastapi 0.165.1 + otel-api 1.45.3 -> GREEN (mechanism = the otel 1.46.0 release, not fastapi alone);
  M3 back to fastapi<0.142 + otel uninstalled -> GREEN.
### Step 2 cont. — tests touched
- New test tests/test_dependency_bounds.py::test_fastapi_stays_below_the_first_release_that_requires_opentelemetry (+ const FIRST_FASTAPI_REQUIRING_OPENTELEMETRY = 0.142.0).
  Scratch copy (build/hotfix/mutroot, never the worktree): RED on origin/main's pyproject (`fastapi<1`: "admits fastapi 0.142.0+ and with it opentelemetry-api"),
  GREEN on the bound; mutants `<=0.142.0` and `<0.143` both RED by name. Existing bounds tests have teeth for this line too: `<0.141` -> known-good 0.141.1 outside range (RED);
  ceiling dropped -> unbounded set != exemptions (RED).
- Comment-only: tests/ai/test_txlog_law1.py REVIEWED_RUNTIME_DEPENDENCIES note (otel-api taken out of the closure by ADR-0563); pyproject filterwarnings comment
  (`fastapi<1` gating starlette was false: 0.141.1 declares starlette>=0.46.0, fresh install took starlette 1.10.0).
- Version bumped to 1.0.313 (only literal outside docs/installers is pyproject.toml:23).
- net_guard evidence (red311): declared runtime deps = fastapi, jinja2, pydantic, python-multipart, uvicorn; forbidden-among-declared = {};
  assert_local_only() PASSED while opentelemetry-api (and httpx/httpcore, which I added for the probe) were INSTALLED.
- dev311 (fresh `src-green[dev]`, 3.11): fastapi 0.141.1, starlette 1.10.0, ruff 0.16.10, mypy 2.4.1, pytest 9.2.0, pip-audit 2.10.1; otel count 0;
  `pip-audit --progress-spinner=off` exit 0 "No known vulnerabilities found".
- dev311 pytest: test_dependency_bounds + guards/test_egress + ai/test_txlog_law1 + web/test_airgap = 100 passed (before the new test; bounds file now 8 passed).
- PyPI re-check: all 55 fastapi releases 0.142.0..0.165.1 carry opentelemetry-api in BASE requires (none missing); starlette latest = 1.10.0.
- ADR drafted: docs/adr/0563-fastapi-is-bounded-below-the-first-release-that-requires-opentelemetry.md
- Background: dev311 tests/web+guards run (start 18:07:33Z, log build/hotfix/web-dev311.log); dev-env run (log build/hotfix/web-devenv.log).
### Step 5 wheel + installers (built ~18:12Z, after the last pyproject/src edit; docs do not enter the wheel)
- `python -m build --wheel --outdir dist/wheel` (build 1.6.1, py3.13): schedule_forensics-1.0.313-py3-none-any.whl 2,184,252 bytes, 288 entries;
  METADATA `Requires-Dist: fastapi<0.142,>=0.110.2`. In-tree build/ + egg-info removed afterwards.
- `SF_MPXJ_REF=163d1942… python tools/installer/build_installers.py <wheel>`: nine installers written (ps1 2924 KB, sh/command 2937 KB), MPXJ pinned to 163d1942;
  the pin's commit is in the clone's own objects (no alternates), parent 66d98c33 is the shallow boundary — the depth-2 fetch had already been made; not repeated.
  .git/shallow md5 f2ad3154… before and after.
- tests/installer/: 75 passed (0 skipped). build_lodestar --check: current, 1,275,244 bytes; src/ and lodestar/ identical to origin/main.
- REAL installer smoke (the CI linux end-to-end leg, locally): SF_INSTALLER_SMOKE=1 SF_INSTALL_ROOT=build/hotfix/SFSmoke bash installer/install-tier1.sh -> exit 0;
  venv (system python3 3.13.18): fastapi 0.141.1, starlette 1.10.0, schedule-forensics 1.0.313, otel 0; start -> / 200 (doctype html), /static/app.js 200; stop -> down; uninstall OK; run.log 0 tracebacks.
- Docs drafted: ADR-0563; lessons (c) entry at top of Part VIII; kickoff "eighteenth" block + 16th/17th marked MERGED; HANDOFF rotated
  (archived section verbatim, heading demoted; archive tail + pointer block byte-identical); SESSION-LOG entry drafted in build/hotfix/session-log-entry.md.
- Drift guards seen RED first: test_session_log_references_latest_adr (before the log entry); test_a0923_doc_014 (kickoff closing line
  "Highest ADR 0559. Version 1.0.312." -> fixed to 0563 / 1.0.313; Schema 2.17.0 = model SCHEMA_VERSION) -> 1 passed.
- Static gate (dev311 = CI-fresh versions): ruff check . 0 (All checks passed) · ruff format --check . 0 (1479 files) · mypy src/ 0 (190 files, mypy 2.4.1) ·
  bandit -q -r src exit 0 · node --check 69 files, 0 failed.
- known-good lock still resolves: `pip install --dry-run -e src-green[dev] -c constraints/known-good.txt` exit 0.
- Doc-reading suites (dev311): tests/audit/{doc,tst,cpm} + guards/test_precommit_blocklist: 179 passed, 78 xfailed, 1 failed (doc_014, fixed -> passes).
### Step 3 suites
- dev311 (fresh bounded .[dev], py3.11.18): tests/web/ + test_dependency_bounds + guards/test_egress + ai/test_txlog_law1:
  2469 passed, 360 skipped (357 playwright-not-installed, 2 INCIDENTAL_SVG by design, 1 empty param set), exit 0, 15:54 (18:07:33Z-18:23:33Z).
- dev env run (fastapi 0.165.1 + otel 1.45.0, playwright present): still running at push time (~35% at 18:22Z) — decided to push without it (urgent; CI ~1.5 h);
  result to be added to the PR body by edit (no commit, no CI restart) and to the return.
### Step 7 commit/push/PR
- Final gate on the finished tree (dev311 = CI-fresh): ruff check . 0 · ruff format --check . 0 (1479) · mypy src/ 0 (190) · bandit exit 0 · node --check 69/0 ·
  state-docs + standing-rules + bounds + egress + installer + doc_014: 121 passed · build_lodestar --check current. HANDOFF 11,042 bytes, one (prior) heading.
- origin/main re-fetched right before commit: still 34fdf5a4; .git/shallow md5 unchanged after the fetch.
- Commit e7fa023d (parent 34fdf5a4), 18 files; pushed `claude/hotfix-fastapi-otel-bound`; DRAFT PR #754
  https://github.com/polittdj/Schedule-Manipulation-Analysis-Tool-Experiment/pull/754 (no @ in body).
- PR #754 CI: installer-smoke #894 (run 47397662244) SUCCESS — linux end-to-end leg: `<!doctype html>`, `static asset: HTTP 200`, `uninstall OK` (18:29Z); windows success.
  CI #2145 (run 47397662254) started.
- main CI #2136 (run 47389113724) concluded: test (3.11) FAILURE (1188 failed, 6454 passed, 605 skipped, 52 xfailed, 675 errors; 'get_logger() takes 1 positional argument' x4340 in the log; fastapi 0.165.1 installed), test (3.13) FAILURE, browser FAILURE, floor success, cui-guard + lodestar x3 success.
- dev env run (fastapi 0.165.1 + otel 1.45.0, playwright 1.65.3, PYTHONPATH=wt/src): 3 failed, 2951 passed, 3 skipped, exit 1, 38:03 (18:08:58Z-18:47:06Z).
  The 3 = test_onepager_caption_browser::test_the_data_date_captions_box_clears_the_last_band_on_both_pages[3] and [40], test_r10_performance_contract::test_panelkit_click_drives_a_performance_tile[jarvis]
  (browser tests; CI's test jobs skip them — no playwright). Targeted re-run: same 3 fail. PRISTINE origin/main export (git archive 34fdf5a4 pyproject src tests -> build/hotfix/pristine-main): same 3 fail, 1 pass
  => pre-existing in this container's dev env, not this change (src/ byte-identical to main).
- Extra dev311 runs (CI-like env): pyproject-reading tests (audit exp, import_path_hardening, java_search_roots, packaging_license, launcher_single_instance) 202 passed 1 xfailed;
  fastapi-using tests outside tests/web (pass_fail_battery, ssi_path_page_slack, xer_encoding, mpp_capability_probe, xer_under_an_mpp_name, onepager_links_resume,
  audit web/ui/imp/ai/cui/met) 493 passed 8 skipped 27 xfailed.
- PR body updated twice by PATCH (no CI trigger: ci.yml pull_request has default types, no `edited`).
- Open at return: CI #2145 test (3.11)/(3.13)/floor/browser running; cui-guard + lodestar x3 green; installer-smoke #894 green.
- Potential collision: another agent's task list mentions "748-verify2 (c): v1.0.313 pins" — #748's GitHub head is still 1.0.310; coordinator said #748 takes 1.0.314 after this.
