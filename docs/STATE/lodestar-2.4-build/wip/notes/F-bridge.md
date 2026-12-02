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

| item | reproduced on pristine? | red test (cmd) | fix | green |
|---|---|---|---|---|
| V-03 class capture | | | | |
| V-11 over-cap msg  | | | | |
| G15 explicit pin   | | | | |
| V-02 / G16 walk    | | | | |
| V-01 / G17 kill    | | | | |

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

IN PROGRESS: mutation teeth for the weak reds and the pins that were green on the pristine module.
EXACT NEXT STEP: write F-bridge/mutate_bridge.py (in-memory mutants, one pytest per mutant).
