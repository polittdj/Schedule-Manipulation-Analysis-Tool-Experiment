# Handoff — 2026-12-04 (c) (HOTFIX: a fresh install answered HTTP 500 on every request — `opentelemetry-api` 1.46.0 made `get_logger` keyword-only and fastapi 0.165.1's request telemetry calls it positionally; every fastapi from 0.142.0 on hard-requires that package, which `net_guard` forbids and could not see, so fastapi is bounded `<0.142` · ADR-0563 · v1.0.313)

> **An urgent hotfix, authorised by the operator** through the merge coordinator's session (A172, 2026-12-04 ~18:00Z:
> "Start it now, A173 merges it"). Branch `claude/hotfix-fastapi-otel-bound` from `main` @ `34fdf5a4` (#746's squash,
> v1.0.312), built in its own worktree. The campaign's open disclosures are carried UNCHANGED in the archived
> 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`; the previous section (now the archive's top, verbatim)
> carries ADR-0556's open items.

STATUS (current) — branch `claude/hotfix-fastapi-otel-bound`, pull request #754 (a draft until 2026-12-04 19:45:44Z, marked ready then), found by its branch name; the
merge coordinator (session A173) squash-merges it after CI is green, at the operator's standing request. Highest ADR
on disk **ADR-0563** (this branch's). Version **1.0.313** (`main` is 1.0.312; after this merges #748 takes 1.0.314,
#751 1.0.315 and #753 1.0.316). LODESTAR **2.4.0**, untouched (no file under `src/` changed; `build_lodestar.py
--check`: current, 1,275,244 bytes). Whether any of this is on `main` is read off `main`'s TREE, never off this
sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API, 2026-12-04 ~18:10Z).** #747 (documents only: the record of #744) was
squash-merged by the merge coordinator (session A172, at the operator's standing request) at 15:43:32Z as `a4ac3e56` (parent `5b907599`); its tree `730340b6` is identical to its
head `fd5d0882`'s; `main`'s CI #2131 (run 47367985243) for it: **success**. #746 (ADR-0556, v1.0.312) was squash-merged
by the merge coordinator (session A172, the same standing request) at 17:38:05Z as `34fdf5a4` (parent `a4ac3e56`); its tree `3ecd3b9c` is identical to its head
`748d5cbd`'s. `main`'s installer-smoke #891 (run 47389112603) for `34fdf5a4`: **FAILURE** — the `linux` job's
end-to-end leg got HTTP 500 thirty times, then `static asset: HTTP 500`, exit 22; the `windows` job was green (it
installs and imports, never serves). That red is this hotfix's reason. `main`'s CI #2136 (run 47389113724) for
`34fdf5a4`: IN PROGRESS at this writing (read 18:24Z): `cui-guard`, `floor` (at the declared floors: fastapi 0.110.2, no `opentelemetry*`) and the three `lodestar` Python 3.10 jobs green; `test (3.11)`, `test (3.13)` and `browser` still running then; the run concluded **failure** at 18:30:38Z (read again through the API, 2026-12-04 20:04Z). Open at this writing: #738 (WIP, LODESTAR 2.5.0), #748 (ADR-0558, v1.0.310), #750 (ADR-0556
on Windows, now based on `main`), #751 (ADR-0562, v1.0.314), #752 (ADR-0560), #753 (ADR-0561, v1.0.315) — each
inherits this red until it merges `main` after this lands. (#748's head has since moved — to `e3e940f5`, whose CI run was created at 18:48:35Z — and now
declares 1.0.313 as well: it takes 1.0.314 once this lands.)

## What landed (ADR-0563; `pyproject.toml`, one test, three comments, the wheel and the nine installers)

- **`"fastapi>=0.110.2,<0.142"`** — the Law-1 floor kept, the ceiling moved from `<1`, with a comment saying why and
  that raising it is a Law-1 decision. `opentelemetry` is declared NOWHERE (no dependency, pin or exclusion).
- **`tests/test_dependency_bounds.py::test_fastapi_stays_below_the_first_release_that_requires_opentelemetry`** —
  fails if any declared fastapi range admits 0.142.0.
- **Three comments corrected:** `pyproject.toml`'s `filterwarnings` note (bounding fastapi does NOT bound starlette:
  0.141.1 declares `starlette>=0.46.0` with no ceiling, and the fresh install took 1.10.0, the newest);
  `tests/ai/test_txlog_law1.py`'s note of the closure ADR-0547 measured (the ceiling took `opentelemetry-api` out);
  and `constraints/known-good.txt`'s note, which still said that bounding fastapi bounds starlette (corrected after
  the independent review, in the commit that followed the first push; no pin in that file moved).
- **v1.0.313; the wheel and the nine installers rebuilt** (wheel 2,184,252 bytes, `Requires-Dist:
  fastapi<0.142,>=0.110.2`; MPXJ pin `163d1942…`, whose commit is already in the clone — its parent `66d98c33` is the
  shallow boundary, so no fetch was made; `.git/shallow` md5 unchanged).

## Measured (fresh installs, nothing pinned, CPython 3.11.18 unless said)

| | RED — `main` @ `34fdf5a4` | GREEN — the bound |
| --- | --- | --- |
| fastapi / opentelemetry-api | 0.165.1 / **1.46.0** | **0.141.1** / none (`pip list`: 0) |
| starlette / pydantic / uvicorn | 1.10.0 / 2.14.4 / 0.55.0 | 1.10.0 / 2.14.4 / 0.55.0 |
| installed server `GET /`, `/static/app.js`, `/launch` | **500, 500, 500** | 200, 200, 200 |
| `TestClient(create_app())` `GET /static/app.js`, `/` | **raise `TypeError`** | 200, 200 |

- **Mechanism, from the installed code:** fastapi 0.165.1 `applications.py:1229` → `telemetry/_asgi.py:332`
  `_logs.get_logger("fastapi", __version__, config["logger_provider"], schema_url=…)`; `opentelemetry-api` 1.46.0
  (PyPI upload 17:20:17Z) declares `get_logger(name, *, version=None, …)`.
- **PyPI:** 55 of 55 fastapi releases from 0.142.0 (2026-09-29) to 0.165.1 list `opentelemetry-api` in their BASE
  requirements; 0.141.0 / 0.141.1 list none; 0.141.1 (2026-07-29) is not yanked and carries no advisory.
- **`net_guard` could not see it:** in the RED venv `runtime_requirement_names()` was the five declared names and
  `assert_local_only()` PASSED with `opentelemetry-api` installed.
- **P10 mutation** (a third venv of the bounded tree): force fastapi 0.165.1 → it pulls otel 1.46.0 → **RED**
  (`TypeError`); add otel 1.45.3 → GREEN (the break is the otel release); back inside the ceiling, otel removed → GREEN.

## Verified

- **The new test, red before green** (scratch copy, never the worktree): RED on `origin/main`'s `pyproject.toml`
  (`… admits fastapi 0.142.0+ and with it opentelemetry-api`), GREEN on the bound, RED by name on the mutants
  `<=0.142.0` and `<0.143`. The existing bounds tests constrain the line from the other side (`<0.141` puts known-good's
  0.141.1 out of range; no ceiling breaks the unbounded-set equality) — both mutants red by name.
- **Fresh `.[dev]` venv of the bounded tree** (fastapi 0.141.1, ruff 0.16.10, mypy 2.4.1, pytest 9.2.0, no
  `opentelemetry*`): `pip-audit --progress-spinner=off` exit 0, "No known vulnerabilities found"; `tests/web/` +
  `tests/test_dependency_bounds.py` + `tests/guards/test_egress.py` + `tests/ai/test_txlog_law1.py`: 2469 passed, 360 skipped (357 `playwright not installed`, 3 by design), exit 0, in 15:54.
- **The development environment** (fastapi 0.165.1 beside an older `opentelemetry-api`, 1.45.0, so it does not break;
  playwright present; its editable install's metadata is the main checkout's, so the metadata-reading guards there read
  that, not this tree): the same selection: still running when this was first pushed — its figure is in the pull request's description only.
- **Measured after the first push, by the merge coordinator's session (A173), on `e7fa023d` — the tree before this
  documents-and-one-comment correction:** the WHOLE suite, once, in a fresh `.[dev]` venv (Python 3.13.18, fastapi
  0.141.1, starlette 1.10.0, pydantic 2.14.4, uvicorn 0.55.0, no `opentelemetry*`): "2 failed, 8344 passed, 523
  skipped, 106 xfailed, 7 warnings in 1980.76s (0:33:00)" — both failures are that container's `pdfdetach` stand-in
  (`tests/reports/test_pdf_export.py`, two tests, red alone on `main` @ `34fdf5a4` the same way; no CI workflow installs
  poppler's tools (`poppler-utils`), and both tests skip where `pdfdetach` is not on PATH); 514 of the 523 skips are playwright-gated (a
  `.[dev]` environment has no playwright, as in CI's `test` job). An independent review installed the EMBEDDED
  wheel into fresh environments on Python 3.11, 3.12, 3.13 and 3.14: fastapi 0.141.1, no `opentelemetry*`, `pip
  check` clean, pages 200 — and `main`'s wheel the same day: fastapi 0.165.1 + opentelemetry-api 1.46.0, every
  route 500. **An install made OVER an existing v1.0.312 environment keeps the `opentelemetry-api` already in it**
  (pip removes nothing it no longer needs; measured twice: fastapi 0.141.1 beside opentelemetry-api 1.46.0, pages
  200, no `opentelemetry` module loaded when the app is built): only a fresh environment carries none.
- **The real installer, end to end** (the `linux` smoke leg, locally): `SF_INSTALLER_SMOKE=1 bash
  installer/install-tier1.sh` exit 0 → venv (Python 3.13.18) fastapi 0.141.1, no `opentelemetry*` → `GET /` 200,
  `/static/app.js` 200 → stop → down → uninstall OK.
- **Installer tests** `tests/installer/` 75 passed, 0 skipped; **the gate** on the final tree: `ruff check .` 0 (ruff 0.16.10, the version CI resolves) · `ruff format --check .` 0 (1479 files) · `python -m mypy src/` 0 (190 source files, mypy 2.4.1) · `bandit -q -r src` exit 0 · `node --check` 69 files, 0 failed · `tests/test_state_docs.py`, `tests/test_standing_rules.py`, `tests/test_dependency_bounds.py`, `tests/guards/test_egress.py`, `tests/installer/` and the kickoff pin `test_a0923_doc_014`: 121 passed · `build_lodestar.py --check` current; the full suite is CI's.

## QC-3 — the plan's assumptions, attacked before the first edit (ADR-0563 has all ten)

P1 (0.142.0 is the first fastapi to require the package) · P2 (no `opentelemetry*` in a fresh closure, base or
`.[dev]`) · P3 (the code runs on 0.141.1 with the newest starlette) · P4 (0.141.1 usable) · P5 (`pip-audit` clean) ·
P6 (the bounds tests accept and constrain the line) · P7 (nothing else pins the line) · P8 (LODESTAR untouched) · P9
(ADR-0563 / v1.0.313 free: 23 remote branches, 6 open pull requests) · P10 (the ceiling is what turns it green) — all
survived. **What fell:** an inherited comment's premise that bounding fastapi bounds starlette.

## Deliberately NOT done, UNVERIFIED, next

- **Next, its own pull request — the real Law-1 fix:** `net_guard` walks the RESOLVED closure (the installed
  distributions reachable from `schedule-forensics`'s base requirements), so a forbidden distribution arriving
  transitively fails closed at startup. Only after that can the fastapi ceiling be argued.
- **Not done:** no starlette bound (nothing under `src/` imports it; the httpx→httpx2 risk is the TestClient's);
  `constraints/floor.txt` unchanged (0.110.2 is still the floor); `constraints/known-good.txt` not re-captured (its
  0.141.1 is inside the range).
- **UNVERIFIED:** a fresh install SERVING on Windows or macOS (the `windows` smoke job imports and never serves; the
  mechanism is pure Python, so the same 500 is expected — not measured); Python 3.12 / 3.14 fresh installs by the builder (3.11.18 and
  3.13.18 measured; the independent review then installed the embedded wheel on all four, above); whether opentelemetry or fastapi ships a fix (the ceiling exists for Law 1 either way).
- **For the operator:** every installer at v1.0.312 or earlier breaks on a fresh install or a re-run today
  (`--force-reinstall` re-resolves the dependencies); the v1.0.313 installers are the fix. An install made before
  17:20Z keeps the venv it resolved.
- **For every open pull request, after this merges:** merge `main`; take the next version (#748 1.0.314, #751 1.0.315,
  #753 1.0.316); rebuild the wheel and the nine installers where it ships code.
- **Owed by the next work commit:** this pull request's merge record, `main`'s CI #2136 conclusion if not recorded
  above, and `main`'s runs for this squash.

## Traps this session paid for, by name

- **`pip install <directory>` builds in-tree** (`build/`, `src/*.egg-info`, gitignored): install from a scratch copy of
  the build inputs (`git ls-files pyproject.toml README.md LICENSE src | tar`).
- **A known Law-1 hole was held for "its own pull request" and became an outage two days later.** Ship the one-line
  containment the day it is found; defer only the redesign.
- **"It installs and imports" is not "it serves"** — of installer-smoke's legs, only the `linux` end-to-end leg's `curl` saw this.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
