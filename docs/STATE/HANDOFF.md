# Handoff — 2026-12-04 (b) (pull request #746 brought up to `main` @ `676ee840` (#745, ADR-0557) and then to `main` @ `5b907599` (#749, ADR-0559): ADR-0556 kept, the version renumbered 1.0.308 → 1.0.312 because `main` had moved to 1.0.309, and 1.0.312 held over `main`'s 1.0.311; the wheel and the nine installers rebuilt from each merged tree; the `browser` check's red root-caused to a wait in its test that never waited, and fixed · the product's Java lookup looks only in folders named by an ABSOLUTE path: on POSIX the seven Windows install folders were relative names read from the working folder — a `java.exe` planted under a folder so named was found, preferred over the machine's own Java, judged the operator's own and RUN at conversion; so were a relative `JAVA_HOME`, `LOCALAPPDATA`, `tools/jre` and the `.`/empty/relative folders of `PATH`; each is now passed over, and the operator is told which · ADR-0556 · v1.0.312)

> **A security fix to the schedule import path (the ADR-0550 / ADR-0553 lineage), beside the AUDIT-2026-09-23
> campaign.** The finding is testimony from #738's session (flag F5 in its `NEXT-SESSION.md` at `a50eca76`),
> measured there on LODESTAR's bridge, whose fix is #738's. This session re-measured it on the PRODUCT, by execution,
> on `main` @ `bb33bd23` before any edit, and closed the product's twin red first. Branch
> `claude/friendly-franklin-gxzcls` from `main` @ `bb33bd23` (#744's squash). The campaign's open disclosures are
> carried UNCHANGED in the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md`.

STATUS (current) — branch `claude/friendly-franklin-gxzcls`, draft pull request #746; the merge coordinator (session A172) squash-merges it, at the operator's standing
request of 2026-12-04, once its checks pass on a head up to date with `main`. Highest
ADR on disk **ADR-0559** (`main`'s, #749); this branch's own is **ADR-0556**. Version **1.0.312**; LODESTAR **2.4.0**,
untouched (`importers/mpp_mpxj.py` is not an archive member; `build_lodestar.py --check`: current, 1,275,244 bytes).
Whether any of this is on `main` is read off `main`'s TREE, never off this sentence. QC-1 / QC-2 / QC-3 bind every session.

**Recorded here (read through the API, 2026-12-04 ~12:00Z and ~14:25Z).** #745 (ADR-0557, the XER decoder, v1.0.309) was
squash-merged by the operator at 2026-12-04 09:43:36Z as `676ee840` (parent `bb33bd23`); its tree `a7ec981c` is identical
to its head `bb6483e0`'s. `main`'s CI #2114 (run 47309209942) and installer-smoke #881 (run 47309209943) for `676ee840`:
**success**, every job (`browser` included). #745's own handoff (now the archive's SECOND section, verbatim) already records
#744's merge. **Two sentences of #745's text are wrong, and stay verbatim in the archive** (the rotation's rule): it
calls ADR-0556 "the same defect class in the MS Project XML importer" on branch `claude/kind-dirac-rfs1tm`, and leaves
v1.0.308 to it. ADR-0556 is THIS branch's Java lookup (#746); the MS Project XML twin is **ADR-0558** on #748
(`claude/kind-dirac-rfs1tm`, v1.0.310). The kickoff's copy of that pointer is corrected in place. **#749** (ADR-0559,
the XER path after its adversarial pass, v1.0.311) was squash-merged by the operator at 2026-12-04 12:47:31Z as
`5b907599` (parent `676ee840`); its tree `755f9226` is identical to its head `68715973`'s. `main`'s installer-smoke #883
(run 47337543715) for `5b907599`: **success**; `main`'s CI #2118 (run 47337543717): **success** (completed 2026-12-04
14:13:22Z), every job (9 of 9, `browser` included). #749's own handoff (now the archive's top section, verbatim) records
#745's merge; it names #746 at v1.0.308 — true when written,
1.0.312 since this branch's first merge. Open at this writing: #738 (`claude/nice-fermi-vwsjau`, WIP, LODESTAR 2.5.0,
v1.0.309 on its head `2e995b52`, no ADR of its own), #747 (`claude/modest-bell-r39bw3`, documents only: #744's record and
its three placeholder markers — this branch carries those byte-identical to `main` and does not duplicate the record),
#748 (ADR-0558, v1.0.310), and three opened since 13:30Z: #750 (`claude/magical-gauss-z6xlzq`, a pull request INTO
this branch, based on `81bef00`: ADR-0556 on Windows — the planted-java census and a path-filtered `windows-latest` job;
v1.0.312, this branch's), #751 (`claude/upbeat-darwin-7d69b9`: the upload page names the settings the Java lookup passed
over; ADR-0560 in its title, no ADR file on its head `c4bdefdd` yet; v1.0.313; "merge after #746") and #752
(`claude/serene-lamport-pkqsnp`: the documented `node --check` gate; an ADR-0560 file; v1.0.311) — #751 and #752 both
name ADR-0560, so one of them must renumber.

## This session — the merges (2026-12-04 (b))

* **The second: `git merge origin/main` @ `5b907599`** (#749), a merge commit on top of `81bef00` (no rebase, no
  force-push, `81bef00` not amended). Conflicts: the same set — the four state documents, `pyproject.toml` and the nine
  installers. Code merged clean — `main` changed `.githooks/pre-commit`, `importers/loader.py`, `importers/xer.py`,
  `web/app.py` and three test modules, this branch none of them. `HANDOFF-ARCHIVE.md` merged clean (byte-identical on
  both sides: #745's section once); #749's section then moved to its top, verbatim, demoted. The kickoff: #749's
  section verbatim, this branch's right below it, renumbered "seventeenth" (#749's is the sixteenth). LESSONS: this
  branch's two entries above #749's; SESSION-LOG: #749's entry, then this branch's two — every line of both parents kept
  (multiset line containment against `5b907599` and `81bef00` for SESSION-LOG, LESSONS and the archive: 0 missing).
  **The numbers:** ADR-0556 is still free elsewhere (`main` holds 0557 and 0559, #748 0558); **1.0.312 holds** —
  `main` is 1.0.311, #748 holds 1.0.310, #751 1.0.313, and of the 24 remote branches (read through the API) only this
  one and #750's — a pull request INTO this branch — hold 1.0.312.
  **Rebuilt from this merged tree, once:** the wheel (2,184,249 bytes; its 282 packaged `schedule_forensics/` files
  byte-identical to `src/`) and the nine installers, through the same scratch alternate and `SF_MPXJ_REF` (the pin's
  `tools/mpxj` tree `ce261eff` equals both parents'); `.git/shallow` unchanged (md5 `0f288192…` before and after).
* **The first: `git merge origin/main` @ `676ee840`** (a merge commit; no rebase, no force-push). Conflicts: the four state documents,
  `pyproject.toml` and the nine installers. Code merged clean — `main` changed `importers/xer.py` and its new test, this
  branch `importers/mpp_mpxj.py`, its tests and `tools/installer/check_deployed_mpp.py`; no file is touched by both.
  `HANDOFF-ARCHIVE.md` merged clean (both sides had moved the same 2026-12-03 section into it); `main`'s 2026-12-04
  section then moved to its top, verbatim, demoted.
* **The numbers.** ADR-0556 is kept: `main` holds no 0556 and no open pull request uses it. **The version could not
  stay 1.0.308**, although `676ee840` did not take it: it took 1.0.309, so 1.0.308 would move `main`'s version BACKWARDS
  when this merges. 1.0.310 and 1.0.311 are #748's and #749's, so this is **1.0.312** — `pyproject.toml`, ADR-0556's
  title and "Ships" line, this handoff and the kickoff; the earlier SESSION-LOG entry keeps its 1.0.308 as history.
* **Rebuilt from the first merged tree, once:** the wheel (2,180,309 bytes; its 282 packaged
  `schedule_forensics/` files byte-identical to `src/`) and the nine installers. The MPXJ pin `163d1942…` was fetched into
  a SCRATCH bare repository (`--depth=1 --filter=blob:none`, a promisor remote) and reached through
  `GIT_ALTERNATE_OBJECT_DIRECTORIES` with `SF_MPXJ_REF`; its `tools/mpxj` tree `ce261eff` equals the merged tree's; the
  clone's `.git/shallow` unchanged (md5 `0f288192…` before and after).
* **The `browser (measured-box proof)` red on `c21d2231`** (run 47298078866, one of 804:
  `tests/web/test_launch_audio_chromium.py:231`, `#humMute` read `aria-pressed=false`) **was a wait in the test that
  never waited.** The page is already at `/` when the upload is answered `{"redirect": "/"}`, and Playwright's
  `wait_for_url` returns at once when the URL already matches (`Frame.wait_for_url` in 1.65.3, CI's version, read in its
  source), so the read raced the redirect: measured in a scratch probe, 4 of 4 reads landed on the OLD page
  (`readyState` complete, a pass that proved nothing), and with a slow runner (0.8 s) and the new page's
  `launch_audio.js` held 1.0 s, 4 of 4 landed on the NEW page while `loading`, before `wire()` restores the choice at
  `DOMContentLoaded` — "false", CI's red. **Fix (test only):** a marker on the old window, the fulfil inside
  `page.expect_navigation(url=…, wait_until="load")` (the house idiom of eight other browser test modules), and an assertion
  that the marker is gone before the read. Same induction: 4 of 4 on the new page, "true". The fix's wait reverted
  (mutant): red by name 3 of 3 (`assert 1 is None` — the read was the old page's); fixed: 3 of 3 green; the module 6
  passed (scratch venv, Playwright 1.65.3, the vendored Chromium). The class: `wait_for_url` appears 4 times in
  `tests/`; the other 3 wait for a URL the page is not on yet. Not the product: the choice persists; the new page
  shows it from `DOMContentLoaded`, as designed. `main` carries the same test; this fixes it there on merge.
* **The gate on the merged tree** (`5b907599` merged; Python 3.13.18): `ruff check .` 0 (all checks passed; ruff 0.16.10 and 0.16.9 alike) · `ruff format --check .` 0 (1478 files) · `python -m mypy src/` 0 (190 source files) · `bandit -q -r src` 0 · `node --check` one file at a time 0 (69 files, 0 failed) · `python -m pytest -q -p no:cacheprovider` on the merged code with the wheel and the installers rebuilt, measured before these documents were final: 1 — 8,332 passed, 534 skipped, 106 xfailed, 2 failed: `tests/reports/test_pdf_export.py`'s two `pdfdetach` tests (this container's `/usr/local/bin/pdfdetach` is a shell stand-in that quotes `-list` names and refuses `-saveall`; neither side of this merge touches `reports/`); skips: playwright 514, no Python 3.10 11, the MPXJ pin's tree leg 3 (`tests/installer` with the pin reachable through the scratch alternate: 75 passed, 0 skipped), by design 6 · `python -m pytest -m parity` 0 — 280 passed, 34 skipped (playwright) · `tests/web/test_launch_audio_chromium.py` 6 passed (Playwright 1.65.3, the vendored Chromium) · `build_lodestar.py --check` current (1,275,244 bytes). On the final tree (these documents in place): `ruff check .` and `ruff format --check .` 0; the state-document, standing-rule, audit, guard, installer and LODESTAR tests 903 passed, 165 skipped (playwright 150, no Python 3.10 10, the MPXJ pin's tree leg 3, by design 2), 104 xfailed, 0 failed; `pytest --collect-only` 8,940 collected.

