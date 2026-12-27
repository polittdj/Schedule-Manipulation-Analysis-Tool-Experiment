# D2p-fix-v2-r2 notes (fixer of D2p-v2-r2's X16 / X17)
- start  07:45:03 up 1 min,  0 user,  load average: 0.27, 0.08, 0.02; wt/D2p HEAD 52435142 + D2p diff (5 M, 1 new).
- import proof: IMPORT /tmp/claude-0/s/730620968065/scratchpad/build/wt/D2p/src/schedule_forensics/__init__.py (probes/nearly.py)
## QC-3 (premises, executed on the unchanged worktree: probes/nearly.py)
- A1 product's legend key = PAL[0] (colour 0, `var(--viz-3)`), X16 swaps to laneHue(L,0): read in lodestar_slide.js legend `progress` branch. Survives because the tests' key sits on slides whose first lane is colour 0.
- A2 shaded deck14 (`_f2_shaded` input): page 2 lanes (3,3)..(7,7), page 3 (7,7)(8,8)(9,9)(10,0), page 4 (10,0)..; EVERY page carries a `progress` key (x 313.8605, y 510). SURVIVED: page 2 first colour 3 -> PAL[3]=5, page 3 colour 7 -> PAL[1]=1 (X16 visible); pages 1/4 colour 0 (X16 invisible).
- A3 the nearly bar: verifier's pair gives 0.1755/0.1753; bar 2018-01-01..2030-12-31 ALONE (4747 days, done_part round(4746/4747,6)=0.999789) -> x0 112.0, px 943.6492532973884, x1 943.8247683235047, x1-px 0.1755 < 0.5. SURVIVED. (2020..2030 alone gives 0.2071 — also < 0.5.) Chosen: the 2018 bar alone, 0.1755 = the verifier's 0.175.
## Re-run of the verifier's mutants (probes/runmut.sh: a cp of the worktree minus intake/.git, verifier's mutants.py applied), BEFORE any edit
- X16 progress: "35 passed in 23.60s"; page_space -k schedule_case: "33 passed, 43 deselected in 11.06s" — SURVIVES (confirmed)
- X17 progress: "35 passed in 19.44s"; page_space -k schedule_case: "33 passed, 43 deselected in 10.85s" — SURVIVES (confirmed)
## Fix (tests only; tests/lodestar/test_lodestar_progress_browser.py; product untouched) — before-copy scratch/D2p-fix-v2-r2/progress.before.py
- X17: T2 `test_the_slide_paints_one_done_mark_per_bar_done_short_of_its_end` parametrized over `_MARKED` (timeline, compare, NEW nearly); `_nearly()` = one item 2018-01-01..2030-12-31, shape task, done_part 0.999789 (by hand: 4747 days, k 4746, 4746/4747=0.99978934 -> 0.999789), today 2026-06-01; asserts done_part == 0.999789 and 0 < x1-px < 0.5; one mark wanted.
- X16: progress-key assertions moved verbatim into `_assert_the_progress_key` (T6 calls it); `_f2_shaded` also returns deck-page-3; NEW `test_the_progress_key_takes_colour_0_on_a_deck_page_that_starts_with_another[deck-page-2|deck-page-3]` (`_FIRST_LANE` by hand: colour 3 -> 5, colour 7 -> 1; key must stay var(--viz-3)/var(--viz-3-done)).
## RED (mutant copies, probes/runmut.sh)
- X16 -k "progress_key or legend_paints": "2 failed, 1 passed" — FAILED …progress_key…[deck-page-2] ('var(--viz-5)' != 'var(--viz-3)'), [deck-page-3] ('var(--viz-1)' != 'var(--viz-3)'); T6 itself passes (pair starts with colour 0: the survival).
- X17 -k done_mark_per_bar: "4 failed, 8 passed" — FAILED …[nearly-dark|nearly-bright|nearly-contrast|nearly-console]: "['one day short: 0 marks'] == []".
- X18 (refactor kept teeth) -k "legend or progress_key": "3 failed, 2 passed" (T6 + both new).
## GREEN (wt/D2p): progress "41 passed in 22.00s" (35 + 4 nearly + 2 deck pages); ruff / format clean on the file.
## in progress: must-holds one at a time, then gate.
- must-holds: tripwire test_record_2_2 '22 passed in 3.06s'; studio '80 passed'; frame '49 passed'; glyph_table '19 passed'; schedule_card '13 passed'; page_hygiene_browser '9 passed'; page_space_browser '76 passed in 296.20s'; axis_titles_visual '2 passed'; bar_ink '91 passed'
- schedule_page_browser '162 passed in 194.32s'
- POLARIS² five: onepager_browser '4 passed'; caption '2 failed, 1 passed' ([3]/[40] = listed ENV-ONLY); compare_browser '9 passed'; links_browser '45 passed'; onepager_page_space_browser '42 passed'
- readers: intake_manifest 12 passed; launch 5; page_hygiene 13; pyz '2 failed, 34 passed' (lockstep byte_identical + members_verbatim: EXPECTED, REBUILD NEEDED); studio_schedule_controls 51; links_resume 29; summary_fit 5
- server 197 passed
- web readers batch 1: all green (axis_titles '35 passed, 3 skipped' — skips in a file this round does not touch)
