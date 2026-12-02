# F2-bridge — round-2 fixes to the .mpp bridge (AV-08, AV-01, AV-02, AV-04, AV-05, AV-09, AV-03/AV-06 docs)

Model: Opus 5.5. No predecessor (notes file did not exist at start). Owns: src/schedule_forensics/lodestar/mpp_bridge.py,
lodestar/__main__.py (termination hook only), tests/lodestar/test_lodestar_mpp_bridge.py, the over-cap sentence in
reports/schedule_read.py + its test in tests/reports/test_schedule_read.py, the census COMMENT in tests/ai/test_txlog_law1.py.
Never: git add/commit/push/stash/checkout/reset; never rebuild lodestar/LODESTAR.pyz.

## Log (UTC from `date -u`)
- 04:44Z step 0 DONE: read CONTRACT, STAGE-RULES, A-verify.md (+ harness sources: wrapper/, kill/, posix/), F-bridge.md,
  mpp_bridge.py (968), __main__.py (155), the bridge test (2503), census lines, windowless test, reader's over-cap code + test.
  Tree clean at HEAD 9694d982; owned files' hashes == A-verify's record (mpp_bridge dcf31f1a, __main__ c82ff84d, bridge test
  7e1055b9, schedule_read 27d59d35, read test 50fdb49a, txlog 9a97babd). Pristine copies: F2-bridge/pristine/ (+ pristine.sha256).
  Committed archive --check current (241a81a2) == my scratch build of current src (F2-bridge/pyz-pristine/LODESTAR.pyz) ->
  RED runs may use either; GREEN runs use a scratch build (the committed archive is never rebuilt by me).

## PLAN (draft; QC-3 attack below before the first edit)
1 AV-08  _converter: Popen(start_new_session=True [POSIX], creationflags=_NO_WINDOW|CREATE_NEW_PROCESS_GROUP [Windows, 0 on
  POSIX]); on timeout / any BaseException / stop(): _kill = os.killpg(pid, SIGKILL) (POSIX, while unreaped) + proc.kill();
  then a BOUNDED reap: communicate(timeout=_KILL_WAIT_S); on TimeoutExpired close the pipes (POSIX only) + wait(timeout).
  No `with proc:` (its __exit__ wait() is unbounded). Message keeps CONVERT_TIMEOUT_S; a test ties the measured time to it.
