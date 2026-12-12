# CONV-B — lane CONV BUILDER (session 17, lead A183). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
Started 2026-12-11T16:26Z. T = $B/wt/CONV (detached daee665). Scratch: $B/scratch/CONV-B/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183 (R-137..R-139), lanes/CONV.md, CONV-DESIGN-v2.md,
CONV-DESIGN.md, CONV-A.md, CONV-D.md, CONV-F.md.
Design = CONV-DESIGN-v2 §3-§6 as RULED in R-139 (Q1-Q13: Q1 YES, Q2 YES, Q3a/b YES, Q4 YES, Q5 YES+STOP-map, Q10 NO...).

## Progress
- 16:26Z start; no predecessor notes. NEXT: QC-3 (P1', P3', P9'), the MAP (Q5), then red-first tests.
- IMPORT TRAP proved: `PYTHONPATH=T/src python3.10 -c "import schedule_forensics as s; print(s.__file__)"` -> T/src/schedule_forensics/__init__.py.
## QC-3 (16:30-16:40Z), on T untouched
- P1' (vendored writes TPD on every committed .mpp; older formats unmeasured): format census of the 29 tracked .mpp (intake's own
  CompObj parse, 3.10): `Counter({b'MSProject.MPP14': 29})` -> no MPP8/9/12 file exists to measure: the named limit (d) stands (Q11).
  TPD on 29/29 re-measured in the census AFTER (below) through the NEW bridge.
- P3' (no env JVM option -> the JVM loads only the hashed set): T's vendored converter, the bridge's argv, Project5_TAMPERED.mpp,
  JAVA_TOOL_OPTIONS unset, `-verbose:class`: rc=0, TPD 320; every `source: file:` (1048 lines) is under tools/mpxj/classes/ or
  tools/mpxj/lib/<jar>; the rest `jrt:` (447, the JDK) / `shared` (1173, the JDK's CDS archive) / generated (lambda / proxy).
  "MpxjToMspdi source: file:…/wt/CONV/tools/mpxj/classes/". SURVIVED. (The agent proxy reported 1 refused connection to
  www.google.com:443 during the run — another chain's browser class, R-98 N6; java was not traced here, CONV-F traced it: 0.)
- P9' THE MAP (Q5), by grep/read in T: the new field lives on `reports.schedule_read.Schedule` (last, default None,
  compare=False, repr=False). Reached only through `OnePagerDoc.schedule` (field compare=False, hash=False, repr=False).
  * asdict sites in src: onepager.layout_json(Layout) and onepager_compare.compare_json(CompareDoc) + :2740 layout — Layout
    (Lane/Placed/Tick/Band: str/float/list fields) and CompareDoc (CompareRow, LaneSummary, SlackInfo: plain fields) hold NO
    OnePagerDoc and NO Schedule. engine/summary + web/performance asdict: POLARIS types. => asdict never reaches it.
  * repr: OnePagerDoc's `_repr_since_2_4` skips repr=False fields (schedule). The new field is repr=False too.
  * writers / record: `grep "\.schedule\b" src/schedule_forensics/reports/` -> only `said.schedule` (Words) — session_payload,
    pptx, pdf, xlsx never read doc.schedule. doc.notes: built in lodestar_schedule from the Schedule's notes, not the new field.
  * readers of doc.schedule: web/lodestar_schedule.py (fields, names, slack, held/release), web/lodestar_studio.py (page),
    web/lodestar_actions.py:569 (None test). card_line / slot_line (lodestar_schedule) are page-only; I do NOT edit them: the
    converter sentence is added in lodestar_studio `_card_said` / `_slot_info` (page).
  * OnePagerDoc does not change. => NO STOP condition reached.
- DECISIONS forced by the tree (not in the design's words; each keeps existing tests' meaning):
  (a) `Capability.fingerprint = field(default="", compare=False)`: 20+ asserts compare `capability() == Capability(True, java,
      home, "")`; compare=False keeps each assert meaning what it meant.
  (b) intake keeps calling through `mpp_bridge.convert` (tests monkeypatch it: test_lodestar_intake :174/:270/:279, server
      :2146/:2239): the sibling `convert_named` calls `convert` by its module name and reads the converter `convert` recorded
      in a thread-local (one conversion at a time anyway); a fake `convert` records none -> the page names nothing.
  (c) `_find_mpxj()` keeps its 2-tuple (tests :532/:683 compare it); the fingerprint comes from a new `_find_converter()`.
  (d) D4 (c)'s start line is printed by `lodestar/__main__.py main()` (where every start line is printed; server.py prints
      nothing) — one `_say(...)` call; the text comes from mpp_bridge.
