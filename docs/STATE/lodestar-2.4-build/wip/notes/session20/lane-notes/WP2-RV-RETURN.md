# WP2-RV RETURN — Opus re-verify of WP2-A + WP2-B (B-TEETH-LAW, 16 rows), T = wt/WP2 @ 781091f + the fixers' edits

Fresh copy mut/WP2-RV/M; applier mut/WP2-RV/apply.py (fixers' mutants re-created from their notes, mine prefixed `rv_`);
logs runs/WP2-RV/ (first line of each = the module path: the copy for mutant runs, wt/WP2 for T runs). Notes: notes/WP2-RV.md.
"survived before" = the witness's own file(s) with the new witnesses deselected (a subset of the fixers' wider sets, whose
printed lines are quoted where I did not re-run a browser set).

**Tests only, proved:** status shows only 14 ` M tests/...`; private-index patch saved to
`patches/WP2-on-781091f.patch` (55,235 B, sha256 2afc9f1062a5c814dfc7d75aa73ef9fc40a99f9fcf8e65cfbfc78534934ff45c);
HEAD + patch (second private index, `apply --cached`, write-tree) = `cb8f3274…` = T's `add -A` tree. `build_lodestar.py --check`:
"is current". Anti-weakening: the only removed lines are the two `emulate_media(media=None)` (P-6 harness), no assert.
ruff check: "All checks passed!"; ruff format --check: "14 files already formatted". I edited NOTHING in T.

**Green on T:** non-browser witnesses "28 passed in 16.69s"; browser witnesses run 1 "1 failed, 33 passed" (landscape
[pair]: "Letter: prints 1 sheets, not 3"), alone "3 passed", the 15 print witnesses x3 "15 passed", run 2 "34 passed in 47.98s".

