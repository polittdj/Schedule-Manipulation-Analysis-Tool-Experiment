# Pe-v1-r1 RETURN (re-verify of G6 / Pe after Pe-fix-v1; A179; Opus 5.5) — 2026-12-09 01:30Z — FIX-NEEDED
wt/Pe HEAD == H6 2668bf89. `git status --porcelain` lists only Pe's 3 new test files, untracked. `diff --stat H6` is empty. The import resolves to wt/Pe/src.
Nothing was edited in wt/Pe or M. Every mutant ran in my own copies under scratch/Pe-v1-r1/mut/. Notes are in notes/Pe-v1-r1.md; probes are in scratch/Pe-v1-r1/probes/.
THE FIX'S DIFF: the files are untracked and no clean copy from before the fix survives. I read all three files in full (508 + 187 + 739 lines) and diffed them against Pe-fix-v1's partial copies. The changes are D1 (the UNCLASSIFIED twin of C1), D2 (two alt-text spellings, plus the twin's drawn-runs-blanked assert) and D3 (the dates check in C3). No assert was deleted or loosened.
RUNS:
- reports file: "8 passed in 13.69s".
- lodestar file: "3 passed in 6.18s".
- browser module, default fonts: "14 passed in 128.23s".
- browser module, CI fonts (fonts-ci3.conf): "14 passed in 120.57s".
- must-hold, one file at a time: record_2_2 22; browser_resolver 5; deck_exports 30; deck_studio 13; restore_api 15; deck_layout 23; web deck_page 19; lodestar deck_browser 13; web deck_browser 58; lodestar_server 197.
GATE: ruff "All checks passed!"; format "2157 files already formatted"; bandit exit 0. Of the three files, only tests/web/test_onepager_deck_render.py contains `.chromium.launch(`; the other two contain no chromium or playwright text.
BUILD: A1, A2 (with the annex), A2-twin, A3, B1, C1, the C1 UNCLASSIFIED twin, C2, C3 (option B: R-56 and #756 / ADR-0565 named, no xfail) and C4 are built. R-58 items 1-7 are met.
LENS A (probe l2.py, my own session): a 170-row list with 5 lanes, one lane and one task named with the five marks, the FILE named with the marks (set by the action), the sentinel in 2 unread columns, and one cross-slide link. Clock 2029-04-17 for both programs. Run as timeline and compare, each under CUI and UNCLASSIFIED: "PRODUCT FAULTS 0" each time (90 checks each). The checks:
- The seam's deck == the studio's pages == POLARIS²'s #Pages == /api/state.
- Both pagers paint page k == deck page k.
- Each program prints K sheets: both strips == its own marking, ONE source == its own pptx route's line, keys == page k, no sentinel.
- Both routes write K pptx slides, each marked and sourced.
- LODESTAR's pdf has K+1 pages (the annex), each marked and sourced.
- The sentinel is in no member or stream (broad regex).
- The studio over HTTP: the restore of pptx, pdf and xlsx == the deck; /undo leaves no slide; /marking flips every pptx and pdf strip and /undo flips them back.
- The probe can fail: on the V1 copy "FAIL L sheet 1/2 strips"; on MA2 "FAIL P/L pptx slide 2 strips".
LENS B, the verifier's and fixer's mutants re-run against the FIXED files, each red BY NAME:
- reports file: MA1 A1[t,c], MA2 A2[t,c], MA3 A3[pptx,pdf], V5 A2[t,c] (each "2 failed, 6 passed").
- lodestar file: MB1 and MB2, B1 x3 each ("3 failed").
- browser module: MC1 C1[t,c]; V1 and V4, the UNCLASSIFIED twin [t,c]; MC2, C2 lodestar x4; MC3, C2 x8; MC4b, C4.
- No survivor among them.
MY OWN MUTANTS:
- O1: POLARIS²'s sheet source line set with innerHTML. Pe's C1 passes it (its cases carry no marked file name). The DEDUPED Pj test `test_the_slides_and_the_sheets_carry_the_marks_as_text` catches it: "3 failed". No finding.
- O3 survives: D-A below.
- O4 survives: D-B below.
QC-2: the reports docstring line "t-006 page 2 starts at lane 20, place == colour" is TRUE (probe t1.py: first index 20, place != colour on 0 lanes). The C3 dates docstring is TRUE. B's Text1 / Flag1 / 2026-09-01 are as Pe-v1 found them.
DEFECTS: D-A (PRODUCT, a LAW 1 guard survivor; the product is right at H6) and D-B (TEETH on a LAW 1 guard). Each is in the defects field.
BACKLOG:
- (1) Pe-v1's backlog 1, still open: C2's POLARIS² half judges inside-bar text only. Its mutant V3 survives, and the docstrings say "every text". Narrowing the words costs about 5 min; a full sweep about 1 h.
- (2) TEXT: the web module docstring's C1 says the deck is "the same, byte for byte". C1 compares parsed values (its own comment at :397 says so); A1 is the check that compares bytes. Fixing the words costs about 2 min.
NUMBERS for stage E: t-006 K2 [36,33]; c-068 K3 [35,30,32]; B1 schedule K3 [41,41,39]; A2 K3 + 1 annex page; C4 has 49+68 decks and 254 slides. All green at H6.
LAW 1 for stage E: A2, the A2 twin, B1, C1 and its UNCLASSIFIED twin, C3, plus D-A and D-B once they are fixed.
UNVERIFIED: Chrome 159 on CI. Not re-run by me (src is unchanged, so the builder's lines stand as testimony): the page_space browsers, progress_page and progress_browser, painters_render, py310, and build --check.
Memory: I read the index. No note bore on this verify.
