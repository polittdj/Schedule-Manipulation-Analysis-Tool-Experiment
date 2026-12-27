# Pq-v1-r1 RETURN — FIX-NEEDED (two test gaps; the product held every check)
wt/Pq @ d20f393d: 6 files, all owned (R-31, R-34). Every line read.

**Lens A.** `probes/census.py` covers all 648 cases through the routes, with expected values from the CASE rows.
- Build: K {1:531, 2:97, 3:20}, faults {}.
- Checks: blobs, union, left-off, 5.0 pt, K words, headline, "N of M", marks, aria, notes, pptx K.
- On H: union 37, headline 18, pptx-K 13 (teeth).
- Page hashes: 526 K=1 pages equal H. The 122 that differ are the 117 K≥2 pages plus the 5 AT_THE_FLOOR.
- LAW 1 (`law1.py`, both programs): tags equal the benign twin, names come back whole, no sentinel.

**Lens B.**
- On H, by name: deck_page 12 failed, surface_uid 3, change_log 2, dense browser 2 (4.2 / 4.09 pt).
- Mutants X2 and X4 (assumptions from page 1) are equivalent on the population.

**Re-runs.**
- Twelve POLARIS² files: 313. Tripwire: 22.
- deck_page 14, page_space_browser 42, links_browser 45, schedule_words 111, guards green.
- caption [3] and [40] fail: environment only.
- pyz and installer: REBUILD NEEDED.

**Gate:** clean; 3.10 pyz probe passed.

DEFECTS:
1. No test has a Timeline link drawn only on a later page | X3 (`list(lay.links)` in `_onepager_body`): deck_page 14, links_page 41, resume_review 46, surface_uid 29, links_resume 29 all pass; t014: build "3 of 4" with 3 marked, X3 "4 of 4" with 4 marked | add timeline-014 (K 2, 4 links, one on page 2): N comes from `#opPages`, asserting "3 of 4" and 3 marks; it must go red under X3.
2. R-31's links_form words are not pinned | X1 (H's sentence restored): deck_page 14, resume_review 46, links_resume 29, links_page 41, compare_page 18 all pass | assert, at K=1 and K≥2, that the new sentence is present and H's absent; it must go red under X1.

**Notes.**
- New helpers are public-named.
- The 5.0-pt floor check runs on all 8 subjects (green).
- The ink re-pin moved both ink and lane; the amber/white check returns with Pj.
- Stage E: "is on slide m" notes name tasks.
