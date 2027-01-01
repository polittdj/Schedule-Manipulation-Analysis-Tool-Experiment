# Pile a1: what becomes of each test


## `tests/web/test_onepager_page.py`

10 tests: 10 RE-AIMED (2 of them with the body unchanged), 0 HELD, 0 GONE; 1 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_empty_page_explains_the_three_columns_and_offers_the_template` | RE-AIMED: the drop box takes `.mpp` and `.xml` too; the columns' help is asked for by name | `tests/web/test_onepager_page.py::test_the_empty_page_explains_the_three_columns_and_offers_the_template` |
| `test_upload_draws_the_slide_and_names_every_decision` | RE-AIMED: the banner's role and whole sentence; the DATA table; the source line | `tests/web/test_onepager_page.py::test_upload_draws_the_slide_and_names_every_decision` |
| `test_operator_text_never_becomes_markup` | RE-AIMED: the escaped JSON is the `lsState` block | `tests/web/test_onepager_page.py::test_operator_text_never_becomes_markup` |
| `test_the_powerpoint_export_is_the_same_slide` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_page.py::test_the_powerpoint_export_is_the_same_slide` |
| `test_the_excel_export_is_the_parsed_list` | RE-AIMED: the PDF answered 404, now a PDF, and 422 with nothing loaded | `tests/web/test_onepager_page.py::test_the_excel_export_is_the_parsed_list` |
| `test_title_and_clear` | RE-AIMED: the title is read in Marco's title box | `tests/web/test_onepager_page.py::test_title_and_clear` |
| `test_a_bad_file_and_a_list_with_no_usable_rows_are_refused_by_name` | RE-AIMED: bytes of no known kind have a new sentence; a torn workbook is added and keeps "Could not read that file" | `tests/web/test_onepager_page.py::test_a_bad_file_and_a_list_with_no_usable_rows_are_refused_by_name` |
| `test_the_nav_carries_the_page_on_the_library_rail` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_page.py::test_the_nav_carries_the_page_on_the_library_rail` |
| `test_the_page_kicker_resolves_and_the_upload_cap_is_enforced` | RE-AIMED: the cap is `lodestar_desk.MAX_UPLOAD_BYTES`; the panel's eyebrow is asked for (the old test only named it) | `tests/web/test_onepager_page.py::test_the_page_kicker_resolves_and_the_upload_cap_is_enforced` |
| `test_every_row_the_page_cites_is_the_row_excel_shows` | RE-AIMED: the DATA table has the file's name after the row | `tests/web/test_onepager_page.py::test_every_row_the_page_cites_is_the_row_excel_shows` |
| `test_the_list_of_skipped_rows_is_an_alert` | NEW, split off the row above, **RED (STOP 1)**: the lasting list of skipped rows was `role=alert`, Marco's is `role=note` | `tests/web/test_onepager_page.py::test_the_list_of_skipped_rows_is_an_alert` |

## `tests/web/test_onepager_compare_page.py`

18 tests: 18 RE-AIMED (2 of them with the body unchanged), 0 HELD, 0 GONE; 1 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_empty_page_offers_two_slots_the_rules_and_no_slide` | RE-AIMED: two slot forms, each with its own `slot` value and file box. GONE of it: the grid's classes, `panelkit.js` | `tests/web/test_onepager_compare_page.py::test_the_empty_page_offers_two_slots_the_rules_and_no_slide` |
| `test_one_list_is_not_a_comparison` | RE-AIMED: both lists' skipped rows are one notice, each line led by PRIOR or CURRENT; the PDF is refused too | `tests/web/test_onepager_compare_page.py::test_one_list_is_not_a_comparison` |
| `test_both_lists_draw_the_compare_slide_and_state_every_move` | RE-AIMED: three export buttons are one; the change log's five rows are asked for by name | `tests/web/test_onepager_compare_page.py::test_both_lists_draw_the_compare_slide_and_state_every_move` |
| `test_every_figure_the_takeaway_quotes_is_a_cell_the_page_renders` | RE-AIMED, stronger: each figure against its own column of the Total row, not any cell | `tests/web/test_onepager_compare_page.py::test_every_figure_the_takeaway_quotes_is_a_cell_the_page_renders` |
| `test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block` | RE-AIMED: the order of Marco's column, and the slots in the File menu. GONE of it: the count of POLARIS²'s own panels | `tests/web/test_onepager_compare_page.py::test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block` |
| `test_the_powerpoint_export_is_the_same_slide_with_native_delta_shapes` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_compare_page.py::test_the_powerpoint_export_is_the_same_slide_with_native_delta_shapes` |
| `test_the_excel_export_carries_prior_current_and_delta_columns` | RE-AIMED: the PDF is served; the change log's sheet is asked for, since its own button is gone | `tests/web/test_onepager_compare_page.py::test_the_excel_export_carries_prior_current_and_delta_columns` |
| `test_swap_title_and_clear` | RE-AIMED | `tests/web/test_onepager_compare_page.py::test_swap_title_and_clear` |
| `test_a_bad_file_an_unknown_slot_and_the_cap_are_refused_by_name` | RE-AIMED: as the Timeline's; an unknown slot fills neither | `tests/web/test_onepager_compare_page.py::test_a_bad_file_an_unknown_slot_and_the_cap_are_refused_by_name` |
| `test_operator_text_never_becomes_markup` | RE-AIMED: the escaped JSON is the `lsState` block | `tests/web/test_onepager_compare_page.py::test_operator_text_never_becomes_markup` |
| `test_the_nav_carries_the_page_on_the_library_rail` | RE-AIMED: the menu's name is still translated. GONE of it: two terms of the old page's body (Marco's page is English only, the plan's table) | `tests/web/test_onepager_compare_page.py::test_the_nav_carries_the_page_on_the_library_rail` |
| `test_a_repeated_name_that_did_not_move_is_drawn_once_with_no_duplicate_tag` | RE-AIMED: no `dup` notice | `tests/web/test_onepager_compare_page.py::test_a_repeated_name_that_did_not_move_is_drawn_once_with_no_duplicate_tag` |
| `test_column_d_is_counted_checked_flagged_and_its_unread_words_named` | RE-AIMED: columns read by their headings | `tests/web/test_onepager_compare_page.py::test_column_d_is_counted_checked_flagged_and_its_unread_words_named` |
| `test_every_row_the_page_cites_is_the_row_excel_shows` | RE-AIMED: columns read by their headings | `tests/web/test_onepager_compare_page.py::test_every_row_the_page_cites_is_the_row_excel_shows` |
| `test_a_three_column_list_says_it_has_no_column_d` | RE-AIMED | `tests/web/test_onepager_compare_page.py::test_a_three_column_list_says_it_has_no_column_d` |
| `test_the_single_list_page_draws_column_d_too` | RE-AIMED | `tests/web/test_onepager_compare_page.py::test_the_single_list_page_draws_column_d_too` |
| `test_the_words_on_the_page_describe_the_new_rules` | RE-AIMED: the explainer is `onepager_compare.COMPARE_EXPLAINER`, the one Marco shows | `tests/web/test_onepager_compare_page.py::test_the_words_on_the_page_describe_the_new_rules` |
| `test_the_powerpoint_check_is_a_disc_and_two_round_capped_strokes` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_compare_page.py::test_the_powerpoint_check_is_a_disc_and_two_round_capped_strokes` |
| `test_the_list_of_skipped_rows_is_an_alert` | NEW, split off the two rows above, **RED (STOP 1)** | `tests/web/test_onepager_compare_page.py::test_the_list_of_skipped_rows_is_an_alert` |

