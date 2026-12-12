# CONV-FIX1 — lane CONV, LOOP 1 FIXER (R-143). Agent model: Opus 5.5 (Fable spent until 2026-12-17 05:00Z).
Started 2026-12-11T17:42:04Z. T = /tmp/claude-0/s/802787920585/scratchpad/build/wt/CONV. Scratch: /tmp/claude-0/s/802787920585/scratchpad/build/scratch/CONV-FIX1/ (gone with the container: numbers live HERE).
Read whole: _COMMON-S17, _COMMON-S16, STAGE-RULES, RULINGS A181, A182, A183 (R-137..R-143), lanes/CONV.md, CONV-B.md, CONV-V1.md (+RETURNs).
Scope = R-143: F1, F2, X1, N2, N4 — nothing else.
## Progress
- IMPORT TRAP proved: PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)" -> T/src/schedule_forensics/__init__.py
- QC-3 premises (checked on T untouched):
  * F1: `_identity` keys `found` by os.path.normcase(name); a 2nd spelling overwrites the 1st -> never hashed (read the code; probe below).
  * X1: capability() appends `_MPXJ_WAY` ("…or set LODESTAR_MPXJ to it…") after the passed-over sentence that already ends in
    `_KEEP_OURS`; converter_at_start() prefixes "No .mpp converter will be used: " to a `why` that begins "The .mpp converter …".
  * N4: T12's refusal on T (probe scratch/CONV-FIX1/t12msg.py, real java 21, python -I): "The .mpp converter stopped on
    Project5.mpp (exit 1, java.lang.ClassFormatError). Open the schedule…" — the test matches only r"The \.mpp converter",
    which the mutant's "finished but wrote nothing" ALSO matches -> the survivor's cause.
  * N2: the first archive child converts 0,0,1,1,1 times over its five runs; the second archive child converts nothing and
    already parses stdout as ONE JSON document (untouched).
## RED FIRST on T as CONV-B left it (17:45Z; tests written first, src untouched; copy of that src kept at scratch/CONV-FIX1/pre/src)
- `pytest tests/lodestar/test_lodestar_converter_pin.py` -> "6 failed, 45 passed":
  * F1 test_two_spellings_of_one_name_under_the_case_rule_are_not_ours[MPXJ-16.2.0.JAR]: "Capability(available=True … fingerprint='db634566…')" = V1's "judged OURS" (PRODUCT, reproduced);
    [mpxj-16.2.0.jar]: refused but by "differs", not the second spelling (the pinned file named is order-luck).
  * X1 test_the_passed_over_refusal_names_one_fix_and_never_invites_a_pin: diff "+ … LODESTAR.pyz. Keep the whole mpxj folder (classes and lib) beside LODESTAR.pyz, or set LODESTAR_MPXJ to it; …".
  * X1 test_the_start_line_of_a_lodestar_that_cannot_tell_where_it_is_says_it_once: "'No .mpp converter: The .mpp converter was not looked for: …'".
  * X1 (moved pins) test_the_console_says_at_start_which_converter_would_run[none] / [another]: the stutter.
  * F2 test_each_pinned_file_with_other_bytes_makes_the_folder_not_ours[*25]: GREEN on T (a TEETH test: its red is the mutant).
- N2 tightened archive child (test_inside_an_archive…[python, python3.10]) and N4 tightened T12: GREEN on T (their reds are mutants, below).
## FIX (17:46Z) — src/schedule_forensics/lodestar/mpp_bridge.py only
- F1 `_identity`: `found.setdefault(key, place)`; `spellings[key]` lists every name per normcase key; each name past the first
  (sorted) is a difference "<name> is extra, a second spelling of <first>" (so hashing never runs on such a folder).
- X1 `_NONE_OURS = "The .mpp converter was not used: "` (the passed-over sentence starts with it, words unchanged);
  capability() leaves `_MPXJ_WAY` out when `missing.startswith(_NONE_OURS)`; converter_at_start() returns the refusal's own
  sentence (`why`, or `_NOWHERE…` when _HERE is None) — no "No .mpp converter (will be used):" prefix.
