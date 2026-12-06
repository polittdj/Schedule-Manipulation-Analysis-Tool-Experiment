# D1b-P1 — PowerPoint + PDF painters for the date runs (notes, written as I go)

Agent label: "D1b-P1 pptx + pdf" (wf_fe65e557-4c1). Started 2026-12-02 02:48Z. No predecessor (notes file absent;
the only transcript with this label is my own). Container booted ~02:42Z (uptime 7 min at 02:49Z): a THIRD restart.
Scratch: <scratchpad>/build/D1b-P1/ (probes, logs). S below = the scratchpad.

Worktree: S/wt-dates (branch wip/dates-2-4). PYTHONPATH=S/wt-dates/src for every python (checked 02:49Z:
schedule_forensics.__file__ -> S/wt-dates/src/schedule_forensics/__init__.py). pptx.py / pdf.py byte-identical to
wt-pristine at start (`diff -rq` names only onepager.py, onepager_compare.py).
Parallel: D1b-P2 (JS + colours) works in THE SAME worktree; no peer messaging reachable (ListAgents: none).

## Read (QC-2), 02:49-03:05Z
CONTRACT.md, STAGE-RULES.md, D1-R.md, D1-L.md, D1-O.md, D1-measure.md, D1-V.md (V1 only so far); the layout diff
(onepager.py, onepager_compare.py); the oracle diff; pptx.py (all 1750), pdf.py (all 1332), page_space_painters.py
(all 619), test_onepager_painters.py (all 1153), test_onepager_painters_render.py (all 433), test_pdf_export.py (all
982); test_pptx_roundtrip / test_pptx_libreoffice_interop (the shape-name pins only); pptx_read.py (reads alt text
by prefix only: a run's text box carries no descr -> the reader is untouched).

## G9 MEASURED (02:58Z, python, WCAG 2 relative luminance, 0.04045 threshold) — print palette, ink 1C2330 vs white
  2E5C9A white 6.745 ink 2.337 -> white | C55A11 white 4.335 ink 3.636 -> white **4.335 < 4.5**
  3A7D44 white 5.004 ink 3.150 -> white | 7B3F9E white 6.892 ink 2.287 -> white
  B8860B white 3.254 ink 4.843 -> INK   | 1F8A8A white 4.150 ink 3.798 -> white **4.150 < 4.5**
  A0334F white 6.816 ink 2.312 -> white | 556B2F white 5.948 ink 2.650 -> white
  4A6FA5 white 5.112 ink 3.083 -> white | 8C6D46 white 4.783 ink 3.295 -> white
  => TWO HUES REACH 4.5:1 WITH NEITHER INK (C55A11 orange, 1F8A8A teal). REPORTED, not accepted (finding F1).
     (pure black would give 4.84 / 5.06 — not "the view's dark label ink"; the lead's call.)

## PLAN (QC-3: assumptions listed, each attacked before the first product edit)
P-a page_space_painters: LODESTAR_ROLES += lss-start-date / lss-finish-date, POLARIS_ROLES += op-start-date /
    op-finish-date (role values oracle.START_ROLE / FINISH_ROLE), each BEFORE the label class (O's F3b). The JS stage
    must use these class names (written in the module so D1b-P2 sees them).
P-b pptx.py: `contrast_ratio`, `contrast_ink(fill)` (G9: higher of _INK / white), `date_run_blocks(lay, p)` (the run's
    cell: x = run_x - run_w for anchor end (align r), run_x for start (align l); centred on p.y in the row's cell as a
    one-line label); `_dates()` paints "Start date: name" / "Finish date: name" text boxes after the label: outside
    -> _INK, regular, glow (as an outside label); inside -> contrast ink, bold, no glow (as an inside label).
P-c pdf.py: the same boxes (imported from pptx), the same inks, marks "% Start date: name" / "% Finish date: name".
P-d inside NAME label: NOT changed (brief's rule is for runs; contract G9's letter says every inside text) -> finding.
ASSUMPTIONS to attack: A1 run fields fully fix the box; A2 centred cell -> model baseline (render tests); A3 reserved
widths hold Helvetica / Helvetica-Bold (no squeeze) and Carlito; A4 switch OFF -> painters emit main's bytes (whole
population, both exporters, vs wt-pristine); A5 poppler finds each run as its own word near its model position; A6
the oracle's 0.1-pt date tolerance holds on measured boxes (PDF and LibreOffice); A7 G9 = higher of _INK / white;
A8 alt-text records keep both dates; A9 timeline-111 qualifies as the rows-of-its-own witness; A10 a hand-made Compare
pair can; A11 interop tests unaffected.

## Status
- [done] step 0 read; G9 measured.
- [in progress] step 1: attack the assumptions on the pristine painters (probes under S/build/D1b-P1/).

## Next exact step
- probe A9/A10 (witnesses), A3 (widths), then P-a role maps (+ its red/green), then P-b/P-c.

## Progress log (newest last; every line run by me)
- 03:07Z A9/A10 witnesses (build/D1b-P1/witness_under.py over R's witness.json, switch ON): timeline-111 QUALIFIES
  (row_h 67.083, 14 pt, ONE non-milestone item on rows of its own, one line, strip 227.67, label_x == bar x0 433.37,
  both runs OUTSIDE). compare-191 has one such item (row_h 68.25, strip 99.42) BUT its label begins at 270.74, 434 pt
  LEFT of its bar (its first letters are NOT under the bar, the docstring's condition) and its finish run is INSIDE
  the bar across the pixel strip's middle column -> not a witness. compare-209: 2 such items. => Compare witness must
  be HAND-MADE (brief).
- 03:10Z A3 (build/D1b-P1/widths.py, 61 s, whole population, switch ON): 24,316 runs (= 2 x 12,158); anchors exactly
  start/out->end 11,332, finish/out->start 10,436, finish/in->end 1,722, start/in->start 826; least slack (reserved
  width - the PDF face's width: Helvetica outside, Helvetica-Bold inside) 1.312 pt; 0 overflow; 0 inside runs
  outside their bar. SURVIVED (PDF faces). Carlito: left to the render tests.
- 03:14Z subjects' coverage (build/D1b-P1/coverage.py): every (side, anchor, inside) on the two slides; compare-dense
  has 3 inside runs on the amber B8860B (the one hue whose G9 ink is the label ink); population: all 10 hues carry
  inside runs (compare by slide 12, timeline by slide 50).
- 03:16Z P-a: NEW test test_onepager_painters.py::test_the_dom_role_maps_read_a_bars_date_runs_by_their_own_classes
  (4 cases; classes stated in the test, _DOM_CLASSES). RED (4 failed: "('label', 3): painted '4/20/27', the model has
  'CDR (9/25/27)'" - a run carrying the label class took a label's ordinal). page_space_painters edited (date classes
  before the label's, roles from oracle.START_ROLE / FINISH_ROLE) -> GREEN 4 passed. MUTANTS (build/D1b-P1/
  mut_roles.py): dates listed AFTER the label class -> RED x4; dates absent -> RED x4.
  CLASS NAMES FOR THE JS STAGE (D1b-P2): lss-start-date / lss-finish-date ; op-start-date / op-finish-date.
- 03:22Z NEW painter tests appended (test_onepager_painters.py, section "the date runs in the two exports"):
  _run_problems + test_both_exporters_paint_each_date_run_in_the_cell_the_layout_reserved (8), _subjects_paint_every_
  kind (pin), _an_inside_text_takes_the_higher_contrast... (G9), _two_print_hues_reach_4_5_to_1_with_neither_ink...
  (the shortfall NAMED), _every_date_run_of_the_population_is_painted_once... (2, heavy). RED on the unchanged
  painters: 10 failed (8 cells: "4 run(s) placed, 0 in the deck, 0 in the PDF"; 2 G9: no pp.contrast_ink), 5 passed
  (4 role maps + the subjects pin, which reads the layout only). Population test not yet run red (heavy; next).
- 03:27Z P-b / P-c BUILT. pptx.py: _luminance, contrast_ratio, contrast_ink (G9: _INK if its ratio > white's, else
  white), date_run_blocks (the run's cell), _dates (painted after the label, before a Compare tag; names "Start date:
  <name>" / "Finish date: <name>"; outside: _INK, regular, glow; inside: contrast_ink(hue), bold, no glow); module
  docstring paragraph. pdf.py: imports contrast_ink / date_run_blocks, _dates (marks "% Start date: <name>"), same
  inks / faces / halo; docstring paragraph.
- 03:28Z GREEN: the 15 new non-population tests (8 cells, subjects pin, 2 G9, 4 role maps) -> 15 passed (1.90 s).
  (one TEST bug fixed first: my helper unpacked _blocks() instead of _block() - a test error, not a product one.)
- 03:30Z 3 MUTATION TWINS added (all pass = the mutant is named): anchors ignored (every run begun at its x) -> named
  by "cell" (deck) / "x" (pdf) on each end-anchored run and on no start-anchored one; white inside every bar -> named
  "ink" on exactly the 3 amber inside runs of compare-dense, both files; an inside run set regular + haloed -> named
  "bold" / "halo" (deck), "halo" + "face"|"x" (pdf) on the 3 inside runs of compare-long-lanes.
- 03:31Z RED CONTROL tree build/D1b-P1/src-orig (= wt-dates/src with pptx.py / pdf.py byte-equal to wt-pristine's):
  the 20 new tests -> 15 failed, 5 passed (75 s; log build/D1b-P1/red-orig.log): the 8 cells, 2 G9, BOTH population
  cases ("308 ... compare-0: 4 placed, 0 deck, 0 pdf"; timeline 305), the 3 mutation twins; passed = 4 role maps (test
  helper, not painter) + the subjects pin (layout only).
- 03:33Z GREEN population (worktree): test_every_date_run_of_the_population_is_painted_once_where_the_layout_put_it
  [compare] + [timeline] -> 2 passed in 77.25 s: 12,148 + 12,168 = 24,316 runs, each once, in order, its text, its
  cell, in the deck AND the PDF.
- 03:40Z SWITCH OFF == MAIN, WHOLE POPULATION (build/D1b-P1/switch_off.py + cmp_digests.py): pristine checkout (76 s)
  vs worktree with DATE_RUNS=False (80 s): 648 slides x 4 files (deck, deck+record, pdf, pdf+payload): 0 files differ.
  CONTROL: worktree switch ON vs pristine: 2,452 files differ on 613 slides (= 613 x 4; the 35 others carry no run,
  matching V1's "35 identical"). Comparator has teeth.
- 03:43Z NEW test test_with_the_dates_in_the_label_both_exports_are_mains_bytes (8): sha256[:16] of deck + PDF of the
  8 subjects pinned FROM THE PRISTINE CHECKOUT (build/D1b-P1/subject_digests.py run in wt-pristine; the worktree with
  DATE_RUNS=False prints the same 16), and with the switch ON every digest must differ -> 8 passed. MUTANTS
  (build/D1b-P1/mut_switch_off.py): an empty run box for every item -> RED 8/8; G9 applied to the inside NAME label
  unswitched (deck) -> RED 1/8 (compare-long-lanes: an inside name on amber) - i.e. G9-for-names would break
  "switch OFF = main" unless gated on the switch (finding F2).
NEXT: test_pdf_export.py (en-dash precondition + runs), then test_onepager_painters_render.py (witnesses), the alt-text
record test, statics, the test files once, interop once, 3.10 import.
- 03:50Z test_pdf_export.py: ::test_the_timeline_pdf_paints_every_item_lane_and_legend_entry PIN MOVED (line 649,
  `assert any("–" in p.label ...)`): now every bar of the twin draws both runs, each found under its own mark
  "% Start date: <name>" / "% Finish date: <name>" with its "(m/d/yy) Tj"; the OLD precondition KEPT on the switch-off
  slide of the same twin (monkeypatched DATE_RUNS=False, rebuilt): its labels carry the en dash, written "\226", and no
  run mark. Helper _label_literal (the old inline literal builder, unchanged). NEW
  ::test_poppler_reads_each_date_run_where_the_layout_put_it (timeline twin + compare fixture: each run ONE poppler
  word with its text, xMax (end) / xMin (start) within 0.01 pt of the run's x, its box spanning the bar's row).
  GREEN in the worktree (2 passed); RED against src-orig (2 failed: "subsection not found" - no run mark;
  "('t', '4/20/27', 572.61, 'end', 143.02) ... 0 == 1").
NEXT: hand-made Compare witness for the rows-of-its-own render tests (probe), then test_onepager_painters_render.py.
- 03:55Z RENDER FILE, first run with the new painters (build/D1b-P1/render-1.log): 11 failed, 22 passed in 15 s:
  ALL 8 PDF page cases GREEN; 6 of 8 deck cases GREEN; RED: deck [compare-operator], deck [timeline-long-lanes] and the
  read-me line (compare-operator deck) - each by the oracle's date rules on LibreOffice's render: "finish-date '6/20/27'
  ... 2.16 pt inside its right end, not 2", "start-date '7/2/27' ... 5.18 pt left of it, not 5" (DATE_TOL 0.1); and
  the 8 rows-of-its-own cases (witnesses, as R said).
- 03:58Z A6 MEASURED (build/D1b-P1/lo_rounding.py, the 8 deck subjects through LibreOffice 24.2 + poppler):
  PDF export: every run's anchored edge within 0.002 pt (122 end / 130 start). LibreOffice's render of the DECK:
  start-anchored (left-aligned) runs -0.042..+0.014 pt; END-anchored (right-aligned) runs -0.066..+0.194 pt, 6 of 122
  beyond 0.1 (max 0.194, '3/19/28'); end-anchored LABELS of the same renders (2.2's, unjudged that tightly):
  -0.354..+0.739 pt, ~0.003 pt per glyph. => LibreOffice's right alignment drifts with the text's length; the deck's
  own box is exact (the cell test: 0.002 pt). A6 FELL for LibreOffice's right-aligned text (O's DATE_TOL 0.1 was an
  estimate "a painter proof settles": settled, 0.194 measured). Direction: the drift puts the date FURTHER from the
  bar / further inside it (positive), never nearer by more than 0.066.
- 04:05Z render file: rows-of-its-own restructured: UNDER now keyed (kind, switch): dates-at-the-bar -> compare
  "hand" (UNDER_PAIR: 6 rows, 3 lanes, one list loaded as prior AND current, today 4/19/27; probe
  build/D1b-P1/hand_compare.py: row_h 80.5, 14 pt, ONE own label, label_x == bar x0 348.98, strip 223.33, both runs
  outside, oracle faults []) and timeline 111; switch-off -> the OLD witnesses compare 0 / timeline 31 (kept, as 2.2's
  slide). _under() builds a FRESH session with DATE_RUNS set first (V1's cache hazard). Both pixel tests and their
  mutation twin parametrized over the switch (16 + 16... 8 + 8). NEW cheap pin
  ::test_the_witnesses_of_a_label_on_rows_of_its_own_are_what_this_module_says (4): green.
- 04:08Z NEW test_onepager_painters.py::test_a_bars_record_keeps_both_its_dates_when_they_are_runs (4: compare /
  timeline x operator / dense): every bar with runs (label == name) has an alt-text record with BOTH ISO dates equal to
  the dates its runs state (current; prior for a REMOVED row), and read_pptx reads them back. GREEN (verification of
  R's reading: records are written from p.start / p.finish, never the label). TEETH: ::test_mutation_a_record_written_
  from_the_label_loses_the_dates_and_is_named (records with start/finish None -> the check names "Uncrewed Lander
  Campaign") passes.
- 04:00Z RUNNING (background): build/D1b-P1/lo_drift_sample.py 6 (every 6th slide of each kind through LibreOffice)
  -> build/D1b-P1/lo-drift-6.log, to bound LibreOffice's right-alignment drift before choosing the render test's
  tolerance for the DECK.
- 04:12Z A6 WIDER SAMPLE (build/D1b-P1/lo_drift_sample.py 6 -> lo-drift-6.log; every 6th slide of each kind, 108
  slides, 93 s): END-anchored runs as LibreOffice 24.2 renders the deck: 2,961 runs, min -0.135, p50 +0.049, p99
  +0.188, MAX +0.261 pt (compare-168, 3.57-pt labels); beyond 0.1: 284 (9.6 %), beyond 0.2: 20, beyond 0.25: 10.
  START-anchored: 2,617 runs, -0.043..+0.014 (none beyond 0.1). => the deck render is judged with LO_DATE_TOL = 0.3 pt
  (the sample's worst rounded up; PDF and the deck's XML stay at 0.1 / measured 0.002). FINDING F3 for the lead
  (oracle DATE_TOL's own doc assumed 0.028 pt for LibreOffice).
- 04:16Z render file: LO_DATE_TOL = 0.3 applied (monkeypatch oracle.DATE_TOL) ONLY to the judgement of LibreOffice's
  render of the deck (the 8 deck page cases + the read-me line's _long_footer_report); NEW twin
  ::test_mutation_a_deck_run_half_a_point_from_its_place_is_named_by_the_render (every run cell +0.5 pt -> the 4 runs
  of compare-operator named, date_run_not_beside_bar / date_run_outside_bar, with LO_DATE_TOL in force).
  WHOLE FILE GREEN: 46 passed in 18.70 s (build/D1b-P1/render-2.log).
  RED CONTROLS: against src-orig (main's painters): 18 failed, 28 passed (render-red-orig.log) - the 8 PDF + 8 deck page
  cases, the read-me line, the new twin; the rows-of-its-own cases PASS there (they measure the NAME under its bar,
  which main's painters draw too: their red was the WITNESS). Old witnesses under the switch ON
  (build/D1b-P1/old_witness_red.py): compare 0 RED, timeline 31 RED ("not enough values to unpack (expected 1, got 0)").
NEXT: review the product diff; ruff / format / mypy / bandit; each owned test file once; interop once; 3.10 import.
- 04:30Z DECISION (QC-3, recorded): G9 applied to the inside NAME label too, GATED on the switch. Why: the contract's G9
  letter is "inside a bar EVERY text"; the JS stage (D1b-P2, same worktree) sets every inside text - name and runs -
  in --bar-ink (lodestar_studio.css `.lss-label.is-in,.lss-date.is-in`, app.css `.op-label-in,.op-date-in`), so
  runs-only exports would DISAGREE with the browser on the amber inside name in the shipped configuration (switch
  ON); and my brief requires switch OFF = main byte for byte, which an ungated name ink breaks (mutant: RED on
  compare-long-lanes, an amber inside name under OFF). => pptx.inside_ink(hue) = contrast_ink(hue) if
  onepager.DATE_RUNS else white (read at paint time); _label(..., hue) in both painters; runs use it too.
  NOTE for the lead: D1b-P2's browser painters set --bar-ink UNGATED (their switch-off check is text + boxes, not
  ink), so with the switch OFF the browser would set the amber inside name in the dark ink and the exports white.
  POPULATION (build/D1b-P1/inside_names.py, switch ON): 1,958 inside names: on the amber 275 (230 Timeline + 45
  Compare) move white 3.25:1 -> ink 4.84:1; on the orange C55A11 303 and the teal 1F8A8A 223 stay white at
  4.34 / 4.15:1 (below 4.5 with either ink).
- 04:33Z NEW tests: ::test_a_name_inside_its_bar_is_set_in_the_bars_inside_ink [timeline-dates-at-the-bar] (an amber
  inside name: ink 1C2330, bold, no halo, deck and PDF) and [compare-switch-off] (an amber inside name: white = main);
  ::test_mutation_white_inside_every_bar_names_the_amber_name_too (white with the runs -> names B8860B; the contrast
  ink with the switch OFF -> names B8860B). G9 test also pins pp.inside_ink == contrast_ink (switch ON). GREEN.
  The white-runs mutant now patches inside_ink in both painters (pdf no longer imports contrast_ink).
- 04:35Z SWITCH OFF RE-PROVEN after the name-ink change: 648 x 4 files, 0 differ from pristine (digests-off-2.json).
- 04:20Z FOUND (a red outside my files, by design): tests/reports/test_onepager_links.py::
  test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does -> 1 failed ("Finish date ... glow True,
  wanted False", line 1261): its _glow_errors allows a glow only on "Label: " outside its bar and "Logic link type: ";
  an OUTSIDE date run now glows (the label's halo, ADR-0543 - the browser painters halo it too). The pin that must
  move (not my file): `want = name in outside or name.startswith("Logic link type: ")` must also want a glow on an
  outside "Start date: " / "Finish date: " run and none on an inside one.
- 04:25Z STATICS (my 6 files): ruff check -> All checks passed; ruff format --check -> 6 files already formatted (after
  hand-wrapping 6 long lines in the two test files + one `ruff format` of the render test); whole-tree `ruff check .` ->
  All checks passed (exit 0); `python -m mypy src/` (strict, the worktree's 190 files, incl. D1b-P2's edits of the
  moment) -> Success, exit 0; bandit -q on pptx.py / pdf.py -> exit 0.
- 04:40Z RUNNING (background, ONE pytest): the regression set (build/D1b-P1/regression-files.txt, 49 files: every
  non-browser tests/reports/test_onepager*.py but date_runs / page_space, test_pdf_export, test_pptx_roundtrip,
  test_session_payload*, test_exports, test_xlsx_read_numbered, the non-browser tests/web/test_onepager*.py, and
  tests/lodestar/test_lodestar_{data_date,restore_api,server,surface_uid,pyz}.py) -> build/D1b-P1/regression-1.log.
  NOTE: tests/web and tests/lodestar run against D1b-P2's in-progress web / JS edits too: a red there is attributed
  by reading its traceback.
- 04:46Z REGRESSION SET DONE: `6 failed, 1741 passed in 331.40s` (build/D1b-P1/regression-1.log). The six:
  (1) tests/reports/test_onepager_links.py::test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does -
      MINE, BY DESIGN (an outside date run glows; the pin is not in my files: finding F4);
  (2,3) test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and
      ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants - the two container reds (red on main too);
  (4) tests/web/test_onepager_compare_page.py::test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block -
      line 206, the "What it shows." explainer sentence is not in the page: a PAGE SENTENCE (web/onepager_common.py
      COMPARE_EXPLAINER), D1b-P2's in-progress area - not a painter;
  (5,6) tests/lodestar/test_lodestar_pyz.py lockstep x2 - expected (archive not rebuilt; members that differ include
      my pptx.py / pdf.py).
- 04:48Z tests/reports/test_pptx_libreoffice_interop.py ONCE: `19 passed in 6.92s` (no skip; build/D1b-P1/interop-1.log).
- 04:49Z REAL Python 3.10.20 (/root/.local/bin/python3.10 -I, PYTHONPATH=wt-dates/src): pptx + pdf import from the
  worktree; DATE_RUNS True; inside_ink('B8860B') 1C2330, ('C55A11') FFFFFF; a two-item layout -> deck 7,928 B, PDF
  2,322 B; date_run_blocks gives the start cell ('Start date', '3/1/27', 'r', 294.22, ..., 44.324, ..., False).
- 04:53Z FINAL RUN of my three test files at the final state (sha256[:16] pptx.py 1fa2bf48e4aecf34, pdf.py
  9f409639986ef5c2, page_space_painters.py 56e9280594789d7e, test_onepager_painters.py 995cd5bbc0ae238d,
  test_onepager_painters_render.py 2fdea265bc337e71, test_pdf_export.py c041f4569143519e):
  `2 failed, 183 passed in 167.81s` - the two pdfdetach container reds only (build/D1b-P1/final-own.log).
- 04:55Z R's record_roundtrip.py on the final painters: 18 slides, 451 bars (403 with runs, 89 inside), 451 alt-text
  records + 451 table rows with both dates, 54 export -> restore round trips (pptx / pdf / xlsx): PROBLEMS 0.
- 04:58Z RENDER-VERIFY G9 in pixels (build/D1b-P1/ink_pixels.py, compare-dense at 288 dpi): the 7 inside runs, PDF
  export and the deck through LibreOffice: on the amber B8860B the run's ink pixel is #1C2330 (3 runs x 2 renders),
  on 3A7D44 / 7B3F9E #FFFFFF. TEETH: the same probe with inside_ink -> white (ink_pixels_mutant.py): the amber runs
  read #FFFFFF. (On a white-ink hue the probe cannot tell the text from the bar's white outline; the XML / stream
  tests hold those.)

## STAGE D1b-P1 — WHOLE (04:59Z): DONE. Nothing in progress. Next step is the lead's (take the diff of my 6 files).
