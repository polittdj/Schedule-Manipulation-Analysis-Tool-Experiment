# Stage F-bridge — the bridge's fixes (V-01 / V-02 / V-03 / V-11 / G15) — notes, kept current AS I GO

Started 2026-12-02 02:49Z by the FIRST F-bridge agent (agent_tail --list: the only 'F-bridge' transcript is
this agent's own, wf_fa91e4d8-f56/agent-a7270b9ed956284e2). The earlier 'F fixes' agent (wf_55eff3b1-445)
died while reading (its F.md shows nothing done); `git status` shows mpp_bridge.py and its test UNMODIFIED
vs HEAD 95d39c5a, so nothing of it is carried.
Model: Opus 5.5. Sibling running now: 'F-reader' (owns the reader files; I do not touch them).
Scratch: <scratchpad>/build/F-bridge/
Entry module I touch (hook + start-up sweep only): src/schedule_forensics/lodestar/__main__.py
(main() owns the process lifetime: serve_forever / finally server_close). server.py is NOT touched.

## STATUS BOARD

| item | reproduced on pristine? | red (pristine module) | fix | green |
|---|---|---|---|---|
| V-03 class capture | yes: bridge_attack.py 6e, 3 LEAK rows | no_word_of_the_jvms_stderr x6; class-table x2 (AttributeError, teeth M31/M34 + the JVM probe) | exact FQCN table by package (_NAMEABLE) | 6e: no LEAK; tests green |
| V-11 over-cap msg  | the "64.0 MB" sentence is the READER's (schedule_read.py:1021) - F-reader's file | bridge already exact: over-cap x4 green on pristine (teeth M29); hostile name x6 green (teeth M28) | none needed in the bridge | green |
| G15 explicit pin   | yes (pinned 11 passed over) | pinned-java x4, first-pin x1 | the first SET pin is THE answer, refused by name | green |
| V-02 / G16 walk    | yes: repro_walk.sh 'planted program ran' | 18 tests (walk, checkout, source, installs, another user x7, sticky, group x3, java, archive x2) | sanctioned places only + POSIX owner/mode rule before anything runs | repro on a src-built archive: unavailable, nothing ran |
| V-01 / G17 kill    | yes: kill_harness bare+lodestar; NEW: real-shape SIGINT left the converter | stopped x3, killed+next start, next conversion; sweep/stop x5 (AttributeError, teeth M01-M16, M32) | Popen + live table + stop(); sweep(); main(): start-up sweep, signal hook, stop() before server_close | kill_harness lodestar: SIGINT/TERM/HUP CLEAN, SIGKILL swept at next start |

## Reading done (02:49-03:10Z)
CONTRACT.md, STAGE-RULES.md, V.md, A2.md, mpp_bridge.py (552), its test (1490), __main__.py, _pyz_main.py,
server.py (ThreadingHTTPServer, daemon_threads=True; Quit = shutdown() from a thread), mpp_mpxj.py
discovery (_find_java/_mpxj_home/_portable_jre_dir), installers' install roots (template.ps1:64
%LOCALAPPDATA%\ScheduleForensics; template.sh:40 ~/.local/share/ScheduleForensics; template.command:30
~/Library/Application Support/ScheduleForensics), test_txlog_law1.py census (pins the MODULE SET, and the
token set only for ai/gateway.py), test_windowless_subprocess.py (every subprocess.run/Popen needs explicit
creationflags + stdin), test_lodestar_pyz.py (MEMBERS 57; lockstep red until the lead rebuilds).
FACT for V-11: the "The file is 64.0 MB" sentence is schedule_read.py:1021-1024 = the READER (F-reader's
file). The bridge's own over-cap sentence states the exact byte count ("converts to 67,108,865 bytes of XML,
more than the 64 MB") - it does not read as within the cap.

