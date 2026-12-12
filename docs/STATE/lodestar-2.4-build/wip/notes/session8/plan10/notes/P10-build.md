# P10-build notes (attacker, lens build)

Started 2026-12-06T00:38:55Z. No predecessor.

## Done

## In progress
Reading PLAN-10 and briefs.

## Setup
- scratch tree: scratch/P10-build/tree = git archive 2ba98ec3 (import proven: prints .../P10-build/tree/src/schedule_forensics/__init__.py)

## Findings so far (READ evidence)
- F-page-1 (gap): studio JS binds pick/drag/hover/rings/scrub to ONE host: `grep -n lsSlide web/static/lodestar_studio.js` -> 271 (paintSlide host), 340 (pointerdown closest("#lsSlide svg")), 349 (pointermove querySelector("#lsSlide svg")), 363 (hover), 812 (demo). view.slide = single handle used by rings()/setLead/moveDataDate. P6 says slide 1 keeps id lsSlide, others are new hosts, "no new control" -> items on slides 2..n not pickable/draggable/hover-ringed; scrub moves today line on slide 1 only; cross-slide link cannot be made by drag. P6 brief silent.
- F-page-2: preview reader `previewToday` -> `if (res.data.layout) paintSlide(false, res.data.layout)` paints slide 1 only; P6 IN names "the preview's reader" (ok) but n may change while scrubbing (hosts add/remove) - not said.
- CSP (web/security.py _CSP): script-src 'self', style-src 'self' 'unsafe-inline', connect-src 'self' -> stacking hosts by DOM is allowed; boot state is <script type=application/json id=lsState> (JS line 27 readJson("lsState")) -> "slides" must ride in BOTH boot JSON and /api/state (same studio_state dict? check).
- print: lodestar_studio.css @media print: `.ls-root{position:fixed;inset:0;overflow:hidden}` and `.ls-print-zone{position:fixed;inset:0;...}`; comment says fixed zone repeats on every page. -> "one block per slide with page break" inside a fixed root: to TEST by render.
- no-script: lodestar_studio.py `_panel`: one host #lsSlide + `<p class=ls-noscript-slide>` NO_SCRIPT_SLIDE. n hosts without script = n empty frames? brief silent.

