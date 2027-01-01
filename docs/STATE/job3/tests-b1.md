# What became of the One-Pager's browser tests (pile b1)

## tests/web/test_onepager_browser.py

4 tests: 4 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_picker_uploads_and_the_slide_is_painted` | RE-AIMED: Marco's file input, painter and DATA table; the same counts. The two axis captions are a named loss (PLAN) | `test_the_picker_uploads_and_the_slide_is_painted` |
| `test_drag_and_drop_anywhere_on_the_page_loads_the_list` | RE-AIMED: the drop on Marco's page | `test_drag_and_drop_anywhere_on_the_page_loads_the_list` |
| `test_every_theme_resolves_the_lane_tokens_to_distinct_colours` | RE-AIMED: Marco's four views for the four themes; seven hues in each, and the slide's ground differs per view (the ten hues are the exporters' own in every view, so the hues themselves no longer differ) | `test_every_view_resolves_the_lane_tokens_to_distinct_colours` |
| `test_the_powerpoint_button_downloads_the_slide` | RE-AIMED: File ▸ Export PowerPoint | `test_the_powerpoint_button_downloads_the_slide` |
| (new) `test_the_way_back_and_the_way_to_the_marking_are_in_sight_at_every_width` | NEW, **RED, see STOP**: the link "Marking: AI Settings" is cut at the window's right edge | `test_the_way_back_and_the_way_to_the_marking_are_in_sight_at_every_width` |

## tests/web/test_onepager_caption_browser.py

2 tests: 2 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_data_date_captions_box_clears_the_last_band_on_both_pages` | RE-AIMED: measures the painted ink and its halo, not the line box: Marco's face has an 8 pt line box for a 6 pt text | `test_the_data_date_caption_clears_the_last_band_on_both_pages` |
| `test_mutation_the_old_offset_puts_the_box_into_the_band` | RE-AIMED: the same mutation of the layout, red for the same reason | `test_mutation_the_old_offset_puts_the_caption_into_the_band` |

## tests/web/test_onepager_compare_browser.py