- GREEN: pin file "51 passed"; mpp_bridge file "263 passed".
## MUTANTS (17:47-17:50Z) — scratch/CONV-FIX1/mut.py: each a copy of the FIXED T/src with ONE change, T's tests run against it
  MF1 second-spelling check removed -> RED test_two_spellings_of_one_name_under_the_case_rule_are_not_ours[MPXJ-16.2.0.JAR] + [mpxj-16.2.0.jar]
  MF1b `found[key] = place` (overwrite) with the check KEPT -> 2 passed: EQUIVALENT by construction (a collision is a difference,
       so no byte is hashed on such a folder; which path `found` keeps cannot matter) — the check alone carries F1.
  MF2 (= V1b) lib/mpxj-16.2.0.jar not hashed -> RED test_each_pinned_file_with_other_bytes_makes_the_folder_not_ours[lib/mpxj-16.2.0.jar]
  MF2b the class not compared -> RED …[classes/MpxjToMspdi.class]   MF2c only 24 of 25 compared -> RED …[lib/txw2-3.0.2.jar]
  MX1a _MPXJ_WAY appended again -> RED test_the_passed_over_refusal_names_one_fix_and_never_invites_a_pin
  MX1b start line "No .mpp converter will be used: {why}" back -> RED test_the_console_says_at_start_which_converter_would_run[another], [none]
  MX1c lost-folder start "No .mpp converter: …" back -> RED test_the_start_line_of_a_lodestar_that_cannot_tell_where_it_is_says_it_once
  MN2a the console line said twice per conversion -> RED test_inside_an_archive_the_folders_beside_it_are_found_and_a_file_converts[python] + [python3.10]
  MN2b the console line dropped -> RED the same two
  MN4 `if code != 0:` -> `if False:` (a non-zero exit taken as success; the refusal becomes "finished but wrote nothing")
       -> RED test_a_java_option_that_loads_another_class_fails_loudly_never_silently
  TEETH GAINED, shown (scratch/CONV-FIX1/oldrepo = T's tests with ONLY the N2 / N4 asserts put back as CONV-B wrote them):
  MN2a / MN2b vs the OLD archive parse -> "2 passed" each (survive); MN4 vs the OLD T12 match -> "1 passed" (survives);
  control: fixed src + old T12 -> 1 passed.
## GATE (17:48-17:50Z, one file per pytest run, PYTHONPATH=T/src:T/tests, LODESTAR_PYTHON310 set)
  converter_pin 51 passed (was 22 + 29 new cases) | mpp_bridge 263 passed (both archive children on python AND python3.10:
  the 3.10 probe of the changed module) | server 197 | intake 38 | lane_s_tools 41 | py310 11 | launch 5 |
  test_startup_bootstrap 6 | ai/test_txlog_law1 63 | importers/test_java_search_roots 39 |
  pyz "2 failed, 34 passed" = test_committed_pyz_is_byte_identical_to_a_fresh_build + test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim: REBUILD NEEDED.
  ruff check "All checks passed!" (after one `ruff format` of my new helper line); ruff format --check "2410 files already
  formatted"; mypy src/ "Success: no issues found in 195 source files"; bandit -q -r src exit 0.
## PINS MOVED / TIGHTENED BY NAME (each with its old line in a comment beside it)
  - test_lodestar_converter_pin.py::test_the_console_says_at_start_which_converter_would_run[another] / [none] — startswith
    "No .mpp converter will be used: …" -> the exact refusal sentence (X1).
  - test_lodestar_converter_pin.py::test_a_java_option_that_loads_another_class_fails_loudly_never_silently — match
    r"The \.mpp converter" -> r"^The \.mpp converter stopped on Project5\.mpp \(exit [1-9][0-9]*, java\.lang\.ClassFormatError\)\. " (N4).
  - test_lodestar_mpp_bridge.py::test_inside_an_archive_the_folders_beside_it_are_found_and_a_file_converts — the child's
    console lines: "all start with 'Read with…'" -> EXACTLY `conversions` copies of the full line (folder + fake class hash);
    run() takes the count: 0, 0, 1, 1, 1 (N2).
## NEW TESTS: test_two_spellings_of_one_name_under_the_case_rule_are_not_ours[2] (F1),
  test_each_pinned_file_with_other_bytes_makes_the_folder_not_ours[25] (F2; names from the tracked tools/mpxj, not _PIN),
  test_the_passed_over_refusal_names_one_fix_and_never_invites_a_pin, test_the_start_line_of_a_lodestar_that_cannot_tell_where_it_is_says_it_once (X1).
## UNVERIFIED: Windows itself (F1 simulated with ntpath.normcase; whether java.exe's lib/* loads both spellings on a
  case-sensitive folder); the operator's file; the five browser files (CONV-RV1's). Nothing outside R-143's five items done.
## DONE 17:50Z. NEXT: CONV-RV1.