## EXECUTED (00:42-00:55Z)
- ORDER defect: mutant scratch/P10-build/m5 (onepager_actions._left_off_notes returns [] = what P5 does for a paged LODESTAR Notes):
  `cd m5; PYTHONPATH=$PWD/src:$PWD/tests python -u -m pytest tests/lodestar/test_lodestar_schedule_words.py -q -p no:cacheprovider -k "left_off_sentences or leaves_tasks_off"`
  -> `2 failed, 2 passed, 106 deselected in 20.12s` (FAILED ::test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id, ::test_the_left_off_sentences_of_a_schedule_slide_speak_of_tasks[workbook-notes]); pristine tree same cmd -> `4 passed, 106 deselected in 20.41s`.
  These read the pptx notes / pdf / xlsx exports of a LodestarState (P5's G4 surfaces) but the file is OWNED BY P6 (G5).
- EXPORTERS: probe scratch/P10-build/probes/nslide_write.py (tree copy, py3.13): 180-row Excel list, 3 chunks of 60 -> 3-slide deck by P3 recipe + ONE record (customXml of the full list).
  printed: `three.pptx parts 23`, sldIdLst `<p:sldId id="256" r:id="rId2"/><p:sldId id="257" r:id="rId8"/><p:sldId id="258" r:id="rId9"/>`, `app.xml ... <Slides>1</Slides>` (recipe leaves app.xml's slide count 1), `THIS TREE read_pptx(three): payload True items 180`.
  LibreOffice 24.2.7.2: `soffice --convert-to pdf three.pptx` -> `pdfinfo: Pages: 3`; pdftotext per page `60 60 60`; unique items 180.
  Released readers (py3.10 -I, rel/222.pyz sha 3e0a0898…, rel/240.pyz sha 5dd622eb…): probes/nslide_released.py -> both: `three.pptx | read: payload True items 180 | restored doc items 180 | relaid: drawn 115 left_off 65`; `three_bare.pptx | read: payload False items 180 | restored doc items 180 | relaid: drawn 115 left_off 65`.
  PDF: probes/npage_pdf.py: 4 slide pages (59,59,59,3) via _document's annex param + today's 2 annex pages -> `pdfinfo Pages: 6`; pdftotext p1-4 items 59/59/59/3, p5 "Rows left off the slide (1 of 2)", p6 "(2 of 2)". Released readers restore four.pdf and four_plus_annex.pdf: `restored doc items 180 | relaid: drawn 115 left_off 65` (both archives).
- ORDER defect (mirror): mutant scratch/P10-build/m6 (lodestar_studio._left_off_notices never returns a notice = what P6 does in G5):
  `cd m6; PYTHONPATH=$PWD/src:$PWD/tests python -u -m pytest tests/lodestar/test_lodestar_surface_uid.py -q -p no:cacheprovider -k left_off`
  -> `2 failed, 1 passed, 23 deselected in 2.86s` (::test_rows_left_off_a_full_slide_are_a_warning_of_their_own[timeline]/[compare]); pristine -> `3 passed, 23 deselected in 2.71s`.
  The test reads studio.studio_state (P6's G5 file) but is OWNED BY P5 (G4).
- LANE COLOUR: probes/lane_colour.py on tree: `whole list: [('A',0,0),('B',1,1),('C',2,2),('D',3,3)]`; `subset C,D laid out alone: [('C',0,0),('D',1,1)]` -> Lane.index/Lane.color = per-scene first-seen index (onepager.py scene: `li % LANE_COLORS`; pptx `LANE_PALETTE[lane.color % …]`; lodestar_slide.js laneHue uses ln.index). Plan b.4 keeps the timescale whole but never the lane colour; P4o's slide_scale checks t0,t1,x0,x1,today_x only.
- Compare reuse: onepager_compare.build_compare_layout has its own scene/pack/draw closures (onepager_compare.py 1662/1754/1925) and calls onepager.settle_capacity (2166); scene(k) takes a GLOBAL PREFIX `all_items[:k]` (onepager.py 3452). P1 brief names no generic split seam P2 can call; P2 forbidden to copy and S owns onepager.py in G2.
- subtitle_for(doc, layout_lanes,...) counts lanes from the FIRST layout (web/onepager._onepager_layout's two build_layout calls); which lane count a paged slide's subtitle carries is unspecified.
- deck-fallback sentence `onepager_actions._from_shapes`: "rows/tasks the slide left off (…, or past what one slide holds)" pinned by tests/reports/test_deck_fallback_schedule.py `_TASKS_OFF`/`_ROWS_OFF` (owned by nobody); false for a paged LODESTAR deck; not in b.6's GONE list.
- PRINT (render, one Chromium, probes/print_stack.py, real LODESTAR page of a 20-row list, #lsSlideBox cloned to 3 print zones + `break-after:page`):
  `today, 1 slide: Pages: 1`; `svgs in print zones after stacking: 3`; `3 blocks + break-after, today's fixed print CSS: Pages: 1` (pdftotext p1 `Item` lines 20 = one sheet, blocks overlaid);
  root+zones forced static: `Pages: 4` with items per page 0/1/14/0 (the hidden frame still takes the flow). => P6's "one block per slide with a page break" is a print-CSS redesign (fixed root `.ls-root{position:fixed;inset:0;overflow:hidden}`), not a line. No chromium left (ps count 0).
- ORACLE bound: probes/bound54.py (tree): `short lanes, short tasks: n=54 lanes=6 row_h 7.06 label 5.00 … fits at READABLE: True`; `long lane names: n=54 lanes=6 row_h 6.93 label 4.60 … False`; `long lane names + done legend: … label 4.60 … False`. => (d) slide_minimal's "independent bound" (≤54 overlapping rows in ≤6 lanes = ONE slide) is false for long lane names (population trait long-lanes) -> faults a correct paged layout.
- ORACLE seam: tests/reports/page_space_population.py::build lays out "by the page's own function" (web.onepager.onepager_layout); P4o item 2 builds paged slides through reports-level build_slides/build_compare_slides -> web seam onepager_slides (P1 item 5) unjudged; SessionState accepts setattr onepager_paged (`setattr ok True`, no __slots__).
- PAGE: lodestar_studio.py `drawn = {(d.pred,d.succ,d.kind) for d in model.layout.links}` (rail 'drawn/not drawn' ~line 1822, api links ~2710) -> slide 1 only.
- TOUR: TOUR window step text = "Two dates scope the slide. Items wholly outside the window are named on the page — never silently dropped." (python print). "items left off are named" is DEMOS line 153 (window demo blurb), not TOUR -> P6 item 3 / plan b.8 aim at a string the tour does not have.
- Excel crowded pin: tests/lodestar/test_lodestar_schedule_page.py EXCEL_CROWDED_SUBTITLE "...285 rows left off (does not fit one slide)" read from the DECK export (P5, G4) in a P6-owned file (READ).
- PRINT pins owned by D2p (G6), run in P6's gate: tests/lodestar/test_lodestar_studio_browser.py::test_print_is_the_slide_alone_marked_on_white_on_one_sheet (one `.ls-print-zone`, `{"Letter": 1, "A4": 1}`), ::test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets (pins `.ls-root{position:static}` as a DEFECT), ::test_full_screen_opens_and_closes (`#lsFullBox svg` count == 1) (READ).

## STATUS (final, 00:52Z)
DONE. Return delivered via handback. Nothing running (ps chromium 0). No repo edits, no git writes.
UNVERIFIED: PowerPoint itself (not installed); a paging prototype (none built); no-script render with n hosts; /api/state size for 2,000 rows; D2t/W/S/D2b'/D2c/D2p internals beyond OWN blocks.
