# Pe-v2 RETURN (second, independent verifier of G6 / Pe; A179; Opus 5.5 in Fable's place) — 2026-12-09 02:42Z — FIX-NEEDED + LEAD RULING
State: wt/Pe HEAD = H6 2668bf89. `status --porcelain` lists only Pe's 3 untracked test files. `diff --stat H6` is empty. The md5 of each file was the same at start and end. The import resolves under wt/Pe/src.
I edited nothing in wt/Pe or M. Mutants ran only in scratch/Pe-v2/mut/. Notes: notes/Pe-v2.md. Oracle: scratch/Pe-v2/probes/oracle.py, results in out/.

MY ORACLE (oracle.py, independent of Pe's helpers). The sessions are my own:
- Timeline and Compare, each at K2 and at K1. The K2 decks continue lane Alpha onto slide 2 ("Alpha (continued)") and carry a cross-slide link.
- The five marks are in the FILE name, a swimlane and a task. The sentinel sits in an unread Owner column.
- Each case runs in a CUI session and an UNCLASSIFIED one, on clock 2028-06-01.
- That makes 8 sessions x 2 programs.
Expected values come from the Python seam plus my rows: per-page keys and lane lines; a lane's later parts reading "(continued)"; each row once. The marking sentences and the source lines are TYPED by me, with the count taken from my own rows ("99 items").
Both programs were driven for real (uvicorn and a live LodestarServer):
- Each pager, page by page: keys, lane lines, 0 `<b>` elements, no sentinel.
- Every printed sheet, read on the print-media DOM: both strips visible and equal to the typed marking; ONE source line; keys; lane lines.
- page.pdf on Letter and A4: page objects == K. pdftotext per sheet shows the marking twice, never the other marking, the source line once, and every lane line.
- pptx from both programs: strips, Source, "Lane name: X" for every lane, labels, alt-text keys.
- LODESTAR's pdf, read by pdftotext: K pages plus 1 annex page, each marked and sourced.
- The sentinel, searched with a broad regex in every member, stream and cell.
Result: "CHECKS ok 1200 FAULTS 0". THE PRODUCT IS CLEAN at H6, at every K, in both sessions, in both programs.
Teeth: T1 (server.py:921 marking(False)) gives 14 FAIL. T23 (paintMarks writes the CUI sentence; lss-lane-name drops " (continued)") gives 38 FAIL, each by name.

JUDGING THE THREE MODULES against the oracle. One LAW 1 property survives in no module (D1). No claim of the modules is contradicted by the oracle.

RUNS:
- reports file "10 passed in 19.76s"; lodestar file "3 passed in 6.35s".
- Browser module: default fonts "14 passed in 133.19s"; CI fonts (fonts-ci3.conf) "14 passed in 136.99s".
- Must-hold, one at a time: record_2_2 22; browser_resolver 5; deck_exports 30; deck_studio 13; restore_api 15; web deck_page 19; lodestar_server 197; lodestar deck_browser 13; web deck_browser 58.
- py310 "11 passed"; build_lodestar --check "current" (exit 0).

GATE: ruff "All checks passed!"; format "2157 files already formatted"; bandit exit 0. The census lists 76 modules; of Pe's three only tests/web/test_onepager_deck_render.py is in it. The other two hold 0 chromium / playwright / `.launch(` text. The 3 files collected together: "27 tests collected".

BUILD and R-58: A1, A2 (with annex, CUI and UNCL), the A2 twin, A3, B1, C1 and its UNCL twin, C2, C3 and C4 are all built.
- R-58 1: no xfail; R-56 and #756 / ADR-0565 are named.
- R-58 2: C3 pins "no data word" only.
- R-58 4: no real file appears in any test.
- R-58 5: C4 runs inside its budget.
- R-58 6: green under both font sets.
- R-58 7: A3 and C2 are regression guards.
- R-66 respected: A1 is CUI-only, and I did not re-raise it.

DEFECT D1, TEETH on a LAW 1 guard (a survivor of a NEW kind, so it goes to the lead):
- The LODESTAR studio's K=1 print is a separate code path: `.ls-print-zone`, printPages' `if (!P)` branch.
- No test anywhere prints it in an UNCLASSIFIED session. Pe's C1 and its twin judge K>=2 decks only. studio_browser's K=1 print pin is CUI only. Pj's [unclassified] is POLARIS² at K2.
- Mutant K1Z writes the CUI sentence into the zone's two strips at K=1. My oracle catches it by name (K1-uncl LODESTAR sheet 1 and the paper on Letter / A4); K2 stays clean.
- K1Z SURVIVES every guard: the Pe web module print tests "5 passed"; studio_browser WHOLE "80 passed"; lodestar deck_browser + progress_page "96 passed". No other LODESTAR file that prints sets UNCLASSIFIED (grep).

BACKLOG (TEXT, not a guard, ~3 min):
- (1) The reports module's docstring, paragraph 1: "the list uploaded the way a browser uploads it" is true of A1 only. A2 loads by the action; A3 sets state attributes.
- (2) B's docstring names "/onepager/clear" for both pages. Compare uses /onepager-compare/clear.
- (3) Still open from earlier rounds: POLARIS²'s every-text contrast sweep, V3, about 1 hour.

NUMBERS for stage E: t-006 K2 [36,33]; c-068 K3 [35,30,32]; B1 schedule K3 [41,41,39]; A2 K3 + 1 annex page; C4 49+68 decks, 254 slides. All green at H6.
LAW 1 for stage E: A2 (both sessions), the A2 twin, B1, C1 and its twin, C3, and D1 once it is ruled.
UNVERIFIED: Chrome 159 on CI. POLARIS² K=1 UNCL sheets were checked by my oracle only. Its strips share one code path at every K (onepager_links.js sheets()), so a K-only seam exists only for a contrived mutant.
Memory: index read; no note bore on this verify.