## The plan (QC-3: every load-bearing assumption attacked BEFORE the first edit — results below)
A. mpp_bridge.py
  1. discovery (G16): converter = LODESTAR_MPXJ | SF_MPXJ_HOME (first set is THE answer) -> <archive>/mpxj ->
     <archive>/tools/mpxj -> <repo>/tools/mpxj ONLY when the archive is exactly <repo>/lodestar/LODESTAR.pyz
     (or, from source, the module is exactly <repo>/src/schedule_forensics/lodestar/mpp_bridge.py) and <repo>
     carries tools/lodestar/build_lodestar.py -> POLARIS2 install roots (<root>/tools/mpxj). No other ancestor.
     Java = the FIRST SET pin (LODESTAR_JAVA | SF_JAVA) is THE answer (G15: refused by name when it names
     nothing / is unsafe / too old / unreadable) -> JAVA_HOME -> PATH -> <archive>/jre -> jre beside a converter
     found in a sanctioned layout (<archive>/tools/jre, <repo>/tools/jre, <root>/tools/jre) -> install folders.
     POSIX: a converter (its folder, classes, lib and every ancestor) or a java (its real directory and every
     ancestor, and the program file) that another user can write is REFUSED BY NAME, BEFORE anything runs.
  2. _failure: a class is named only when it is in a fixed allowlist of fully-qualified names grouped by
     package (measured: what the real converter + JDK throw); otherwise "(exit N)" only.
  3. the converter runs through Popen registered in a live table; stop() kills every live converter and
     waits (bounded) for its folder to go, removes what is left; sweep() removes <tmp>/lodestar-mpp-* that are
     real directories, owned by this user (POSIX), older (max(mtime, ctime)) than CONVERT_TIMEOUT_S + margin.
     convert() sweeps before it makes its own folder.
B. __main__.py: start-up sweep; SIGTERM (+ SIGHUP on POSIX, SIGBREAK on Windows) -> KeyboardInterrupt in the
   main thread (only where the disposition is SIG_DFL; restored afterwards); finally: mpp_bridge.stop() BEFORE
   server.server_close() (which joins handler threads).
C. tests: red first for each; re-pins named with reasons.

