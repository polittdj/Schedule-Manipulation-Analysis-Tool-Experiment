# Pe-v2-r1 RETURN (second verifier's re-verify of G6 / Pe after Pe-fix-v2 / R-67; A179; Opus 5.5) — 2026-12-09 03:35Z — FIX-NEEDED + LEAD RULING
STATE: wt/Pe HEAD is H6 2668bf89. `status --porcelain` lists only Pe's 3 untracked test files, and `diff --stat H6` is empty. The md5 of each file was the same at start and end (ec0417ba / a2099f69 / 94bc6e31). The import resolves under wt/Pe/src. I edited nothing in wt/Pe or M. Mutants ran only in scratch/Pe-v2-r1/mut/. No process is left alive. Notes: notes/Pe-v2-r1.md.
THE FIX'S DIFF: I compared the current files with the pre-R-66 copies in scratch/Pe-v1-r2/tdates. The changes are R-66's text edits plus fix-v2's work:
- the K=1 test (4 ids), ONE_SLIDE, `_studio(deck=)` and `_LS_ZONE`;
- the reports docstring now says how each test loads the list;
- the lodestar docstring now names /onepager-compare/clear.
No assert was removed or loosened. I read all 1,632 lines of the 3 files.
MY ORACLE (probes/oracle.py; my own rows; expected values from the Python deck plus my own "(continued)" rule; markings and source lines TYPED):
- Sessions: Timeline and Compare, each at K3 and at K1, each in CUI and in UNCLASSIFIED. K3 is [59,59,38], with Alpha continued on slides 2-3 and one cross-slide link.
- The five marks are in the FILE name (set by the action), a swimlane and a task. The sentinel sits in Owner.
- LODESTAR goes UNCLASSIFIED by its /marking FORM. Polaris² runs on its REAL clock (no patch).
- Both programs were driven for real: pager screens, every print sheet (visible text, keys, lanes, 0 `<b>`), the whole printed document, page.pdf on Letter and A4 read by pdftotext, both pptx, LODESTAR's pdf (K+1 pages), the xlsx, and a byte-level sentinel regex.
- Result: "[pristine] CHECKS 1428 FAULTS 0". THE PRODUCT IS CLEAN.
- Teeth: K1Z gives "FAULTS 16" and K1P gives "FAULTS 16". Both hit only the *-one-UNCL sessions (sheet, document and paper).
- Paper ink (probes/ink.py: page.pdf with Background graphics OFF, raster by pdftoppm): 16 sessions x both programs, 2 strips on every sheet ("0 unmarked").
RUNS:
- reports file "10 passed in 17.92s"; lodestar file "3 passed in 7.08s".
- Browser module: default fonts "18 passed in 135.95s"; CI fonts (fonts-ci3.conf) "18 passed in 120.71s".
- Must-hold, one at a time: record_2_2 22; browser_resolver 5; deck_exports 30; deck_studio 13; restore_api 15; web deck_page 19; lodestar deck_browser 13; lodestar_server 197; web deck_browser 58.
GATE: ruff "All checks passed!"; format "2157 files already formatted"; bandit exit 0. The census lists 76 modules; of Pe's three only tests/web/test_onepager_deck_render.py is in it. The other two hold 0 chromium / playwright / `.launch(` text.
BUILD and R-58: A1, A2 (+annex, both sessions), the A2 twin, A3, B1, C1 with its UNCLASSIFIED twin and the K=1 test, C2, C3 (option B: R-56 / #756 / ADR-0565 named, no xfail) and C4 are all built. R-58 items 1-7 are met (6: both font sets green). R-67's K=1 test is built as ruled.
EVERY NAMED MUTANT, run in MY copies against the final files, each red BY NAME (out/mutrun.out):
- MA1 A1[t,c]; MA2, V5, O4 and O4P A2 x4; MA3 A3[pptx,pdf]; O3, O3L and R1 A2[*-uncl].
- MB1, MB2, O3L, MK and R2 B1 x3.
- MC1 C1[t,c]; V1, V4 and R3 twin[t,c] + K1[*-unclassified].
- K1Z and K1P K1[t-uncl,c-uncl]; K1N K1 x4.
- MC2 C2 lodestar x4; MC3 C2 x8; MC4b C4; T23 twin + K1 uncl + C4; the dates mutant (instrument copy) C3.
- NO survivor. V3 remains known backlog.
DEFECT D1, TEETH on a LAW 1 guard. It is a NEW kind, so it goes to the lead (see the defects field):
- No module holds that LODESTAR's printed marking strips reach the PAPER legibly, at any K. Every guard reads only the strips' text and their computed visibility.
- My mutants: N6a drops print-color-adjust:exact from the K=1 strips (lodestar_studio.css :512); N6b drops it from the deck sheets (:525); N6c sets the strip ink to its ground (lodestar_studio.js :357).
- ink.py on N6a: LODESTAR's K1 sheet shows 0 strips on paper (white text on white). On N6b, LODESTAR's K3 sheets 1-3 show 0 strips.
- All three survive:
  - Pe's print tests "9 passed" (N6a, N6b) and "8 passed" (N6c);
  - studio_browser and deck_browser -k print "6 passed";
  - progress_page -k "print or sheet" "50 passed";
  - studio_browser WHOLE "80 passed" (N6a); deck_browser WHOLE "13 passed" (N6b).
- Polaris²'s strips ARE held (Pj: printColorAdjust "exact", ink >= 4.5:1).
BACKLOG (TEXT, not a guard, ~2 min): the web module docstring (:16-18) and the K=1 test's docstring (:561-563) say "K = 1 is a code path of its own on each" program. For Polaris² the sheet builder is ONE path (onepager_links.js :242 `(P || [o.first])`); only the slide's data differs. Also V3 (Polaris²'s every-text contrast sweep, ~1 h, stage E).
NUMBERS for stage E: t-006 K2 [36,33]; c-068 K3 [35,30,32]; B1 schedule K3 [41,41,39]; the K=1 lists t-253 [7] and c-309 [4]; A2 K3 with 1 annex page; C4 49+68 decks, 254 slides. LAW 1 for stage E: A2 (both sessions), the A2 twin, B1, C1, its twin, the K=1 test, C3, and D1 once ruled.
UNVERIFIED: Chrome 159 on CI; a real print dialog (my "Background graphics off" is page.pdf's print_background=False).
Memory: index read; no note bore on this verify.
