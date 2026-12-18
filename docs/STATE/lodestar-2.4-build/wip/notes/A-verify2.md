# A-verify2 — independent re-verification of round 2 (F2-bridge) + round 1's held results

Started 05:42Z (date -u). Model: Opus 5.5. No predecessor (notes file did not exist; the 'A-verify2' transcript in
agent_tail --list is this agent's own). Owns ONLY lodestar/LODESTAR.pyz. Edits no other file; faults are REPORTED.
Work folder: <scratchpad>/build/A-verify2/

## Start state (05:42Z)
HEAD 7afb1f89 (lead's WIP checkpoint). `git diff --stat`: M __main__.py, mpp_bridge.py, test_txlog_law1.py, bridge test
(vs the checkpoint). Hashes == F2-bridge's final: mpp_bridge 60f5754e, __main__ fe76c04f, schedule_read 0690592b,
bridge test bdf5533d, read test 962d9a95, txlog c415c407; committed archive 241a81a2 (A-verify's round-1 build).

## Plan (steps)
1. Read CONTRACT, STAGE-RULES, A-verify.md, F2-bridge.md (DONE 05:42Z); F-bridge.md / F-reader.md skim for held claims.
2. Rebuild archive once (build_lodestar.py, then --check); keep the pre-rebuild copy.
3. Attack each round-2 fix with A-verify's harnesses + own, on the REBUILT archive under real 3.10 where it applies:
   AV-08 (group kill, bounded waits), AV-01 (SIGINT taken; mute; _remove), AV-02 (ACL parse), AV-04 (judged set),
   AV-05 (primary group), AV-09 (reader sentence), docstring limitations (AV-03/AV-06), census comment.
4. Round 1 held results: V-03 stderr leak (b6e/bridge_attack.py), V-02 planted program (repro_walk.sh), G15 (g15/g15.py),
   single-signal clean-up (kill/harness.py), sweep (sweepcheck/sweep_discrim.py, kill/nextstart.py).
5. Tests one process at a time: bridge, schedule_read, schedule_slack, pyz, txlog, windowless, tests/guards; ruff check . ;
   ruff format --check .
6. Return.

## Log
- 05:42Z step 1 DONE (CONTRACT, STAGE-RULES, A-verify.md, F2-bridge.md read).
- 05:42Z step 2 DONE: archive RED before: `python tools/lodestar/build_lodestar.py --check` -> 'stale', exit 1 (old 241a81a2 kept at
  A-verify2/LODESTAR.pre-rebuild.pyz). Rebuilt: 'wrote lodestar/LODESTAR.pyz (1,387,157 bytes, 57 members)' exit 0; --check ->
  'current (1,387,157 bytes)' exit 0; sha256 fa50fd4a... (== F2-bridge's scratch checkout archive co/, fa50fd4a: the build is deterministic).
- 05:45-05:48Z AV-08 HELD on the REBUILT archive under real 3.10.20 -I -S (A-verify2/run310.py puts the archive first on sys.path;
  harness copies in A-verify2/): `python3.10 -I -S run310.py lodestar/LODESTAR.pyz wrapper/timeout_probe2.py rebuilt` -> 2.01 s at a
  2 s cap, child Z (killed), left []; RED control (pre-rebuild archive 241a81a2): 20.01 s. G17 angle `python3 -u kill/wrapstop.py`
  (rebuilt, checkout rule): SIGTERM -> exit 0 after 0.0 s, left [], wrapper's child 'gone'; RED control (pre-rebuild + LODESTAR_MPXJ):
  10.1 s, child state S (running after LODESTAR exited).
- 05:46-05:48Z AV-01 HELD (harness.py, rebuilt archive, 3.10, FAKE_FILES=3000 FAKE_SLEEP=2): INT+INT and TERM+INT at d = 0/1/3/6/12 ms
  -> 10/10 CLEAN (exit 0, 'LODESTAR stopped.', no folder, converter dead) (kill/green-double-3000.log). RED control (pre-rebuild
  archive + PIN_MPXJ) d = 3/6 ms -> 4/4 LEFT (exit -2, KeyboardInterrupt out of threading.wait; 2,322-2,883 entries left)
  (kill/red-double-3000.log).
  NOTE (UX, pre-existing): the conversion thread's sentence when stop() kills its converter is 'The .mpp converter stopped on
  plan.mpp (exit -9). Open the schedule in MS Project and save it again...' - blames the file; _STOPPING exists but is not used
  for a converter stop() killed. Round 1 printed the same (proc.kill() -> -9).
- 05:49Z AV-01 own refutation attempts (A-verify2/kill/harness2.py, NEW; rebuilt archive, 3.10, FAKE_FILES=10000):
  QUIT+INT = the REAL server's shutdown() (what POST /quit's handler calls) with a converter running, then SIGINT to itself
  1/3/8 ms later -> 3/3 CLEAN (exit 0, 'LODESTAR stopped.', no folder, converter dead); BURST = 30 SIGINTs 0.5 ms apart -> CLEAN.
  RED control (pre-rebuild archive + PIN_MPXJ): QUIT+INT exit -2 (KeyboardInterrupt in stop()'s wait) LEFT 10,003 entries; BURST
  exit -2 LEFT 10,003 entries. HELD.
- 05:49-05:50Z AV-02 HELD (acl_poc.py via run310.py, rebuilt archive, 3.10): none -> judged OK, nobody DENIED, convert 71,836 bytes,
  no marker; other -> refused by name; acl (user:65534:rw, mask rw, mode shows 0664) -> REFUSED by name before AND after nobody's
  in-place rewrite, convert refused, NO marker. RED control (pre-rebuild archive) acl -> accepted, MARKER 'a class user nobody wrote
  ran inside the converter as user.name=root'.
- 05:51Z G17 hard-kill half: `cd A-verify2/kill && FAKE_SLEEP=6 python3 -u harness.py KILL` -> exit -9, folder {converted.xml,input.mpp,
  mpxj123.dat} + late.txt left, converter ran on (by design). nextstart.py at age 7 s -> KEPT (by design). PENDING: re-run after
  05:56:30Z (age > 300 s).
- 05:52-05:54Z FINDING AV2-01 (NEW, pre-existing in round 1, NOT closed by round 2's AV-04 widening): the converter is JUDGED at
  its REAL path but the JVM is handed the path AS GIVEN (_find_mpxj returns abspath(pin), never realpath; _run_converter builds
  -cp from it). A folder holding a LINK on the way to the converter is never judged; whoever can write it swaps the link after
  the judgment and the JVM opens its jars lazily through it.
  Reproducer: `cd /tmp && /root/.local/bin/python3.10 -I -S A-verify2/run310.py lodestar/LODESTAR.pyz A-verify2/posix/link_swap_poc.py 777`
  (shared/ 0777 not sticky, owner root; LODESTAR_MPXJ=shared/current, a root-made link to a root-owned 0755 copy of tools/mpxj;
  user nobody = forked child at uid 65534 working through a dir fd; it polls /proc for '<pin>/classes' in a cmdline and swaps
  the link the moment the JVM starts) -> '1 judgment: accepted' | 'saw the JVM and swapped the link' | MARKER 'a class user
  nobody wrote ran inside the converter as user.name=root'. 2/2 on the rebuilt archive (3.10), 1/1 on the round-1 archive.
  Controls: `... 755` -> swap DENIED (EACCES), convert 71,836 bytes, no marker; `... 777 direct` (the converter folder itself in
  the 0777 folder, no link) -> refused by name. => G16's 'a found converter in a folder another user can write is refused by
  name' does not hold for a converter reached through a link in such a folder. Fix direction (for the fixer, not done here):
  judge AND start the JVM on realpath(home) (one resolution, used for both).
- 05:55Z AV2-01 NESTED form (A-verify2/posix/link_swap_nested_poc.py, derived from link_swap_poc.py): the converter is pinned by
  its own REAL path (no link on the way to it), but lib/mpxj-16.2.0.jar is a link whose target goes through shared/current-jar, a
  root-made link in a 0777 non-sticky folder -> judgment 'accepted' (realpath = ownjars/mpxj-16.2.0.jar, root's 0755 folder),
  nobody swapped shared/current-jar when the JVM started -> MARKER as user.name=root. Control 755 -> swap denied, 71,836 bytes, no
  marker. => resolving the converter folder alone does NOT close AV2-01: every folder that holds a link met while resolving any
  judged path must be judged too (or the JVM must be given only resolved paths, which lib/* cannot be).
- 05:54Z AV-04 HELD (run310.py, rebuilt archive, 3.10): upper_jar_poc -> 'cannot be used: .../mpxj/lib/A.JAR can be changed by
  another user...', no marker; classes_subdir_poc -> '... .../mpxj/classes/org can be changed ...', no marker. RED control (round-1
  archive): both accepted, MARKER as user.name=root.
- 05:56Z AV-05 HELD WITH REAL ACCOUNTS (upgrades A-verify's in-memory simulation to an executed check; A-verify2/av05/av05_real.py):
  inside `unshare -m --propagation private` with /etc/passwd and /etc/group bind-mounted from copies (alice 59001 + private group
  'alice' 59001, no members; bob 59002 whose PRIMARY gid is 59001) and a fresh tmpfs on /srv (nothing outside the namespace
  changed: /etc/passwd 57 lines, /etc/group 49, /srv empty, before and after). Kernel: bob (uid 59002, gid 59001) CAN write
  alice's 0775 alice:alice converter folder. Rebuilt archive (3.10), bridge run AS alice: with bob -> REFUSED by name ('/srv/av05/
  alice/mpxj can be changed by another user'); without bob -> accepted. RED control (round-1 archive) with bob -> accepted.
  Command: `unshare -m --propagation private bash -c "mount -t tmpfs -o mode=0755 tmpfs /srv && mount --bind av05/passwd.bob
  /etc/passwd && mount --bind av05/group.bob /etc/group && python3.10 -I -S av05/av05_real.py <archive> bob"`.
- 05:56Z G17 hard-kill half HELD: nextstart.py on the SIGKILL folder at age 247 s -> KEPT; at age 308 s -> 'after start-up : []'
  (swept), exit 0 'LODESTAR stopped.' (rebuilt archive, 3.10, real clock, nothing patched).
- 05:57-06:00Z FINDING AV2-02 (test DELETED, unreported): round 1's test_a_java_another_user_can_change_is_never_run_not_even_asked_
  its_version is gone from tests/lodestar/test_lodestar_mpp_bridge.py (present in pristine 7e1055b9 and checkpoint f7cdc7c1 05:02Z,
  absent from 7afb1f89 05:18Z and the final bdf5533d; `git diff f7cdc7c1 7afb1f89` shows its def line replaced by
  test_a_converter_an_acl_lets_another_user_change_is_refused_by_name). F2-bridge's 'Pins moved' list does not name it; STAGE-RULES:
  'Never delete a test'. It covered: a PATH Java in a 0777 folder passed over UNRUN while a good one later is used; a pin to it
  refused by name; a LINK in a safe folder to an unsafe program judged where it leads; a 0757 program passed over.
  Proof it matters (A-verify2/oldtest/, A-verify2/mut/): the deleted test, run UNCHANGED against the current module with the
  current file's own fixtures (loaded from its path; nothing in the repo edited): 1 passed (behaviour holds); its teeth: with
  _open_to_others -> False it fails by name. Mutant MJ2 (an UNPINNED Java asked its version without being judged; every message
  unchanged; scratch checkout A-verify2/mut laid out as a checkout): the CURRENT bridge suite -> 2 failed / 212 passed = exactly
  the scratch layout's 2 baseline failures (test_from_a_source_checkout..., test_a_real_mpp_converts... - path artefacts; base
  run 2 failed / 212 passed) => MJ2 SURVIVES the current suite; the deleted test KILLS it ('assert (True, .../shared/java) ==
  (False, None)'). (MJ1, the cruder mutant using _ask_version directly, was killed only through message wording.)
- 06:02Z V-03 (stderr leak) HELD: `LODESTAR_MPXJ=<repo>/tools/mpxj python3.10 -I -S run310.py lodestar/LODESTAR.pyz b6e/bridge_attack.py`
  (V's script, folder repointed to A-verify2/b6e) -> 0 LEAK rows; FINDINGS 3 = V's documented false positives (IBM J9 two-word
  vendor line; '-Djava.io.tmpdir=' / '-cp' matching the bridge's own argv) - normalised log identical to A-verify's green.log but
  for a print truncation. RED control (pre-fix archive A-verify/old, 95d39c5a's): 3 LEAK rows (acme.secret.ZQXCANARY7781, ...).
- 06:02Z V-02 (planted program) HELD: `bash A-verify2/repro_walk.sh` (rebuilt archive, 3.10) -> available False, 'not found ... no
  mpxj folder beside LODESTAR', NO MARKER. RED control (ARCHIVE=A-verify/old/LODESTAR.pyz) -> available True, java = the planted
  tools/jre/bin/java, MARKER 'planted program ran as root with args: -version'.
- 06:02Z G15 HELD: `python3.10 -I -S run310.py lodestar/LODESTAR.pyz g15/g15.py` -> 10/10 HELD (Java-11 pin refused by name with a good
  Java on JAVA_HOME/PATH; SF_JAVA named; empty pin = unset; first set pin wins; JDK folder pin -> real path; /nonexistent named;
  nobody-owned java and a root-owned LINK to it refused and never run; LODESTAR_MPXJ wrong + SF_MPXJ_HOME good -> refused naming
  LODESTAR_MPXJ; no pins -> JAVA_HOME's real java). Teeth: the same harness on the pre-fix archive (A-verify/old) -> 7 BROKEN.
- 06:03Z single-signal clean-up HELD (harness.py, rebuilt archive, 3.10, FAKE_SLEEP=3): TERM / HUP / INT / TERM+TERM / HUP+INT -> 5/5
  CLEAN (exit 0, 'LODESTAR stopped.', no folder after or +5 s later, converter dead) (kill/single-signal.log). VERSION-TERM (SIGTERM
  while `java -version` hangs): no folder ever; the -version child outlives LODESTAR (data-free; same as round 1; F2's finding (2)).
  writephase.py (SIGTERM the moment the folder appears, 60 MB input being written): exit 0, thread 'LODESTAR is stopping, so the
  .mpp was not converted.', TMPDIR empty, converter never started. HELD.
- 06:03Z sweep HELD: sweep_discrim.py (rebuilt archive, 3.10, now = +10^6 s) -> removed ONLY 'lodestar-mpp-abc_e9h1'; kept nobody's,
  a file, a link (target untouched), upper-case, 9/7-char, prefixed, other, live; convert() on refused bytes swept an old folder
  first. Teeth: in-memory mutant (_TMP_NAME widened to 'lodestar-mpp-.+') -> removes 4 (upper, 7-, 9-char too).
- 06:04Z V's attack part 2 (b6e/bridge_attack2.py, repointed; rebuilt archive, 3.10; child via PYTHONPATH=archive): 6b hanging
  -version 2.01 s refused by name; 6c' folder 700 / input 644; 6f hanging converter (bash fake = a non-exec wrapper, cap 2 s): 2.01 s
  (round-1 code took 6.01 s - AV-08's fix restores V's pristine bound), nothing left, fake JVM dead; 6i bare shape (no main()):
  SIGINT clean, SIGTERM/SIGKILL leave folder + converter (expected: no hook outside LODESTAR's main(); as in round 1).
- NEXT: the brief's test files one at a time (bridge, read, slack, pyz, txlog, windowless, tests/guards), then ruff x2.
- 06:05-06:08Z TESTS (one process at a time; `python -u -m pytest <file> -q -p no:cacheprovider -rs`, pytest's own exit code):
  tests/lodestar/test_lodestar_mpp_bridge.py 214 passed 35.99 s exit 0 (no skip) | tests/reports/test_schedule_read.py 263 passed
  14.35 s exit 0 | tests/reports/test_schedule_slack.py 127 passed 20.89 s exit 0 | tests/lodestar/test_lodestar_pyz.py 34 passed
  10.79 s exit 0 (lockstep green after my rebuild; the test's own _lockstep_problem on the pre-rebuild archive -> 'members that
  differ: .../lodestar/__main__.py, .../lodestar/mpp_bridge.py, .../reports/schedule_read.py'; on the rebuilt -> None) |
  tests/ai/test_txlog_law1.py 8 passed exit 0 | tests/test_windowless_subprocess.py 1 passed exit 0 | tests/guards 412 passed,
  2 skipped (test_loopback_allowlist.py:309, the test's own urlparse round-trip skip, as in round 1) 46.49 s exit 0.
  Logs: A-verify2/t-*.log.
- 06:08Z `python -m ruff check .` exit 0 'All checks passed!'; `python -m ruff format --check .` exit 0 '1479 files already
  formatted' (whole tree; AV-07 is closed - the lead removed wip/attack-A in 9694d982).
- 06:09Z the documented limitation, measured end to end (A-verify2/escape/escapestop.py = wrapstop.py with a wrapper whose 'JVM'
  runs under setsid, i.e. LEAVES the converter's group, holding the pipes): SIGTERM -> exit 0 after 10.1 s (= STOP_WAIT_S: the
  conversion thread waits on pipes the escaped process holds), folder removed by stop() itself, the escaped process RUNNING after
  LODESTAR exited (state S; killed by hand afterwards). Bounded as the docstring says; G17's 'no converter' holds for the
  converter and its group only - the README should say a process that leaves the group survives.
- 06:09Z 3.10 -I -S, rebuilt archive by the checkout rule: capability() True 0.14 s (java = the JDK's, mpxj = <repo>/tools/mpxj),
  sweep() [], non-std modules none. Real end-to-end: pyz_probe.py on 00_REFERENCE_INTAKE/mpp/Project5.mpp -> 845,299 bytes, 145
  tasks, 177 links (the real JVM in its own session), private TMPDIR empty afterwards.
- 06:10-06:11Z own refutation attempt on '_remove finishes a removal an interruption cuts short' with a REAL SIGINT (the unit tests
  stand the interruption in by a patched rmtree): A-verify2/sweepint/sweepint.py (old-named folder with 60,001 entries; child
  python3.10 -I -S calls sweep(now=+10^6) - the start-up shape, before the hook; SIGINT sent 10-30 ms after the folder's mtime
  shows the removal began): rebuilt 3/3 -> exit -2 KeyboardInterrupt (let through) AND the folder GONE; RED control (round-1
  archive) 2/2 -> exit -2, folder STILL THERE with 56,159-57,291 entries. HELD.
- 06:11-06:14Z own mutants on round-2 code vs the CURRENT bridge suite (scratch checkout A-verify2/mut; baseline = 2 layout failures):
  N1 (the sticky pass moved BEFORE the owner rule in _open_to_others) -> SURVIVES (2 failed = baseline); N11 (no loop guard in
  _everything_under, capped) -> SURVIVES. The current code is right on both, measured for real (rebuilt archive, 3.10): a 1777
  folder OWNED BY nobody above a root-owned converter -> refused by name ('.../edge/stickyother can be changed by another user');
  classes/loop -> .. and classes/sub2 -> ../classes -> accepted in 0.01 s. => two unpinned behaviours (test gaps, NOTE); a sticky
  folder's OWNER can rename what is in it, so N1 would be a real door.
- 06:14Z double-signal matrix completed: INT+TERM and TERM+HUP (3,000 files, 3 ms) -> CLEAN. F2's SIGQUIT note CONFIRMED by
  measurement: `cd A-verify2/kill && FAKE_SLEEP=3 python3 -u harness.py QUIT USR1` -> QUIT exit -3 (core-dump class), the private
  folder LEFT with input.mpp (the schedule's copy), converter ran on to its end (late.txt written); USR1 the same (exit -10).
  Ctrl+\ is a terminal key like Ctrl+C; G17 names only SIGKILL and a closed Windows console as the hard-kill class. NOTE.
- 06:15Z statics beyond the brief (cheap, F2's claims): `python -m mypy src/ --no-incremental --cache-dir=/dev/null` -> 'Success: no
  issues found in 193 source files' exit 0; `bandit -q -r src` exit 0, 633 WARNING lines (nosec notes; F2 reported 633); the three
  changed modules alone: exit 0, silent. git status: only lodestar/LODESTAR.pyz (mine) + F2's four files; no stray process; the
  only lodestar-mpp-* folders on disk are the RED controls' own leftovers in my scratch TMPDIRs (kill/tmp, kill/tmp2), kept as
  evidence.

## STATUS: DONE (06:16Z). Nothing in progress. Archive rebuilt ONCE at 05:42Z (fa50fd4a..., 1,387,157 bytes, 57 members), --check
## 'current' then; members equal src (mpp_bridge 60f5754e, __main__ fe76c04f, schedule_read 0690592b, schedule_slack b702e2c1).
## I edited no other file in the repository.

## Findings (ids for the return)
- AV2-01 should-fix (NEW; pre-existing since round 1; not closed by AV-04's widening): the converter is judged at its REAL path
  but the JVM is started on the path AS GIVEN, so a folder holding a LINK on the way (the pin's own path, or a link inside lib /
  classes whose target goes through another link) is never judged; another user who can write it swaps the link after the
  judgment and their class runs as the operator. posix/link_swap_poc.py 777 (2/2 rebuilt, 1/1 round-1) and
  posix/link_swap_nested_poc.py 777 (1/1) -> MARKER as user.name=root; controls 755 (swap denied) and '777 direct' (refused).
- AV2-02 should-fix (test DELETED, unreported): round 1's test_a_java_another_user_can_change_is_never_run_not_even_asked_its_version
  is gone (between checkpoints f7cdc7c1 05:02Z and 7afb1f89 05:18Z); it passes unchanged on the current code; mutant MJ2 (an
  UNPINNED Java asked unjudged) survives the current suite and is killed only by the deleted test (oldtest/, mut/).
- AV2-03 note: unpinned behaviours - mutants N1 (sticky pass before the owner rule) and N11 (no loop guard) survive the current
  suite; the code is right on both (measured).
- AV2-04 note: SIGQUIT (Ctrl+\) and SIGUSR1 mid-conversion leave the folder (input.mpp) and the converter running (measured);
  G17 lists only SIGKILL and a closed Windows console as the hard-kill class (F2's item (5), confirmed).
- AV2-05 note: a process that LEAVES the converter's group survives LODESTAR's SIGTERM, which then takes STOP_WAIT_S (10.1 s,
  measured, escape/escapestop.py); stated in the docstring; the README should carry it (G17's 'no converter' = the group).
- AV2-06 note: G17's text, the census comment and __main__'s docstring say the next start or conversion sweeps a hard-killed
  folder; it is swept only once unchanged for SWEEP_AFTER_S = 300 s (KEPT at 7 s and 247 s, swept at 308 s). README wording.
- AV2-07 note (pre-existing UX): a conversion that stop() ends says 'The .mpp converter stopped on plan.mpp (exit -9). Open the
  schedule in MS Project and save it again...' - it blames the file; _STOPPING ('LODESTAR is stopping...') is not used there.
- AV2-08 note (pre-existing, data-free; F2's item (2) confirmed): VERSION-TERM - the `java -version` child outlives LODESTAR.

## UNVERIFIED
- Windows (CREATE_NEW_PROCESS_GROUP, SIGBREAK, a shim's JVM, AV-06), macOS ACLs, NFSv4 ACLs, SSSD: no such host here.
- F2's 29-mutant campaign: carried, NOT re-run (my own 4 mutants MJ1, MJ2, N1, N11 instead).
- AV2-01 with /proc hidepid (the attacker then cannot see the JVM start; the swap becomes a blind race): not measured.
- The theoretical killpg pid-reuse window; the few-bytecode signal windows in main(): not measurable here.

## Memory: nothing came from memory; the two indexed notes (hand-over after #737; first-push state docs) bear on no part of this
## stage and were not opened.