## QC-3: the plan's assumptions attacked on the PRISTINE tree (03:00-03:20Z) [E = executed]
- P11 [E] what the real converter + JDK print: `python3 -u F-bridge/thrown_census.py` (61 fresh JVMs: 5 reference
  .mpp x 6 truncations + 3 x 256-byte corruptions + a 4 KB block; OLE2 noise x2; a .ppt; empty; heap 8m/24m on the
  largest; no jars; no classes; input a folder; input missing; output unwritable) -> exit codes {2: 32, 1: 23, 0: 6};
  classes in the three _THROWN positions: java.lang.{RuntimeException 12, IndexOutOfBoundsException 4,
  ArrayIndexOutOfBoundsException 3, OutOfMemoryError 2, ClassCastException, IllegalStateException,
  IllegalArgumentException, NoClassDefFoundError, ClassNotFoundException}, java.io.{FileNotFoundException 3,
  IOException 2}, java.util.NoSuchElementException 3, org.mpxj.MPXJException 7 (message 'Error reading file'),
  org.apache.poi.hpsf.UnexpectedPropertySetTypeException 1. (thrown_census.json). Candidate universe:
  jar_candidates.txt (177 Exception/Error-named classes in the 24 vendored jars), jdk_candidates.txt (251 in
  java.base's public packages) -> an EXACT list is the only way no stderr word can reach a message: a package
  allowlist alone still lets `java.lang.<AnyWord>` from a multi-line exception message through.
- P3 [E] FELL IN PART: `ThreadingMixIn.server_close()` joins only NON-daemon threads (`_Threads` is "Joinable list
  of all non-daemon threads"); LODESTAR's handler threads are daemons (daemon_threads=True) -> nothing waits for a
  conversion in a request thread at exit. So stop() itself must wait (bounded) for the live conversions' folders.
- P4 [E] survived: TemporaryDirectory.cleanup() after the folder was removed elsewhere does not raise (3.10.20,
  3.11.18, 3.13.18).
- P1 V-01 REPRODUCED [E] `python3 -u F-bridge/kill_harness.py bare SIGINT SIGTERM SIGKILL` (= V's 6i): SIGINT
  clean; SIGTERM exit -15 + SIGKILL exit -9: folder {converted.xml,input.mpp,mpxj123.dat} left, converter running,
  late.txt written 6 s later; next start (pristine: no sweep) leaves it.
  `python3 -u F-bridge/kill_harness.py lodestar SIGINT SIGTERM SIGKILL` (LODESTAR's REAL main(), the conversion in
  the server's own daemon request thread via a route patched IN THE CHILD): SIGINT exit 0 BUT the converter is
  STILL RUNNING (the folder went only through TemporaryDirectory's at-exit finalizer, under a live JVM — on Windows
  that removal would fail); SIGTERM/SIGKILL as bare. => NEW: V's "SIGINT IS clean" holds for a main-thread
  conversion only, not for LODESTAR's real shape.
- V-03 REPRODUCED [E] `python3 -u F-bridge/bridge_attack.py` (V's script, folder repointed, diff = the folder only):
  section 6e: 3 LEAK rows (indented dotted token; indented token with colon text; a class-shaped token after
  'Exception in thread "<canary>"').
- V-02 REPRODUCED [E] `ARCHIVE= bash F-bridge/repro_walk.sh` (V's script, archive selectable; default = the
  committed archive): 'planted program ran as root with args: -version'.
- Modes on this machine [E]: /tmp 1777 root; scratch chain 700/755 root; repo chain 755 root; /usr/lib/jvm/... 755
  root -> the POSIX rule (owner me/root; no o+w / g+w except sticky ancestors and a private group) refuses none of
  the real places here.

## RED on the PRISTINE module (03:45-03:55Z) — tests written first, module untouched (sha256 pristine.sha256 OK)
New module drafted at F-bridge/new/mpp_bridge.py (NOT yet in the tree during these runs).
Command: `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py
"tests/ai/test_txlog_law1.py::test_every_transport_primitive_lives_in_a_pinned_module" -q -p no:cacheprovider
--tb=line` -> 48 failed, 98 passed (logs F-bridge/red-pristine.log, red-pristine-lines.log). Each red read:
- V-02: converter order (re-pinned) 'the Windows install' not searched; nothing-above: (True, '.../tools/mpxj') found
  by the walk; checkout-exact: an ancestor tools/mpxj found with no builder; from-source-exact: same; installs x3:
  (False,None,None) - never searched; another-user's converter x7 + sticky + group x3: no refusal (available);
  java another user can change: (True, '.../shared/java') - the planted java was RUN; archive test x2 (3.13 and
  REAL 3.10): the 'stranger' step found 'Desk Top/tools/mpxj'.
- G15: pinned java x4: available via the java on PATH; first-pin-set: SF_JAVA used.
- V-03: 6 stderr shapes: each message carried the canary (or a made-up class).
- V-01: SIGTERM / SIGHUP: LODESTAR killed (no "LODESTAR stopped." line); SIGINT: exit 0 BUT 'the converter
  outlived LODESTAR'; SIGKILL then next start: folder NOT swept; next conversion: folder NOT swept.
  (First attempt errored at the child's import: HOME moved -> the user site moved -> no jinja2; fixed in the TEST
  by passing PYTHONUSERBASE = site.USER_BASE to the child; re-run gave the reds above.)
- sweep x3 / stop x2 / class-table x2: AttributeError (the names do not exist yet) - WEAK reds; their teeth are
  proven by mutation after the fix.
- re-pins red as expected: started-with-exactly (Popen kwargs + waits [180]); failing-message (spy.stderr);
  python-3.10 imports (grp, pwd, stat, threading); census pin (found {'subprocess.run('}).
- GREEN on pristine (pins of behaviour that was already right, teeth by mutation later): hostile name x6, over-cap
  bytes x4, java order (layout re-pin), old-java-on-path, both-bridges x7, message-last-part x7.

## GREEN (04:00-04:10Z)
Module in place (src/schedule_forensics/lodestar/mpp_bridge.py, 968 lines); __main__.py: start-up sweep +
_stop_on_signals() + mpp_bridge.stop() BEFORE server.server_close() in main()'s finally.
First GREEN run: 2 failed / 144 passed:
 (a) the REAL-JVM oracle refused 'org.mpxj.ProjectCalendarException' as 'not-throwable' - in MPXJ that is a
     calendar's exception DAY, not a Java exception. My table was wrong; the oracle caught it. Removed (comment
     left in the table). => the JVM probe has teeth by construction (it found a real error).
 (b) test_a_folder_that_will_not_go_is_said_never_kept_quiet patches the module's `time` with a namespace that
     had only sleep(); convert() now sweeps first and reads time.time(). PIN MOVED: the namespace gains
     time=time.time, monotonic=time.monotonic (the module now also reads the clock); the assertions unchanged.
Second GREEN run: `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py
"tests/ai/test_txlog_law1.py::test_every_transport_primitive_lives_in_a_pinned_module" -q -p no:cacheprovider`
-> 146 passed in 24.52s, exit 0 (F-bridge/green-2.log). The fixture's _LIVE/_STOPPED patches switched from
raising=False (needed only for the pristine RED run) to the default, so a rename fails loudly.

## The attack's own harnesses against the fix (04:10-04:20Z) [E]
- `python3 -u F-bridge/kill_harness.py lodestar SIGINT SIGTERM SIGHUP SIGKILL`: SIGINT / SIGTERM / SIGHUP -> exit 0,
  folder gone right after, converter not running, nothing 6 s later => CLEAN (each took 4.78 s: V's fake java is
  a BASH script whose `sleep` grandchild holds the stdout/stderr pipes, so communicate() returns only when that
  sleep ends; the test file's fake is a Python script with no grandchild -> immediate. A JVM spawns no child for a
  conversion - see the strace check below). SIGKILL -> folder + running converter left (no code runs: by design,
  G17), late.txt written 6 s later; NEXT START (sweep age patched to 1 s) -> left [].
- `python3 -u F-bridge/kill_harness.py bare SIGINT SIGTERM SIGKILL` (V's 6i shape: a Python that is NOT LODESTAR,
  convert() at top level, no main()): SIGINT clean; SIGTERM / SIGKILL still leave the folder + converter (there is
  no hook outside LODESTAR's main()); the next LODESTAR start sweeps it (left []). => The termination hook is
  LODESTAR's; another host process importing the bridge must call mpp_bridge.stop() on its own way out.
- `python3 -u F-bridge/bridge_attack.py` (V's script): section 6e -> NO LEAK row (17 'ok'); the 3 FINDINGS rows at
  the end are V's own documented false positives (the IBM J9 expectation; '-Djava.io.tmpdir=' and '-cp' matching
  the bridge's OWN argv items) - unchanged from V's run.
- V-02: a scratch archive built from current src with the builder's own build() (F-bridge/pyz-new/LODESTAR.pyz,
  bridge member == src: True; the committed lodestar/LODESTAR.pyz is NOT rebuilt - brief) ->
  `ARCHIVE=$PWD/pyz-new/LODESTAR.pyz bash F-bridge/repro_walk.sh` under /root/.local/bin/python3.10:
  "available: False | java: None | mpxj: None", reason "The .mpp converter was not found: ...", NO marker file
  (the planted program never ran; the script's own `cat` of the marker then fails, exit 1 - its plant dir removed
  by hand). V's ORIGINAL repro_walk.sh copies the COMMITTED archive, so it keeps reporting the planted run until
  the lead rebuilds the archive.

## Tests added after GREEN, each with its own teeth (03:35-03:45Z clock time; my earlier 04:xx stamps were
## estimates - the container clock reads 03:xx)
- test_ctrl_c_in_the_thread_that_converts_ends_the_converter_too (child: convert() in its main thread, SIGINT):
  regression pin for the Popen rewrite (subprocess.run killed on Ctrl+C; my _converter must too) - teeth M10.
- test_a_pinned_converter_brings_no_java_of_its_neighbours - teeth M25.
- test_the_stop_hook_takes_only_signals_at_their_default_mutes_them_and_puts_them_back - teeth M15, M16.
- PIN STRENGTHENED (never loosened): test_a_converter_that_hangs_is_stopped_and_said now also asserts the
  conversion returned < 10 s (a converter merely waited out takes its own 30 s) - teeth M11.

## Mutation campaign (03:46-03:54Z) [E] `python3 -u F-bridge/mutate_bridge.py` (results F-bridge/mut/results.tsv)
Scratch tree F-bridge/mut/src = copy of src; PYTHONPATH precedes the editable .pth (BASE prints the scratch
module's __file__). FIRST TWO RUNS INVALID (kept as results.invalid-run1.tsv / results.run2-partial.tsv): the
scratch tree was NOT a checkout of this repository, so under G16 the child LODESTARs found no converter and
the kill tests failed for that reason - fixed by giving the scratch tree the checkout layout
(mut/tools/lodestar/build_lodestar.py marker + mut/tools/mpxj -> the repo's tools/mpxj). LESSON for the lead:
any harness that runs the bridge from a COPY of src must lay out the checkout (or pin LODESTAR_MPXJ).
BASE on the scratch tree: 146 passed, 2 failed = test_a_real_mpp_converts... and
test_from_a_source_checkout_the_vendored_converter_is_found, both pin the REAL repo's tools/mpxj path (the
scratch finds mut/tools/mpxj) - layout, not a mutant; excluded from every verdict below.
| id | mutation | red by name |
|---|---|---|
| M01 | sweep: no age rule | test_the_sweep_removes_only_old_private_folders_of_this_users_making |
| M02 | sweep: no owner rule | test_the_sweep_leaves_another_users_folder_alone |
| M03 | sweep: any name with the prefix | test_the_sweep_removes_only_old... |
| M04 | sweep: takes a folder in use | test_the_sweep_removes_only_old... |
| M05 | sweep: no directory check | SURVIVED - EQUIVALENT by design (rmtree itself refuses a link and a file; whole file run) |
| M06 | convert() does not sweep | test_the_next_conversion_sweeps_what_a_killed_lodestar_left |
| M07 | stop() kills nothing | test_stop_ends_a_conversion... + the three stopped-mid-conversion [SIGTERM/SIGINT/SIGHUP] |
| M08 | stop() leaves a stranded folder | test_stop_removes_a_folder_its_conversion_did_not_remove_in_time |
| M09 | stop() lets new conversions start | test_stop_ends_a_conversion... (30 s: the new one ran) |
| M10 | Ctrl+C does not kill the converter | test_ctrl_c_in_the_thread_that_converts_ends_the_converter_too |
| M11 | a timeout waits the converter out | test_a_converter_that_hangs_is_stopped_and_said |
| M12 | main() never calls stop() | stopped-mid-conversion [SIGHUP][SIGINT][SIGTERM] |
| M13 | main() installs no hook | stopped-mid-conversion [SIGHUP][SIGTERM] ([SIGINT] passes, as it must) |
| M14 | main() does not sweep at start | test_a_killed_lodestars_folder_stays_only_until_the_next_start_sweeps_it |
| M15 | the hook takes an ignored signal | test_the_stop_hook_takes_only_signals_at_their_default... |
| M16 | the hook does not mute | test_the_stop_hook_takes_only_signals_at_their_default... |
| M17 | no pass for a sticky folder above | test_a_sticky_folder_above_the_converter_like_tmp_is_no_door |
| M18 | folders above not judged | ...another_user_can_change...[the folder above] (re-run by hand: the driver's regex cut the id at its space) |
| M19 / b / c / d | every group the owner's own / name / members / primary not read | the matching group params, each alone |
| M20 | version asked before the judgment | test_a_java_another_user_can_change_is_never_run_not_even_asked_its_version |
| M21 | a pin judged at its link's path | killed by that test's MESSAGE (it names the real program); the refusal itself is equivalent (_foreign_writer resolves again) |
| M22 / M22b | relative LOCALAPPDATA / HOME accepted | installs [Windows] / [Linux][macOS] |
| M23 | checkout without its builder | checkout-exact + from-source-exact |
| M24 | any archive name or folder | test_a_checkout_is_recognised_by_its_exact_layout_and_nothing_else |
| M25 | a pinned converter brings its neighbour jre | test_a_pinned_converter_brings_no_java_of_its_neighbours |
| M28 | a name's control characters kept | hostile-name x6 |
| M29 | over-cap size rounded to MB (the reader's V-11 shape) | over-cap x4 (all four params; my expectation string '[64' was wrong, the ids are byte counts) |
| M30 | (observed for real) a non-Throwable in the table | the REAL-JVM probe: 'org.mpxj.ProjectCalendarException': 'not-throwable' |
| M31 | a measured class dropped | test_the_class_table_holds_every_class_the_real_converter_was_seen_to_throw |
| M32 | the converter not listed as live | test_stop_ends_a_conversion... |
| M34 | any captured word named (V-03 back) | no-word-of-stderr x6 |
| M35 | pins not read | pinned-java x4 |
Tally: 33 mutants; 31 killed by the named tests; M05 equivalent by design; M21 killed by the message pin only.

## The brief's remaining checks (03:54-03:57Z) [E]
- `python -u -m pytest tests/ai/test_txlog_law1.py tests/test_windowless_subprocess.py -q -p no:cacheprovider`
  -> 9 passed. Census pin's teeth: a copy of src with `socket.socket(` planted in the bridge -> the MODULE SET
  stays equal (the old census would stay green) and the new token pin goes red.
- `python -u -m pytest tests/lodestar/test_lodestar_pyz.py -q -p no:cacheprovider` -> 2 failed, 32 passed: ONLY
  the lockstep pair (test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim), naming lodestar/__main__.py,
  lodestar/mpp_bridge.py (mine) and reports/schedule_read.py (F-reader's). The lead rebuilds the archive.
- A scratch archive built from src (builder's build()) run as `python -I -S LODESTAR.pyz --no-browser
  --no-shortcut --port 47862` under REAL 3.10.20 and 3.13: starts (the archive's foreign-module check passes),
  SIGTERM -> exit 0, last line "LODESTAR stopped."; a lodestar-mpp-* folder whose mtime was set 1,000 s back but
  whose ctime is now is KEPT (the age is max(mtime, ctime): touching a folder cannot make it look old).
- `python -m mypy src/` -> Success, 193 files. `bandit -q -r src` -> exit 0 (its warnings are web/system.py's
  pre-existing nosec notes). ruff check + format --check on my 4 files: clean.
- Under /root/.local/bin/python3.10 -I -S (src on the path): import + capability() -> available True, java
  /usr/lib/jvm/java-21-openjdk-amd64/bin/java (the REAL path), mpxj = the repo's tools/mpxj via the recognised
  checkout, 0.11 s, no non-std module; sweep() -> [].
- strace -f -e trace=execve,vfork,fork on one real conversion of Project5.mpp: ONE execve (java itself) - the
  converter starts no child, so no grandchild can hold its pipes (the 4.78 s in kill_harness is V's bash fake).
- FINAL: `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py tests/ai/test_txlog_law1.py
  tests/test_windowless_subprocess.py -q -p no:cacheprovider -rs` -> 157 passed in 23.94s, exit 0, no skip
  (148 bridge tests here; CI has no python3.10 -> 147 collected there).
- Final hashes: mpp_bridge.py dcf31f1a..., __main__.py c82ff84d..., test_lodestar_mpp_bridge.py 7e1055b9...,
  test_txlog_law1.py 9a97babd.... The lead's checkpoint 9aecdf48 (03:50Z) holds all of it but the last
  docstring sharpening of mpp_bridge.py (what the POSIX rule judges for the converter).

## Windows, console closed (G17) — REASONED, UNVERIFIED (nothing Windows here)
The UCRT turns every console control event but Ctrl+C into SIGBREAK; LODESTAR now handles SIGBREAK, so
Ctrl+Break ends it the Ctrl+C way (clean). Closing the console window (CTRL_CLOSE_EVENT) also arrives as
SIGBREAK, but the CRT's handler only trips Python's flag and returns TRUE, and for close/logoff/shutdown Windows
then terminates the process at once — Python's main thread never runs the handler: a HARD KILL. The converter,
started with CREATE_NO_WINDOW, has no console, gets no close event and runs on until it finishes (no timeout
once LODESTAR is gone). The private folder stays until the first sweep that finds it older than SWEEP_AFTER_S
(300 s): the next start or conversion after that (one within 5 minutes keeps it - it could be another
LODESTAR's live conversion). Windows specifics: the sweep has no owner rule there (st_uid is 0; the per-user
%TEMP% is the boundary - in a SHARED TEMP another user's aged lodestar-mpp folder could be removed if its ACL
lets this user delete it); a file an orphan JVM still holds cannot be deleted (sharing violation) -> the sweep
leaves the folder and tries again; a junction is never followed (FILE_ATTRIBUTE_REPARSE_POINT skip + rmtree's
own refusal). pythonw (no console): no console events at all; Task Manager's End task = TerminateProcess = hard
kill. The POSIX owner/mode rule is not applied on Windows (ACLs not read).

## Pins moved (file::test - old -> new - why)
1. test_lodestar_mpp_bridge::test_the_converter_is_looked_for_in_the_documented_order - "tools above" (any
   ancestor) -> the checkout (exact layout) + the three install roots - G16.
2. ::test_java_is_looked_for_in_the_documented_order - converter found by the walk (root/tools/mpxj) ->
   tools/mpxj beside the archive (its tools/jre) - no walk.
3. ::test_an_old_java_early_in_the_order_does_not_hide_a_usable_one_later - its "a pin too old is passed over
   the same way" half removed; G15's own tests now pin the opposite (refused by name); the PATH half kept + the
   reason check - G15 (the lead's ruling on A2's D-3 flag).
4. ::test_the_converter_is_started_with_exactly_this_and_nothing_of_the_operators_name - run() kwargs ->
   Popen kwargs {stdin DEVNULL, stdout PIPE, stderr PIPE, creationflags, cwd} + one wait, timeout 180 - the
   converter must be visible to stop().
5. ::test_a_failing_converters_message_carries_no_folder_and_no_word_of_the_file - spy.answers[-1].stderr ->
   spy.stderr[-1] - stderr now comes through Popen.communicate.
6. ::test_a_message_carries_the_last_part_of_the_name_printable_and_short - + a tmp temp folder - every
   convert() sweeps first (hermetic).
7. ::test_a_folder_that_will_not_go_is_said_never_kept_quiet - the module-`time` stand-in gains time() and
   monotonic() - convert() reads the clock (sweep). Assertions unchanged.
8. ::test_a_converter_that_hangs_is_stopped_and_said - STRENGTHENED: returns < 10 s.
9. ::test_the_module_is_python_3_10_and_imports_only_these_standard_modules - + grp, pwd, stat, threading.
10. ::test_inside_an_archive_the_folders_beside_it_are_found_and_a_file_converts - PROBE.pyz -> lodestar/
    LODESTAR.pyz; + a 'stranger' step (ancestor tools/mpxj + tools/jre: not looked at, nothing runs) before the
    'checkout' step (the builder marker added); HOME pinned for the child - G16, under 3.13 and real 3.10.
11. ::test_in_the_same_layout_both_bridges_find_the_same_java - LODESTAR in a checkout (as_checkout) so both
    bridges' portable Java is <repo>/tools/jre - no walk.
12. fixture `machine`: HOME -> tmp; fresh _LIVE / _STOPPED per test. `Spy`: also records Popen starts.
13. tests/ai/test_txlog_law1.py::test_every_transport_primitive_lives_in_a_pinned_module - + the bridge's token
    set {subprocess.run(, subprocess.Popen(} (there was no token pin to move; one added - strengthening).

## Deviations (each with its reason)
- SIGHUP (POSIX terminal closed) and SIGBREAK (Windows Ctrl+Break) handled beside SIGTERM, each only when at
  SIG_DFL (nohup's SIG_IGN respected) - the POSIX analogue of a closed console CAN be handled.
- The POSIX rule also judges the program FILE and the converter's class + jars, not only folders (an owner who
  kept a hard link could rewrite a jar in a folder that is the operator's).
- A Java is RUN by the real path that was judged (closes a check-then-use gap through a link); Capability.java
  is that real path.
- After stop(), convert() refuses for the rest of the process (no conversion may start once LODESTAR stops).

## STATUS: DONE (03:58Z). Nothing in progress. Next step is the lead's (rebuild the archive; findings below).
