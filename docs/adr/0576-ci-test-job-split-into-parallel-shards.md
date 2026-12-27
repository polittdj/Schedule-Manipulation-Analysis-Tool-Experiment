# ADR-0576 — CI's test and floor jobs split into parallel shards, with nothing dropped and no gate weakened

**Status:** Accepted (lead to rule on merge) · **Date:** 2026-12-18 · **Session:** A187 (builder) · **Touches:**
`.github/workflows/ci.yml`, `tools/ci_shard.py`, `tools/ci_shard_weights.tsv`, `tests/guards/test_ci_shard.py`, the
session-close / steward / full-gate skills' CI lists · **No `src/` change, no version change.**

## Context

One runner per Python ran the whole suite under coverage. Measured from the jobs of run 50371224397 (PR #738's merge
ref a7534823): `test (3.11)` 19:26:18 → 22:26:54Z (3 h 0 min; pytest's own line: "12130 passed, 1559 skipped, 103
xfailed … in 10207.01s (2:50:07)", then the parity gate "280 passed … in 557.16s"), `test (3.13)` 19:26:19 → 22:18:00Z,
`floor (declared minimum)` 19:26:17 → 20:49:16Z (1 h 23 min). `check` waits for all of them.

## Decision

1. **`tools/ci_shard.py`** (std-lib) lists the test modules the way pytest finds them — `[tool.pytest.ini_options]`
   `testpaths`, `python_files` and `norecursedirs` (pytest's defaults when unset); it refuses a `pytest.ini` /
   `tox.ini` / `setup.cfg` config and an `addopts` it cannot honour (`--ignore`, `--deselect`, …) rather than mis-list —
   and deals them into N shards: heaviest module first, onto the lightest shard, ties by path and shard number.
2. **Weights are measured seconds**, `tools/ci_shard_weights.tsv`: each module's time in that `test (3.11)` job, read
   from the job log's per-file line timestamps (653 modules, 170.0 min in all; the 34 modules skipped at collection
   there, playwright absent, are 0.0). A module with no row is weighed by its byte size × the measured seconds per byte.
   The weights steer balance only: a stale or missing row can slow a shard, never drop a module.
3. **`test-shard`** (matrix Python 3.11 / 3.13 × shard 1-6, contexts `test shard (3.11, 1/6)` …): every shard installs
   `.[dev]`, makes the JDK root-only, runs `python tools/ci_shard.py --check --of 6`, then
   `pytest --cov=schedule_forensics --cov-report= --cov-fail-under=0 -p no:cacheprovider $FILES` with
   `COVERAGE_FILE=.coverage.<python>.<shard>`, and uploads that file (`actions/upload-artifact` v7.0.2). Shard 1 alone
   runs what ran once per Python before: ruff, ruff format, mypy, the parity gate (its step and skip-is-failure logic
   unchanged), bandit, pip-audit.
4. **`test`** (id unchanged, named `test (<python>)`, the contexts the unsplit job posted) needs `test-shard`, runs
   under `if: ${{ !cancelled() }}`, fails first if `needs.test-shard.result` is not `success`, then downloads its
   Python's artifacts (`actions/download-artifact` v8.0.2), requires the six files by name and exactly six files,
   `coverage combine cov`, and holds the SAME two gates: `coverage report --fail-under=70` and
   `coverage report --include='*/schedule_forensics/engine/*' --fail-under=85`.
5. **`floor-shard`** (shard 1-3) and **`floor`** (named `floor (declared minimum)`) the same way, without coverage: every
   shard installs at the floors and asserts its own install bound; the known-good resolve and the parity gate run in
   shard 1.
6. **`check`** needs `[test, test-shard, floor, floor-shard, cui-guard, lodestar-py310, print-marking]` — the verdict
   jobs and, beside them, the shard jobs themselves.

## How a dropped or doubled test is prevented

- In CI, before any test: `--check` re-lists the modules and fails, naming the module, unless each lands in exactly one
  shard, none is empty (pytest given no path runs the whole suite) and no path holds whitespace (the list is split on it).
- The shard's list goes through `FILES="$(…)"` and `test -n "$FILES"`: GitHub's `bash -e` exits on a failed assignment,
  not on a failed substitution inside a command's arguments.
- `tests/guards/test_ci_shard.py`: the listing against pytest's OWN collection (a child pytest with a recorder plugin —
  not a second copy of the tool's rule); the assignment for N = 1, 2, 3, 6, 7 and its independence of input order; the
  check refusing a dropped module, a doubled one, a non-test path and an empty shard; the workflow's wiring (matrix
  1..N beside every `--of N`, the `--check` step, the `FILES` read and its empty guard, one un-narrowed pytest call,
  `--cov-fail-under=0`, the verdict jobs' `if: !cancelled()` and result read, the six-file data check, the three
  coverage steps, `check`'s needs) — each rule run on a mutant of the real workflow that it must refuse (13 mutants).

## What was tested before building, and what fell (QC-3)

| Assumption | Check | Result |
| --- | --- | --- |
| Balance by byte size (the brief's preference) is good enough | greedy by bytes, scored with the measured times | **FELL**: worst of 6 shards 46.0 min (best 12.2); by measured seconds 28.6 (27.7-28.6). Weights replaced it. |
| A shard can run `--cov` with no fail-under | a 2-module shard under `--cov`, no flag | **FELL**: pyproject's `fail_under = 70` reaches pytest-cov — exit 1 at 3.19 %. `--cov-fail-under=0` added (exit 0). |
| `coverage combine <dir>` takes the shards' files | combine with data file `combined.cov` | **FELL** as stated: "No data to combine" — it takes only `<data-file basename>.*`. With the default `.coverage` it takes `.coverage.3.11.K` ("Combined 3 files"). The verdict job keeps the default. |
| Combined shards = one run's coverage (branch on) | 4 modules as one run vs dealt into 3 runs, combined | **SURVIVED**: the full `coverage report` (199 lines: every file, every missing line) byte-identical; TOTAL 6.18 %, engine 13.75 % both ways. |
| Module paths keep every conftest and collect the same tests | `pytest --collect-only -q` whole vs over the 6 shards' lists | **SURVIVED**: 13,921 = 13,921 tests, node-id sets identical; 687 modules, union = listing, no repeats. |
| The check can fail | scratch copies of the tool: shard 3's first module dropped; shard 5's first doubled | **SURVIVED** (red, named): "tests/lodestar/test_lodestar_status_date.py is in no shard"; "tests/parity/test_sra_ssi_oracle_uid152_v2.py is in shards [1, 5]". The listing test went red on a tool that skips `tests/perf` (names both modules). |
| Renaming contexts breaks branch protection | `GET /repos/…/rules/branches/main` | **FELL**: the ruleset requires only `check`. The verdict jobs keep the old names anyway (readers and docs count them). |

## Disclosed limits and UNVERIFIED

- **UNVERIFIED until the first run:** that GitHub accepts the workflow (PyYAML parses it; no actionlint here); the two
  artifact actions' SHAs (resolved by `git ls-remote` of `actions/upload-artifact` / `actions/download-artifact` and
  their `action.yml` read at those commits: node24, `include-hidden-files`, `pattern`, `merge-multiple` present); that
  the shards' recorded paths combine (all on `ubuntu-latest`, same `/home/runner/work/<repo>/<repo>` checkout, so no
  `[tool.coverage.paths]` was added); the wall time. Estimate from the weights: ~29 min of tests per test shard, shard 1
  ~10 min more (parity 9.3 min + the statics), plus install and the verdict job: ~45 min, against ~3 h.
- `needs.test-shard.result` spans both Pythons (GitHub gives no per-leg result): a red 3.13 shard reddens `test (3.11)`
  too; the shard's own job names it.
- A red shard still leaves `check` SKIPPED, which GitHub counts as passing — as before this change (ADR-0568, HOT-V2
  N-ci1): the merge waits on the lead reading every context (ADR-0564). Not changed here.
- At start the workflow asks for 21 runners (12 + 3 shards, browser, print-marking, cui-guard, 3 × lodestar-py310); a
  20-job concurrency cap would queue one briefly. The plan's cap was not read.
- Order: within a shard modules run sorted, a subsequence of the unsplit order; a test that leaned on a module from
  another shard having run first in the same process would now fail. None was observed — the whole split suite was not
  run here (collection only, plus the coverage subset).

## Not done

- Shard 1 is not given a lighter share for its parity and statics (it is the critical path by ~10 min); the weights are
  not refreshed automatically; `browser` and `print-marking` are not split.
