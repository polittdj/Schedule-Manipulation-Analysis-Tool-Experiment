# CONV-RV2 — lane CONV LOOP 2 RE-VERIFIER (R-146). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
Started 2026-12-11T19:23:37Z. T = /tmp/claude-0/s/802787920585/scratchpad/build/wt/CONV (read-only). Scratch: /tmp/claude-0/s/802787920585/scratchpad/build/scratch/CONV-RV2/.
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183 (R-137..R-146), lanes/CONV.md, CONV-B, CONV-V1, CONV-FIX1, CONV-RV1, CONV-V2, CONV-FIX2 (+RETURNs).
Precondition: FIX2 returned FAILED (built; gate unfinished: only converter_pin 56 and mpp_bridge 263 read in its gate.log; no process of it still running: ps).
Lens (lanes/CONV.md LOOP 2): (1) the fix's diff only what R-146 orders; (2) every earlier mutant red BY NAME; (3) census 5340/166/4, 0 of 72 vs daee665, 3.10==3.13;
(4) ONCE the user path on an archive built from T under python3.10 -I; (5) the lane's test files whole. Plus FIX2's unfinished gate (ruff/format/mypy/bandit) as a check.
## Progress
- IMPORT TRAP: every pytest run below uses PYTHONPATH=<src>:T/tests, cwd T (proved by FIX2/RV1; re-proved in the gate section).
## (1) THE FIX'S DIFF (19:24Z) — base for the diff INDEPENDENT of FIX2's own copy: the src members of CONV-V2's archive built
  from T BEFORE FIX2 (scratch/CONV-V2/arch/CONV.pyz, sha256 9ee0cddbb6f9faaa…, == RV1's); its 5 lane src files == FIX2's pre copy
  (cmp, 5 of 5). Pre-FIX2 pin test file: FIX2's pre copy == CONV-RV1's m9 copy except RV1's one M9 line (diff: 1 line) -> confirmed.
  FIX2 changed: src mpp_bridge.py (module docstring; `_identity` docstring + the F1 sentence; `_find_converter` docstring + STOP
  branch appends " Passed over before it, not <BUILT_WITH>: <path> (its MpxjToMspdi.class sha256 <16>…)."), lodestar/__main__.py
  (`_say` docstring + `.replace("…", "...")`). intake.py / lodestar_studio.py / schedule_read.py: unchanged (cmp). Tests: pin file
  only (bridge test file byte-equal to pre): +1 TEXT-1 test, T6 +[a hidden jar] +[a resource in classes] (docstring widened),
  F1 pin MOVED BY NAME (old line in a comment; + `"is extra" not in cap.reason`), +2 cp437 tests (W44 `_console`, `_say`).
  No other assert touched (whole diff read: scratch/CONV-RV2/fix2-*.diff). VERDICT (1): ONLY what R-146 orders.
  The README :486 item is the lead's (not in FIX2's diff: right).
- 19:25Z mutant campaign launched (scratch/CONV-RV2/mut/{muts.py,run.py,run.log}): 48 mutants + control; each a copy of T/src, ONE
  change asserted to match once; pin file whole; bridge file -k killers when the pin file kills, WHOLE when it does not.
