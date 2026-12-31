# ADR-0561 — Every program the tool's own code runs by name is taken only from a folder named by an ABSOLUTE path: on POSIX a `.`, an empty entry or a relative folder of `PATH` (and, for the spawns that passed a bare name to `subprocess`, `PATH=""` itself) handed `ollama`, `nvidia-smi`, `pkill`, `sysctl`, `vm_stat` and LODESTAR's `gio` a program planted in the working folder, and each was RUN — so was a planted `ollama.exe` under a relative `LOCALAPPDATA`; one helper now finds every one of them, the ADR-0556 way, and what the tool starts inherits a `PATH` of absolute folders only · v1.0.343

**Status:** Accepted (extended on 2026-12-30 by the operator's decision on the browser, below) · **Date:** 2026-12-04 · **Extends:** ADR-0556 (pull request #746 — the product's Java lookup; the
same rule, written once for every other program; its "Deliberately NOT done" named this class) · **Relates:**
ADR-0315 (the Ollama lifecycle), ADR-0539 / ADR-0548 (LODESTAR's archive and its Python 3.10 promise) · **Ships:**
v1.0.343 (landed on 2026-12-28, "At the landing"); first v1.0.315, assigned by the merge coordinator, session A172 (v1.0.312 is #746's, v1.0.313 #748's, v1.0.314 #751's;
ADR-0560 is #752's and ADR-0562 #751's) — after this ADR had been renumbered 0560 → 0561 and its version 1.0.313 →
1.0.314 as other sessions' numbers appeared mid-session

## Context — the claim, re-verified by execution on `main` @ `5b907599`

ADR-0556's adversarial review reported, by execution, and no lead re-ran: `ai/ollama_process.find_ollama_executable`
and `web/system._find_nvidia_smi` take a program from a bare `shutil.which`, so on POSIX a `.` or empty `PATH` entry
(or a relative folder) hands them a program in whatever folder the tool was started from.

**Method.** A fresh working folder, and a relative folder `rel` under it, each holding an executable stand-in for
`ollama`, `nvidia-smi`, `pkill`, `sysctl`, `vm_stat` and `gio` that appends a line to a marker file when it RUNS. From
that folder, the product's own code was called: `find_ollama_executable()`, `OllamaLauncher.ensure_running()` then
`shutdown()` (the backend enabled, then quit), `_find_nvidia_smi()` and `_probe_gpu()` (the HUD's GPU read-out),
`_mac_memory()`, and LODESTAR's `shortcut.write_linux()` (its desktop shortcut). Python 3.13.18, Linux.

| `PATH` | `find_ollama_executable` | `_find_nvidia_smi` | planted programs RUN |
| --- | --- | --- | --- |
| `/usr/bin:/bin` (control) | `None` | `None` | none |
| `.:/usr/bin:/bin` | `./ollama` | `./nvidia-smi` | `ollama serve`, `nvidia-smi`, `pkill -x ollama`, `sysctl`, `vm_stat`, `gio set … metadata::trusted` |
| `:/usr/bin:/bin` | `ollama` | `nvidia-smi` | all six |
| `/usr/bin:/bin:` and `/usr/bin::/bin` | `ollama` | `nvidia-smi` | `ollama`, `nvidia-smi`, `sysctl`, `vm_stat` — the machine's real `pkill` and `gio` sat in `/usr/bin`, ahead |
| `rel:/usr/bin:/bin` | `rel/ollama` | `rel/nvidia-smi` | all six |
| unset | `None` | `None` | none (`shutil.which` read `CS_PATH` = `/bin:/usr/bin`) |
| `""` (measured by the tests) | `None` | `None` | `pkill` (at quit), `sysctl`, `vm_stat` |

`ensure_running()` returned `starting` having spawned the planted `ollama serve`; `_probe_gpu()` returned the planted
GPU name, `PLANTED-GPU`, for the read-out. `PATH=""` is its own door: `shutil.which` reads it as no folder, but
`subprocess` — handed a bare name — reads it as the working folder (`os.get_exec_path` splits `""` into one empty
entry; executed). The **claim is CONFIRMED, and the class is wider than the two functions it named** (QC-2):

* **Install-folder scans.** `LOCALAPPDATA=appdata` (relative) made `find_ollama_executable()` return the planted
  `appdata/Programs/Ollama/ollama.exe` (executed) — and `ensure_running()` runs whatever it returns. `ProgramFiles` /
  `ProgramFiles(x86)` take the same path; `_find_nvidia_smi`'s Windows scan reads `SYSTEMROOT` / `PROGRAMFILES` the
  same way (simulated).
* **The census of `src/schedule_forensics`** (every `shutil.which`, every spawn whose argv starts with a bare
  literal): beyond the two named, `pkill` and `taskkill` ×3 (`ollama_process`), `sysctl`, `vm_stat` and `powershell`
  ×2 (`system`), and LODESTAR's `py`, `powershell`/`pwsh` and `gio` (`lodestar/shortcut.py`). `importers/mpp_mpxj.py`'s
  `java` is ADR-0556's (#746). No `os.startfile`, `os.exec*`, `shell=True` or `asyncio` subprocess exists in `src/`.
* **What a started program inherits** (found by the adversarial review below; re-run by the lead): a real `gio` in an
  absolute folder that is a `#!/usr/bin/env sh` wrapper made `env` run a `sh` planted in the working folder — the
  planted one ran INSTEAD of the wrapper — because the tool hands its own `PATH` (`.` first) to what it starts. With an
  absolute-only `PATH` handed on, the wrapper ran and nothing planted did.
* **Outside what a census of the tool's code can see** — the standard library's `webbrowser`: `webbrowser.open`
  (`launcher.py`, `lodestar/__main__.py`, at every start) RAN a planted `xdg-open` with `PATH=.:/usr/bin:/bin` and
  `DISPLAY` set (executed). Not fixed here: see "Deliberately NOT done".

## Decision

1. **One helper, `src/schedule_forensics/program_lookup.py`** — ADR-0556's rule written once:
   * `absolute_here(place)` = `Path(place).is_absolute()`, the platform's own flavour; pure.
   * `find_program(name)`: on **POSIX**, `PATH` is walked here and only its absolute folders are asked, each for its own
     `name` (`shutil.which(os.path.join(folder, name))`), in `PATH`'s order — a relative folder before an absolute one
     hides nothing; an unset `PATH` is read as `shutil.which` reads it (`os.confstr("CS_PATH")` first, `os.defpath`
     where the system has none); `PATH=""` finds nothing. On **Windows**, `shutil.which(name)` answers and an answer that
     is not an absolute path is refused; for Windows' own `taskkill` and `powershell`, `%SystemRoot%\System32` is then
     asked (when `SYSTEMROOT` is absolute) — the place `CreateProcess`'s own search reached for the bare names they used
     to be (decision 6).
   * `require_program(name)`: the path, or `FileNotFoundError` — what `subprocess` raised for a bare name it could not
     find — so every caller's existing handling of a missing program is unchanged (each spawn already sat in a `try`
     that catches it: the sweep and the tree-kill log it, the GPU/RAM probes return their empty read-out).
   * `absolute_path_env(extra)`: the environment for a program the tool starts — the tool's own, `extra` on top, and
     `PATH` holding only its absolute folders, in order; with none, the default search path's absolute folders; with
     none there either, no `PATH` at all — never an empty one (`subprocess` and `execvp` read `""` as the working folder).
2. **Every call site goes through it** (no other change to any of them):

   | Module | Before | After |
   | --- | --- | --- |
   | `ai/ollama_process.py` | `which=shutil.which`; install candidates by `os.path.isfile`; `["pkill", …]` / `["taskkill", …]`; `ollama serve` with `{**os.environ, "OLLAMA_HOST": …}` | `which=find_program`; a candidate only if `absolute_here`; `[require_program(cmd[0]), …]`; `[require_program("taskkill"), …]`; `env=absolute_path_env({"OLLAMA_HOST": …})` |
   | `web/system.py` | `shutil.which("nvidia-smi")`; Windows install folders by `os.path.isfile` under `os.name == "nt"`; `["sysctl", …]`, `["vm_stat"]`, `["powershell", …]` ×2 | `find_program("nvidia-smi")`; a folder only if `absolute_here`, under a `_WINDOWS` flag (testable anywhere); `require_program(…)` for each |
   | `lodestar/shortcut.py` | `shutil.which("py")`, `("powershell") or ("pwsh")`, `("gio")` | `find_program(…)` for each |

   …and every spawn in the three passes `env=absolute_path_env(…)`.
3. **LODESTAR carries the helper** — *dropped at the landing (2026-12-27), see "At the landing"*: LODESTAR 2.5 fixed its
   half by a rule of its own, and its archive does not change with this ADR.
4. **The class stays closed — an AST census**, `tests/test_program_lookup.py::test_no_program_is_looked_up_or_run_outside_the_lookup`,
   over `src/schedule_forensics` (the helper and `importers/mpp_mpxj.py` aside): no `shutil.which` (however imported or
   aliased, or reached by `getattr` / `__import__` / `import_module`); no `os.system` / `os.popen` / `os.exec*p` /
   `os.spawn*p` / `os.posix_spawnp` / `subprocess.getoutput` / `getstatusoutput`; and every `subprocess.run` / `Popen` /
   `call` / `check_*` (however imported) has an argv the reader can see (a list or tuple — not a variable, not `args=`)
   whose first element is not a string or f-string, no `shell=`, and `env=absolute_path_env(…)`. Its own teeth:
   eighteen evasion forms, each flagged by name, and `main`'s variable-argv `pkill` sweep.
5. **The operator is not told separately** — a difference from ADR-0556's decision 5, on purpose: the GPU/RAM probes
   poll every few seconds for the whole session (a message would repeat), Ask-the-AI already reads `no-binary`, and a
   missing program is handled exactly as before. A relative `PATH` folder is passed over in silence.
6. **Windows' own programs keep the system folder** (review finding 4): a bare `taskkill` / `powershell` handed to
   `subprocess` reached `CreateProcess`'s search, which asks the system folder even when `PATH` lacks it; the standard
   library's lookup does not. Without decision 1's fallback, a `PATH` without `System32` (or with a relative folder
   holding `taskkill` ahead of it) would have left Quit unable to stop Ollama — the ADR-0315 complaint. Only those two
   names; a third-party program gets no system-folder guess.

**Not shared with `importers/mpp_mpxj.py`.** #746 holds `_absolute_here` / `_java_on_path` there; it was not merged when
this was written, and editing that module here would have collided with it. It merged at 17:38Z (`34fdf5a4`) while this
pull request waited, and the fold was still not made: the coordinator wound POLARIS work down until LODESTAR 2.5.0 ships,
so this pull request finishes only what it already was. The helper's POSIX walk and its Windows refusal are the same algorithm as
#746's (read at `81bef00b`, 2026-12-04; the System32 fallback and `absolute_path_env` are this ADR's additions). Whichever
of #746 / this merges second can fold `_java_on_path` onto `find_program("java")`, alias `_absolute_here` to
`absolute_here` and pass the JVM `absolute_path_env()` — UNVERIFIED as a differential (no test compares them).

## QC-3 — the plan's assumptions, attacked before the first edit (and what fell)

| # | Assumption | Check | Result |
| --- | --- | --- | --- |
| A1 | A bare name handed to `subprocess` reads `PATH`'s relative entries | the table's `sysctl` / `vm_stat` / `pkill` rows | survived |
| A2 | Asking only absolute folders finds the real program past relative ones, in order | `rel:.::/usr/bin:/bin` → `/usr/bin/pkill` (bare `shutil.which`: `rel/pkill`) | survived |
| A3 | `shutil.which` reads an unset `PATH` as `CS_PATH`, then `os.defpath` | 3.13 source, `shutil.py` 1519–1522; executed: `CS_PATH` = `/bin:/usr/bin` | survived |
| A4 | `Path.is_absolute()` refuses `""`, `.`, `rel`, `~/bin` and accepts `/x`, `//x` | executed | survived |
| A5 | The helper runs inside LODESTAR on Python 3.10 | 3.10.20 imports it from the `.pyz`; `test_lodestar_py310.py` 10 passed | survived |
| A6 | A relative install root is a member of the class | executed (`LOCALAPPDATA=appdata`) | confirmed — added |
| A7 | The two named functions are the class | the census | **fell** — nine more sites; and `webbrowser`, which no census of the tool's code sees |
| A8 | `PATH=""` is harmless | executed: `shutil.which` → `None`, `subprocess.run(["planted"])` → RUN | **fell** — a sixth shape, in the tests |
| A9 | The existing tests pass unchanged | three stop-server tests relied on a bare `pkill`/`taskkill` resolving on the machine (the win32-simulated one finds none on Linux) | **fell** — made hermetic (`require_program` patched); the POSIX one now asserts argv[0] is the resolved path |
| A10 | Finding the program is the whole of it | the review's `env sh` wrapper, re-run by the lead | **fell** — what the program inherits is a door too (decision 1, `absolute_path_env`) |
| A11 | On Windows, refusing a relative answer loses nothing a bare name had | `CreateProcess`'s documented search order (read, not executed) | **fell** — the system folder; restored for `taskkill` / `powershell` (decision 6) |
| A12 | Handing a started program NO `PATH` is as safe as an absolute one | glibc 2.39 executed: `env -u PATH env sh` ran the real `sh`; an older C library's default search path beginning with the working folder is recalled, NOT verified | replaced — an explicit absolute default is handed on instead |

## The adversarial review — one independent agent, before the first push

One reviewer got the patch (not the lead's conclusions), worked in its own worktree, and returned six findings, each
with an executed reproduction. The lead re-ran every one acted on (QC-1):

| # | Finding | Lead's re-run | Disposition |
| --- | --- | --- | --- |
| 1 | A started program inherits `.`: an `env sh` wrapper ran a planted `sh` (existed before; not closed by the first fix) | reproduced (`RUN planted-sh ./sh`; with an absolute-only `PATH`, the wrapper ran) | fixed — `absolute_path_env` at every spawn; `test_a_started_program_inherits_no_relative_path_folder` |
| 2 | The regex census missed most spawn forms — including `main`'s own variable-argv `pkill` sweep | the first census's red-first output on `main` listed no `pkill` line | fixed — the AST census, its eighteen-form teeth and `main`'s sweep as a named case |
| 3 | The "runs no planted X" tests only checked the negative: a fix that never ran `gio` passed | reproduced (`gio = find_program("gio") and None` → 37 passed) | fixed — `test_each_program_still_runs_from_an_absolute_folder_past_relative_ones` (every program RUN from the real folder) |
| 4 | Windows: a relative folder holding the name hides the real one; the system-folder reach of a bare name was lost | simulated; the `CreateProcess` part read, not executed | the hiding stated (it is ADR-0556's rule, which the brief named); the system folder restored for `taskkill` / `powershell` (decision 6) |
| 5 | Wordings: "by ASSERTION" (one test fails on a missing attribute), "never the working folder's" (an absolute `PATH` entry naming it is trusted), the Windows paragraph, a drive-less path reads from the drive's root | read | all four corrected; the helper now says what the rule does NOT judge |
| 6 | `monkeypatch.undo()` in a test also undid `conftest.py`'s autouse isolation | read (`_isolate_schedule_cache` shares the test's `monkeypatch`) | fixed — the saved original is re-patched instead |

What held, per the reviewer: every POSIX `PATH` shape it tried (`.`, empty first / middle / last, `rel`, `./bin`, `bin/`,
`~/bin`, `""`) ran nothing planted; LODESTAR's `.pyz` on 3.10.20 with `.` did not run `gio`; `find_program` agreed with
`shutil.which` for 13 real names on the real absolute `PATH`; the unset-`PATH` reading matched 3.10–3.13.

## Verification

* **Red first**, on `main` @ `5b907599` untouched (a separate worktree, only the new test file added):
  `tests/test_program_lookup.py` **46 failed, 25 passed**. The product tests fail by ASSERTION with the planted program
  in the message (`./ollama`, `rel/ollama`, `['RUN gio']`, `['RUN sysctl', 'RUN vm_stat']`, an `ollama serve`
  spawned); the census names every offending line; the helper's tests fail because the module does not exist, and the
  Windows-folder test because `_WINDOWS` does not. The 25 that pass on `main` are the ones that should: five `PATH=""`
  cases where the standard library's own lookup also finds nothing, the PATH-order control, and the nineteen tests of
  the census's own teeth (they judge the instrument, not the product). On the fix: **71 passed**.
* **Mutation** (a scratch worktree; one thing broken at a time): **35 / 35 killed by name** — 27 in the product (the
  walk asking relative folders; POSIX on a bare `shutil.which`; the Windows answer not refused; `CS_PATH` ignored; the
  `defpath` fallback lost; `PATH=""` read as unset; `require_program` returning the bare name; the Ollama finder, the
  `nvidia-smi`, `gio`, `py` and `powershell`/`pwsh` lookups back on the standard library; the Ollama and Windows NVIDIA
  install-root gates off; the `pkill`/`taskkill` sweep, `sysctl`, `vm_stat`, `powershell` and `taskkill`-by-pid bare;
  `gio` never run; the System32 fallback off and its root gate off; the child `PATH` keeping relative folders, handed on
  empty, or unfiltered from the default; `gio` and `ollama serve` started without `absolute_path_env`) and 8 in the
  census (each of its rules switched off). One census mutant was retired as EQUIVALENT: accepting a tuple argv changes
  nothing a reader can miss — a tuple is as visible as a list, and its literal first element is still flagged — so the
  census accepts tuples on purpose. A bare `sysctl` / `vm_stat` / `taskkill` is now killed by the census alone: with
  `absolute_path_env` in place, POSIX `subprocess` searches the `PATH` of the environment it is given, so even a bare
  name would reach only absolute folders there (defence in depth; on Windows `CreateProcess` searches the parent's `PATH`,
  so the census is the guard).
* **LODESTAR**: rebuilt (1,283,603 bytes), `--check` current; `tests/lodestar/` before the re-pin: 1 failed (the member
  oracle, the expected one), 303 passed, 158 skipped; on the final archive `test_lodestar_pyz.py` and
  `test_lodestar_py310.py` (Python 3.10.20) 46 passed.
* **Full gate**, on the code-final tree: ruff, ruff format (1,479 files), mypy --strict (191 source files), bandit and `node --check` exit 0; pytest on the code-final tree as it stood before #746 merged in (v1.0.314; the wheel, the nine installers and `LODESTAR.pyz` rebuilt), measured before the documents were written: 8,376 passed, 520 skipped, 106 xfailed, 4 failed — the two state-document guards (`test_handoff_top_section_pins_the_current_pyproject_version` and DOC-014), red until the work commit wrote the documents, and `tests/reports/test_pdf_export.py`'s `pdfdetach` pair, red identically on `main`'s untouched `5b907599` in this container (2 failed, measured by the lead) and skipped by CI. Parity (`pytest -m parity`): 280 passed, 34 skipped.

## At the landing (2026-12-27, three weeks later, on `main` @ `6e46af4c`)

Written on 2026-12-04 and held back while LODESTAR was built. Before it was landed the claim was run again on `main`:
31 of this pull request's 71 tests were red there, and a stand-in `nvidia-smi` and `ollama` in the folder the tool was
started from were found as `./nvidia-smi` and `./ollama`. What changed since:

- **LODESTAR's half fell away.** LODESTAR 2.5 finds `py`, `powershell`, `pwsh`, `gio` and `xdg-open` by its own
  `mpp_bridge._program_on_path`, the same walk. So decision 3 and the `lodestar/shortcut.py` row of decision 2 are not
  part of what ships. The three tests that plant a `gio`, a `py` and a `powershell` for the shortcut stay, and pass on
  LODESTAR's rule. The census leaves out LODESTAR's three modules that start a program, by name; a new one is seen.
- **One corner of LODESTAR's half stays open**, for a LODESTAR release: `shortcut.py` hands `gio` and PowerShell the
  `PATH` as it is, so a `gio` that is itself a `#!/usr/bin/env sh` wrapper still runs an `sh` from the working folder
  when `PATH` begins with `.`. `lodestar/__main__.py` already hands a clean `PATH` to `xdg-open`.
- The sections above and below describe 2026-12-04 where they speak of LODESTAR's archive or its 55 members.
- **LODESTAR is becoming Marco** (pull request #784, ADR-0597). The test that plants a `gio` asks the program what its
  shortcut is called instead of naming `LODESTAR.desktop`, so it holds before and after the new name.

## The operator's decision of 2026-12-30: the tool's own `PATH` is cleaned once, at startup (v1.0.346, Marco 3.1.1)

The question was open under "Deliberately NOT done": the standard library's `webbrowser` finds its browsers itself. The
operator chose **option (a)**, in POLARIS and in Marco, "so no planted program can be run when the browser opens", and
approved two additions with the plan (`docs/STATE/polaris-split/PLAN.md`, calls 1 and 2).

**Measured first,** on `main` @ `d20db743`, by starting POLARIS itself (`launcher.main()`) in a folder of planted
programs, Python 3.11.18 and 3.13.18, Linux:

| `PATH` | planted programs RUN by one start |
| --- | --- |
| `.:/usr/bin:/bin` | `xdg-settings`, `xdg-open`, `gio`, `x-www-browser`, and on 3.11 `firefox` too |
| `:/usr/bin:/bin`, `/usr/bin:/bin:`, `rel:/usr/bin:/bin` | `xdg-settings`, `xdg-open` (more on some) |
| `""` | `xdg-settings` |
| `/usr/bin:/bin` (control) | none |

1. **`clean_own_path()`** (`program_lookup.py`; Marco's own copy in `lodestar/mpp_bridge.py`, whose archive does not carry
   that module) keeps the folders `PATH` names by an absolute path, in order. It runs at the top of `main()` in
   both programs, before any thread and before anything is started or looked up. So every library follows the rule, and
   so does everything the tool starts: `shortcut.py`'s `gio` and PowerShell too, the corner "At the landing" left open.
2. **`PATH` is never left empty,** because `subprocess` and the shell read `""` as the working folder. With no absolute
   folder left, or no `PATH`, the system's default search path is written. On Windows that is `System32` and the Windows
   folder, not the standard library's `.;C:\bin` (any signed-in user of a default Windows may create `C:\bin`);
   `absolute_path_env` gets the same default. **A changed answer:** with `PATH=""` or only relative folders the system's
   own programs, its Java included, are now found where nothing was.
3. **The notice still names what was passed over.** ADR-0562's "Passed over: PATH (…)" and Marco's twin read `PATH` when a
   schedule is loaded, long after the clean-up, and would have gone silent (executed: `['PATH (., rel)']` before, `[]`
   after). `path_as_written()` gives back what was written, but only while `PATH` is still what the clean-up made of it.
4. **Windows (call 1).** There the working folder is searched BEFORE `PATH`, so (a) alone closes nothing: when
   `os.startfile` fails, `webbrowser` goes on to `firefox` and others by bare name. POLARIS now asks `os.startfile` and
   nothing else, Marco's rule since 2.5. **Given up:** the fallback to another browser, and `BROWSER` on Windows. When the
   opener fails the address is told, on the console or, under the desktop icon, which has none, in a message box.
5. **The start lines (call 2).** The installers' and `packaging/`'s start lines ran `python -c` or `python -m`, which put
   the working folder FIRST on `sys.path`: a planted `webbrowser.py` ran before any code of the tool's (executed). They now
   carry `-P` (Python 3.11, POLARIS's own floor).

**Proved** by `tests/test_browser_door.py`, which starts both programs in a folder of planted ones, on Linux, Windows and
macOS (CI's `lodestar-py310` job; the platform is a branch, and a skip fails the step), POLARIS on 3.11 and 3.13, Marco from
`src` and from the shipped archive, on 3.10 too. On `main`: **38 failed, 4 passed** (three of the four hold the notice,
which was not broken yet; the fourth counts the start lines). Then one part of the fix was broken at a time: **23 of 23 red by name.**

**An independent review** started both programs again with every program name of its machine planted, and got none of them
to run. It broke the TESTS instead: 17 faults of its own, 12 not caught. Four mattered little; the other eight are caught
now, each executed: a kept `~/bin` or `..`, in both copies, and `./bin`; a message box that never opens, or swaps its title and
its text; a notice that names "an empty entry" for `PATH=""`, in both copies. It also found the macOS stand-in for
`osascript` failing at random (it called `cat`, which the clean `PATH` does not hold: Python wrote into a closed pipe);
with a Mac imitated on Linux, 8 of 8 red with the old one and 8 of 8 green with the new.

**Limits, stated:**

- **`BROWSER`.** On Linux and macOS a `BROWSER` that names a program by a relative path (`./x`) is still run: it names a
  program outright, as `SF_JAVA` does, and somebody has to set it. A bare name in it is looked up along the clean `PATH`.
- **Before Python starts.** `Marco.bat`, `marco.sh` and `packaging/`'s `.bat` and `.vbs` find Python by its bare name, and
  `cmd.exe` looks in the current folder first. Whoever can plant a `py.exe` beside `Marco.bat` could replace `Marco.pyz`.
- **`PYTHONPATH`.** `-P` keeps the working folder out of where Python imports from; it does not clean `PYTHONPATH`. One with
  an empty entry or `.` in it (`export PYTHONPATH=$PYTHONPATH:/x`) still names the working folder, and a planted
  `webbrowser.py` there still runs (executed, 3.11 and 3.13). Marco is not affected: its archive drops `PYTHONPATH`. `-E`
  in the start lines would close it, and would also switch off every other `PYTHON…` setting: not done, the operator's call.
- **`python -m schedule_forensics.launcher` typed without `-P`** imports from the working folder. The guides name it with `-P`.
- **The installers' own `-m schedule_forensics.desktop_icon` and `-m pip`** run without `-P`, once, while installing.
- **A folder named by its full path is trusted,** as before, the working folder itself included.
- **On Windows an entry in quotes, or an unexpanded `%NAME%`, is not an absolute path** and is left out. The tool's own
  lookups could not use one before either.

## Deliberately NOT done

- **The standard library's `webbrowser`** (measured above: a planted `xdg-open` RUN at the tool's start) — **decided on
  2026-12-30: option (a), above.** The question as it stood: it looks up
  and caches its browsers itself, by `shutil.which`, and runs some by bare name later — no call site of the tool's
  passes it a program. The fix is a design choice, **the operator's to rule on**: (a) at the two entry points
  (`launcher.py`, `lodestar/__main__.py`) rewrite the tool's own `PATH` once, before any thread, to its absolute
  folders — `absolute_path_env()`'s rule — which would also cover every library the tool calls; (b) the tool opens the
  page itself (`find_program("xdg-open")` / `/usr/bin/open` / `os.startfile`), giving up `webbrowser`'s fallbacks;
  (c) leave it. A follow-up task.
- **The working folder of a started program** — unchanged (the reviewer's "ideally" for finding 1). The rule is about
  where a NAME is read from; a started program that opens a file relative to its working folder is its own business.
- **Windows: walking `PATH` × `PATHEXT` here** (the reviewer's suggestion for finding 4) — not adopted: the brief named
  ADR-0556's Windows rule (keep the standard library's lookup, refuse a relative answer), and asking a folder directly
  reads `PATHEXT` differently from one Python version to the next. The cost is stated under Consequences.
- **`importers/mpp_mpxj.py`** — ADR-0556 / #746 own the Java lookup.
- **`tools/`** — `regenerate_timephased_goldens.py` and `conversion_clock_probe.py` (`java`, `faketime`) are developer
  scripts, not shipped.
- **A folder named by an absolute path but writable by others, or the working folder named in full** — trusted, like
  every absolute folder: the rule is where a name is read from, not who owns the folder (the helper's docstring says so).
- **Telling the operator** (decision 5).

## UNVERIFIED

- **Windows, by execution**: the standard library's working-folder-first answer (`.\name.exe`), `PATHEXT`, the
  absolute-answer rule, and the System32 fallback (decision 6, from `CreateProcess`'s documented search order) are
  read and simulated (four tests), never run; `CreateProcess`'s own search is no longer reached by the tool's spawns
  (every argv[0] is absolute). What would settle it: `pytest tests/test_program_lookup.py` and a planted
  `taskkill.exe` / `powershell.exe` probe on a Windows host, with and without `System32` on `PATH`.
- **macOS**: `_mac_memory`'s lookups were executed on Linux by calling the function directly; macOS's `CS_PATH`
  includes `/usr/sbin`, where its `sysctl` lives — not run on a Mac.
- **The differential with #746's `_java_on_path`** (above).

## Consequences

- A machine whose `ollama`, `nvidia-smi`, `pkill`, `sysctl`, `vm_stat`, `taskkill`, `powershell`, `py`, `pwsh` or
  `gio` is reachable only through a relative `PATH` folder (or `.`, or an empty entry) now gets "not found":
  Ask-the-AI reads `no-binary`, the GPU/RAM read-outs show nothing, quit's Ollama sweep logs the program as not
  found, LODESTAR's shortcut is written without the GNOME trust mark. The fix is to give `PATH` the full folder.
- Every program the tool starts gets a `PATH` of absolute folders only (and `ollama serve` its loopback
  `OLLAMA_HOST` on top, as before): a started program that relied on a relative folder of the tool's `PATH` no longer
  finds it there.
- `PATH=""` now means "no program" for every spawn, as it already did for `shutil.which` (before: the working folder).
  Since 2026-12-30 that holds only for code that runs without `main()`: at startup an empty `PATH` becomes the system's own.
- On Windows, a program of the same name in the working folder, or in a folder `PATH` names by a relative path (since
  2026-12-30 the clean-up at startup takes those out, and the working folder alone is left), hides
  `PATH`'s own from that lookup (the standard library answers with it first; the answer is refused): `taskkill` and
  `powershell` are then found in `System32`; `nvidia-smi` and `ollama` by their install-folder scans; the shortcut
  starts the running interpreter instead of `py -3`; `pwsh` is not found (the shortcut writer still has `powershell`). A drive-less install path (one of the POSIX ones) is read from the root of the working folder's
  drive, and is passed over. UNVERIFIED by execution.
- LODESTAR's archive does not change ("At the landing").
