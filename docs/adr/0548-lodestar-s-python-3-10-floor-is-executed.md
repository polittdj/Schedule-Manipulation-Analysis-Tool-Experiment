# ADR-0548 — LODESTAR's Python 3.10 floor is EXECUTED: a CI job runs the shipped archive on a real 3.10 — `--version`, every member imported, every std-lib name it reaches asked of the 3.10 itself, the import scan judged by 3.10's std-lib, the end-to-end job — and the import scan now reads dynamic imports

**Status:** Accepted · **Date:** 2026-12-02 · **Extends:** ADR-0539 (LODESTAR, "runs on bare Python") and
ADR-0346 (the declared minimum, executed — the `floor` job's rule, applied to LODESTAR's floor) · **Ships:** tests
and CI only — no `src/` change, v1.0.301 and LODESTAR 2.2.1 unchanged · **Companion:** ADR-0547 (they share
`tests/ast_reach.py`)

## Context — a promise nothing ran

`lodestar/README.md` tells a recipient "**Python 3.10 or newer**"; so do the three launchers' no-Python messages,
the archive's own `__main__` (it refuses an older Python, in words) and the build tool's docstring. Before this
ADR nothing executed a 3.10:

- CI's `test` matrix runs 3.11 and 3.13; `floor` runs 3.11;
- the archive's import scan (`tests/lodestar/test_lodestar_pyz.py::_import_problems`) judged "std-lib" by the
  interpreter RUNNING it (`sys.stdlib_module_names`), so `import tomllib` (std-lib from 3.11) passed;
- it read `import` statements only, so `importlib.import_module("requests")` — a third-party client riding into
  the archive — passed too;
- the `-I -S` import census runs module bodies, never function bodies, so `datetime.UTC` in a function passed.

Reported by the same attack agent as ADR-0547 (pull request 738); each point re-verified here by execution.

**Measured on pristine `main` @ `78685917` (archive 2.2.1, 54 members), on CPython 3.10.20 (`uv python install
3.10`):**

| check | result |
| --- | --- |
| `python3.10 lodestar/LODESTAR.pyz --version` | `LODESTAR 2.2.1`, exit 0 |
| every member imported under `python3.10 -I -S` | 33 of 33 modules, from the archive, nothing but the std-lib |
| the end-to-end job (upload, link, PowerPoint export, Quit) | passed, 1.03 s |
| std-lib names the archive reaches, asked of 3.10 | 137 reached unguarded (148 with the guarded ones, as the first probe counted them); every one this Python has, 3.10 has — but two kinds no naive check survives: `sys._stdlib_dir` (3.11+), read through `getattr(sys, "_stdlib_dir", None)  # 3.11+` — a DELIBERATE fallback — and `winreg` / `subprocess.CREATE_NO_WINDOW`, absent on every Linux Python |

**The std-lib's own drift, measured (3.10.20 against 3.11.18, 3.12, 3.13.18, 3.14.6):** public top-level modules
added since 3.10 — `tomllib` (3.11), `annotationlib` and `compression` (3.14), plus 2 / 5 / 17 / 23 private ones.
The names INSIDE modules (`datetime.UTC`, `enum.StrEnum`, `typing.Self`, …) and behaviours
(`date.fromisoformat("20270101")` is a `ValueError` on 3.10 and a date on 3.11) are not in any such list.

