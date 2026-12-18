# Pa-builder notes (G2, lead A177) — written as I go
- start (date -u above in session): worktree $B/wt/Pa rev-parse = e3c2e81acdb3383ee8969e3be67e1aa71640152a (matches). No predecessor notes.
- Read: _COMMON-R2.txt, LEAD-RULINGS-A176.md, Pa.md whole, COMMON-S8, STAGE-RULES, PLAN-R whole, P-PLAN b.2-b.5,b.11,b.12,(d),(e),(f), REVISION-P, JUDGE-P.
## in progress
- QC-3 anchors on unchanged worktree.
## QC-3 (unchanged worktree e3c2e81) — done 09:0xZ
- import proven: PYTHONPATH=$wt/src python -c "import schedule_forensics as s; print(s.__file__)" -> /tmp/.../build/wt/Pa/src/schedule_forensics/__init__.py
- anchors found by name (grep): FLOORS ((7.0,5.0),(6.0,4.6),(5.5,4.2)) L1563, EMERGENCY (3.6,3.4), LABEL_MAX 14, LABEL_F 0.6, GUTTERS, NAME_FLOOR 6.0/NAME_MIN 4.5,
  fit_rows/emergency_gutter/capacity_prefix/frame_lanes/settle_capacity/size_notes/fit_header/shade_part(milestone,percent,done_part,schedule)/build_layout/layout_json/subtitle_for/_lane_key/timescale; Compare settle_capacity imported by name (L158), build_compare_layout, lane_key, compare_layout_json, compare_subtitle, _summary_box; ABSENT: Deck/build_deck/DECK_*/onepager_deck/ON_SLIDE_REASON/slide_of/deck_* (grep empty); CONTINUED only ai/narrative.py:24.
- archive members: build_lodestar.py MODULES L45,49,64,65 (all four of my src files) -> REBUILD NEEDED expected.
- baseline: `pytest tests/reports/test_onepager_deck.py tests/reports/test_record_2_2.py` -> `64 passed, 6 skipped in 3.27s`.
- probes/qc3.py (60.5s): breakdown {('fits','-','>=5'): 526, ('fits','-','<5'): 78, ('left_off','note','<5'): 34, ('fits','note','<5'): 7, ('left_off','-','<5'): 3} (= GA-Pa-15)
  A5 SURVIVED: fitting timeline cases whose subtitle lane count != distinct item+risk lane keys: 0.
  A6 FELL (new): compare rows 11959, 455 with an EMPTY key -> a Compare row is NOT identified by key: units by INDEX; the trial maps a key list to pages by matching consecutive pages' placed keys (not a key->unit dict).
