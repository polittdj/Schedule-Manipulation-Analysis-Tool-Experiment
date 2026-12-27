# CONV-FIX1 RETURN (lane CONV loop-1 fixer, Opus 5.5, 2026-12-11 17:50Z). STATUS: DONE. Notes: notes/CONV-FIX1.md
R-143's five items only; src change in `lodestar/mpp_bridge.py` alone.
- F1 (PRODUCT): `_identity` collects every spelling per normcase key; a second spelling is a difference
  ("<name> is extra, a second spelling of <first>"), so nothing goes unhashed. Red first on T: V1's case
  "available=True" (judged ours). Mutant MF1 (check removed) red by name x2; MF1b (overwrite, check kept) EQUIVALENT.
- F2 (TEETH): test parametrized over the 25 tracked files (names read from tools/mpxj), each +1 byte: pinned refused
  naming it, unpinned passed over, never run. V1b (MPXJ jar unhashed) red [lib/mpxj-16.2.0.jar]; class not compared red
  [classes/MpxjToMspdi.class]; 24-of-25 red [lib/txw2-3.0.2.jar].
- X1 (TEXT): passed-over refusal = its sentence + `_KEEP_OURS` + `_XML_WAY` (no `_MPXJ_WAY` pin invitation); start
  line = the refusal's own sentence (no "No .mpp converter (will be used):" prefix). Words pinned whole; 3 mutants red by name.
- N2: archive child asserts EXACTLY one full converter line per conversion (0,0,1,1,1); mutants line twice / dropped
  red on both interpreters (both SURVIVE the old parse: shown).
- N4: T12 now matches the non-zero-exit refusal; mutant "non-zero exit as success" red (survives the old match: shown).
PINS MOVED/TIGHTENED BY NAME: T5-start [another]/[none]; T12's match; test_inside_an_archive…'s console parse.
GATE: pin 51 | bridge 263 | server 197 | intake 38 | lane_s_tools 41 | py310 11 | launch 5 | startup_bootstrap 6 |
txlog_law1 63 | java_search_roots 39 | pyz 2 lockstep reds: REBUILD NEEDED | ruff, format, mypy, bandit clean.
UNVERIFIED: Windows (F1 simulated); operator's file; the five browser files (RV1's).
