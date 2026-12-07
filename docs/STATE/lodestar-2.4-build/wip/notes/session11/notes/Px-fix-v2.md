# Px-fix-v2 notes (fixer of Px-v2's 4 defects; wt/Px, test file only expected)
- start 07:3xZ; import: /tmp/claude-0/s/730620968065/scratchpad/build/wt/Px/src/schedule_forensics/__init__.py
- wt/Px HEAD 52435142; diff md5 706edb07; test file md5 9b50a0e5
## Re-run of Px-v2's defects (07:33Z, my own copies scratch/Px-fix-v2/{build,mut/*}; each import printed under the copy)
- M6 (pdf pages 2..K reversed), M4 (annex repeats page 1's rows), M16 (source on annex page 1 only), M15 (notesSlide Overrides for every slide): each `test_onepager_deck_exports.py` "25 passed" -> defects 1-3 REAL (test gaps; product right).
- Defect 4 REAL: `_k_slide_inputs` timeline-only (read); my compare mutants C1 (settings on every compare slide), C2 (compare pdf drops the links annex), C3 (compare pptx no notes): each "25 passed".
- Probes p1/p2/p3: links deck K 3 [45,45,40]; 40 cross links (page1 i -> page3 i, i<40) -> link_notes [40,0,40], annex 2 pages, lines 51 + 29, each note one line; compare pair K 3, link Row 000 -> Row 011 crosses 1 -> 3, notes pages {1,3}, pdf 4 pages.
## Built (07:38Z) — tests/reports/test_onepager_deck_exports.py ONLY
- `_k_slide_inputs` + "capacity-130-compare" (the Compare pair, K 3 [45,45,40]); `test_every_item_is_described_once_over_the_deck` reads compare records (side "current" only; current dates).
- NEW `test_every_content_type_override_names_a_part_of_the_package` (K-slide inputs + Timeline links deck + Compare links deck; overrides 13/13/14/17/17).
- NEW `test_the_pdf_pages_are_the_deck_s_pages_in_order[timeline|compare]` (subtitle "slide n of K" + the page's item names).
- NEW `test_a_links_annex_of_two_pages_names_every_note_once_and_marks_every_page` (40 links, 80 notes, per = floor(472/9.1)=51, pages [51, 29]).
- NEW `test_a_compare_deck_s_cross_slide_link_reaches_its_notes_and_its_annex` + helper `_linked_pair`.
## RED by name (new file copied into each mutant copy; each "1 failed, 29 passed"):
- M6 -> pages_are_the_deck_s_pages_in_order[timeline] ("slide 3 of 3" on page 2)
- M4 -> links_annex_of_two_pages ([51, 51] != [51, 29]); M16 -> same test ((2, None) Source)
- M15 -> every_content_type_override_names_a_part
- C1 -> every_item_is_described_once (capacity-130-compare slide 2 settings 1)
- C2, C3 -> compare_deck_s_cross_slide_link_reaches_its_notes_and_its_annex
- GREEN on wt/Px: the 7 targeted "7 passed in 9.80s".
