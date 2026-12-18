# CONV-F — lane CONV FOLD (session 17, lead A183). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
Started 2026-12-11T16:2xZ. T = $B/wt/b738 (READ-ONLY, daee665). Output: notes/CONV-DESIGN-v2.md. Nothing built.
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183, lanes/CONV.md, CONV-D.md, CONV-D-RETURN.md,
CONV-DESIGN.md, CONV-A.md, CONV-A-RETURN.md, CONV-ATTACK.md.

## Progress
- read done. NEXT: check the attack's fold-relevant points in T by grep / small probes (L5 order, file-card seam, bridge
  limits docstring, Capability shape), then write v2.
- 16:22Z CHECKS IN T (read-only; grep / read by name):
  * `_find_mpxj`: the FIRST candidate holding classes/MpxjToMspdi.class is taken, then judged (`:pathsep`, lib unreadable,
    no jar, `_foreign_writer`) — each refusal RETURNS (stops). So D2 needs a LOOP over candidates; the attacker's L5 is this.
  * `convert()` calls `capability()` (hash time) then `_private_dir()` + `_run_converter` (JVM load): the P4 gap is real and
    includes a `java -version` run. Precedent for refusing an env JVM option exists: `_JAVA_OPTIONS` with java.io.tmpdir.
  * P9 SEAM FOUND: `OnePagerDoc.schedule` (reports/onepager.py: `field(default=None, compare=False, hash=False, repr=False)`)
    is the held Schedule; `unshaded_named` / `left_out_named` already use it PAGE-ONLY ("() after a restore"); it is also
    released past MAX_HELD = 4. `schedule_digest` = sha256 of the UPLOADED bytes (web/lodestar_schedule.digest), so a field
    on the held Schedule moves no digest. `card_line` / `slot_line` are called only in web/lodestar_studio.py (page).
    RISK for the builder's map: `reports/onepager_compare.compare_json` does `asdict(CompareDoc)` (page JSON block) — the
    builder must show a CompareDoc never holds the Schedule (else asdict would carry the new field into the page JSON).
- 16:23Z PROBE (re-run by me; LAW 1 on the converter path; settles CONV-A's untraced "4 proxy refusals to google.com" for
  JAVA): `strace -f -e trace=connect,socket java … -cp T/tools/mpxj/classes:T/tools/mpxj/lib/* MpxjToMspdi Project5.mpp`
  (env as the bridge passes it, JAVA_TOOL_OPTIONS proxy flags included) -> rc=0, TimephasedData lines 640; connect() 2, BOTH
  AF_UNIX /var/run/nscd/socket (ENOENT: a local name lookup); AF_INET sockets created 2, connected 0. During the same run the
  agent proxy reported 6 refused connections to www.google.com:443 — while a FULL Chromium of another chain
  (/opt/pw-browsers/chromium-1243/real/chrome, pid 9245, age 4 s) was running. => the converter opens NO network connection;
  the refusals are that browser's (R-98 N6's precedent). Python side of the census NOT traced by me.
- 16:30Z WROTE notes/CONV-DESIGN-v2.md: §1 the attack premise by premise (P3 FELL as worded -> restated + named limit; P1, P4,
  P7, P10 narrowed; P9 RESOLVED by reading: the held Schedule is the page-only seam), §3 the folded design D1-D5, §5 tests
  T1-T12 + mutants, §6 README limits (a)-(f), §7 Q1-Q13 (Q3b, Q10-Q13 new), §8 UNVERIFIED.
- DONE. Nothing built; no tracked file touched; scratch only scratch/CONV-F/ (strace.txt, Project5 conversion).
