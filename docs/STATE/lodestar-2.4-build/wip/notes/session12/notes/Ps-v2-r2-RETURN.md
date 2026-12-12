# Ps-v2-r2 RETURN — FIX-NEEDED (tests only) · 2026-12-07 23:15Z · wt/Ps @ 584fba9b (read and run only) · notes/Ps-v2-r2.md

PRODUCT: nothing wrong found. Six files, all R-42's; every changed line read; every R-42 item built.

MY CAPTURE (profile hook at each renderer's entry; clock frozen; lines typed by hand; 16 sessions: Polaris² routes, LODESTAR Excel and schedule, lists and pairs, extras; K 1 and K 3; windowed AND not; five marks in file names and a swimlane; unselected sentinel)
- 66 exports (22 pptx, 12 pdf, 22 xlsx, 10 docx) byte-identical H vs build.
- 34 handed sources: H == build == typed; once on each of 38 slides, 20 PDF pages.
- 10 page words == handed == typed; page minus the ONE attribute == H's; 24 LODESTAR pages / states byte-equal.
- LAW 1, chromium, 16 live loads: `dataset.source == typed`; census plain == marked; sentinel nowhere.

MUTANTS (3, scratch; my capture red on M1, M2): M1 Timeline page, M2 `onepager_pdf`, M3 `compare_pptx` — each says the DATA date when NO window is set.

DEFECT
1. The default state (no date window) is fed by no test of test_onepager_source.py | M1 "25 passed" + 15 files "449 passed"; M2 "25 passed" + 11 files green (two reds environment-only); M3 "25 passed", killed only by test_onepager_data_date.py; capture: "page word '… generated 2026-03-18 …' != handed '… 2027-02-11 …'", "LS1n onepager.pdf: export bytes differ" | both pages and LODESTAR's four routes also with NO window, lines typed by hand; red by name under M1, M2, M3. Prototype `scratch/Ps-v2-r2/probes/test_proto_default_state.py`: build "6 passed"; M1 `[timeline]`, M2 `[render_onepager_deck_pdf]`, M3 two ids red.

FOR THE LEAD: `scratch/PsX2/fix.patch` (23:09Z snapshot; PsX2-fix-r2 unfinished) on wt/Ps's present file: "61 passed"; M1, M2, M3 each red at `test_each_site_takes_its_line_from_one_direct_call_of_the_shared_function[site]` — merging it closes this.

RE-RUN: source 25 (H's code "24 failed, 1 passed"), census 109, tripwire 22, deck_exports 30, Z1–3 99, twelve 313, lodestar_server 197, 13 census files 210, guards green, browser 4 / 9 / 45 / 42. Lockstep reds (pyz 2, installer 1): REBUILD NEEDED. GATE clean.

UNVERIFIED: released-reader run (derived: identical bytes); mutant twins; a real print.