## (2) MUTANTS (19:25-20:16Z; scratch/CONV-RV2/mut/run.log + res-all.json). Control V0: pin "56 passed"; bridge WHOLE "12 failed,
  251 passed" = the same 12 copy-environment reds RV1 named (signal / sweep / real-mpp / jvm-temp: no checkout beside the copy).
  RED BY NAME (killer beyond the control's set; first names):
  M1 43 (T6 x8 incl. [a hidden jar] …) | M2 26 (T6[a swapped jar] + F2 x24 jars) | M3 5 (T6 [a hidden jar] [.JAR] [a resource in
  classes] [extra class] [extra jar]) | M4 T6[.JAR], test_on_windows… | M5 TEXT-1 test + …passed_over_and_ours_later… | M6 36 |
  M7 3 (compare slot, after restore, page names) | M8 2 (page, compare slot) | M10 TEXT-1 test, …earlier_incomplete…stops + bridge
  8x judged[…] | M11 …after_a_restore_or_a_let_go… | M12 windows + F1 x2 | M13 T9 3.10 + archive child[python3.10] | M14 T5 +
  banner + archive x2 | M15 T5-start x3 | V1a 41 | V1b F2[lib/mpxj-16.2.0.jar] | V3 36 | V4 4 + bridge judged[upper]/[mixed] |
  V5 (pin 56) bridge WHOLE 13 = control + judged[a class in a folder a link in classes leads to] | V6 T5 + banner + archive x2 |
  V7 4 (TEXT-1 test, T5-start x3) | V8 T6[a folder named as a jar] | MF1 F1 x2 | MF2b 8 | MF2c F2[lib/txw2-3.0.2.jar] | MX1a
  one-fix test | MX1b TEXT-1 test + T5-start[another]/[none] | MX1c …says_it_once | MN2a T5 + banner + archive x2 | MN4 T12 |
  RV1 (pin 56) bridge WHOLE 15 = control + relative_pin[LODESTAR_MPXJ]/[SF_MPXJ_HOME] + …both_ways_forward | RV2 T5 |
  W29 5 (TEXT-1 test, …ours_later…, T5-start[another], …install_roots…) | W6 (pin 56) bridge WHOLE 33 = control + 21 (ACL, …) |
  W14c T6[a hidden jar] | W24 T6[a resource in classes] | W44 …conversion_line…ellipsis…still_said | MT1 / MT2 / X5 TEXT-1 test |
  MS1 / X4 …start_line…three_dots | MF1s F1 x2.
  SURVIVE: MF1b (equivalent, FIX1/RV1 agreed), RV3 (equivalent in effect, RV1 NOTE-b) — as before. MINE:
  X1 (TEXT-1 names only the FIRST of several passed folders) survives — loud either way; the test has one passed folder: NOTE.
  X2 (identity skips a HIDDEN entry under classes) survives — the JVM's measured lookups under classes (below) hold no hidden
  name and a ".x.class" is no loadable class name: NOTE (reasoned, not exhaustive).
  X3 (identity judges a non-.class file under classes ONLY if its path has META-INF) SURVIVES BOTH FILES -> TEETH (W24's class,
  narrowed past FIX2's one example). BEHAVIOUR (scratch/CONV-RV2/probe/{judge.py,judge2.py,st.txt}): strace of a real conversion
  (JDK 21, `java -cp classes:lib/*`, Jacked Up Schedule 1.mpp): the JVM looks up these non-class files UNDER classes:
  org/mpxj/mspdi/schema/jaxb.properties, org/mpxj/mspdi/schema/jaxb.index, log4j2.component.properties,
  log4j2.system.properties, log4j2.simplelog.properties, log4j2.StatusLogger.properties, META-INF/… (9). Ours +
  classes/org/mpxj/mspdi/schema/jaxb.properties ("jakarta.xml.bind.JAXBContextFactory=no.such.Factory"): T -> "pass |
  classes/org/mpxj/mspdi/schema/jaxb.properties is extra"; X3 -> "use"; and Java on that folder: rc=1 "JAXBException …
  ClassNotFoundException: no.such.Factory", out.xml 0 bytes — the file SELECTS THE MSPDI WRITER'S JAXB FACTORY. T is right;
  no test holds it. Kill: a T6 case with a resource in a package (e.g. that jaxb.properties) -> not ours.
- M9 (lockstep teeth) next.
- M9 (lockstep; repo copy scratch/CONV-RV2/m9: src + tools/mpxj + tests): base copy T3 "1 passed"; jsoup-1.22.1.jar := txw2's bytes
  -> T3 (…tracked_converter_file_for_file) "1 failed"; T3 mutated to read dict(_PIN) -> "1 passed" (teeth from independence). RED.
## (5) THE LANE'S TEST FILES WHOLE + FIX2's unfinished gate (20:23-20:26Z; scratch/CONV-RV2/gate.log; one file per run; IMPORT ->
  T/src/schedule_forensics/__init__.py): converter_pin 56 | mpp_bridge 263 | intake 38 | lane_s_tools 41 | review_findings 29 |
  server 197 | pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build +
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim (REBUILD NEEDED, expected) | py310 11 | launch 5 |
  startup_bootstrap 6 | ai/test_txlog_law1 63 | importers/test_java_search_roots 39 | reports/test_schedule_splits 243 passed,
  0 skipped (the C' table regenerated with Java: DIFFS 0). ruff "All checks passed!"; format "2410 files already formatted";
  mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0. git status of T unchanged (7 entries).
- Archive built from T (build_lodestar.build() into scratch/CONV-RV2/hand, mpxj/ copied beside): sha256 d232942ee7f42f70…;
  members mpp_bridge.py / __main__.py == T's (cmp). Census launched 20:27Z.
## (3) CENSUS (20:26-20:29Z; my own driver scratch/CONV-RV2/census/rv2census.py: intake.sniff + intake.read = real bridge + real
  Java 21; per task (uid, _shading, unshaded_why, segments_withheld, _done_part) kept WHOLE, compared task by task):
  T 3.13 (src, LODESTAR_MPXJ=T/tools/mpxj): "TOTAL (3, 13) {mpp: [29, 5340, 166, 4], xml: [43, 3348, 99, 5]}" (files, shaded,
  stopped, withheld); base daee665 (git archive src) 3.13: identical; T 3.10.20 -I from the archive built from T (d232942e…, mpxj/
  beside, no pin): identical. T vs base: rows+repr+counts differ on 0 of 72; T 3.13 vs 3.10: 0 of 72. 3 fieldmaps refused by the
  intake's own words (all runs). converted_by: 29/29 db634566a65ad7e1 (T/tools/mpxj; hand/mpxj on 3.10). => 5340/166/4 HOLDS.
## (4) THE USER PATH, ONCE (20:29-20:31Z; my own driver scratch/CONV-RV2/user/drive.py; python3.10 -I LODESTAR.pyz (d232942e…)
  from a hand folder, env = HOME/PATH(java shim logging every JVM)/LANG/LOCALAPPDATA only; JULY (gh 42d92dc9, sha256 1a2c05dc…)
  installed in BOTH $LOCALAPPDATA/ScheduleForensics/tools/mpxj and ~/.local/share/ScheduleForensics/tools/mpxj):
  A (mpxj/ beside): start line "The .mpp converter is <hand>/mpxj (MpxjToMspdi.class sha256 db634566a65ad7e1…), the converter
    this LODESTAR was built with."; upload 303; card = the same words "Read with …"; notice "4 bars are drawn without shading…",
    UIDs 6997, 5541, 5540, 5543; pptx Done parts 5; pptx/pdf/xlsx 200, each sees "6997", leak grep (hand path, out path,
    "MpxjToMspdi", our / July sha16, "/home/", "converter") EMPTY; page JSON blocks: no leak; restore 303, card names no converter,
    Done parts 5 kept; Compare (PRIOR .xml, CURRENT .mpp): one slot line naming <hand>/mpxj; console: 2 "Read with" lines for 2
    conversions; JVM: 2 x (-version, -cp <hand>/mpxj/classes:…). HELD.
  B (NO mpxj/ beside): start line = the passed-over refusal naming BOTH July folders "(its MpxjToMspdi.class sha256
    1a2c05dc0d4e038a…)" + "Keep the mpxj folder that came with LODESTAR beside LODESTAR.pyz."; the page right after upload shows
    the same refusal (drive2.py); exports 422; Compare CURRENT refused by the same words; console conversion lines 0; JVM starts 0
    (not even -version). HELD.