## `tests/web/test_onepager_links_page.py`

22 tests: 22 RE-AIMED (7 of them with the body unchanged), 0 HELD, 0 GONE; 1 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_an_added_link_is_announced_inside_the_links_block_drawn_and_listed` | RE-AIMED as `..._inside_the_links_pane_drawn_and_listed`: lands on `#lsLinkForm`; "drawn" beside the link | `tests/web/test_onepager_links_page.py::test_an_added_link_is_announced_inside_the_links_pane_drawn_and_listed` |
| `test_mutation_a_link_message_in_the_banner_is_caught_by_the_placement_check` | RE-AIMED: the same mutation, still caught | `tests/web/test_onepager_links_page.py::test_mutation_a_link_message_in_the_banner_is_caught_by_the_placement_check` |
| `test_every_remove_button_names_its_own_link` | RE-AIMED: "Remove the logic link ..." | `tests/web/test_onepager_links_page.py::test_every_remove_button_names_its_own_link` |
| `test_remove_and_clear_do_what_they_say_and_say_it` | RE-AIMED: an error of the pane (its role: STOP 2) | `tests/web/test_onepager_links_page.py::test_remove_and_clear_do_what_they_say_and_say_it` |
| `test_a_refused_link_is_an_alert_inside_the_links_block` | RE-AIMED as `test_a_refused_link_is_an_error_inside_the_links_pane`: the pane's error, and the `warn` toast the studio's script shows as an alert | `tests/web/test_onepager_links_page.py::test_a_refused_link_is_an_error_inside_the_links_pane` |
| `test_mutation_without_loop_detection_the_loop_check_goes_red` | RE-AIMED: the same mutation, still caught | `tests/web/test_onepager_links_page.py::test_mutation_without_loop_detection_the_loop_check_goes_red` |
| `test_the_link_controls_opt_out_of_persist_and_the_item_selects_of_translation` | RE-AIMED as `test_nothing_restores_or_translates_the_link_controls`: neither script is on Marco's page; both selects stand on no item after an add; adding nothing is refused. GONE of it: `data-sf-nopersist`, `required` | `tests/web/test_onepager_links_page.py::test_nothing_restores_or_translates_the_link_controls` |
| `test_a_long_option_is_cut_with_an_ellipsis_keeps_its_row_and_titles_the_full_text` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_a_long_option_is_cut_with_an_ellipsis_keeps_its_row_and_titles_the_full_text` |
| `test_mutation_an_uncut_option_is_caught` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_mutation_an_uncut_option_is_caught` |
| `test_option_label_cuts_past_56_characters_exactly` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_option_label_cuts_past_56_characters_exactly` |
| `test_links_survive_the_same_list_and_a_missing_item_is_named_not_dropped` | RE-AIMED: "not drawn" beside the link, and the notice (an alert) under the slide | `tests/web/test_onepager_links_page.py::test_links_survive_the_same_list_and_a_missing_item_is_named_not_dropped` |
| `test_a_date_window_that_hides_an_item_names_its_link` | RE-AIMED: the notice (an alert) under the slide | `tests/web/test_onepager_links_page.py::test_a_date_window_that_hides_an_item_names_its_link` |
| `test_clearing_the_list_clears_its_links_and_says_how_many` | RE-AIMED: Marco's session | `tests/web/test_onepager_links_page.py::test_clearing_the_list_clears_its_links_and_says_how_many` |
| `test_the_exports_carry_every_link` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_the_exports_carry_every_link` |
| `test_a_non_latin_slide_title_exports_with_an_rfc5987_filename` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_a_non_latin_slide_title_exports_with_an_rfc5987_filename` |
| `test_mutation_a_latin1_only_disposition_is_caught_as_a_500` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_mutation_a_latin1_only_disposition_is_caught_as_a_500` |
| `test_every_upload_form_offers_the_layout_choice` | RE-AIMED: Marco's ids | `tests/web/test_onepager_links_page.py::test_every_upload_form_offers_the_layout_choice` |
| `test_a_forced_layout_is_honoured_through_the_route` | RE-AIMED; on Compare the unforced page must not say "older layout" | `tests/web/test_onepager_links_page.py::test_a_forced_layout_is_honoured_through_the_route` |
| `test_forcing_the_current_layout_on_an_older_sheet_refuses_its_status_rows` | RE-AIMED | `tests/web/test_onepager_links_page.py::test_forcing_the_current_layout_on_an_older_sheet_refuses_its_status_rows` |
| `test_a_removed_row_is_never_offered_and_cannot_be_linked` | RE-AIMED | `tests/web/test_onepager_links_page.py::test_a_removed_row_is_never_offered_and_cannot_be_linked` |
| `test_mutation_a_removed_row_offered_is_caught` | RE-AIMED: the mutation is put where Marco's page reads it, `lodestar_studio.linkable_rows` | `tests/web/test_onepager_links_page.py::test_mutation_a_removed_row_offered_is_caught` |
| `test_a_compare_link_joins_the_current_positions_never_the_ghost` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_links_page.py::test_a_compare_link_joins_the_current_positions_never_the_ghost` |
| `test_a_refusal_in_the_links_pane_is_an_alert` | NEW, split off the row above, **RED (STOP 2)**: the pane's sentence is `role=status` for a refusal too | `tests/web/test_onepager_links_page.py::test_a_refusal_in_the_links_pane_is_an_alert` |

## `tests/web/test_onepager_window_page.py`

12 tests: 12 RE-AIMED (1 of them with the body unchanged), 0 HELD, 0 GONE; 0 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_page_offers_the_two_dates_and_no_window_means_the_whole_list` | RE-AIMED: Marco's date window form | `tests/web/test_onepager_window_page.py::test_the_page_offers_the_two_dates_and_no_window_means_the_whole_list` |
| `test_a_window_scopes_the_slide_and_names_every_item_it_leaves_off` | RE-AIMED | `tests/web/test_onepager_window_page.py::test_a_window_scopes_the_slide_and_names_every_item_it_leaves_off` |
| `test_the_headline_counts_the_milestones_and_activities_the_window_keeps` | RE-AIMED | `tests/web/test_onepager_window_page.py::test_the_headline_counts_the_milestones_and_activities_the_window_keeps` |
| `test_the_exports_follow_the_window` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_window_page.py::test_the_exports_follow_the_window` |
| `test_an_empty_window_keeps_its_controls_and_refuses_the_slide` | RE-AIMED: the PDF is refused too | `tests/web/test_onepager_window_page.py::test_an_empty_window_keeps_its_controls_and_refuses_the_slide` |
| `test_a_bad_window_is_refused_by_name_and_the_current_one_kept` | RE-AIMED | `tests/web/test_onepager_window_page.py::test_a_bad_window_is_refused_by_name_and_the_current_one_kept` |
| `test_a_typed_month_window_spans_whole_months` | RE-AIMED: Marco's session | `tests/web/test_onepager_window_page.py::test_a_typed_month_window_spans_whole_months` |
| `test_clearing_the_list_clears_its_window` | RE-AIMED: Marco's session | `tests/web/test_onepager_window_page.py::test_clearing_the_list_clears_its_window` |
| `test_the_compare_window_keeps_a_slip_out_of_the_window_on_the_slide` | RE-AIMED: four cells of the Total row, where one was read | `tests/web/test_onepager_window_page.py::test_the_compare_window_keeps_a_slip_out_of_the_window_on_the_slide` |
| `test_an_empty_compare_window_keeps_its_controls` | RE-AIMED | `tests/web/test_onepager_window_page.py::test_an_empty_compare_window_keeps_its_controls` |
| `test_every_file_the_page_exports_holds_the_items_outside_the_window` | RE-AIMED (LAW 1): the PDF, 404 before, is opened and asked the same | `tests/web/test_onepager_window_page.py::test_every_file_the_page_exports_holds_the_items_outside_the_window` |
| `test_the_window_note_says_that_an_exported_file_still_holds_them` | RE-AIMED (LAW 1) | `tests/web/test_onepager_window_page.py::test_the_window_note_says_that_an_exported_file_still_holds_them` |

## `tests/web/test_onepager_data_date.py`

13 tests: 13 RE-AIMED (4 of them with the body unchanged), 0 HELD, 0 GONE; 0 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_both_pages_offer_the_data_date_control_on_the_computers_date` | RE-AIMED: the DATA DATE row; its box holds the computer's date | `tests/web/test_onepager_data_date.py::test_both_pages_offer_the_data_date_control_on_the_computers_date` |
| `test_setting_the_data_date_moves_the_red_line_caption_legend_and_chip_on_both_pages` | RE-AIMED: the box on both pages is asked too | `tests/web/test_onepager_data_date.py::test_setting_the_data_date_moves_the_red_line_caption_legend_and_chip_on_both_pages` |
| `test_a_typed_date_is_read_and_an_unreadable_one_is_refused_by_name` | RE-AIMED | `tests/web/test_onepager_data_date.py::test_a_typed_date_is_read_and_an_unreadable_one_is_refused_by_name` |
| `test_clearing_the_data_date_returns_to_the_computers_date` | RE-AIMED | `tests/web/test_onepager_data_date.py::test_clearing_the_data_date_returns_to_the_computers_date` |
| `test_prepared_stays_the_computers_date_and_the_subtitle_names_the_data_date` | RE-AIMED | `tests/web/test_onepager_data_date.py::test_prepared_stays_the_computers_date_and_the_subtitle_names_the_data_date` |
| `test_the_powerpoint_carries_the_data_date_and_says_when_it_was_generated` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_data_date.py::test_the_powerpoint_carries_the_data_date_and_says_when_it_was_generated` |
| `test_mutation_a_route_that_writes_prepared_from_the_data_date_is_caught` | RE-AIMED: the mutation is put where the page reads it, `Desk.dates` | `tests/web/test_onepager_data_date.py::test_mutation_a_route_that_writes_prepared_from_the_data_date_is_caught` |
| `test_a_typed_data_date_with_a_year_before_1000_is_refused_by_name` | RE-AIMED: Marco's session | `tests/web/test_onepager_data_date.py::test_a_typed_data_date_with_a_year_before_1000_is_refused_by_name` |
| `test_a_typed_data_date_from_the_year_1000_on_is_taken_as_before` | RE-AIMED: Marco's session | `tests/web/test_onepager_data_date.py::test_a_typed_data_date_from_the_year_1000_on_is_taken_as_before` |
| `test_the_no_script_form_refuses_a_year_before_1000_on_the_page` | RE-AIMED | `tests/web/test_onepager_data_date.py::test_the_no_script_form_refuses_a_year_before_1000_on_the_page` |
| `test_a_data_date_before_1000_is_taken_while_a_loaded_list_holds_such_a_year` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_data_date.py::test_a_data_date_before_1000_is_taken_while_a_loaded_list_holds_such_a_year` |
| `test_the_same_data_date_is_refused_when_the_loaded_list_is_of_2025` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_data_date.py::test_the_same_data_date_is_refused_when_the_loaded_list_is_of_2025` |
| `test_a_status_date_before_1000_counts_as_an_early_year` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_data_date.py::test_a_status_date_before_1000_counts_as_an_early_year` |

