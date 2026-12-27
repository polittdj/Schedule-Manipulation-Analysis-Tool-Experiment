# D2p-builder notes (G3, lead A177) — worktree wt/D2p @ 52435142
## status log
- 02:2x start: rev-parse = 524351421257ac1c604c3654e6d44e40ced07a63, status clean
- import proven: `PYTHONPATH=wt/D2p/src:wt/D2p/tests python -c ...` -> wt/D2p/src/schedule_forensics/__init__.py
- HEAD copy for reds: scratch/D2p-builder/head (git archive 52435142 src tests tools pyproject.toml lodestar), import printed under it.
- Read WHOLE: _COMMON-R2, LEAD-RULINGS-A176, -A177 (R-21..R-25 win), D2p.md (+LEAD AMENDMENTS line), ATK-D2p-RETURN, G3-CRITIC-RETURN.
- OWNS (R-22/R-23): lodestar_slide.js, lodestar_studio.css, test_lodestar_page_space_browser.py, test_lodestar_studio_browser.py,
  NEW test_lodestar_progress_browser.py, page_space_painters.py (SYMBOL_CLASSES += lss-legend-ds ONLY). POLARIS² half DROPPED (R-22).

## QC-3 (premises, attacked on the unchanged worktree)
- P-A data (probes/qc3_data.py, printed): 33 schedule cases; items with progress_x 39 (never on a risk/milestone/x0 None: `bad []`),
  marks (px < x1) 24 == oracle done-mark count per case; slack runs on 23 items; legend kinds progress/slack carry color -1;
  date_runs True everywhere. SURVIVED. FOUND: NO population case sets a slack run INSIDE a bar (inside px only s1/s4/c3) -> T5's
  inside half needs my own pair (probes/pair.py: "Long two" inside True, px 455.06 < x1 683.77, slack 'DS 0.00 d (...)').
- P-B D2c geometry read in pptx.py `_finished_part` / `_progress_legend` / slack legend, pdf.py `_finished_part` / `_legend_glyph`:
  span x0..px (bar outline clipped), mark iff px < x1 at max(x0, px-1)..px in inside_ink (white with date_runs off, contrast ink on),
  tone LANE_TONE[color%10]; legend progress 10x5 at (x, cy-2.5) first lane hue, left 6 its tone, NO mark; DS cell (x, cy-3.5, 10, 7)
  centred, bold, legend pt, _MUTED. SURVIVED (= ATK item 5). DECISION (R-24 "bar's inside ink"): the browser mark is painted in
  `var(--bar-ink, var(--accent-contrast))` — the exact ink .lss-label.is-in uses — i.e. --viz-H-contrast with the switch on (the
  product), 2.2's ink with it off, as inside_ink() does. The brief's "laneInk" equals it whenever date_runs is on.
- P-C Lane.color = sc.index[li] % LANE_COLORS (onepager.py Lane(...) in build_layout); browser laneHue reads ln.index -> differs for
  index >= 10 (F-2). To be shown red by T7 on HEAD.
- P-D tests that read an item's FIRST .lss-glyph / rect.lss-glyph (page_space :776, :836 (_INSIDE_INKS), studio :153, :1041) ->
  span/mark AFTER the bar. `.lss-done` counted (studio :936) is a class token: lss-done-span does not match. SURVIVED by grep.
- P-E `svg.querySelector('rect')` = the slide's ground in _SVG_SWEEP / _INSIDE_INKS: a <defs> with clip rects must come AFTER the bg
  rect (lazy, inserted after it) — else the sweep's ground is a clip rect. Design choice from the read.
