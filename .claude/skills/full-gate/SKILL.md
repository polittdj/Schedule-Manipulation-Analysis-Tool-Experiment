---
name: full-gate
description: Run POLARIS/SMAT's complete pre-commit quality gate (ruff, ruff format, mypy --strict, bandit, pytest, node --check, parity) and triage every failure as real-vs-environment before touching anything. Use before every commit (the statics plus the touched tests) and at each stage join (the whole suite; ADR-0564); when asked to "run the gate", "run the tests", "run the checks", "is it green?", "check CI will pass"; after any edit to src/, tests/, docs/ or the vendored JS; and whenever a suite result needs to be reported. Encodes the exit-code, buffering and per-file traps this repo has already paid for.
---

# The full gate

CLAUDE.md (ADR-0564): **each commit runs the statics (§1) plus the tests the change touches; once
per stage join the whole suite (§2) runs, in CI or in background chunks with the results on disk;
nothing is called green until CI is.** CI (Python 3.11 + 3.13) runs the Python steps plus
`pip-audit` and enforces the coverage gates. The `node --check` step is local-only. Plain local
`pytest -q` does **not** collect coverage — the 85/70 numbers are CI-enforced, so a local green
`pytest` is not a coverage claim.

## 0. Preconditions (fresh container)

```bash
python -m pip install -e ".[dev]"
python -m pip install playwright 'ruff==0.16.1' build     # measured-box proof + wheel build
```

### Verify WHICH ruff you are about to run — it is not necessarily the one you installed

```bash
which -a ruff && pip show ruff | head -2      # PATH order vs installed version
```

**Measured 2026-08-03:** `pip install 'ruff==0.16.1'` landed in `/usr/local/bin`, while a stale
**0.15.8** in `/root/.local/bin` shadowed it on PATH. The two disagree on scope, not just style:

| binary | `ruff format --check .` covers |
| --- | --- |
| 0.15.8 | **458** files — python only |
| 0.16.1 | **867** files — python **plus fenced `python` blocks inside markdown** |

So a `SKILL.md`, ADR or doc containing an unformatted `python` block passes locally under the
shadowed 0.15.x and **fails CI**, which resolves `ruff>=0.16.1,<0.17` to the latest release inside that
bound (pyproject's `dev` extra). If the two disagree, run
the absolute path of the version CI will use. (`audit/*.md` is excluded in `pyproject.toml` on purpose
— a formatter must never rewrite quoted evidence.)

This is the repo's own "a green gate proves nothing if the binary isn't the one CI runs"
(LESSONS-LEARNED 2026-07-29 cont.3) in a new costume. Check the binary, not just the exit code.

## 1. Statics FIRST, in the foreground

Run the cheap checks before the suite (last measured **27:30** locally; budget 21–30 min), and run
them in the **foreground** — a backgrounded static check whose output you never read is not a check.

```bash
ruff check .                # THE WHOLE TREE. CI runs `ruff check .`, so a narrower scope
                            # here is GREEN LOCALLY AND RED ON CI for anything outside
                            # src//tests/ — e.g. tools/. Cost the P1 unit a CI round
                            # (ADR-0347): 6 errors in tools/intake_manifest.py that the
                            # documented command could not see.
ruff format --check .
python -m mypy src/                       # strict
bandit -q -r src ; echo "bandit exit: $?"
(for f in src/schedule_forensics/web/static/*.js; do node --check "$f" || exit 1; done)
```

**`node --check` must be PER FILE and must FAIL.** Given several files, node checks only the
**first** (the rest become its arguments) and exits 0; a loop ending in `|| echo` names a broken
file and still exits 0. The subshell keeps your shell open when `exit 1` fires (ADR-0560).

**Only a non-zero `bandit` EXIT is a failure.** `nosec encountered … but no failed test`
warnings are not failures. Print the exit code explicitly, as above.

## 2. The suite

Once per stage join, not per commit (ADR-0564). A whole local run outlasts one tool call: run it in
the background with its output on disk (or in chunks) and read the summary line within 4 minutes.

```bash
python -m pytest -q                                   # full suite
python -m pytest -m parity                            # the Law-2 acceptance gate (CI: `test` and `floor`)
```

Single test / module:
```bash
python -m pytest tests/web/test_groups_view.py::test_filter_scopes_the_population -q
```

Optional CI-equivalent coverage run (slower):
```bash
python -m pytest --cov=schedule_forensics --cov-report=term-missing --cov-fail-under=70
coverage report --include='*/schedule_forensics/engine/*' --fail-under=85
```

## 3. The four traps that have burned this repo

1. **A piped exit code is not the command's exit code.** `cmd | tail` reports `tail`'s status.
   A real `bandit` failure hid behind exactly this, and `pytest --timeout=` (which is **NOT**
   installed here) exits **0** with a usage error through a `| tail` pipeline. Capture the status
   of the command itself (`; echo "exit: $?"` immediately after it, or `set -o pipefail`).
2. **pytest stdout to a FILE is block-buffered.** Use `python -u -m pytest …` when redirecting.
   An empty output file is not a stall.
3. **Never report a suite you did not read.** "I reported a green suite I never read"
   (LESSONS-LEARNED 2026-07-30 cont.2) — read the summary line and the counts before saying green.
4. **`cd` in a Bash call persists across calls.** Use absolute paths.

## 4. Triage — real error vs environment (decide BEFORE editing)

**NOT errors in this environment — never "fix" these:**
- `SKIPPED` for missing CUI intake (`Project2.mpp`, `Project5.mpp`, real `.mpp`/`.xlsx`),
  "no Java runtime", "openpyxl not installed", "playwright not installed" — deliberately env-gated.
- Anything needing network, Ollama, or a model — this environment has none by design.
- `bandit` nosec *warnings* (see above).
- A test that passes on a clean targeted re-run — that is a flake. Note it; do not edit it.
- **Known intermittent:** the `/analysis` focus→tip family (`tests/web/test_float_tip_dismiss.py`,
  `tests/web/test_float_tip_scroll.py`) — adjudicated, pre-existing; CI has run it since ADR-0418's census, and its first CI run failed both modules (a test race,
  fixed with `settle_scroll()`; SESSION-LOG 2026-08-17 (d)).
  Do NOT chase.