**Python 3.10 itself:** end of life on **2026-10-01** (PEP 619; the final release 3.10.22 is source-only; the last
3.10 with binary installers is 3.10.11 — python.org). The README promises an interpreter its makers no longer
support. Keeping the promise, or raising it to 3.11 (the package's own `requires-python`), is the operator's call;
this ADR proves the promise as written.

**The CI price, measured before the job was added** (this workflow's own history): `main`'s run 2064 (46720873372)
— `test (3.11)` 86.5 min (the critical path), `test (3.13)` 76 min, `floor` 44 min, `browser` 24 min,
`cui-guard` **21 s** from start to finish (checkout 8–15 s; `setup-python` 3–7 s in the jobs that run it). The
repository is public, so a standard runner costs nothing. A job of this size runs beside an 86-minute critical
path: **no wall-clock added**.

## Decision

1. **`tests/lodestar/test_lodestar_py310.py` (new, 10 tests)** — on the 3.10: the interpreter IS a 3.10;
   `--version`; the `-I -S` census of every member; **every std-lib name any member reaches** (function bodies
   included; `tests/ast_reach.py` resolves imports and aliases) **that THIS Python has, 3.10 has too — asked of
   the 3.10 itself**, never a hand-typed list of 3.11+ names; a GUARDED reach (`getattr(x, "name", default)`, a
   `try` catching `ImportError` / `AttributeError`, an `if sys.version_info` / `hasattr` branch, and any name
   bound only inside one) is a deliberate fallback and is not judged; the import scan judged by **3.10's own**
   `sys.stdlib_module_names`; and the end-to-end job on the 3.10.
2. **Where the 3.10 comes from:** `LODESTAR_PYTHON310` (the name pull request 738's draft replay reads) — an
   interpreter named there that is missing or is not a 3.10 FAILS, never skips; else `python3.10` on the PATH;
   else the module SKIPS.
3. **`tests/lodestar/test_lodestar_pyz.py`:** `_census(…, exe)` runs a named interpreter;
   `_end_to_end(python, pyz, tmp_path)` is the end-to-end test's body for any interpreter and archive (the test
   itself is unchanged); `_import_problems(members, std)` judges a given std-lib and reads
   `importlib.import_module` / `__import__` (however spelled — a renamed `import_module` too): a literal name is
   checked like an import, a COMPUTED one is named as unreadable. Two new twins.
4. **`.github/workflows/ci.yml`: a `lodestar-py310` job** — `setup-python` 3.10 (its `python-path` output names the
   interpreter) beside 3.11 for the harness; the archive's `--version` on 3.10; the WHOLE new module (no `-k`:
   a filter can deselect the test it was aimed at); a skip is a FAILURE (the measured-box rule). **In `check`'s
   `needs`.**

## Red first

Each check has a twin that breaks the archive one way and must go red by name, with this interpreter as the
control:

| twin (a mutant built by the REAL builder) | on the 3.10 | on this interpreter |
| --- | --- | --- |
| `import tomllib` at a member's module level | the census fails, `No module named 'tomllib'`; the 3.10-judged scan names it | census and scan pass — the blindness closed, kept visible |
| `datetime.UTC`, `enum.StrEnum`, `typing.Self` in a function nothing calls | every member still imports; the name check names all three with the member | — |
| every POST first runs `date.fromisoformat("20270101")` | import census and name check pass; the run fails at the upload — `RemoteDisconnected`, nothing broader | the same archive's run passes |
| a member that reaches 3.11 names only guardedly, and its bare twin | guarded: nothing named; bare: three names | — |

Then each instrument part was broken in a scratch copy and the module(s) run whole:

| break | failing tests |
| --- | --- |
| pristine (control) | 0 of 10 |
| the name check compares nothing | 2 — the function-body twin, the bare twin |
| no guarded exclusion | 1 — the guarded twin |
| `getattr(x, "n", default)` counted as a reach | 3 — incl. the real archive check (`sys._stdlib_dir`) |
| the census ignores the interpreter named | 1 — the `tomllib` twin |
| the end-to-end job ignores the interpreter named | 1 — the behaviour twin |
| the scan ignores the std-lib given | 2 — the `tomllib` twin, the scan's own twin |
| the scan blind to dynamic imports | 1 — the dynamic-import twin |
| the identity check removed, a 3.11 named as the 3.10 | 6 |

And the plumbing: no 3.10 anywhere → `10 skipped`; `LODESTAR_PYTHON310` naming a 3.11 → `10 errors`; naming a
missing file → `10 errors`; the CI step's own shell, extracted from the YAML and run under `bash -e`: exit 0 with
the 3.10, **exit 1** without it (the skip grep).

## What fell, and what held (QC-3)

- **FELL:** "ask 3.10 whether each name exists" — as first written it flagged `sys._stdlib_dir` (a guarded
  fallback, and the resolver carried the guarded name through the assignment `stdlib_dir = getattr(…)`) and
  `winreg` (platform-only). Now differential (this Python has it, 3.10 lacks it), guarded reaches unjudged,
  guarded bindings unrecorded.
- **FELL:** the behaviour twin as first written accepted ANY failure. With a 3.11 posing as the 3.10 it "passed",
  because this container's Ubuntu 3.11 and 3.12 print a broken `distutils-precedence.pth` traceback to stderr and
  the end-to-end job asserts an empty stderr. Pinned to the mutation's own fingerprint (`RemoteDisconnected`).
- **FELL:** "run the 3.10 tests with `-k`" — a separate module, run whole.
- **FELL (a probe of mine):** "without `LODESTAR_PYTHON310` the module skips" — `uv` had put a `python3.10` shim on
  the PATH; the skip was proved on a PATH without it.
- **HELD:** the archive runs on 3.10 today; `setup-python` has a `python-path` output (its `action.yml`);
  pull request 738's 57-member archive passes all ten on the 3.10 (trial merge with its head `8d37378b`,
  `109 passed` across the three modules); no other branch claims ADR-0547/0548.

