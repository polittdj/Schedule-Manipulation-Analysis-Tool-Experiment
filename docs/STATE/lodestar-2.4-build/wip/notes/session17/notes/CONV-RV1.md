# CONV-RV1 — lane CONV LOOP 1 RE-VERIFIER (R-143). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z). Edits nothing.
Started 2026-12-11T17:51:12Z. T = /tmp/claude-0/s/802787920585/scratchpad/build/wt/CONV (read-only). Scratch: /tmp/claude-0/s/802787920585/scratchpad/build/scratch/CONV-RV1/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183 (R-137..R-143), lanes/CONV.md, CONV-B.md, CONV-V1.md, CONV-FIX1.md (+RETURNs).
Lens: (1) fix's diff only what R-143 orders; (2) V1a-V8 + M1-M15 + FIX1's new mutants re-created, each red BY NAME;
(3) census 5340/166/4, 0 of 72 differ, 3.10==3.13; (4) RUN the five browser files.
## Progress
- IMPORT TRAP proved: PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)" -> T/src/schedule_forensics/__init__.py.
  T on 3.13: tests/lodestar/test_lodestar_converter_pin.py "51 passed in 5.69s". Java 21 present (env JAVA_TOOL_OPTIONS = proxy only).
## (1) THE FIX'S DIFF (17:52Z). T has NOTHING staged; all lane work is unstaged. FIX1's src delta isolated as
  diff scratch/CONV-FIX1/pre/src (FIX1's copy of CONV-B's src, testimony; its other 4 src files == T's) vs T/src:
  ONLY lodestar/mpp_bridge.py: (F1) `_identity`: found.setdefault + spellings{}; each 2nd spelling on one normcase key ->
  "<other> is extra, a second spelling of <first>"; (X1) `_NONE_OURS` constant, passed-over sentence uses it (words same);
  capability() omits _MPXJ_WAY iff reason startswith _NONE_OURS; converter_at_start() returns `why` / `_NOWHERE…` with no prefix.
  Tests: test_lodestar_mpp_bridge.py N2 only (`said == [line] * conversions`, run(0/0/1/1/1)); pin file: F1 (2 cases),
  F2 (25 cases, names from tracked tools/mpxj), X1 (2 new + T5-start pins moved), T12 match tightened (N4).
  The full mpp_bridge test diff vs daee665 read whole: CONV-B's listed setup lines + 3 listed pins + N2; no other assert moved.
  VERDICT (1): the diff is ONLY what R-143 orders. 
  NOTE-a (TEXT, minor): on the F1 case the refusal names OUR correctly-spelled jar as the extra one: "lib/mpxj-16.2.0.jar is
  extra, a second spelling of lib/MPXJ-16.2.0.JAR" (sorted(): upper case sorts first) — true as a collision, odd to read.
- 17:54Z mutant campaign started: scratch/CONV-RV1/mut/{muts.py,run.py} — each a copy of T/src with ONE change (asserted to match
  exactly once), T's tests run against it (PYTHONPATH=<copy>/src:T/tests, cwd T, LODESTAR_PYTHON310 set); pin file whole for
  every mutant, bridge file whole when the pin file shows nothing red or the killer lives there. 34 mutants + control.
- 17:55-17:59Z control V0 (copy of T/src unchanged): pin file "51 passed"; bridge file WHOLE "12 failed, 251 passed in 315s" —
  COPY-ENVIRONMENT reds (the copy has no checkout layout beside it: the signal / sweep / real-mpp / from-a-source-checkout
  tests; all green on T per FIX1's gate). So the bridge file is run per mutant with -k on the named killers (archive child,
  banner, link "judged", from_source, names) — green on the control — and WHOLE only for a mutant the pin file does not kill.
  (First campaign aborted at 18:00Z after M1/M2 to switch; restarted.)
## (2) MUTANTS (17:59-18:27Z) — scratch/CONV-RV1/mut/run.log (+ res-all.json). Control V0: pin "51 passed"; bridge -k killers
  "47 passed, 216 deselected". Every mutant RE-CREATED by me from its description (none taken from a predecessor's copy). RED BY NAME:
  M1 identity removed: pin 40 failed (T6 x6, T7, T8, F2 x25 …) | M2 jars not hashed: 26 (T6[a swapped jar] + F2 x24 jars) |
  M3 extra ignored: T6[an extra jar],[an extra class file],[a jar named .JAR] | M4 case-blind POSIX: T6[a jar named .JAR],
  test_on_windows… | M5 unpinned stops at 1st mismatch: T8 …passed_over_and_ours_later… | M6 pin mismatch break: 34 (T7 …) |
  M7 page line dropped: T4, T11, compare-slot | M8 path+hash into doc.notes: T4 + compare-slot | M10 identity first: T10
  …earlier_incomplete…stops_the_search + bridge 8x …judged[…] | M11 per-source card cache: T11 …after_a_restore_or_a_let_go… |
  M12 (=V2) normcase dropped: test_on_windows…, F1 x2 | M13 hashlib.file_digest: T9 …floor_python_3_10 + bridge archive
  child[python3.10] | M14 (=MN2b) console dropped: T5 …each_conversion…, bridge banner + archive child[python]/[python3.10] |
  M15 start line dropped: T5-start [ours]/[none]/[another] | M9 lockstep (scratch/CONV-RV1/m9: a repo copy, jsoup's bytes
  := txw2's): T3 "1 failed"; T3 mutated to read dict(_PIN) -> "1 passed" (teeth from independence: as CONV-B said).
  V1a jsoup out of _PIN: 38 | V1b (=MF2) MPXJ jar unhashed: F2[lib/mpxj-16.2.0.jar] (survived in CONV-V1: KILLED now) |
  V3 pin mismatch continue: 34 | V4 lib filter lower-case only: T6[.JAR], windows, F1 x2 + bridge judged[upper-case]/[mixed-case]
  | V5 links under classes not entered: pin 51 passed; bridge whole 13 failed = control's 12 + judged[a class in a folder a
  link in classes leads to] | V6 console names the file: T5, banner, archive x2 | V7 start asks capability(): T5-start x3 |
  V8 folder-as-jar not extra: T6[a folder named as a jar].
  FIX1's: MF1 2nd-spelling check removed: F1[MPXJ-16.2.0.JAR] + [mpxj-16.2.0.jar] | MF2b class not compared: 7 (F2[classes/…],
  T1, T2, T7, T8, X1, T5-start[another]) | MF2c 24 of 25: F2[lib/txw2-3.0.2.jar] | MX1a _MPXJ_WAY back: X1 one-fix test |
  MX1b start stutter: T5-start[another],[none] | MX1c lost-folder stutter: …cannot_tell_where_it_is_says_it_once |
  MN2a line twice: T5, banner, archive child [python],[python3.10] | MN4 non-zero exit as success: T12.
  MF1b (overwrite with the check kept): pin 51 passed, bridge WHOLE = control's 12 copy-env reds -> SURVIVES = EQUIVALENT
  (agree with FIX1: a collision is a difference before any byte is hashed, so which path `found` keeps is never read).
  MINE: RV1 _MPXJ_WAY dropped from EVERY refusal (X1's else-branch): pin 51 passed; bridge whole RED by name on
  …relative_converter_pin_is_refused…[LODESTAR_MPXJ]/[SF_MPXJ_HOME], …every_reason_tells_the_operator_both_ways_forward —
  killed. RV2 console line only once per PROCESS: T5 …each_conversion… red (N2's archive child alone would not see it: each
  child converts once; T5 does). RV3 second-spelling check for lib/ only (not classes/): pin 51, bridge whole = control ->
  SURVIVES. Reasoned EQUIVALENT IN EFFECT (NOTE-b): the pin holds ONE file under classes; a collision there can only be with
  MpxjToMspdi.class, whose bytes are always hashed at its exact name (`own`) and which Java loads by that exact name; any
  other colliding pair is unpinned and already "is extra". UNVERIFIED on Windows (exact-name lookup in a case-sensitive dir).
## (3) CENSUS (18:28-18:31Z) — my own driver scratch/CONV-RV1/census/{census.py,run_census.sh}: the 75 tracked .mpp/.xml(.gz) of T
  through intake.sniff + intake.read (REAL bridge, REAL Java 21); per task (uid, _shading, unshaded_why, segments_withheld,
  _done_part) digested; repr(Schedule) digested. 3 fieldmaps refused by the intake's own words (all three runs alike) -> 72 files.
  * T 3.13 (src; LODESTAR_MPXJ=T/tools/mpxj): "TOTAL (3, 13) {mpp: [5340, 166, 4], xml: [3348, 99, 5]}"; 29/29 .mpp
    converted_by (T/tools/mpxj, db634566a65ad7e1); 43 MSPDI converted_by None.
  * base daee665 3.13 (git archive daee665 src; same pin): identical totals; GUARD 3: rows differ 0, repr differ 0, counts 0 of 72.
  * T 3.10.20 -I from an archive built from T (build_lodestar.build() into scratch; sha256 9ee0cddbb6f9faaa — differs from
    CONV-B/V1's 97390239 as it must: FIX1 changed mpp_bridge) with mpxj/ copied BESIDE it, no pin (the hand-over layout):
    identical totals; 3.13 vs 3.10: rows 0, repr 0, counts 0 of 72; 29/29 converted_by <hand>/mpxj db634566….
  => 5340/166/4 HOLDS; 0 of 72 differ; 3.10 == 3.13.
- 18:31Z on T: tests/reports/test_schedule_splits.py "243 passed in 33.56s" (0 skipped; the C' table regenerated with Java: DIFFS 0);
  tests/lodestar/test_lodestar_mpp_bridge.py "263 passed in 46.71s".
- 18:32Z the five browser files started (scratch/CONV-RV1/browser/run.sh: one file per pytest run, sequential).
## (4) THE FIVE BROWSER FILES (18:32-18:40Z; scratch/CONV-RV1/browser/*.log; chromium-headless-shell via chrome_kwargs):
  deck "13 passed in 19.16s" | frame "49 passed in 8.24s" | page_space "76 passed in 208.93s" | progress "45 passed in 17.18s" |
  schedule_page "1 failed, 161 passed in 178.67s": test_a_schedule_session_with_scripting_on_is_one_page_load "timed out:
  CURRENT loaded" — at that minute another chain's browser (tests/web/test_cui_marking_every_sheet_browser.py) was running
  (ps). RE-RUN ALONE once: "1 passed in 2.00s" -> contention, NOT a finding.
- Extra checks: ruff check (3 lane files) "All checks passed!"; ruff format --check "3 files already formatted"; mypy
  mpp_bridge.py "Success". git status of T unchanged by me (nothing edited).
## FINDINGS
- NONE PRODUCT, NONE TEETH. NOTE-a (TEXT, minor): F1's refusal names our correctly spelled jar as the "extra" one
  ("lib/mpxj-16.2.0.jar is extra, a second spelling of lib/MPXJ-16.2.0.JAR" — sorted() puts upper case first); true as a
  collision, puzzling to read; the lead may leave it. NOTE-b: RV3 (2nd-spelling check limited to lib/) survives every test —
  equivalent in effect (argued above), UNVERIFIED on Windows. MF1b equivalent (agree with FIX1).
## VERDICT: PASS. UNVERIFIED: Windows itself (F1 only via ntpath.normcase); the operator's own file (not in this container);
  a real race in the hash->load window (ruled limit Q13). NOT RE-RUN: nothing (every mutant re-created from its description).
Fri Dec 11 18:40:40 UTC 2026