## What landed (ADR-0556; `importers/mpp_mpxj.py`, one tool, tests)

* **One gate.** `_absolute_here(place)` is `Path(place).is_absolute()` — pure, in the running platform's own flavour,
  the file system never asked. Every folder searched passes it first: `JAVA_HOME`; each folder of `PATH` (POSIX);
  `tools/jre`; `LOCALAPPDATA\Programs\…`; each of the seven `_WINDOWS_JAVA_ROOTS`; `_POSIX_ROOT` (`/`, which on
  Windows names no drive). Their VALUES are unchanged, and so is `_links_on_the_way` (#738 holds it textually
  identical to the bridge's).
* **`PATH` on POSIX** (`_java_on_path`) is walked here: only its absolute folders are asked, each for its own `java`,
  in `PATH`'s order — a relative folder before an absolute one hides nothing. An unset `PATH` is read as
  `shutil.which` reads it: `os.confstr("CS_PATH")` first, `os.defpath` where the system has none (its source, Python
  3.11.18 and 3.13.18); `PATH=""` finds nothing.
* **`PATH` on Windows**: the standard library's lookup is left as it is (it reads `PATHEXT`, and asking a folder
  directly does that differently in 3.11 and 3.13); an answer that is not an absolute path is never used. There the
  standard library still LOOKS in the working folder first (read in its source; not executed).
