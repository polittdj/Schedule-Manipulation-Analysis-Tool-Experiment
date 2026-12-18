# Pe-fix-v2 RETURN (fixer, G6 / Pe, R-67; A179; Sonnet 5.5) — 2026-12-09 ~03:05Z — FIXED
wt/Pe HEAD H6 2668bf89; schedule_forensics imported from wt/Pe/src; src diff 0; only Pe's 3 untracked test files edited. M untouched.
Notes notes/Pe-fix-v2.md; scratch scratch/Pe-fix-v2/ (mut/K1Z K1P K1N, mutall.sh/out/mutall.out, probe1.py, probe_text.py, out/).
D1 FIXED (LAW 1 guard survivor, R-65's class at K = 1). tests/web/test_onepager_deck_render.py: NEW test
  test_both_programs_print_a_one_slide_list_with_the_sessions_marking, [timeline|compare] x [cui|unclassified] = 4 ids. Lists of ONE slide,
  typed with provenance (probe1.py): timeline-253 (7 items, K1) 'Source: list-253.xlsx · 7 items · generated 2027-09-01 by ', compare-309
  (4 rows, K1). LODESTAR: the studio's `.ls-print-zone` read under print media (children kinds+visibility == mark, slide, source, mark;
  both strips == typed marking, the OTHER marking on the sheet nowhere; ONE source line == typed line + "LODESTAR"; keys == the deck seam's page;
  no #lsPrintPages; sentinel nowhere; page.pdf 1 sheet Letter + A4; after afterprint 0 `.ls-print-source`). POLARIS²: ONE sheet through
  pj._print_starts/_sheets (strips == typed, one source line, keys), 1 page object Letter + A4. `_studio` gained `deck=False` (no pager at K=1).
  RED BEFORE GREEN (scratch src copies; pristine "4 passed in 9.30s"):
  K1Z (studio K=1 branch writes the CUI sentence) -> [timeline-unclassified], [compare-unclassified] "2 failed, 2 passed" (the marks assert; the
  old suite "5 passed" / "80 passed" / "96 passed" per Pe-v2). Also with Pe-v2's own K1Z copy: same "2 failed, 2 passed".
  K1P (mine: POLARIS² strip() writes the CUI sentence at K=1 only) -> same two ids "2 failed, 4 passed". K1N (mine: K=1 branch writes the source
  line twice) -> all four ids "4 failed". Failure message of K1Z/K1P is the marks assert vs the UNCLASSIFIED sentence.
D2 FIXED (TEXT). reports module docstring: the "uploaded the way a browser uploads it" clause replaced by "HOW A TEST LOADS THE LIST differs": A1
  uploads (multipart POSTs, `_load_by_http`), A2 loads by the upload's own ACTION (act.load_list / load_compare; five marks need the action),
  A3 sets the state's attributes (setattr). Probe_text.py: `_load_by_http` call sites 135 (def) and 198 (A1 only); act.load_list 253 and
  act.load_compare 259 (A2's `_loaded`); setattr(lod, 532 (A3).
D3 FIXED (TEXT). lodestar module docstring: "/onepager/clear (Timeline; the Compare case posts /onepager-compare/clear)". Probe_text.py ran the
  test recording each `_pressed` path: timeline ['/onepager/clear'], compare ['/onepager-compare/clear'].
Web module docstring: C1's K=1 bullet, NUMBERS / LAW 1 lines name the K=1 test (text only).
ANTI-WEAKENING: no assert deleted or loosened; only additions (test, `deck` argument defaulting to the old behaviour, docstrings).
EVERY MUTANT NAMED SO FAR re-run on the final files (out/mutall.out), each red by name: MA1 A1[t,c]; MA2 A2 x4; MA3 A3[pptx,pdf]; V5 A2 x4;
  O3 A2[t-uncl,c-uncl]; O3L A2[uncl x2] and lodestar x3; O4, O4P A2 x4; MB1, MB2, MK lodestar x3; MC1 C1[t,c] "2 failed"; V1 C1 twin x2 + K=1 uncl x2
  "4 failed"; V4 same "4 failed"; MC2 C2 lodestar x4; MC3 C2 x8; MC4b C4 "1 failed"; K1Z, K1P, K1N above. (The dates mutant is C3 code, untouched.)
RUNS (one process at a time): reports "10 passed in 18.69s"; lodestar "3 passed in 5.91s"; web module default fonts "18 passed in 130.49s";
  CI fonts (fonts-ci3.conf) "18 passed in 129.17s"; tests/guards/test_browser_resolver.py "5 passed"; the 3 files collect "31 tests". ruff check .
  "All checks passed!"; ruff format --check . "2157 files already formatted". Other must-hold files not re-run: src and shared helpers untouched.
BACKLOG: V3 (POLARIS²'s every-text contrast sweep, ~1 h) stays stage E (R-67).
NUMBERS / LAW 1 for stage E: the K=1 test (both markings, both programs), plus the earlier lines. UNVERIFIED: Chrome 159 on CI.
lead_ruling_needed: none.
