# Px-fix-v2b notes (finisher of Px-fix-v2; owns tests/reports/test_onepager_deck_exports.py ONLY)
- 07:45Z (uptime 1 min): wt/Px HEAD 52435142; file compiles; each of the 4 new tests + _linked_pair defined once; no duplicate def; md5 90ffded1869e35d56b341166f212f962 (1201 lines)
- 07:46Z whole file on wt/Px: "30 passed in 53.42s" (import printed under wt/Px)
- 07:46-07:53Z seven fresh mutant copies scratch/Px-fix-v2b/mut/<N> (cp of wt/Px src+tests, one line changed, diff printed), whole file each:
  M6 -> FAILED ..pdf_pages_are_the_deck_s_pages_in_order[timeline] "1 failed, 29 passed"; M4, M16 -> ..links_annex_of_two_pages.. "1 failed, 29 passed";
  M15 -> ..every_content_type_override_names_a_part.. ; C1 -> ..every_item_is_described_once.. ; C2, C3 -> ..compare_deck_s_cross_slide_link.. (each "1 failed, 29 passed")
- next: must-holds one at a time (log scratch/Px-fix-v2b/musthold.txt)