* **The pins are unchanged** — `SF_JAVA` and `SF_MPXJ_HOME` are statements, read as written (ADR-0553).
* **The operator is told.** With no Java found, the reason is `_NO_JAVA_REASON` verbatim, followed — only when a setting
  was passed over — by "Passed over: JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata) — each
  names a folder by a path that is not a full path on this system, which would be read from whatever folder the tool
  was started in. Give the full path." The probe and the conversion give the same text. "Passed over", not "not
  looked in": on Windows a relative `PATH` folder IS looked in by the standard library; only its answer is refused.
* **`tools/installer/check_deployed_mpp.py`** matches the no-Java reason by prefix: a Java-less runner with a relative
  setting is "no Java here", not "the deployed tool refuses its own converter" (measured: the old equality made its
  `main()` return 1 there).
* **Tests.** New: `tests/importers/test_java_search_roots.py`, 39 tests. Re-aimed:
  `tests/importers/test_coverage_importers.py::test_find_java_returns_path_executable_when_on_path` (asks the absolute
  folder by name). Pinned: the environment of
  `tests/importers/test_mpp_capability_probe.py::test_the_reasons_are_the_ones_the_conversion_path_has_always_raised`
  (its settings set to full paths; unpinned, with `JAVA_HOME=jdk`, it goes red — the pin has teeth).