9 tests: 9 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_two_slots_upload_and_the_delta_encoding_is_painted` | RE-AIMED: Marco's slots and painter; every figure as before | `test_the_two_slots_upload_and_the_delta_encoding_is_painted` |
| `test_a_drop_on_a_slot_loads_that_slot_and_a_stray_drop_is_refused` | RE-AIMED: Marco's slots and hint | `test_a_drop_on_a_slot_loads_that_slot_and_a_stray_drop_is_refused` |
| `test_every_theme_paints_the_encoding_with_tokens_and_no_errors` | RE-AIMED: the four views | `test_every_view_paints_the_encoding_with_tokens_and_no_errors` |
| `test_the_powerpoint_button_downloads_the_compare_slide` | RE-AIMED: File ▸ Export PowerPoint | `test_the_powerpoint_button_downloads_the_compare_slide` |
| `test_column_d_checks_sit_beside_their_shapes_and_every_task_stays_in_its_lane` | RE-AIMED: Marco's painter, four views | `test_column_d_checks_sit_beside_their_shapes_and_every_task_stays_in_its_lane` |
| `test_the_change_log_panel_lists_every_change_and_fits_the_page_in_every_theme` | RE-AIMED: the log in the DATA table, its rows in the same order; its own Excel button is a named loss (PLAN) | `test_the_change_log_lists_every_change_and_fits_the_page_in_every_view` |
| `test_mutation_a_change_log_held_on_one_line_is_wider_than_the_page` | RE-AIMED: the same rule injected | `test_mutation_a_change_log_held_on_one_line_is_wider_than_its_box` |
| `test_no_legend_entry_writes_its_text_with_a_stroke_in_any_theme` | RE-AIMED: Marco's legend, four views | `test_no_legend_entry_writes_its_text_with_a_stroke_in_any_view` |
| `test_mutation_the_legend_text_rule_removed_names_the_dashed_ghost_entry` | RE-AIMED: Marco's sheet needs no such rule, so the twin puts the swatch's class on the text in the served script: the same entry named | `test_mutation_the_swatchs_outline_on_its_text_names_the_ghost_entry` |

## tests/web/test_onepager_links_browser.py

16 tests: 16 RE-AIMED, 0 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_two_clicks_ring_from_and_to_name_both_and_the_form_adds_that_link` | RE-AIMED: Marco's rings, hint and form; no redirect, so no landing address | `test_two_clicks_ring_from_and_to_name_both_and_the_form_adds_that_link` |
| `test_a_removed_ghost_is_never_picked_on_the_compare_slide` | RE-AIMED: a real pointer click now (the item has a hit area) | `test_a_removed_ghost_is_never_picked_on_the_compare_slide` |
| `test_mutation_a_keyed_ghost_is_caught_being_picked` | RE-AIMED: the same key planted | `test_mutation_a_keyed_ghost_is_caught_being_picked` |
| `test_after_an_add_both_selects_are_empty_again` | RE-AIMED: both pages, at once and after a reload | `test_after_an_add_both_lists_are_empty_again` |
| `test_mutation_without_nopersist_persist_js_brings_the_pair_back` | RE-AIMED: `persist.js` is not on Marco's page; the twin takes out the studio's own line that lets the pick go | `test_mutation_a_pick_kept_after_the_add_is_caught` |
| `test_the_link_line_is_never_a_status_colour` | RE-AIMED: four views, Marco's status tokens; the arrowhead is read too | `test_the_link_line_is_never_a_status_colour` |
| `test_mutation_a_link_stroked_in_a_status_colour_is_caught_by_name` | RE-AIMED: Marco's three tokens | `test_mutation_a_link_stroked_in_a_status_colour_is_caught_by_name` |
| `test_the_legend_draws_the_link_as_a_line_and_head_never_a_lane_swatch` | RE-AIMED: Marco's legend | `test_the_legend_draws_the_link_as_a_line_and_head_never_a_lane_swatch` |
| `test_mutation_a_lane_swatch_on_the_link_entry_is_caught` | RE-AIMED: the branch for a link taken out of Marco's painter as served | `test_mutation_a_lane_swatch_on_the_link_entry_is_caught` |
| `test_a_120_character_name_never_scrolls_the_page_sideways` | RE-AIMED: the page's scrollers and every visible element outside the header and the status line | `test_a_120_character_name_never_scrolls_the_page_sideways` |
| `test_mutation_uncut_unbounded_link_selects_are_caught_scrolling` | RE-AIMED: an unbounded list and an unbroken sentence | `test_mutation_an_unbounded_list_and_an_unbroken_sentence_are_caught_leaving_the_page` |
| `test_an_unbroken_120_character_name_never_scrolls_the_page_sideways` | RE-AIMED: now the `unbroken` cases, at both widths | `test_a_120_character_name_never_scrolls_the_page_sideways` |
| `test_an_actions_result_is_never_under_the_daylight_sticky_header` | RE-AIMED: the message after Add, Remove and Remove all, hit-tested at its corners and centre; nothing of the page scrolls under a header any more | `test_an_actions_result_is_never_under_anything_else` |
| `test_mutation_a_fixed_scroll_margin_lands_the_notice_under_the_header` | RE-AIMED: the messages' box put under the page | `test_mutation_a_message_under_the_page_is_named` |
| `test_shafts_paint_under_the_items_and_heads_tags_over_them_with_haloed_labels` | RE-AIMED: both pages, four views, by the studio's own two judges and one for the type tags | `test_shafts_paint_under_the_items_and_heads_tags_over_them_with_haloed_labels` |
| `test_mutation_the_zorder_and_halo_checks_name_the_broken_layer` | RE-AIMED: Marco's layers and halos, and one more case: a tag without its halo | `test_mutation_the_zorder_and_halo_checks_name_the_broken_layer` |

## tests/web/test_onepager_deck_browser.py