- GA-Pa-14 probe (probes/hook.py): `schedule_cases in this tree: False` / `d2b cases in deck_cases: 1 total 729` / `session RAISED AttributeError 'ScheduleCase' object has no attribute 'files'` / `_items RAISED AttributeError 'ScheduleCase' object has no attribute 'risks'` -> OWNS-CHANGE REQUESTED (lead R-1 rules it at carry-in).
## PLAN (written before editing)
- refactor build_layout body into `_timeline(...) -> _Engine` (scene/draw closures + units); build_layout = settle_capacity(e.total, e.scene, e.draw) (byte-identical); same for Compare (`_compare(...)`).
- scene(k | _Pick, with_chips): int path = HEAD verbatim; _Pick path = explicit units in deck order, deck names/+CONTINUED, deck index colours, whole-list notes.
- generic `_paginate(engine)` in onepager.py: 3a one-page try (floor=DECK_FLOOR), gutter, fill at DECK_FLOOR -> K_min, size top-down, L-9 lane cut at that size, draw pages.
- per-lane pack cache across trials (keyed by unit range + sizes) for time.
## BUILD (09:1xZ)
- onepager.py: deck block inserted (DECK_FLOOR, DECK_LADDER, CONTINUED, ON_SLIDE_REASON, slide_of, slides_note, Deck, _Unit, _Pick, _Engine, deck_gutter, _Pager, paginate, pager_trial, deck_lanes/links/link_notes/notes, deck_json); build_layout -> settle_capacity(_timeline(...)); build_deck, deck_trial. _Scene += pick, index.
- onepager_compare.py: same (_compare, build_compare_deck, compare_deck_trial, compare_deck_json); summary box by bare deck name.
- web: onepager_deck (slot "onepager-deck"), _deck_inputs, _deck_trial; slide_sentences(slides=1, lanes=None); onepager_compare_deck (slot "onepager-compare-deck"), _compare_deck_inputs, _compare_deck_trial.
- deck_population.build_deck: trial via dataclasses.replace from the private helper per seam. six skip lines deleted.
- old seam unmoved after refactor: test_record_2_2 `22 passed in 2.31s`; test_onepager_window `15 passed in 0.38s`; test_onepager_date_runs `92 passed, 1 skipped in 109.12s`.
- PERF: _Pager.longest gallops (1,2,4.. then bisect); fits asks emergency_gutter at the size+column first (exact: emergency non-None => frame_lanes non-None, steps 1-3 or step 4 at that column), else full frame_lanes; _em lru 16384 -> 65536 (pure memo). 300-8-6 deck: 11.1s -> 4.33s cold (old seam alone 10.3s -> 4.8s).
## PROBE popjudge.py (oracle over every family, before trial wiring)
- population timeline: one 275 byte-equal 274 five [timeline-228 at 5.0]; K=1 275, K=2 41, K=3 8; faults {} ; room_left 22; 52.2s
- population compare: one 256 byte-equal 252 five [030,066,084,282 at 5.0]; K=1 256, K=2 56, K=3 12; faults slide_pair 1 (compare-264-long-lanes+dense+long-tasks: 'Structures' on pages [1,2]); room_left 34; 82.6s
  => census 531 / 526 / five; K>=2 = 49 + 68 = 117.
  compare-264: TWO distinct matched rows share (lane 'Software Test Avionics Mission Readiness Closeout WBS 1.4.2', name 'Structures') at 2026-11-14 and 2027-05-06; the lane is split by date across pages; d.19 keys by (fold(lane), name) -> oracle identity collision (P0's rule). STOP-class, not Pa's file.
- deck23: K=1 22, K>=2 27; faults page_fault 78 on 4 cases, ALL K=1 and byte-equal to the old layout (d.12 demands it): timeline-A26-limits-widest / compare-A17-limits-widest (legend chip off_slide), timeline-A28-years-44 / compare-A19-years-38 (year text_on_text). d.1 vs d.12 contradiction on HEAD's own slide (P0-builder-RETURN said "the deck must fix them" — impossible under d.12). STOP-class.
- schedule: K hist timeline 1:12 2:5 3:2 4:3 5:2 6:1 8:3; compare 1:1 3:1 7:1; faults page_fault 46 (dates_not_once on extras cases) — to triage; slowest 33.1s case (incl. session/old seam/oracle).
## FIXES after the first whole run of test_onepager_deck.py ("4 failed, 44 passed in 291.14s")
- d17 test RED (TypeError: patched 2-arg onepager_deck called with 3 by my _deck_trial) -> trial reads the deck via private `_cached_deck` / `_cached_compare_deck` (the public seams return them) -> `1 passed` (-k d17).
- schedule dates_not_once (probes/schedold.py, 69.4s): the OLD slide carries the SAME fault: e.g. schedule-compare-30-tasks K 1 deck {'dates_not_once': 4} | old slide {'dates_not_once': 4}; label 'Activity 16 Structures (8/19/26 – 8/25/26) · Stage (Text3) S16-73 · Phase (Text2) P16-37' does not end '(8/19/26 – 8/25/26)'. HEAD's label puts the extras AFTER the dates; the page oracle (D2b) demands it END with them. Pre-existing HEAD x oracle conflict, not Pa's. STOP-class (oracle/label rule owner).
## PROBE deckprobe.py (3a-fail decks; Full = fits without the shortcut)
- population: 3a-fails 117; GA-Pa-08 0; non-monotone 0; GA-Pa-06 cost 20 (e.g. timeline-035-capacity K2 size (11.67,7.0) whole lanes at (10.83,6.5)); one-gutter cost 1 (timeline-176-many-lanes+long-lanes deck K3 vs per-page-gutter K2); shortcut asked 46846 disagree 0. 77.4s
- schedule: 3a-fails 18; GA-Pa-08 0; non-monotone 0; GA-Pa-06 0; one-gutter 0; shortcut 12155/0.
- deck23: 3a-fails 27; GA-Pa-08 0; non-monotone 0; GA-Pa-06 4; one-gutter 1 (timeline-A14-one-row-45 K3 vs 2); shortcut 11233/0.
- => 1a UNVERIFIED (no non-monotone case in 162 decks).
## NEW TESTS (tests/reports/test_onepager_deck_layout.py, 20 tests)
- RED on HEAD copy $B/scratch/Pa/head (6 files cmp-equal to HEAD): `19 failed, 1 passed in 6.29s` — every failure AttributeError no 'build_deck' / 'DECK_FLOOR' / 'onepager_deck' / 'onepager_compare_deck'; the 1 pass = U1 (must pass unchanged): `U1 compare prefix-stability: checked 3804 differing 0` / twin `checked 456 differing 446`.
- GREEN in worktree: 19 passed; time test RED: `300 tasks, 8 swimlanes, 6 fields: 8 slides in 3.43 s` (standalone phases.py: deck 4.88 s: 3a ~2.1 s, plan 2.61 s, draw 0.15 s; profile: text widths of 37,392 distinct strings dominate). NOT loosened.
- prints: `one swimlane holds 59 overlapping bars on one page at 5.0 pt`; counts [(5.0,2),(5.5,2),(6.0,2),(6.5,3)...] size (10.0,6.0); F2 127/127; F3 {'timeline': 12, 'compare': 1}; chips: old left off 37, chip note 41, both 34 (44 cases); timeline-006: old drawn 35, deck 38, K 2; LAW 2: decks 18, items 3960; colour rows page 2 starts index 5, holds 10 (color 0); gutter wants [108.0, 159.0] deck 159.0; compare-305 K 3 sentence.
## MUTANTS (mut.sh: scratch copy $B/scratch/Pa/mut/<id>, one replacement, named test only; specs in $B/scratch/Pa/specs)
- m1b ascending first hit -> FAILED test_the_largest_size_that_keeps_the_fewest_pages (237)
- m2 sheet order -> FAILED test_a_tall_swimlane_continues_marked_on_its_name_and_chip (309)
- m3 colour by page position -> FAILED test_a_swimlane_keeps_its_deck_colour_on_every_page `assert (5 == 5 and 0 == (5 % 10))`
- m4 fit_rows floor via EMERGENCY branch -> FAILED test_onepager_deck.py::test_a_five_task_list_keeps_its_fourteen_point_label_on_the_deck `assert 5.0 == 14.0`
- m5 whole lanes always -> FAILED test_fewest_slides_and_whole_swimlanes_when_free `assert (3 == 2)`
- m6 gutter per page -> FAILED test_one_size_one_gutter_one_timescale_on_every_page `assert 2 == 1`
- m7 always re-lay -> FAILED test_a_schedule_that_fits_one_page_is_the_old_slide (schedule-30-tasks-1-lanes-0-extras)
- m8 L-9 dropped -> FAILED test_fewest_slides... `assert (2 == 2 and not True)`
- m9 chip bare name -> FAILED test_a_tall_swimlane... `['Tall'] == ['Tall (continued)']`
- m10 continued by suffix -> FAILED test_a_real_swimlane_named_continued_is_not_a_continuation (320)
- m11 every link to every page -> FAILED test_a_cross_page_link_is_named_not_drawn (375)
- m12a notes from page shown -> FAILED test_the_notes_are_judged_over_the_whole_list (419)
- m12b page name from own first item -> FAILED same test `'Alpha (continued)' in ['Alpha', 'alpha  (continued)', 'Early']` (first spec StopIteration'd; re-run with a fallback)
- m13 K-slides sentence on K=1 -> FAILED test_the_k_slides_sentence `assert (1 == 1 and not True)`
- m14 3a via settle_capacity steps 2-3 at >=5.0 -> SURVIVED (`1 passed in 76.32s`): EQUIVALENT on every list found — the old seam yields chips / leaves rows off ONLY below 5.0 (population 44/44 <5; probes/chip5.py hand lists: old label 3.4 every time). m14b (3a = settle_capacity at any size) -> FAILED test_the_chips_never_yield_and_nothing_is_left_off (timeline-006-many-lanes).
- m15 subtitle from first build -> FAILED test_the_subtitle_and_headline_count_the_deck ('35 swimlanes' not 38)
- m16 summary box over PART rows -> FAILED test_a_split_swimlanes_summary_box_is_the_swimlanes (compare-005..., 0, 3)
- m17 slot "onepager" -> FAILED test_the_deck_has_its_own_cache_slot `{'onepager'} >= {'onepager','onepager-deck'}`
- m18 DECK_LADDER bound as default -> FAILED test_deck_ladder_and_floor_are_read_at_call_time (567)
- m19 progress legend over all_items -> FAILED test_the_progress_legend_is_per_page (596)
- m20 done_part = percent/100 on a pick -> FAILED test_the_deck_adds_no_value_of_an_item (schedule-120-tasks-1-lanes-2-extras)
- mtime (0.001 s bound) -> FAILED test_the_deck_time_on_a_big_schedule
- COUNT: 22 product mutants (1b..20 with 12a/12b, + 14b) — over the 20 cap by two (12b's split is the brief's own; 14b added to show m14's test can fail). 1a not run: UNVERIFIED.
## REGRESSIONS FOUND BY THE MUST-HOLD RUN, fixed (each red first)
- test_onepager_fill_and_fit::test_mutation_the_fill_check_goes_red_under_the_old_row_cap RED (`capped() got an unexpected keyword argument 'floor'`) -> frame_lanes calls `fit_rows(pack, avail)` exactly as HEAD when floor/label are None -> `36 passed`.
- test_onepager_layout_rules::test_mutation_without_the_wider_columns_the_long_word_is_broken RED (`159.0 == 108.0`: my `gutters=GUTTERS` / `size=EMERGENCY` defaults bound at IMPORT) -> defaults None, read at call time -> layout_rules+fill_and_fit `72 passed`.
## MUST HOLD (after the fixes)
- record_2_2 22 passed; window 15; date_runs `92 passed, 1 skipped`; page_space 111; progress_layout 99; painters 100; 33 other grep files green (musthold.out); POLARIS² twelve `313 passed in 45.42s`; mypy "no issues in 195"; ruff/format clean; bandit 0; py3.10 ast OK x4.
- test_onepager_deck.py `3 failed, 45 passed in 319.81s` (the three STOP-class oracle conflicts); advisories room_left 22/34/5/31, slide_minimal 0; census `one page 531 byte-equal 526`, five at 5.0; F-1 `five tasks: old label 14.0`.
- test_onepager_deck_layout.py `1 failed, 56 passed` (with record/window): time 3.74 s.
- test_lodestar_schedule_words 4 RED: census keyed by co_qualname — untyped ['reports.onepager._timeline.draw', 'reports.onepager.slides_note', 'reports.onepager_compare._compare', 'reports.onepager_compare._compare.draw'], gone ['reports.onepager.build_layout.draw', 'reports.onepager_compare.build_compare_layout', 'reports.onepager_compare.build_compare_layout.draw'] -> OWNS-CHANGE REQUESTED.
- test_lodestar_pyz 2 red (lockstep) -> REBUILD NEEDED. pdf_export 2 red = HEAD copy too (`2 failed, 40 passed`, pdfdetach env).
## REAL FILES (probes/real.py, data date 2025-06-01; extras WBS / Outline Number / Total Slack / % Complete)
- L1 Handoff 185: 0x K2 (7.00,5.00) 0.27s; 4x K4 (7.00,5.00) 0.68s
- L2 Handoff 186: 0x K3 (7.00,5.00) 0.46s; 4x K4 (7.00,5.00) 0.66s
- L2 CPF 70: 0x K2 (11.67,7.00) 0.21s; 4x K2 (10.83,6.50) 0.34s
- L1 Honeycutt 75: 0x K1 (11.43,5.00); 4x K2 (10.00,6.00) 0.27s
- GA-Pa-14 re-run (R-1): `schedule_cases in this tree: False` / `d2b cases in deck_cases: 1 total 729` / `session RAISED AttributeError 'ScheduleCase' object has no attribute 'files'` / `_items RAISED AttributeError 'ScheduleCase' object has no attribute 'risks'`.