| row id | mutant | survived before (printed line) | witness test name | red on mutant (printed line) | green on T | end |
|---|---|---|---|---|---|---|
| E-13-T1 | B_M9: Timeline deck PDF pages 2..K without the done MARK. OWN rv_E13_last_page_pptx_compare: the PowerPoint Compare deck's LAST slide without marks | M9 "43 passed, 18 deselected" (deck_exports+deck_render+deck_page); fixers "272 passed". OWN "43 passed, 18 deselected" | test_onepager_deck_exports.py::test_the_done_part_and_its_mark_are_on_every_page_that_shades; test_lodestar_deck_page.py::test_every_page_of_a_progress_deck_holds_its_done_parts_and_marks | M9 "3 failed, 7 passed": [timeline-pdf], [schedule-pdf] ('schedule','pdf','page 2','marks'), [lanes-timeline-pdf]. OWN "2 failed, 8 passed": [compare-pptx] (`assert [] == [2]`), [lanes-compare-pptx] | 28 passed | WITNESSED |
| E-15-T1 | A_m15e: `lay.lanes[p.lane].color` -> `p.lane` at the 4 sites. OWN rv_E15_mark_ink_from_place: PowerPoint mark INK from the place, tone kept | m15e "43 passed, 18 deselected"; OWN "43 passed, 18 deselected" | test_onepager_deck_render.py::test_the_finished_part_takes_its_swimlanes_colour_never_its_place_on_the_slide; test_lodestar_deck_page.py::test_the_finished_part_follows_its_swimlanes_colour_on_every_page | m15e "8 failed" (all 4 + 4 ids). OWN "4 failed, 4 passed": the 4 pptx ids, e.g. ('lanes-timeline','pptx','page 2','Task 050','bar 8C6D46',('5B472E','000000')) | 28 passed | WITNESSED |
| E-01-F1 | A_m12: `String(version) >= "131"`. OWN rv_E01F1: `Number(version) >= 131` | fixer "122 passed in 126.57s" (not re-run) | test_print_guard_non_chromium_browser.py::test_the_chromium_version_is_compared_as_a_number_not_as_text | m12 "4 failed, 4 passed" [version-99/90/9/1000]. OWN "1 failed, 7 passed" [version-131.0.6778.86] | 34 passed | WITNESSED |
| E-01-F2 | A_m5: the catch LIFTS. OWN rv_E01F2: the entry read in an inner catch that lifts | fixer "122 passed in 126.46s" (not re-run) | same file::test_an_exception_while_reading_the_browser_keeps_the_guard | m5 "3 failed" (all 3 ids). OWN "1 failed, 2 passed": [an-entry-getter-throws] ('the guard is lifted') | 34 passed | WITNESSED |
| E-10-F1 | none (the product) | n/a | NONE added (red on T) | n/a | **RED ON T**: in-process `shade_shows -> False`, oracle "progress_x None where done_part 0.58 gives a span to x 115.887850"; ARCHIVE (LODESTAR.pyz, python3.10 -I, HTTP: upload, xlsx export, cell 0.56 -> 0.58, restore, window from 3/16): "hand half-up day 15 vs cut 14 -> hand shows True; ARCHIVE progress_x None, legend 'Shaded' entries 0" | **OPEN — PRODUCT (lead ruling)** |
| E-10-F2 | A_m7: Compare `a` from `prior_start`. OWN rv_E10F2: `b` from `prior_finish` | m7 "110 passed, 1 deselected". OWN: NOT a survivor ("1 failed, 109 passed": test_the_compare_slide_shades_the_current_bar_only[matched-moved]) | test_onepager_progress_layout.py::test_a_matched_row_whose_start_moved_is_shaded_from_the_current_start | m7 "1 failed". OWN "1 failed" ('1', 237.79, 272.10) | 28 passed | WITNESSED |
| E-10-F3 | A_m15: PROGRESS_LEGEND = "Shaded: % complete". OWN rv_E10F3: the Compare legend as its own literal | m15: progress_layout "110 passed, 1 deselected"; BUT test_a_fitting_deck_exports_the_old_bytes "2 failed, 1 passed" ([pptx], [pdf]: SHA-256 mismatch) — the fixer's "closed incidentally" claim re-checked TRUE for those two exports' bytes only | test_onepager_progress_layout.py::test_the_shading_legend_says_the_operators_words | m15 "1 failed". OWN "1 failed": ('compare', ['Shaded: % complete']) | 28 passed | WITNESSED (also partly CLOSED by the two byte-hash pins) |
| E-11-F4 | A_m8: `return float(value)`. OWN rv_E11F4: zero clause skips a signed zero | m8 "15 passed, 1 deselected" | test_onepager_schedule_tables.py::test_a_signed_zero_slack_reaches_excel_and_the_json_block_as_a_plain_zero | m8 "1 failed". OWN "1 failed": Decimal('-0.00') -> -0.0 | 28 passed | WITNESSED |
| E-12-F1 | A_m13w: `slide_sentences(lay, doc, doc, …)`. OWN rv_E12F1: milestones counted from the list | m13w "11 passed, 1 deselected"; OWN "11 passed, 1 deselected" | test_onepager_window_page.py::test_the_headline_counts_the_milestones_and_activities_the_window_keeps | m13w "1 failed". OWN "1 failed" ('7 swimlanes, 2 milestones and 7 activities …' not in page) | 28 passed | WITNESSED |
| E-12-F2 | B_M12w / M12k / M12m. OWN rv_E12F2: MILESTONES +1 under a window | M12k "13 passed, 3 deselected"; OWN not a survivor (test_a_fitting_list_is_the_old_studio_plus_three_keys red) | test_lodestar_deck_studio.py::test_the_hud_counts_milestones_and_activities_of_the_deck_it_draws | M12w "1 failed, 2 passed" [a-date-window-over-29-slides]; M12k "3 failed"; M12m "1 failed, 2 passed"; OWN "1 failed, 2 passed": ('87','783') == ('86','783') | 28 passed | WITNESSED |
| E-12-F3 | B_B3w: a later `@page{size:portrait}`. OWN rv_E12F3: the @page rule without `size` | fixer "2 failed, 369 passed" (a flake + an incidental IndexError; not re-run) | test_lodestar_print_sheets_browser.py::test_the_sheets_the_page_prints_are_landscape_by_its_own_rule (+ test_mutation_portrait_sheets_are_named_by_size) | B3w "3 failed" [k3][pair][one]; OWN "3 failed" (sheets 612 x 792 / A4 portrait) | 34 passed (run 2); run 1 [pair] red once, see NOTE | WITNESSED (flake NOTE) |
| E-07-T2 | B_M21: server `/quit` `stopped_page(unclassified=True…)`. OWN rv_E07T2: the shell's stopped_page always Unclassified | M21 "197 passed, 2 deselected"; OWN "197 passed, 2 deselected" | test_lodestar_server.py::test_quits_stopped_page_of_a_cui_session_says_cui | M21 "2 failed" [default][flipped-and-back]; OWN "2 failed" (banners unclassified) | 28 passed | WITNESSED |
| E-08-K1 | B_M44: the deadline never compared. OWN rv_E08K1: deadline x10 | fixer: a HANG (4 dots, killed at 60 s; not re-run) | test_lodestar_mpp_bridge.py::test_the_hard_timeout_fires_and_is_not_an_endless_loop_named_by_a_hang | M44 "1 failed in 6.22s" "Failed: the watch loop was still polling 5.5 s after a 1.5 s hard timeout: the timeout never fired"; OWN same line, "1 failed in 6.39s" | 28 passed | WITNESSED |
| JOIN-1 | A_join_ground2 (later `background:#eee`), A_join_ink2 (later `color:#333`). OWN rv_JOIN1: a later `@media print{html body>.cui-banner{color:#444!important}}` | fixer ground2 "89 passed in 190.62s" (not re-run) | test_cui_marking_every_sheet_browser.py::test_the_bars_print_black_on_white_in_every_theme | ground2 "8 failed" ("ink (0.00,0.00,0.00) … on (0.93,0.93,0.93), not black on white"); ink2 "8 failed" ((0.20,…) on white); OWN "8 failed" ((0.27,…) on white) | 34 passed | WITNESSED |
| P-1 | B_scrNoLink: `if not got["link"]` -> `if False`. OWN rv_P1: `link: !!hit` (any hit counts) | fixer "24 passed" (not re-run) | test_lodestar_print_guard_browser.py::test_mutation_an_app_that_takes_no_pointer_is_named_on_screen | scrNoLink "6 failed" (all 6); OWN "6 failed" (all 6) | 34 passed | WITNESSED |
| P-6 | B_P6: the harness back to `emulate_media(media=None)`. OWN rv_P6: the reset line deleted | fixer "18 passed, 2 deselected" (not re-run) | test_lodestar_print_sheets_browser.py::test_the_print_harness_hands_the_page_back_on_screen_media | P6 "2 failed" ("the page was left in print media", `[True, False] == [False, True]`); OWN "2 failed" (same line) | 34 passed | WITNESSED (harness fix, 2 lines) |

