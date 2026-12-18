# hotfix-suite — notes (id `hotfix-suite`). Times by `date -u`, 2026-12-04.

Task: run the WHOLE suite ONCE on claude/hotfix-fastapi-otel-bound (PR #754, expected head e7fa023d) in a fresh venv; triage every failure.
I change nothing, push nothing.

## STATE
- [x] 18:33:59Z read COMMON-S7.md, briefs/hotfix-suite.md (+ hotfix-verify-ADDENDUM.md, notes/hotfix.md, notes/S7-lead.md as context/testimony).
      No predecessor: notes/hotfix-suite.md, wt/hotfix-suite, scratch/hotfix-suite all absent at start.
- [x] step 1 fetch + worktree (18:34Z)
- [x] step 2 venv + pip install -e '.[dev]' + pip list (18:35Z)
- [x] step 3 whole suite (ONE process) — DONE 18:37:17Z..19:10:31Z, exit=1, see RESULT
- [x] step 4 triage (19:12Z..19:16Z) — 2 failures, both `environment` (the image's pdfdetach stand-in); 0 errors

## LOG

### step 1 — fetch + worktree (18:34:03Z..18:34:20Z)
- `git -C <repo> fetch origin claude/hotfix-fastapi-otel-bound` exit 0; FETCH_HEAD = e7fa023d7d35d4c995189dd3adfd153321fbbf5a
  (1 commit on 34fdf5a4; committer time 2026-12-04T18:25:39Z; subject "ADR-0563: fastapi bounded below 0.142 - a fresh install
  answered HTTP 500 on every request · v1.0.313").
- `git ls-remote origin` 18:34Z: refs/heads/main = 34fdf5a4bd82352f186f1ce8e6670dc609c23109; refs/heads/claude/hotfix-fastapi-otel-bound = e7fa023d7d35...
- `git worktree add --detach $B/wt/hotfix-suite FETCH_HEAD` exit 0; `git rev-parse HEAD` there = e7fa023d7d35d4c995189dd3adfd153321fbbf5a; `git status --short` empty.
- diff 34fdf5a4..HEAD: 18 files (5 state docs, 1 ADR, 9 installers, pyproject.toml, tests/ai/test_txlog_law1.py, tests/test_dependency_bounds.py).

### step 2 — venv (18:34:51Z..18:35:11Z)
- `python -m venv $B/scratch/hotfix-suite/venv` (Python 3.13.18, include-system-site-packages = false); then, cwd = worktree, as CI's `test`
  job: `python -m pip install --upgrade pip` (26.2.2 -> 26.3) and `python -m pip install -e '.[dev]'` exit 0
  (logs: scratch/hotfix-suite/pip-upgrade.log, pip-install.log; full freeze: scratch/hotfix-suite/pip-freeze.txt, 61 lines).
- pip list: fastapi 0.141.1 · starlette 1.10.0 · pydantic 2.14.4 (pydantic_core 2.50.5) · uvicorn 0.55.0 · opentelemetry*: NONE (0 lines)
  · also httpx 0.29.0, httpcore 1.0.9, anyio 4.16.0, pytest 9.2.0, pytest-cov 7.1.0, coverage 7.18.0, Jinja2 3.1.6,
  python-multipart 0.0.34, setuptools 84.2.1, schedule-forensics 1.0.313 (editable -> the worktree). playwright: NOT installed
  (CI's `test` job does not install `[browser]` either -> the browser modules importorskip-SKIP here, as there).
- IMPORT PROOF: `venv/bin/python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/145695053445/scratchpad/build/wt/hotfix-suite/src/schedule_forensics/__init__.py (same from cwd=/ and cwd=worktree).

### step 3 — the ONE whole-suite process
- Launcher: scratch/hotfix-suite/run_suite.sh (the brief's pytest line verbatim; started with `setsid nohup bash run_suite.sh &`).
  QC-3 on the launch: a dummy `setsid nohup` loop was SEEN to keep ticking across three tool calls (survive.txt) before the real launch,
  so the run does not depend on any tool-call timeout. `$!` is NOT the pid (setsid forks): the script writes its own pid to run.pid.
- ENVIRONMENT CHOICE (mine; the brief fixes the command, not the env): PATH is prefixed with the venv's bin, as CI's setup-python puts the
  job's interpreter first on PATH; otherwise a test that resolves `python`/`schedule-forensics` through PATH would reach the SYSTEM Python,
  whose editable install is the MAIN tree (COMMON-S7's import trap). grep found no test with a bare python/pytest/ruff/mypy argv[0], so this
  is belt and braces. Nothing else changed: TMPDIR=/tmp, PYTHONDONTWRITEBYTECODE=1, PYTHONUNBUFFERED=1, JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64
  (bin/java -rwxr-xr-x root, not world-writable), PLAYWRIGHT_BROWSERS_PATH set but playwright absent, LODESTAR_PYTHON310 UNSET (that module skips,
  as in CI's `test`), SF_ROUTE_COVERAGE unset, uid 0. Tools: java 21.0.13.1, node v22.23.5, LibreOffice 24.2.7.2, /usr/local/bin/pdfdetach present.
- START 2026-12-04T18:37:17Z (scratch/hotfix-suite/run.start); head file run.head = e7fa023d7d35d4c995189dd3adfd153321fbbf5a.
  run_suite.sh pid 14731, pytest pid 14734. Load at start: 1.28 (one other agent's pytest was running).
- Log: $B/notes/hotfix-suite.log (last line will be `exit=<n>`); end time lands in scratch/hotfix-suite/run.end.

PROGRESS (date -u, percentage from the log's last complete progress line):
- 18:38:58Z [  4%] done=502 F=0 E=0 x=90 (the x's are tests/audit's xfail ledger) load 3.2 — comparison venv built meanwhile (see TRIAGE PREP)
- 18:48:36Z pct=[ 47%] done=4270 pass=4009 F=0 E=0 s=155 x=106 X=0 load=4.15 3.75 2.49 pytest_alive=1 log_bytes=4742

### TRIAGE PREP (built 18:38:03Z..18:38:22Z while the suite ran; light, no test process)
- main worktree: scratch/hotfix-suite/main-wt, detached at 34fdf5a4bd82352f186f1ce8e6670dc609c23109 (= `git ls-remote origin refs/heads/main` at 18:34Z).
- comparison venv: scratch/hotfix-suite/venv-main (Python 3.13.18), in main-wt: `pip install --upgrade pip` + `pip install -e '.[dev]' 'fastapi<0.142'`
  exit 0. `diff` of the two `pip list --format=freeze` outputs minus the schedule-forensics line: IDENTICAL (60 third-party pins the same);
  schedule-forensics 1.0.313 (hotfix, editable -> wt/hotfix-suite) vs 1.0.312 (main, editable -> scratch/hotfix-suite/main-wt).
  Import proof from cwd=/: .../scratch/hotfix-suite/main-wt/src/schedule_forensics/__init__.py.
  So the two environments differ ONLY by the tree (the branch's 18 files).
- Re-run recipe for a failing test T (after the suite has finished — one heavy process at a time):
  hotfix: cd $B/wt/hotfix-suite && PATH=$B/scratch/hotfix-suite/venv/bin:$PATH $B/scratch/hotfix-suite/venv/bin/python -u -m pytest "T" -q -p no:cacheprovider
  main:   cd $B/scratch/hotfix-suite/main-wt && PATH=$B/scratch/hotfix-suite/venv-main/bin:$PATH $B/scratch/hotfix-suite/venv-main/bin/python -u -m pytest "T" -q -p no:cacheprovider
- 18:57:45Z pct=[ 59%] done=5384 pass=5116 F=0 E=0 s=162 x=106 X=0 load=2.96 3.25 2.80 pytest_alive=2 log_bytes=5977
- 19:07:28Z pct=[ 93%] done=8410 pass=7965 F=2 E=0 s=337 x=106 X=0 load=3.93 3.90 3.20 pytest_alive=1 log_bytes=9338
- 19:10:46Z pct=[100%] done=8941 pass=8344 F=2 E=0 s=489 x=106 X=0 load=2.15 3.13 3.04 pytest_alive=0 log_bytes=99810
680:exit=1

### RESULT of the ONE whole-suite run (head e7fa023d7d35d4c995189dd3adfd153321fbbf5a)
- start 2026-12-04T18:37:17Z, end 2026-12-04T19:10:31Z (run.start / run.end); pytest's own clock: 1980.76s (0:33:00).
- SUMMARY LINE (verbatim, log line 679): `2 failed, 8344 passed, 523 skipped, 106 xfailed, 7 warnings in 1980.76s (0:33:00)`
- last line: `exit=1`   (pytest's exit code; the `echo` is the brief's, after a `;`, no pipe)
- FAILED (log 677-678; tracebacks 126-238):
  1. tests/reports/test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes
     `assert '1 embedded files\n1: lodestar-session.json\n' in "1 embedded files\n1: 'lodestar-session.json'\n"` (test_pdf_export.py:495)
  2. tests/reports/test_pdf_export.py::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants
     `subprocess.CalledProcessError: Command '['/usr/local/bin/pdfdetach', '-saveall', '-o', ...]' returned non-zero exit status 1.` (:876 -> _run :123)
  ERROR lines: 0. XPASS lines: 0.
- SKIPPED 523 = 514 "playwright not installed" (the fresh `.[dev]` venv has no playwright — as CI's `test` job) + 3 tests/installer/test_installers.py:518
  "pin 163d1942... not dereferenceable in this clone — tree-equality leg unavailable" + 2 tests/guards/test_loopback_allowlist.py:309 (parameter does not
  round-trip through urlparse) + 2 tests/web/test_axis_titles.py:310 (incidental SVG) + 1 tests/web/test_axis_titles.py:289 (empty parameter set)
  + 1 tests/reports/test_onepager_date_runs.py:1795 (LODESTAR_PRISTINE_SRC not set). (316 SKIPPED lines; the [N] counts sum to 523 — computed with awk.)
  NOT skipped: tests/lodestar/test_lodestar_py310.py — `python3.10` IS on PATH here (/root/.local/bin/python3.10 = 3.10.20), so that module RAN.
  The two `test_onepager_caption_browser.py` items on COMMON-S7's env list did not run at all here (playwright absent: `SKIPPED [2] ...caption_browser.py:95`).
- XFAILED 106: tests/audit/test_audit_20260923_{cpm 50, doc 16, tst 12, imp 9, ai 5, web 5, cui 4, met 2, exp 1}.py + tests/importers/test_xer_encoding.py 2
  (the repo's own xfail ledgers; none is in a file this branch touches).
- WARNINGS 7: 1x StarletteDeprecationWarning at fastapi/testclient.py:1 ("Using `httpx` with `starlette.testclient` is deprecated; install `httpx2`")
  + 6x DeprecationWarning fork() in a multi-threaded process (tests/web/test_offload.py, 5 tests).

### The 3 installer skips — looked at because this branch REBUILT the nine installers
- test_the_converter_pin_is_a_real_touch_not_a_shallow_graft_artifact[ps1|sh|command]: leg 1 (pin is not a shallow boundary of this clone) PASSED
  (it ran before the skip); leg 2 (pin's tools/mpxj tree == HEAD's) SKIPPED: this clone is shallow (`git rev-list --count HEAD` = 51; .git/shallow has 2 lines;
  `git cat-file -e 163d1942...^{commit}` exit 128).
- The pin is UNCHANGED by the branch: grep of `raw.githubusercontent.com/.../<40hex>/tools/mpxj` over the nine installers gives 9x 163d1942030851cae63bbf6cb50e8ed37795bb5a
  in BOTH trees (hotfix and main 34fdf5a4); `git rev-parse HEAD:tools/mpxj` = `git rev-parse 34fdf5a4:tools/mpxj` = ce261effa5768ec82a79f4da9f244791f996aafd;
  the branch touches nothing under tools/. So the same 3 skips happen on main, and in any depth-1 CI checkout.
- The skipped leg, executed another way (19:12:01Z, read-only REST): `gh api "repos/<repo>/contents/tools?ref=163d1942030851cae63bbf6cb50e8ed37795bb5a"`
  -> `dir mpxj sha=ce261effa5768ec82a79f4da9f244791f996aafd` = HEAD:tools/mpxj. The pinned commit serves the same tree: the leg HOLDS.
  (I did NOT fetch the pin into the shared clone: a depth-1 fetch would make it a shallow boundary and turn leg 1 red for every agent.)

### step 4 — TRIAGE (19:12Z..19:16Z; each run is one small targeted process, after the suite had ended)
Both failures -> `environment`. Neither is a flake claim: each is red every time it was run (in the suite, alone on the hotfix, alone on main).
| test | hotfix alone | main 34fdf5a4 alone (venv-main: same 60 third-party pins, `fastapi<0.142`) |
| tests/reports/test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes | `1 failed in 0.56s` exit=1 | `1 failed in 0.51s` exit=1 |
| tests/reports/test_pdf_export.py::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants | `1 failed in 0.66s` exit=1 | `1 failed in 0.30s` exit=1 |
- Same assertion text in all runs: (1) `assert '1 embedded files\n1: lodestar-session.json\n' in "1 embedded files\n1: 'lodestar-session.json'\n"`;
  (2) `CalledProcessError: Command '['/usr/local/bin/pdfdetach', '-saveall', '-o', ...]' returned non-zero exit status 1`.
- MECHANISM (read, not guessed): `/usr/local/bin/pdfdetach` is this image's POSIX-shell STAND-IN for poppler's pdfdetach ("Only `pdfdetach -list FILE.pdf`
  works in this image. Saving is switched off..."). Its `-list` prints `repr(file.name[:200])` — hence the QUOTED name of failure 1 — and every other
  invocation prints the notice and `exit 1` — hence failure 2. The real poppler 24.02.0 binary sits behind it at /usr/bin/pdfdetach (`which -a`).
  I did NOT route the tests to /usr/bin/pdfdetach: the stand-in is the image's deliberate guard, and COMMON-S7 says "name them, do not chase them".
- Both are on COMMON-S7's environment list. The test file is byte-identical in the two trees (sha256 c041f4569143519ed488...; the branch's 18 files do not
  include it nor anything under src/schedule_forensics/reports).
- Logs: scratch/hotfix-suite/rerun-hotfix-*.log, rerun-main-*.log.
- Commands (cwd = the tree; PATH prefixed with that venv's bin):
  hotfix: $B/scratch/hotfix-suite/venv/bin/python -u -m pytest "<test id>" -q -p no:cacheprovider
  main:   $B/scratch/hotfix-suite/venv-main/bin/python -u -m pytest "<test id>" -q -p no:cacheprovider   (cwd scratch/hotfix-suite/main-wt)
- exit=1 of the whole run is owed to these two FAILED lines alone: 0 ERROR lines, pytest's code 1 = "tests failed" (not 2/3/4).

### Extra checks I added (not in the brief; all small, all read-only for every tree)
1. WHAT WAS COLLECTED (19:14:21Z..19:14:54Z): `pytest --collect-only -q -p no:cacheprovider` — hotfix `8941 tests collected in 13.76s`, main `8940 tests
   collected in 15.49s`. `comm` of the sorted node ids: only in hotfix = tests/test_dependency_bounds.py::test_fastapi_stays_below_the_first_release_that_requires_opentelemetry;
   only in main = (nothing). So the branch adds ONE test and removes none; that one test is among the 8344 passed (it is on no FAILED/SKIPPED/XFAIL line).
   Arithmetic: 8941 items = 8344 passed + 2 failed + 489 skipped at run time + 106 xfailed; the summary's 523 skipped = 489 + 34 modules skipped at
   collection (module-level importorskip("playwright")).  (collect-hotfix.txt / collect-main.txt in scratch/hotfix-suite)
2. THE SUITE HAS TEETH FOR THE DEFECT — red before green (19:15:02Z..19:15:54Z). scratch/hotfix-suite/venv-red = main 34fdf5a4 installed FRESH with
   `pip install -e '.[dev]'` and NO bound: fastapi 0.165.1 + opentelemetry-api 1.46.0 (diff of freezes vs the hotfix venv: exactly those two lines).
   `pytest tests/web/test_airgap.py tests/test_smoke.py -q -p no:cacheprovider`:
   - RED   main fresh (venv-red):            `3 passed, 2 warnings, 4 errors in 2.06s`  exit=1 — 4x `TypeError: get_logger() takes 1 positional argument but
     3 positional arguments (and 1 keyword-only argument) were given`   (redcontrol-main-fresh.log)
   - GREEN hotfix head (venv):               `7 passed, 1 warning in 12.76s`  exit=0   (redcontrol-hotfix.log)
   - GREEN main + 'fastapi<0.142' (venv-main): `7 passed, 1 warning in 12.47s` exit=0  (redcontrol-main-bounded.log)
3. WARNING, not a failure, PRE-EXISTING (19:13:33Z): starlette 1.10.0's `StarletteDeprecationWarning` MRO is [StarletteDeprecationWarning, UserWarning, Warning, ...]
   — `issubclass(..., DeprecationWarning)` is False — so pyproject.toml's `ignore:Using \`httpx\` with \`starlette.testclient\`:DeprecationWarning` filter does not
   match it and the warning is printed (1 of the 7). Same on main in venv-main (`tests/web/test_offload.py`: `10 passed, 5 warnings in 2.81s`, the same line
   shown). The filter LINE is unchanged by the branch (only the comment above it changed, and that comment still says the line "stays"). For the reviewer/lead:
   a note, nothing red.
4. CI on e7fa023d at 19:16:01Z (REST check-runs, read-only): success = linux, windows, cui-guard, browser (measured-box proof, 18:27:23Z-18:56:25Z),
   lodestar on Python 3.10 x3; IN PROGRESS = test (3.11), test (3.13), floor (declared minimum). PR #754: head e7fa023d7d35..., base 34fdf5a4..., draft, open.
5. After everything: both worktrees `git status --short` empty, HEADs unchanged (e7fa023d... / 34fdf5a4...).

### UNVERIFIED
- The 514 playwright-gated tests did not run here (no playwright in a `.[dev]` venv — CI's `test` job is the same); CI's `browser` job reports success on this
  head (REST 19:16Z) — I did not read its log.
- The two pdfdetach tests were not seen GREEN anywhere by me (not with real poppler). What would settle it: CI's `test` log on this head, or a machine whose
  `pdfdetach` is poppler's.
- Python 3.13.18 only. CI's `test (3.11)` and `test (3.13)` were still running at 19:16Z; I measured no 3.11 run. No coverage was collected (CI's 70 % / 85 %
  gates are CI's). Not run by me: ruff, ruff format, mypy, bandit, pip-audit, node --check, the parity gate's no-skip wrapper, the `floor` job.
- tests/reports/test_onepager_date_runs.py:1795 skipped (LODESTAR_PRISTINE_SRC not set) — the test names its own pinned-digest twin as holding the list.
- One run under shared load (load average 1.3-4.2, other agents' pytest on the same 4 cores): no timing failure appeared, so none was triaged.

### LEFT IN PLACE (for a successor / the lead; nothing else was written anywhere)
- $B/wt/hotfix-suite (detached e7fa023d), scratch/hotfix-suite/main-wt (a registered detached worktree at 34fdf5a4), three venvs under scratch/hotfix-suite
  (venv = hotfix fresh; venv-main = main + 'fastapi<0.142'; venv-red = main fresh, the red control), logs beside them. No fetch of the installer pin, no edit,
  no commit, no push, no GitHub write.
- Memory: no stored note was needed or used for this task.

## STATE: ALL FOUR STEPS DONE (notes written 19:17:13Z). Nothing in progress. Next step: none but the return.

### Addendum 19:18Z — the parity paths inside the whole run
- No SKIPPED / XFAIL / FAILED / ERROR line of the log names tests/parity/, tests/engine/test_ssi_leveled_uid152.py or tests/importers/test_msp_views.py
  (grep count 0), so every item collected under CI's parity-gate paths RAN and PASSED here (Java 21 present; the needs_java / needs_mpp legs did not skip).
  The `-m parity` gate step with its no-skip wrapper was not run as its own command.
- Red control detail (redcontrol-main-fresh.log:706-710): the 4 ERRORs are tests/web/test_airgap.py::test_every_get_route_serves_no_external_reference,
  ::test_every_vendored_static_asset_is_clean, ::test_security_headers_enforce_the_airgap_in_the_browser, ::test_assets_are_local_relative; each traceback
  ends `fastapi/applications.py:1229: in __call__` -> `fastapi/telemetry/_asgi.py:332: TypeError` (4 + 4 frames counted by grep).
- Worth remembering (learned in THIS run, 2026-12-04): (a) the whole suite in a fresh `.[dev]` venv (Python 3.13, no playwright, no coverage) is 8941 items
  and took 33 min on this 4-core container under shared load; (b) a `setsid nohup ... &` process outlives the tool call that started it, and `$!` is not
  its pid (setsid forks) — have the script write `$$` itself.

RETURN being sent at 19:18:36Z by `date -u` (StructuredOutput): summary line, exit 1, 2 failures both `environment`, UNVERIFIED list as above.