## BUILT (16:30-16:41Z) — T's files (git diff in T)
- mpp_bridge.py: _PIN (25 literals, provenance comment), PIN_DIGEST 6daad6a1… (== CONV-D's), _sha256 (read() loop),
  _identity, _judge (today's checks in today's order, THEN identity), _find_converter (pins: mismatch REFUSED; places:
  mismatch PASSED OVER, other refusals STOP), _find_mpxj (2-tuple kept), converter_at_start, Capability.fingerprint
  (compare=False), Converter (+ said()), convert_named (thread-local hand-off from convert), _console (one line per
  conversion), docstring paragraph + Law 1 sentence. intake.read -> convert_named, replace(schedule, converted_by=...).
  reports/schedule_read.Schedule.converted_by (last; None; compare=False, repr=False). web/lodestar_studio.py: _read_with,
  the card's 2nd ls-file-sub line (data-no-i18n), _slot_info appends it; imports lodestar.mpp_bridge (LODESTAR-only module).
  lodestar/__main__.py main(): one `_say(mpp_bridge.converter_at_start())` under the banner (D4 (c)).
- FIXTURE MOVE + PINS in tests/lodestar/test_lodestar_mpp_bridge.py (each with its reason in a comment):
  * FAKE_CLASS / FAKE_JAR / FAKE_PIN constants; Machine.mpxj writes them; `machine` fixture: setattr(_PIN, FAKE_PIN).
  * test_from_source_the_checkout_is_recognised_by_its_exact_layout_only: setattr(_PIN, FAKE_PIN) (own fake, no fixture).
  * test_a_jar_reached_through_a_link_in_another_users_folder_is_refused[*]: setitem(_PIN, "lib/extra.jar", sha(FAKE_JAR)).
  * test_a_real_java_named_by_a_full_path_converts_when_the_working_folder_is_gone: setattr(_PIN, _SHIPPED_PIN) (the
    REAL converter; _SHIPPED_PIN read at import like _SHIPPED_WINDOWS_ROOTS).
  * archive children (test_inside_an_archive…, test_started_by_a_relative_name…): child sets _PIN from env FAKE_PIN; run()
    reads the report from the LAST stdout line and asserts every earlier line is a "Read with the .mpp converter at " line.
  * PIN MOVED: test_the_names_other_stages_use_are_these — Capability fields + "fingerprint" (D3).
  * PIN MOVED: test_the_module_is_python_3_10_and_imports_only_these_standard_modules — + "hashlib", "sys".
  * PIN MOVED: test_a_version_banner_on_stdout_is_read_and_nothing_reaches_the_console — capfd was ("",""), now exactly
    (the one converter line, "") — nothing a JVM says still reaches it.
  RESULT: tests/lodestar/test_lodestar_mpp_bridge.py "263 passed in 46.45s" (base: 263 passed).
- NEW tests/lodestar/test_lodestar_converter_pin.py (22 cases): GREEN on T "22 passed in 4.68s".
  RED on daee665's src (git archive daee665 src -> scratch/CONV-B/base; PYTHONPATH=base/src:T/tests): "20 failed, 2 passed".
  T2's red line: "Failed: a July-like converter was run: done parts {6997: 0.736842, 5541: 0.767857, 5540: 0.767857,
  5543: 0.892857}" (the hole, through the real upload route). The 2 green on base: T10 (order kept: base also refuses the
  incomplete first folder — its red is the mutant "identity before today's checks") and T9 (its child imports T/src by
  path; its red is the 3.10 mutant `hashlib.file_digest`). T12 (bootclasspath, real Java): passes on base AND T (a named
  limit, loud on both; pinned so nothing makes it silent) — after pinning LODESTAR_MPXJ=VENDORED in the test.
