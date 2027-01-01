# Pile a2: what becomes of each test

"As it is" counts as RE-AIMED: the test holds code Marco's page uses, and only its session or nothing changed.

## tests/web/test_onepager_surface_uid.py

27 tests: 27 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_column_help_names_the_columns_the_reader_reads` | RE-AIMED: as it was, and the help is now also read on `/onepager` | same test |
| `test_mutation_the_five_column_help_is_named_by_its_column` | RE-AIMED: as it is | same test |
| `test_the_layout_choice_names_no_column_letter` | RE-AIMED: the old page's own `layout_select` replaced by the choice each page serves (1 slot, 2 slots) | same test |
| `test_the_rules_no_longer_say_the_sheet_has_no_id_to_follow` | RE-AIMED: the explainer is read on the page; the assert that the menu's explainer is the same object went (Marco's page has no Polaris² explainer) | same test |
| `test_each_rule_the_page_states_about_unique_ids_is_what_the_program_does` | RE-AIMED: Marco's session | same test |
| `test_without_the_column_the_same_pair_reads_as_the_rules_say_it_does` | RE-AIMED: Marco's session | same test |
| `test_a_logic_link_survives_a_rename_only_where_the_list_has_unique_ids` | RE-AIMED: Marco's session | same test |
| `test_mutation_keyed_as_lodestar_2_1_keyed_them_the_link_is_lost_on_the_rename` | RE-AIMED: Marco's session | same test |
| `test_an_option_never_cuts_the_swimlanes_name` | RE-AIMED: as it is | same test |
| `test_a_short_swimlanes_option_is_what_lodestar_2_1_showed` | RE-AIMED: as it is | same test |
| `test_the_pages_link_picker_shows_a_long_swimlane_name_whole` | RE-AIMED: as it is (the picker is in Edit, Logic links) | same test |
| `test_mutation_the_56_character_cut_takes_the_swimlane_name_with_it` | RE-AIMED: the patch is on `lodestar_studio`, which draws the picker | same test |
| `test_the_change_log_on_the_page_is_the_engines_change_log_cell_for_cell` | RE-AIMED: the DATA drawer's table, two file columns more; the panel's own Excel button and its sentence became the table's caption and the page's Excel button; the two asserts on the Spanish and German words went (English only, in the plan's table) | same test |
| `test_the_workbooks_change_log_sheet_holds_the_same_entries` | RE-AIMED: all nine columns compared, was seven | same test |
| `test_an_unchanged_pair_says_so_instead_of_showing_an_empty_table` | RE-AIMED: the drawer's table | same test |
| `test_a_pair_without_the_column_shows_the_tables_it_always_did` | RE-AIMED: the three tables by name | same test |
| `test_the_data_tables_show_each_rows_unique_id_and_what_it_was_called` | RE-AIMED: the three tables by name | same test |
| `test_the_timeline_workbook_has_a_unique_id_and_schedule_column_ids_only_from_a_list_with_them` | RE-AIMED: Marco's session | same test |
| `test_the_page_says_how_the_two_lists_were_matched` | RE-AIMED: Marco's notice | same test |
| `test_the_matching_sentences_counts_are_the_comparisons_own` | RE-AIMED: the sentence is read on the page, no longer from the helper | same test |
| `test_repeated_unique_ids_are_headed_apart_from_duplicate_names` | RE-AIMED: Marco's notices | same test |
| `test_the_split_is_by_the_sentences_end_whatever_the_names_say` | RE-AIMED: as it is | same test |
| `test_a_list_a_full_slide_cannot_hold_is_drawn_whole_over_the_pages_with_no_left_off_notice` | RE-AIMED: the slides are the state's `pages`; each slide's `left_off` is empty too | same test |
| `test_a_slide_that_holds_its_list_says_nothing_about_rows_left_off` | RE-AIMED: `left_off_notice` (the old page's alone) replaced by the layout's own `left_off`, in the engine and as served | same test |
| `test_the_compare_page_draws_every_compared_row_over_its_pages_too` | RE-AIMED: as the Timeline's | same test |
| `test_mutation_a_page_laid_out_from_the_old_slide_leaves_rows_off_and_files_them_as_assumed` | RE-AIMED: the patch is on `lodestar_studio.onepager_deck` | same test |
| `test_the_takeaway_lines_describe_the_labels_and_the_matching_as_drawn` | RE-AIMED: Marco's sentences and file cards, the same words | same test |

## tests/web/test_onepager_matching_notice.py

8 tests: 8 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_two_lists_that_share_no_unique_id_are_told_so_in_a_warning` | RE-AIMED: the served page's notice; a warning is `role=alert` | same test |
| `test_the_warning_counts_the_items_matched_by_name_beside_the_ids_that_pair_nothing` | RE-AIMED: as it is | same test |
| `test_an_id_in_both_lists_that_identifies_no_row_in_one_of_them_pairs_nothing_either` | RE-AIMED: as it is | same test |
| `test_lists_that_are_paired_by_their_ids_keep_the_plain_notice` | RE-AIMED: the plain notice is `info` and a `note`, was `ok` and a `status` | same test |
| `test_the_notice_and_both_file_cards_state_the_same_fact_about_each_lists_column` | RE-AIMED: the served page's notice and its two file cards | same test |
| `test_the_timeline_file_card_says_the_same_three_things` | RE-AIMED: as it is | same test |
| `test_mutation_a_notice_that_is_always_information_hides_the_lists_that_pair_nothing` | RE-AIMED: one patch, where the page reads it | same test |
| `test_mutation_a_card_keyed_on_the_header_alone_claims_ids_no_row_carries` | RE-AIMED: as it is | same test |

