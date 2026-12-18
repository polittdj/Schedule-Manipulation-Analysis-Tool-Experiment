# D2p-v2 notes (second independent verify of D2p, G3). Started 03:39 (uptime printed per step)
- copies: scratch/D2p-v2/build (cp -a of wt/D2p incl intake), head (git archive 52435142); imports printed under each copy.
- diff: lodestar_slide.js, lodestar_studio.css, page_space_painters.py (R-23), studio + page_space browser tests, NEW progress test.
- gate (worktree, no-cache / cache-dir in scratch; tree unchanged after): ruff "All checks passed!", format "1938 files already formatted",
  mypy "Success: no issues found in 195 source files", bandit exit 0, node --check ok.
- Lens B: _SVG_SWEEP_BEFORE_2_5 == HEAD's _SVG_SWEEP verbatim (python compare True); new sweep stricter (text+tspan, bar AND span).
- own oracle: probes/layouts.py (42 layouts: own pair near/far scale, window first-day, D2b 33, F-2 eleven + deck14 3 pages),
  probes/lensA.py PIXEL oracle (DPR 4), probes/reveal.py.
- mutants: mut/MV1 MV2 MV4 MV5 MV6 MV9 MV12 (src copies, tests symlinked to build tests).
- LENS A build (42 layouts x dark/bright/contrast/console/print, DPR 4): 3795 bars scanned (280 spans, 185 marks, 145 runs, 3515 bars
  that must stay hue), legend progress 135, DS 40, F-2 lanes 345. Problems: dark/bright/contrast/console 0 after oracle fix
  (s2-floor: my centre-column hit the 1.2-pt corner: oracle moved to x0+1.6); print 37, ALL "ON THE DATA-DATE LINE" (print
  CSS sets every print-zone child visible: my hide misses the red dd line; columns = X(today_x)). Min inside-text ratio over
  tone/hue pixels: dark 7.11, bright 4.85, contrast 8.37, console 7.07, print 4.85. DS ink centre max |dx| 0.10, |dy| 0.175 pt.
  55 inside texts sit over a mark pixel (R-3 by-eye).
- LENS A on HEAD's painter (teeth): spans 0, runs 0, legend progress = lane chip red, DS absent, Swim 10 edge viz-4 != chip viz-3.
- reveal.py (motion ON, animations paused at 100/150/300/450 ms, opacity held): build "CHECKED 54 PROBLEMS 0" (span's transform ==
  bar's; tone ends at x0 + s*(ma - x0) within 3 device px); HEAD red (no span).
- red/green (HEAD src + build tests vs build): progress "22 failed, 5 passed" -> "27 passed"; page_space "23 failed, 53 passed" ->
  "76 passed"; studio new sweep: old sweep swapped in -> "2 failed, 26 passed" (sweep twin + tone mutant, by name) -> "80 passed".
- mutants (progress test; MV12 also page_space -k schedule): MV1 legend hue PAL[1] -> T6; MV2 DS start-anchored -> T6; MV4 colour
  truthiness -> T7[11-lanes|deck-page-4]; MV5 mark from x0 -> T1(v)x2 + T2x2; MV6 tone from item index -> T1x2,T1(v)x2,+2;
  MV12 run on every line -> page_space T11[c2-target-255|c2-target-1000]; MV9 `.lss-done-mark` fill rule deleted: SURVIVES
  progress (27 passed) and page_space schedule (34 passed). Equivalent in Bright/Contrast/print (ink #000 = SVG default fill);
  NOT in Dark (#070B11) / Console (#02110F): my pixel oracle "problems 9" in each. T2 checks the mark ink in Bright only.
- must-hold / name files (build copy, one at a time): record_2_2 "22 passed"; frame 49; glyph_table 19; schedule_card 13;
  page_hygiene_browser 9; page_hygiene 13; launch 5; studio_schedule_controls 51; summary_fit 5; axis_titles 35 (+3 skipped, file
  unchanged); axis_titles_visual 2; bar_ink 91; painters 100; painters_render 46; progress_oracle 34; web page_space 42;
  schedule_page_browser 162; server 197. Worktree (git; tree unchanged incl ignored): guards "493 passed, 2 skipped"; installer
  "1 failed, 71 passed, 3 skipped" (wheel lockstep); pyz "2 failed, 34 passed" (lockstep) = REBUILD NEEDED.
