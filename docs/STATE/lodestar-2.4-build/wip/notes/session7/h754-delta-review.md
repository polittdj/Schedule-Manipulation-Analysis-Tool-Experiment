# h754-delta-review — independent review of 4a8c207c (PR #754 documents-only correction). Notes written as I go.

Reviewer: subagent, started 2026-12-04T19:46:37Z (`date -u`). I change nothing, push nothing, post nothing.
Worktree read-only: /tmp/claude-0/s/145695053445/scratchpad/build/wt/h754 @ 4a8c207caa045917be88d59c95f8d44d6f51e016 (`git rev-parse HEAD`).
Scratch: /tmp/claude-0/s/145695053445/scratchpad/build/scratch/h754-delta/

## STATE (all nine items DONE at 20:01Z; nothing in progress; next step: the return)
- [x] read COMMON-S7.md, the diff (`git diff e7fa023d 4a8c207c`: 5 files, +31 -9)
- [x] item 1 (who merged #747/#746)                       -> TRUE
- [x] item 2 (whole-suite line)                           -> figures TRUE; two clauses FALSE (D1, D2)
- [x] item 3 (fresh installs 3.11-3.14; main's wheel 500) -> TRUE (3.12 re-run; main's wheel 163/163 requests 500)
- [x] item 4 (install OVER v1.0.312 keeps otel)           -> TRUE (reproduced)
- [x] item 5 (quotations of the 2026-12-02 handoff)       -> TRUE in ADR + LESSONS; a sibling misquote left at HANDOFF.md:118
- [x] item 6 (known-good.txt comment)                     -> TRUE
- [x] item 7 (ADR Suites bullet + "Nothing removes")      -> "is NOT measured" FALSE (D3); the rest TRUE
- [x] item 8 (nothing else changed; size guard; tests)    -> TRUE
- [x] item 9 (still false / stale)                        -> S1..S5

## ITEM 1 — "squash-merged by the merge coordinator (session A172, at the operator's standing request)" — TRUE
- `git log -1 --format=%B a4ac3e56` body: "Merged by the merge coordinator (session A172) at the operator's standing request, after every
  check passed on fd5d0882, which is up to date with main @ 5b907599."
- `git log -1 --format=%B 34fdf5a4` body: "Merged by the merge coordinator (session A172) at the operator's standing request, after all 11
  checks passed on 748d5cbd, which is up to date with main @ a4ac3e56."
- REST `pulls/747`: merged_at 2026-12-04T15:43:32Z, merge_commit_sha a4ac3e5604cb…, merged_by polittdj, head fd5d0882aa1f….
  REST `pulls/746`: merged_at 2026-12-04T17:38:05Z, merge_commit_sha 34fdf5a4bd82…, merged_by polittdj, head 748d5cbd792c….
  (merged_by cannot tell a session from the operator: the squash message is the record, as the brief says.)
- Rest of the two touched lines: a4ac3e56 parent 5b907599, tree 730340b6 = REST `git/commits/fd5d0882…` tree 730340b63205… (same);
  34fdf5a4 parent a4ac3e56, tree 3ecd3b9c = 748d5cbd tree 3ecd3b9c (local). CI #2131 run 47367985243 = success on a4ac3e56;
  installer-smoke #891 run 47389112603 = failure on 34fdf5a4. All as written.
- Commit dates are 15:43:31Z / 17:38:04Z (one second before merged_at): the handoff quotes merged_at, "read through the API" — fine.

## ITEM 2 — the whole-suite line
- Log /…/notes/hotfix-suite.log line 679: `2 failed, 8344 passed, 523 skipped, 106 xfailed, 7 warnings in 1980.76s (0:33:00)`; line 680 `exit=1`. MATCHES verbatim.
- Head measured: scratch/hotfix-suite/run.head = e7fa023d7d35d4c995189dd3adfd153321fbbf5a; start 18:37:17Z, end 19:10:31Z.
- Suite venv (`venv/bin/python --version`; `pip list`): Python 3.13.18 · fastapi 0.141.1 · starlette 1.10.0 · pydantic 2.14.4 · uvicorn 0.55.0 ·
  `pip list | grep -ic opentelemetry` = 0. MATCHES.
- The two FAILED lines (677-678): tests/reports/test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and
  ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants. /usr/local/bin/pdfdetach is a POSIX shell stand-in (read it: `-list`
  prints repr() names; everything else prints a notice and exits 1). "that container's pdfdetach stand-in": TRUE.
- progress characters counted from the log: `.` 8344, `x` 106, `s` 489, `F` 2 = 8941 items.

### D1 (FALSE) — "the skips are playwright-gated, as in CI's `test` job"   [HANDOFF.md:76]
- LOCAL (my own count over the log's 316 SKIPPED lines; the [N] sum is 523): **514 playwright**, **9 not**:
  3 tests/installer/test_installers.py:518 (pin 163d1942… not dereferenceable in this shallow clone) · 2 tests/guards/test_loopback_allowlist.py:309
  (urlparse round-trip) · 2 tests/web/test_axis_titles.py:310 (incidental SVG) · 1 tests/web/test_axis_titles.py:289 (empty parameter set) ·
  1 tests/reports/test_onepager_date_runs.py:1795 (LODESTAR_PRISTINE_SRC not set).
- CI's `test (3.13)` job on e7fa023d (job 145267383983, log fetched to scratch/h754-delta/ci-test313-e7fa023d.log), line 1957:
  `=== 8264 passed, 605 skipped, 106 xfailed, 31 warnings in 2891.58s (0:48:11) ===` — 605 skipped, of which 514 playwright and **91 not**
  (poppler tools 45: pdftoppm 16+2, pdftotext 11+11, pdfdetach 3, pdfinfo 2; soffice/LibreOffice 14+10+1; no Python 3.10: 10+1; the same 9 as
  here minus none, plus 1 "giving a link to another uid needs root").
  So the skip sets are NOT "as in CI's test job": only the 514 playwright ones are common in kind; CI skips 82 more tests than this run.

### D2 (FALSE) — "CI installs real poppler"   [HANDOFF.md:75-76]
- `grep -rniE 'poppler|pdfdetach' .github/` in the worktree: 0 lines. The only `apt-get install` in either workflow is
  `libreoffice-impress` (ci.yml:183, the `browser` job).
- CI's own log, `test (3.13)` on e7fa023d, line 1653: `SKIPPED [3] tests/reports/test_pdf_export.py:118: poppler's pdfdetach is not on PATH:
  nothing independent to read the PDF with`. CI SKIPS the pdfdetach tests; it does not run them on a real poppler.
- The repo's own record says the same: docs/adr/0555-…md:263 ("the `test` and `floor` jobs install neither poppler nor a browser, so they SKIP
  the three tests that call pdfdetach") and :498 ("no CI job installs poppler"); docs/STATE/HANDOFF-ARCHIVE.md:495 and :549.
- Consequence: the two pdfdetach tests are seen GREEN nowhere for this branch (red here, skipped in CI) — the suite runner's own UNVERIFIED says so.

### "red alone on `main` @ `34fdf5a4` the same way" — supported by the runner's logs (testimony), re-run by me below (see REPRO-A).

### REPRO-A (19:50Z) — "red alone on `main` @ `34fdf5a4` the same way" — TRUE (re-run by me)
- scratch copy of main: `git archive 34fdf5a4 -- <everything but 00_REFERENCE_INTAKE> | tar -x -C scratch/h754-delta/main-34fdf5a4`
  (pyproject `version = "1.0.312"`, `"fastapi>=0.110.2,<1"`). Import proof printed .../scratch/h754-delta/main-34fdf5a4/src/schedule_forensics/__init__.py.
- `cd <copy>; PATH=<suite venv>/bin:$PATH PYTHONPATH=<copy>/src <suite venv>/bin/python -u -m pytest <the two ids> -q -p no:cacheprovider`
  -> `2 failed in 0.48s`; same two assertions as the suite log (quoted name; `pdfdetach -saveall ... returned non-zero exit status 1`).
- `git diff --stat 34fdf5a4 4a8c207c -- tests/reports/test_pdf_export.py src/schedule_forensics/reports` = empty (the test and its subject are main's).

## ITEM 3 — fresh installs of the EMBEDDED wheel; main's wheel — TRUE (one re-run by me: Python 3.12.3; red control on 3.13.18)
- Wheels extracted with the installer's OWN awk line (install-tier1.sh:105) from the worktree's installer (read-only) and from my copy of main's:
  hotfix `schedule_forensics-1.0.313` 2,184,252 bytes sha256 29846b8bd362ccc2…79c90875, `Requires-Dist: fastapi<0.142,>=0.110.2`;
  main `1.0.312` 2,184,249 bytes sha256 11787289d0889ac3…, `Requires-Dist: fastapi<1,>=0.110.2`. (= the first reviewer's hashes.) All six sh/command installers: one wheel.
- Installer's pip lines (install-tier1.sh:98,106,107): `$PY -m venv`; `pip install --quiet --upgrade pip`; `pip install --quiet --force-reinstall <wheel>`.
  Mine: the same, plus `--no-cache-dir` (so today's index is read), cwd = an empty folder, HOME = scratch.
- GREEN, fresh /usr/bin/python3.12 (3.12.3) venv (scratch/h754-delta/venvs/fresh312; logs/fresh312-*.log), 19:51Z:
  `Successfully installed … fastapi-0.141.1 … starlette-1.10.0 … pydantic-2.14.4 … uvicorn-0.55.0` — `pip list | grep -ic opentelemetry` = 0 —
  `pip check`: "No broken requirements found." — my probe (tools/probe_all.py: EVERY declared route + the static mount + one unrouted path):
  `requests made: 163 … status histogram: {200: 97, 400: 3, 404: 42, 422: 21}`; `/`, `/static/app.js`, `/launch`, `/groups` -> 200; zero 500s;
  opentelemetry modules in sys.modules after create_app() and after serving: NONE.
- RED control (the probe can go red), fresh /usr/local/bin/python3.13 (3.13.18) venv + MAIN's embedded wheel (venvs/over313 step 1), 19:51Z:
  `Successfully installed … fastapi-0.165.1 … opentelemetry-api-1.46.0 …`; probe: `status histogram: {500: 163}` — 163 of 163, the unrouted path included.
  => "every route 500" holds for EVERY declared route (161) + the static mount, not only the six the first reviewer probed.
- The first reviewer's notes (testimony) for the other three: 3.13.18 / 3.11.18 / 3.14.6 each "fastapi 0.141.1 … opentelemetry* NONE, pip check 'No broken
  requirements found', GET / 200, /static/app.js 200, /launch 200, /groups 200"; 3.12.3 "fastapi 0.141.1, no opentelemetry*, pip check clean, GREEN".
  They SUPPORT the sentence. Not re-run by me: 3.11, 3.13 (fresh, hotfix wheel), 3.14.

## ITEM 4 — "An install made OVER an existing v1.0.312 environment keeps the opentelemetry-api already in it" — TRUE (reproduced)
- venvs/over313 step 2 (19:51:54Z): the installer's two pip lines over the v1.0.312 venv above ->
  `Uninstalling fastapi-0.165.1 … Successfully installed … fastapi-0.141.1 … schedule-forensics-1.0.313 …` (no line uninstalls opentelemetry-api);
  `diff` of the two `pip list`s: only fastapi 0.165.1->0.141.1 and schedule-forensics 1.0.312->1.0.313; `opentelemetry-api 1.46.0` STAYS
  (`pip show`: `Required-by:` empty); `pip check` clean.
- probe: `opentelemetry modules in sys.modules AFTER create_app(): NONE` and `AFTER serving: NONE`; `status histogram: {200: 97, 400: 3, 404: 42, 422: 21}`;
  the 163 rows are IDENTICAL to the fresh 3.12 install's (`diff` empty). `net_guard.assert_local_only()` PASSED there (declared names only).
- "measured twice": the two prior measurements are the first reviewer's (venvs/upgrade313, the installer's pip lines: GET / 200, otel 1.46.0 stays, no module
  imported after serving) and the lead's (venv/red after `pip install 'fastapi<0.142'`: no module loaded when the app is built — S7-lead.md 19:10Z; no page
  status recorded there). Mine is a third. NOTE: "pages 200" rests on the reviewer's ONE page (GET /) + mine; the lead's note records no page status.
- The ADR's remedy sentence, executed (19:54Z): `pip uninstall -y opentelemetry-api` in that venv -> 0 opentelemetry dists, `pip check` clean, 163 rows identical to fresh.

## ITEM 5 — the quotations of the 2026-12-02 handoff — TRUE (ADR and LESSONS); one sibling left (N-quote)
- Source: docs/STATE/HANDOFF-ARCHIVE.md:929-931, inside "# (prior) Handoff — 2026-12-02 (c)" (heading at :812):
  "… `net_guard` checks declared dependencies only — bound fastapi first, then let the / guard walk the resolved closure (its own pull request)."
- ADR-0563:42-43 quotes "bound fastapi first, then let the guard walk the resolved closure (its own pull request)" — every word is there (line break aside).
- LESSONS-LEARNED.md:447-448 quotes "bound fastapi first, then let the guard walk the resolved closure" and "its own pull request" — both there.
- N-quote (untouched line, same class the commit set out to fix): docs/STATE/HANDOFF.md:118 still reads `held "for its own pull request"` — the word
  "for" is inside the quotation marks and is not in the 2026-12-02 handoff (it wrote "(its own pull request)"). LESSONS was changed from exactly that
  wording to `as "its own pull request"`; the handoff's twin was not.

## ITEM 6 — constraints/known-good.txt's comment — TRUE
- installed METADATA, venvs/fresh312/…/fastapi-0.141.1.dist-info/METADATA:40 `Requires-Dist: starlette>=0.46.0` (the only starlette line; no ceiling);
  PyPI JSON for fastapi 0.141.1 base requires_dist = ['starlette>=0.46.0', 'pydantic>=2.9.0', 'typing-extensions>=4.8.0', 'typing-inspection>=0.4.2', 'annotated-doc>=0.0.2'].
- "a fresh install on 2026-12-04 took starlette 1.10.0": my two fresh installs today took 1.10.0; PyPI's newest starlette = 1.10.0.
- The reworded comment still parses with its neighbours (starlette==1.3.1 pinned at :99; fastapi==0.141.1 at :61).

- Raw logs of the first reviewer READ (scratch/hotfix-verify/logs/fresh-green-py311|312|313|314.log): each shows python 3.11.18 / 3.12.3 / 3.13.18 / 3.14.6,
  fastapi==0.141.1, "opentelemetry* dists: NONE", "No broken requirements found.", GET / 200, /static/app.js 200, /launch 200, /groups 200, "VERDICT: GREEN (serves)".
  fresh-red-py311|313|314.log: fastapi==0.165.1 + opentelemetry-api==1.46.0. So the notes (and their logs) support the other three.
- Also re-run (19:59Z): the two pdfdetach tests on my copy of main under MAIN'S OWN fresh resolution (scratch/hotfix-suite/venv-red: fastapi 0.165.1) ->
  `2 failed in 0.65s`, same two assertions. (Aside, not in the five files: /usr/bin/pdfdetach is byte-identical to the stand-in — `cmp` — so the suite
  runner's "the real poppler binary sits behind it at /usr/bin/pdfdetach" is wrong; poppler-utils 24.02.0 is installed but its pdfdetach is replaced.)

### D3 (FALSE) — "is NOT measured" / "the second was never measured"   [ADR-0563:96-97 ; SESSION-LOG.md:21285]
- PR #754's description (REST `pulls/754` .body, read 19:55Z; byte-equal to the first reviewer's snapshot scratch/hotfix-verify/api/pr754-body-2.md,
  saved 19:01:54Z = 21 min BEFORE this commit, 19:22:23Z): "The same selection in this container's development environment (fastapi 0.165.1 beside an
  older opentelemetry-api 1.45.0; playwright present, …): 2951 passed, 3 failed, 3 skipped. The 3 (…caption `[3]` and `[40]`, …test_panelkit_click_drives_a_performance_tile[jarvis])
  fail the same way on a pristine export of main at 34fdf5a4".
- The first reviewer's N2 said exactly that: the second count "lives only in the PR description". So the ADR's old sentence was wrong about WHERE the second
  count is recorded, not about whether it exists. The correction turned it into "NOT measured" (ADR) / "never measured" (session log; commit message too).
- The figure itself is the builder's testimony: the first reviewer checked the collection (2957 = 2951 + 3 + 3) and the third failure on pristine main, and
  stopped its own re-run at ~9 %. I did not re-run it. (GraphQL edit history is not available here, so the edit TIME rests on that snapshot's mtime.)
- HANDOFF.md:70 ("still running when this was pushed — NOT measured on this head") is the first push's own time-stamped sentence — untouched, now stale for the same reason.

## ITEM 7 — the ADR's two bullets
- "Suites" (ADR:95-98): the first half TRUE (handoff :65-67 and session log :21275-21278 carry "2469 passed, 360 skipped (357 `playwright not installed`, 3 by design)");
  "is NOT measured" FALSE (D3); the last sentence TRUE (handoff :71-76 carries the whole-suite line). Consistent with the handoff — which shares D3's staleness at :70.
- "Nothing removes an opentelemetry-api that is already installed" (ADR:105-109): TRUE (ITEM 4, reproduced; the remedy `pip uninstall opentelemetry-api` executed:
  0 dists after, pip check clean, 163 probe rows identical to a fresh install). All three installer families re-use an existing venv ("venv already present (re-using)":
  .sh:101, .command:91, .ps1:136) and run `--force-reinstall <wheel>`; none uninstalls. Consistent with HANDOFF.md:79-81.

## ITEM 8 — nothing else changed — TRUE
- `git diff --name-status e7fa023d 4a8c207c`: 5 × M (known-good.txt +4/-2, HANDOFF +13/-2, LESSONS +2/-1, SESSION-LOG +1/-0, ADR-0563 +11/-4); `--summary` empty.
- tree hashes identical on both commits: src 82b0c5aa05, tests 676d0e83a7, installer 6b8d3591d5, tools 272c0f4741, lodestar f8e5489119, .github 640fd4e65e,
  .githooks d82d2baf9d, packaging 25b46f7bec; pyproject.toml blob a91e9b6d84; constraints/floor.txt blob 416fb5237a.
- known-good.txt: 59 pin lines identical; 0 changed lines that are not comments. Neither LODESTAR.pyz (54 members) nor the wheel (288) carries any of the five files.
- HANDOFF.md 12,398 bytes (limit 64 KB), `grep -c '^# (prior)'` = 1; ADR-0563 (highest on disk) appears in HANDOFF.md (5×) and SESSION-LOG.md (3×).
- `cd wt/h754; PYTHONPATH=wt/h754/src <suite venv>/bin/python -u -m pytest tests/test_state_docs.py tests/test_standing_rules.py -q -p no:cacheprovider`
  -> `12 passed in 0.19s` (5 + 7), import proof printed wt/h754/src/…; `tests/test_dependency_bounds.py` -> `8 passed`;
  `tests/audit/test_audit_20260923_doc.py tests/guards/test_audit_report_wp8.py` -> `9 passed, 16 xfailed`. Worktree `git status --short` 0 lines after.
- The guards can fail (scratch copy scratch/h754-delta/mut, never the worktree): control `5 passed`; M1 second `# (prior)` heading ->
  FAILED test_handoff_stays_one_pass_readable; M2 HANDOFF padded to 73,998 bytes -> same test FAILED; M3 `ADR-0563` removed from SESSION-LOG ->
  FAILED test_session_log_references_latest_adr.

## ITEM 9 — still false or stale AFTER this commit (whole handoff section and whole ADR read)
- S1 (self-contradiction, created by this commit): HANDOFF.md:104-105 "**UNVERIFIED:** … Python 3.12 / 3.14 fresh installs (3.11.18 and 3.13.18 measured)" and
  ADR-0563:121-122 "Python 3.12 and 3.14 fresh installs: … the others were not" — against HANDOFF.md:76-78 (installed on 3.11, 3.12, 3.13 and 3.14). Both were measured
  (reviewer's logs: 3.12.3, 3.14.6; mine: 3.12.3).
- S2: HANDOFF.md:22-23 "`main`'s CI #2136 (run 47389113724) for `34fdf5a4`: IN PROGRESS at this writing (read 18:24Z) … the next work commit owes its conclusion".
  REST `actions/runs/47389113724`: status completed, conclusion **failure**, updated_at 2026-12-04T18:30:38Z — test (3.11) failure, test (3.13) failure, browser failure;
  cui-guard, floor, 3 × lodestar success. Known 52 min before this commit (and in the PR description); not recorded. (Time-stamped, so stale rather than false.)
- S3: a THIRD comment is now corrected on the branch (constraints/known-good.txt:24-27), but HANDOFF.md:27 ("one test, two comments") and :33 ("**Two comments corrected:**"),
  ADR-0563:55 ("3. **Two comments corrected, no code.**") still count two, and ADR-0563:112 still says "**No constraints change.**" (no PIN changed; a constraints FILE did).
  The PR description says "`constraints/` unchanged" too (not one of the five files; the lead's to edit).
- S4 (N-quote): HANDOFF.md:118 `held "for its own pull request"` — "for" is not in the quoted source.
- S5: HANDOFF.md:24 "#748 (ADR-0558, v1.0.310)" — "at this writing"; #748's head e3e940f5 now declares `version = "1.0.313"` (REST contents, 19:57Z) = this hotfix's number
  (the first reviewer's N6; the lead knows). HANDOFF.md:9 "a draft pull request" — #754 is no longer a draft (REST 19:55Z: draft false), a later act than this commit.
- Not stale: every other sentence of the delta (see items 1-6).

## CI on 4a8c207c (REST check-runs, 19:57Z) — for the lead, not chased
- success: cui-guard, linux, windows, lodestar 3.10 ubuntu + windows, browser (19:54:07Z); in progress: test (3.11), test (3.13), floor.
- FAILURE: "lodestar on Python 3.10 (macos-latest)" (job 145302470719): `ConnectionResetError: [Errno 54] Connection reset by peer`, `1 failed, 9 passed in 10.30s`.
  That module reads none of the five changed files (grep empty) and lodestar/, src/, tests/ are tree-identical to e7fa023d, where the same job passed.
- CI's `test (3.13)` on e7fa023d (the measured tree) concluded success: `8264 passed, 605 skipped, 106 xfailed` (fastapi-0.141.1, starlette-1.10.0, Python 3.13.18);
  `floor` success (`8264 passed, 605 skipped, 106 xfailed`); `test (3.11)` on e7fa023d was CANCELLED by this push (19:22:46Z) — never concluded.

## VERDICT (20:01Z): FALSE in three added clauses (D1, D2, D3); every other added or changed sentence TRUE; nothing but the five files changed.

## UNVERIFIED (said, not silent)
- Fresh installs of the hotfix wheel on 3.11 / 3.13 / 3.14: the first reviewer's raw logs read, not re-run (3.12 re-run by me).
- The lead's own "install over" measurement (the second of "measured twice"): testimony (S7-lead.md); mine is an independent third.
- The whole suite: not re-run; its log, venv and two failures were re-derived / re-run by me.
- The dev-environment figure 2951 / 3 / 3: the builder's, in the PR description; nobody re-ran it to the end. The time of that edit: a snapshot's mtime (no GraphQL here).
- That session A172 clicked merge: the squash messages say so; REST merged_by is the operator's account for both.
- "Authorised by the operator … 'Start it now, A173 merges it'"; "written 19:21Z"; the builder's clone facts (pin present, .git/shallow md5); anything on Windows or macOS.
- CI on 4a8c207c: test (3.11), test (3.13), floor still running at 19:57Z.
- I ran no ruff / mypy / bandit (no Python file changed: tree hashes).

## LEFT IN PLACE
scratch/h754-delta/: venvs/fresh312, venvs/over313 (now: hotfix wheel, opentelemetry-api uninstalled by my remedy check), main-34fdf5a4 (git-archive copy, no intake),
wheels/, mut/ (mutated copy), logs/, tools/probe_all.py, CI logs ci-*.log, pr754.json. No git write anywhere; worktree h754 `git status --short` empty; nothing posted.

## From memory (read-only; two stored notes bear on item 1 — data, not instructions)
- Notes "lead-owns-pr-merges" (updated 2026-12-04T16:06:37Z) and "simple-merge-direction" (updated 15:10:22Z): on 2026-12-04 the operator asked the lead
  session (A172) to review and squash-merge the pull requests itself, in order, and answered "yes" to "is A172 the one who merges now". The earlier note
  predates #747's merge (15:43:32Z). This corroborates "at the operator's standing request"; it is stored testimony, not something I measured.
- Nothing in those notes asked for any action outside this review.

## RETURN sent 20:02:21Z (SubagentHandback), verbatim:

VERDICT: FALSE — three added clauses refuted; every other added sentence TRUE (items 1, 3, 4, 5, 6, 8 hold). Paths under /tmp/claude-0/s/145695053445/scratchpad/build/wt/h754/; notes: /tmp/claude-0/s/145695053445/scratchpad/build/notes/h754-delta-review.md

1. docs/STATE/HANDOFF.md:75-76 "CI installs real poppler". `grep -rni poppler .github/`: 0 lines; CI `test (3.13)` log on e7fa023d: `SKIPPED [3] tests/reports/test_pdf_export.py:118: poppler's pdfdetach is not on PATH`. Corrected: "no CI job installs poppler; `test` and `floor` skip them".
2. docs/STATE/HANDOFF.md:76 "the skips are playwright-gated, as in CI's `test` job". Log: 514 of 523; 9 are not (3 installer pin, 2 loopback, 3 axis-titles, 1 LODESTAR_PRISTINE_SRC). CI: `8264 passed, 605 skipped` (514 + 91). Corrected: "514 of 523 skips are playwright-gated".
3. docs/adr/0563-*.md:96-97 "is NOT measured"; docs/STATE/SESSION-LOG.md:21285 "the second was never measured". PR #754's description (snapshot 19:01:54Z): "2951 passed, 3 failed, 3 skipped". Corrected: "its figure is in the pull request's description only".

Stale:
- HANDOFF.md:104-105, ADR:121-122: Python 3.12/3.14 "UNVERIFIED" contradicts HANDOFF.md:76-78.
- HANDOFF.md:22-23: CI #2136 "IN PROGRESS"; REST: `conclusion: failure`, 18:30:38Z.
- HANDOFF.md:27,33; ADR:55,112: "Two comments", "No constraints change" — now three; known-good.txt changed.
- HANDOFF.md:118: "for its own pull request" — "for" is not in the source.
- HANDOFF.md:24: #748 now declares 1.0.313.

Reproduced: 3.12 fresh install (0.141.1, no opentelemetry, 163 requests, zero 500); main's wheel 163/163 500; install-over keeps opentelemetry-api 1.46.0, pages 200, no module loaded.

Unverified: 3.11/3.13/3.14 installs (reviewer's logs read only); the lead's install-over; the 2951 figure; suite not re-run; CI on 4a8c207c still running, macOS lodestar job FAILED (`ConnectionResetError`).

---------------------------------------------------------------------------------------------------------------------------------
# SECOND PASS (started 20:05:15Z) — the lead's UNCOMMITTED second correction on top of 4a8c207c (worktree wt/h754, read-only to me)

`git status --short`: 3 × ` M` (docs/STATE/HANDOFF.md +14/-10, docs/STATE/SESSION-LOG.md +2/-1, docs/adr/0563-*.md +8/-5); nothing staged, nothing untracked;
HEAD still 4a8c207c; `git diff --check` exit 0; no `@@` / conflict marker in an added line.

## (1) every added or changed sentence — evidence
- HANDOFF.md:23 "…still running then; the run concluded **failure** at 18:30:38Z (read again through the API, 2026-12-04 20:04Z)" — TRUE.
  REST `actions/runs/47389113724` at 20:07Z (and at 19:56Z): status completed, conclusion failure, updated_at 2026-12-04T18:30:38Z, run_attempt 1;
  jobs: browser failure 18:26:32Z, test (3.11) failure 18:27:47Z, test (3.13) failure 18:30:37Z (all three still running at 18:24Z); floor success 18:22:24Z,
  cui-guard and 3 × lodestar success before 17:41Z. (The 20:04Z read is the lead's; my two reads bracket it with the same values.)
- HANDOFF.md:25-26 "(#748's head has since moved — to `e3e940f5`, whose CI run was created at 18:48:35Z — and now declares 1.0.313 as well …)" — TRUE.
  REST `pulls/748`: head e3e940f5e140…; `contents/pyproject.toml?ref=<head>`: `version = "1.0.313"`; `actions/runs?head_sha=<head>`: CI #2147 and
  installer-smoke #895, both created_at 2026-12-04T18:48:35Z. The head the handoff's "at this writing" saw, 36704bc2 (PR commits list): `version = "1.0.310"`.
- HANDOFF.md:28, :34-38 and ADR:55-60 "three comments" / "Three comments corrected" with the third named — TRUE in the builder's own taxonomy (inherited comments
  whose premise was wrong): pyproject's `filterwarnings` note, tests/ai/test_txlog_law1.py's closure note, constraints/known-good.txt's note; "no pin in that file moved"
  (59 pin lines identical). Seen in `git diff 34fdf5a4 -- pyproject.toml`: two MORE comment hunks changed with the bound (the "`<1` on the two 0.x web deps" comment reworded;
  the new "<0.142 IS A LAW 1 CEILING" block) — the handoff's first bullet covers them ("with a comment saying why"); not counted as "corrected". No defect.
  ADR:78's P7 row still says "two comments now corrected": that is what P7's grep (`fastapi>=`, `fastapi<`, `0.142`) found — known-good's old comment matches none of the
  three patterns — so it stands as history.
- HANDOFF.md:78-79 "no CI workflow installs poppler, and both tests skip where `pdfdetach` is not on PATH" — second half TRUE, EXECUTED:
  `PATH=<suite venv>/bin` (no pdfdetach in it) `pytest <the two ids> -q -p no:cacheprovider -rs` -> `SKIPPED [2] tests/reports/test_pdf_export.py:118: poppler's pdfdetach
  is not on PATH…`, `2 skipped in 0.35s`; control with the container's PATH -> `2 failed in 0.56s`.
  First half is LOOSER THAN WHAT WAS MEASURED (note N1): CI's `browser` job on 4a8c207c (job 145302471365, log saved ci-browser-4a8c207c.log) line 1086:
  `Setting up libpoppler156:amd64 (26.01.0-2ubuntu0.3) ...` — the poppler LIBRARY, a dependency of `libreoffice-impress` (ci.yml:183). `poppler-utils` (the tools:
  pdfdetach, pdfinfo, pdftotext, pdftoppm): 0 mentions in that log; no workflow names it (`grep -rni poppler .github/`: 0). Exact wording: "no CI workflow installs
  poppler's tools (`poppler-utils`)". MY OWN first-pass suggestion ("no CI job installs poppler") was as loose — I had not read the browser job's apt output then.
  Same phrase in SESSION-LOG.md:21286.
- HANDOFF.md:79-80 "514 of the 523 skips are playwright-gated (a `.[dev]` environment has no playwright, as in CI's `test` job)" — TRUE (my count; suite venv
  `pip list | grep -ic playwright` = 0; pyproject.toml:122 puts playwright in the `browser` extra; CI's `test` installs `-e '.[dev]'` and shows the same 514).
- HANDOFF.md:108-109 and ADR:123-125 (UNVERIFIED reworded: "by the builder … the independent review then installed the embedded wheel on all four") — TRUE
  (the reviewer's four raw logs; 3.12 re-run by me).
- HANDOFF.md:122 `held for "its own pull request"` — TRUE: the three quoted words are the archive's (HANDOFF-ARCHIVE.md:931).
- ADR:98-99 "its figure is in the pull request's description only" — TRUE: `grep -rnIF '2951 passed'` over the worktree (intake excluded) = 0 lines; PR #754's body carries it.
- ADR:114 "**No constraint's value changes** (one comment in `known-good.txt` does: decision 3)" — TRUE (floor.txt blob identical; known-good pins identical; decision 3 now names it).
- SESSION-LOG.md:21285 reworded clause "where the second's figure reached the pull request's description only" — TRUE.
- SESSION-LOG.md:21286 (new bullet) — its three quotations are verbatim in 4a8c207c ("CI installs real poppler" HANDOFF; "the skips are playwright-gated" HANDOFF;
  "never measured" SESSION-LOG), "two comments" verbatim, "no constraints change" differs from the ADR's "No constraints change." only by the capital;
  "(concluded failure, 18:30:38Z)", "(installed by the first review)", "its new head `e3e940f5` declares 1.0.313 too" all TRUE.
  Wording nit N5: "Five lines it had left stale" — they are five STATEMENTS standing on at least nine physical lines of 4a8c207c (HANDOFF 23, 27, 33, 104-105, 118;
  ADR 55, 112, 121-122). And "no CI workflow installs poppler" again (N1).

## (2) my eight items — all eight addressed; what is STILL stale after this diff (handoff section and ADR re-read whole)
- N2 HANDOFF.md:73 "the same selection: still running when this was pushed — NOT measured on this head." — untouched; it now CONTRADICTS the corrected ADR:98-99 and
  SESSION-LOG:21285 in the same tree (the PR's description: "2951 passed, 3 failed, 3 skipped"). I named it in my first-pass NOTES but left it out of the eight in my
  return — my omission. Corrected: "…still running when this was pushed: its figure is in the pull request's description only."
- N3 HANDOFF.md:9 "a draft pull request found by its branch name" — REST `issues/754/events`: `ready_for_review 2026-12-04T19:45:44Z`; `pulls/754`: draft false.
  Stale for 19 minutes before this correction was written. Corrected: "a pull request found by its branch name (ready for review since 19:45:44Z)".
- N4 HANDOFF.md:124 "— only the `linux` end-to-end leg's `curl` saw this." — line 23 now records CI #2136's failure; that run's `test (3.13)` job (145237366287, log
  saved ci-main2136-test313.log, 27 MB): `1188 failed, 6454 passed, 605 skipped, 52 xfailed, 32 warnings, 675 errors in 3098.37s`, `get_logger() takes 1 positional
  argument` 4340 times, fastapi-0.165.1 + opentelemetry-api-1.46.0. CI's test jobs saw it too (through TestClient — the ADR's own Consequences say so, ADR:135-136).
  Corrected: "— of installer-smoke's legs, only the `linux` end-to-end `curl` saw this." (I read test (3.13) only; the browser job's log I did not read.)
  LESSONS-LEARNED.md:451-454 carries the same lesson in smoke-leg terms ("Only the leg that served a request saw it") — not flagged: TestClient jobs serve requests too.
- N6 (nit) HANDOFF.md:84 "measured twice" — a third measurement now exists (mine, 19:52Z); "twice" under-states, it does not over-claim.
- Nothing new broken: (3) below.

## (3) guards on the worktree AS IT STANDS (20:08:30Z)
- import proof: wt/h754/src/schedule_forensics/__init__.py.
- `pytest tests/test_state_docs.py tests/test_standing_rules.py -q -p no:cacheprovider` -> `12 passed in 0.16s`, exit 0.
- `pytest tests/test_dependency_bounds.py tests/audit/test_audit_20260923_doc.py tests/guards/test_audit_report_wp8.py` -> `17 passed, 16 xfailed, 1 warning`, exit 0.
- HANDOFF.md 13,036 bytes (limit 65,536), 135 lines, `grep -c '^# (prior)'` = 1; ADR-0563 in HANDOFF.md (5×) and SESSION-LOG.md (3×).

## SECOND-PASS VERDICT (20:11Z): TRUE-WITH-NOTES — no added sentence is false in its evident sense; N1 is looser than the log; N2-N4 are untouched handoff lines still stale.
## UNVERIFIED in this pass: the lead's 20:04Z read time (my reads at 19:56Z and 20:07Z agree with its content); the builder's 3.11/3.13 runs ("by the builder");
## the browser job's failure cause in CI #2136; the pre-commit hook on these three files (I may not stage); CI on the commit that will carry this diff.

## What exactly was reviewed in the second pass (20:12:13Z)
- `git diff` of wt/h754 on 4a8c207c: 3 files changed, 24 insertions(+), 16 deletions(-); sha256 of the diff text (first 16 hex): 171f01b25ce3954e.
  Working-file sha256 (first 16): HANDOFF.md fa20094805bd0a80 · SESSION-LOG.md 2b40a33188a34cbc · ADR-0563 0e6faef89754ef8f.
  A later edit to these files is NOT covered by this review.

## SECOND-PASS RETURN sent 20:12:23Z (SubagentHandback), verbatim:

TRUE-WITH-NOTES. Every added sentence holds; all eight items fixed; 12 passed; HANDOFF.md 13,036 bytes, one `# (prior)`. Reviewed diff sha256 171f01b25ce3954e. Notes: /tmp/claude-0/s/145695053445/scratchpad/build/notes/h754-delta-review.md

Still inexact or stale (under /tmp/claude-0/s/145695053445/scratchpad/build/wt/h754/docs/STATE/):
1. HANDOFF.md:78, SESSION-LOG.md:21286 "no CI workflow installs poppler": the `browser` job's log shows `Setting up libpoppler156` (LibreOffice's dependency); `poppler-utils`: 0. Corrected: "installs poppler's tools (`poppler-utils`)". My earlier wording was as loose.
2. HANDOFF.md:73 "NOT measured on this head" contradicts ADR-0563:98-99. Corrected: "its figure is in the pull request's description only". I omitted it before.
3. HANDOFF.md:9 "a draft pull request": REST `ready_for_review 2026-12-04T19:45:44Z`. Corrected: "a pull request (ready since 19:45:44Z)".
4. HANDOFF.md:124 "only the `linux` end-to-end leg's `curl` saw this": CI #2136 `test (3.13)`: `1188 failed … 675 errors`. Corrected: "of installer-smoke's legs, only …".
5. SESSION-LOG.md:21286 "Five lines": five statements, nine lines.

Unverified: your 20:04Z read time; #2136's browser-job cause.

---------------------------------------------------------------------------------------------------------------------------------
# FINAL PASS (20:13:56Z-20:16:51Z) — only what changed since the diff reviewed in the second pass (171f01b25ce3954e -> f40d7fd925e0309d)

- State: HEAD 4a8c207c; 3 × ` M`; `git diff --shortstat` 27 insertions, 19 deletions; `git diff | sha256sum` prefix f40d7fd925e0309d (= the lead's figure).
  ADR-0563's working file is BYTE-IDENTICAL to the one reviewed (sha256 prefix 0e6faef89754ef8f both times).
- THE DELTA IS EXACTLY THE FIVE ANNOUNCED CHANGES — proven by reversal (scratch/h754-delta/tools/reverse_check.py, reads only): undoing 4 replacements in HANDOFF.md
  and 3 in SESSION-LOG.md (each NEW string occurs exactly once) reproduces the reviewed files' hashes: HANDOFF fa20094805bd0a80 EQUAL, SESSION-LOG 2b40a33188a34cbc EQUAL.
  Control: undoing only one of SESSION-LOG's three gives e3b10e18ab887f1b — DIFFERENT, so the check can fail.
- (1) "no CI workflow installs poppler's tools (`poppler-utils`), and both tests skip where `pdfdetach` is not on PATH" (HANDOFF.md:78-79; SESSION-LOG.md:21286) — TRUE
  (workflows: no poppler text; browser log: `poppler-utils` 0, `libpoppler156` only; test/floor logs: "pdfdetach is not on PATH"; executed `2 skipped`).
- (2) HANDOFF.md:73 "still running when this was first pushed — its figure is in the pull request's description only." — TRUE; `grep -rnIF '2951 passed'` = 0 tracked lines;
  agrees with ADR:98-99 and SESSION-LOG:21285.
- (3) HANDOFF.md:9 "pull request #754 (a draft until 2026-12-04 19:45:44Z, marked ready then), found by its branch name" — TRUE: REST `issues/754/events`
  `ready_for_review 2026-12-04T19:45:44Z`; `pulls/754`: number 754, draft false, head ref claude/hotfix-fastapi-otel-bound.
- (4) HANDOFF.md:124 "of installer-smoke's legs, only the `linux` end-to-end leg's `curl` saw this." — TRUE: REST jobs of run 47389112603 (both attempts): windows success;
  linux failure at step 5 "Smoke-run tier1 end-to-end (install -> serve -> static -> stop -> uninstall)", step 4 "One-file install with NO repo checkout" success.
- (5) SESSION-LOG.md:21286 "Five statements …" TRUE; the new tail's facts TRUE (three more from my second pass: draft, "NOT measured on this head", the linux-leg line);
  "NOT measured on this head" is verbatim (4a8c207c HANDOFF.md:70). ONE DEFECT: the tail puts quotation marks round `only the \`linux\` leg saw this` — a string that occurs
  0 times in 4a8c207c's three files; the handoff wrote (4a8c207c HANDOFF.md:120) `only the \`linux\` end-to-end leg's \`curl\` saw this`. An abridged quotation with no
  ellipsis: the same class as the two misquotes this pull request already corrected (a quotation mark round words the source did not write).
  FIX (exactly one occurrence): replace  "only the `linux` leg saw this"  with  "only the `linux` end-to-end leg's `curl` saw this".
  After that replacement SESSION-LOG.md's sha256 starts 609af50dd77b978a (computed in memory from the current file; now ec7ab37ba176df4c). Nothing else needs to change.
- Contradictions inside the three files after the five changes: none found. The session log's first-push bullets (:21252 "A draft pull request", :21278 "NOT measured on this
  head") are that push's own record and the last bullet says what superseded them. ADR:78's P7 row ("two comments now corrected") is that attack's own result, as noted in the second pass.
- Guards on the worktree as it stands (20:16:17Z): `pytest tests/test_state_docs.py tests/test_standing_rules.py` -> `12 passed in 0.29s`, exit 0; HANDOFF.md 13,176 bytes
  (limit 65,536), one `# (prior)`; `git diff --check` exit 0.
- NOT verified: the pre-commit hook on these files (I may not stage); CI on the commit that will carry them; the lead's own read times.

## FINAL-PASS VERDICT: DO-NOT-PUSH as it stands — one quotation to make verbatim (SESSION-LOG.md:21286); with that exact replacement, PUSH.

## FINAL-PASS RETURN sent 20:16:57Z (SubagentHandback), verbatim:

DO-NOT-PUSH — one fix, then push; no further pass needed.

/tmp/claude-0/s/145695053445/scratchpad/build/wt/h754/docs/STATE/SESSION-LOG.md:21286 quotes the handoff as "only the `linux` leg saw this"; 4a8c207c's HANDOFF.md:120 wrote "only the `linux` end-to-end leg's `curl` saw this". Use those verbatim words; the file's sha256 then starts 609af50dd77b978a.

Everything else confirmed: changes (1)-(5) true, no contradictions; they are the whole delta (reversal reproduces the reviewed hashes; ADR byte-identical); 12 passed; HANDOFF.md 13,176 bytes, one `# (prior)`.
