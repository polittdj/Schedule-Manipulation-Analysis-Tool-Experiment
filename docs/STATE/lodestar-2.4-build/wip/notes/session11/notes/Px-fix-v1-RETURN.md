# Px-fix-v1 RETURN — FIXED (wt/Px, tests only; 04:46Z, uptime 20:45 load 1.7)
1. R-26 `test_onepager_painters_render.py` (8 by name). Re-run: "8 failed, 38 passed". Re-pinned: each page of the PDF / LibreOffice render is judged against its deck page. K=1 is the old slide (layout_json asserted). K>=2 uses deck_oracle `_page_expect`. Page count == K (dense K 2, left-off K 2/3). Every label is read once across pages. Left-off: no "Rows left off"/"left off" anywhere; every row the old slide left off is read on its deck page. HEAD copy "8 failed, 38 passed" (the 8); build "46 passed". FELL (QC-3): R-26's "each on a LATER page". On compare-068, 3 REMOVED rows (pr2.py) sit on deck page 1. Built: each row is read on the page that draws it, and at least one on a later page (23 of 26). Also changed: the docstring paragraph, imports, new helpers.
2-5 Survivors (product right; NEW tests in test_onepager_deck_exports.py, build "22 passed"). Each is red on my mutant copy, by name:
- V10: `test_a_k_slide_compare_deck_restores_from_its_alt_text` (130/130 rows typed by hand) — "2 failed".
- V3 LAW 1: `test_a_link_to_a_row_on_no_slide_reaches_no_notes_and_no_annex` — "1 failed".
- V8: `test_a_compare_row_on_a_later_slide_says_its_prior_sides_facts` (uid 139, 8/28/26–10/27/26 by hand; prior_percent "100"; restore prior 100.0 vs mutant 0.0) — "1 failed".
- V5: `test_the_workbooks_notes_take_no_page_note_but_the_k_slides_sentence` (44 = 129/3+1) — "1 failed". HEAD never wrote the page's cut note to the workbook (p5h.py).
Tripwire "22 passed". Gate: ruff / format / mypy (195) clean, bandit 0. No src change; REBUILD NEEDED stands (builder's).
NUMBERS/LAW 1 for stage E: the 8 re-pins' K and read-once counts; the V3 LAW 1 line (undrawn-row notes); V8's prior_percent; V5's Notes list.
UNVERIFIED: PowerPoint.