### Installing playwright locally makes CI-invisible tests execute

Verified from `.github/workflows/ci.yml` + `pyproject.toml`, 2026-08-03:

| job | installs | runs |
| --- | --- | --- |
| `test shard (3.11, k/6)` / `test shard (3.13, k/6)` (ADR-0576; `test (…)` combines their coverage) | `.[dev]` — **no playwright** | everything, split six ways by `tools/ci_shard.py`; all playwright-gated tests **skip** |
| `browser (measured-box proof)` | `.[dev,browser]` | every module `python tools/browser_modules.py` computes (a census, ADR-0418; a skip fails the job) plus `tests/reports/test_pptx_libreoffice_interop.py` |

`playwright` lives in its own `[browser]` extra, not `[dev]`, so the `test` jobs skip every browser
test and only the `browser` job runs them — the whole census, the tip family above included
(re-read from `ci.yml` 2026-12-08; on 2026-08-03 that job ran one module and ~19 browser tests ran in
no CI job). Installing playwright locally makes them execute in your container too. Measured
2026-08-03: the tip family returned **2 failed**, then
**0 failed** (pristine tree), then **1 failed** — three different answers on trees whose only
difference was *markdown*. A varying count on an identical tree is the proof of a flake; **a pristine
pass is not a discriminator when the diff cannot be causal — it is just another sample.**

Practical rule: a local red confined to the tip family is **expected** and is not a CI signal. Report
it, name it, and do not chase it. Do not "fix" it by widening its 4 s `wait_for_function` timeout —
that weakens a test to silence an environment.

**Real errors — fix these:**
- `ruff check` violations, `ruff format` would-reformat, any `mypy` error, non-zero `bandit` exit.
- A `FAILED` that **reproduces** on a targeted re-run (`python -m pytest <nodeid> -q`).
- `node --check` syntax errors in the vendored JS.
- Doc drift:
  - `tests/web/test_docs.py` → regenerate the dictionary:
    ```bash
    python -c "from schedule_forensics.web.help import render_dictionary_markdown as r; open('docs/METRIC-DICTIONARY.md','w',encoding='utf-8').write(r())"
    ```
  - `tests/lodestar/test_lodestar_pyz.py` (the LODESTAR lockstep, ADR-0539) → a file LODESTAR
    carries changed; rebuild it, never edit the test: `python tools/lodestar/build_lodestar.py`.
  - `tests/test_state_docs.py` → the highest ADR on disk must appear in **both**
    `docs/STATE/HANDOFF.md` and `docs/STATE/SESSION-LOG.md`; `HANDOFF.md` must carry
    `pyproject.toml`'s version in its **top** section, stay ≤64 KB, and hold exactly one
    `# (prior)` heading. See the `session-close` skill. Never invent an ADR to satisfy it.

## 5. Fix discipline

Smallest correct change that resolves the root cause; match surrounding style and comment density.
**Never** silence a check by deleting a test, adding a blanket `# noqa` / `# type: ignore`, or
weakening an assertion — Law 2 outranks a green gate. If a real error needs a large refactor or a
judgment call, report it with a precise diagnosis instead of fixing it.

After fixing, **re-run the affected check, then the statics and every test the fix touches** (ADR-0564 decision 7:
the whole suite runs once per stage join, in CI or in background chunks). A fix verified only against the
test it targeted is how this repo shipped regressions.

## 6. Report

State each check's result with counts, then the split: real errors fixed · triaged as
environment/flake (so they are not re-investigated) · genuine but out of scope.
