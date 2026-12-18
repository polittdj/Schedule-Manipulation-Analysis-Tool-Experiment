# B7b — LODESTAR's .mpp bridge never runs a program from the working folder (builder notes)

Worktree: /tmp/claude-0/s/860729141718/scratchpad/wt/B7b (detached 1b59ed73, clean at start 17:25Z).
Files I may edit: src/schedule_forensics/lodestar/mpp_bridge.py, tests/lodestar/test_lodestar_mpp_bridge.py.
Backup (pristine): build/B7b/before/src (+ before/test_lodestar_mpp_bridge.py).
Import proof: PYTHONPATH=<wt>/src python -c "import schedule_forensics as s; print(s.__file__)"
  -> /tmp/claude-0/s/860729141718/scratchpad/wt/B7b/src/schedule_forensics/__init__.py  (OK)

## Log
- 17:25Z start; read COMMON-S6, rv746.md, run_bridge.py/probe_bridge.py, S6-lead.md, PLAN-COMMON.

## QC-3 — premises attacked on the pristine tree (before any edit)
Probe: build/B7b/probe/qc3.py (one fresh process per case; cwd holds stand-ins ./java, ./bin/java, ./jdk/bin/java
that record runs and answer 21; _POSIX_ROOT pointed at an empty folder; LODESTAR_MPXJ = an absolute fake converter).
Log: build/B7b/probe/qc3-pristine.log. Reviewer's run_bridge.py re-run from my scratch (build/B7b/probe/run_bridge.py).
- P1 the defect reproduces on wt/B7b @1b59ed73 (bridge identical to f0f630b8: git diff --stat empty): PATH=. ,
  empty entry first, empty entry last, PATH=bin, JAVA_HOME=jdk, JAVA_HOME=. -> each plant RAN (-version) and was
  RETURNED as cap.java. LOCALAPPDATA=appdata / install folder: not run (already gated). HELD.
- P2 the only door is _java_candidates' JAVA_HOME step (os.path.abspath of the relative value) and its PATH step
  (shutil.which("java")): the candidate list in each case is exactly the plant. HELD.