28 tests: 21 RE-AIMED, 4 HELD, 3 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_pdf_reader_takes_a_stream_by_its_length` | GONE: it tested this module's own PDF reader, which is no longer used: the sheets are read by `_Paper`, which takes a stream by its `/Length` and refuses it otherwise | `tests/web/test_cui_marking_every_sheet_browser.py` (`_Paper._stream`'s own asserts) |
| `test_one_slide_has_no_pager_and_the_old_dom` | HELD: no pager, no sheets, the page's own census, on both pages; no pager at one slide in POLARIS² is also in `test_at_one_slide_no_key_is_the_pages` | `tests/lodestar/test_lodestar_deck_browser.py::test_one_slide_has_no_pager_and_the_old_dom` |
| `test_the_pager_walks_the_deck` | RE-AIMED: both pages | `test_the_pager_walks_the_deck` |
| `test_a_deck_blob_that_does_not_parse_keeps_the_notice_and_slide_one` | RE-AIMED: the slides come by a call now: with its answer lost the page shows slide 1, no pager, and prints one marked sheet that says the deck was not loaded (LAW 1) | `test_a_deck_whose_slides_never_arrive_shows_slide_one_and_prints_none_of_it` |
| `test_the_keys_page_only_where_they_should` | RE-AIMED: both pages. The part on the zoomed slide is gone with the zoom (PLAN). The part on a key that changes nothing stands alone, **RED, see STOP** | `test_the_keys_page_only_where_they_should` and `test_a_key_that_cannot_change_the_slide_is_left_to_the_browser` |
| `test_full_screen_pages_with_the_keys` | RE-AIMED: Marco's full-screen view at the same sizes; the browser's own full screen is a named loss (PLAN) | `test_full_screen_pages_with_the_keys` |
| `test_one_slide_in_full_screen_is_drawn_as_before_the_deck` | RE-AIMED: no key is the page's at one slide, on the page and in full screen; the old host's 1400 px cap is gone | `test_at_one_slide_no_key_is_the_pages` |
| `test_a_link_is_picked_across_slides` | RE-AIMED: real pointer clicks | `test_a_link_is_picked_across_slides` |
| `test_each_slide_paints_its_own_links` | RE-AIMED: Marco's painter | `test_each_slide_paints_its_own_links` |
| `test_print_gives_every_slide_its_own_marked_sheet` | RE-AIMED: LAW 1. Every case under BOTH markings now, read on the printed PDF (Letter, A4, A5, Letter at 130 %) as well as in the DOM, and the marking also as served | `test_print_gives_every_slide_its_own_marked_sheet` |
| `test_a_host_without_a_source_prints_no_source_line` | RE-AIMED: the source emptied in every answer | `test_a_slide_without_a_source_prints_no_source_line` |
| `test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide` | RE-AIMED: LAW 1, the same five cases; every character's ink is read | `test_a_source_line_at_the_name_cap_prints_whole_on_one_sheet_per_slide` |
| `test_the_source_line_prints_in_an_ink_that_reads_on_white` | RE-AIMED: LAW 1, the four views, its twin with it | `test_the_source_line_prints_in_an_ink_that_reads_on_white` |
| `test_the_sheets_and_the_count_are_not_handed_to_the_translator` | RE-AIMED: LAW 1: in a Spanish session nothing is handed to the translator and every strip, line and count reads as it is | `test_a_spanish_session_prints_the_marking_the_line_and_the_count_as_they_are` |
| `test_the_pages_own_catalog_rewrites_the_marking_only_where_it_is_not_shielded` | HELD: the catalog is not on Marco's pages (English only, PLAN); what it guarded is the marking in a Spanish session | `tests/web/test_onepager_deck_browser.py::test_a_spanish_session_prints_the_marking_the_line_and_the_count_as_they_are` |
| `test_a_translated_slide_keeps_its_texts_inside_it_on_screen` | GONE: no slide is translated any more (English only, a named loss in PLAN) | nowhere: no such thing is left |
| `test_a_compare_deck_paints_its_ghosts_bars_and_arrows_on_every_slide` | RE-AIMED: Marco's painter | `test_a_compare_deck_paints_its_ghosts_bars_and_arrows_on_every_slide` |
| `test_the_slide_shown_survives_one_form_post_and_nothing_else` | RE-AIMED: no form is posted and nothing is kept in the browser: a change keeps the slide, a reload shows slide 1, the stores hold no word of the list (LAW 1) | `test_a_reload_shows_slide_1_and_the_browsers_stores_hold_nothing_of_the_list` |
| `test_a_kept_index_past_the_deck_lands_on_its_last_slide` | HELD: no index is stored; a deck that became shorter shows its last slide | `tests/lodestar/test_lodestar_deck_browser.py::test_the_page_shown_survives_a_change_or_falls_to_the_last` and `tests/web/test_onepager_deck_browser.py::test_each_change_of_the_slide_keeps_the_slide_shown` |
| `test_every_arrival_removes_the_key_also_one_that_draws_no_slide` | GONE: there is no key to remove | the stores: `test_a_reload_shows_slide_1_and_the_browsers_stores_hold_nothing_of_the_list`; a window that holds nothing draws no slide and no pager: `test_each_change_of_the_slide_keeps_the_slide_shown` |
| `test_each_of_the_pages_own_forms_keeps_the_slide_shown` | RE-AIMED: title, data date, link and dates, both pages, and the print under the window | `test_each_change_of_the_slide_keeps_the_slide_shown` |
| `test_no_other_form_and_no_other_arrival_keeps_the_slide_shown` | HELD: swap, clear, the example, an upload and the other page each start at slide 1, on both pages; the chrome's forms (language, target, wipe) are not on the page (PLAN) | `tests/lodestar/test_lodestar_deck_browser.py::test_a_new_page_or_a_new_list_starts_at_slide_1` |
| `test_the_slides_and_the_sheets_carry_the_marks_as_text` | RE-AIMED: LAW 1, the same four cases | `test_the_slides_and_the_sheets_carry_the_marks_as_text` |
| `test_a_list_of_one_item_prints_one_marked_sheet` | RE-AIMED: LAW 1, read on the PDF | `test_a_list_of_one_item_prints_one_marked_sheet` |
| `test_a_browser_not_shown_to_be_chromium_prints_the_deck_as_one_guarded_sheet` | RE-AIMED: LAW 1, under both markings now | `test_a_browser_not_shown_to_be_chromium_prints_the_deck_as_one_guarded_sheet` |
| `test_mutation_the_guards_force_rules_removed_hide_the_bars_on_the_deck` | RE-AIMED: LAW 1: the three copies of Marco's force rule taken out of the sheet as POLARIS² serves it | `test_mutation_the_guards_force_rules_removed_blank_the_guarded_sheet` |
| `test_without_the_layer_the_unlayered_force_alone_holds_on_the_deck` | RE-AIMED: LAW 1: Marco's layer block | `test_without_the_layer_the_unlayered_force_alone_holds_on_the_deck` |
| `test_the_pager_reads_in_every_theme` | RE-AIMED: the four views, by the studio's own contrast sweep, with a twin | `test_the_pager_reads_in_every_view` |

## tests/web/test_onepager_deck_render.py

6 tests: 4 RE-AIMED, 0 HELD, 0 GONE, 2 unchanged.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_both_programs_paint_every_page_of_one_deck_alike` | RE-AIMED: LAW 1 and numbers. The second program is Marco's page inside POLARIS²; its PDF is read too | `test_both_programs_paint_every_page_of_one_deck_alike` |
| `test_both_programs_print_an_unclassified_deck_with_the_unclassified_marking` | RE-AIMED: LAW 1, the same | `test_both_programs_print_an_unclassified_deck_with_the_unclassified_marking` |
| `test_both_programs_print_a_one_slide_list_with_the_sessions_marking` | RE-AIMED: LAW 1, the same; both programs print by one code path | `test_both_programs_print_a_one_slide_list_with_the_sessions_marking` |
| `test_every_page_reads_in_every_view_and_theme` | RE-AIMED: the four views in both programs; in POLARIS² EVERY text is swept now (only the texts inside bars were) | `test_every_page_reads_in_every_view` |
| `test_the_studio_with_no_slide_prints_no_data_word` | stays as it is (Marco's page) | `test_the_studio_with_no_slide_prints_no_data_word` |
| `test_every_page_of_every_deck_of_the_population_is_painted_by_lodestar` | stays; its sessions are made without the shared helper that broke (STOP) | `test_every_page_of_every_deck_of_the_population_is_painted_by_lodestar` |

## tests/web/test_onepager_page_space_browser.py

20 tests: 3 RE-AIMED, 17 HELD, 0 GONE.

| test | what becomes of it | where the claim is held now |
|---|---|---|
| `test_the_page_as_painted_keeps_the_slide` | RE-AIMED: all eight cases through Marco's file inputs inside POLARIS², every slide, every face of his asserted loaded | `test_the_page_as_painted_keeps_the_slide` |
| `test_mutation_a_name_one_percent_over_its_cell_is_squeezed_on_a_page_of_its_own` | HELD: it proved the old walk's second look; that the squeeze count names a text wider than its cell is held | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_wider_face_is_named_by_the_squeeze_count_and_held_by_the_backstop` |
| `test_no_painted_slide_of_the_population_has_a_fault_or_needs_the_squeeze` | HELD: all 324 + 324 slides, risks included; Marco brings his own faces, so Calibri and Arial are not in it | `tests/lodestar/test_lodestar_page_space_browser.py::test_no_painted_slide_of_the_population_has_a_fault_or_needs_the_squeeze` |
| `test_every_slide_of_every_deck_of_the_population_is_painted_through_the_pager` | HELD: every page of every deck, 304 slides; that the pager shows the page it says is in the deck tests | `tests/web/test_onepager_deck_render.py::test_every_page_of_every_deck_of_the_population_is_painted_by_lodestar` |
| `test_mutation_a_page_that_ignores_the_labels_lines_is_named` | HELD: the same mutation of his painter | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_painter_that_ignores_the_labels_lines_is_named` |
| `test_mutation_a_page_that_draws_the_whole_red_line_is_named` | HELD: the same; no "DD" label is drawn by his painter | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_painter_that_draws_the_whole_red_line_is_named` |
| `test_mutation_a_page_that_sets_the_title_as_one_run_is_named` | HELD: the same | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_painter_that_sets_the_title_as_one_run_is_named` |
| `test_mutation_a_page_that_centres_the_year_label_in_its_band_is_named` | HELD: the same (one painter draws both pages, one case) | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_painter_that_centres_the_year_label_in_its_band_is_named` |
| `test_mutation_without_the_backstop_a_wider_face_leaves_its_cells` | HELD: the same pair of tests | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_wider_face_is_named_by_the_squeeze_count_and_held_by_the_backstop` and `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_without_the_backstop_a_wider_face_leaves_the_name_column` |
| `test_mutation_the_two_line_cap_restored_paints_cut_swimlane_names_by_name` | HELD: the same, both pages | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_the_two_line_cap_restored_paints_cut_swimlane_names_by_name` |
| `test_mutation_a_label_left_clipped_beside_its_shape_is_named` | HELD: the same | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_label_left_clipped_beside_its_shape_is_named` |
| `test_mutation_the_variance_run_restored_is_held_only_by_the_backstop` | HELD: the same three rows, and the dense pair | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_the_variance_run_restored_overflows_its_row_and_is_named` |
| `test_a_label_on_rows_of_its_own_is_painted_just_under_its_shape` | HELD: the same case and figure, both pages | `tests/lodestar/test_lodestar_page_space_browser.py::test_a_label_on_rows_of_its_own_is_painted_just_under_its_shape` |
| `test_mutation_a_label_left_a_row_pitch_under_is_named_as_painted` | HELD: the same, both pages | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_label_left_a_row_pitch_under_is_named_as_painted` |
| `test_every_text_inside_a_bar_is_set_in_its_bars_contrast_ink` | HELD: the ink token in four views and print; 4.5:1 on every page of three decks in both programs | `tests/lodestar/test_lodestar_page_space_browser.py::test_a_text_inside_a_bar_follows_the_switch_its_slide_was_laid_out_under` and `tests/web/test_onepager_deck_render.py::test_every_page_reads_in_every_view` |
| `test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named` | HELD: the same mutation, read by the sweep the line above uses | `tests/lodestar/test_lodestar_studio_browser.py::test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named` |
| `test_with_the_switch_off_a_text_inside_a_bar_keeps_mains_ink` | HELD: the `switch-off` cases, four views and print | `tests/lodestar/test_lodestar_page_space_browser.py::test_a_text_inside_a_bar_follows_the_switch_its_slide_was_laid_out_under` |
| `test_mutation_a_painter_that_sets_the_bar_ink_whatever_the_switch_is_named` | HELD: the same | `tests/lodestar/test_lodestar_page_space_browser.py::test_mutation_a_painter_that_sets_the_bar_ink_whatever_the_switch_is_named` |
| `test_a_line_stands_between_every_two_swimlanes_as_in_the_exports` | RE-AIMED: both pages, four views, Marco's typed greys | `test_a_line_stands_between_every_two_swimlanes_as_in_the_exports` |
| `test_mutation_a_page_without_the_swimlane_lines_is_named` | RE-AIMED: the same four mutations, in Marco's script as POLARIS² serves it | `test_mutation_a_page_without_the_swimlane_lines_is_named` |
