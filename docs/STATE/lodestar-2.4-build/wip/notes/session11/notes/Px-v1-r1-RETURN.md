# Px-v1-r1 RETURN — FIX-NEEDED (tests only; the product checked right). wt/Px untouched (10 changed files before and after). 05:41Z, uptime 21:40, load 3.6
DEFECTS (two surviving mutants of NEW code; each is a test gap)
1. X7 `_slide_rels(1, n in noted)`: every slide with notes points its rels at notesSlide1. Survives deck_exports "22 passed", pptx_roundtrip 73, LibreOffice interop 21, painters_render 46. My reader (`probes/lensA.py` on mut/X7) prints "PROBLEM list130-links notes 2 not related both ways" and the same for notes 3 and pair130-links notes 3. Nothing tests BUILD 1's "related both ways".
2. X6 `len(deck.pages) < 3`: a K=2 deck's workbook drops the K-slides sentence. Survives deck_exports 22, schedule_words 111, surface_uid 29, change_log 12. `probes/x6w.py` on timeline-060 (K 2) prints the build's "This list needs 2 slides …" and the mutant's `[]`. 121 of the 164 multi-slide decks have K=2.
EQUIVALENT: X3 (the bare-lane map overwrites instead of setdefault). In all 164 decks each lane index has exactly one non-continued appearance (`x3eq.py`).
RED BY NAME: X1 sldId+1 and X2 `<Slides>1` red parts_in_order. X4 (notes from page 1 only), X8 (annex before the pages) and X10 (annex from page 1 only) red only_cross_slide_links. X5 (annex without the source line) red marking_pdf. X9 (`every and marked`) red 3 tests of deck_fallback.
RED/GREEN: new file red on a HEAD copy, "15 failed, 7 passed"; build "22 passed". The changed tests are red on HEAD by name: words 4, page :1673, surface_uid 2, change_log 1, painters_render 8. deck_fallback only fails to import on HEAD; X9 reds it by name.
LENS A: 170 decks (164 K>=2 plus 6 fixtures), 0 problems. K is 3 / 4 / 7 (pages [40, 39, 1, 40]). Notes 2 per cross link (18 decks). `/Count` = K + annex, 1 attachment. Marking, source and "slide k of K" on every page. Settings on slide 1 only, bare lanes, sentinel absent (the twin finds it).
F3: 594 K=1 cases + Plng Pkg/Honeycutt, 0 unequal. The 5 floor cases differ in pptx/pdf only.
Restore by record: equal ×4. Alt text: Excel equal; schedule K 4→1 and 7→3. R-21 held in both directions.
2.2.2 and 2.4.0 restore 130 items; a schedule deck is refused as "format 4". LibreOffice pages 3/3/4/7.
GATE: ruff and format clean, mypy 195 clean, bandit 0, no JS changed. Tripwire "22 passed". guards 493 passed; installer has 1 wheel red, pyz 2 reds: REBUILD NEEDED. Must-hold, name-grep and browser files all green except the known env reds.
NOTED: census floors 30→5 (named, with a reason).
UNVERIFIED: PowerPoint.