- P3 the product @748d5cbd (= reviewer's merge738 product, cmp equal) finds none in all 6 cases and names them:
  "Passed over: PATH (.)" / "PATH (an empty entry)" / "PATH (bin)" / "JAVA_HOME (jdk)" / "JAVA_HOME (.)", the tail
  " — each names a folder by a path that is not a full path on this system, which would be read from whatever folder
  the tool was started in. Give the full path." HELD (wording taken from there).
- P4 bridge _full body == product _absolute_here body (AST, docstring excluded). HELD.
- P5 Python 3.10's shutil.which: dirname(cmd) -> _access_check(cmd) only; PATH None -> CS_PATH -> os.defpath;
  PATH '' -> None (read in 3.10.20 source). CS_PATH here '/bin:/usr/bin' == os.defpath. HELD.
- P6 host PATH has no relative entry (all absolute) -> the real-Java tests are not moved by the walk. HELD.
- P7 A KERNEL WATCH for relative names (the product's test) is BLIND on the bridge for JAVA_HOME: the bridge makes
  JAVA_HOME absolute (os.path.abspath -> getcwd) BEFORE it stats, so it stats <cwd>/jdk/bin/java — an absolute name.
  FELL as an oracle for the bridge -> the oracle is the stand-in's own run record + "nothing under the working
  folder is asked about" (realpath prefix), not "nothing relative".
- P8 relative JAVA_HOME/PATH reach _unfollowed (R10) only when the cwd is gone; once gated by _full, abspath of a
  full path never calls getcwd (posixpath.abspath: isabs -> normpath only) -> those two R10 branches are DEAD ->
  removed, _java_candidates yields programs only. (Pins keep R10: unchanged, ADR-0553 / ADR-0556 dec. 4.)
- P9 existing tests that pin the defect: test_a_relative_unpinned_java_is_passed_over_and_named_when_the_working_
  folder_is_gone[JAVA_HOME|PATH] asserts "a folder that exists: found, as ever" -> REWRITE (moved by name in notes).
  test_a_relative_localappdata_is_never_looked_in asserts startswith(_NO_JAVA) -> still holds with the naming
  inserted after "newer. "; its docstring "nothing to name" becomes false -> updated, naming asserted.
  test_nonsense_in_every_setting... sets PATH relative but pins LODESTAR_JAVA -> pinned refusal, untouched.
- DECISIONS (not in the product, stated): (d1) the naming is added to EVERY unpinned refusal (a found-but-unusable
  Java too), because the bridge asks versions and a refusal like "Java 8 was found at /usr/bin/java" would hide that
  the operator's relative JAVA_HOME was skipped; the product names only on "no Java" because it never asks.
  (d2) PATH keeps ONE candidate (the first java of PATH's absolute folders), as the product and shutil.which.
  (d3) the portable jre folders are NOT gated: built from _HERE (Path(__file__).resolve(): absolute or None) and
  the converter's folder (absolute by construction) — stated in the docstring instead of dead code.
  (d4) the pins stay read as written (ADR-0553; product dec. 4): the only way anything in the working folder is used.

## Tests written FIRST (tests/lodestar/test_lodestar_mpp_bridge.py) — red on the pristine module (17:5xZ)
cmd: cd wt/B7b && PYTHONPATH=wt/B7b/src python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py -q -p no:cacheprovider
     -k "never_run_whatever_relative or walked_in_its_order or names_every_setting_passed_over or on_windows_an_answer
     or on_windows_the_settings or relative_unpinned_java_is_passed_over or relative_localappdata"
-> "14 failed, 249 deselected" (log build/B7b/red-first.log), each by its named reason:
- NEW test_a_java_in_the_working_folder_is_never_run_whatever_relative_setting_names_it[6: PATH-dot,
  PATH-an-empty-entry-first, PATH-an-empty-entry-last, PATH-bin, JAVA_HOME-jdk, JAVA_HOME-dot]: "a program in the
  working folder RAN" — {'java': 1} x3, {'bin/java': 1} (PATH-bin, JAVA_HOME-dot), {'jdk/bin/java': 1}.
  (plants ./java, ./bin/java, ./jdk/bin/java; + watch: nothing in the working folder asked; + control; + twin full path.)
- NEW test_path_is_walked_in_its_order_and_only_its_full_folders_are_asked: java '<cwd>/java' != '<root>/first/java'.
- NEW test_every_refusal_of_the_java_search_names_every_setting_passed_over: the reason lacks "Passed over: JAVA_HOME
  (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata) — ...".
- NEW test_on_windows_an_answer_of_paths_own_lookup_that_is_no_full_path_is_never_used: no _WINDOWS seam (AttributeError).
- NEW test_on_windows_the_settings_passed_over_are_those_with_no_drive_and_root: no _passed_over (AttributeError).
- REWRITTEN (moved by name, same name) test_a_relative_unpinned_java_is_passed_over_and_named_when_the_working_folder_
  is_gone[JAVA_HOME|PATH]: (True, …) != (False, None, …) — the relative setting's Java was the answer. It pinned
  "a folder that exists: found, as ever" + R10's sentence for JAVA_HOME/PATH: the defect itself.
- UPDATED test_a_relative_localappdata_is_never_looked_in[plain|through-dotdot]: the reason lacks "Passed over:
  LOCALAPPDATA (Local)" / "(../Local)". (F2 named nothing; ADR-0556 names it.)
- test module docstring: a seventh group paragraph (B7b).

## Code (src/schedule_forensics/lodestar/mpp_bridge.py) — 18:0xZ
- _WINDOWS = os.name == "nt" (seam, as the product's).
- _PASSED_OVER message constant (product's words, "LODESTAR" for "the tool").
- NEW _java_on_path(): POSIX walk of PATH's FULL folders only (_full), each shutil.which(join(folder,"java")),
  PATH's order, first found = ONE candidate; PATH unset -> os.confstr("CS_PATH") else os.defpath (also on OSError:
  divergence d5 — shutil.which lets OSError escape, capability() never raises); PATH "" -> none. Windows: bare
  shutil.which("java"), answer used only if _full.
- NEW _passed_over(): pure; JAVA_HOME / PATH folders ("an empty entry", dedup, order) / LOCALAPPDATA not _full.
- _java_candidates -> Iterator[str]: JAVA_HOME only if _full (abspath = normpath only); PATH via _java_on_path; the
  two R10 ("", why) branches for JAVA_HOME / PATH REMOVED (dead once gated, P8); `yield from` for the scans.
- _java_for: loop over programs; refusal = f"{found}; {need}{said} {_JAVA_WAY} {_XML_WAY}", said = " Passed over: ..."
  when _passed_over() is non-empty (every UNPINNED refusal, d1); pins' refusals unchanged.
- Docstrings: module (Java paragraph: the rule, the measured history, Windows, portable jre full by construction,
  what IS still used from the working folder: a relative PIN, or a full path that leads there (/proc/self/cwd));
  R10 paragraph (only pins are read relative); _full; _unfollowed (pins only); _java_candidates; _java_for.
- GREEN: the 14 selected 14 passed; whole bridge file 263 passed in 66.97s (log build/B7b/bridge-file-green.log).
- Final tests re-checked RED on the pristine module (PYTHONPATH=build/B7b/redcheck/src, import proven from there):
  14 failed, each by its named reason (log build/B7b/red-first-final.log).
- Probes after: reviewer's run_bridge.py -> RAN=no in all 7 (machine's /usr/lib/jvm Java 21 used);
  qc3.py -> 0 runs, 0 candidates in the 6 relative cases, each reason names the setting (logs probe/*-after.log).

## Merged scratch tree (build/B7b/merged = wt/B7b copy w/o .git + intake (Project5.mpp kept) + the 14 files of
## 676ee840..748d5cbd from #746's head, none of which #738 touched since 676ee840; each cmp-equal to 748d5cbd)
- import proof: bridge + product from merged/src; product has _java_on_path and _passed_over.
- G22 twins (walk_behind_c6, install_folders_scanned_are_exactly_the_products, both_bridges_find_the_same_java[7],
  links_are_followed): 10 passed (also green on wt/B7b in the whole-file run).
- Whole bridge file + product's tests/importers/test_java_search_roots.py on merged: 302 passed (263 + 39).
- Rule cross-check probe/twin_rule.py on merged: product vs bridge _passed_over() AND _java_on_path() over 336
  combinations of JAVA_HOME x PATH x LOCALAPPDATA (relative, empty, ':', '~/..', Windows forms, full): 0 differ.

## Mutants (3, my own; scratch copies build/B7b/mut/M<n>, checkout-shaped: src + tools/lodestar/build_lodestar.py +
## tools/mpxj; the test file from wt/B7b, PYTHONPATH=mut/M<n>/src; whole bridge file each)
- M1 JAVA_HOME gate removed (`if java_home and _full(java_home)` -> `if java_home`): 5 failed = KILLED by name by
  R10-rewrite[JAVA_HOME], never_run[JAVA_HOME-jdk], never_run[JAVA_HOME-dot] (+2 layout artifacts, below).
- M2 PATH walk's gate removed (`if _full(folder)` -> `if True`): 8 failed = KILLED by R10-rewrite[PATH],
  never_run[PATH-dot, PATH-an-empty-entry-first, PATH-an-empty-entry-last, PATH-bin], walked_in_its_order (+2).
- M3 Windows answer rule removed (`return found if found and _full(found) else None` -> `return found`): 3 failed =
  KILLED by test_on_windows_an_answer_of_paths_own_lookup_that_is_no_full_path_is_never_used (+2).
- The +2 in every run (test_from_a_source_checkout_the_vendored_converter_is_found, test_a_real_mpp_converts_to_the_
  schedule_the_committed_golden_holds) are the mutation ROOT's artifact: control M0 = unmutated copy, same layout ->
  the same 2 fail (the module's checkout tools/mpxj != the test file's VENDORED). Not kills; not defects.
- The naming rule's teeth: shown by the red-first run (the pristine module had no naming: 6 tests red on exactly that).

## Gate (wt/B7b, 18:1xZ)
- tests/lodestar/test_lodestar_mpp_bridge.py: 263 passed (66.97s) — after the T2 OSError addition re-run below.
- tests/lodestar/test_lodestar_pyz.py + tests/reports/test_record_2_2.py: 2 failed, 56 passed — the 2 = REBUILD NEEDED
  (expected): test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_
  is_its_source_verbatim, each naming ONLY schedule_forensics/lodestar/mpp_bridge.py. Tripwire test_record_2_2: green.
- Builder run in a SCRATCH COPY (build/B7b/pyzcheck = wt copy, no .git/intake), never the worktree/main tree:
  "wrote lodestar/LODESTAR.pyz (1,608,377 bytes, 59 members)", --check current, test_lodestar_pyz.py 36 passed there.
  wt/B7b's own LODESTAR.pyz untouched (1,602,626 B); git status: only my 2 files.
- whole-tree: ruff check . -> All checks passed (exit 0); ruff format --check . -> 1569 files already formatted (exit 0);
  python -m mypy src/ -> Success: no issues found in 195 source files; bandit -q -r src -> exit 0 (nosec warnings only).
- Python 3.10.20 (-I -S, std-lib only, from the REBUILT archive): probe/probe310.py (log probe/probe310.log):
  host variant: PATH=. / empty entry / bin / JAVA_HOME=jdk / all-at-once -> RAN=0, machine's Java 21 used;
  bare variant (_POSIX_ROOT emptied): RAN=0, reason names "PATH (.)", "PATH (an empty entry)", "PATH (bin)",
  "JAVA_HOME (jdk)", all-at-once "JAVA_HOME (jdk); PATH (bin, an empty entry, .); LOCALAPPDATA (appdata)";
  twins (the same folders by full path) RAN=1 and used (the plant is reachable); control: no naming; foreign=[].

## Final (after a docstring-only correction: "the search never looks in" was false on Windows -> scoped to POSIX)
- wt/B7b: bridge file 263 passed (67.76s, log bridge-file-final.log); pyz+tripwire: 2 failed (REBUILD NEEDED, only
  mpp_bridge.py named) / 56 passed; tripwire alone 22 passed; ruff check . OK; ruff format --check . 1569 formatted;
  mypy src/ 195 files no issues; bandit -q -r src exit 0. git status: only the 2 owned files modified.
- merged (synced final files): bridge file + product test_java_search_roots.py 302 passed (merged-final.log).
- pyzcheck (scratch rebuild, final files): wrote 1,608,523 B / 59 members, --check current; test_lodestar_pyz +
  test_lodestar_py310 (LODESTAR_PYTHON310=uv 3.10.20) + tests/ai/test_txlog_law1.py: 109 passed (pyzcheck-final.log).
- py3.10 probe from that archive (probe/probe310-final.log): as above, RAN=0 in every relative case, naming right,
  twins RAN=1, foreign=[].

## For the lead / verifier
- REBUILD NEEDED (lodestar/LODESTAR.pyz): lockstep red on wt by design; nothing else of the gate red.
- Stale once B7b lands: ADR-0556's "Divergence from the bridge" paragraph and the kickoff/HANDOFF sentence that #738
  "reads a relative JAVA_HOME, PATH folder or LOCALAPPDATA as written" (LOCALAPPDATA was already stale since ebb37133).
- Divergences from the product that REMAIN (deliberate, documented in the module): d1 naming on every unpinned refusal
  (product: only on no-Java — it never asks a version); d5 os.confstr OSError -> os.defpath (shutil.which and the
  product let it escape; capability() never raises); the sentence says "LODESTAR" where the product says "the tool".
- Residuals, same as the product, by design/unverified: relative PINS (LODESTAR_JAVA, SF_JAVA, LODESTAR_MPXJ,
  SF_MPXJ_HOME) are still read as written from the working folder (ADR-0553; the lead's open question to the operator
  about bare/relative pins); a FULL path that leads into the working folder (/proc/self/cwd, its own full path) is
  read; on Windows shutil.which still LOOKS in the working folder (its answer refused) — Windows UNVERIFIED by execution.
- ebb37133's title ("never looks in or runs from the working folder") is now true of the SEARCH on POSIX, and "never
  runs" on Windows; relative pins are the stated exception (module docstring). The commit message itself is history.
- Out of scope, noted: the CONVERTER search's relative LOCALAPPDATA / HOME install roots are gated silently (not named
  in the converter refusal); ADR-0556 is the Java lookup only.
- Lesson (for LESSONS): a kernel watch for RELATIVE names is blind on a module that makes a setting absolute (abspath ->
  getcwd) before it stats — the bridge's JAVA_HOME plant was stat'ed as <cwd>/jdk/bin/java; the oracle that sees it is
  "nothing under the working folder" (realpath prefix) plus the stand-in's own run record.
- Moved by name (same test name, new body): test_a_relative_unpinned_java_is_passed_over_and_named_when_the_working_
  folder_is_gone[JAVA_HOME|PATH] — it pinned the defect ("a folder that exists: found, as ever" + R10's sentence).
- Env note: rsync is not installed in this container (tar used for scratch copies).
