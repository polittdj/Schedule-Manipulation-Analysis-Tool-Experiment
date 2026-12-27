# CONV-FIX2 RETURN (Opus 5.5; R-146) — status FAILED (work built, the GATE NOT FINISHED)
BUILT in T (src: lodestar/mpp_bridge.py, lodestar/__main__.py; tests: tests/lodestar/test_lodestar_converter_pin.py):
- TEETH-1/2: T6 gains [a hidden jar], [a resource in classes] (tests only; T was right).
- TEXT-1: a STOP refusal after passed-over folders appends "Passed over before it, not the converter this LODESTAR was built with: <path> (its MpxjToMspdi.class sha256 <16>…)."; docstrings made true.
- F1 sentence: "lib/MPXJ-16.2.0.JAR and lib/mpxj-16.2.0.jar are spellings of one name" (pin moved BY NAME, old line in comment).
- W44: cp437 `_console` test; `_say` maps "…" -> "..." (+ test).
RED FIRST: 4 failed / 52 passed before the src fix; 56 passed after.
MUTANTS red BY NAME: W14c, W24, W44 (V2's, re-created), MT1, MT2, MS1, MF1s, MF1; control 56 passed; W14c/W24/W44 survive with the new cases deselected (teeth gained).
PINS MOVED: test_two_spellings_of_one_name_under_the_case_rule_are_not_ours (R-146 words).
GATE: converter_pin 56 passed ONLY. NOT RUN (stopped by the harness): mpp_bridge + 12 other files, ruff, format, mypy, bandit, the 3.10 probe. REBUILD NEEDED.
UNVERIFIED: Windows itself; the operator's file.
