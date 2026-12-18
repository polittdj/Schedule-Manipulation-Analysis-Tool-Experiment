# Pe-fix-v1 RETURN (fixer, G6 / Pe, A179; Sonnet 5.5) — 2026-12-09 ~01:10Z — FIXED
wt/Pe HEAD H6 2668bf89; schedule_forensics imported from wt/Pe/src; src diff 0; only Pe's 3 untracked test files touched (2 of them). M untouched.
Notes notes/Pe-fix-v1.md; scratch scratch/Pe-fix-v1/ (mutant copies mut/V4, mut/V5; instrument copies tests_old, tests_d3).
D1 FIXED (LAW 1 guard survivor). tests/web/test_onepager_deck_render.py gains
  test_both_programs_print_an_unclassified_deck_with_the_unclassified_marking [timeline|compare]: the same two decks, an UNCLASSIFIED
  session on BOTH programs (LodestarState.unclassified=True via a new `unclassified` arg of _lodestar; POLARIS² ai_config.classification
  UNCLASSIFIED via a new `unclassified` arg of _polaris_state; both defaults False, so every old caller is unchanged). Every printed sheet:
  LODESTAR kids [mark,slide,source,mark], both strips == lodestar_shell.marking(True)[1], POLARIS² both strips == chrome._cui_marking(st)[1],
  ONE source line each (typed, as C1), keys == the pager's page k, K sheets, sentinel on no sheet; asserts want_pol == want_ls ==
  UNCLASSIFIED_MARKING != CUI_MARKING (the two derivations agree and are not the CUI sentence).
  RED: V1 (scratch/Pe-v1/mut/V1, lodestar_studio.js paintMarks always the CUI text) -> "2 failed, 12 deselected" (both params, by name);
  pristine "2 passed". Twin mutant V4 (my copy: POLARIS² onepager_links.js strip() writes the CUI text always) -> new test "2 failed";
  C1 on V4 "2 passed" (C1 judges CUI only — it is the new test that sees the other marking).
D2 FIXED (TEETH on a LAW 1 guard). tests/reports/test_onepager_deck_render.py: SPELLINGS gains the alt-text spelling twice
  (html.escape(json.dumps(SENTINEL)[1:-1], quote=False).replace('"','&quot;') = `S1&lt;b&gt;&amp;\&quot;'`, and the quote=True one with
  `&#x27;`), derived by the stdlib, not by pptx._attr. The twin test_the_sentinel_search_finds_it_where_it_is_drawn also blanks every drawn
  <a:t> run holding the sentinel (_DRAWN_RUN) in each program's pptx, asserts the alt-text sentinel is still there, and asserts _found()
  finds it THERE (both programs, both kinds). RED first: twin with the old SPELLINGS "2 failed" (timeline, compare); green after "8 passed".
  Teeth: V5 (my copy: pptx.py descr gets the sentinel appended, alt text only) -> A2 [timeline,compare] "2 failed"; the SAME V5 against an
  instrument copy with the OLD spellings (scratch/Pe-fix-v1/tests_old) -> "2 passed" (the defect, shown).
D3 FIXED (TEXT on a LAW 1 pin). Option "add the dates". C3 `words` is unchanged; a `dates` set (every start/finish of the case's rows as the
  slide writes them, M/D/YY — probe d3probe.py read '2/18/26', '7/14/27' in the bar labels / ticks) is checked with boundaries (`2/4/27`
  is not `12/4/27`): no date of the list on the no-slide sheet; the twin's drawn print holds >= 10 of them. Docstring now states M/D/YY.
  RED: instrument copy tests_d3 (the no-slide sheet shown as the twin's dates only) -> new check "AssertionError: a date of the list on the
  no-slide sheet"; the old words-only check on the same mutant "1 passed" (it could not see a date). Pristine "1 passed".
ANTI-WEAKENING: no assert deleted or changed. Added: 1 test, 1 regex constant, 2 spellings, 4 asserts in the twin, 2 asserts + 1 helper in C3,
  imports (dataclasses, re, Classification, _cui_marking, UNCLASSIFIED_MARKING, lodestar_shell.marking), docstring text. C1 is untouched.
VERIFIER'S MUTANTS (scratch/Pe-v1/mut, re-run against the fixed files, each red BY NAME): MA1 "2 failed, 6 passed"; MA2 "2 failed, 6 passed";
  MA3 "2 failed, 6 passed"; MB1 "3 failed"; MB2 "3 failed"; MC1 "2 failed" (C1 [t,c]); MC2 "4 failed, 7 passed" (lodestar x4); MC3 "8 failed"
  (-k every_page_reads); MC4b "1 failed" (C4). V1 now red (D1). V2/V3 (verifier's backlog 1 and the no-slide strips) untouched by this fix.
RUNS (one process at a time): reports file "8 passed in 13.27s"; lodestar file "3 passed in 5.73s"; browser module default fonts
  "14 passed in 110.44s"; CI fonts (fonts-ci3.conf) "14 passed in 114.16s"; tests/guards/test_browser_resolver.py "5 passed" (chromium.launch( only
  in tests/web/test_onepager_deck_render.py of the 3 files: grep 0 in the other two). ruff check . "All checks passed!"; ruff format --check .
  "2157 files already formatted". No src file read-edited; mypy / bandit not re-run (tests only, no src change).
BACKLOG (from the verifier, not mine to fix): (1) C2's POLARIS² half judges inside-bar texts only (V3, ~5 min narrow the words / ~1 h sweep).
UNVERIFIED: CI's Chrome 159; PowerPoint rendering. The unclassified test assumes the studio's /marking-less start (LodestarState.unclassified)
  is the same print path as the /marking form; the verifier's probe l1.py covered the state flag, and Pj's F8 holds the /marking form for POLARIS².
lead_ruling_needed: none.
