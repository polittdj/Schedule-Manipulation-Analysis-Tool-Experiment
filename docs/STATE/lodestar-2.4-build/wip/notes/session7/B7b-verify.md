# B7b-verify — independent verification of commit b2397474 (LODESTAR .mpp bridge: absolute-only Java lookup)

Started 2026-12-04 18:22Z (read from `date -u`). No predecessor notes existed: this is a fresh start.
Checkout (read/run only): /tmp/claude-0/s/145695053445/scratchpad/build/wt/B7b-verify, detached at 0fa9be0a (contains b2397474).
Scratch: /tmp/claude-0/s/145695053445/scratchpad/build/scratch/B7b-verify/

## Status log (append as I go)
- 18:22Z read COMMON-S7.md + brief. Worktree clean, HEAD 0fa9be0a. Next: read mpp_bridge.py whole, its tests, the builder notes, rv746.md, product mpp_mpxj.py, ADR-0556.
- by 18:28Z (date -u) READ (whole): mpp_bridge.py @0fa9be0a (1,609 lines), commit diff of bridge + tests, product importers/mpp_mpxj.py, ADR-0556, builder notes B7b.md, rv746.md, the B7b tests + fixtures (Machine/Spy/fake java), G22 twins.
- Facts pinned by `git rev-parse <c>:src/schedule_forensics/lodestar/mpp_bridge.py`: 1b59ed73 = 8cb974d7 (parent of b2397474) = blob 1026f861 (PRISTINE); b2397474 = 0fa9be0a = HEAD = worktree file = blob 037b5260 (TREE). Product blob at HEAD = #746 on main (34fdf5a4) = 14b9d5ac.
- Host: root uid 0, Python 3.13.18 (default), real 3.10.20 at /root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10, OpenJDK 21.0.13.1 at /usr/bin/java -> /usr/lib/jvm/java-21-openjdk-amd64, strace present and working. Host env: JAVA_HOME=/usr/lib/jvm/java-21-openjdk-amd64 (absolute), PATH all absolute, _JAVA_OPTIONS set (no java.io.tmpdir).
- Import proof: `cd $W; PYTHONPATH=$W/src python -c "import schedule_forensics as s; print(s.__file__)"` -> $W/src/schedule_forensics/__init__.py (inside the worktree). src also imports under real 3.10 (std-lib only: 5 modules).
- Scratch trees: $S/trees/tree/src (cp of wt src; bridge blob 037b5260) and $S/trees/pristine/src (same + bridge from `git show 1b59ed73:`; blob 1026f861).