## FINDINGS
- TEETH (X3, a LAW 2 guard survivor): `_identity` judging a non-.class file under classes ONLY when its path holds META-INF
  survives both lane files; the JVM reads classes/org/mpxj/mspdi/schema/jaxb.properties on every conversion and it selects the
  MSPDI writer's JAXB factory (shown: rc=1, no.such.Factory). T judges it "is extra" (right); nothing pins it. FIX2's TEETH-2 case
  covers only META-INF/services. Kill (test only): a T6 case with a resource in a package (that jaxb.properties) -> not ours.
- NOTE X1: TEXT-1's list in the STOP case is pinned with ONE passed folder; naming only the first of several survives (loud).
- NOTE X2: a hidden entry under classes skipped survives; no measured JVM lookup has a hidden name (reasoned).
- Unchanged: MF1b equivalent; RV3 equivalent in effect (RV1); README :486 the lead's.
## VERDICT: R-146's six items DONE and true (diff, red/green, mutants); census and user path HOLD; gate green but the
  expected 2 pyz lockstep reds (REBUILD NEEDED). REOPEN on X3 alone (a test, ~1 case) — the lead rules (ADR-0564: a survivor on a
  LAW guard reopens). UNVERIFIED: Windows itself; the operator's file; the hash->load race (Q13); MPP8/9/12; what ELSE a classes
  resource can change beyond jaxb.properties. NOT RE-RUN: nothing (every mutant re-created and run here).