## Consequences

- A change that makes LODESTAR need 3.11 is red in a job that blocks the merge, with the name and the member.
- `check` now needs five jobs. AUDIT-2026-09-23's open finding A0923-TST-004 (the session-close skill's check
  counts, a strict xfail) moves from "8 and 6" to **9 and 7**; it stays open and stays the campaign's.
- If `setup-python` stops serving 3.10 (it is end-of-life), this job goes red: the README's promise has become
  untestable, which the operator needs to hear.
- Pull request 738's draft 3.10 replay (reading `LODESTAR_PYTHON310`) still skips in the `test` matrix unless it
  lands in this job's module or the job runs its file.

## Deliberately NOT done

- **No hand-typed list of 3.11+ names in the scan** (the second option offered): an enumeration of failure modes
  — it can never hold a behaviour — where asking the 3.10 itself is exact.
- **The README's promise is not changed** — 3.10 is end-of-life; the operator rules.

## UNVERIFIED

- Windows- and macOS-only names and paths (`winreg`, the shortcut's PowerShell branch, `CREATE_NO_WINDOW`) on a
  3.10 — judged by the Windows and macOS cells (Addendum), whose first runs are this pull request's.
- Behaviour on the paths the end-to-end job does not take — the Compare slide, the PDF and Excel exports, a
  restore — is judged on 3.10 by name and by import only.
- MEASURED since (run 46808986269, image `ubuntu-26.04` 20261122.9.1): `setup-python` DOWNLOADED CPython
  **3.10.22** (the final 3.10) from `actions/python-versions` — the image no longer carries a 3.10 — in ~6 s; the
  module `10 passed in 9.85s`, nothing skipped; the job 46 s whole.

## Addendum — on Windows and macOS too (operator, 2026-12-02, same pull request)

The README tells Windows users to double-click `LODESTAR.bat` and macOS users `LODESTAR.command`, and a Linux runner
cannot judge a name only those systems have (absent on both sides of its comparison). The job became a matrix over
`ubuntu-latest`, `windows-latest` and `macos-latest` (`lodestar on Python 3.10 (<os>)`), bash on all three, and its
`--version` step runs through the harness's Python so a Windows path needs no shell quoting.

**Found before the first Windows run, red first:** a Windows Python writes a REDIRECTED stdout in the ANSI code page
(cp1252), and the end-to-end helper read the child's console back as strict UTF-8 — LODESTAR's banner holds a "—".
Simulated here (`PYTHONIOENCODING=cp1252` for the child): `UnicodeDecodeError: … byte 0x97`. The helper now decodes
the console with `errors="replace"`, as `_launch` already did; every assertion on it is ASCII (the author, the
contact, "LODESTAR stopped."), so no claim was loosened. Both end-to-end tests pass under the cp1252 console.
**The first runs (46809875961):** macOS GREEN — image `macos-26-arm64`, `setup-python` downloaded CPython **3.10.11**
(the last macOS build `actions/python-versions` carries; python.org's installers also stop at 3.10.11, so CI runs the
3.10 a Mac recipient can actually install), `10 passed in 9.82s`, 1 min 37 s for the job. Windows RED before any
test ran: `actions/checkout` failed **"Filename too long"** on three ADR file names (0473, 0518, 0533) that pass
Windows' 260-character limit under the runner's `D:\a\<repo>\<repo>\` — no Windows job could ever have checked this
repository out. Fixed as `installer-smoke.yml` already does: `git config --system core.longpaths true` before the
checkout step, on Windows only. The next run is the Windows verdict.