## tests/web/test_onepager_change_log_complete.py

12 tests: 12 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_fixture_is_what_its_comment_says` | RE-AIMED: Marco's session, tables and state | same test |
| `test_under_a_date_window_the_page_lists_every_change` | RE-AIMED: the tables by name | same test |
| `test_the_date_window_notice_says_the_change_log_keeps_what_the_window_leaves_off` | RE-AIMED: as it is | same test |
| `test_a_window_that_holds_no_item_still_shows_the_whole_change_log` | RE-AIMED: no slide is `layout` null; the count is in the table's caption | same test |
| `test_the_timeline_window_notice_names_no_change_log` | RE-AIMED: as it is | same test |
| `test_the_sentences_that_call_the_log_complete_are_true_under_a_window` | RE-AIMED: the panel's "complete record" sentence is the caption's "every compared item that is not plainly unchanged" | same test |
| `test_under_a_date_window_the_excel_change_log_is_the_whole_record` | RE-AIMED: as it is | same test |
| `test_the_slides_plus_n_more_agrees_with_the_log_under_a_window` | RE-AIMED: the state's `layout` | same test |
| `test_a_window_that_leaves_no_changed_item_off_says_nothing_more` | RE-AIMED: the state's `layout` | same test |
| `test_mutation_a_log_read_from_the_windows_part_is_three_entries_short` | RE-AIMED: the patch is on `lodestar_studio`, where the drawer reads the log | same test |
| `test_mutation_a_slide_laid_out_without_the_whole_comparison_points_at_nothing` | RE-AIMED: the state's `layout`; the patch is the same | same test |
| `test_over_capacity_every_surface_states_the_same_counts_and_the_same_worst_slip` | RE-AIMED: the state's `pages` | same test |

## tests/web/test_onepager_file_name_cut.py

7 tests: 7 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_cap_stays_and_the_name_is_cut_at_it` | RE-AIMED: Marco's session | same test |
| `test_every_upload_whose_file_name_is_cut_says_so` | RE-AIMED: Marco's session | same test |
| `test_mutation_a_silent_cut_is_named_on_every_upload_path` | RE-AIMED: Marco's session | same test |
| `test_a_name_the_page_carries_whole_adds_nothing` | RE-AIMED: Marco's session | same test |
| `test_the_notice_counts_the_name_the_page_would_carry` | RE-AIMED: as it is | same test |
| `test_polaris_says_it_on_the_page_banner` | RE-AIMED: Marco's session | same test |
| `test_lodestar_says_it_in_the_upload_toast` | RE-AIMED: as it is | same test |

## tests/web/test_onepager_deck_page.py

