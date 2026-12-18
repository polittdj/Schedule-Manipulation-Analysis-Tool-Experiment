# D2e-v2-r2 RETURN (2nd independent verify of D2e, after fix-v2-r2; Opus 5.5, R-54) — VERDICT: PASS · 2026-12-08 11:33Z
wt/D2e HEAD == H5 7c0fed12; 11 M + 1 ??; md5 of the 12 files equal at start and end (I edited nothing there). Import printed under the worktree. Notes notes/D2e-v2-r2.md; probes scratch/D2e-v2-r2/probes (mylib.py = MY MSPDI writer and MY pptx/pdf readers; only H5's form posters cc._drop/_choose/press used); H5 copy scratch/D2e-v2-r2/h5 (`git archive H5 src tests`, src differs from wt in the 4 product files only).

## MY PAIR (numbers by hand BEFORE any run)
April 2026, 90 jobs in Red/Green/Blue + milestone 91 (100 %) + a flagged SUMMARY 95 (100 %) + target 500 "Finish Line"; u%6: 50 % with a Stop at the end of its 2nd working day; else u%10: 100 %; else u%7: 30 % with NO Stop; u%9 not linked to the target; CURRENT slips u%4; Zone selected, Secret (sentinel) not; job 13 named with the five marks.
Hand: items 93 (92 unflagged); runs 82 (81); spans 15 + 6 = 21; marks 15; parts 1/6 (33 h of 153 h x 6 days = 1.29 -> k 1) and 1/5 (33/129 x 5 = 1.28 -> k 1).
- state (p1): K 2, per page [(58,51,14,10),(35,31,7,5)] (unflagged [(58,51,14,10),(34,30,7,5)]). This equals my rule applied to each page's own items. Totals equal the hand totals. Each uid is drawn once. Every part's x-fraction equals the hand part ("BAD []").
- pptx shapes and pdf `%` blocks per slide: equal to those counts. Restored from pptx AND from pdf: K 2, every page's JSON equal, slack (500, True, True).
- LAW 1 bytes: no form of the sentinel in either export; "Z17" is found (the witness). The target's name appears only when it is flagged; the key says "Unique ID 500" when it is not.
- SCREEN through the pager (p2, chromium): per slide, keys, spans, marks and runs equal the page's and the hand rule; pageerrors [].
- PRINT, under print media after `beforeprint` (fired twice):
  - every sheet is [mark, host, source, mark], ONE line == the state's `source`, visible, 15 px high, 0 elements;
  - each sheet's facts equal its page's;
  - the five-marks task name reads as text and `b` = 0 on every sheet;
  - page.pdf: Letter 2, A4 2 (== K); nothing left after `afterprint`.
  LOOKED: shots/my-sheet-2.png — strip, "slide 2 of 2", one mono source line above the second strip, white ground.

## SOURCE= vs STATE vs SHEET (p3; clock 2026-06-03, data date 2026-05-11, every line TYPED by me)
In 8 sessions, state == boot block == what BOTH export routes hand their renderer == my typed line == every sheet's one line. All "OK":
- a list under the five-marks file name, window leaving 2 of 5 off (3 items), and all dates;
- ONE item;
- a pair of lists, window 3 of 5;
- my pair, all dates (93) and window 13-30 April (62 of 93 by hand), K 2;
- my schedule on the Timeline through the forms (93, K 2) and under the window (62, K 1).
MID-PREVIEW, K 1 (window demo proposes 5/10-6/7, 2 of 5 items): the sheet's line == the preview's `source` == the state AFTER committing that window == both routes' handed line.
## EXPORT BYTES (p4): 72 route answers × 2 trees, 30 of them 200 (pptx / pdf / xlsx on both pages; my pair flagged / unflagged / windowed; my schedule; lists; ONE item; empty). H5 == build, all 72. The build is deterministic (two runs).

## ALWAYS
(1) Every changed file is D2e's: server.py `_preview` + its import (R-50 E2); lodestar_studio.py/.js/.css (R-43, B1, E6); the granted pins (STATE_KEYS, HELP, `_as_h` + 2 constants + docstrings, both print pins + their helpers); page_space_painters `pdf_scene` only (C5); painters_render ADD; NEW progress_page.
(2) I read every changed line, all 1825 lines of progress_page included.
(3) A-E and LAST are built, as the builder's RETURN maps them. Nothing STOPPED.
(4) Test runs, one process each:
- progress_page "83 passed in 133.26s"; painters_render ALONE "62 passed in 33.53s";
- deck_studio + studio_api + schedule_card + record_2_2 "86 passed" (the tripwire, the 18 digests);
- deck_browser "13 passed" (the K = 1 DOM census); studio_browser "80 passed";
- words census WHOLE + page_hygiene + onepager_source + terminal_catch + browser_resolver "160 passed";
- lodestar_server "197 passed"; painters + progress_oracle "134 passed"; lodestar page_space_browser "76 passed";
- page_hygiene_browser "9 passed"; 6 view-layer readers "166 passed, 3 skipped";
- guards: 17 files, each green;
- collect-only of painters_render + controls + progress_page, both orders: OK.
REBUILD NEEDED (expected), pyz + installers "3 failed, 108 passed": test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim, test_embedded_wheel_is_in_lockstep_with_the_source_tree. Archive members: lodestar_studio.py/.js/.css and lodestar/server.py.
(5) Gate:
- ruff "All checks passed!"; format "2069 files already formatted";
- mypy "Success: no issues found in 195 source files"; bandit exit 0; node --check exit 0;
- `.catch(` in lodestar_studio.js 0 (H5 0); launch/playwright text in painters_render 0; no new `round(` or `assert` in src.
- Python 3.10.20 -I on a scratch pyz (build()): state / example / `/api/preview` / boot block `source` right; preview keys end [source, pages, continued, more].
(6) TEXT, executed: the `_line_whole` "1440 dark pixels" (p5: the last sheet of K 3, bottom row 1440); the example dates in `_EXAMPLE_SOURCE`; `_as_h`'s "pair of schedules only" (sample: 21 schedule pairs, 0 mixed); the comment block of the pair, March 2 a Monday. All TRUE.

## TEETH: my mutants, scratch copies, red by name
- mutA, js `printedSource` without the `!pages()` gate (a deck printed mid-preview says the preview's line): RED test_a_deck_printed_while_its_slide_box_shows_a_preview_prints_the_states_slides_and_line.
- mutC, `_preview`'s source dated by the proposed data date: RED test_a_preview_answers_the_previewed_slides_own_line.

## FOR THE LEAD
- NUMBERS / LAW 1 for stage E (Fable), mine: K 2 [58, 35]; 21 / 15 / 82 by hand; sheets == K on Letter and A4; the line on every sheet == the exports'; "62 rows" under a window.
- UNVERIFIED: CI runner's poppler (painters_render says its LOCAL-ONLY tests "SKIP there"; the workflow installs no poppler, the image's is unknown); a real printer; MS Project's own drawing.
- Not defects: the module docstring of deck_studio gained a paragraph outside `_as_h`; it keeps the docstring true. The studio_state docstring's "what every printed page says" omits the K = 1 mid-preview case; source_line on the copy is what prints there.
- Memory: the index was read; no note bore on this check; none used.
