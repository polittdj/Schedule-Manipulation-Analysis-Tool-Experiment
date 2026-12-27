# Pe-v1-r2 RETURN (first verifier's 2nd re-verify of G6 / Pe, after R-65; A179; Opus 5.5) — 2026-12-09 02:17Z — STOP
STOP is for ONE lead ruling. Nothing in Pe's three files can fix it. Pe's files themselves are CLEAN: R-65's class is closed and every named mutant is red by name.
wt/Pe HEAD == H6 2668bf89. status: only the 3 untracked test files; diff --stat H6 is empty. The import resolves under wt/Pe/src.
The 3 files' md5 at start == at end (c7dff8db / ad4a47fc / 9850fdb9). I edited nothing in wt/Pe or M. Mutants ran only in scratch/Pe-v1-r2/mut/.
Notes: notes/Pe-v1-r2.md. Probes: scratch/Pe-v1-r2/probes/ (l3.py, rec.py, t1.py).
THE FIX'S DIFF: A2's file vs the fixer's tests_before shows cui|unclassified params, the typed marking, and the Lane name / Label asserts on the pptx last slide and pdf pages[k-1]. No assert was removed. Nobody kept a pre-fix copy of B1 / web, so I read all 1,486 lines of the 3 files.
THE CLASS (grep of every marking assert): each one runs under BOTH sessions.
- A2: reports :367/:375/:393, params [cui|unclassified] x [timeline|compare]. Covers both programs' pptx and LODESTAR's pdf, annex included.
- B1: lodestar :170-189, CUI -> /marking UNCLASSIFIED -> back to CUI, pptx + pdf, for all 3 cases.
- Printed sheets: web :416/:421 (C1, CUI) and :461/:490/:494 (its twin, UNCLASSIFIED), both programs.
- C2, C3 and C4 carry no marking assert.
LENS A, my own session (l3.py): 190 rows, 6 lanes including the marks lane, milestones, % complete. The task and FILE are named with the marks, loaded by the action. The sentinel sits in 2 unread columns. One cross-slide link. Clock 2030-02-14, data date 2029-08-01.
- UNCLASSIFIED on LODESTAR comes from its /marking FORM, not from the state flag the tests use.
- Results: timeline cui ok 101; timeline uncl ok 102; compare cui ok 102; compare uncl ok 103. "PRODUCT FAULTS 0" each time. K 2 [96, 94].
- The seam deck == both states == /api/state == the studio == #Pages.
- Both pagers paint page k == deck page k.
- K sheets per program (Letter/A4 K). Strips == the typed marking and shown. ONE source line == the route line. 0 <b> elements. No sentinel.
- pptx K slides per route, marked, sourced, items == page k. "Lane name: MARKS" == MARKS.
- LODESTAR pdf has K+1 pages, all marked and sourced.
- Sentinel 0 in every member / stream / cell. The marks are whole in an xlsx cell.
- Restoring each export into a fresh server gives back the deck; /undo clears it. A /marking flip flips the pptx, the pdf AND the studio's printed sheets; /undo flips them back.
- Teeth: the probe gives V1 "FAULTS 2" and O3L "FAULTS 6".
RUNS:
- Default fonts: reports "10 passed in 18.56s"; lodestar "3 passed in 8.18s"; web "14 passed in 134.57s" (C4: 117 decks, 254 slides, 49960 texts).
- CI fonts (fonts-ci3.conf): web "14 passed in 129.51s".
- Must-hold, one at a time: record_2_2 + browser_resolver "27 passed"; deck_exports 30; deck_studio 13; restore_api 15; web deck_page 19; lodestar_server 197; lodestar deck_browser 13; web deck_browser 58.
GATE: ruff "All checks passed!"; format "2157 files already formatted"; bandit exit 0. The census has 76 modules; of the 3 new files only tests/web/test_onepager_deck_render.py is in it. The other two hold 0 launch / playwright / chromium text.
BUILD: A1, A2 (+annex, both sessions), A2-twin, A3, B1, C1 + its UNCLASSIFIED twin, C2, C3 (option B: R-56 / #756 / ADR-0565 named, no xfail) and C4 are all built. R-58 items 1-7 are met.
R-65's TEXT is done: C2 says "inside-bar"; C1 says "equal as values; A1 holds the bytes".
LENS B, every named mutant re-run in MY copies (diffs derived vs the wt src, each read), each red BY NAME:
- MA1: A1[t,c]. MA2: A2 x4. MA3: A3[pptx,pdf]. V5: A2 x4.
- O3: A2[t-uncl,c-uncl]. O3L: the same, plus B1 x3. O4 and O4P: A2 x4.
- MB1 and MB2: B1 x3. MK: B1 x3.
- MC1: C1[t,c]. V1 and V4: the twin [t,c]. MC2: C2 lodestar x4. MC3: C2 x8. MC4b: C4.
- The dates mutant (instrument copy): C3 "a date of the list on the no-slide sheet".
- MINE: R1 (pdf links-annex strips hard-code CUI) -> A2[t-uncl,c-uncl], so the annex IS judged under UNCLASSIFIED. R2 (pdf routes answer from a memo kept across requests) -> B1 x3, CUI != Unclassified after /marking. R3 (the studio's boot marking_info(False), server side) -> twin[t,c].
- V3 still survives (known backlog).
LEAD RULING NEEDED (a NEW kind, R-65's boundary; src, POLARIS side; pre-existing since 64643f37 #732, 2026-10-01, and on origin/main):
- In an UNCLASSIFIED session, POLARIS²'s exports carry the record marking "cui". The cause is session_payload.py:368 getattr(st, "unclassified"); POLARIS²'s SessionState has no such attribute. LODESTAR's exports say "unclassified".
- So A1's claim "both programs export the same deck but for the program's name" holds in a CUI session ONLY (rec.py): pptx differs in 2 members (customXml/item1.xml, slide1.xml), xlsx in 1 (the record sheet).
- Restoring POLARIS²'s UNCLASSIFIED pptx into an UNCLASSIFIED LODESTAR re-marks that session CUI (unclassified after: False). That is over-marking, the safe direction. The strips themselves are right (A2).
BACKLOG (TEXT, not a guard):
- T1: A2's docstring says "On the last slide (and the last PDF page)". That is false: the last pdf page is the annex (t1.py: 4 pages, k 3, no "Lane name" there); the code reads pages[k-1]. About 1 min.
- T2: "equal byte for byte" (A1 / module): the comparison is canonical JSON (json.dumps sort_keys; 7.0 is kept apart from 7), not the served bytes. About 2 min.
- V3: POLARIS²'s every-text contrast sweep, about 1 h, stage E.
RECORD: the workbook's print header is the fixed "CONTROLLED UNCLASSIFIED INFORMATION (CUI)" in an UNCLASSIFIED session too (reports/xlsx.py :69-78). It over-marks and is pre-existing.
NUMBERS for stage E: t-006 K2 [36,33]; c-068 K3 [35,30,32]; B1 schedule K3 [41,41,39]; A2 K3 with 1 annex page; C4 49+68 decks and 254 slides. LAW 1 for stage E: A2 (both sessions), A2-twin, B1, C1 + twin, C3.
UNVERIFIED: Chrome 159 on CI. Not re-run by me (src unchanged): the page_space browsers, progress_page / progress_browser, painters_render, py310, build --check.
Memory: index read; no note bore on this verify.
