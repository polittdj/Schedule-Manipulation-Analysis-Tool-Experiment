# Pe-fix-v1-r2 RETURN (fixer, G6 / Pe, round R-65; A179; Sonnet 5.5) — 2026-12-09 ~01:55Z — FIXED
wt/Pe HEAD H6 2668bf89; schedule_forensics imported from wt/Pe/src; src diff 0; only Pe's 3 untracked test files edited. M untouched.
Notes notes/Pe-fix-v1-r2.md; scratch scratch/Pe-fix-v1-r2/ (mutants mut/O3L, O4P, MK; probes; mutrun.sh/out; tests_before = A2's file before my edit).
D1 FIXED (LAW 1 guard survivor, the CLASS). Every marking assertion of the three files now runs CUI AND UNCLASSIFIED:
  - tests/reports A2: parametrized [cui|unclassified] x [timeline|compare] (10 tests now; _exports(kind, task, unclassified=False): POLARIS²
    SessionState ai_config.classification UNCLASSIFIED, LodestarState(unclassified=True)). Each program's pptx slides and LODESTAR's pdf pages
    (annex included, K=3, K+1) read both strips == the program's own derivation (_cui_marking / lodestar_shell.marking) == the typed sentence
    (CUI literal / htmlkit.UNCLASSIFIED_MARKING); ONE source line as typed. K, annex count and LINES unchanged.
  - tests/lodestar B1: already CUI-then-/marking-UNCLASSIFIED for pptx + pdf; ADDED the way back (/marking cui -> every strip CUI again).
  - tests/web C1 + its UNCLASSIFIED twin (fix-v1) kept as is: sheets of both programs under both markings. C3 carries no marking assertion.
  RED BY NAME (final files; each in my own scratch copy of src; pristine "10 passed" / "3 passed" / "14 passed"):
  O3 (POLARIS² pptx routes hard-code CUI) -> A2[timeline-unclassified], [compare-unclassified] "2 failed, 8 passed" (the old A2: "4 passed", seen).
  O3L (lodestar/server.py line 921: export routes hard-code CUI) -> A2[t-uncl],[c-uncl] "2 failed"; B1 x3 "3 failed".
  V1 (studio paintMarks hard-coded) -> C1 twin [t,c] "2 failed, 3 passed"; V4 (POLARIS² strip hard-coded) -> C1 twin "2 failed".
  MK (mine: /marking action sticky-UNCLASSIFIED) -> B1 x3 "3 failed" (the way-back step; B1 without it passes this).
D2 FIXED (TEETH on a LAW 1 pin). A2, on the last slide of each program's pptx and on the last SLIDE page (pages[k-1]) of LODESTAR's pdf:
  the shape named "Lane name: " + MARKS == MARKS whole, and the shape named "Label: " + task == task whole (the task separately). The old
  `task in last and MARKS in last` stays (task's text contains MARKS: that is why it was vacuous).
  RED: O4 (pptx _lane_name drops <b>) -> A2 x4 "4 failed, 6 passed" (old A2 "4 passed"); O4P (mine: pdf lane name drops <b>) -> x4 "4 failed";
  the message is the lane assert ("assert 'Area & \"Team\" 's' == 'Area & \"Team\" <b>'s'").
D3 FIXED (TEXT). web module docstring: C1 bullet "equal as values (JSON.parse reads 7.0 as 7; A1 of tests/reports/... holds the bytes)";
  C2 bullet, C2's test docstring and _sweep_polaris say LODESTAR's sweep reads every slide text, POLARIS²'s only the texts set INSIDE a bar
  (pps._INSIDE_INK), the every-text POLARIS² sweep = BACKLOG stage E (~1 h). Module docstrings of A2/B1/C1 also name the UNCLASSIFIED twins.
  Probe d3.py: the deck's JSON holds 177 integral floats; the JS-style 7.0->7 deck "equal as values: True, bytes equal: False" (claim true).
  Probe V3 (verifier's every-other-text opacity .06 on POLARIS²) -> C2[polaris-console] "1 passed": the narrowed words are true, the gap stays backlog.
ANTI-WEAKENING: no assert deleted or loosened. A2's `marking == "<CUI literal>"` became `marking == typed` (typed == the same literal for the cui id).
  Added: A2 unclassified id + 2 lane/label asserts x (pptx, pdf), B1 way-back block, docstrings, imports (dataclasses, Classification, UNCLASSIFIED_MARKING).
EVERY MUTANT NAMED SO FAR re-run on the final files, each red by name (mutrun.out): MA1 A1[t,c]; MA2 A2 x4; MA3 A3[pptx,pdf]; V5 A2 x4; MB1, MB2 B1 x3;
  MC1 C1[t,c]; V1, V4 C1 twin; MC2 C2 lodestar x4; MC3 C2 x8; MC4b C4 "1 failed"; O3, O3L, O4 (and O4P, MK). The dates mutant (C3, fix-v1) is untouched code.
RUNS (one process at a time): reports "10 passed in 19.34s"; lodestar "3 passed in 6.50s"; browser module default fonts "14 passed in 138.19s";
  CI fonts (fonts-ci3.conf) "14 passed in 130.73s"; tests/guards/test_browser_resolver.py "5 passed" (chromium.launch( only in the web file; 0 in the other two).
  ruff check . "All checks passed!"; ruff format --check . "2157 files already formatted". Other must-hold files not re-run: src and shared helpers untouched.
BACKLOG: C2's POLARIS² every-text contrast sweep (~1 h, stage E; V3 survives, now disclosed). NUMBERS / LAW 1 lines for stage E: A2 (both markings), B1, C1 + twin, C3.
UNVERIFIED: Chrome 159 on CI; PowerPoint rendering. lead_ruling_needed: none.
