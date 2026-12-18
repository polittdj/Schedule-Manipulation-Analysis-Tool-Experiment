# Px-fix-v1-r1 notes (fixer of Px-v1-r1's two defects) — started 05:41Z, uptime 21:40, load 2.35
wt/Px at HEAD 52435142 (printed). Import proven: .../wt/Px/src/schedule_forensics/__init__.py.
Defects (Px-v1-r1-RETURN): 1. X7 survivor (notes pages not related both ways untested); 2. X6 survivor (K=2 workbook sentence untested).
QC-3 premises, checked on the unchanged worktree (probes/k.py, k2.py):
- every existing K>=2 workbook fixture is K=3 (cap130 K 3, window K 3, links K 3) -> X6 `< 3` keeps their sentence: SURVIVED (the gap is real).
- an 80-row list is K 2 (pages [41, 39]) in Timeline AND Compare; 40 rows is K 1. Workbook Notes printed: the "This list needs 2 slides…" / "This comparison needs 2 slides…" sentence.
- the links deck (_cap(links=_LINKS)) is K 3 with notes on slides 1 and 3 -> X7 (slide 3's rels -> notesSlide1) is visible there.
Plan: tests only, in tests/reports/test_onepager_deck_exports.py (NEW file, owned): two new tests; no src change (the product is right).
## Done (05:47Z, uptime 21:46, load 0.77)
Tests added to tests/reports/test_onepager_deck_exports.py (no src change; 10 changed files before and after, git status):
- test_each_notes_page_and_its_slide_are_related_both_ways (defect 1): links deck K 3, notes {1, 3} by hand; slide n rels -> notesSlide n iff n in {1,3}; notes n rels -> slide n + notesMaster1; every target a part; Override once.
- test_a_two_slide_deck_s_workbook_says_how_many_slides (defect 2): 80 rows -> K 2 ([41, 39], 41+39=80) Timeline AND Compare; sentence once; 40 rows K 1 -> none.
- test_a_one_slide_deck_s_workbook_takes_no_page_note (NEW gap found by my mutant X6b `< 1`: a K=1 window-cut list would write page 1's note "14 item(s) run past…" into the workbook; nothing caught it — 24 passed). 40 rows, window 1/5/27-12/31/27: i mod 3 = 0, 0..39 -> 39/3+1 = 14 cut; earliest finish 1/4/27+60 d = 3/5/27 -> "0 item(s)". Notes literal + bytes == _old_export.
RED/GREEN (mut copies made by probes/mutate.py from cp of wt, import printed under each mut):
- X6 (`< 3`): "1 failed, 23 passed" FAILED ::test_a_two_slide_deck_s_workbook_says_how_many_slides
- X7 (`_slide_rels(1, …)`): "1 failed, 23 passed" FAILED ::test_each_notes_page_and_its_slide_are_related_both_ways
- X7b (`_notes_slide_rels(1)`): "1 failed, 23 passed" FAILED ::test_each_notes_page_and_its_slide_are_related_both_ways
- X6b (`< 1`): before the third test "24 passed" (survivor); after: "1 failed" FAILED ::test_a_one_slide_deck_s_workbook_takes_no_page_note
- HEAD copy (git archive 52435142 + the file): "2 failed, 1 passed" (notes [1]; ('timeline', ['none'])); the one-slide test passes on HEAD by design (its claim IS HEAD equality).
- build: whole file "25 passed in 33.80s".
GATE: ruff check . "All checks passed!", format "1938 files already formatted", mypy "no issues found in 195", bandit exit 0, record_2_2 "22 passed".
