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