(Section times are approximate; `date -u` read 16:41:03Z after the red/green, 16:55:23Z after the gate.)
## MUTANTS (scratch/CONV-B/mut/run.py: each a copy of T/src with ONE change; the named tests; 16:45-16:55Z)
  M1 identity removed -> RED T1 + T2 | M2 jars not hashed -> RED T6[a swapped jar] | M3 extra files ignored -> RED
  T6[an extra jar], T6[an extra class file] | M4 case-blind on POSIX -> RED T6[a jar named .JAR] | M5 unpinned search stops
  at the first mismatch -> RED T8 | M6 a mismatched PIN passed over (break) -> RED T7 | M7 page line dropped -> RED T4, T11
  (Compare) | M8 the converter's path/hash into doc.notes (lodestar_schedule derive) -> RED T4 at the page-JSON check;
  M8b (same, T4's JSON line removed in a copy of the test) -> RED at "('xlsx', '/tmp/pytest…')": the export grep has teeth
  | M10 identity before today's checks -> RED T10 | M11 card reads a per-source cache that survives restore/let-go -> RED
  T11 | M12 normcase dropped (Windows simulated) -> RED test_on_windows… | M13 hashlib.file_digest (3.11 API) -> RED T9 on
  3.10 (after T9 was changed to import the module UNDER TEST's src: before, its child imported T/src and M13 SURVIVED)
  | M14 console line dropped -> RED T5 | M15 start line dropped -> RED T5-start x3.
  M9 (the lockstep test reading the pin): see below.
  M9 (lockstep teeth): a tree whose tools/mpxj has jsoup-1.22.1.jar swapped for txw2's bytes (scratch/CONV-B/mut/M9): T3
  as written -> "1 failed"; T3 mutated to read `dict(mpp_bridge._PIN)` instead of hashing tools/mpxj -> "1 passed" (the
  mutant test SURVIVES the changed converter: the written test's independence from the pin is what gives it teeth).
## CENSUS (16:47-16:52Z)
- CONVERSION (scratch/CONV-B/census/convert.py, T's REAL intake/bridge from source, the checkout's tools/mpxj, Java 21):
  29 tracked .mpp, rc 0 each; "used=…/wt/CONV/tools/mpxj db634566a65ad7e1" on 29/29; TPD > 0 on 29/29 (min 3, Jacked up
  Schedule 2; P1' re-measured through the NEW bridge); intake.read's Schedule.converted_by = (that folder, db634566…);
  the console printed 30 "Read with the .mpp converter at …" lines for 30 conversions (29 + one intake.read).
- COUNTS (scratch/CONV-B/census/count.py, my own: read_mspdi + `_shading`/`unshaded_why`, per file a sha256 of
  repr(Schedule)) over 71 files = the 29 conversions + CONV-D's 42 tracked MSPDI (re-pointed to T):
  * T, 3.13: TOTAL shaded 8688 stopped 265 withheld 9; the 29 .mpp alone: "shaded 5340 stopped 166 withheld 4" == R-139's
    acceptance line and CONV-D/CONV-A's NEW census.
  * T on 3.10 (through an archive built from T into scratch by build_lodestar.build(): sha256 97390239…; NOT the tracked
    pyz): every record identical to 3.13 ("t310==t313 True 71"). (3.10 straight from src fails to import web/ — its
    __init__ needs the product; the archive replaces it.)
  * GUARD 3 (base = daee665's src): repr digests T vs base: 0 differ; counts: 0 differ (71 files).
- THE C' TABLE: tests/reports/test_schedule_splits.py — see the gate below (its regeneration test runs with Java here).
## THE GATE (16:52-17:00Z; one file per pytest run, PYTHONPATH=T/src:T/tests, LODESTAR_PYTHON310 set)
  converter_pin 22 passed | mpp_bridge 263 passed | intake 38 | server 197 | lane_s_tools 41 | ai/test_txlog_law1 63 |
  py310 11 | pyz "2 failed, 34 passed" = the lockstep pair (test_committed_pyz_is_byte_identical_to_a_fresh_build,
  test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim): REBUILD NEEDED | reports/test_schedule_splits
  243 passed, 0 skipped (the regeneration test ran with Java: the C' TABLE DIFFS 0) | stopped_tasks 22 | schedule_card 24
  | surface_uid 26 | web/test_onepager_matching_notice 18 | schedule_page 539 | studio_api 27 | lane_s_card 1 |
  page_hygiene 13 | schedule_words 109 | studio_schedule_controls 51 | deck_studio 13 | deck_page 3 | launch 5 |
  change_log_complete 6 | review_findings 29 | lane_s_doors 18 | lane_s_fail_closed 86 | progress_page 83 |
  guards/test_intake_manifest 12 | reports/test_schedule_read 420 | reports/test_onepager_schedule_tables 15 |
  reports/test_workbook_marking 12 | test_startup_bootstrap 6.
  ruff check: "All checks passed!"; ruff format --check: "2410 files already formatted"; mypy src/: "Success: no issues
  found in 195 source files"; bandit -q -r src: exit 0.
- 3.10 PROBE of the changed archive members: an archive built from T into scratch (not the tracked pyz), python3.10 -I:
  imports intake, mpp_bridge, __main__, web.lodestar_studio; converter_at_start() answers; intake.read of
  Project5_TAMPERED.mpp with LODESTAR_MPXJ=T/tools/mpxj -> Schedule, converted_by sha db634566a65ad7e1, console line printed.
  Browser files that render the studio card: schedule_card_browser 13 passed | page_hygiene_browser 9 | studio_browser 80.
  NOT RUN (browser, the card's .mpp line is unreachable without a converter there): deck_browser, frame_browser,
  page_space_browser, progress_browser, schedule_page_browser; tests/web/* and tests/reports/* files that only MENTION
  lodestar_studio (axis_titles, bar_drill, monolith_split_contract, onepager_bar_ink, onepager_deck_render,
  presentation_fixes, painters_render, summary_fit).
## DEVIATIONS / FOR THE LEAD (no STOP condition reached; Q5's map clean)
- Capability.fingerprint is `field(default="", compare=False)` (D3 named the field; compare=False keeps 20+ equality asserts).
- convert_named = convert + a thread-local hand-off (tests monkeypatch `mpp_bridge.convert`); intake calls convert_named.
- D4 (c)'s start line is in lodestar/__main__.py main() (the brief said "the server's start line"; server.py prints nothing).
- web/lodestar_studio.py now imports schedule_forensics.lodestar.mpp_bridge (a new web->lodestar edge; studio is a
  LODESTAR-only archive member, no cycle) for the ONE source of the words (Converter.said).
- PINS MOVED BY NAME (test_lodestar_mpp_bridge.py; each old value in a comment): test_the_names_other_stages_use_are_these
  (+fingerprint), test_the_module_is_python_3_10_and_imports_only_these_standard_modules (+hashlib, +sys),
  test_a_version_banner_on_stdout_is_read_and_nothing_reaches_the_console (("","") -> (the one converter line, "")).
- HARNESS (no assert): FAKE_* constants + machine fixture pin; setup lines in test_from_source_the_checkout…, the link
  tests, test_a_real_java_named_by_a_full_path…; archive children set _PIN from env and their report is the last stdout line.
- The unpinned refusal names path + class sha only (D2); a jar-only difference therefore shows OUR class hash beside a
  folder that is not ours (true, maybe puzzling); the pinned refusal names up to 3 differences.
## UNVERIFIED
- Windows (normcase only SIMULATED with ntpath.normcase; real paths, on-access scanner timing); MPP8/9/12 (no file);
  -javaagent / --patch-module routes; the hash-to-load gap not raced; the operator's own file (not here); real headed
  browsers beyond the three files above. Nothing of POLARIS touched (tools/mpxj, importers, installers).
## NEXT: CONV-V1 (the lead launches). REBUILD NEEDED (lodestar/LODESTAR.pyz; the two lockstep tests red until then).