* **v1.0.312** (first built as v1.0.308; renumbered at the first merge above and held at the second, the wheel and
  the nine installers rebuilt from each merged tree). LODESTAR not touched.

## Measured (on `main` @ `bb33bd23`, before any edit; ADR-0556's table has every case)

* **The census.** One root per fresh process; the working folder held a planted stand-in `java` that records every run
  of itself (a scratch probe, never committed). The product never asks a candidate its version, so nothing runs at
  the probe; "RAN" means run at conversion — once one-shot, twice in a batch (the `--server` JVM, then the per-file
  fallback, whose arguments carry the schedule's own path).
  * **W1–W7**, the seven `_WINDOWS_JAVA_ROOTS` (relative names on POSIX): found under
    `<cwd>/C:\Program Files\…/jdk-999`, judged the operator's own (owner and mode bits pass for a plant the operator
    owns), **preferred over `/usr/lib/jvm`'s Java** (the newest version NAME wins), RAN. A `jdk-1` there was
    outranked; started in another folder, not found.
  * **L1–L4** (`LOCALAPPDATA` → `Programs/{Eclipse Adoptium, Microsoft, Java}`), **J1–J4** (`JAVA_HOME` as `jdk` with
    `bin/java` or `bin/java.exe`, `C:\Program Files\Java\jdk-21`, `.`), **P1–P4** (`PATH` folders `.`, a leading /
    trailing empty entry, `bin`): RAN. **P5** `C:\jdk\bin`: the `:` splits it into `C` and `\jdk\bin`; a `java` at
    `C/java` was found (the test's form). A relative `tools/jre`: found (test). `/` on Windows (the root of whatever
    drive the tool was started from): not executed (no Windows host).
  * **After:** never looked in; the machine's Java used; the control C0 (nothing planted) unchanged. The pins S1 / M1
    still read as written, by design; `TMPDIR` (T1) observed, not changed.