2 AV-01  __main__: SIGINT joins the taken set (when at Python's default_int_handler or SIG_DFL); the FIRST signal of any kind
  raises KeyboardInterrupt, every later one is a no-op until restore() (a flag, not SIG_IGN: no 'ignored due to race
  condition' noise, no SIG_IGN inherited by a converter started in the window). mpp_bridge: _remove(folder) finishes a
  removal an interruption cut short, then lets the interruption go on - used by _discard, stop(), sweep(); stop() re-removes
  every folder that was live when it began.
3 AV-02  Linux: parse system.posix_acl_access (every judged place) and system.posix_acl_default (every judged folder);
  refuse when an entry gives EFFECTIVE write (perm & mask) to a named user other than me/root, a group that is not the
  owner's own, or other - with the sticky-above pass exactly as the mode rule. Unreadable/malformed xattr -> named.
4 AV-04  judged set = home, classes/ and EVERYTHING under it (recursive, links followed with a visited set), lib/, every
  lib entry whose name ends in .jar in ANY case (file or folder; a folder recursively).
5 AV-05  _owners_own_group(owner_uid, gid): + no OTHER account in pwd.getpwall() has that primary gid.
6 AV-09  reader: 'The file is 67,108,865 bytes, larger than the 64 MB (67,108,864 bytes) ...'.
7 AV-03 / AV-06 docstring limitations; census comment says what G17 says.

## QC-3: the plan's premises attacked on the PRISTINE tree (04:54-05:05Z) [E = executed]
Harness copies (A-verify's, unchanged but for their own folder): F2-bridge/{wrapper,kill,posix}/.
- REDs reproduced on the current code [E]:
  AV-08 `cd /tmp && python3 -u F2-bridge/wrapper/timeout_probe.py current` -> 'convert() took 20.01 s with a 2 s timeout |
        ...within 2 seconds and was st... | wrapper's child alive after: True'.
  AV-01 `cd F2-bridge/kill && ARCHIVE=F2-bridge/pyz-pristine/LODESTAR.pyz PIN_MPXJ=<repo>/tools/mpxj FAKE_FILES=3000
        SECOND_DELAY=0.003 python3 -u harness.py INT+INT TERM+INT TERM+TERM` -> INT+INT exit -2 LEFT (2870 entries),
        TERM+INT exit -2 LEFT (3003 entries), TERM+TERM CLEAN (control). (kill/red-double-signal.log)
  AV-02 `python3 -u F2-bridge/posix/acl_poc.py none|other|acl` -> none OK/nobody denied; other REFUSED by name; acl judged OK
        before AND after nobody's rewrite, MARKER 'a class user nobody wrote ran inside the converter as user.name=root'.
  AV-04 upper_jar_poc -> 0666 A.JAR accepted, MARKER as root; classes_subdir_poc -> 0777 classes/org accepted, MARKER as root.
  AV-05 upg_primary_sim -> writers ['alice','bob'], _owners_own_group True, _open_to_others False. (posix/red-av04-av05.log)
- P-a [E] CPython 3.10/3.11/3.12/3.13 (-I -S): Windows _execute_child takes `unused_start_new_session` (so passing it is
  harmless there); subprocess.CREATE_NEW_PROCESS_GROUP is ABSENT on POSIX (getattr default 0 needed); SIGINT's handler at
  start is `signal.default_int_handler` (identity); TemporaryDirectory.cleanup() DETACHES its finalizer before rmtree (so an
  interrupted cleanup leaves no at-exit safety net - AV-01's mechanism). SURVIVED.
- P-b [E] `premise_group.py`: Popen(start_new_session=True) + os.killpg(SIGKILL) on A-verify's wrapper -> returned 2.00 s at a
  2 s cap, its child dead; a child that LEAVES the group (setsid) keeps the pipes: a bounded communicate(timeout=2) then
  close + wait(timeout) returned at 4.01 s, that child ALIVE (=> a stated limitation: a process that leaves the converter's
  group is not reached; the wait is bounded anyway). SURVIVED, with the limitation.
- P-c [E] `premise_mute.py sigign|flag` (3.10 and 3.13): TERM+INT pending together are run in SIGNAL-NUMBER order (INT first);
  muting by SIG_IGN prints 'OSError: Signal 15 ignored due to race condition' (a traceback on the console); muting by a flag
  in the hook is silent; both let the clean-up finish. => the plan's flag (not SIG_IGN) STANDS; the pinned
  'getsignal(SIGTERM) is SIG_IGN' assertion moves (by name, below).
- P-d [E] `premise_jvm.py` (real JDK 21, `-cp 'probe:lib/*'`, each class in its own entry): LOADED from lib/U.JAR, l.jar,
  .h.jar (hidden), d.jar (a FOLDER named *.jar!), k.jar (a link); NOT from x.Jar, plain, z.jar.zip, t.jar., y.zip.
  => ASSUMPTION REPLACED/WIDENED: (1) Linux's wildcard takes exactly '.jar' and '.JAR' - the brief's case-insensitive match
  is a superset (kept: Windows may compare without case, UNVERIFIED); (2) NEW GAP of AV-04's class: a FOLDER named *.jar in
  lib is loaded as a class folder but the current code judges only FILES (`if os.path.isfile(jar)`) -> the fix judges every
  lib entry named *.jar in any case, a folder recursively; (3) hidden names count (no dot-file skip).
  Manifests: none of the 24 vendored jars carries a Class-Path attribute [E] (a jar's manifest Class-Path is not followed:
  stated limitation).
- P-e [E] `premise_acl.py` (kernel-enforced, nobody writing through a dir fd): user:nobody:rw + mask:rw -> WRITES;
  + mask:r -> denied; user:nobody:r + mask:rw -> denied; group:65534:rw + mask:rw -> WRITES (named GROUP entries count too);
  a folder's default ACL user:nobody:rwx is copied into a file made there later (masked by the create mode). The mode's group
  bits show the MASK when an access ACL exists (0o664 for 'user:nobody:r mask:rw' although nobody else can write) => the
  group judgment must come from the ACL entries (group_obj & mask, named groups & mask) when an access ACL is present, or a
  harmless ACL would be refused ('do not refuse an ACL that grants nobody else write'). /tmp and the scratch dir: ext2/3/4.

## Tests written FIRST (05:05-05:30Z), src untouched (hashes still dcf31f1a / c82ff84d / 27d59d35)
Fake java gains spec keys files / child_sleep / child_escapes and records leads_its_group; helper children().
New: wrapper-at-cap, escaped-child-bounded, LODESTAR-SIGTERM-with-wrapper, double-signal x3, stop()-with-wrapper,
removal-cut-short x3 (conversion / stop / sweep), AV-04 x9 + its control, ACL real-kernel x6 + negatives x5 + java x1,
ACL entry table x30 (15 cases x access/default), reader cap+1. Moved: converter-start kwargs (+start_new_session,
+CREATE_NEW_PROCESS_GROUP, +leads_its_group), stop-hook unit test (SIGINT taken; muted by the hook, not SIG_IGN), group
test (+pw_uid, +getpwall stand-in, +AV-05 param), import list (+errno, signal, struct), reader over-cap sentence.
IN PROGRESS: the RED run on the pristine module (next: record each red by name).
- 05:08Z RED run DONE (pristine module; log F2-bridge/red-pristine.log): `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py
  <reader's two over-cap tests> -q -p no:cacheprovider --tb=line` -> 48 failed, 164 passed, exit 1. Each red read:
  AV-08: converter-start 'leads_its_group False'; wrapper-at-cap 20.06 s; escaped 20.07 s; LODESTAR+wrapper SIGTERM 10.10 s;
         stop()+wrapper 10.00 s.  AV-01: double-signal x3 exit -2, 'KeyboardInterrupt' out of stop()'s _LIVE_CHANGED.wait (re-run
         with --tb=short: traceback in threading.wait); stop-hook unit: SIGINT still default_int_handler; removal cut short x3:
         folder left (conversion ['lodestar-mpp-8qxk8noz'], stop 'stuck000', sweep 'old_0042').
  AV-04: x8 available True (A.JAR, x.Jar, folder *.jar, class in it, classes/org, deep class, resource, link to a 0777 folder).
         GREEN on pristine: '.hidden.jar' (pathlib's glob takes dot-names) - a pin of behaviour already right; teeth by mutation.
  AV-02: real kernel x6 available True; java x1 available True; negatives 'read only'/'this user'/'root' REFUSED on pristine (the
         mode's mask read as the group's write, the group stood in as 'staff') - red for the right reason; 'masked off' and
         'sticky above' green on pristine; entry table: the 7 door cases x2 red ('' returned), the 8 no-door cases x2 green.
  AV-05: group test's new param only (operator-members4-True-True-False); the 4 old params green with the getpwall stand-in.
  AV-09: reader x2 ('... can be read.' != '... a schedule may be.').  Import pin: + errno, signal, struct missing.
- 05:10-05:35Z FIX written: mpp_bridge.py (imports errno/signal/struct; _NEW_GROUP, _KILL_WAIT_S=2.0, _REMOVE_TRIES=3; ACL
  constants; _owners_own_group(uid, gid) + getpwall; _acl / _acl_lets_others_write; _open_to_others(place, st, me, above) with
  access-ACL-replaces-mode-group-bits + default ACL; _everything_under / _loaded_from; _find_mpxj judges _loaded_from(home);
  _remove; _discard finishes an interrupted removal; _kill (killpg + kill) / _let_go (bounded); _converter (Popen +
  start_new_session + CREATE_NEW_PROCESS_GROUP, no `with proc:`); stop() kills groups, re-removes every watched folder;
  sweep() uses _remove; docstring: judged set, ACLs, AV-05, limitations (AV-03 runtime not judged; AV-06 Windows C:\tools;
  macOS ACLs; SSSD; manifest Class-Path)). __main__.py: SIGINT taken; first signal raises, later ones no-op via a
  threading.Event (`cleaning_up`), which main() also sets when its finally starts (Quit). schedule_read.py: exact-byte sentence.
  NEXT: GREEN run of the whole bridge file + reader tests.
- 05:14Z GREEN run 1: 2 failed / 210 passed - BOTH 'a named group that is not the owner's own' (access/default): a TEST bug, not
  the module's: the stood-in own group was 4242+getgid() and OTHER_ID is 4242+getuid() -> equal when uid == gid == 0 (root).
  Fixed in the test: own_group = OTHER_ID + 1000 (+ an assert it is not the folder's gid). The pristine reds stand (pristine
  never reads an ACL, so it returned '' for every door case whatever the stood-in group).
- 05:15Z GREEN run 2 (F2-bridge/green-2.log): same command -> 212 passed in 36.04s, exit 0. Measured: wrapper at a 1.5 s cap
  1.55 s; escaped child (cap 1.5 + kill wait 1.0) 2.56 s; double-signal x3 1.4-1.9 s each.
- 05:16-05:20Z A-verify's own harnesses against the fix (GREEN), each with its RED control:
  AV-08 `python3 -u F2-bridge/wrapper/timeout_probe.py current` x3 (3.13) + x1 (real 3.10, src on the path): 2.01 s at a 2 s cap
        every time, 'within 2 seconds', left []. A-verify's 'child alive' column reads /proc existence, which a ZOMBIE has:
        timeout_probe2.py (same + the child's /proc state): current 2.01 s, child 'gone'/'Z' (killed, not yet reaped by
        init); RED control = the pristine module (F2-bridge/pristine-src): 20.01 s (the child had ended by itself).
  AV-08 G17 `ARCHIVE=F2-bridge/co/lodestar/LODESTAR.pyz python3 -u F2-bridge/kill/wrapstop.py` (co = a scratch CHECKOUT layout:
        co/lodestar/LODESTAR.pyz built from the fixed src + co/tools/lodestar/build_lodestar.py + co/tools/mpxj -> the repo's;
        real 3.10 -I -S): SIGTERM -> exit 0 after 0.0 s, 'LODESTAR stopped.', left [], the wrapper's child state Z (killed).
        RED control (pristine archive, LODESTAR_MPXJ pinned): exit 0 after 10.1 s, child state S (RUNNING after LODESTAR).
  AV-01 `cd F2-bridge/kill && ARCHIVE=F2-bridge/co/lodestar/LODESTAR.pyz FAKE_FILES=3000 FAKE_SLEEP=2 SECOND_DELAY=<d>
        python3 -u harness.py ...`: INT+INT and TERM+INT at d = 0 / 1 / 3 / 6 / 12 ms, then TERM+TERM, HUP+INT, INT+TERM,
        TERM, INT, HUP at 3 ms: 16/16 CLEAN (exit 0, 'LODESTAR stopped.', no folder, converter dead) (green-double-signal.log).
        RED control: the same harness on the pristine archive at 05:54Z: INT+INT and TERM+INT LEFT (red-double-signal.log).
  AV-02 acl_poc none: converts 71,836 bytes (the real JVM in its own session works); other: refused (unchanged); acl: REFUSED
        by name before AND after nobody's rewrite, NO marker (green-acl.log).
  AV-04 upper_jar_poc: A.JAR refused by name, no marker; classes_subdir_poc: classes/org refused by name, no marker.
  AV-05 upg_primary_sim (adapted to the new signatures: _owners_own_group(uid, gid), _open_to_others(place, st, me, above)):
        _owners_own_group False, _open_to_others True; control with bob removed from the stand-in database: True / False.
- 05:20-05:30Z census COMMENT (tests/ai/test_txlog_law1.py) now says G17: removed on every path LODESTAR runs code on (success,
  a refusal, a timeout, Ctrl+C, SIGTERM); a hard kill (SIGKILL, a closed Windows console) leaves it until the next start or
  conversion sweeps it.
  Tests added after GREEN, each RED on the pristine module first (PYTHONPATH=F2-bridge/pristine-src, a copy of src with the
  three pristine files; sha dcf31f1a / c82ff84d checked) then GREEN:
   test_a_ctrl_c_during_a_clean_up_that_quit_began_cannot_cut_it_short (main() with a stood-in server whose serve_forever
     returns = Quit; the stood-in stop() sends SIGINT to itself) - pristine: 'a Ctrl+C during the clean-up cut it short';
   test_stop_removes_a_folder_its_conversion_came_back_without_removing - pristine: the folder still there;
   test_a_converter_folder_whose_contents_cannot_be_listed_is_refused_by_name - pristine: available True;
   test_everything_the_jvm_may_load_code_from_is_judged[a class in a folder a link in classes leads to] - pristine: available
     True (gives the link-following walk teeth: the link's target folder is safe, a class INSIDE it is not).
  NEXT: mutation campaign on a scratch tree (F2-bridge/mut), then statics, then the brief's test files, then 3.10.
- 05:23-05:27Z MUTATION campaign DONE: `cd /tmp && python3 -u F2-bridge/mutate.py` (log F2-bridge/mutation.log). Scratch tree
  F2-bridge/mut = copy of src laid out as a checkout (tools/lodestar/build_lodestar.py + tools/mpxj -> the repo's), first on
  PYTHONPATH (BASE prints the scratch module's __file__); the tree itself never mutated. BASE (every selection, no mutant):
  80 passed, exit 0. 29 mutants, 29 KILLED by name:
  | M01 no session of its own | converter-start, wrapper-at-cap, LODESTAR+wrapper, stop()+wrapper |
  | M02 no group kill | wrapper-at-cap, LODESTAR+wrapper, stop()+wrapper |
  | M03 unbounded wait after a kill | no_wait_after_a_kill (escaped child) |
  | M04 stop() kills the converter only | LODESTAR+wrapper, stop()+wrapper |
  | M05 the timeout kills the converter only | wrapper-at-cap |
  | M06 SIGINT not taken | double-signal [TERM-INT][INT-INT], stop-hook unit, quit_began |
  | M07 no mute after the first signal | double-signal x3 |
  | M08 main() does not mark Quit's clean-up | quit_began (only it: by design) |
  | M09 _remove gives up on an interruption | stop + sweep cuts_short |
  | M10 _discard does not finish an interrupted removal | conversion cuts_short |
  | M11 stop() removes only the stranded | came_back_without |
  | M11b sweep with a bare rmtree | sweep cuts_short |
  | M12 no ACL read | 24 (real-kernel x6, java, entry table door cases) |
  | M13 mask ignored | 5 ('masked off' x3 incl. entry table) |
  | M14 mode group bits read beside an ACL | negatives 'read only' / 'this user' / 'root' (group stood in as 'staff') |
  | M15 default ACL not read | 9 (lib/classes default, entry table default door cases) |
  | M16 unreadable ACL vouches | 6 (version / cut short / EACCES x access+default) |
  | M17 me/root not trusted | 6 |
  | M18 ACLs judged on a sticky folder above | 21 (incl. the sticky negative) |
  | M19 ACL read through a link | 30 (the stand-in asserts follow_symlinks=False) |
  | M20 jars matched by case | upper-case jar, mixed-case jar |
  | M21 classes not walked | folder in classes, deep class, resource, both link cases |
  | M22 jar folder not walked | class in a folder named like a jar |
  | M23 hidden jars skipped | hidden jar (the pristine-green pin has teeth) |
  | M24 every lib entry judged | never_loads control |
  | M25 links not followed by the walk | class in a folder a link leads to |
  | M26 password database not read | group [..True-True-False] (AV-05) |
  | M27 an alias counted as another account | group [..True-False-True] (the private-group case) |
  | M28 an unlistable folder vouched for | cannot_be_listed |
- 05:27-05:29Z statics + brief's tests (FIRST pass, superseded below after two more fixes): ruff check . exit 0 ('All checks
  passed!'); ruff format --check . exit 0 (1479 files already formatted); mypy src/ (and --no-incremental) 'Success: no issues
  found in 193 source files' exit 0; bandit -q -r src exit 0 (only web/system.py's pre-existing nosec notes); bridge + txlog +
  windowless 223 passed exit 0; tests/reports/test_schedule_read.py 263 passed exit 0; tests/lodestar/test_lodestar_pyz.py 2
  failed / 32 passed = ONLY the lockstep pair naming __main__.py, mpp_bridge.py, schedule_read.py (the lead rebuilds; I must not).
  3.10.20 -I -S from an empty folder, src on the path: capability() True 0.12 s (real converter judged by the new walk + ACL
  reads), sweep() [], no non-std module, reader cap+1 sentence exact; the scratch checkout archive imports both modules.
- 05:30Z SELF-ATTACK found 2 defects in MY OWN round (fixed, each re-proven):
  (1) the hook's flag was a threading.Event: Event.set() holds a NON-re-entrant lock (measured: type 'lock', `with self._cond:`
      around `_flag = True`, 3.10 and 3.13); a signal whose handler ran while main() was inside its own set() would block on that
      lock for ever (single thread). Replaced by a plain flag object (`_CleanUp.begun`), no lock on the handler's path; the
      class docstring says why. Hook tests + M06/M07/M08 re-run.
  (2) the stop-hook unit test let a KeyboardInterrupt ESCAPE under the no-mute mutant -> pytest aborted the whole session
      (exit 2, '!!! KeyboardInterrupt !!!') instead of failing by name. Fixed: a `muted()` helper turns it into
      pytest.fail('signal N was not muted once the clean-up had begun'). Re-run on a scratch copy with M07: '2 failed' by name
      (stop_hook + quit_began), no abort; the campaign's M07 row re-run: 5 failed (all 5 selected) - the first campaign's M07
      verdict ('3 failed') was an ABORTED session, now corrected.
- 05:33Z refusal of an unlistable folder now NAMES it (exc.filename): '... cannot be used: <folder> cannot be read (Permission
  denied), so what is in it cannot be vouched for. ...' (test re-pinned to name it; M28 still killed). Docstring limitation
  bullet + NFSv4 ACLs (system.nfs4_acl) not read.
- 05:33Z AV-03 RE-MEASURED on the final code (F2-bridge/posix/jre_poc.py, A-verify's): 755 baseline no marker; 777 and acl:
  MARKER 'a library user nobody planted ran inside the java the bridge asked, as uid 0' -> the stated limitation stands as the
  docstring says (the runtime's lib is not judged; capability() asking `-version` runs it).
- 05:36Z double-signal test WIDENED to 10,000 files (measured here: 3,000 files remove in 17 ms, 10,000 in 70 ms) so the second
  signal, 3 ms after the first, lands mid-clean-up however loaded the machine (17 ms of margin was a flake risk in CI).
  RED re-proven: FIRST attempt with PYTHONPATH=F2-bridge/pristine-src failed for the WRONG reason ('the converter never
  started': a copy of src that is not laid out as a checkout gives the child LODESTAR no converter - F-bridge's lesson, hit
  again); re-run on F2-bridge/pristine-co (pristine src + tools/lodestar/build_lodestar.py + tools/mpxj link): 3 failed with
  (-2, 'KeyboardInterrupt') - the right reason. GREEN on the tree 5 runs x 3 = 15/15.

## FINAL (05:39Z) - every command's own exit code read
- `python -m ruff check .` exit 0 'All checks passed!'; `python -m ruff format --check .` exit 0 (1479 files already formatted).
- `python -m mypy src/ --no-incremental` 'Success: no issues found in 193 source files' exit 0.
- `bandit -q -r src` exit 0; its 633 WARNING lines are byte-for-byte round 1's set (diff empty; nosec-comment notes); my three
  files alone: exit 0, nothing.
- `python -u -m pytest tests/lodestar/test_lodestar_mpp_bridge.py tests/ai/test_txlog_law1.py tests/test_windowless_subprocess.py
  -q -p no:cacheprovider -rs` -> 223 passed in 41.28s, exit 0, no skip (214 bridge incl. the real-JVM pair and the archive test
  under REAL 3.10; 8 census; 1 windowless). (final3-bridge-txlog-windowless.log)
- `python -u -m pytest tests/reports/test_schedule_read.py -q -p no:cacheprovider -rs` -> 263 passed, exit 0. (final2-reader.log)
- tests/lodestar/test_lodestar_pyz.py: 2 failed / 32 passed = ONLY the lockstep pair, naming lodestar/__main__.py,
  lodestar/mpp_bridge.py, reports/schedule_read.py -> the LEAD rebuilds the archive (I did not, per the brief).
- /root/.local/bin/python3.10 -I -S (src on the path, empty folder): imports, capability() True 0.12 s, sweep() [], no non-std
  module; scratch checkout archive (co/, final src, 1,387,157 bytes, fa50fd4a): --version, double-signal INT+INT/TERM+INT/INT+TERM
  CLEAN, wrapstop exit 0 after 0.0 s with the JVM killed, timeout_probe2 2.01 s at 2 s with the JVM killed.
- Final hashes: mpp_bridge 60f5754e, __main__ fe76c04f, schedule_read 0690592b, bridge test bdf5533d, read test 962d9a95,
  txlog c415c407. (The lead's WIP checkpoints f7cdc7c1 / 7afb1f89 hold earlier mid-stage states of these files.)

## Pins moved (file::test - old -> new - why); none loosened
1. test_lodestar_mpp_bridge::test_the_converter_is_started_with_exactly_this_and_nothing_of_the_operators_name - Popen kwargs
   {stdin, stdout, stderr, creationflags=CREATE_NO_WINDOW, cwd} -> + start_new_session=True, creationflags |=
   CREATE_NEW_PROCESS_GROUP, + the fake's own record leads_its_group is True - AV-08.
2. ::test_the_stop_hook_takes_only_signals_at_their_default_mutes_them_and_puts_them_back - 'getsignal(SIGTERM) is SIG_IGN'
   (muted by SIG_IGN, SIGINT never taken) -> SIGINT taken at default_int_handler; both orders TERM->INT / INT->TERM: the first
   raises, every later call of the hook (still installed) is a no-op; a clean-up begun by Quit mutes the first too; a SIG_IGN'd
   SIGINT stays ignored; a KeyboardInterrupt let out is a pytest.fail by name - AV-01 (+ SIG_IGN's measured noise).
3. ::test_a_group_writable_converter_is_refused_unless_the_group_is_its_owners_own - the owner stand-in gains pw_uid; the whole
   password database stood in (owner, an alias with the owner's uid, bob); + the AV-05 param (bob's primary = the group ->
   refused) - AV-05.
4. ::test_the_module_is_python_3_10_and_imports_only_these_standard_modules - + errno, signal, struct - AV-02 / AV-08.
5. tests/reports/test_schedule_read.py::test_an_oversized_file_is_refused_before_a_byte_is_parsed - match '0\.0 MB; a schedule of
   at most 0 MB' / 'MB can be read' -> the exact new sentence in bytes / '^The file is 15,000 bytes, larger than the 0 MB ' - AV-09.
6. The fake java + Machine.java spec: + files, child_sleep, child_escapes keys and the leads_its_group record (defaults change
   nothing for the old tests).

## Deviations from the brief (each with its reason)
- The hook mutes later signals ITSELF (a flag), not by SIG_IGN: SIG_IGN prints 'Signal N ignored due to race condition' when two
  arrive together (measured, premise P-c); and the flag is a plain object, not threading.Event (Event.set() takes a NON-re-entrant
  lock; measured) - a handler must take no lock.
- main() also marks its clean-up as begun when its finally starts: Quit begins the clean-up with NO signal, and a Ctrl+C then
  would have been 'the first' and cut it short (same class as AV-01; test quit_began, mutant M08).
- AV-04 WIDER than the brief's two examples: a FOLDER named *.jar in lib is loaded by the JVM as a folder of classes (measured,
  P-d) and the old code skipped it (`if os.path.isfile(jar)`); judged now, all the way down. Hidden names were already judged.
- A converter folder with a sub-folder that cannot be listed is refused BY NAME (new sentence): the recursive walk cannot vouch
  for what it cannot list.
- stop() also re-removes every folder that was live when it began and is still on disk (a conversion that came back without
  removing it); sweep() and stop() remove through _remove (finished, then the interruption goes on) - 'a removal interrupted
  part-way is finished, not abandoned'. sweep()'s docstring: 'raises nothing of its own' (an interruption is let through).
- The `java -version` probe keeps subprocess.run (no group, no extra bound): the census pin I may not edit requires
  `subprocess.run(` in the bridge; it carries no schedule data; on POSIX run() waits for the process only (bounded). Reported.
- Default ACLs are read on judged folders ABOVE the converter too (the brief's literal 'for folders also'): stricter than needed
  (an ancestor's default ACL cannot make the existing path writable); the sticky pass applies to both ACLs as to the mode bits.

## UNVERIFIED (say so in the ADR)
- Windows: CREATE_NEW_PROCESS_GROUP; only the converter killed (TerminateProcess), a shim's JVM survives; _let_go leaves the pipes
  to CPython's reader threads; SIGINT/SIGBREAK hook; AV-06's 'C:\tools creatable by any signed-in user' (reasoned).
- macOS ACLs and NFSv4 ACLs not read; SSSD/LDAP accounts that getpwall() does not enumerate not seen.
- A process that LEAVES the converter's group (setsid) is not reached (the wait for it IS bounded: test + premise P-b).
- killpg after a concurrent reap: a theoretical pid-reuse window (killpg only while returncode is None narrows it).
- Python cannot close two few-bytecode windows: a signal between serve_forever() returning and `clean_up.begun = True`, or before
  main()'s `try:`.

## STATUS: DONE (05:40Z). Nothing in progress. Next step is the lead's: rebuild lodestar/LODESTAR.pyz, commit.

## Addendum: deviation on Windows + findings for the lead
- DEVIATION (Windows): CREATE_NEW_PROCESS_GROUP is set as the brief asks, but it cannot 'kill the whole group' there: it only
  routes console Ctrl events (and the converter, started CREATE_NO_WINDOW, has a console of its own that LODESTAR's Ctrl events
  never reach; a JVM answers Ctrl+Break with a thread dump, not an exit). So on Windows only the converter itself is killed
  (TerminateProcess) and a shim's JVM survives; the wait is bounded all the same. The std-lib way to kill the tree on Windows -
  a Job object with KILL_ON_JOB_CLOSE via ctypes, which would also end the converter when LODESTAR is killed OUTRIGHT - was NOT
  built: it cannot be run on this host (Law 2's spirit: no unrun code on the conversion path). Lead's call.
- FINDINGS: (1) rebuild the archive (lockstep pair red, my three members). (2) the `java -version` probe: on SIGTERM its child
  outlives LODESTAR (A-verify's VERSION-TERM note, data-free, pre-existing), and on Windows CPython's run() waits for EOF after
  its own kill (a hung `-version` behind a shim would hold capability()); not changed (census pin keeps subprocess.run). (3) the
  ADR/README should carry the docstring's 'Stated limitations' (AV-03 runtime not judged - re-measured on the final code, root ran
  the planted libjli.so; AV-06 Windows C:\tools). (4) A-verify's timeout_probe 'child alive' column reads /proc existence, which a
  zombie has - use the state field (F2-bridge/wrapper/timeout_probe2.py). (5) SIGQUIT (Ctrl+\) is not handled: its default action
  is a core-dump kill = G17's hard-kill class (folder until the sweep, converter runs on); one word in _STOP_SIGNALS if wanted.
  (6) LESSON (hit twice now): a copy of src used for RED runs must be laid out as a checkout or child LODESTARs find no converter
  and fail for the wrong reason. (7) G17's README sentence: 'removed on every path LODESTAR runs code on'; a hard kill leaves the
  folder AND lets the converter run on to its own end.
- MEMORY: nothing came from memory; the two indexed notes (hand-over after #737; first-push state docs) bear on no part of this
  stage and were not opened.
