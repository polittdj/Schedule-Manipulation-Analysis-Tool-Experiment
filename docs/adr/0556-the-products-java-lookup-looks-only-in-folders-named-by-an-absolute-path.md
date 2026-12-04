# ADR-0556 — The product's Java lookup looks only in folders named by an ABSOLUTE path (on Windows, the standard library's own `PATH` lookup aside): on POSIX the seven Windows install folders were seven relative names read from the working folder — a `java.exe` planted under a folder so named was found, preferred over the machine's own Java, judged the operator's own and RUN with the schedule in hand — and so were a relative `JAVA_HOME`, `LOCALAPPDATA`, `tools/jre` and the `.`/empty/relative folders of `PATH`; each is now passed over, and the operator is told which · v1.0.312

**Status:** Accepted · **Date:** 2026-12-04 · **Extends:** ADR-0553 (Java discovery), ADR-0550 (the import-path
hardening lineage) · **Ships:** v1.0.312 (first built as v1.0.308; renumbered when this branch merged `main` @ `676ee840`, which is
v1.0.309 — v1.0.310 and v1.0.311 were held by the open pull requests #748 and #749 — and the wheel and the nine
installers rebuilt from the merged tree; `main` later moved to v1.0.311 (`5b907599`, #749), merged here in turn, and
1.0.312 still holds — the wheel and the nine installers rebuilt again from that merged tree; LODESTAR is not touched —
`importers/mpp_mpxj.py` is not an archive member, `build_lodestar.py --check` holds) · **Source of the finding:**
testimony from the session building LODESTAR's bridge (pull request #738, branch `claude/nice-fermi-vwsjau`),
measured there on `lodestar/mpp_bridge.py`; its fix is #738's. This ADR is the PRODUCT's twin only.

## Context — what was measured on `main` @ `bb33bd23`

On POSIX a backslash is no path separator, so `Path(r"C:\Program Files\Java")` is ONE relative file name, and
`root.is_dir()` / `root.glob("*/bin/java.exe")` read it from the process's working folder. The testimony was
re-measured here, by execution, before any edit — and the whole class beside it counted, one root per fresh
process, with the working folder holding a planted stand-in `java` that records every run of itself
(`scratchpad/probe/census_probe.py`, never committed). "RAN" means run at conversion: the product never asks a
candidate its version, so nothing runs at the probe; one-shot conversion runs it once, a batch twice (as the
`--server` JVM, then as the per-file fallback), the per-file run's arguments carrying the schedule's own path.

| Case | Root | Relative form | `main` @ `bb33bd23` | after |
|---|---|---|---|---|
| W1–W7 | `_WINDOWS_JAVA_ROOTS` (7 constants) | each as written | found under `<cwd>/C:\Program Files\…/jdk-999`, judged the operator's own (owner and mode bits pass for a plant the operator owns), **preferred over `/usr/lib/jvm`'s Java** (the newest version NAME wins), RAN | never looked in; the machine's Java used |
| W3-loses / W3-elsewhere | a `jdk-1` there / the tool started in another folder | — | outranked / not found | never looked in |
| L1–L4 | `LOCALAPPDATA` → `Programs/{Eclipse Adoptium, Microsoft, Java}` | `appdata`, `C:\Users\op\AppData\Local` | RAN | never looked in; named in the reason |
| J1–J4 | `JAVA_HOME` | `jdk` (`bin/java`, `bin/java.exe`), `C:\Program Files\Java\jdk-21`, `.` | RAN | never looked in; named |
| P1–P4 | `PATH` folders | `.`, a leading / trailing empty entry, `bin` | RAN | never looked in (POSIX); named |
| P5 | `PATH` | `C:\jdk\bin` | the `:` splits it into `C` and `\jdk\bin`; a `java` planted at `C/java` was found (the test's form) | never looked in |
| — | `_portable_jre_dir()` (`tools/jre`) | none in fact: it is built from `Path(__file__).resolve()` | a relative one, stood in by a test, was found | gated anyway, against a future edit; held by that test |
| — | `_POSIX_ROOT` (`/`) **on Windows**: the root of whatever drive the tool was started from | — | not executed (no Windows host) | never looked in (simulated) |
| S1, M1 | the pins `SF_JAVA`, `SF_MPXJ_HOME` | `bin/java`, `conv` | read as written, RAN / used | **unchanged, by design** (ADR-0553: a pin is the operator's own statement, read as written) |
| T1 | `TMPDIR` | `tmp-here` | the JVM's private folder made under the working folder | unchanged: not a search root (see "Deliberately NOT done") |
| C0 | control: nothing planted | — | the machine's Java | the same |

`strace -f -e trace=file` of the lookup alone, with `JAVA_HOME=jdk`, `LOCALAPPDATA=appdata`,
`PATH=bin:<absolute>::.` in an empty working folder: **15 of its 37 file calls were on relative names** on `main`
(2 under `JAVA_HOME`, 3 for `PATH`, 3 under `LOCALAPPDATA`, the 7 install folders); **0 of 22** after.

## Decision (`importers/mpp_mpxj.py`)

1. **One gate.** `_absolute_here(place)` is `Path(place).is_absolute()` — pure, in the running platform's own
   flavour, the file system never asked. Every folder searched passes it first: `JAVA_HOME`; each folder of
   `PATH` (POSIX); `tools/jre`; `LOCALAPPDATA\Programs\…`; each of `_WINDOWS_JAVA_ROOTS`; `_POSIX_ROOT` (`/`,
   which on Windows names no drive). Their VALUES are unchanged, and so is `_links_on_the_way` (#738 holds it
   textually identical to the bridge's).
2. **`PATH` on POSIX** (`_java_on_path`): `PATH` is walked here, and only its absolute folders are asked, each for
   its own `java` (`shutil.which(os.path.join(folder, "java"))`), in `PATH`'s order — a relative folder before an
   absolute one hides nothing. An unset `PATH` is read as `shutil.which` reads it: `os.confstr("CS_PATH")` first,
   `os.defpath` where the system has none (its source, Python 3.11.18 and 3.13.18); `PATH=""` finds nothing, as
   there.
3. **`PATH` on Windows**: the standard library's lookup is left as it is (it reads `PATHEXT`, and asking a folder
   directly does that differently in 3.11 and 3.13), and an answer that is not an absolute path is never used.
   There the standard library still LOOKS in the working folder before `PATH` (read in its source; not executed).
4. **The pins are unchanged** — `SF_JAVA`, `SF_MPXJ_HOME` are statements, not searches (ADR-0553).
5. **The operator is told.** When no Java is found, the reason is `_NO_JAVA_REASON` verbatim, followed — only when
   a setting was passed over — by `Passed over: JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA
   (appdata) — each names a folder by a path that is not a full path on this system, which would be read from
   whatever folder the tool was started in. Give the full path.` The probe and the conversion path give the same
   text (the conversion raises the probe's reason). **Where the operator sees it (scoped after review):** the
   upload page's error row keeps only the first 160 characters of the reason's first line (`web/app.py`,
   pre-existing, not changed here) and the naming starts near character 445, so on that page the operator still
   reads the old opening. Surfacing it there is a UI change under the design system: a follow-up task. "Passed over", not "not looked in": on Windows a relative
   `PATH` folder IS looked in by the standard library — only its answer is refused.
6. **`tools/installer/check_deployed_mpp.py`** matches the no-Java reason by prefix: a Java-less runner with a
   relative setting is "no Java here", not "the deployed tool refuses its own converter" (measured: the old
   equality made its `main()` return 1 there).

**Divergence from the bridge, stated so the next reconcile does not count it as a hole on either side.** #738 @
`a50eca76` (WIP, read 2026-12-04) reads a relative `JAVA_HOME`, `PATH` folder or `LOCALAPPDATA` as written, from
the working folder, by design (its module docstring, R10). The product now passes them over: it refuses more.

## QC-3 — the plan's assumptions, attacked before the first edit (and what fell)

| # | Assumption | Attack | Result |
|---|---|---|---|
| A1 | The 7 constants are relative on POSIX, absolute on Windows | `PurePosixPath` / `PureWindowsPath` | held |
| A2 | The product RUNS a plant, as the bridge does | the census | held, differently: never at the probe (no version is asked), at conversion — once, or twice in a batch |
| A3 | The judgment (owner, mode, ACLs) stops a plant | the census | **fell**: a plant the operator owns passes it |
| A4 | A plant wins only where no real Java is | W1–W7 beside `/usr/lib/jvm` | **fell**: `jdk-999` outranked the machine's own Java |
| A5 | `shutil.which` with a folder named in the program behaves alike on 3.11 / 3.13 POSIX | both interpreters | held on POSIX; differs on Windows (`PATHEXT`) — hence decision 3 |
| A6 | An unset `PATH` is `os.defpath` | the twin, run on `main` | **fell**: red on `main` — the standard library reads `CS_PATH` first; code and twin corrected (two cases) |
| A7 | The POSIX walk needs a check that its answer is absolute | mutant M13 | **fell**: an equivalent mutant (an absolute folder gives an absolute answer); removed as dead code |
| A8 | "Not looked in" is true on every platform | Windows' lookup, read | **fell**: it looks; the text says "passed over" |
| A9 | The module's `__file__` is absolute, so `tools/jre` is | QC-3 probe | held, and more: it is built from `Path(__file__).resolve()`, so it is ALWAYS absolute; the gate guards a future edit (a relative one, stood in by a test, was found on `main`) |
| A10 | The batch run's arguments END in the schedule's path | the runs' recorded arguments | **fell**: the last is the output XML; the docstring says "carrying" |

**After the first edit, an adversarial review** (three independent lenses, by execution, in sandboxes; each
finding re-checked by the lead) **refuted five statements of the draft**, all corrected: the naming is not seen
on the upload page (decision 5 scoped); three docstrings ignored Windows' `PATH` lookup (qualified); `tools/jre`
is always absolute (its row and A9 corrected); the kernel watch is blind to 3.13's globbing (its comment says
so; the globbed roots are held by their own tests); "31 red" was 32. It also added a test (two absolute `PATH`
folders, and an empty `PATH`) and pinned the fixture's file modes.

## Verification

- **`tests/importers/test_java_search_roots.py`** (39 tests, house style of `test_import_path_hardening.py`). On
  `main` @ `bb33bd23`: **33 red, 6 green** — green only the class count and the five twins
  (an absolute root still found). Each red for its named reason: the 20 relative roots returned the planted path; `tools/jre` found
  `jre/bin/java`; the plant outranked the machine's Java; the four end-to-end runs (install folder / `PATH` ×
  one-shot / batch) RAN the stand-in; the kernel watch saw 15 relative names; `./java` beat an absolute `PATH`
  folder; the reason was the old text alone; the platform test and the two simulated-Windows tests met no seam;
  and the 39th, added after review (`test_path_is_searched_in_its_order_past_an_absolute_folder_with_no_java`),
  only at its last line — `_passed_over` is not there; its first half, `PATH`'s order, held (all 39 re-run on
  `main` at the close-out). After: **39 green**.
- **Mutation, by name** (sandbox copy, never the tree under measurement): every gate removed in turn (`JAVA_HOME`
  M1, `PATH` back to the bare lookup M2, `tools/jre` M3, install/`LOCALAPPDATA` folders M4, the POSIX scans M5),
  the Windows answer rule (M6), the reason forgetting `LOCALAPPDATA` (M7) or `PATH` (M7b), a folder taken out of
  the tuple (M8), one written without its drive (M9), `os.defpath` read first (M10), the gate refusing everything
  (M11), the bare constant as the probe's reason (M12), the `PATH` walk's folder gate (M14), the walk stopping at its
  first absolute folder (M15), `PATH` walked backwards (M16), the reason naming an empty `PATH` (M17) — **each killed
  by the test that names it** (all re-run at the close-out on a sandbox copy of this tree). M13 (equivalent) became A7.
- Re-aimed: `test_find_java_returns_path_executable_when_on_path` (asks the absolute folder by name). Pinned:
  `test_the_reasons_are_the_ones_the_conversion_path_has_always_raised` (its settings set to full paths; unpinned,
  with `JAVA_HOME=jdk`, it goes red — the pin has teeth).
- The census and `strace` re-run on the fixed tree: the table's "after" column; 0 relative calls.
- The full gate: see the session log entry of this ADR.

## Deliberately NOT done

- **The pins** (`SF_JAVA`, `SF_MPXJ_HOME`) stay read as written (ADR-0553).
- **`TMPDIR`**: not a place a Java or converter is looked for; `tempfile` makes a relative `TMPDIR` absolute once
  and `mkdtemp` creates a NEW folder, mode 0700, so nothing planted beforehand is inside the JVM's private folder
  (read in the standard library's source; not attacked here). ADR-0550 owns where the JVM writes.
- **Windows' own `PATH` lookup** is not rewritten (decision 3).
- **The bridge** (#738) and `_links_on_the_way` are not touched.
- **The same class outside this module** (reported by this session's review, by execution; not re-run by the
  lead): `ai/ollama_process.find_ollama_executable` and `web/system._find_nvidia_smi` take a program from a bare
  `shutil.which`, so a `.` or empty `PATH` entry hands them the working folder's: a follow-up task. And the
  shipped POSIX/macOS launchers start the tool in whatever folder they are run from — the threat model here.

## UNVERIFIED

- **Windows**, by execution: the standard library's working-folder-first lookup, `/` as the working drive's root,
  and the answer rule are read in source and simulated (two tests), never run; the POSIX-only tests skip there.
  What would settle it: `pytest tests/importers/test_java_search_roots.py` and a planted `java.exe` probe on a
  Windows host.
  **The instrument now exists; its Windows runs are not yet recorded (2026-12-04, draft pull request into
  #746's branch).** `tools/java_lookup_census.py` runs every case twice in a fresh process and working folder
  — once with the lookup as it was before this ADR (emulated: the gate says yes, `PATH` is the bare
  `shutil.which`), once as it is — and fails a NEGATIVE case unless the first leg FINDS the plant and the
  second neither finds nor starts it. Measured on POSIX (Python 3.13.18): the emulated leg matched the real
  pre-ADR tree (`676ee840`) on all 24 cases; on that tree the census exits 1 with REGRESSION on all 20
  negative cases, on this one 0 (23 held, 1 info); with real stand-ins every plant RAN before and only the
  three absolute controls after. `.github/workflows/java-lookup-windows.yml` runs it, and this module, on
  `windows-latest` under 3.11 and 3.13 (path-filtered), with two MUTATION steps that must go red by name.
  Until those runs and the operator's own run are recorded here, every Windows claim above stays UNVERIFIED.
- **macOS**: the `/Library/Java/JavaVirtualMachines` scan and its `CS_PATH` — no macOS host.
- **Other POSIX systems' `CS_PATH`**: measured here as `/bin:/usr/bin`, equal to `os.defpath`.
- **#738's bridge**, read at `a50eca76` while still a draft: re-check the divergence at its merge.

## Consequences

- A machine that relied on a relative `JAVA_HOME`, `PATH` folder or `LOCALAPPDATA` now gets "no Java", with each
  passed-over setting named and the fix stated: give the full path.
- On Windows a `java.exe` in the working folder hides `PATH`'s Java from that step (the standard library answers
  with it first; the answer is refused); `JAVA_HOME`, `tools/jre` and the install folders are still searched.