- P-F _ORDER filters svg children to lss-* layer classes: a class-less <defs> does not disturb it. Read.
## built (in order)
- lodestar_slide.js: serial + lazy <defs> after the ground; clipped(); finishedPart() after the bar; slack tspan after the delta;
  legend progress (box viz-PAL[0] + clipped left 6 in -done) and slack ("DS" centred x+5, cy+0.35*legend_pt, legend pt);
  laneHue from ln.color (F-2). node --check OK. lodestar_studio.css: .lss-done-span/.lss-done-mark/.lss-legend-done no stroke,
  no pointer; .lss-done-mark fill var(--bar-ink,var(--accent-contrast)); .lss-slack mono 600 --text-muted; is-in -> bar ink;
  .lss-legend-ds sans 700 --text-muted (size = painter's attribute L.legend_pt: no CSS font-size, a CSS size would override it).
- R-23 RED (probes/smoke.py, new painter, painters.py unedited): faults c2-change/-negative/-two-day-lengths/-target-unflagged/
  -target-255/-target-1000 label_on_glyph 1 each = 6; problems 0, squeezed 0, span/mark/slack counts == oracle on all 33, pageerrors [].
- R-23 GREEN after SYMBOL_CLASSES += lss-legend-ds: smoke faults {} on all 33 cases.
- T13 (studio): _SVG_SWEEP rewritten (text AND tspan by own fill; is-in vs bar AND .lss-done-span, lower ratio); old kept
  verbatim as _SVG_SWEEP_BEFORE_2_5 (control). NEW test_mutation_a_run_or_a_span_the_old_sweep_could_not_see_is_named.
  RED: scratch/D2p-builder/m13 (_SVG_SWEEP = old) -> "AssertionError: []" at the lss-slack assert (1 failed).
  GREEN: build `-k "wcag or sweep or lower_ink or pre_fix_inks"` -> "9 passed, 71 deselected in 7.51s".
- NEW tests/lodestar/test_lodestar_progress_browser.py (27 tests: T1 span x2, T1(v) pixels x2, T2 mark x2, T3 x2 + twin,
  T4 nothing x5, T5 run, T6 legend, T7 F-2 x2 [11-lanes, deck-page-4], T8 WCAG x5 + twin, T9 clip ids, T10 LAW 1 x2).
  Fixture: hand-built pair (8 tasks, 2 lanes, target 4 named with the five marks, sentinel in UNSELECTED Owner), + D2b's
  s4-before-the-window-compare / s3-k-2-of-3-on-the-first-day-compare for L-16.
  GREEN (build): "27 passed in 12.41s". T1(v) worst channel measured 0 in all 4 views, both slides (probes/pixels.py).
  RED (scratch/head = HEAD src + the new test + new studio test): "22 failed, 5 passed in 14.28s"; the 5 passing are T4's
  absence tests (HEAD paints nothing at all) -> their red is mutant M5. Reasons (--tb=line): '... 0 spans', pixel mismatches,
  '0 marks', 'assert 0 == 4', twin anchor absent, '0 runs', legend chip h 6 != 5, 'Lane 10 ... var(--viz-3)' / deck
  'Lane 10 (co... var(--viz-5)', T8 premise 'no text inside a shaded bar', twin 'AssertionError: []', T9 'AssertionError: []',
  T10 'assert ([])' (no spans to be aria-hidden).
- T11 (page_space): SCHEDULES (33 idents) + module-scoped schedule_page; test_every_schedule_case_as_painted_keeps_the_page
  [ident] (problems/unplaced/judged/squeezed == [], per-item span/mark counts == oracle DONE_KINDS glyphs);
  test_the_schedule_population_paints_spans_marks_and_runs (census premise); twin
  test_mutation_a_painter_that_drops_the_slack_run_is_named (c2-change, 4 rows).
  GREEN build `-k schedule`: "34 passed, 42 deselected in 11.13s"; twin "1 passed".
  RED HEAD copy `-k schedule`: "22 failed, 12 passed" (12 = the cases with no span/run + census; e.g. 'assert [[0, 0]] ==
  [[1, 1]]', "('label', 0)... d (target)'"). Twin with a no-op patch (scratch/D2p-builder/twin): "1 failed" — AssertionError
  ("painted 'Activity 1 (3/2/26)', the model has 'Activity 1 (3/2/26) DS 2.00 d (was 1.00 d, +1.00 d)'", []).
- Twins red with no-op patches (scratch/D2p-builder/twin): T3 twin + T8 twin "2 failed" ('AssertionError: []' each).
- MUTANTS (probes/mutants.py, each a cp -a of the build in scratch/D2p-builder/mut_Mn, JS edited, node --check OK):
  M1 span "clip-path: none" -> FAILED one_done_span[timeline|compare] + tone_and_the_rest[timeline|compare] (4 failed)
  M2 run class "lss-slack is-st-slipped" -> FAILED test_the_slack_run_follows_the_label_in_the_neutral_ink
  M3 mark at px <= x1 -> FAILED one_done_mark[timeline|compare]
  M4 laneHue on ln.index -> FAILED legend_chips_hue[11-lanes|deck-page-4]
  M5 span from done_part when progress_x null -> FAILED nothing_is_painted[before-window|first-day] (3 others pass)
  M6 clip id without serial -> FAILED test_two_paints_never_share_a_clip_id
## MUST-HOLD / regression (scratch/D2p-builder/must.log, one pytest at a time)
- page_space_browser 76 passed (232.73s); studio_browser 80 passed; progress_browser 27 passed; frame_browser 49; glyph_table_browser
  19; schedule_card_browser 13; page_hygiene_browser 9; page_hygiene 13; launch 5; launch_browser 14; studio_schedule_controls 51;
  server 197 passed; record_2_2 "22 passed"; onepager_painters 100; progress_oracle 34; summary_fit 5; painters_render 46;
  web/axis_titles 35 passed 3 skipped (baseline skips: empty param set, gantt.js/path.js INCIDENTAL_SVG); axis_titles_visual 2;
  onepager_bar_ink 91; web/onepager_page_space_browser 42; tests/guards 493 passed 2 skipped (loopback urlparse skips);
  tests/installer 1 failed 71 passed 3 skipped: test_embedded_wheel_is_in_lockstep_with_the_source_tree (lodestar_slide.js,
  lodestar_studio.css "content drifted") = REBUILD NEEDED.
- schedule_page_browser: 1st whole run "1 failed, 161 passed" (test_a_schedule_session_with_scripting_on_is_one_page_load, load
  3.28); alone "1 passed in 2.90s"; whole re-run "162 passed in 180.32s". Same helper (_session_loads) as A177's known race
  (test_mutation_schedule_forms_left_to_navigate_are_counted); cause UNVERIFIED, not reproduced.
- test_lodestar_pyz: 2 failed (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_...)
  = REBUILD NEEDED. Scratch copy scratch/D2p-builder/pyz rebuilt (build_lodestar.py: "59 members"): those two PASS there (its 2 reds
  are the copy's missing .githooks/pre-commit, environment); test_lodestar_py310 "11 passed"; 3.10 -I probe of the pyz: server
  serves finishedPart / .lss-slack / .lss-legend-ds True.
- GATE (worktree): ruff "All checks passed!"; format "1938 files already formatted"; mypy "no issues found in 195 source files";
  bandit exit 0; node --check lodestar_slide.js OK. git status: exactly the 6 owned files.
## NEXT: renders (8: pair Compare x4 views + print, legend close-up Dark/Bright, 11-lane), then RETURN.
## RENDERS (scratch/D2p-builder/shots, 10 taken incl. 2 re-shot close-ups; probes/render.py, legend_shot.py) — LOOKED:
- pair-compare-{dark,bright,contrast,console,print}.png: finished part a tint of the bar (lighter in all 4 views and print), 1-pt
  dark mark at the boundary on Wide/Long two/Short, none on the complete "Done early"; complete SUMMARY and "No stop" unshaded;
  "Long two DS 0.00 d (was ...)" inside its bar readable across span, mark and hue; runs bold mono muted outside; print CUI strips on.
- legend-{dark,bright}.png (4x): progress key = box with lighter left part, no mark; "DS" bold muted centred in its cell.
- eleven-lanes-dark.png: Lane 10 band blue = its chip (F-2).
## DONE. RETURN written: notes/D2p-builder-RETURN.md