**Counts:** 15 WITNESSED (E-10-F3 also partly CLOSED by the byte-hash pins), 0 EQUIVALENT, 1 OPEN (E-10-F1, PRODUCT).

**Findings**
- PRODUCT (lead ruling): E-10-F1 reproduced on T and on the archive run as a program (above). Reach: a hand-edited record
  only (an Excel edit of the done-part cell); the tie is a DECIMAL tie (the record's text "0.58"); the float 0.58 is just
  under it, so the code's answer is "nearest day of the float". The docstring (onepager.py:3329-3331 "decided at its
  nearest whole day, half up"), the tests' oracle (Decimal(repr(part)) half up) and the code disagree. Needs a src change
  (Decimal(repr(part)) half up in `shade_shows`, :3341) or a docstring correction + disclosure.
- NOTE (TEETH-adjacent): the landscape witness [pair] went red once on T in a combined browser run ("Letter: prints 1
  sheets, not 3") and green in 5 later runs; the "deck not yet laid out" race is REFUTED by a CDP-throttled probe;
  cause UNVERIFIED.
- NOTE: the P-6 harness pattern `emulate_media(media=None)` remains at tests/web/test_cui_marking_every_sheet_browser.py:724
  and tests/web/test_print_guard_non_chromium_browser.py:663, :839 (backlog, not these rows).
- NOTE: own mutants rv_E10F2 and rv_E12F2 are already caught by existing tests (not survivors); the witnesses are red on them too.
- NOTE: survival for the browser rows (E-01-F1/F2, E-12-F3, JOIN-1, P-1, P-6) and E-08-K1's hang is the fixers' printed
  testimony, not re-run here.