## 1. Planted-java harness (brief item 1) — scripts $S/harness/run_cases.py + child.py; ONE fresh folder set + ONE fresh process per case
Oracle 1 = each stand-in's own run record (runs.log, appended by the #!/bin/sh stand-in itself with $0, args, cwd). 64 cases:
2 controls, 46 "relative" (the brief's list + ~, trailing separators, Windows-style, .., whitespace/quotes, all-three, a relative entry
before the real java's folder), 10 "allowed" (FULL paths that lead into the working folder), 6 pins.
Mode B = child points mpp_bridge._POSIX_ROOT at an empty absolute folder (so the refusal text is seen) and also calls convert();
mode A = module untouched (the machine's /usr/lib/jvm visible). LODESTAR_MPXJ pinned to an absolute fake converter in both trees.
- 18:30Z `python run_cases.py tree 313 B`  -> "== tree-py313-B: 64 cases; RELATIVE cases in which a plant RAN: 0" (log $S/harness/log-tree-313-B.txt)
- 18:30Z `python run_cases.py pristine 313 B` -> "== pristine-py313-B: 64 cases; RELATIVE cases in which a plant RAN: 39" (log-pristine-313-B.txt):
  the builder's 6 (R01 PATH=., R02 empty first, R03 empty last, R05 PATH=bin, R09 JAVA_HOME=jdk, R10 JAVA_HOME=.) all RAN (2x -version, 1x CONVERT
  = run with the schedule in hand) and were RETURNED as cap.java; plus empty-middle, ./bin, PATH=':', ~ forms, trailing separators,
  Windows-style (C:\jdk\bin -> ./C/java ran), .., ' ', '"bin"', ' <full>' (leading space), simulated CS_PATH with relative entries, and
  R23 (PATH=.:bin:/usr/bin — the plant beat the machine's real Java).
- Not reachable on either tree (0 runs both): PATH unset (CS_PATH=/bin:/usr/bin here), PATH='', JAVA_HOME='', relative LOCALAPPDATA x3,
  the 7 install-folder names planted in wd, ProgramFiles* env (never read), wd/usr/lib/jvm, wd/jre, wd/tools/jre, wd/mpxj.
- "allowed" on the TREE (stated rule: a full path is the operator's statement): A01 PATH=<wd full> -> wd/java RUN + USED; A02/A03 likewise;
  A04 symlink in an absolute PATH folder -> <wd>/java: RUN + USED (cap.java = the plant's real path); A05 relative link target: same;
  A06 PATH=<full-path link to wd>: same; A07 /proc/self/cwd (PATH and JAVA_HOME): RUN + USED; A08 <E1>/../wd: RUN + USED; A09 JAVA_HOME
  whose bin/java links into wd: RUN + USED. Same on pristine. => the claim holds for RELATIVE settings only; full-path aliases of the
  working folder still run a plant (documented in the module docstring: "/proc/self/cwd", "the working folder's own full path").
- pins on the TREE: P01 LODESTAR_JAVA=java, P02 SF_JAVA=./java, P03 LODESTAR_JAVA=jdk (folder form), P04 SF_JAVA=bin/java: plant RUN + USED
  (as written, ADR-0553) — identical on pristine. P05 LODESTAR_MPXJ=conv -> mpxj=<wd>/conv used. P06 SF_MPXJ_HOME=./conv + JAVA_HOME=jdk:
  tree keeps the converter pin and passes JAVA_HOME over ("Passed over: JAVA_HOME (jdk)"), pristine RAN wd/jdk/bin/java.
- 18:31Z-18:34Z (date -u at each run) the rest of the matrix, same 64 cases, summary lines:
  `run_cases.py tree 313 A` -> RELATIVE ... RAN: 0 (machine's /usr/lib/jvm Java chosen in every relative case);  `pristine 313 A` -> 39
  `run_cases.py tree 310 B` -> 0;  `pristine 310 B` -> 39;  `tree 310 A` -> 0;  `pristine 310 A` -> 39   (real CPython 3.10.20)
- Oracle 2, strace (`strace -f -y -s 4096 -e trace=%file,getcwd`, markers os.stat('/B7BV-MARK-BEGIN|END') around capability();
  parser $S/harness/reparse_strace.py, relative names resolved through strace -y's AT_FDCWD<folder> decoration, so the JVM's own
  `.hotspotrc` in ITS private folder is not miscounted — my first parser did miscount it: 5 false hits in the real-Java cases, fixed):
  TREE py3.13 (tree-py313-B-strace), the 46 relative cases: stand-in runs 0 | execve of any program under the case folder 0 |
  file calls naming the working folder or anything in it between the markers 0 | getcwd by LODESTAR 2 (R07, R23: tempfile's own
  candidate list, the call right before mkdtemp of the version question's private folder — not the lookup).
  TREE py3.10 (tree-py310-B-strace): identical numbers (0 / 0 / 0 / 2).
  PRISTINE py3.13: 117 stand-in runs = 117 execve under the case folder | 866 file calls on the working folder | 79 getcwd.
  The two oracles agree in every one of the 64 cases on each tree ("stand-ins' own count != strace's execve count: none").
  => the strace watch is NOT blind here (it sees absolute names under <wd> too, which is what the builder's P7 worried about).
- Unpinned, REAL layout (no pin at all; PYTHONPATH=$W/src so the checkout's tools/mpxj is found; env -i with PATH='.:bin::<E1>'
  JAVA_HOME=jdk LOCALAPPDATA=appdata; wd holds ./java ./bin/java ./jdk/bin/java): py3.13 and py3.10 both ->
  available True, java=/usr/lib/jvm/java-21-openjdk-amd64/bin/java, mpxj=$W/tools/mpxj, stand-in runs 0.
ITEM 1 VERDICT: NOT REFUTED. 0 runs of a plant in every relative case on the tree (2 oracles, 2 Pythons, 2 modes); pristine: the builder's
6 RAN (and 33 more of the same class).

## 2. The Windows branch (brief item 2) — READ, then SIMULATED; nothing here is a Windows run
READ line by line against the product (ADR-0556), aid: $S/windows/twin_text.py (ast.unparse, docstrings stripped, helper renamed):
- `_full` body == product `_absolute_here` body: IDENTICAL (`Path(place).is_absolute()`).
- `_java_on_path`: identical but ONE line — bridge `except (AttributeError, ValueError, OSError)` vs product `(AttributeError, ValueError)`
  (builder's d5; POSIX-only branch; the Windows branch `found = shutil.which("java"); return found if found and _full(found) else None` is the same text).
- `_passed_over`: same logic (PATH read once into a local; names differ only).
- gates in the walk: JAVA_HOME (`if java_home and _full(java_home)`) = product; install/LOCALAPPDATA roots (`_full(root) and isdir`) = product;
  `_full(_POSIX_ROOT)` = product. DIFFERENCES, all stated by the builder: the portable jre folders are NOT gated in the bridge (product gates
  `_absolute_here(portable)`); the bridge names the settings on EVERY unpinned refusal (product: only on "no Java"); bridge makes JAVA_HOME
  absolute with os.path.abspath (lexical) before reading it, product reads it as written.
SIMULATED (a) `_full`'s rule: $S/windows/full_rule.py on real 3.13.18 and real 3.10.20 — PureWindowsPath.is_absolute() vs an INDEPENDENT
  3-line statement of Windows' "fully qualified" rule over 258 generated forms: 3.10 -> 0 differ; 3.13 -> 10 differ, all `1:\...` (a DIGIT
  "drive": pathlib 3.13 says absolute, no such drive exists — irrelevant). `C:java` False, `\java` False, `/java` False, `/` False,
  UNC True, `C:/jdk/bin/java.exe` True, `C:` False on both. ntpath.isabs differs from pathlib on 40 forms under 3.10 (`\java`, `/`, `\Users\x`
  -> True) and on 0 under 3.13: the docstring's reason for not using os.path.isabs is TRUE (executed).
SIMULATED (b) fresh process made to look like Windows BEFORE pathlib/shutil/ntpath/the bridge are imported: $S/windows/fake_nt.py
  (os.name='nt', sys.platform='win32', os.path=ntpath with its pure-Python fallbacks, os.pathsep=';', an empty stub `nt`, a stub
  `_winapi.NeedCurrentDirectoryForExePath` written from Microsoft's stated rule, os.confstr removed; FILE SYSTEM = Linux, each Windows path one
  flat literal file name). The bridge then takes its Windows path NATIVELY: module._WINDOWS True, module.Path -> WindowsPath,
  _foreign_writer -> "" , _full('/') False, _full(_POSIX_ROOT) False, all 7 _WINDOWS_JAVA_ROOTS full. Real `shutil.which` Windows branch runs.
  18:38Z results, tree, identical on 3.13 and 3.10 except W12 (logs $S/windows/fake-nt-*.jsonl, printer show.py):
  W01 java.EXE in the working folder + PATH=C:\jdk\bin: which -> '.\java.EXE' (working folder FIRST: the docstring's claim, executed in the
      std-lib's source for 3.10 and 3.13) -> _java_on_path() None, NO candidate; _passed_over() == [] (see defect D-W1 below).
  W02 PATH=bin;C:\jdk\bin: 'bin\java.EXE' -> None.  W03 `C:jdk\bin` (drive, no root) -> None.  W04 `\jdk\bin` (root, no drive) -> None.
  W05 UNC -> used.  W06 `C:/jdk/bin` -> used (normalised to C:\jdk\bin\java.EXE).  W07 `;C:\jdk\bin` / W08 `rel;C:\jdk\bin` / W13 trailing ';':
  PATH's absolute Java IS used; _passed_over() still lists 'PATH (an empty entry)' / 'PATH (rel)' (said only on a refusal).
  W10 PATH unset + java.EXE in the working folder -> None.  W11 `/jdk/bin` -> not full, named.  W14 java.BAT in the working folder -> None.
  W12 NoDefaultCurrentDirectoryInExePath: 3.13 skips the working folder (PATH's java used), 3.10 does not (None) — nothing of the working
      folder is used either way.
  JAVA_HOME gate: W20 `C:\Program Files\Java\jdk-21` and W21 with forward slashes and W26 UNC -> candidate; W22 `C:jdk`, W23 `\jdk`, W24 `jdk`,
  W25 quoted, W27 `.` -> no candidate, each named by _passed_over().
  PRISTINE under the same simulation: W01/W10/W14 the working folder's java.EXE / java.BAT IS a candidate; W22/W23 are candidates (red seen).
UNVERIFIED for the operator's own Windows run (cannot be settled here): a real Windows process and file system (case-insensitive names, the
  real nt helpers _getfullpathname/_getfinalpathname behind os.path.abspath/Path.resolve, so that _HERE and the jre folders are full "by
  construction"), the real NeedCurrentDirectoryForExePath, PATHEXT as set on that machine, what `shutil.which` really answers there, the
  version question and a conversion through java.exe, the install-folder scan (C:\Program Files\Microsoft\jdk-17*), CREATE_NO_WINDOW.
  What would settle it: run tests/lodestar/test_lodestar_mpp_bridge.py on the Windows laptop + a planted java.exe probe (LODESTAR started in a
  folder holding java.exe, with PATH=., JAVA_HOME=jdk) and read capability().

## 3. Mutants (brief item 3) — scratch COPY $S/mut/tree (git archive of HEAD: src, tests/lodestar, tests/conftest.py, golden, tools/mpxj,
##    tools/lodestar, pyproject.toml, Project5.mpp); definitions $S/mut/mutants.py (39), runner $S/mut/run_mutants.py (applies ONE, asserts the
##    old text occurs exactly once, runs the WHOLE bridge test file, restores from $S/mut/keep, verifies sha256), logs $S/mut/logs/<id>.log,
##    results $S/mut/results.json
- 18:39Z baseline in the WORKTREE: `cd $W; PYTHONPATH=$W/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -q -p no:cacheprovider -rs`
  -> "263 passed in 58.72s" (0 skipped; worktree still clean). 18:41Z baseline in the mutant copy -> "263 passed in 57.42s".
- 18:43Z batch 1 (14 mutants) DONE 18:57Z — table below. 19:03Z batch 2 STARTED in the background (29 mutants, order: M36 M37 M30a M30b M21 M35
  M29 M31 M32 M33 M34 M07 M08 M09 M15 M16 M17 M18 M19 M20 M22 M23 M24 M25 M26 M27 M28 M38 M39; output $S/mut/batch2.out; a successor reads
  $S/mut/results.json for what has ended and re-runs the rest with `python $S/mut/run_mutants.py <ids>`)

## 5. The refusal texts (brief item 5) — what the bridge SHOWS, measured in the SHIPPED archive
Probe $S/law1/serve_probe.py: the real server (`main(["--no-browser","--no-shortcut","--port",N])`) run FROM lodestar/LODESTAR.pyz of the
worktree (console proves it: "bridge: $W/lodestar/LODESTAR.pyz/schedule_forensics/lodestar/mpp_bridge.py"), started in a scratch working
folder; ONE patch in the launcher: mpp_bridge._POSIX_ROOT -> an empty absolute folder (hides the machine's /usr/lib/jvm); a REAL .mpp
(Project5.mpp, reference intake, loopback only) uploaded to /onepager/upload; ports 39417-39420.
- 18:46Z `serve_probe.py plain 39417 "bin:.::<abs>" jdk` -> POST (Accept: application/json) 200; banner.text == toast.text ==
  "No Java runtime was found (checked LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, a jre folder beside LODESTAR and the standard install folders);
  the .mpp converter needs Java 17 or newer. Passed over: JAVA_HOME (jdk); PATH (bin, ., an empty entry) — each names a folder by a path that
  is not a full path on this system, which would be read from whatever folder LODESTAR was started in. Give the full path. Install Java 17 or
  newer, or set LODESTAR_JAVA ... Or load the schedule with none of this: ..." — the WHOLE sentence reaches the operator (toast + the page's
  banner on the form path: GET /onepager 200 holds it). Unlike the product's upload row (first 160 characters), nothing is cut.
- What of the environment is shown: ONLY the text of each setting that is NOT a full path, as written (JAVA_HOME's value, each relative PATH
  entry once, LOCALAPPDATA's value). A full-path PATH entry is never shown (harness: R22/R23 name only the relative ones); a found Java's
  real path is shown as before ("Java 11 was found at <path>"). No schedule content: the reason is built before any file is read, from
  os.environ + fixed text; in the harness (64 cases x 6 runs) and the server probe no reason carried the file's name beyond _shown()'s cut.
  One corner: a relative entry is shown WHOLE, so ' /full/looking/text' (R21d, a leading space) puts a machine path in the sentence — it is
  the setting's own text. Same rule as the product (ADR-0556 decision 5); the page is loopback-only (Law 1 holds: nothing leaves).
- markup: `serve_probe.py markup 39418 '<img src=x onerror=alert(1)>:"><b>x'` -> the page's banner is ESCAPED
  ("PATH (&lt;img src=x onerror=alert(1)&gt;, &quot;&gt;&lt;b&gt;x)"); the JSON carries the raw text (studio JS inserts it — not executed
  here, no browser run: UNVERIFIED how; CSP default-src 'self' is on the response).
- D-L1 (note; class PRE-EXISTS for pins, B7b widens it): a relative PATH entry with a non-UTF-8 byte (`$'caf\xe9:bin'`) ->
  POST /onepager/upload (JSON) -> **500 "LODESTAR hit an unexpected error."**; the form path -> 303, then GET /onepager -> **500** once,
  the next GET 200 (the banner is consumed; the reason is LOST, no wedge). Control: LODESTAR_JAVA=$'caf\xe9' (a pin, echoed before B7b too)
  -> the same 500. On PRISTINE the same PATH gives an ordinary "No Java runtime was found" (nothing echoed). Cause: the sentence carries the
  lone surrogate os.environ decodes the byte to; the server's `.encode("utf-8")` raises. Fix: make echoed setting text printable
  (e.g. `text.encode("utf-8","backslashreplace").decode()` + isprintable cut, as _shown() does for a file name) in _passed_over() and the pin sentences.
- newline in a relative entry (`$'bin\nsecond line:x'`): the reason holds "\n" (the tests' "one line" holds only for tame settings); the page
  shows it as a space. 2000 relative entries: the sentence is ~86 KB (JSON 220 KB, page 172 KB), 200 OK: nothing bounds it. Both cosmetic.
- 18:48Z A10 (say what happens): LODESTAR.pyz ITSELF in the working folder (how its launchers start it), ./jre/bin/java and ./mpxj beside it,
  PATH=.:bin JAVA_HOME=. -> available True, java=<wd>/jre/bin/java (RUN: -version), mpxj=<wd>/mpxj; ./java and ./bin/java NOT run; same on
  3.10. By design (G16: "beside LODESTAR.pyz" is a place) and the same on pristine — so "never runs a Java from the working folder" means
  "never one a RELATIVE SETTING names": a jre folder beside the archive is run when the archive's folder IS the working folder.
- 18:49Z D-S1 (note; OUTSIDE b2397474's scope, known to rv746, still true at 0fa9be0a, executed in the SHIPPED archive): the same class
  remains in lodestar/shortcut.py — bare `shutil.which("gio")` (Linux), `("py")`, `("powershell") or ("pwsh")` (Windows), each then RUN.
  `cd <wd with ./gio>; env -i PATH=".:/usr/bin:/bin" python -B - $W/lodestar/LODESTAR.pyz` calling shortcut.write_linux(...) ->
  the stand-in recorded: "./gio  set home/Desktop/LODESTAR.desktop metadata::trusted true  (cwd wd)". On Windows the std-lib looks in the
  working folder FIRST for a bare name (fake-nt W01 shows the mechanism for "java"): a powershell.exe/.bat/.cmd or py.exe in the working
  folder would be run at the first start, when the Desktop shortcut is written (READ, not run: no Windows). So "LODESTAR never runs a
  program from the working folder" holds for the BRIDGE's relative settings only. For the lead / stage E; not a defect of B7b.
- 18:50Z the bridge's rule vs the PRODUCT's by execution ($S/twin/twin_fuzz.py, seed 20261204): 4000 random (JAVA_HOME, PATH, LOCALAPPDATA)
  from 34 pieces (relative, empty, ~, Windows forms, full, /proc/self/cwd, quoted, leading space, non-UTF-8, newline, glob characters):
  bridge._full == product._absolute_here, bridge._passed_over() == product._passed_over(), bridge._java_on_path() == product._java_on_path(),
  capability() always a Capability whose reason names exactly _passed_over() -> "problems: 0"; unstubbed capability() over 300 more: raised 0.
  Teeth: the same script on a copy with the PATH gate removed (M03), 1500 settings -> "problems: 625" (592 java_on_path differ from the product, 33 working-folder candidates).
- 18:52Z "named in EVERY unpinned refusal" — the forms an unpinned search can end in: (1) "No Java runtime was found …", (2) "Java N was found
  at …", (3) "Java was found at …, but …" — all three share ONE `said` in _java_for (named; (1) and (2) pinned by tests, (3) by no test: see
  mutant M36), and (4) "No temporary folder could be made (…)" (capability()'s catch of _ask_version's BridgeError), which names NOTHING:
  executed with tempfile.mkdtemp raising ENOSPC, JAVA_HOME=jdk, PATH=bin:<wd full> -> reason = _NO_ROOM + the XML way, while
  _passed_over() == ['JAVA_HOME (jdk)', 'PATH (bin)']. By design (not a Java's or a setting's fault) — the claim's "every" is one form short. Note only.
- 18:53Z d3 ("the portable jre folders are full by construction") by execution: the archive put on sys.path by a RELATIVE name
  (`sys.path.insert(0, "LODESTAR.pyz")`: mpp_bridge.__file__ == 'LODESTAR.pyz/schedule_forensics/lodestar/mpp_bridge.py'), then chdir to
  another folder that holds its own jre/bin/java -> _HERE absolute: True; java = <first wd>/jre/bin/java (beside the ARCHIVE), mpxj =
  <first wd>/mpxj; the new working folder's jre NOT run. Same on 3.13.18 and 3.10.20. HELD (POSIX; Windows UNVERIFIED).
- 18:53Z working folder GONE (rmtree(os.getcwd()) in the process) + JAVA_HOME=jdk PATH=../start:. : tree -> capability() returns,
  "No Java runtime was found … Passed over: JAVA_HOME (jdk); PATH (../start, .) — …"; pristine -> R10's old sentence ("JAVA_HOME is set to
  a relative path (jdk), which is read from the folder LODESTAR was started in, and that folder cannot be read …"). As the docstring says.

### mutants, batch 1 (18:43Z-18:57Z; every run = the WHOLE bridge file, 263 tests; each restore sha-verified) — the brief's eight kinds
| id | mutant | summary line | dies by name? (failing tests) |
|---|---|---|---|
| M01 | JAVA_HOME gate removed | 3 failed, 260 passed | YES: …never_run_whatever_relative_setting_names_it[JAVA_HOME-jdk], [JAVA_HOME-dot]; …passed_over_and_named_when_the_working_folder_is_gone[JAVA_HOME] |
| M02 | `_full` returns True | 20 failed, 243 passed | YES: all 6 never_run cases, path_is_walked…, every_refusal…names…, a_full_path_is_pathlibs_rule…, both on_windows tests, the F5/F2 root + LOCALAPPDATA tests, polaris_installs…[3] |
| M03 | PATH walk takes a relative entry | 6 failed, 257 passed | YES: never_run[PATH-dot, empty-first, empty-last, PATH-bin], path_is_walked…, …working_folder_is_gone[PATH] |
| M04 | an empty entry read as the working folder (os.getcwd()) | 3 failed, 260 passed | YES: never_run[PATH-an-empty-entry-first], [-last], path_is_walked… |
| M05 | naming dropped from "a Java found but unusable" | 3 failed, 260 passed | YES: every_refusal_of_the_java_search_names_every_setting_passed_over, …working_folder_is_gone[JAVA_HOME],[PATH] |
| M06 | naming dropped from "no Java found" | 11 failed, 252 passed | YES: every_refusal…, never_run x6, relative_localappdata x2, …gone x2 |
| M10 | Windows refusal INVERTED | 1 failed, 262 passed | YES: test_on_windows_an_answer_of_paths_own_lookup_that_is_no_full_path_is_never_used |
| M11 | Windows refusal REMOVED | 1 failed, 262 passed | YES: the same test |
| M12 | a Java PIN gated by mistake | 5 failed, 258 passed | YES: test_a_pin_may_name_the_java_folder_and_a_relative_one_is_made_absolute; a_relative_java_pin_is_refused_by_name…[4] |
| M13 | a converter PIN gated by mistake | 2 failed, 261 passed | YES: a_relative_converter_pin_is_refused_by_name_when_the_working_folder_is_gone[LODESTAR_MPXJ],[SF_MPXJ_HOME] |
| M14a | twin broken, bridge side (`>` -> `>=` at the 40-link limit) | 1 failed, 262 passed | YES: test_the_walk_behind_c6_is_one_text_in_the_product_and_the_bridge (and ONLY it) |
| M14b | twin broken, product side (one docstring word) | 1 failed, 262 passed | YES: the same test |
| M14c | twin broken through a global (bridge `_MAX_LINKS` 41) | 1 failed, 262 passed | YES: the same test |
| M14d | the twin-text TEST neutered (both comparisons tautologies) + M14a | **263 passed** | **SURVIVES** |
- M14d is NOT equivalent (real run, $S/mut/noneq/m14d.py, a chain of real symlinks): 40 links — kernel reads it; tree walk -> "40 links",
  _foreign_writer -> '' ; M14d walk -> OSError "too many levels of symbolic links", _foreign_writer -> refuses …/chain40/l39. (39: both read;
  41: both refuse, as the kernel.) => GAP D-T1: the 40-link boundary of the walk is held by the TEXT twin alone — no functional test in either
  module's tests (bridge: a 3-link chain; product: tests/importers/test_import_path_hardening.py:990, a 3-link chain) and nothing holds the
  twin-text test itself (CONTRACT.md:203 names it in prose). Neutering one assertion lets a one-sided change of the walk through, green.
- RED-FIRST of the commit's own tests, re-done: the PRISTINE bridge (blob 1026f861) under the commit's test file, in the mutant copy ->
  "14 failed, 249 passed in 55.65s" (log $S/mut/logs/P00-pristine-bridge-new-tests.log): the 6 never_run cases, path_is_walked…,
  every_refusal…, both on_windows tests, …working_folder_is_gone[JAVA_HOME],[PATH], relative_localappdata[plain],[through-dotdot] — the
  builder's 14, by name. The commit message's "16 failed on the pristine src" = these 14 + 2 of the ARCHIVE's tests
  (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim), reproduced
  in $S/redcheck (pristine bridge src under the committed archive; 2 more reds there are that copy's own: no .githooks in it).

## 4. Regression (brief item 4)
- 19:01Z REAL conversions of 00_REFERENCE_INTAKE/mpp/Project5.mpp through convert() ($S/regress/real_convert.py; env -i, TMPDIR a scratch folder,
  every process the bridge starts recorded by wrapping the bridge's subprocess.run/Popen), ALL six: "145 tasks, 177 links", task 67 =
  ('Pour roof slab','2027-03-30T08:00:00','2027-04-02T17:00:00'), "facts == the committed golden's: True", "left in TMPDIR: []":
  3.13.18 from src — JAVA_HOME route (full path) | PATH route (PATH=/usr/bin) | install-folder scan with JAVA_HOME=jdk PATH=.:bin::<abs> passed over
  3.10.20 from src — JAVA_HOME route;  3.10.20 from lodestar/LODESTAR.pyz — PATH route;  3.13.18 from LODESTAR.pyz — scan route, JAVA_HOME=. PATH=.:<abs>
  What ran each time: /usr/lib/jvm/java-21-openjdk-amd64/bin/java -version (twice: my capability() + convert()'s own) and
  [that java, -Xmx512m, -Djava.io.tmpdir=<private>, -cp, <wt>/tools/mpxj/classes:<wt>/tools/mpxj/lib/*, MpxjToMspdi, <private>/input.mpp, <private>/converted.xml].
- 19:01Z `cd $W; PYTHONPATH=$W/src python tools/lodestar/build_lodestar.py --check` -> "lodestar/LODESTAR.pyz is current (1,608,523 bytes)" exit 0.
  Independently (zipfile): member schedule_forensics/lodestar/mpp_bridge.py == src bytes (83,341 B, sha256 7e41ef1c380aba7a…); 59 members.
- 19:01Z `cd $W; PYTHONPATH=$W/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py tests/reports/test_record_2_2.py
  tests/lodestar/test_lodestar_pyz.py -q -p no:cacheprovider -rs` -> "321 passed in 68.24s" (the lead's set: 263 + 22 + 36; 0 skipped).
- 19:02Z the G22 twin tests by name (-k walk_behind_c6 / install_folders_scanned_are_exactly_the_products / both_bridges_find_the_same_java /
  links_are_followed_as_the_kernel) -> "10 passed, 253 deselected".
- 19:02Z `LODESTAR_PYTHON310=<real 3.10> … pytest tests/lodestar/test_lodestar_py310.py` -> "10 passed in 10.00s".
- CI (read through the GitHub connector at 18:53Z): PR #738's head is c153ff6c = 0fa9be0a + ONE CONTRACT.md commit (bridge, its tests, the
  archive and the product: identical blobs, checked with git rev-parse). On it: "lodestar on Python 3.10" SUCCESS on windows-latest,
  macos-latest and ubuntu-latest (the archive that carries this bridge starts on real Windows/macOS — its Java lookup is NOT exercised there),
  cui-guard SUCCESS; test (3.11), test (3.13), floor, browser were IN PROGRESS (not read again: see the end of these notes if re-read).
- worktree still clean after every run (`git status --short` empty).
- 19:04Z the harness (mode B) on the other installed Pythons too: /usr/bin/python3.11 (3.11.18), /usr/bin/python3.12 (3.12.3),
  uv's 3.14.6: `run_cases.py tree 311|312|314 B` -> "RELATIVE cases in which a plant RAN: 0" each; `pristine …` -> 39 each; every reason
  equal to 3.13's text. (3.11/3.12 print a distro site warning on stderr — "_distutils_hack" .pth — theirs, rc 0.)
  => item 1 holds on 3.10, 3.11, 3.12, 3.13 and 3.14 here.

## DEFECTS / FINDINGS so far (ids for the return) — 19:05Z, batch 2 of the mutants still running
- D-T1 gap (low): the walk's 40-link boundary and the twin-text test itself have one holder (M14d survives; non-equivalence run above).
- D-L1 note: a non-UTF-8 byte in a relative PATH/JAVA_HOME/LOCALAPPDATA value -> HTTP 500 "LODESTAR hit an unexpected error." instead of
  the refusal (class pre-exists for the pins; B7b echoes three more settings).
- D-W1 note (Windows, simulated): a java.exe/.bat in the working folder hides PATH's Java from the PATH step and the refusal names nothing
  (fake-nt W01: _passed_over() == []) — the operator reads "checked … PATH" with Java on PATH. Product has the same (ADR-0556 Consequences).
- D-W2 note (Windows, simulated): a PATH that ends in ';' (common) is named "PATH (an empty entry) … Give the full path." on every unpinned
  refusal though on Windows that entry changes nothing (W07/W13: PATH's Java is used).
- D-S1 note (outside the bridge): lodestar/shortcut.py still runs a working-folder program found by a bare shutil.which (gio executed here).
- D-C1 note: "every unpinned refusal" is one form short (_NO_ROOM names nothing) — by design.
- D-M1 note: commit message "the bridge tests 16 failed on the pristine src" = 14 bridge tests + 2 archive tests (reconciled; no defect in code).
- nothing blocking found so far. Items 1, 2 (read+simulated), 4, 5 done; item 3 batch 2 running.
- 19:05Z M36 SURVIVES ("263 passed in 57.10s"): the naming dropped from the THIRD unpinned form ("Java was found at X, but …") passes the
  whole file. NOT equivalent — real run ($S/mut/noneq/m36src; JAVA_HOME=jdk, PATH=<full folder whose java prints no version>):
  tree: "Java was found at <x>/full/java, but its version could not be read (it printed no version); the .mpp converter needs Java 17 or
  newer. Passed over: JAVA_HOME (jdk) — … Give the full path. Install Java 17 …";  M36: the same sentence WITHOUT "Passed over: …".
  => GAP D-T2: "named in every unpinned refusal" is pinned for 2 of the 3 forms. Fix: add that form (a fake java with banner
  "no version here\n" in the full PATH folder, and/or one another user can change) to
  test_every_refusal_of_the_java_search_names_every_setting_passed_over, exact sentence.
- 19:06Z ruff check + ruff format --check (--no-cache) on the two changed files: "All checks passed!" / "2 files already formatted";
  bandit -q on the module exit 0; mypy (strict, scratch cache) on the module: "Success: no issues found in 1 source file".
- 19:06Z M30a SURVIVES ("263 passed in 56.15s"): the PRODUCT's _absolute_here made `return True` (one-sided) passes the whole bridge file:
  G22's twin tests hold _links_on_the_way's TEXT, the install-folder lists and "the same Java in the same FULL-path layout" — NOT the
  ADR-0556 rule B7b ported (_full / _java_on_path / _passed_over). Non-equivalent: twin_fuzz.py on that copy -> see the next line.
  `twin_fuzz.py <copy with the product's _absolute_here = True> … 1500 20261204` -> "problems: 9473" (7449 _full != _absolute_here, 1432
  _passed_over differ, 592 _java_on_path differ: the product finds C/java, the bridge None) while the bridge file stays 263 green.
  => GAP D-T3 (low): no COMMITTED test holds the bridge's ported rule to the product's (the builder's 336-combination probe and my
  4000-setting one are scratch files). Fix: a twin test beside G22's — _full's body == _absolute_here's (ast, docstring aside), and
  _passed_over() / _java_on_path() equal in both modules over a table of settings (relative, empty, '.', Windows forms, full).
- 19:07Z pins / full paths UNCHANGED, checked programmatically on every harness JSON (py 3.10-3.14, modes A and B): tree vs pristine
  identical (available, java, mpxj, the stand-ins' runs, reason, convert()'s sentence) in pin 5/6, allowed 10/10, control 2/2; the one pin
  case that differs is P06 by design (converter pin kept on both; its unpinned relative JAVA_HOME now passed over).
- 19:07Z the other two settings the bridge reads relative-capable (census: os.environ reads = the 4 pins, JAVA_HOME, PATH, LOCALAPPDATA,
  _JAVA_OPTIONS; plus HOME through expanduser and TMPDIR/TEMP/TMP through tempfile), same on both trees (not B7b's; said for completeness):
  HOME=relhome -> _install_roots() == [], a converter + jre planted under ./relhome/.local/share/ScheduleForensics/tools never looked at,
  "The .mpp converter was not found …" — the relative HOME is passed over WITHOUT being named (the naming covers the Java search's three).
  TMPDIR=tmp-here -> tempfile makes it <wd>/tmp-here; the version question is asked in <wd>/tmp-here/lodestar-mpp-XXXX (a fresh 0700
  folder INSIDE the working folder, removed after); ./tmp-here/java not run. As the product (ADR-0556 "Deliberately NOT done": TMPDIR).
- 19:08Z SIMULATED sentences a Windows operator would read ($S/windows/fake_nt_reason.py, the fake-nt set-up, _java_for()):
  W13r no Java anywhere, PATH="C:\Windows\system32;C:\Windows;" -> "No Java runtime was found (…); the .mpp converter needs Java 17 or
  newer. Passed over: PATH (an empty entry) — each names a folder by a path that is not a full path on this system, which would be read from
  whatever folder LODESTAR was started in. Give the full path. Install Java 17 or newer, …"   (D-W2: noise on a common Windows PATH)
  W01r java.EXE in the working folder AND a Java on PATH (C:\jdk\bin\java.EXE) -> available False, "No Java runtime was found (checked
  LODESTAR_JAVA, SF_JAVA, JAVA_HOME, PATH, …) … Install Java 17 or newer, …" — nothing says an answer of PATH's lookup was refused (D-W1).
- 19:14Z where the sentence can go (READ + the server probe's console): intake.read -> lodestar_actions._tell -> st.onepager_msg (memory) ->
  the studio JSON (banner/toast) and the page's banner, consumed once (lodestar_studio.py:176-178, onepager.py:622-625: set to None after
  it is drawn — which is why the 500 above happens once). Not in reports/session_payload.py (grep: no *_msg), never printed (the lodestar
  package's only print is __main__._say; the probe's server console held the start-up lines only), no logging in the bridge.
  Law 1: the setting's text stays in this process and on the loopback page. The studio's script escapes the toast (lodestar_studio.js:486,
  esc(...)) — READ, not run in a browser (UNVERIFIED by a browser run).
- 19:22Z D-P1 (note, PRE-EXISTING — identical on pristine 1b59ed73; B7b only re-commented the line "a full path already: only normalised"):
  a full PATH folder written with `..` after a link. `shutil.which` checks <base>/link/../bin/java as the kernel reads it (physically:
  <base>/elsewhere/bin/java), then `os.path.abspath` collapses it LEXICALLY to <base>/bin/java — another file. Executed
  ($S/mut/noneq/dotdot): both exist -> the lexical one is asked and used; ONLY the physical one exists -> available False, "Java was found
  at <base>/bin/java, but <base>/bin/java can be changed by another user of this computer, so it was not run" — a false sentence about a
  file that is not there (tree and pristine alike). JAVA_HOME=<base>/link/../jdk is read lexically throughout (consistent). No working-folder
  angle. Fix (either): yield what shutil.which answered and let realpath resolve it, or refuse a not-a-file by its own sentence (the product's).

### mutants, batch 2 (19:03Z-19:31Z, 29 mutants; whole bridge file each; restores sha-verified; no run timed out or errored)
| id | mutant | summary line | dies by name? |
|---|---|---|---|
| M36 | naming dropped from "Java was found at X, but …" (3rd unpinned form) | **263 passed** | **SURVIVES** — D-T2 (non-equivalence run above) |
| M37 | the unset-PATH default not gated | 1 failed, 262 passed | YES: path_is_walked_in_its_order_and_only_its_full_folders_are_asked |
| M30a | PRODUCT one-sided: _absolute_here returns True | **263 passed** | **SURVIVES** — D-T3 (twin_fuzz: 9473 differences on that copy) |
| M30b | PRODUCT one-sided: its _passed_over forgets PATH | **263 passed** | **SURVIVES** — D-T3 |
| M21 | _full by os.path.isabs | 3 failed, 260 passed | YES: a_full_path_is_pathlibs_rule_for_the_platform_never_os_path_isabs + both on_windows tests |
| M35 | Windows answer rule: only "does not start with '.'" | 1 failed, 262 passed | YES: on_windows_an_answer_of_paths_own_lookup… |
| M29 | JAVA_HOME gate: `not startswith('.')` | 1 failed, 262 passed | YES: never_run[JAVA_HOME-jdk] |
| M31 | PATH gate lets `bin`-like folders through | 3 failed, 260 passed | YES: never_run[PATH-bin], path_is_walked…, …gone[PATH] |
| M32 | PATH gate lets only the empty entry through | 3 failed, 260 passed | YES: never_run[empty-first],[empty-last], path_is_walked… |
| M33 | PATH gate lets only '.' through | 2 failed, 261 passed | YES: never_run[PATH-dot], path_is_walked… |
| M34 | JAVA_HOME gate lets only '.' through | 1 failed, 262 passed | YES: never_run[JAVA_HOME-dot] |
| M07 / M08 / M09 | the naming forgets LOCALAPPDATA / PATH / JAVA_HOME | 4 / 7 / 5 failed | YES: every_refusal…names…, on_windows_the_settings_passed_over…, + the cases that name it |
| M15 | PATH walked backwards | 1 failed, 262 passed | YES: path_is_walked… |
| M16 | the walk stops at its first full folder | 2 failed, 261 passed | YES: path_is_walked…, never_run[empty-…] |
| M17 | unset PATH reads os.defpath first | 1 failed, 262 passed | YES: path_is_walked… |
| M18 | OSError from os.confstr escapes | 1 failed, 262 passed | YES: path_is_walked… |
| M19 | the refusal names an EMPTY PATH | 1 failed, 262 passed | YES: every_refusal…names… |
| M20 | install / LOCALAPPDATA root gate removed | 3 failed, 260 passed | YES: a_root_that_is_no_full_path…[2], a_relative_localappdata… |
| M22 / M23 / M24 / M27 | de-dup dropped / '' for an empty entry / "Give the full path." dropped / ', ' join | 2 / 4 / 11 / 1 failed | YES: every_refusal…names… (+ the exact-sentence cases) |
| M25 | _WINDOWS inverted | 5 failed, 258 passed | YES: never_run[PATH…], path_is_walked… |
| M26 | PATH step back to the bare lookup | 6 failed, 257 passed | YES: never_run[PATH… x4], path_is_walked…, …gone[PATH] |
| M28 | a pin's refusal also names what was passed over | 1 failed, 262 passed | YES: every_refusal…names… |
| M38 | JAVA_HOME read as written (abspath dropped) | **263 passed** | **SURVIVES** — D-P1 |
| M39 | the PATH candidate not normalised (abspath dropped) | **263 passed** | **SURVIVES** — D-P1 |
- M38 / M39 NOT equivalent (real runs, $S/mut/noneq/{m38src,m39src}, fixture dotdot: link -> <base>/elsewhere/sub, a java at BOTH places):
  JAVA_HOME=<base>/link/../jdk: tree -> <base>/jdk/bin/java (lexical); M38 -> <base>/elsewhere/jdk/bin/java (physical).
  PATH=<base>/link/../bin:      tree -> <base>/bin/java (lexical);     M39 -> <base>/elsewhere/bin/java (physical).
  The lexical reading of `..` in a full JAVA_HOME / PATH folder is PRE-B7b behaviour that no test of the file holds (D-P1).
TOTAL: 43 mutants run, 37 die by name, 6 survive: M14d (D-T1), M36 (D-T2), M30a + M30b (D-T3), M38 + M39 (D-P1) — each shown
non-equivalent by a real run. All 13 of the brief's named kinds that mutate the BRIDGE die (M01-M06, M10-M13, M14a-c).

## FINAL (19:32Z)
VERDICT: PASS-WITH-ISSUES. Nothing blocking. The claim is NOT refuted where it can be run:
1. planted java: 0 runs in all 46 relative cases on the tree (stand-ins' own records AND strace: 0 execve, 0 file calls on the working
   folder), Python 3.10/3.11/3.12/3.13/3.14; pristine: 39 of the 46 RAN, the builder's 6 among them. Pins and full paths unchanged
   (identical outcomes tree vs pristine). Stated plainly: FULL paths that lead into the working folder still run a plant (its own full
   name, a link in an absolute PATH folder, /proc/self/cwd, <abs>/../wd), and so does a jre folder beside LODESTAR.pyz when the archive's
   folder is the working folder (G16) — "never from the working folder" means "never one a RELATIVE setting names".
2. Windows: read line by line (= the product's but d1/d3/d5), simulated two ways; nothing run on Windows.
3. mutants: 43 run, 6 survivors = 3 test gaps (D-T1, D-T2, D-T3) + 1 pre-existing untested corner (D-P1).
4. regression: 6 real conversions (145 tasks / 177 links == golden) on 3.13 and real 3.10, src and archive, three lookup routes; archive
   --check current, bridge member byte-identical; 321 passed (bridge + tripwire + archive tests); twins 10 passed; py310 module 10 passed.
5. texts: only the relative settings' own text is shown, on the loopback page, escaped; D-L1 (500 on a non-UTF-8 byte) is the one defect.
UNVERIFIED: everything on a real Windows or macOS host (lookup, PATHEXT, NeedCurrentDirectoryForExePath, _HERE's resolve, the scans,
  the version question); the studio script's escaping in a real browser (read only); CI's full test (3.11)/(3.13) jobs for this code
  (IN PROGRESS at 18:53Z and again at 19:32Z after the head moved to c86d88c9 — reviewed blobs unchanged there: bridge 037b5260, tests
  633a4497, archive 91fad614, product 14b9d5ac); "lodestar on Python 3.10" was SUCCESS on windows/macos/ubuntu both times.
Housekeeping: worktree $W clean and still at 0fa9be0a (git status --short empty); no process or port of mine left; every mutant ran in
  $S/mut/tree (a git-archive copy), restored and sha-checked; nothing was written under docs/ or in the main tree.
Scripts (all under $S = /tmp/claude-0/s/145695053445/scratchpad/build/scratch/B7b-verify): harness/{run_cases.py,child.py,reparse_strace.py},
  windows/{twin_text.py,full_rule.py,fake_nt.py,fake_nt_reason.py,show.py}, twin/twin_fuzz.py, mut/{mutants.py,run_mutants.py,results.json,logs/},
  mut/noneq/, law1/serve_probe.py, regress/real_convert.py, redcheck/.

## For the lead — defects in the return's order, each with where it comes from
- D-T2 gap (B7b's own tests): naming on the 3rd unpinned form unpinned (M36).
- D-T3 gap (B7b's port): no committed twin of _full/_java_on_path/_passed_over with the product's (M30a, M30b).
- D-T1 gap, low (PRE-EXISTING, G22, session 2): the walk's 40-link limit and the twin-text test have one holder (M14d). Confirmed by grep:
  no test in tests/importers or tests/lodestar builds more than a 3-link chain or names ELOOP / _MAX_LINKS except the twin-text test.
- D-P1 note (PRE-EXISTING behaviour; B7b's comment "only normalised" is false in this corner): `..` after a link (M38, M39).
- D-L1 note (class PRE-EXISTING for pins; widened by B7b): 500 on a non-UTF-8 byte in a passed-over setting.
- D-W1, D-W2 notes (Windows, SIMULATED; the product's decision 3 mirrored): a hidden PATH Java said as "no Java"; a trailing ';' named.
- D-S1 note (OUTSIDE the bridge; known to rv746): lodestar/shortcut.py's bare lookups.
- D-C1 note: the claim's "every" (the _NO_ROOM refusal; a relative HOME passed over unnamed) and "never from the working folder" (full-path
  aliases and a jre beside the archive run) are narrower than their wording.

## Worth remembering (learned HERE by running, none of it from the stored memory notes — none of those bore on this task and none was read)
- This container also has /usr/bin/python3.11 (3.11.18), /usr/bin/python3.12 (3.12.3) and uv's 3.14.6 beside 3.13.18 and the real 3.10.20
  (`uv python list --only-installed`): the harness can run on all five.
- `strace -y` decorates AT_FDCWD with the calling process's own working folder: use it to resolve relative names per process (a JVM asked
  in its private folder otherwise looks like it read the operator's working folder).
- LODESTAR's server run from `src` with HOME changed fails on `import jinja2` (the real web/__init__ needs the user site): run the SHIPPED
  archive (std-lib only) or pass PYTHONUSERBASE, as the bridge tests' _lodestar() does.
- A fresh process can be made to take the bridge's Windows branch NATIVELY on Linux (os.name/sys.platform/os.path=ntpath patched before
  pathlib and shutil are imported, stub `nt` + `_winapi`): $S/windows/fake_nt.py. It is a simulation, never a Windows run.
