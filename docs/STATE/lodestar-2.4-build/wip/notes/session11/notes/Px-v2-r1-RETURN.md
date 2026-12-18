# Px-v2-r1 RETURN — PASS (report only). 08:36Z, uptime 24 min. wt/Px untouched (status md5 9d5d147e, diff 706edb07, test file 90ffded1). Scratch: scratch/Px-v2-r1/

DEFECTS: none.

RAN (PYTHONPATH=<tree>/src:tests, import printed per tree, one pytest at a time)
1. The 7 fixer-named mutants, re-made in my own copies. New file "1 failed, 29 passed" for each, red by name: M6 → pdf_pages_in_order[timeline]; M4, M16 → links_annex_of_two_pages; M15 → every_content_type_override; C1/Y4 → described_once; C2/Y3, C3 → compare_deck_s_cross_slide_link. Pre-fix file (md5 9b50a0e5) under the same 7: "25 passed" each, so the gaps were real.
2. My 7 mutants, each red by name: O1 Compare PDF pages reversed → pages_in_order[compare]; O2 no "(k of n)" and O3 last annex page dropped → links_annex; O4 Override for slide K+1 → content_type_override; O5 Compare notes from page 1 only → compare link test; O6 Compare alt text on slide 1 only → described_once +2; O8 annex skips the last page → 3 link tests.
3. wt/Px whole new file: "30 passed in 56.38s".
4. My own readers (zip+ET, a PDF trailer walker, poppler): Timeline and Compare, each K 3 with 40 cross links. Every Override names a part. sldIds 256-258 in order. Notes {1,3} are related both ways. Settings on slide 1 only. PDF has 5 pages (K 3 + a 2-page annex [51,29]), numbered 1-80. Marking ×2 and source on every page, in order. 1 attachment. PROBLEMS 0. The lens caught all 14 mutants.
UNVERIFIED: PowerPoint itself; whether the annex looks right on the page (my model gives last row 498.1 pt, source 522 pt).
