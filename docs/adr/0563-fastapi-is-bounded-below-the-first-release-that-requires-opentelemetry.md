# ADR-0563 — A fresh install answered HTTP 500 on every request: every fastapi from 0.142.0 on hard-requires `opentelemetry-api` (a distribution `net_guard` forbids at runtime and cannot see), and `opentelemetry-api` 1.46.0 broke fastapi's request telemetry — fastapi is bounded `<0.142`

**Status:** Accepted · **Date:** 2026-12-04 · **Extends:** ADR-0346 (every requirement bounded; the floor executed),
ADR-0547 (the Law-1 transport census and the runtime closure it was written against) · **Ships:** v1.0.313 (`main` is
v1.0.312; this hotfix merges before #748, which then takes v1.0.314, #751 v1.0.315 and #753 v1.0.316) · **Authorised
by:** the operator, through the merge coordinator's session (A172), 2026-12-04 ~18:00Z — "Start it now, A173 merges
it." LODESTAR is not touched: no file under `src/` changed, and `build_lodestar.py --check` holds.

## Context — what was measured

`main` @ `34fdf5a4` (#746, v1.0.312) went red on its own installer-smoke run #891 (run 47389112603): the `linux` job's
end-to-end leg installed tier 1, started the server and got `curl: (22) The requested URL returned error: 500` thirty
times, then `static asset: HTTP 500`, exit 22. The `windows` job of the same run was green: it installs and imports, and
never serves a request.

Re-proved here before any edit (QC-1), in a scratch venv, with nothing pinned — `pip install --no-cache-dir <the
worktree at 34fdf5a4>` on CPython 3.11.18 at 17:57Z:

| | RED — `main` as it is | GREEN — this ADR's bound |
| --- | --- | --- |
| fastapi resolved | 0.165.1 | **0.141.1** |
| opentelemetry-api resolved | **1.46.0** | none (`pip list`: 0 `opentelemetry*`) |
| starlette / pydantic / uvicorn | 1.10.0 / 2.14.4 / 0.55.0 | 1.10.0 / 2.14.4 / 0.55.0 |
| installed server: `GET /`, `/static/app.js`, `/launch` | **500, 500, 500** | 200, 200, 200 (`/groups` 200 too) |
| `TestClient(create_app())`: `GET /static/app.js`, `GET /` | **raise `TypeError`** | 200, 200 |

**The mechanism, read from the installed code, not inferred.** fastapi 0.165.1's `applications.py:1229` sends every
request through `_native_telemetry`, whose `telemetry/_asgi.py:332` calls
`_logs.get_logger("fastapi", __version__, config["logger_provider"], schema_url=_SCHEMA_URL)` — three positional
arguments. `opentelemetry-api` 1.46.0 (uploaded to PyPI 2026-12-04 **17:20:17Z**) declares
`def get_logger(name, *, version=None, schema_url=None, attributes=None, logger_provider=None)`. Every request raises
`TypeError: get_logger() takes 1 positional argument but 3 positional arguments (and 1 keyword-only argument) were
given`, and uvicorn answers 500. Holding fastapi at 0.165.1 and putting `opentelemetry-api` 1.45.3 back turns the same
venv green: the break is the 1.46.0 release.

**The older defect under it is Law 1's.** PyPI's per-release `requires_dist`: fastapi 0.141.0 and 0.141.1 list no
`opentelemetry` package; **0.142.0** (2026-09-29) adds `opentelemetry-api>=1.44.0` to its BASE requirements, and every
release since carries it. `opentelemetry-api` is in `net_guard.FORBIDDEN_RUNTIME_DISTRIBUTIONS`, but the guard reads
only the requirements `pyproject.toml` declares: in the RED venv, `runtime_requirement_names()` was
`{fastapi, jinja2, pydantic, python-multipart, uvicorn}` and `assert_local_only()` **passed** with
`opentelemetry-api` installed. From 2026-09-29 every fresh install carried a forbidden telemetry distribution that
the guard was built to refuse and could not see (the 2026-12-02 handoff recorded it — "bound fastapi first, then let the
guard walk the resolved closure (its own pull request)" — and nothing was bounded until today).

## Decision

1. **`pyproject.toml`: `"fastapi>=0.110.2,<0.142"`.** The `>=0.110.2` Law-1 floor stays; the ceiling moves from `<1`
   to `<0.142`, with a comment that says why and that raising it is a Law-1 decision. `opentelemetry` is declared
   NOWHERE — not as a dependency, not as a pin, not as an exclusion.
2. **A test holds the ceiling.** `tests/test_dependency_bounds.py::
   test_fastapi_stays_below_the_first_release_that_requires_opentelemetry` fails if any declared fastapi range admits
   0.142.0. The repo's existing bounds tests constrain the line from the other side (a ceiling below the known-good pin
   0.141.1 fails `test_known_good_pins_satisfy_the_declared_ranges`; no ceiling fails the unbounded-set equality) but
   would have passed `<1` again; this one does not.
3. **Three comments corrected, no code.** `pyproject.toml`'s `filterwarnings` note said `fastapi<1` "gates the starlette
   that carries the fallback" — false, measured: fastapi 0.141.1 declares `starlette>=0.46.0` with no ceiling and the
   fresh install took starlette 1.10.0, the newest. `tests/ai/test_txlog_law1.py`'s note of the closure ADR-0547
   measured now says the ceiling took `opentelemetry-api` out of it. `constraints/known-good.txt`'s note still said
   that bounding fastapi bounds starlette; it was corrected after the independent review, in the commit that followed
   the first push.
4. **v1.0.313; the wheel and the nine installers rebuilt.** The installers `pip install --force-reinstall` the embedded
   wheel, so they resolve dependencies at install time from the wheel's `Requires-Dist` — the bound reaches an operator
   only through a rebuilt installer.

## QC-3 — the plan's assumptions, attacked before the first edit (and what fell)

| # | Assumption | Attack | Result |
| --- | --- | --- | --- |
| P1 | 0.142.0 is the first fastapi to require `opentelemetry-api`; 0.141.x requires none | PyPI per-version `requires_dist` for 0.141.0, 0.141.1, 0.142.0 | survived |
| P2 | A fresh resolution of the bounded tree holds no `opentelemetry*`, base or `.[dev]` | two fresh venvs, `pip list` | survived (0 and 0) |
| P3 | The code runs on 0.141.1 with the NEWEST starlette/pydantic the resolver picks | installed server, TestClient, `tests/web/` | survived (see Verification) |
| P4 | The newest fastapi below the ceiling is usable: 0.141.1, not yanked, no advisory | PyPI JSON (`yanked`, `vulnerabilities`) | survived |
| P5 | CI's `pip-audit` stays clean on the fresh `.[dev]` closure | `pip-audit --progress-spinner=off` in it | survived (exit 0) |
| P6 | The existing bounds tests accept the line and constrain it | the suite; two mutants in a scratch copy | survived; both mutants red by name |
| P7 | Nothing else pins the literal requirement line | whole-tree grep (`fastapi>=`, `fastapi<`, `0.142`) | survived — only docs, and two comments now corrected |
| P8 | The version bump touches nothing LODESTAR carries | the only `1.0.312` outside docs/installers is `pyproject.toml`; `--check` | survived |
| P9 | ADR-0563 and v1.0.313 are free | `docs/adr` on all 23 remote branches + 6 open pull requests | survived |
| P10 | The ceiling is what turns it green, not something else | force fastapi 0.165.1 into the bounded venv; then otel 1.45.3; then back | survived — RED, GREEN, GREEN |

One premise of the inherited comments fell (decision 3): bounding fastapi was believed to bound starlette.

## Verification

- **RED, re-proved on a fresh install** of `main` (table above); the CI log of installer-smoke #891 shows the same 500.
- **GREEN on a fresh install** of the bounded tree (table above), as the installed server and through `TestClient`.
- **The mutation that matters** (P10), in a third venv of the bounded tree: forcing `fastapi==0.165.1` pulls
  `opentelemetry-api` 1.46.0 and the probe goes RED with the `TypeError`; `opentelemetry-api==1.45.3` beside it is
  GREEN; back inside the ceiling with the package removed, GREEN.
- **The new test, red before green** (in a scratch copy, never the worktree): RED on `origin/main`'s `pyproject.toml`
  (`dependencies declares fastapi<1,>=0.110.2, which admits fastapi 0.142.0+ and with it opentelemetry-api`), GREEN on
  the bound, and RED by name on the mutants `<=0.142.0` and `<0.143`.
- **The real installer, end to end** — installer-smoke's `linux` leg run locally on the rebuilt v1.0.313
  `installer/install-tier1.sh` (`SF_INSTALLER_SMOKE=1`): install exit 0, its venv (Python 3.13.18) resolved fastapi
  0.141.1 and no `opentelemetry*`, `GET /` and `/static/app.js` answered 200, stop, uninstall OK.
- **`pip-audit`** over a fresh `.[dev]` venv of the bounded tree (what CI's `test` job runs): exit 0, "No known
  vulnerabilities found".
- **Suites** — recorded in the handoff and the session log: with its counts for the fresh bounded `.[dev]` venv
  (fastapi 0.141.1, no `opentelemetry*`); the run in this container's development environment was still going at the
  first push: its figure is in the pull request's description only. The whole suite on `e7fa023d` was then run once, in a fresh `.[dev]` venv, by the
  merge coordinator's session: the handoff carries its line.

## Deliberately NOT done

- **`net_guard` walking the RESOLVED closure.** The recorded plan's second step, and the real Law-1 fix: it changes
  the guard every entry point runs at startup, and an urgent hotfix is not where to design it. Until it lands, the
  ceiling and its test are the only things keeping `opentelemetry-api` out.
- **Nothing removes an `opentelemetry-api` that is already installed.** The bound keeps it out of a FRESH
  environment. An install made over an existing v1.0.312 environment leaves the package where it is (measured
  2026-12-04: fastapi 0.141.1 beside opentelemetry-api 1.46.0, pages 200, no `opentelemetry` module loaded when the
  app is built). Removing it is `pip uninstall opentelemetry-api` in that environment, or a fresh install; whether the
  installers should do it is the operator's ruling.
- **No starlette bound.** Nothing under `src/` imports starlette; the httpx→httpx2 transition it carries is a
  TestClient (test-only) risk; starlette 1.10.0 serves and tests green under fastapi 0.141.1.
- **No constraint's value changes** (one comment in `known-good.txt` does: decision 3). `constraints/floor.txt` still pins `fastapi==0.110.2` (the floor did not move);
  `constraints/known-good.txt`'s `fastapi==0.141.1` sits inside the new range; it is not re-captured.
- **No pin or exclusion of `opentelemetry-api`** — declaring it in any form would put a forbidden distribution's name
  into the shipped metadata.

## UNVERIFIED

- A fresh install serving requests on Windows or macOS. The `windows` smoke job imports and never serves; the
  mechanism is pure Python and platform-independent, so the same 500 is expected there — not measured.
- Python 3.12 and 3.14 fresh installs: 3.11.18 (the scratch venvs) and 3.13.18 (the real installer's venv) were
  measured by the builder; the others were not. The independent review then installed the embedded wheel on 3.11,
  3.12, 3.13 and 3.14: fastapi 0.141.1, no `opentelemetry*`, pages 200.
- Whether opentelemetry or fastapi ships a fix. The ceiling does not depend on one: it exists for Law 1.

## Consequences

- Fresh installs resolve fastapi **0.141.1** (2026-07-29) from now on: later fastapi fixes are not taken. CI's
  `pip-audit` is the alarm — an advisory against 0.141.1 brings the ceiling decision back.
- **Every installer at v1.0.312 or earlier is broken for a fresh install today, and for a re-run:** each resolves the
  newest fastapi and `opentelemetry-api` 1.46.0 (`--force-reinstall` re-resolves the dependencies too). An install made
  before 17:20Z keeps the venv it resolved until it is reinstalled. The v1.0.313 installers are the fix.
- Every open pull request inherits the red until it merges `main` after this lands: its own installer-smoke `linux`
  leg (where path-filtered in) and, through `TestClient`, any CI job that installs fresh.
