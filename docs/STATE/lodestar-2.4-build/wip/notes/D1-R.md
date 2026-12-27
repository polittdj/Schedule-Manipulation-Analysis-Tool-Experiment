# D1-R — stage R (reconcile) notes

Agent started 2026-12-02 01:40Z. NO predecessor for stage R: the only "R reconcile + pins" transcript
in agent_tail --list is this agent's own (first step 01:40:26Z). The stage is done from the beginning.
Scratch for this stage: <scratchpad>/build/D1-R/ (logs, probe scripts).

## State found (01:40Z)
- wt-dates: M onepager.py, M onepager_compare.py, M tests/reports/page_space_oracle.py (O's),
  ?? tests/reports/test_onepager_date_run_rules.py (O's), ?? tests/reports/test_onepager_date_runs.py (L's).
- Nothing committed / staged.

## Progress log (newest last)
- 01:41Z notes file created. NEXT: verify PYTHONPATH resolves to wt-dates; read CONTRACT D1 + flags; read D1-O.md / D1-L.md.
- 01:44Z hashes of the stage's inputs (sha256, first 16): onepager.py 70640d3032ff920d, onepager_compare.py
  b99fcaea46bf69ef, test_onepager_date_runs.py 62084b691870a109 (= L's reported final state),
  page_space_oracle.py d1c416315a89e177, test_onepager_date_run_rules.py fbe760ac1e5f12b3 (= O's reported state).
  `PYTHONPATH=wt-dates/src python -c "import schedule_forensics; print(schedule_forensics.__file__)"` -> under wt-dates.
- 01:50Z RUNNING (background, ONE pytest): 25 tests/reports/test_onepager*.py (all but _page_space, _painters_render,
  the two new modules) + 10 non-browser tests/web/test_onepager*.py, switch ON, `--tb=short -rf`
  -> log build/D1-R/on-1.log. NEXT: read each red's traceback, classify (a) pin / (b) defect / (c) painter.
- 01:42:10-01:45:39Z DONE (run by me): existing non-render One-Pager tests, switch ON (25 reports files + 10 web
  files; log build/D1-R/on-1.log): `29 failed, 1221 passed in 206.16s` — 27 in tests/reports + 2 in
  tests/web/test_onepager_surface_uid.py = L's carried list minus the 25 of test_onepager_painters_render.py
  (not run by me: it needs the painters + LibreOffice/poppler; category (c)).
- 01:46Z RUNNING (background chain, sequential, one process at a time; log build/D1-R/step12.log):
  1 pytest page_space + O's twins (ON)  2 probe_oracle ON  3 probe OFF  4 probe pristine  5 compare OFF vs pristine.
  NEXT while it runs: read tracebacks in on-1.log, classify the 29.

## STEP 1 — DONE (run by me 01:45:54-01:48:12Z; log build/D1-R/step12.log)
- `cd wt-dates && PYTHONPATH=wt-dates/src python -u -m pytest tests/reports/test_onepager_page_space.py
  tests/reports/test_onepager_date_run_rules.py -q -p no:cacheprovider` -> `163 passed in 68.60s` (exit 0): O's oracle
  over the WHOLE seeded population laid out by L's code, switch ON, both slides, all 38 fault kinds x 2 + the twins.
- `PYTHONPATH=wt-dates/src python -B build/D1-R/probe_oracle.py wt-dates on build/D1-R/verdict-on.json` (67 s):
  FAULTS none on 648 slides (324 + 324). No layout defect found; no dispute raised by a fault.
  Date-run texts in the model: 6,084 start + 6,084 finish (Timeline), 6,074 + 6,074 (Compare) = 12,158 bars with runs
  (= L's "12,158 of 13,183 bars draw three runs").
- ADVISORIES, 2.2 (pristine, old oracle) -> built switch ON (new oracle), 648 slides (Timeline / Compare):
    link_head_on_text   49 (31 / 18)   -> 30 (17 / 13)      of them on a DATE RUN: 0
    link_tag_on_text    30 (15 / 15)   -> 32 (16 / 16)      of them on a DATE RUN: 5 (1 / 4)
    link_shaft_on_text 477 (226 / 251) -> 517 (268 / 249)   of them behind a DATE RUN: 170 (95 / 75)
    link_tag_on_glyph   19 (7 / 12)    -> 17 (5 / 12)
    label_on_own_glyph 131 (0 / 131)   -> 121 (0 / 121)
    today_line_on_link_tag 2 -> 2;  date_run_near_other_shape 0 (the flag is a FAULT, and there are none)
    total 708 -> 719.  Disclosed, not fixed (flag G3).

## STEP 2 (oracle half) — DONE (run by me 01:48:12-01:50:19Z; same log)
- probe OFF: wt-dates code with `op.DATE_RUNS = False`, wt-dates' oracle (38 kinds): faults none, advisories 708.
- probe PRISTINE: wt-pristine code, wt-pristine's oracle (sha 0e86a8b3f436775b, 26 kinds): faults none, advisories 708.
- `python3 -B build/D1-R/compare_verdicts.py verdict-off.json verdict-pristine.json` -> slides 648 / 648, same idents;
  slides whose faults differ 0, whose advisories differ 0, whose TEXT BOXES differ 0; 73,895 text boxes each; exit 0.
  So with the switch off the new oracle judges L's layouts exactly as the old oracle judges main's, slide by slide.
- (2.2-pins half of step 2: see "SWITCH OFF: the pristine test files" below — pending.)

## STEP 3 — the 29 non-render reds, one by one (IN PROGRESS). Patches are scripts under build/D1-R/patch_*.py
(exact, unique replacements via build/D1-R/patchlib.py — re-runnable only on the unpatched file).
RED CONTROLS (to be run at the end, one pytest each): `src-off` = wt-dates/src with `DATE_RUNS = False` (every
ON-claim must fail there); `src-stuck` = wt-dates/src with place_runs ignoring the switch (every OFF-claim must fail).

### tests/reports/test_onepager_window.py — 4 red -> 15 passed (01:56Z, `pytest tests/reports/test_onepager_window.py`)
- ::test_a_straddling_bar_is_cut_at_the_edge_and_keeps_its_true_dates_in_its_label — (a) PIN MOVED.
  old: label "Straddle right (6/1/27 – 9/1/27)" / "Straddle left (11/1/26 – 3/15/27)".
  new: label "Straddle right" + start "6/1/27" (beside, end-anchored x0-5) + finish "9/1/27" (INSIDE, end-anchored X1-2);
  "Straddle left" + start "11/1/26" (INSIDE, X0+2) + finish "3/15/27" (beside, x1+5); the two 3-pt bars at the
  edges keep 2.2's one label (G2). The old strings are KEPT as the switch-off branch of the same test.
  Derivation: the dates are the old pin's own text (the fixture's dates); x's from the contract's numbers (5 / 2).
- ::test_the_compare_slide_cuts_at_the_edge_and_runs_an_arrow_out_of_the_window — (a) PIN MOVED.
  old: label "Slipped out (4/1/27 – 8/1/27)"; new: "Slipped out" + "4/1/27" beside (x0-5) + "8/1/27" INSIDE (X1-2);
  old string kept under the switch off.
- ::test_a_bar_filling_the_window_carries_its_label_on_the_bar_not_over_the_lane_names — (a) PIN MOVED.
  old: label_x == X0 + 2 (both rows). new: both dates INSIDE (start at X0+2, finish ending X1-2) and the name at
  X0 + 2 + start_w + 4, start_w typed from the advance table (digit 0.600 em, slash 0.383 em, 14 pt: "6/10/26"
  52.724, "5/1/26" 44.324) — hand-derived, equals the layout's 170.724 / 162.324. Old value kept under the switch off.
- ::test_without_a_window_the_slides_are_the_pristine_slides — the four sha256 pins DID NOT MOVE: the test now
  builds the slides with the switch OFF and strips ADDED_2_4 (as L asked). Verified by build/D1-R/digests.py:
  OFF stripped == b2bd02ef… / 457ba689… / 06a38ab1… / 5b9ba075… (all four).
- NEW ::test_with_the_dates_at_the_bar_the_slides_move_only_where_the_ruling_moves_them — the switch-ON slides:
  whole digests ee1fbcb0671f5b4a… (Timeline), 03bb4fb153fc9877… (Compare) — this tree's own, NOT independently
  derivable (a hash) — plus the field-by-field diff OFF -> ON typed and asserted (_MOVED_2_4: Timeline items
  inside/label/label_anchor/label_w/label_x/label_y/row/y, lanes rows/y0/y1, today_gaps; Compare items
  badge_x/label/label_w/label_x) and "no shape moved": Compare's stripped pristine pin holds with the switch ON.

### tests/reports/test_onepager.py — 3 red -> 45 passed (01:53Z)  [patch_onepager.py]
- ::test_labels_carry_the_name_and_both_dates_of_an_activity_one_of_a_milestone — (a) PIN MOVED.
  old: label "Uncrewed Lander Campaign (4/20/27 – 6/20/27)". new: label "Uncrewed Lander Campaign", start_label
  "4/20/27", finish_label "6/20/27"; CDR keeps "CDR (10/2/27)" and no run. Old string kept as the switch-off pin.
- ::test_operator_text_is_escaped_in_the_slide_xml — (a) PIN MOVED. old: a text box reading
  "Task <script>alert(1)</script> & co (9/1/26 – 10/1/26)"; new: the box reads the NAME alone, and the layout
  item carries start "9/1/26" / finish "10/1/26". NOTE FOR THE PAINTER STAGE: this test renders through
  reports/pptx.py; it does not yet assert that the two dates are IN the deck (no painter draws them yet).
- ::test_a_complete_item_carries_a_check_beside_its_shape_on_the_single_slide — (a) PIN MOVED.
  old: "Wide finished bar".inside is True (label inside the bar). new: not inside; start "1/5/27" INSIDE at x0+2
  (the bar begins 9.1 pt from the chart: 121.118 - 5 - 44.324 < 111), finish "9/30/27" beside at x1+5, then the
  check, then the name (finish_x + finish_w <= done_x - done_r; done_x + done_r <= label_x). Hand arithmetic in
  these notes: 44.324 = 4 x 8.4 + 2 x 5.362 at 14 pt. Old inside-label pin kept under the switch off.

### tests/reports/test_onepager_compare.py — 2 red -> green (01:55Z)  [patch_strings.py]
- ::test_a_slip_draws_an_arrow_from_the_prior_finish_to_the_current_finish — (a): "Slips (1/10/27 – 3/31/27)" ->
  "Slips" + ("1/10/27", "3/31/27"); old string kept under the switch off (helper _switched_off).
- ::test_a_type_change_draws_a_diamond_ghost_under_a_bar — (a): "Was a milestone (9/1/27 – 9/30/27)" ->
  "Was a milestone" + ("9/1/27", "9/30/27"); old kept under the switch off.

### tests/reports/test_onepager_layout_rules.py — 2 red -> green (01:55Z)  [patch_strings.py]
- ::test_the_compare_label_shows_the_current_dates_and_a_removed_rows_prior_dates — (a): the four labels ->
  (label, start, finish): Moves ("Moves","1/9/27","2/18/27"); Gate ("Gate (2/23/27)","",""); Added
  ("Added","4/4/27","4/14/27"); Dropped activity ("Dropped activity","3/25/27","4/14/27" — its PRIOR dates,
  beside its ghost). The old dict is kept verbatim under the switch off.
- ::test_mutation_shapes_let_out_of_their_rows_land_on_the_labels_beside_them — (a): the set of fault kinds
  {"label_on_glyph","label_not_by_own_shape"} -> + {"date_run_on_glyph","date_run_nearer_other_shape"} (observed
  67 / 12 with label_on_glyph 27, label_not_by_own_shape 7): a shape let out of its row lands on a date run as on
  a label. Old set kept under the switch off.

### tests/web/test_onepager_surface_uid.py — 2 red -> green (01:55Z)  [patch_strings.py]
- ::test_each_rule_the_page_states_about_unique_ids_is_what_the_program_does — (a): ("Lander Campaign
  (4/20/27 – 6/20/27)", "") -> ("Lander Campaign", "") + start/finish ("4/20/27","6/20/27"). No switch-off branch
  here (the page caches its layout per session) — the old string is pinned under the switch off in test_onepager.py.
- ::test_the_takeaway_lines_describe_the_labels_and_the_matching_as_drawn — (a): same label -> three runs; CDR
  ("CDR (9/25/27)","","").
  FINDING (words, painter stage): the page still says "its name and its start and finish dates" (asserted, still
  true) and page_compare._RULES says "its label carries the item's own dates" — with runs the dates are no longer
  IN the label. Surface text, not mine to edit.

### tests/reports/test_onepager_links_console.py — 2 red -> 35 passed (01:56Z)  [patch_links_console.py]
- ::test_the_router_sees_every_part_of_a_moved_rows_shape_layer and
  ::test_the_timeline_hands_the_router_each_items_edges_and_its_label — (a): an obstacle's names were
  [label, tag]; now [label (unless on rows of its own), tag, start run, finish run]. The runs' extents are typed
  in the test (_date_runs) from the item's fields. Both tests are now parametrized over the switch
  ([dates-at-the-bar], [switch-off]); `dated > 10` when on, `== 0` when off.

### tests/reports/test_onepager_links_resume.py — 3 red -> 29 passed (01:57Z)  [patch_links_resume*.py]
- The module's independent README-route oracle (_painted / _marks) read an item's names as label + tag; it now
  reads a bar's two date runs as names too (as the product hands them to the router). With that:
  ::test_property_every_route_on_a_dense_slide_is_the_readme_route (58 routes off -> 0) and
  ::test_property_a_small_slide_draws_every_link_and_says_nothing (12 slides off -> 0) are green unchanged.
- ::test_mutation_a_label_on_rows_of_its_own_not_handed_over_as_a_name_is_caught — (a): `len(bad) == 2` ->
  parametrized: 1 with the dates at the bar (the slide packs differently; same first link by name), 2 with the
  switch off (the pin as it was). The count is the code's own (not independently derivable).
NEXT: test_onepager_label_drop.py (3), test_onepager_label_ghost.py (8) — witness-dependent.

## RED CONTROLS for the pins moved so far (run by me 01:58Z; logs build/D1-R/red-src-off.log, red-src-stuck.log)
Command: `cd wt-dates && PYTHONPATH=build/D1-R/<tree> python -u -m pytest <the 7 edited files> -q -p no:cacheprovider`.
- `src-off` (wt-dates/src with `DATE_RUNS = False`; the ON claims are false there): `13 failed, 215 passed` — RED:
  test_onepager.py ×3 (labels…, operator_text…, complete_item…), test_onepager_compare.py ×2, test_onepager_layout_rules.py
  ×2, test_onepager_window.py ×4 (straddling, NEW with_the_dates_at_the_bar…, compare cut, bar filling),
  tests/web/test_onepager_surface_uid.py ×2.
- `src-stuck` (place_runs ignores the switch; the OFF claims are false there): `14 failed, 214 passed` — RED:
  test_onepager.py ×2, _compare ×2, _layout_rules ×2, _links_console ×2 [switch-off], _links_resume ×1 [switch-off],
  _window ×5 (incl. test_without_a_window_the_slides_are_the_pristine_slides and the new test).
- STILL OWED a red (their ON case sets the switch explicitly): _links_console [dates-at-the-bar] ×2, _links_resume
  mutation [dates-at-the-bar], and the two _links_resume property tests whose replica moved -> controls
  `src-stuck-off` (place_runs always None) and `src-nonames` (date runs not handed to the routers), trees built
  under build/D1-R/, to run after L's module.
- 01:59Z RUNNING (background): L's whole module, pristine + 3.10 -> build/D1-R/L-module.log

## STEP 5 (L's proofs) — the module RE-RUN BY ME 01:58:59-02:02:06Z (log build/D1-R/L-module.log)
`cd wt-dates && LODESTAR_PRISTINE_SRC=wt-pristine/src LODESTAR_PYTHON310=/root/.local/bin/python3.10
PYTHONPATH=wt-dates/src python -u -m pytest tests/reports/test_onepager_date_runs.py -q -p no:cacheprovider -rs`
-> `77 passed in 186.65s`, exit 0, no skip — this includes test_switch_off_is_the_pristine_checkout (the 648 slides,
switch off, key for key against the pristine checkout), the pinned switch-off population digest, the switch-on
no-break / branch-census population tests and the real-3.10 test. L's files were byte-identical to L's return
(hashes above) when this ran; my edits touch only OTHER test files.
CARRIED, NOT RE-RUN: L's 43 fast mutants + 8 population mutants + checker mutants (D1-L.md "CLOSER'S RE-RUN LOG",
"RE-RUN LOG"), the 3.10/3.11/3.12 648-slide replay, and every STEP-1 measurement (D1-measure.md "Final numbers";
D1-L.md "MEASUREMENTS RE-RUN") — except the two my probe reproduces: 12,158 bars draw runs (6,084 + 6,074), and
the oracle's 0 faults.

- 02:03Z RUNNING (background chain -> build/D1-R/chain2.log): red controls src-stuck-off / src-nonames on the two
  links files; record_roundtrip.py (step 4); the record/export test files under ON; witness.py (which seeded slides
  still witness each label mutation with the dates at the bar).
  NEXT: label_drop (3 red) + label_ghost (8 red) — witness-dependent; then OFF with the pristine test files; ruff.

### RED CONTROLS, second batch (run by me 02:03Z; build/D1-R/chain2.log) — the three "still owed" above are settled
- `src-stuck-off` (place_runs always answers None) on the two links files: `3 failed, 61 passed` — RED:
  _links_console ×2 [dates-at-the-bar], _links_resume mutation [dates-at-the-bar].
- `src-nonames` (the routers are NOT handed the date runs) on the same: `5 failed, 59 passed` — RED: _links_console ×2
  [dates-at-the-bar], _links_resume ::test_property_every_route_on_a_dense_slide_is_the_readme_route,
  ::test_property_a_small_slide_draws_every_link_and_says_nothing, the mutation [dates-at-the-bar].
  So the replica's date-run names have teeth: without the product handing them over, the README route is not the route.

### tests/reports/test_onepager_label_drop.py — 3 red -> green (02:10Z)  [patch_drop.py]   WITNESS-DEPENDENT
Tool: build/D1-R/witness.py (203 s; build/D1-R/witness.json) — with the dates at the bar 293 of 648 slides still set a
label on rows of its own (57 Timeline, 236 Compare); per slide: the faults under each label mutation.
- ::test_nothing_is_packed_differently[compare-0] — (a) WITNESS MOVED: compare-0 (rows 80.5 pt) sets no such label
  any more -> ("compare", 47) (rows 104.125 pt, one label, it rises); compare-0 kept as [compare-0-False] (switch off).
- ::test_mutation_a_label_pulled_onto_its_rows_shapes_is_named — (a): witness compare-0 -> compare-47; allowed
  classes {label_row_shared, label_on_glyph, text_on_text} + date_run_on_text (timeline-33 with the dates at the bar:
  date_run_on_text 2, label_on_glyph 1, text_on_text 1, label_row_shared 1). Old pair + old set kept under the switch off.
- ::test_mutation_without_the_pitch_cap_a_label_leaves_its_rows — (a) WITNESS MOVED: compare-305 (uncapped drop ->
  no fault with the dates at the bar) -> compare-68 (at capacity, rows 3.6 pt, 26 left off: label_row_shared 1);
  compare-305 kept under the switch off.
- ::test_the_slides_this_module_names_are_what_it_says — added: compare-47 is what the note says; compare-0 has none.

### tests/reports/test_onepager_label_ghost.py — 8 red -> 32 passed (02:13Z)  [patch_ghost_1..4.py]   WITNESS-DEPENDENT
- ::test_review_f2_short_one_stands_beside_its_own_diamond_on_its_own_row — (a) PIN MOVED: item E's label on rows of
  its own: old `_box(e)[1] == x1 - 1` (605.75-pt one-string label held to the chart's edge); new: begins exactly under
  the bar's left end (`_box(e)[0] == e.x0`: 226.61 + 472.78 = 699.39 < 820), both dates INSIDE the bar. Old kept (off).
- ::test_review_f2_a_row_that_holds_a_label_holds_no_shape — (a) WITNESSES MOVED: [timeline-031], [timeline-081]
  (no label on rows of its own any more) -> [timeline-267], [compare-001], [compare-013] — the slides on which the old
  first-fit still packs a shape onto a label's row. TEETH SHOWN (script in my 02:13Z step): with take_row = the old
  first-fit each of the three shares a row (RED: (2,1) / (1,1),(2,1) / (1,1)), as built none; same for the three
  old ones on the switch-off layout, kept as [timeline-031@2.2], [timeline-081@2.2], [compare-008@2.2].
- ::test_mutation_label_rows_not_remembered_are_named_by_the_oracle — (a) WITNESSES MOVED: [timeline-081],
  [compare-008] -> [timeline-267] (the ONE Timeline slide of 324 that names it now), [compare-001]; [compare-013]
  stays; the three old kept @2.2. (98 slides name it with the dates at the bar.)
- ::test_mutation_on_roomy_rows_the_old_first_fit_is_named_with_the_label_a_pitch_under — SCOPED to the switch-off
  layout (timeline-031). NO SWITCH-ON WITNESS EXISTS on the population (build/D1-R/witness2.py: on the 16 roomiest
  Timeline slides with such a label, first-fit alone is clean and a pitch under adds only label_far_under_shape).
  UNVERIFIED for the ON path: "the two old rules together" — each is held alone by its own mutation twin.
- ::test_mutation_a_diamond_packed_at_its_nominal_size_is_named_by_the_oracle — (a) WITNESS MOVED: compare-215 ->
  a BUILT family (the Timeline twin's list compared with itself, days 204-228; day 216 is the one of days 100-519
  that names it: 'Before' 2.9 pt from the diamond, 3.0 from its own shape — build/D1-R/witness3.py). No slide of the
  324 shows the mutation with the dates at the bar (witness.py: nominal 0). compare-215 kept under the switch off.
- ::test_mutation_a_diamond_packed_at_its_nominal_size_is_named_on_the_timeline_too — (a) FAMILY MOVED: days 255-279
  -> 172-196 (day 184, the one of days 150-519); the label named is 'Before' (was 'Before (…'). Old family kept [switch-off].
RED CONTROLS on these two files (02:11Z; build/D1-R/red-labels.log): src-off `4 failed, 53 passed`; src-stuck
`11 failed, 46 passed` (every @2.2 / switch-off case but [compare-008@2.2] of the rows test and [compare-013@2.2],
which hold on both layouts); src-stuck-off `6 failed, 51 passed`.

## STEP 4 — the record, the alt text, the tables: DONE (02:11Z; build/D1-R/record_roundtrip.py)
BY READING: reports/pptx.py:1309-1314 (Timeline) / 1568-1571 / 1623-1626 (Compare) write an item shape's alt-text
record from p.start / p.finish (p.prior_* / p.current_*), never from the label; session_payload._list_record writes
the lists' own rows; onepager_tableset / compare_tableset read it.start / it.finish (r.prior_* / r.current_*).
The only reader of `label` outside the two layout modules is the painter (pptx.py:944).
BY RUNNING (switch ON, in memory): 18 seeded slides (9 Timeline, 9 Compare), 451 bars — 403 with runs (89 runs
inside), 48 drawn as 2.2 — every run text == m/d/yy of the item's own date; 451 alt-text records carry BOTH ISO
dates; 451 table rows carry both; 54 export -> restore round trips (pptx / pdf / xlsx) give back the SAME slide,
every field. PROBLEMS: 0, exit 0.
ALSO (02:03Z): tests/reports/test_pptx_roundtrip.py, test_session_payload.py, test_session_payload_uid.py,
test_exports.py, test_pdf_export.py, test_xlsx_read_numbered.py under ON: `3 failed, 148 passed` — the two known
pdfdetach reds + ONE NEW, PAINTER-DEPENDENT (not in L's list — L ran test_onepager*.py only):
tests/reports/test_pdf_export.py::test_the_timeline_pdf_paints_every_item_lane_and_legend_entry — its line
`assert any("–" in p.label for p in layout.items)` (an en-dash label IS on the slide, so the PDF writer's
octal-escape path is exercised) is false now: no label carries an en dash. LEFT for the painter stage.

- 02:14Z RUNNING (background): the PRISTINE checkout's unedited test files against build/D1-R/src-off
  -> build/D1-R/off-pristine-tests.log. NEXT: ruff / format on the edited test files; final ON run; return.

## STEP 2 (the 2.2-pins half) — DONE (run by me 02:13:20-02:17:56Z; build/D1-R/off-pristine-tests.log)
`cd wt-pristine && PYTHONPATH=build/D1-R/src-off python -u -m pytest <43 files> -q -p no:cacheprovider` — the PRISTINE
checkout's own UNEDITED test files (all 27 tests/reports/test_onepager*.py incl. test_onepager_painters_render.py
through LibreOffice / poppler, the 10 non-browser tests/web/test_onepager*.py, test_pptx_roundtrip, test_session_payload,
test_session_payload_uid, test_exports, test_pdf_export, test_xlsx_read_numbered; pristine's oracle) against the
WORKTREE's product code with `DATE_RUNS = False` (src-off differs from wt-dates/src in that one line):
`3 failed, 1518 passed in 273.97s` — the three:
  tests/reports/test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides (it digests the WHOLE
    JSON, which carries ten more keys; in the worktree's edited file the test strips ADDED_2_4 and its four pins hold),
  tests/reports/test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and
  ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants (the two known container reds, red on main too).
So with the switch off every 2.2 pin judges as on main — painters and renders included.

- 02:16Z tests/reports/test_onepager.py::test_operator_text_is_escaped_in_the_slide_xml: the old one-string text box
  is now ALSO kept as the switch-off pin (patch_onepager_2.py). ruff check / ruff format --check on the 9 edited test
  files: All checks passed / already formatted (02:14Z, 02:16Z).
- 02:18Z RUNNING (background chain -> build/D1-R/chain3.log): A record_roundtrip.py against src-recmut (its RED
  control); B the FINAL switch-on run of every non-render file; C test_onepager_painters_render.py under ON (to say
  what each painter-dependent red needs); D probe_oracle.py with DATE_AIR = 0.0 in memory (what the oracle says of
  the contract's letter).

## FINAL STATE OF THE WORKTREE (02:22Z) — run by me
- A (02:18Z) RED CONTROL of the step-4 script: `PYTHONPATH=build/D1-R/src-recmut python -B build/D1-R/record_roundtrip.py`
  (a scratch tree whose Timeline deck writes the START as an item's finish in the alt text and whose outside finish
  run reads the START date) -> exit 1, problems named by kind: 'alt text' (finish 2026-12-01 for an item that finishes
  2027-04-30) and 'runs' ('10/27/26','10/27/26' for 2026-10-27 .. 2027-02-04). On the real tree: PROBLEMS 0, exit 0.
- B (02:18:33-02:22:00Z) FINAL, SWITCH ON, one pytest: the 25 non-render tests/reports/test_onepager*.py + the 10
  non-browser tests/web/test_onepager*.py + test_pptx_roundtrip / test_session_payload / test_session_payload_uid /
  test_exports / test_pdf_export / test_xlsx_read_numbered -> `3 failed, 1410 passed in 205.51s`. The three:
  test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and
  ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants (known, red on main), and
  ::test_the_timeline_pdf_paints_every_item_lane_and_legend_entry (PAINTER-DEPENDENT, left).
  (Was `29 failed, 1221 passed` on the 35 One-Pager files at 01:45Z; they are now 1262 tests, all green.)
- Still green and unchanged since they ran: tests/reports/test_onepager_page_space.py + test_onepager_date_run_rules.py
  (163 passed, 01:47Z) and tests/reports/test_onepager_date_runs.py (77 passed, 02:02Z) — no src file, no oracle file and
  none of those three test files was touched after those runs (hashes below).
- sha256 (first 16) at 02:21Z — UNTOUCHED by me: onepager.py 70640d3032ff920d, onepager_compare.py b99fcaea46bf69ef,
  page_space_oracle.py d1c416315a89e177, test_onepager_date_run_rules.py fbe760ac1e5f12b3, test_onepager_date_runs.py
  62084b691870a109. EDITED by me: test_onepager.py 50a00fe00a2fba00, test_onepager_compare.py 50ecb6715a0e8135,
  test_onepager_label_drop.py 2418a96264c5143a, test_onepager_label_ghost.py ec7cc4c012a8e8de,
  test_onepager_layout_rules.py af3c7fef76a8ee2d, test_onepager_links_console.py 32043cbb9500f849,
  test_onepager_links_resume.py 98d90d80cf42bb0e, test_onepager_window.py 1954c6c379b12ef5,
  tests/web/test_onepager_surface_uid.py 707e483d9c5b07d2.
- NO src file edited by stage R (no layout defect found). Nothing committed, staged or stashed.
- C (painters_render under ON) and D (probe, DATE_AIR = 0.0) RUNNING; results below when they land.

## C — the PAINTER-DEPENDENT reds, run by me under ON (02:22:00Z; build/D1-R/chain3.log)
`pytest tests/reports/test_onepager_painters_render.py` -> `25 failed, 8 passed in 13.64s` (= L's carried 25):
- ::test_the_pdf_as_poppler_reads_it_keeps_the_page[compare|timeline - operator|long-lanes|dense|wrapped] (8) and
  ::test_the_deck_as_libreoffice_renders_it_keeps_the_page[the same 8] — line 205,
  `len(painted.placed) == len(oracle.text_boxes(layout))` (e.g. 182 == 292, 54 == 60): the model holds the date-run
  texts, no exporter paints them. NEEDS: reports/pptx.py and reports/pdf.py draw the two runs where the layout put
  them (start_x / start_anchor / start_w / start_inside, finish_*), and page_space_painters maps them to the roles
  `start-date` / `finish-date` (listed BEFORE the label's class — O's F3b).
- ::test_a_long_source_line_is_rendered_beside_the_read_me — line 342, "in the model, not found in the PDF:
  start-date:0 '4/20/27'" (4 such). NEEDS the PDF painter, as above.
- ::test_a_label_on_rows_of_its_own_is_rendered_just_under_its_shape[compare-pdf|compare-pptx|timeline-pdf|timeline-pptx]
  and ::test_mutation_a_label_left_a_row_pitch_under_is_named_by_the_pixels[the same 4] — line 262,
  `(p,) = (q for q in lay.items if q.lines and not q.milestone)` unpacks NOTHING: the module's witnesses
  `UNDER = {"compare": 0, "timeline": 31}` set no label on rows of their own with the dates at the bar. NEEDS a new
  witness each ("a roomy slide, rows > 55 pt, 14-pt labels, exactly ONE one-line label on rows of its own under a BAR")
  and then the painters. Candidates on the population (witness.json): Timeline — timeline-111 (rows 67.083 pt) is the
  ONLY one; Compare — NONE (a pair has to be built, or the two old slides kept as switch-off renders).
Outside that file, also painter-dependent and LEFT RED:
- tests/reports/test_pdf_export.py::test_the_timeline_pdf_paints_every_item_lane_and_legend_entry — line 649,
  `assert any("–" in p.label for p in layout.items)`: no label carries an en dash any more, so the PDF writer's
  octal-escape path (`\226`) is no longer exercised by this slide. NEEDS: the PDF painter's date runs asserted in the
  stream, and the en-dash precondition re-homed (a bar that takes G2's fallback, or the switch-off slide).
NOT RUN in this stage (no browser, by the brief) — PREDICTED red by O's F3a, UNVERIFIED: tests/lodestar/
test_lodestar_page_space_browser.py, tests/web/test_onepager_page_space_browser.py and the other *_browser.py files;
tests/reports/test_pptx_libreoffice_interop.py not run either. tests/lodestar/test_lodestar_pyz.py: the two lockstep
reds are L's carried result (expected until the lead rebuilds the archive), not re-run by me.
NOTE: tests/reports/test_onepager_painters.py (61 tests) is GREEN under ON although no painter draws a run — it cannot
see a missing date run; the painter stage must give it eyes.

## D — the contract's letter against O's rule (02:22:15Z; probe_oracle.py ... air0; verdict-air0.json)
With `op.DATE_AIR = 0.0` set in memory (D1's "an item's extent is everything it draws; first-fit unchanged") the oracle
names 2 FAULTS on 2 of 648 slides, both `date_run_nearer_other_shape`:
  timeline-095-dense: item:62's finish date '2/7/27' is 4.7 pt from the diamond of item:65, 5.0 pt from its own bar;
  compare-300-long-lanes+dense+long-tasks+renames: item:46's start date '3/29/27' is 4.2 pt from the GHOST of item:43.
With L's DATE_AIR = 2.0 (as built): 0 faults. So D1's packing sentence and D1's "an outside run beside its OWN shape"
cannot both hold as written: L's 2-pt air is what reconciles them. DISPUTE FOR THE LEAD (not mine to settle): keep the
air (cost, carried from L: +15 rows, +1 EMERGENCY slide, +1 row left off), or keep the letter and demote the rule
(`DATE_NEARER_OTHER_SHAPE_IS_FAULT = False`: two advisories). The layout stays as built.

## The hand-built WINDOWED slides under the oracle (02:24Z; the population sets no window)
Timeline window (two bars cut: 6 run texts, 2 inside), Compare window (8 run texts, 2 inside), Compare with two bars
filling the window (4 run texts, all inside): FAULTS none on each; one advisory label_on_own_glyph on the third.

## STAGE R — WHOLE (02:25Z): DONE. Nothing in progress. Next step is the lead's (take the diff of the 9 test files).
