# CONV-FIX2 — lane CONV loop 2 fixer (R-146). Opus 5.5 (Fable spent). Session 17, lead A183.
T = /tmp/claude-0/s/802787920585/scratchpad/build/wt/CONV. Scratch: $B/scratch/CONV-FIX2/
Started: (date -u below)
## Status
- read: _COMMON-S17, _COMMON-S16, STAGE-RULES, A181, A182, A183 (R-146), lanes/CONV.md LOOP 2.
Fri Dec 11 19:15:39 UTC 2026
- IMPORT TRAP proved: PYTHONPATH=T/src:T/tests python -c "import schedule_forensics as s; print(s.__file__)" -> T/src/schedule_forensics/__init__.py
- Copy of T as FIX1/RV1/V2 left it (pre-fix): scratch/CONV-FIX2/pre/{src,test_lodestar_converter_pin.py,test_lodestar_mpp_bridge.py}
## QC-3 (19:20Z) — premises, each attacked by an executed probe on UNCHANGED T (scratch/CONV-FIX2/probe/qc3.py; out qc3-pre.out)
- A1 T judges a hidden lib jar (lib/.x.jar) not ours: ('pass', 'lib/.x.jar is extra') — HOLDS (so TEETH-1's test is green on T; its red is W14c).
- A2 T judges a resource under classes not ours: ('pass', 'classes/META-INF/services/java.nio.file.spi.FileSystemProvider is extra') — HOLDS (TEETH-2 likewise).
- A3 C1 composite (July beside -> passed over; incomplete in the install root -> STOP): start line = only the STOP sentence;
  capability().reason names the passed-over beside folder: False — the TEXT-1 defect REPRODUCED.
- A4 `_say` on a cp437 stream: 'sha256 db634566a65ad7e1? - a - b' — "…" -> "?" REPRODUCED.
- A5 `_console` on cp437: 'sha256 db634566a65ad7e1... - a ? b' — the fallback works on T (W44's red is the mutant). NOTE: `_console`
  maps "…" and "—" only, not "·" ("?"): out of R-146's scope, not changed (no console line of the bridge carries "·": grep).
- A6 F1 sentence on T: 'lib/mpxj-16.2.0.jar is extra, a second spelling of lib/MPXJ-16.2.0.JAR' — names our correct jar "extra" (RV1 NOTE-a) REPRODUCED.
No premise fell; nothing outside R-146 needed.
## RED FIRST (19:18Z) — tests written, src untouched: `pytest tests/lodestar/test_lodestar_converter_pin.py` -> "4 failed, 52 passed" (scratch/CONV-FIX2/red1.out)
- RED test_a_refusal_that_stops_the_search_names_the_converters_passed_over_before_it (TEXT-1): reason = only the STOP sentence + _MPXJ_WAY.
- RED test_two_spellings_of_one_name_under_the_case_rule_are_not_ours[MPXJ-16.2.0.JAR] / [mpxj-16.2.0.jar] (F1 sentence, pin moved): "(lib/mpxj-16.2.0.jar is extra, a second spelling of lib/MPXJ-16.2.0.JAR)".
- RED test_the_start_line_on_a_console_that_cannot_show_an_ellipsis_says_three_dots (`_say`): "…66a65ad7e1?), the converter…".
- GREEN on T (TEETH tests: their red is the mutant): T6 [a hidden jar], [a resource in classes]; test_a_conversion_line_on_a_console_that_cannot_show_an_ellipsis_is_still_said (W44).
## FIX (19:19Z) — src only in mpp_bridge.py and lodestar/__main__.py
- F1 sentence (`_identity`): one difference per normcase key naming EVERY spelling alike: "lib/MPXJ-16.2.0.JAR and lib/mpxj-16.2.0.jar
  are spellings of one name" (was "<second> is extra, a second spelling of <first>"); docstring says so.
- TEXT-1 (`_find_converter`): a STOP after passed-over folders appends " Passed over before it, not the converter this LODESTAR was
  built with: <path> (its MpxjToMspdi.class sha256 <16>…); …." — same entries as the all-passed refusal. Module + function docstrings say it.
- `_say` (__main__): "…" -> "..." in the UnicodeEncodeError fallback; docstring says so.
- TEETH-1 / TEETH-2 / W44: tests only (T is right): T6 gains [a hidden jar] (lib/.extra-1.0.jar) and [a resource in classes]
  (classes/META-INF/services/java.nio.file.spi.FileSystemProvider); a cp437 `_console` test on Converter.said().
- GREEN: pin file "56 passed" (was 51 + 5 new cases).
## MUTANTS (19:19-19:22Z) — scratch/CONV-FIX2/mut/{muts.py,run.sh}: a copy of the FIXED T/src, ONE replacement asserted unique, the pin file run on it.
  Control V0 (no-op): "56 passed".
  W14c (V2's, re-created: `_identity` skips lib entries whose name starts with ".") -> RED test_a_converter_that_is_ours_but_for_one_file_is_not_ours[a hidden jar]
  W24 (V2's, re-created: `_identity` skips a non-.class file under classes/) -> RED …[a resource in classes]
  W44 (V2's, re-created: `_console`'s UnicodeEncodeError branch removed) -> RED test_a_conversion_line_on_a_console_that_cannot_show_an_ellipsis_is_still_said
  MT1 (TEXT-1 removed: `if passed:` -> `if False:`) -> RED test_a_refusal_that_stops_the_search_names_the_converters_passed_over_before_it
  MT2 (passed folders named without their class hash) -> RED the same
  MS1 (`_say`'s "…" map removed) -> RED test_the_start_line_on_a_console_that_cannot_show_an_ellipsis_says_three_dots
  MF1s (F1 sentence back to R-143's words) -> RED test_two_spellings_of_one_name_under_the_case_rule_are_not_ours[MPXJ-16.2.0.JAR] + [mpxj-16.2.0.jar]
  MF1 (FIX1's: second-spelling check removed) -> RED the same two (still killed after the rewrite).
  TEETH GAINED shown: W14c / W24 / W44 with the 4 new cases deselected (-k 'not hidden and not resource and not ellipsis') -> "52 passed" each (survive without them).
- 19:23Z the `_identity` docstring reflowed (one line > 100) — docstring only, after the mutant campaign; pin file re-run in the gate.
## IN PROGRESS (19:23Z): the gate in the background (scratch/CONV-FIX2/gate.sh -> gate.log): one test file per pytest run. NEXT: ruff, format, mypy, bandit, the 3.10 probe (probe/p310.py), RETURN.
## STOPPED EARLY by the harness (structured output demanded) — the gate was mid-run. RECORDED, NOT DONE:
- gate: ONLY converter_pin "56 passed" read; mpp_bridge and the rest were still running (gate.log). NOT RUN: ruff, format, mypy, bandit, probe/p310.py.
- NEXT STEP for whoever continues: read scratch/CONV-FIX2/gate.log to DONE; then ruff check . / ruff format --check . / mypy src/ / bandit -q -r src; python3.10 -I probe/p310.py T/src T/tools/mpxj. pyz lockstep reds expected: REBUILD NEEDED.