10 tests: 9 RE-AIMED (one of them fails on purpose: STOP), 1 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_a_list_that_fits_one_slide_draws_the_page_it_drew` | RE-AIMED: the state's and the boot block's `layout` against the old seam; "see below" and the link listing's label went with the old markup | same test |
| `test_the_lists_at_the_floor_draw_the_decks_one_page` | RE-AIMED: the state's `layout` | same test |
| `test_a_k_slide_list_carries_every_page` | RE-AIMED: the state's `pages`, `continued` and `more` | same test |
| `test_nothing_is_left_off_the_page` | RE-AIMED: the state's `pages` | same test |
| `test_the_headline_counts_the_deck` | RE-AIMED: as it was | same test |
| `test_the_link_listing_reads_the_deck` | RE-AIMED: the list in Edit, Logic links, and the state's `drawn`; the label "on these slides" went with the old markup | same test |
| `test_the_link_listing_reads_every_page_of_the_deck` | RE-AIMED: as the one above | same test |
| `test_the_links_help_says_which_links_are_drawn` | RE-AIMED and RENAMED: the help paragraph is gone, its claim (R-31) is not; the PowerPoint's arrows are now counted beside it. RED: the guided tour says every link is carried into PowerPoint | `test_no_sentence_of_the_page_says_every_link_is_drawn` |
| `test_a_k_slide_page_says_it_draws_slide_one` | HELD: Marco shows every slide and says which one; the old note's sentence that the page shows slide 1 alone is no longer true | `tests/lodestar/test_lodestar_deck_browser.py::test_the_pager_walks_the_deck` ("Slide 1 of 3") and `::test_one_slide_has_no_pager_and_the_old_dom` |
| `test_law_1_the_pages_blob_is_text` | RE-AIMED and RENAMED: every element and attribute name counted, was the `b` elements; the sentinel searched in the state too | `test_law_1_the_pages_are_text` |

## tests/web/test_onepager_source.py

16 tests: 16 RE-AIMED, 0 HELD, 0 GONE, and 1 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_page_carries_the_source_the_export_route_hands_the_renderer` | RE-AIMED: the page's word is `source` in the boot block and in the state (equal); compared with the PowerPoint AND the PDF route of Polaris² | same test |
| `test_with_no_prepared_date_the_page_and_the_export_say_the_date_they_were_given` | RE-AIMED and RENAMED: all four export actions, was two; the page's half went (the page is always given both days, and has no such default) | `test_with_no_prepared_date_the_exports_say_the_date_they_were_given` |
| `test_a_page_with_no_slide_carries_no_source_word` | RE-AIMED: `source` is null in both; the PDF refuses too | same test |
| `test_one_item_and_one_row_are_said_on_the_page_in_the_exports_frozen_words` | RE-AIMED: both routes | same test |
| `test_each_export_route_of_lodestar_hands_its_renderer_the_shared_source` | RE-AIMED: as it is | same test |
| `test_each_export_route_of_lodestar_says_one_item_and_one_row_in_the_frozen_words` | RE-AIMED: as it is | same test |
| `test_on_a_deck_each_export_route_of_lodestar_hands_the_windows_count_and_the_computers_date` | RE-AIMED: as it is | same test |
| `test_law_1_a_file_named_with_the_five_marks_reaches_the_attribute_as_text` | RE-AIMED and RENAMED: the boot block, escaped and whole; the sentinel searched in the whole page and state, was the word alone | `test_law_1_a_file_named_with_the_five_marks_reaches_the_page_as_text` |
| `test_the_name_each_site_calls_is_the_shared_function_itself` | RE-AIMED: the pages' site is `lodestar_studio.source_line` | same test |
| `test_each_export_site_hands_its_renderer_the_shared_functions_own_return` | RE-AIMED: as it is | same test |
| `test_on_a_deck_each_export_site_hands_its_renderer_the_shared_functions_own_return` | RE-AIMED: Marco's session | same test |
| `test_each_page_writes_the_shared_functions_own_return_on_its_host` | RE-AIMED and RENAMED: the boot block and the state | `test_each_page_says_the_shared_functions_own_return` |
| `test_each_export_site_says_one_item_in_the_exports_frozen_words` | RE-AIMED: as it is | same test |
| `test_each_page_says_one_item_in_the_exports_frozen_words` | RE-AIMED: both routes, was one route and one action | same test |
| `test_each_site_takes_its_line_from_one_direct_call_of_the_shared_function` | RE-AIMED: the exports as they were; of the pages the whole body of `source_line` is typed, and eleven departures are written into each branch | same test |
| `test_each_site_says_a_thousand_items_and_whole_file_names_in_the_exports_frozen_words` | RE-AIMED: the boot block and the state | same test |
| (none) | NEW: `studio_state` hands the line on untouched; took the place of the old hold on the host's tag | `test_the_state_hands_the_pages_line_on_as_it_is` |

## tests/web/test_onepager_bar_ink.py

9 tests: 8 RE-AIMED, 0 HELD, 1 GONE, and 1 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_sheets_carry_an_ink_for_every_hue_of_every_view` | RE-AIMED: the ten swimlane hues of Marco's sheet in his five views, was the four themes of Polaris²; 80 pairs, was 70 | same test |
| `test_every_text_inside_a_bar_takes_the_highest_contrast_ink` | RE-AIMED: the same hues | same test |
| `test_the_inks_are_what_this_module_says_they_are` | RE-AIMED: the same hues, each view's ink and lowest ratio typed | same test |
| `test_mutation_an_ink_that_is_not_the_highest_one_is_named` | RE-AIMED: the same mutants on Marco's swimlane hues, and one more | same test |
| `test_mutation_without_the_darkest_ink_the_short_pairs_are_named` | RE-AIMED: Bright and print; the teal is 4.45, was 4.15 (another teal) | same test |
| `test_mutation_a_dark_views_darkest_ink_set_to_black_is_named` | RE-AIMED: Marco's Console | same test |
| `test_no_sheet_and_no_painter_names_a_finished_tone_of_one_hue` | RE-AIMED: as it is | same test |
| `test_mutation_a_tone_that_comes_back_is_named` | RE-AIMED: as it is | same test |
| `test_polaris_paints_no_finished_part_at_all` | GONE, its claim REVERSED: it held that the two pages take Excel lists alone; they read schedules now and paint the finished part | the one look: `tests/lodestar/test_lodestar_lane_tokens.py::test_the_finished_part_is_one_colour_in_every_swimlane_of_every_view` |
| (none) | NEW: Polaris²'s two pages load the sheet these inks are read from, and no theme sheet | `test_the_two_pages_load_the_sheet_these_inks_are_read_from` |