* **`strace -f -e trace=file`** of the lookup alone (`JAVA_HOME=jdk`, `LOCALAPPDATA=appdata`,
  `PATH=bin:<absolute>::.`, an empty working folder): **15 of its 37 file calls were on relative names** on `main`
  (2 under `JAVA_HOME`, 3 for `PATH`, 3 under `LOCALAPPDATA`, the 7 install folders); **0 of 22** after.

## Verified

* **Red first.** `tests/importers/test_java_search_roots.py` on `main` @ `bb33bd23`: **33 red, 6 green** — green
  only the class count and the five twins (an absolute root still found); each red for its named reason, the 39th
  (added after review) only at its last line (`_passed_over` is not there; its first half, `PATH`'s order, held).
  After: **39 green**. Re-run at the close-out on this working tree, with the re-aimed and the pinned
  test: 41 passed.
* **Mutation, by name** (a sandbox copy, never the tree under measurement): M1–M12 and M14–M17 — every gate removed in
  turn, the Windows answer rule, the reason forgetting `LOCALAPPDATA` or `PATH`, a folder taken out of the tuple or
  written without its drive, `os.defpath` read first, the gate refusing everything, the bare constant as the probe's
  reason, the `PATH` walk's folder gate, the walk stopping at its first absolute folder, `PATH` walked backwards, the
  reason naming an empty `PATH` — **each killed by the test that names it** (all re-run at the close-out on a sandbox
  copy of this tree). M13 was equivalent and became QC-3's A7 (below).
* The census and `strace` re-run on the fixed tree: ADR-0556's "after" column; 0 relative calls.
* The close-out's own checks: `build_lodestar.py --check` current (1,275,244 bytes); `tests/test_state_docs.py` +
  `tests/installer` 77 passed, 3 skipped (the MPXJ pin's tree-equality leg: the pin is not in this shallow clone),
  80 passed with the pin reachable through the scratch alternate; the state-document guards red by name on the
  pre-rotation documents (3 of 5) and green after; DOC-014 red on the kickoff's old closing line, green on the new.
* The first close-out's gate, on its pre-merge tree, is in SESSION-LOG's ADR-0556 entry; the first merged tree's in its
  "(b)" entry; the current merged tree's is above.

## QC-3 — the plan's assumptions, attacked before the first edit (ADR-0556 has all ten)

* **Fell:** A3 "the judgment (owner, mode, ACLs) stops a plant" — a plant the operator owns passes it · A4 "a plant
  wins only where no real Java is" — `jdk-999` outranked the machine's own Java · A6 "an unset `PATH` is
  `os.defpath`" — the twin was red on `main`: the standard library reads `CS_PATH` first; code and twin corrected ·
  A7 "the POSIX walk needs a check that its answer is absolute" — an equivalent mutant (M13); removed as dead code ·
  A8 "'not looked in' is true on every platform" — Windows' lookup looks; the text says "passed over" · A10 "the
  batch run's arguments END in the schedule's path" — the last is the output XML; the docstring says "carrying".
* **Held:** A1 (the constants are relative on POSIX, absolute on Windows), A2 (the product RUNS a plant — at
  conversion, never at the probe), A5 (`shutil.which` with a named folder alike on 3.11 / 3.13 POSIX; it differs
  on Windows, `PATHEXT` — hence decision 3), A9 (`__file__` is absolute in normal use; `tools/jre` gated anyway).

## ADR-0556 executed on Windows — pull request #750, opened into this branch (session A171A-A-B, 2026-12-04)

* **What #750 adds:** `tools/java_lookup_census.py` — ADR-0556's census as a permanent instrument: every case twice,
  the lookup as before the ADR (emulated) and as it is; a negative case holds only if the first leg FINDS the plant and
  the second neither finds nor starts it; safe by default (on Windows: empty files in temp folders, every start
  intercepted). `.github/workflows/java-lookup-windows.yml` — `windows-latest`, 3.11 and 3.13, path-filtered to the
  lookup, its tests, the census and itself (checks `java lookup on Windows (3.11)` / `(3.13)`), with two MUTATION
  steps that must go red by name. The session-close and steward skills name the two checks.
* **Measured on Windows** (Windows Server 2025 10.0.26100, Python 3.11.9 and 3.13.17; run 47345417407 at `a5db2eeb`,
  nine of nine steps green on both; run 47355013320 green again at the merge head `7a8d3a94`): this module 4 passed,
  35 skipped; the census 18 held + 2 info (the operator's mode) and 27 held + 2 info (disposable: planted under the
  seven install folders and at the drive root, real stand-ins compiled by `csc.exe`). `shutil.which("java")` answered
  `.\java.EXE` from the working folder — found and RAN before the ADR, refused now; a working-folder `java.exe` hides
  an absolute `PATH` Java at that step, as the ADR says; started on C:, `/` is `C:\` — a plant at `C:\usr\lib\jvm`
  RAN before and is never looked in now; started on D:, out of reach; the seven install folders are absolute there and
  kept; `C:jdk`, `\…\jdk`, `C:appdata`, `\…\appdata` are passed over. ADR-0556's "Executed on Windows" has every case.
* **Red, root-caused, fixed:** the first Windows run (`078b5cc1`) was red on `test_on_windows_the_posix_scans_start_nowhere`
  — the test took `tmp_path` for a driveless root (true on POSIX, `C:\…` on Windows); fixed in `a5db2eeb` to execute
  the claim on Windows with `tmp_path` written without its drive; no skip added.
* **Gate (this container, Python 3.13.18):** ruff, ruff format, mypy (190 source files), bandit: 0, at `078b5cc1` and
  at `7a8d3a94`. Full suite at `078b5cc1`: 7,925 passed, 2 failed, 534 skipped, 104 xfailed — the two are the
  `pdfdetach` pair in `tests/reports/test_pdf_export.py`, red identically on the untouched base `81bef00b` (this
  container's `pdfdetach` is a list-only wrapper). At `7a8d3a94`: guards, audit, state documents, standing rules and
  importers 1,509 passed, 0 failed.
* **Open:** the operator's own Windows run (PowerShell: this module and the census's safe mode) — not run yet (steps posted to the operator 2026-12-04 ~13:30Z).
  `_java_on_path`'s docstring still says "UNVERIFIED by execution: no Windows host" (stale; it waits for the next wheel
  rebuild). Merges: session A172 merges every pull request (the operator's ruling, 2026-12-04); A172 merges #746 to `main`
  first (its message, 15:38Z), and #750 then targets `main`, takes `main` in and goes after it.

## Deliberately NOT done, UNVERIFIED, next

* **NOT done (ADR-0556):** the pins (`SF_JAVA`, `SF_MPXJ_HOME`) stay read as written (ADR-0553); **`TMPDIR`** is no
  place a Java or converter is looked for — observed, not changed (`tempfile` makes a relative `TMPDIR` absolute once
  and `mkdtemp` makes a NEW 0700 folder; read in the standard library's source, not attacked; ADR-0550 owns where the
  JVM writes); Windows' own `PATH` lookup is not rewritten; the bridge (#738) and `_links_on_the_way` are not touched.
* **A stated divergence, not a hole on either side:** #738 @ `a50eca76` (WIP) reads a relative `JAVA_HOME`, `PATH`
  folder or `LOCALAPPDATA` as written, from the working folder, by design (its module docstring, R10); the product
  now passes them over — it refuses more. Re-check it when #738 merges.
* **UNVERIFIED:** **Windows** — executed by #750 (above): the working-folder-first lookup, `/` as the working
  drive's root, the answer rule and the seven install folders; not run there: Python 3.12, a share or `subst` drive.
  **macOS** — the `/Library/Java/JavaVirtualMachines` scan and its `CS_PATH` (no macOS host). **Other POSIX
  systems' `CS_PATH`** — measured here as `/bin:/usr/bin`, equal to `os.defpath`. **#738's bridge** — read at
  `a50eca76` while still a draft.
* **What operators see:** a machine that relied on a relative `JAVA_HOME`, `PATH` folder or `LOCALAPPDATA` now gets
  "no Java", each passed-over setting named and the fix stated ("Give the full path"). On Windows a `java.exe` in the
  working folder hides `PATH`'s Java from that step (the standard library answers with it first; the answer is
  refused); `JAVA_HOME`, `tools/jre` and the install folders are still searched.
* **Traps paid:** an oracle written from memory of the standard library (an unset `PATH` is `os.defpath`) was red on
  `main` — read the standard library's source before writing a twin of it · a redundant second check (the answer
  check behind the folder gate) made a gate mutant invisible to every outcome test; only the kernel watch saw it —
  remove provably dead defensive code so every line can fail a test · a sentence the operator reads must be true on
  Windows, the platform the operator runs, not only on the one the tests run on.
* **Next:** the merge coordinator merges #746 once its checks pass (#747 merged first, as `a4ac3e56`).
  **Windows:** verified by #750 on `windows-latest` (above); the operator's own run is recorded there.
  **When #738 merges,** reconcile the bridge's divergence above. **Whichever of #746 / #748 merges later**
  (#749 merged as `5b907599`) merges `main` again, re-checks its numbers against the other's and rebuilds the wheel
  and the nine installers. Then the campaign's queue, as the archived 2026-10-01 handoff and `docs/STATE/AUDIT-2026-09-23.md` hold it.
* **Next — follow-ups, queued as separate tasks (not in this pull request):** (a) surface ADR-0556's "Passed over:"
  naming on the upload page, whose error row keeps 160 characters (`web/app.py`; a UI change under
  `docs/DESIGN-SYSTEM.md`); (b) the same class outside the module: `ai/ollama_process.find_ollama_executable` and
  `web/system._find_nvidia_smi` use a bare `shutil.which`, so a `.` or empty `PATH` entry hands them the working folder's
  program (reported by review; re-verify first); (c) run `tests/importers/test_java_search_roots.py` on a Windows host;
  (d) CLAUDE.md's gate line `node --check …/*.js` checks only the FIRST file (measured here: a valid first file and a
  broken second, `node --check a.js b.js` exits 0; the broken one alone exits 1) — loop over the files. Since queued,
  (a) is #751, (c) is #750 (into this branch) and (d) is #752, all open; (b) has no pull request.

# (prior) handoffs — archived

> The earlier handoff sections now live in **[HANDOFF-ARCHIVE.md](HANDOFF-ARCHIVE.md)** (newest-first,
> verbatim), and the full append-only per-session history is in **[SESSION-LOG.md](SESSION-LOG.md)**.
> Per ADR-0246 this file keeps ONLY the current STATUS section above, so the entire live handoff is
> small enough to read in full in one pass every session (and the SessionStart hook auto-injects it). When you
> write the next handoff, MOVE the current section to the top of `HANDOFF-ARCHIVE.md` (demote its
> heading to `(prior) Handoff`) and REPLACE the section above — do not stack another archived heading
> here. This single pointer is intentionally the only such heading in the file; the size guard enforces
> that.
