# A-verify — independent re-verification of stage A's fixes (F-bridge, F-reader)

Started: 2026-12-02 (UTC clock below per step). Model: Opus 5.5. No predecessor (notes file did not exist).
Owns ONLY lodestar/LODESTAR.pyz. Edits no other file; faults are REPORTED with reproducers.

## Plan (steps)
1. Read CONTRACT, STAGE-RULES (done), V.md, F-bridge.md, F-reader.md; git state.
2. Rebuild archive: python tools/lodestar/build_lodestar.py; then --check.
3. Attack F-bridge claims (V-01/G17, V-02/G16, V-03, V-11, G15) with V's reproducers + own.
4. Attack F-reader claims (G14, V-04, V-05/G18, V-06, V-08) with V's reproducers + own.
5. One process at a time: V/parity.py; tests/reports/test_schedule_read.py; tests/reports/test_schedule_slack.py;
   tests/lodestar/test_lodestar_mpp_bridge.py; tests/lodestar/test_lodestar_pyz.py; tests/ai/test_txlog_law1.py;
   tests/test_windowless_subprocess.py; tests/guards.
6. Archive under /root/.local/bin/python3.10 -I -S from an empty folder (capability(): unavailable, nothing run).
7. Return.

## Log
- 03:58Z step 1 DONE: read CONTRACT, STAGE-RULES, V.md, F-bridge.md, F-reader.md. Tree HEAD 358e42a9; `git status`: M mpp_bridge.py only
  (F-bridge's last docstring). Hashes equal the fixers' final hashes: mpp_bridge dcf31f1a, __main__ c82ff84d, schedule_read 27d59d35,
  schedule_slack b702e2c1, bridge test 7e1055b9, read test 50fdb49a, slack test a0cfba1c, txlog a97babd (9a97babd).
- 03:59Z step 2 DONE: archive RED before: `python tools/lodestar/build_lodestar.py --check` -> 'stale', exit 1 (old 7a2fef14, kept at
  A-verify/LODESTAR.pre-rebuild.pyz). Rebuilt: 'wrote lodestar/LODESTAR.pyz (1,371,889 bytes, 57 members)' exit 0; --check -> 'current', exit 0;
  new sha256 241a81a2.... 
- 04:03Z V-02 red/green (A-verify/repro_walk.sh = F-bridge's copy + a no-marker line; archive copied as LODESTAR.pyz):
  RED `ARCHIVE=A-verify/old/LODESTAR.pyz bash A-verify/repro_walk.sh` (pre-rebuild 7a2fef14, real 3.10.20) -> available True,
  java = planted .../plant/tools/jre/bin/java, marker 'planted program ran as root with args: -version'.
  GREEN rebuilt archive (241a81a2) -> 'available: False | java: None | mpxj: None', 'NO MARKER: the planted program never ran'. HELD.
- 04:06-04:12Z G17 own harness A-verify/kill/harness.py: REBUILT ARCHIVE under real 3.10.20 -I -S, LODESTAR's main() in the main thread +
  a DAEMON thread calling convert() (the request-thread shape), single-process Python fake JVM pinned by LODESTAR_JAVA (A-verify/kill/fake/java),
  converter found by the checkout rule, private TMPDIR per case.
  RED control (pre-rebuild archive + PIN_MPXJ): TERM exit -15, folder {converted.xml,input.mpp,mpxj123.dat} left, converter alive, late.txt later;
  INT exit 0 but converter alive. => the harness has teeth.
  GREEN: TERM / HUP / INT / TERM+TERM / TERM+INT / INT+INT / HUP+INT (no delay): exit 0, 'LODESTAR stopped.', folder gone, converter dead. HELD.
  VERSION-TERM (SIGTERM while `java -version` hangs 8 s): no folder; the `java -version` child outlives LODESTAR (no data; not the converter). NOTE only.
- 04:12-04:16Z FINDING AV-01 (G17 / F-bridge's 'the first signal mutes the rest, so a second one cannot cut the clean-up short'):
  SIGINT is NOT among the muted signals. A Ctrl+C that lands while stop() waits for the conversion to remove its folder raises
  KeyboardInterrupt out of stop(); main() dies (exit -2, traceback in threading.wait), finalization halts the daemon thread mid-rmtree, and
  TemporaryDirectory's at-exit finalizer was already detached by cleanup() -> the private folder STAYS (until a sweep >= 300 s later).
  Realistic 3-file folder: SIGTERM then SIGINT 0.5 ms later -> left ['input.mpp','mpxj123.dat'] (the schedule's copy) (double-signal-sweep.log).
  Deterministic with a slower removal (fake writes 3000 files; stands for a scanner-held file / _discard's 1.5 s retries on Windows):
  `cd A-verify/kill && FAKE_FILES=3000 SECOND_DELAY=0.003 python3 -u harness.py INT+INT TERM+INT` -> 8/8 runs (delays 1-12 ms) LEFT the folder
  (double-signal-3000.log). Control: TERM / INT / TERM+TERM with 3000 files -> CLEAN (single-signal-3000.log).
- 04:11Z SIGKILL (harness KILL): folder {converted.xml,input.mpp,mpxj123.dat} + orphan converter left (by design, G17); late.txt at +4 s.
  Next start (A-verify/kill/nextstart.py, real clock, nothing patched) at age 3 s and 168 s: KEPT (by design, < 300 s). PENDING: re-run after age > 300 s.
- 04:13-04:18Z FINDING AV-02 (G16 POSIX rule blind to POSIX ACLs): no setfacl here, so ACLs set via the kernel xattr (A-verify/posix/posix_acl.py;
  kernel enforcement verified: nobody rewrites an ACL'd file, is denied on a plain 644 twin).
  `cd <repo> && python3 -u A-verify/posix/acl_poc.py <mode>` (copy of tools/mpxj pinned by LODESTAR_MPXJ; user nobody = forked child that drops to
  65534 and reaches the jar through a directory fd; rewrite IN PLACE so the owner stays root; real JVM; real .mpp 'Jacked Up Schedule 1.mpp'):
    none  : judged OK; nobody DENIED; convert returned 71,836 bytes; no marker. (baseline)
    other : chmod 666 -> REFUSED by name ('...mpxj-16.2.0.jar can be changed by another user...'); no marker. (red control: the rule has teeth)
    acl   : user:65534:rw on lib/mpxj-16.2.0.jar (mode shows 0664 = mask; owning group root, root's own group, no members) -> judged OK BEFORE and
            AFTER nobody's rewrite; capability True; convert ran the JVM; MARKER: 'a class user nobody wrote ran inside the converter as
            user.name=root'. => code written by another user ran as the operator. Mechanism: _open_to_others reads only mode bits; with an ACL the
            group bits are the MASK, and _owners_own_group vouches for the owner's private group, so a named-user ACL entry is never seen.
- 04:18-04:22Z FINDING AV-03 (G16 / 'a Java another user can change is never run'): the rule judges the java PROGRAM and the folders above it,
  never the runtime it loads. `cd <repo> && python3 -u A-verify/posix/jre_poc.py <755|777|acl>`: a jre folder (bin/java = copy of the real
  launcher, RPATH $ORIGIN:$ORIGIN/../lib; lib = a real folder of links to the JDK's lib), LODESTAR_JAVA pinned to it; user nobody replaces
  lib/libjli.so with a library (constructor writes a marker + stubs for the 9 JLI symbols); root calls capability().
    755 : judged '' ; nobody DENIED; capability True; no marker. (baseline)
    777 : judged '' (lib not judged); nobody replaced it; capability False ('its version could not be read') BUT MARKER: 'a library user
          nobody planted ran inside the java the bridge asked, as uid 0' -> capability() ALONE ran another user's code as root.
    acl : same with lib mode 0755 + user:65534:rwx (shows 0775) -> MARKER as uid 0.
  (first try without the JLI stubs: 'symbol lookup error ... undefined symbol: JLI_Launch' = the planted lib WAS loaded; BIND_NOW stopped the
  constructor - the stubs make the constructor run.)
- 04:15Z FINDING AV-04 (note; docstring 'for the converter everything the JVM loads code from ... the class and every jar'): the judged set is
  narrower than the class path. (a) `python3 -u A-verify/posix/upper_jar_poc.py`: a real JVM's `-cp 'dir/*'` loads a class only an upper-case
  PROBE.JAR holds; a WORLD-WRITABLE (0666) lib/A.JAR is not judged (glob '*.jar' only) -> accepted; nobody rewrites it in place; the next
  conversion runs nobody's class as user.name=root (A.JAR precedes mpxj's jar in readdir order here). (b) `python3 -u
  A-verify/posix/classes_subdir_poc.py`: a 0777 classes/org sub-folder is not judged; nobody plants classes/org/mpxj/reader/
  UniversalProjectReader.class (owner uid 65534) -> still 'accepted'; classes/ is FIRST on the class path, so nobody's class ran as root
  (deterministic). Precondition: a world-writable entry INSIDE the operator's own converter tree (contrived).
- 04:15Z FINDING AV-05 (note, SIMULATED in memory): `python3 -u A-verify/posix/upg_primary_sim.py`: _owners_own_group reads gr_mem only; an
  account whose PRIMARY gid is the owner's private group (useradd -g alice bob) can write a 0775 alice:alice place, yet the function returns
  True and _open_to_others False. Not executed against real accounts (would need /etc/passwd changes).
- 04:16Z sweep at age 294 s: KEPT (correct, < 300 s).
- 04:16Z G17 hard-kill half HELD for real: `python3 -u A-verify/kill/nextstart.py A-verify/kill/tmp/KILL` at folder age 307 s (real clock, rebuilt
  archive, 3.10, nothing patched) -> 'after start-up : []'. (At 3 / 168 / 230 / 294 s it was kept, as designed.)
- 04:17Z V-11 reader half STILL OPEN (nobody owned it: F-bridge handed it to the reader; F-reader's return does not mention it):
  `R.read_mspdi(b' ' * (MAX_SCHEDULE_BYTES + 1))` -> 'The file is 64.0 MB; a schedule of at most 64 MB can be read.' (schedule_read.py:1344-1345, :.1f of MiB).
- 04:18-04:20Z V-03 red/green with V's own script (A-verify/b6e/bridge_attack.py = V's, folder repointed; LODESTAR_MPXJ pinned):
  RED pre-fix bridge (old archive on PYTHONPATH; its bridge sha 0575561f == 95d39c5a's) -> 3 LEAK rows (acme.secret.ZQXCANARY7781,
  project.codename.FalconZQXCANARY7781, secret.codename.ZQXCANARY7781Plan). GREEN current -> 0 LEAK; the 3 'FINDINGS' left are V's documented
  false positives (IBM J9 expectation; '-Djava.io.tmpdir=' / '-cp' matching the bridge's own argv). HELD.
- 04:21Z G15 (A-verify/g15/g15.py, 10 cases, fake + real JVM): Java-11 pin refused by name with a good Java on JAVA_HOME/PATH; SF_JAVA named
  when LODESTAR_JAVA unset or EMPTY; first set pin wins; JDK folder pin -> real path; /nonexistent named; nobody-owned java and a root-owned LINK
  to it refused and NEVER RUN; LODESTAR_MPXJ wrong + SF_MPXJ_HOME good -> refused naming LODESTAR_MPXJ; no pins -> JAVA_HOME's real java. ALL HELD.
- 04:23Z checkout rule from a shared sticky (1777) folder: operator's <shared>/lodestar/LODESTAR.pyz (rebuilt archive, 3.10 -I -S), planted
  <shared>/tools/{lodestar/build_lodestar.py, mpxj, jre/bin/java} OWNED BY nobody -> 'The .mpp converter at <shared>/tools/mpxj cannot be
  used ...'; planted java never ran. HELD on POSIX (denial only). Control: the same tree owned by root IS taken and its java RUN -> the
  grandparent reach rests on the owner rule alone; on Windows (no owner rule) a 'C:\lodestar\LODESTAR.pyz' would take C:\tools\... that any
  signed-in user can create (REASONED, UNVERIFIED - note AV-06).
- 04:27Z G14 own field sweep A-verify/sweep/field_sweep.py (independent driver: EVERY leaf element path of a real MSPDI x 38 hostile texts
  incl. Unicode digits, '1_0', ' 7 ', 1E400, 30-digit numbers, basic-ISO dates, '24:00'; product = parse_mspdi_text(bytes.decode('utf-8-sig',
  'replace')), ANY exception = not read; reader ScheduleError = refused, other exception = CRASH; both read -> tests' _disagreements + own
  check). commercial_construction.xml (41 paths, occ 1): EQUAL 1027, BOTH-REFUSE 488, EXTRA 4, DIFF 39, VIOLATION 0, CRASH 0.
  EXTRA = StartDate '20260101T080000' (named kind 5) + LinkLag 1E400 / +-10^30 (named: lag > 10^9 min). DIFF = basic-ISO dates the reader
  does not read (task Start/Finish/StatusDate: noted, documented) + Baseline/Number junk (product's 'else the first' fallback; see below).
  RUNNING (background id b7nmzhfy1): EVM1 occ 2 -> A-verify/sweep/evm1.log. NEXT: P5R (Project5 reduced, timephased data).
- 04:33Z EVM1 sweep (216 paths, occ 2, 14,022 runs, 141 s): EQUAL 12,334, BOTH-REFUSE 1,604, EXTRA 7, DIFF 77, VIOLATION 0, CRASH 0. EXTRA all
  named kinds (StartDate basic-ISO = kind 5; LinkLag 1E400 / +-10^30 = lag > 10^9 min). DIFF only (a) basic-ISO '20260101T080000' dates
  (Start/Finish/StatusDate noted; Baseline Start/Finish shown as stored, no note) and (b) Baseline/Number junk = the product's 'else the
  first block' fallback, deliberately not copied and pinned by test_the_products_first_block_fallback_for_a_baseline_is_not_copied. HELD.
- 04:40Z V-04 own sweep `python3 -u A-verify/lag/lagcodes.py` (V's mk.py builder; EVERY LagFormat -5..110 + none + 999 + 2**31 x {4800 tenths ON
  the trace, OFF the trace, zero}; 357 cases; replica vs engine to the minute and the day): answered ON the trace = exactly {none, 3, 5, 7, 9,
  11, 35, 37, 39, 41, 43}; every answer == engine; off-trace and zero always answered; BAD 0. RED control (in memory: working set widened by
  the elapsed codes, V's R05g shape): BAD 11 ('ANSWERED an elapsed/percent lag'). HELD.
- 04:44Z V-05/G18 + V-06 own sweep `python3 -u A-verify/round/rounding.py`: every duration 0..2400 min x day 480/600/450/510/1440 x
  DurationFormat -5..110 (cycled; incl. -1) + TotalSlack tenths (negative, half tenths) + format_days -3000..3000: 54,015 values vs an
  independent oracle (elapsed iff the PRODUCT's duration_is_elapsed; model.units.minutes_to_days half-up; product's stored_total_float_minutes)
  -> BAD 0 (449 exact ties, 1,260 elapsed). RED control (in memory: _trim and format_days half-even) -> BAD rows ('1.12 d' vs 1.13). HELD;
  the -1 sentinel bug is fixed (code -1 in the population, shown in 'd' with the product's value).
- 04:48Z census pin teeth (tests/ai/test_txlog_law1.transport_sites on a scratch copy of src, A-verify/census): pristine GREEN;
  + `socket.socket(` in the bridge -> RED (bridge tokens); + `urllib.request.urlopen(` -> RED. HELD. (V-09's aliased-import blind spot,
  `from subprocess import check_output as co`, stays GREEN - pre-existing, not this unit's fix.)
- CLOCK NOTE (04:26:08Z by `date -u`): my log stamps after 04:16Z were ESTIMATES and run ahead of the real clock; the file mtimes under
  A-verify/ are the record. From here on every stamp is read from `date -u`.
- 04:26Z P5R sweep (Project5 reduced to 16 tasks + their 25 assignments, all resources and calendars; base: both read, 0 disagreements;
  208 leaf paths, occ 2) still RUNNING (background bz3owj1ag) -> A-verify/sweep/p5r.log. Next: markup_sweep.py (comments/CDATA/PI/char-refs/
  duplicate elements) once it ends.
- 04:26Z P5R sweep done (208 paths, occ 2, 225 s): EQUAL 12,103, BOTH-REFUSE 1,265, EXTRA 7, DIFF 77, VIOLATION 0, CRASH 0.
  EXTRA = lag > 10^9 (named) + StartDate basic-ISO (kind 5); DIFF only the two known classes. Calendar junk: the product degrades the
  project calendar to its 8h default (logged) and the reader reads the same calendar (0 DIFF). G14 sweep total over 3 bases:
  30,606 runs, VIOLATION 0, CRASH 0, every EXTRA of a named kind. HELD.
- 04:27Z markup sweep (A-verify/sweep/markup_sweep.py; 465 leaf paths x 11 same-value variants: comment before/after/split, CDATA,
  PI split, char refs, newline padding, duplicate element after/before (junk), after (same), empty duplicate before): 5,115 runs, EQUAL 5,019,
  BOTH-REFUSE 90, DIFF 6 (all Baseline/Number duplicates = the pinned first-block fallback), VIOLATION 0, CRASH 0, EXTRA 0. HELD.
- 04:28Z PARITY small (V/parity.py all, 20 tracked fixtures < 1 MB, decompressed to unique names in A-verify/parity/):
  792 targets, 21,072 slack values (14,196 non-zero), 0 trace / minute / day mismatches, 0 refusals; 2 'faults' = CALENDAR SET on the two
  Hard_File fixtures = the documented V-08 deviation (product [1,3,6,8,10,12] vs reader [1,10,12]). Log A-verify/parity/small.log.
- 04:28Z PARITY large (V/parity.py 150, 9 tracked fixtures > 1 MB): 1,150 targets, 54,266 values (42,934 non-zero), 0 trace / minute /
  day mismatches, 0 refusals; 9 'faults' all CALENDAR SET (V-08). TOTAL over the 29 tracked fixtures: 1,942 targets, 75,338 slack values,
  0 slack mismatches, 11 CALENDAR SET (documented) = F-reader's numbers exactly. HELD. Log A-verify/parity/large.log.
- 04:30Z insertion sweep (A-verify/sweep/insert_sweep.py): the product-read elements NO base carries (Assignment/LevelingDelay;
  Resource OvertimeRate scalar; AvailabilityPeriod From/To/Units; Rates/Rate RateTable/RatesFrom/RatesTo/StandardRate/OvertimeRate in the row
  in force AND the row not in force; Project/Company) x 38 hostile texts x EVM1 + P5R: 1,216 runs, EQUAL 953, BOTH-REFUSE 263, VIOLATION 0,
  CRASH 0, EXTRA 0, DIFF 0. Effectiveness checked per case: negative in-force rate / units -> product ImporterError and reader 'carries a
  <StandardRate> below zero' (by name); negative not-in-force row -> both read. HELD.
- 04:31Z TESTS (one process at a time, exit code captured from pytest itself, -rs):
  tests/reports/test_schedule_read.py 262 passed 13.35 s exit 0 | tests/reports/test_schedule_slack.py 127 passed 19.96 s exit 0 (= F-reader's 389)
  tests/lodestar/test_lodestar_mpp_bridge.py 148 passed 23.82 s exit 0 | tests/lodestar/test_lodestar_pyz.py 34 passed 10.99 s exit 0 (lockstep
  green after my rebuild). Lockstep red/green with the test's own _lockstep_problem: pre-rebuild archive -> 'members that differ:
  .../lodestar/__main__.py, .../lodestar/mpp_bridge.py, .../reports/schedule_read.py'; committed archive -> None.
- 04:34Z tests/ai/test_txlog_law1.py 8 passed exit 0 | tests/test_windowless_subprocess.py 1 passed exit 0 | tests/guards 412 passed,
  2 skipped (test_loopback_allowlist.py:309, the test's own urlparse round-trip skip; tests/guards and ai/ unchanged since base 78685917) exit 0.
- 04:34Z ARCHIVE under /root/.local/bin/python3.10 -I -S from an EMPTY folder (A-verify/empty-run: the rebuilt archive alone; probe
  outside it; strace -f execve; JAVA_HOME + /usr/bin/java present): capability() available False, 'The .mpp converter was not found: there is
  no mpxj folder beside LODESTAR ...', 0.25 s; sweep() []; no non-std-lib module; execve = env + python only -> NOTHING RUN. RED control:
  LODESTAR_MPXJ pinned -> a java execve appears (the count can see a run). The archive itself from that folder: --version 'LODESTAR 2.2.1'
  (not yet bumped: stage F), started, GET /onepager 200 (37,611 bytes), SIGTERM -> 'LODESTAR stopped.', no lodestar-mpp folder left. HELD.
- 04:34Z AV-02 scope check on the Java side (A-verify/posix/jre_bin_acl_poc.py): an ACL (or 0777) on jre/bin alone does NOT let nobody
  in - a REPLACED bin/java is a new file owned by nobody and is refused by name, never run (both variants). So AV-02's deterministic path
  needs the ACL on a judged FILE (in-place rewrite keeps the operator's ownership - the converter-jar POC); a directory-only ACL leaves a
  swap race between the judgment and the JVM's lazy jar loading (reasoned, not run).
- 04:34Z 3.10 vs 3.13 (V's dump310.py copy at A-verify/py310): every public function of schedule_read / schedule_slack / mpp_bridge over 5
  fixtures (Project5, EVM1, TP1, jacked_up_1, Hard_File; 150 targets): 3.10.20 -I -S importing FROM THE REBUILT ARCHIVE and 3.13.18 from src
  -> both 'lines=17713 sha256=4199303d...', cmp IDENTICAL, no third-party module. HELD.
- 04:35Z STATICS: ruff check + format --check on the 8 changed files: clean (exit 0). mypy src/: 'Success: no issues found in 193
  source files' exit 0. bandit -q -r on the 4 changed modules: exit 0, silent. WHOLE TREE as CI runs it: 'ruff check .' exit 1, 368 errors;
  'ruff format --check .' exit 1, 18 files - ALL in docs/STATE/lodestar-2.4-build/wip/attack-A (committed by the lead in f04dbe42); with that
  folder excluded both exit 0. => F-reader's CI warning CONFIRMED (finding AV-07, for the lead).
- 04:35Z G17 write phase (A-verify/kill/writephase.py, rebuilt archive, 3.10): SIGTERM the moment the private folder appears, while
  the daemon thread writes a 60 MB input (folder held input.mpp, 0 bytes so far): 3/3 runs exit 0, thread 'LODESTAR is stopping, so the .mpp
  was not converted.', 'LODESTAR stopped.', TMPDIR empty, converter never started. HELD.
- 04:37Z sweep discrimination (A-verify/sweepcheck/sweep_discrim.py, private TMPDIR, now = +10^6 s): removed ONLY 'lodestar-mpp-abc_e9h1'
  (mine, exact name, old); kept nobody's folder, a FILE, a symlink (its target untouched), upper-case, 9- and 7-char names, a prefixed name,
  another folder and a folder listed live. convert() on refused bytes still swept an old folder first. HELD.
- 04:37Z SIGHUP left IGNORED by the parent (nohup shape) -> the rebuilt archive (3.10) keeps running (GET /onepager 200); SIGTERM then
  -> exit 0 'LODESTAR stopped.'. HELD ('only when left at default').
- 04:39Z V's bridge_attack2.py (copy A-verify/b6e/bridge_attack2.py, LODESTAR_MPXJ pinned) on the current bridge: 6b hanging -version
  2.01 s refused by name; 6c' folder 700 / input 644; 6f hanging converter (timeout patched 2 s): refused by name, nothing left BUT it took
  6.01 s (V's pristine run: 2.01 s); 6i bare shape (no main()): SIGINT clean, SIGTERM/SIGKILL leave folder + converter (expected: no hook
  outside LODESTAR's main()).
- 04:39Z FINDING AV-08 (REGRESSION by the V-01 fix; hard timeout no longer bounds a conversion):  (java = a wrapper
  that runs the 'JVM' as its CHILD without exec, the child holding stdout/stderr 20 s; CONVERT_TIMEOUT_S patched to 2 s in memory):
  pristine (subprocess.run: kill + wait for the PROCESS) 2.01 s; current (_converter: kill + proc.communicate() = wait for EOF on the pipes)
  20.01 s while its message still says 'within 2 seconds'. Both leave the wrapper's child running (kill reaches the direct child only:
  pre-existing). Real-world triggers: non-exec shims (Scoop / Chocolatey shim.exe on Windows - UNVERIFIED here); the real JVM on Linux spawns
  no child (F-bridge's strace).
  AV-08 reproducer (the command lost to a quoting slip above): cd <repo> && PYTHONPATH=A-verify/old/LODESTAR.pyz python3 -u
  A-verify/wrapper/timeout_probe.py pristine ; python3 -u A-verify/wrapper/timeout_probe.py current
  AV-08 G17 angle: `cd A-verify/kill && python3 -u wrapstop.py` (rebuilt archive, 3.10, LODESTAR main() + daemon conversion, java = the
  non-exec wrapper): SIGTERM -> exit 0 after 10.1 s (stop() sat out STOP_WAIT_S: the conversion thread is blocked in communicate()), folder
  removed by stop()'s stranded rmtree, BUT the wrapper's child (the 'JVM') still running after LODESTAR exited.
- 04:40Z (recorded)

## Test-file diffs since 95d39c5a (QC: a pin moves by name, never loosened)
- test_lodestar_mpp_bridge.py 43 -> 69 tests, none removed; two existing tests carry fewer assert statements: the converter-order test
  (7 -> 3 statements, but the new one asserts each of 8 places in a loop: STRONGER) and the old-java test (7 -> 5: its 'a pin too old is
  passed over' half flipped by G15 and pinned the other way elsewhere). test_schedule_read.py 41 -> 48: two names gone = F-reader's two
  RENAMES (G14), both present under their new names. slack 37 -> 40; txlog 8 = 8; pyz 30 = 30. No loosening found.

## STATUS: DONE. Nothing in progress. Archive: rebuilt once 03:59Z (241a81a2..., 1,371,889 bytes, 57 members), --check current at 03:59Z
## and again at 04:40Z; the lead committed it in 8d37378b (04:01Z). I edited no other file.

## Findings (ids for the return)
- AV-01 should-fix  G17 / 'a second signal cannot cut the clean-up short': SIGINT is not muted; a Ctrl+C during stop()'s wait leaves the
  private folder (input.mpp) until a sweep >= 300 s later. kill/harness.py INT+INT TERM+INT (FAKE_FILES=3000 SECOND_DELAY=0.003): 8/8 left it.
- AV-02 should-fix  G16 POSIX rule blind to POSIX ACLs (UPG owner): posix/acl_poc.py acl -> nobody's class ran in the converter as root.
- AV-03 note        the Java runtime (lib/, conf/) is never judged: posix/jre_poc.py 777|acl -> capability() alone ran nobody's libjli.so as uid 0.
- AV-04 note        class-path parts never judged (lib/*.JAR, classes/ sub-folders): posix/upper_jar_poc.py, classes_subdir_poc.py -> code ran as root.
- AV-05 note        _owners_own_group ignores PRIMARY-group members (simulated: posix/upg_primary_sim.py).
- AV-06 note        Windows: checkout rule reaches <archive>/../../tools with no owner rule (reasoned; POSIX reach shown with a root-owned plant).
- AV-07 should-fix  CI: 'ruff check .' 368 errors + 'ruff format --check .' 18 files, all in the committed wip/attack-A (confirms F-reader).
- AV-08 should-fix  REGRESSION: hard timeout no longer bounds a conversion with a non-exec java wrapper (2.01 s -> 20.01 s at a 2 s cap);
  SIGTERM then waits STOP_WAIT_S and leaves the wrapper's child running. wrapper/timeout_probe.py, kill/wrapstop.py.
- AV-09 note        V-11's reader half still open: 67,108,865 bytes -> 'The file is 64.0 MB; a schedule of at most 64 MB can be read.'
- AV-10 note (product, pre-existing, outside LODESTAR; reproduces F-reader's report): importers/mspdi.py reads a UTF-16 no-BOM document with
  a DTD and EXPANDS the entity (task name 'EXPANDED-ENTITY-CANARY'); the reader refuses. Also product crashes: Duration 10^28 min ->
  decimal.InvalidOperation, TotalSlack 10^400 -> OverflowError (reader refuses each by name).
## Memory: nothing came from memory; the two indexed notes were not opened.
- 04:41Z notes closed
