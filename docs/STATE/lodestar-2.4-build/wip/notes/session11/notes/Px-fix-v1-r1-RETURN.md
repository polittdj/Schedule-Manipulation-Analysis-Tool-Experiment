# Px-fix-v1-r1 RETURN — FIXED (wt/Px, tests only; 05:47Z, uptime 21:46, load 0.77)
Both defects of Px-v1-r1 re-run and REAL (test gaps; the product is right). No src change.
1. X7 survivor (notes not "related both ways"): NEW `test_each_notes_page_and_its_slide_are_related_both_ways`. Links deck K 3 (printed), notes pages {1, 3} by hand (rows 0 / 128). Slide n's rels name notesSlide n only for n = 1, 3. Notes page n's rels name slide n and notesMaster1. Every target is a part; each Override once.
2. X6 survivor (`< 3`): every K≥2 workbook fixture was K 3 (printed 3/3/3). NEW `test_a_two_slide_deck_s_workbook_says_how_many_slides`: 80 rows give K 2 ([41, 39], 41+39=80) in Timeline AND Compare, with the sentence once; 40 rows give K 1 and no sentence.
3. NEW gap found (my mutant X6b `< 1`: "24 passed"): a K=1 window-cut list would have written page 1's note into the workbook. NEW `test_a_one_slide_deck_s_workbook_takes_no_page_note`: 40 rows, window 1/5/27–12/31/27, 14 cut by hand (i mod 3 = 0, 39/3+1). Notes = the window sentence alone ("0 item(s)": earliest finish 3/5/27), and the bytes == `_old_export`.
RED BY NAME (scratch mutant copies): X6, X7, X7b (`_notes_slide_rels(1)`), X6b. Each gives "1 failed, 23 passed" (X6b "1 failed") on its own test. On a HEAD copy: "2 failed, 1 passed" (the one-slide test is HEAD equality by design). Build: "25 passed in 33.80s".
GATE: ruff clean; format clean (1938 files); mypy "no issues in 195"; bandit 0. Tripwire record_2_2 "22 passed". REBUILD NEEDED stands.
FILE: test_onepager_deck_exports.py only.
NUMBERS for stage E: K 2 boundary (80 rows → [41, 39]; 40 rows → K 1); the notes-page set {1, 3} of the K 3 links deck; the K=1 workbook's Notes and its byte equality.
LAW 1 for stage E: none new.
UNVERIFIED: PowerPoint's reading of the rels.