## `tests/web/test_onepager_resume_review.py`

12 tests: 12 RE-AIMED (6 of them with the body unchanged), 0 HELD, 0 GONE; 0 new.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_a_title_0b45eb28_could_export_keeps_its_exact_file_name` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_a_title_0b45eb28_could_export_keeps_its_exact_file_name` |
| `test_the_default_title_exports_under_0b45eb28s_exact_file_name` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_the_default_title_exports_under_0b45eb28s_exact_file_name` |
| `test_a_title_with_a_non_ascii_letter_exports_under_a_safe_ascii_name` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_a_title_with_a_non_ascii_letter_exports_under_a_safe_ascii_name` |
| `test_lodestars_shared_attachment_keeps_the_same_names` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_lodestars_shared_attachment_keeps_the_same_names` |
| `test_polaris_word_template_keeps_0b45eb28s_heading` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_polaris_word_template_keeps_0b45eb28s_heading` |
| `test_a_cover_sheet_right_of_column_e_is_passed_over` | RE-AIMED | `tests/web/test_onepager_resume_review.py::test_a_cover_sheet_right_of_column_e_is_passed_over` |
| `test_a_list_with_no_rows_says_so_and_points_at_no_list` | RE-AIMED | `tests/web/test_onepager_resume_review.py::test_a_list_with_no_rows_says_so_and_points_at_no_list` |
| `test_a_list_whose_rows_were_all_skipped_still_points_at_the_list` | RE-AIMED: the list is the notice below the banner | `tests/web/test_onepager_resume_review.py::test_a_list_whose_rows_were_all_skipped_still_points_at_the_list` |
| `test_every_value_the_help_names_as_complete_is_read_as_complete` | RE-AIMED: the body is as it was; only the fixture or the helpers read Marco's session and page | `tests/web/test_onepager_resume_review.py::test_every_value_the_help_names_as_complete_is_read_as_complete` |
| `test_the_help_says_a_typed_100_percent_is_a_number_the_page_names` | RE-AIMED: Marco's session | `tests/web/test_onepager_resume_review.py::test_the_help_says_a_typed_100_percent_is_a_number_the_page_names` |
| `test_the_help_states_the_lone_month_exception_and_it_is_true` | RE-AIMED: Marco's session | `tests/web/test_onepager_resume_review.py::test_the_help_states_the_lone_month_exception_and_it_is_true` |
| `test_the_links_help_states_the_cap` | RE-AIMED: the links pane says "0 of 200", and counts | `tests/web/test_onepager_resume_review.py::test_the_links_help_states_the_cap` |
