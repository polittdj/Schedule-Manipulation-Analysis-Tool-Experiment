# D2e-v2-r1 RETURN (2nd independent verifier of D2e, after fix-v2-r1; Opus 5.5, R-54) — VERDICT: FIX-NEEDED (1 TEETH, 1 TEXT; PRODUCT clean) · 2026-12-08 10:52Z
wt/D2e HEAD == H5; 11 M + 1 ??; md5 of the 12 files equal at start and end (I edited nothing there). Import printed under the worktree. Notes notes/D2e-v2-r1.md; probes scratch/D2e-v2-r1/probes (mylib.py = MY MSPDI writer, HTTP and multipart client, pptx and pdf readers; nothing of the builder's test code); H5 copy scratch/D2e-v2-r1/h5 (`git archive H5 src`); mutant copy scratch/D2e-v2-r1/mut.

## DEFECTS
1. TEETH: no test holds the printed line once a Show-me demo has put the COMMITTED slide back on screen while the demo is still running. MUTANT MD (js `printedSource`: `L && view.demo && lastPreview !== undefined ? lastPreview : S.source`, where `lastPreview` is the last preview's `source`) | probes/p_late.py (my file on the Timeline, window -> K 1, 14 items; print fired 6.5 s into the 'window' demo, which repaints the committed slide at 6.0 s and stops at 7.2 s): BUILD -> `shown items/demo running [14, True] … sheet ['…14 items…'] RESULT OK`; MUTANT -> `sheet ['Source: Plan May.xml · 2 items · …'] RESULT WRONG`. On the mutant, `pytest progress_page studio_browser -k "preview or print or sheet or demo"` -> "54 passed, 105 deselected" (no other file prints during a demo). | Fix needed: a CI-run browser test prints after the demo has repainted the committed slide but BEFORE it stops (wait until `LSStudio.view.demo` is set AND the slide shows the state's item count again, after a preview answer was seen), and asserts the sheet's line == the state's `source`. It must go red BY NAME under MD.
2. TEXT: the docstring of tests/lodestar/test_lodestar_progress_page.py::test_a_deck_of_a_pair_of_schedules_says_its_windows_count (:763) says the window "leaves most of it off", but the window KEEPS 65 of 121 rows (the test asserts 65) | python -> `kept 65, left off 56 -> most left off? False`. By hand: 60 + 4 + 1 = 65. | Fix needed: the sentence states the true share, e.g. "leaves 56 of its 121 rows off". No code or number moves.

## MY PAIR (own MSPDI; numbers by hand BEFORE any run)
Jobs 1..100 in lanes Alpha (<= 60) and Beta. u%5: 60 % with a Stop. Else u%7: 100 %. Else u%9: 30 % with NO Stop. Milestone 120 at 100 %, a flagged SUMMARY 150 at 100 %, target 300 "Handoff ZQ". CURRENT slips u%4. Phase is selected; Text3 holds an unselected sentinel; job 13 is named with the five marks.
By hand: items 103 (102 unflagged); spans 20 + 12 = 32; marks 20; runs 102 (101); parts u5 1/3, u20 3/6, u40 1/4.
The build gives K 2. Per page [(59,59,18,11),(44,43,14,9)] (unflagged (43,42,14,9)) == my rule applied to each page's membership. These all agree with that:
- the state;
- pptx shape names per slide;
- pdf `%` blocks per page;
- the screen through the pager (dark, bright);
- the printed sheets (DOM under print media; `/Type /Page` Letter 2, A4 2);
- the record restored from the pptx AND from the pdf (pages JSON equal; slack (300, True, True)).
Measured parts == the hand parts. Summary, milestone and target are not shaded. The sentinel is in no export, state or sheet. The target's name appears only when it is flagged.
W5 holds on my pair in 10 states (p_line: wrong 0).

## SOURCE= vs STATE vs SHEET (my sessions; clock 2026-07-21, data date 2026-05-12)
State == boot == what the pptx AND pdf routes hand their renderer == my typed line == every sheet's ONE line, in each of these:
- the pair (103 / 102 rows);
- windows that leave items off: 78 rows at K 2, 14 rows at K 1 (hand 78 / 14);
- ONE item ("1 items");
- a five-marks file name via multipart: arrives whole, innerHTML escaped, `<b>` 0.
Mid-preview at K 1 the sheet says the preview's "1 items" (the state says 14). A deck printed mid-preview gives the state's pages and line ("103 items").

## EXPORT BYTES: H5 vs build, 15 sessions of mine x pptx/pdf/xlsx: "exports 45 MOVED 0 BAD 0". What each route hands its renderer is identical on both trees. No line says the data date.

## ALWAYS
(1) Every changed file is owned by D2e (brief + addendum + R-43/46/50).
(2) I read every changed line: the src diff, the 7 test diffs, and all 1751 lines of progress_page.
(3) Every BUILD item A-E and LAST is built.
(4) Test runs:
- painters_render ALONE: "62 passed in 35.12s".
- deck_studio + studio_api + schedule_card + record_2_2: "86 passed". This holds the 18 digests and the tripwire.
- progress_page: "79 passed".
- studio_browser: "80 passed".
- deck_browser: "13 passed". This holds the K = 1 DOM census.
- words WHOLE + page_hygiene + onepager_source + lodestar_server: "344 passed".
- painters + progress_oracle: "134 passed".
- lodestar page_space_browser: "76 passed".
- REBUILD NEEDED (expected): pyz x2 + installer wheel x1, "3 failed, 108 passed".
(5) Gate:
- ruff: "All checks passed!".
- format: "2069 files already formatted".
- mypy: "no issues found in 195 source files".
- bandit: exit 0.
- node --check: exit 0.
- `.catch(` count: 0.
- launch/playwright text in painters_render: 0.
(6) Text: one false sentence (defect 2). Everything else I executed reads TRUE.

## FOR THE LEAD
- runDemo('window') on Compare switches to the Timeline. With an empty Timeline it runs on the example, and the print gives 0 zones (v1-r2 found the same).
- NUMBERS / LAW 1 lines for stage E stay as the builder listed them. Mine:
  - my pair: K 2, 32 spans / 20 marks / 102 runs;
  - the 78 / 14-row lines.
- NOT RE-RUN by me (src unchanged by md5):
  - guards;
  - schedule_page_browser;
  - the 3.10 scratch pyz.
- Memory: index read; nothing bore on this check; none used.
