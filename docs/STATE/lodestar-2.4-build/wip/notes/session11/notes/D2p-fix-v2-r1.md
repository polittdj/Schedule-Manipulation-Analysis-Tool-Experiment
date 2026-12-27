# D2p-fix-v2-r1 notes (fixer of D2p-v2-r1's defect list)
- start 05:33 load 1.2; wt/D2p HEAD 524351421257 (= 52435142, G2 pushed) + D2p's diff (5 files M, 1 new).
- import proof: see below.
- defect list (D2p-v2-r1-RETURN.md): ONE numbered defect — mutant R2 (span tone from lane POSITION, PAL[p.lane % 6]) survives.
- import proof (wt): /tmp/claude-0/s/730620968065/scratchpad/build/wt/D2p/src/schedule_forensics/__init__.py; (mut): …/scratch/D2p-fix-v2-r1/mut/src/schedule_forensics/__init__.py
## Defect 1 (R2 survives) — RE-RUN, CONFIRMED REAL
- census probe scratch/D2p-fix-v2-r1/probes/census.py: t3-ssi-timeline-window and c3-ssi-compare-window (39 lanes) items 23 (pos 22 col 2: PAL[2]=2 vs PAL[22%6=4]=4) and 26 (pos 25 col 5: PAL[5]=6 vs PAL[25%6=1]=1); TOTAL 4.
- R2 applied in scratch mut/ (cp -a of the worktree): `pytest test_lodestar_page_space_browser.py -k "t3-ssi or c3-ssi"` -> "2 passed, 74 deselected in 7.72s" (survival reproduced, OLD tests).
## Fix (tests only, OWNED files)
- T11 test_every_schedule_case_as_painted_keeps_the_page: `_DONE_PARTS` also returns each span's fill attr + computed fill; asserts fill == var(--viz-_PAL[colour % 6]-done) AND computed == the token's resolved colour (`_TOKEN` probe). `_PAL = (3,1,2,5,4,6)` literal.
- test_the_schedule_population_paints_spans_marks_and_runs: + `apart` (shaded bars with place%6 != colour%6) >= 4 (the 4 above, arithmetic in the docstring).
- NEW test_a_finished_span_takes_its_swimlanes_colour_never_its_place[11-lanes|deck-page-2] (progress file): every bar half done (shape task, 50 %, done part 0.5); hand table `_SPAN_HUES` with the arithmetic beside it (11-lanes lane 10: colour 10%10=0 -> 3, not place 10%6=4 -> 4; deck page 2 colours 3..7 at places 0..4 -> 5,4,6,3,1 vs 3,1,2,5,4).
## RED (R2, scratch mut): 
- page_space -k "t3-ssi or c3-ssi or population_paints": "2 failed, 1 passed, 73 deselected in 10.67s": FAILED …[t3-ssi-timeline-window], […c3-ssi-compare-window]: "item 23 'PKYN5IsyqbTocjyswPFM' (place 22, colour 2): span 'var(--viz-4-done)' = rgb(179, 156, 245), want 'var(--viz-2-done)' = rgb(225, 182, 109)"
- progress -k colour_never_its_place: "2 failed, 33 deselected in 2.81s": [11-lanes] 2 items ('task 10-0 … (place 10): var(--viz-4-done) … want var(--viz-3-done)'), [deck-page-2] 50 items.
- census twin (SCHEDULES without the ssi cases): "AssertionError: (29, 16, 23, 0) / assert 0 >= 4" -> "1 failed".
## GREEN (wt/D2p): progress "35 passed in 17.92s"; page_space "76 passed in 223.70s"; tripwire "22 passed"; ruff "All checks passed!"; format "1938 files already formatted". No src change.
