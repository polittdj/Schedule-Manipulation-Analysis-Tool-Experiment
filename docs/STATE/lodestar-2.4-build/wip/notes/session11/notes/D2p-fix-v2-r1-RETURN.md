# D2p-fix-v2-r1 RETURN — uptime 05:41 (load 4.0; started 05:33 load 1.2). STATUS: FIXED
Defect list (D2p-v2-r1-RETURN): ONE item — mutant R2 (span tone from the swimlane's PLACE, `PAL[p.lane % 6]`) survives.
RE-RUN, REAL: census probe (scratch/D2p-fix-v2-r1/probes/census.py) — t3-ssi-timeline-window / c3-ssi-compare-window items 23 (place 22, colour 2) and 26 (place 25, colour 5), 4 in all; R2 in a scratch copy: page_space -k ssi "2 passed".
FIX (tests only; no src change; files owned):
- tests/lodestar/test_lodestar_page_space_browser.py: T11 `test_every_schedule_case_as_painted_keeps_the_page` asserts each span's fill == `var(--viz-_PAL[colour % 6]-done)` and its computed fill == that token's resolved colour; `test_the_schedule_population_paints_spans_marks_and_runs` requires >= 4 shaded bars whose place and colour differ mod 6.
- tests/lodestar/test_lodestar_progress_browser.py: NEW `test_a_finished_span_takes_its_swimlanes_colour_never_its_place[11-lanes|deck-page-2]`, hues by hand (`_SPAN_HUES`, arithmetic beside: lane 10 colour 0 -> 3 not 4; deck page 2 colours 3..7 -> 5,4,6,3,1).
RED under R2: T11[t3-ssi-timeline-window], [c3-ssi-compare-window] ("item 23 … span 'var(--viz-4-done)' … want 'var(--viz-2-done)'"); new test [11-lanes] (2 items), [deck-page-2] (50). Census twin (no SSI cases): "assert 0 >= 4".
GREEN: progress "35 passed in 17.92s"; page_space "76 passed in 223.70s"; tripwire "22 passed"; ruff / format clean. Studio file, src, CSS untouched by this round (verifier's "80 passed" stands). REBUILD NEEDED: lodestar_slide.js, lodestar_studio.css (unchanged from D2p).
NUMBERS (stage E): span tone = `--viz-PAL[colour % 6]-done`, PAL (3,1,2,5,4,6); census 4 place≠colour shaded bars. LAW 1: none touched.
UNVERIFIED: paper print (as before).
