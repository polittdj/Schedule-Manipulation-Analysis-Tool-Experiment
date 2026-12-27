# WP2-B notes
## E-07-T2 DONE
- mutant M21: server.py _post /quit `stopped_page(unclassified=st.unclassified,...)` -> `unclassified=True` (copy mut/WP2-B/E07T2).
- survived: tests/lodestar/test_lodestar_server.py with new test deselected: "197 passed, 2 deselected in 33.31s"
- witness: test_quits_stopped_page_of_a_cui_session_says_cui[default|unclassified-then-cui] (test_lodestar_server.py)
- red on M21: "FAILED ...says_cui[default] / [unclassified-then-cui] ; 2 failed, 197 deselected"; green on T: "3 passed" (-k with the existing quits_stopped test)
## E-08-K1 DONE
- mutant M44: mpp_bridge.py _converter `if monotonic() >= deadline: raise` -> `if False and monotonic() >= deadline: raise` (copy mut/WP2-B/E08K1)
- survived (as a HANG): `timeout 60 pytest ... -k "hangs_is_stopped or gone_afterwards_on_every_path"` -> "....", then nothing until the 60 s kill (rc by timeout; 4 dots = success/refused/crashed/wrote-nothing, [hung] never returns). Cause: wait=0 -> communicate(timeout=0) raises TimeoutExpired forever.
- witness: test_the_hard_timeout_fires_and_is_not_an_endless_loop_named_by_a_hang (wraps mpp_bridge.monotonic; poll >4 s past the 1.5 s cap raises -> _converter's clean-up kills the JVM -> pytest.fail)
- red on M44: "Failed: the watch loop was still polling 5.5 s after a 1.5 s hard timeout: the timeout never fired / 1 failed, 263 deselected in 6.10s"; green on T: "2 passed, 262 deselected in 3.49s"
## P-1 DONE
- mutant "scrNoLink": test_lodestar_print_guard_browser.py screen_faults `if not got["link"]:` -> `if False:` (copy mut/WP2-B/P1)
- survived: `-k "on_screen_the_guard or not_print_only"` -> "24 passed, 164 deselected in 10.51s"
- witness: test_mutation_an_app_that_takes_no_pointer_is_named_on_screen[deck|launch x chromium|non-chromium|scripting-off] (patch .ls-root{pointer-events:none} into lodestar_studio.css; expects exactly the link sentence)
- red on scrNoLink: "6 failed, 182 deselected in 4.29s" (all 6 by name); green on T: "6 passed, 182 deselected in 4.34s"
## P-6 DONE (a TEST-HARNESS defect, not product: printed() left print media on)
- mutant = the harness as it is on pristine T: `page.emulate_media(media=None)` at end of ps.printed() (copy mut/WP2-B/P6 has it reverted back in).
- survived: existing tests of the file on the defective harness: "18 passed, 2 deselected in 39.42s" (nothing reads the media afterwards)
- witness: test_the_print_harness_hands_the_page_back_on_screen_media[/launch|/onepager] (matchMedia('print').matches after printed())
- RED ON T BEFORE THE HARNESS FIX (printed): "assert [True, False] == [False, True] ... the page was left in print media"; fix = media="null" in ps.printed() (test_lodestar_print_sheets_browser.py:206) and in test_lodestar_deck_browser.py:460 (inside a test; no observable effect there, 476 already used "null")
- red on the mutant (harness reverted): "2 failed, 18 deselected in 2.21s"; green on fixed T: "2 passed, 18 deselected in 2.09s"
- NOTE: tests/web/test_cui_marking_every_sheet_browser.py:724 has the same emulate_media(media=None) (not mine; WP2-A / JOIN-1 file)
## E-12-F3 (witness written; survival run in background -> runs/WP2-B/e12f3_surv.out)
- mutant B3w: lodestar_studio.css gets a later `@page{size:portrait}` after `@page{size:landscape;margin:.4in}` (copy mut/WP2-B/E12F3)
- witness: test_the_sheets_the_page_prints_are_landscape_by_its_own_rule[k3|pair|one] (page.pdf(prefer_css_page_size=True, no landscape arg); sheet sizes typed: Letter 792x612, A4 841.89x595.28) + mutation twins test_mutation_portrait_sheets_are_named_by_size[k3|one x later-rule|own-word]
- red on B3w: "3 failed, 24 deselected in 4.32s" (k3, pair, one); green on T: "7 passed, 20 deselected in 7.01s" (3 + 4 twins)
## E-12-F3 survival (finished): mutant B3w (later @page{size:portrait}) vs existing tests of print_sheets/deck_browser/progress_page/studio_browser/schedule_page_browser/schedule_card_browser: "2 failed, 369 passed, 7 deselected in 519.16s". The 2 reds: test_lodestar_schedule_page_browser::test_a_schedule_session_with_scripting_on_is_one_page_load (passes alone on the mutant: flake) and test_lodestar_print_sheets_browser::test_mutation_the_old_7_3_in_sheet_prints_unmarked_sheets_by_name (alone on the mutant: "IndexError: list index out of range" - an INCIDENTAL red in a test about another mutant, not by name, not a landscape assertion; passes on T). So no existing test names portrait sheets: the row stays open until the new witness (red by name above).
## E-13-T1 DONE (also WP2-A has its own twin in tests/reports/test_onepager_deck_exports.py: test_the_done_part_and_its_mark_are_on_every_page_that_shades - so survival measured on HEAD versions of the tests/reports files)
- mutant M9: pdf.py deck PDF pages 2..K built with the done MARK switched off (copy mut/WP2-B/E13T1; _NO_MARK global set around pages[1:] in render_onepager_deck_pdf)
- survived (HEAD tests): tests/reports/test_onepager_{deck_exports,painters_render,deck_render,progress_exports}.py + tests/lodestar/test_lodestar_deck_page.py -> "272 passed, 10 deselected in 99.99s"
- witness: tests/lodestar/test_lodestar_deck_page.py::test_every_page_of_a_progress_deck_holds_its_done_parts_and_marks[schedule|lanes-timeline|lanes-compare x pptx|pdf] (real HTTP door; expected names from the studio state's own progress_x/x1; typed totals pr.PAIR_SPANS/PAIR_MARKS and 24x5=120)
- red on M9: "3 failed, 7 passed, 3 deselected in 5.39s": [schedule-pdf] AssertionError ('schedule','pdf','page 2','marks'); [lanes-timeline-pdf] ('lanes-timeline','pdf','page 2','marks'); (+ the colour test [lanes-timeline-pdf]); [lanes-compare-pdf] stays green (M9 is Timeline-only); green on T: "10 passed, 3 deselected in 7.05s"
## E-15-T1 DONE
- mutant: the four call sites `_finished_part(.., lay.lanes[p.lane].color)` -> `p.lane` (pdf.py:1222,1392; pptx.py:1725,2089) (copy mut/WP2-B/E15T1)
- survived (HEAD tests, same 5 files): "272 passed, 10 deselected in 104.74s"
- witness: test_lodestar_deck_page.py::test_the_finished_part_follows_its_swimlanes_colour_on_every_page[lanes-timeline|lanes-compare x pptx|pdf] (24 lanes x 5 tasks, K=3; precondition: all 80 shaded bars of pages 2-3 have colour != place; oracles: one bar colour -> one (tone, ink) over the deck, and LANE_TONE[i]/INK[i] of the bar's palette index)
- red on the 4-site mutant: "4 failed, 6 passed, 3 deselected in 5.43s" - ('lanes-timeline','pptx','page 2','Task 041','bar 4A6FA5',('1E3C64','FFFFFF')) etc., one red per site/format; green on T: 10 passed
## E-12-F2 DONE (HUD ACTIVITIES / MILESTONES under a window and at K>=2; test_lodestar_deck_studio.py)
- mutants in copy mut/WP2-B/E12F2 (web/lodestar_studio.py timeline_model hud): M12w ACTIVITIES from the unwindowed list (len(doc.items)-milestones of doc.items); M12k ACTIVITIES minus 7 at K>=2; M12m MILESTONES from doc.items.
- survived (HEAD deck_studio + studio_api + restore_api + deck_page): M12w "73 passed, 10 deselected in 84.26s"; M12k "73 passed ... 85.72s"; M12m "73 passed ... 89.49s"
- witness: test_the_hud_counts_milestones_and_activities_of_the_deck_it_draws[two-slides|three-slides|a-date-window-over-29-slides] (typed 29/40 over 2 slides, 0/130 over 3, 86/783 over 29 under the window; also == the headline's numbers read from the same state)
- red: M12w "assert ('86', '1944') == ('86', '783')" (1 failed, 2 passed); M12k "3 failed" (('29','33')==('29','40'), ('0','123')==('0','130'), ('86','776')==('86','783')); M12m "assert ('181', '783') == ('86', '783')" (1 failed, 2 passed). Green on T: in the 10-test... see final run.
