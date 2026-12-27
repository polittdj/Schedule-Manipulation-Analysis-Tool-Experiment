# Px-fix-v1 notes (G3 Px FIXER, lead A177) — started 2026-12-07 04:3xZ
- worktree $B/wt/Px HEAD 52435142 + Px builder's uncommitted diff; scratch $B/scratch/Px-fix-v1/
- import proven: PYTHONPATH=wt/Px/src:tests -> .../wt/Px/src/schedule_forensics/__init__.py
- defects to fix (Px-v1-RETURN): 1 painters_render 8 reds (R-26 granted); 2 V10; 3 V3 (LAW 1); 4 V8; 5 V5.
## DEFECT 1 (R-26) — tests/reports/test_onepager_painters_render.py, the 8 by name (04:38Z)
- re-run first on build: "8 failed, 38 passed" (57==330, 60==292, LibreOffice 2==1 / 3==1, left-off text absent).
- re-pinned (edit_render*.py in scratch): keeps_the_page[*] judge EVERY page of the export against ITS deck page
  (K=1: the old slide, asserted layout_json-equal, whole-list Expect as before; K>=2: deck_oracle._page_expect),
  poppler/LibreOffice page count == K (printed), every item's label READ once across pages == the case's names.
  rows_left_off[*]: no "Rows left off the slide"/"left off" on any page or notes, K>=2 pages, every row the
  old slide left off read (poppler: by label position; LibreOffice: each label line a WHOLE paragraph of its page).
- QC-3 FELL: R-26's "every row the old slide left off is on a LATER page" — compare-068: 3 REMOVED rows the old
  slide left off ('Readiness Training and Software Vibration Rev B', 'Rehearsal Power Mechanism Power', 'Mechanism')
  are on deck PAGE 1 (pr2.py). Built instead: each read on the page that draws it + at least one on a later page
  (printed: timeline 5/5, compare poppler 23 of 26). Namesakes ('Deployment' x2, 'T-0 Rehearsal, Wet & Dry' x3):
  Counter >= gone. Docstring paragraph + section comment updated (stale prose), helpers NEW (_deck, _pages_judged,
  _poppler_pages, _labels_read, _left_by_the_old_slide, _the_render_keeps_the_page) — no existing helper changed.
- RED on HEAD copy (scratch/Px-fix-v1/head, import printed .../head/src/...): "8 failed, 38 passed" the 8 by name
  (1==2 x4 page counts; 'Rows left off the slide' on page 1; 2==3; 1==2; 1==3). GREEN on build: "46 passed in 19.46s".
## DEFECTS 2-5 — survivors: product right, test missing. NEW tests in tests/reports/test_onepager_deck_exports.py (04:41Z)
- re-run first (build): v10.py "cap-pair stripped restore -> (130, 130)" (V10 mutant per Px-v1: (45,45)); v3.py build
  "notes parts []", V3 mutant (my copy mut/V3) "notesSlide1.xml" names "Late one" + PDF 4 pages (annex) "late on pages [3]";
  p8.py hand pair: build record uid 139 'percent':'0','prior_percent':'100', restore prior 100.0; V8: no prior_percent,
  restore prior 0.0 (a PRIOR task rebuilt at the CURRENT percent); p5b.py window 1/5/27: build Notes [K sentence, window],
  V5 adds "44 item(s) run past the date window's edge…". HEAD (p5h.py, head copy, 40 rows K=1): HEAD's workbook never
  carried the page's cut note -> the build's Notes are HEAD's less left-off plus K sentence (confirmed independent).
- tests: test_a_k_slide_compare_deck_restores_from_its_alt_text (V10), test_a_link_to_a_row_on_no_slide_reaches_no_notes_and_no_annex
  (V3, LAW 1), test_a_compare_row_on_a_later_slide_says_its_prior_sides_facts (V8; uid 139 dates by hand 8/28/26..10/27/26),
  test_the_workbooks_notes_take_no_page_note_but_the_k_slides_sentence (V5; 44 = 129/3+1 by hand).
- build: "4 passed, 18 deselected"; mutants (scratch/Px-fix-v1/mut.py, cp of worktree src+tests, ONE edit each):
  V3 "1 failed, 21 passed" (row_on_no_slide), V5 "1 failed, 21 passed" (take_no_page_note), V8 "1 failed, 21 passed" (later_slide_says).
- V10 mutant: "2 failed, 20 passed" (compare_deck_restores_from_its_alt_text + later_slide_says — slide 3 has no records).
## GATE (04:45Z, load 1.7)
- deck_exports + record_2_2 (PYTHONPATH src:tests): "44 passed"; record_2_2 alone "22 passed in 2.15s"; deck_exports "22 passed";
  painters_render "46 passed in 19.46s"; ruff "All checks passed!"; format "1938 files already formatted"; mypy "no issues in
  195"; bandit exit 0. src untouched by me -> no new REBUILD beyond the builder's (pyz x2, wheel: REBUILD NEEDED stands).
- QC-2 aside: compare-300 stripped restore (276, 300) = the case's own prior 276 / current 300 tasks: not a defect.
DONE — RETURN written.
