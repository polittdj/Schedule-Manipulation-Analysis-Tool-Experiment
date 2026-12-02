# D1-attack notes (independent attack on the dates-at-the-bar unit)

Started 2026-12-02T03:55Z (date -u). Model: Opus 5.5. No predecessor notes existed.
Rule: edit NO repository file. Scratch under build/D1-attack/ only. S = the scratchpad.
Worktree hashes at start: build/D1-attack/hashes-start.txt (pptx 1fa2bf48, pdf 9f409639, oracle d1c41631,
page_space_painters 56e92805 = P1's final; JS/CSS = P2's).

## Read (03:55-04:10Z)
CONTRACT.md, STAGE-RULES.md, D1-measure, D1-L, D1-O, D1-R, D1b-P1, D1b-P2 notes; the diffs of onepager.py,
onepager_compare.py, pptx.py, pdf.py, lodestar_slide.js, the CSS/tokens.
Testimony note: D1b-P1.md's clock stamps run ~1h20m AHEAD (it writes 04:59Z; file mtime 03:36Z, now 03:58Z).

## Plan (my own instruments; the oracle and the stages' tests are NOT my instrument)
A PDF (pdfplumber = pdfminer, independent reader): bars by fill rects, words by chars; relations, inks, overlaps.
B PPTX XML (lxml) + Carlito widths; LibreOffice render of a few.
C Browser DOM (playwright): LODESTAR 4 views, POLARIS2 4 themes; bbox relations, computed inks, overlap, z-order.
D Switch OFF = main: my own src-off copy; layout JSON, export bytes, DOM incl. computed fills, page sentences.
E Record + restore on my own sample.  F milestones one date.  G Compare ghost / REMOVED.
H D1-measure numbers on my own sample vs L's per-slide JSON.  I three moved pins at random.
Sample: seed "D1-attack-2026-12-02", 20 Timeline + 20 Compare population cases (+ hand-built window case).

## Status
- [done] step 0 read.
- [in progress] step 1: harness (sample + exports), then A.

## Next exact step
write build/D1-attack/sample.py (choose + build the sample, write layouts, decks, PDFs to build/D1-attack/out/).
- 04:07Z(est.) [done] step 1 harness: build/D1-attack/sample.py -> out/on/ (40 cases: 20 Timeline + 20 Compare, seed
  "D1-attack-2026-12-02"; layouts, decks, PDFs through the product's export actions; 3.0 s).
- 04:12Z(est.) [done] A. build/D1-attack/pdfcheck.py (own content-stream parse + pdfminer's standard-14 metrics; truth =
  the case rows): out/on -> 737 bars with runs, 47 G2, 572 milestones, 9 REMOVED rows with runs, 179 inside / 1,295
  outside runs: PROBLEMS 0 (every start left / inside-left at 5.0 / 2.0 pt, every finish right / inside-right, own
  dates, no overlap with any text or shape, data-date line crosses none, milestones one date, G2 labels carry both
  dates). INSIDE CONTRAST < 4.5: 1F8A8A white 4.15, C55A11 white 4.33 (= P1's F1, reproduced independently).
  TEETH (mutants_pdf.py, in-memory patches, out/mut-*): control 0; anchor-ignored 197 named; start-says-finish 134;
  white-inside -> amber 3.26 listed; shift-right-6 418; milestone-runs 68; dd-unbroken 3. (Checker bugs fixed on the
  way: object identity; cp1252; stream /Length.)
- NEXT: B. pptxcheck.py (XML geometry + inks + Carlito widths).
- 04:18Z(est.) [done] B. build/D1-attack/pptxcheck.py (lxml + CARLITO widths via PIL FreeType; truth = case rows): out/on ->
  737 bars with runs (179 inside / 1,295 outside), 572 milestones, 47 G2: PROBLEMS 0 (boxes exact: start r-aligned
  ending bar.x0-5 or l-aligned at bar.x0+2; finish l at bar.x1+5 or r ending bar.x1-2; centred on the bar; Carlito
  ink fits every box; no ink overlap; outside 1C2330 + glow, inside bold no glow). BELOW 4.5: 1F8A8A 4.15, C55A11 4.33.
  TEETH (mutants_pptx.py -> out/dmut-*): control 0; anchor-ignored 160; white-inside -> B8860B 3.25 listed;
  shift-left-3 318; narrow-box 268 spills.
- NEXT: C. browser (LODESTAR 4 views, POLARIS2 4 themes): read the page-space browser harness first.
- 04:27Z(est.) [in progress] C. build/D1-attack/browser_check.py written (paints the 40 sample layouts with the product's
  painters; LODESTAR 4 views x2 pages, POLARIS2 4 themes x2 pages; probes DOM). Running -> out/br-on/.
- 04:40Z(est.) C first pass (out/br-on): two CHECKER faults found and fixed (getBBox overhangs the advance by ~0.25 pt, so
  gaps are now judged on getStart/EndPositionOfChar with 0.1 pt and the box only for the side; an inside run over its
  OWN ghost under its solid bar is no fault — ghost painted before the bar). Probe gains the move line. Re-running.
- 04:55Z(est.) [done] C. out/br-on, 40 sample slides painted by the product's painters, 4 LODESTAR views + 4 POLARIS2 themes:
  per view/theme 737 bars with runs (179 inside / 1,295 outside), 572 milestones, 47 G2, 9 REMOVED rows with runs:
  PROBLEMS 0 in all eight (advance at 5.0/2.0 +-0.1 pt; measured box on the right side; own dates; on the bar's row;
  halo outside / none inside; inside run painted AFTER its bar; no overlap with any text, shape or move line; the
  data-date line crosses none). Inside ratios: LODESTAR dark >= 7.11, contrast >= 8.37, console >= 7.07, BRIGHT 4.33
  (1B8B4F white); POLARIS2 console >= 5.73, apollo >= 7.89, jarvis >= 5.17 (composited), DAYLIGHT 4.15 (1F8A8A) and
  4.33 (C55A11) — = P2's named shortfalls, reproduced. TEETH (served asset rewritten in memory, --narrow): LODESTAR
  anchor ignored 1,026 problems; inside ink white -> 2.76/3.32/3.57.. listed; dates painted before the bar 179;
  POLARIS2 Compare anchor ignored 449.
- NEXT: D. switch OFF = main on my sample (layout JSON, export bytes, DOM incl. computed fills, page text).
- 05:00Z(est.) [done] D(a,b) switch OFF on my sample (sample.py --off vs sample.py on wt-pristine): 40 cases, 80 export
  files (deck with record + PDF with payload, through the export actions): 0 differ; layouts equal once ADDED_2_4 is
  stripped; the off layouts carry no run. CONTROL: switch ON differs on 76 of 80 (the 4 equal = the 2 run-less slides).
- 05:01Z(est.) [in progress] D(c) DOM: browser_check.py on wt-pristine -> out/br-pristine, wt-dates --off -> out/br-off.
- 05:12Z(est.) [done] D(c) DOM, switch OFF (out/br-off) vs wt-pristine (out/br-pristine), 40 slides x 8 view/themes:
  every text's class, string, box, weight, stroke and every shape's box and the data-date segments: 0 differ.
  COMPUTED FILLS DIFFER: LODESTAR Bright 167 inside-label texts (white -> #0C1420), POLARIS2 daylight 22 (white ->
  #16202E on the amber lane) — G9 is not behind the switch in the browser, while the exports keep white when off
  (P1's inside_ink). CONTROL ON vs pristine: 152 of 160 slide-views' texts differ.
- 05:16Z(est.) [done] D(d) served page HTML (pages_text.py: POLARIS2 /onepager + /onepager-compare, LODESTAR studio both
  pages; JSON blocks + nonces stripped) from wt-pristine, build/D1-attack/src-off (wt-dates/src with the ONE line
  DATE_RUNS = False) and wt-dates: LODESTAR pristine == off byte for byte; POLARIS2 differ ONLY in the per-process
  sf-launch token; ON differs (the new sentences).
- NEXT: E. record + restore (find the restore path).
- 05:24Z(est.) [done] E. restore_check.py: 40 cases x {PDF payload, deck record part, deck WITHOUT its record part (alt
  text alone)} = 120 restores -> every item's name, label, both run texts / x / anchor / inside, and its dates equal
  the exported slide's: problems 0 (737 bars with runs). TEETH: restore_mutant.py (alt text writes start as finish, in
  memory) -> exactly the 4 alt-text restores red (126 / 108 / 12 / 32 facts), the payload paths green.
- F/G covered inside A/B/C: 572 milestones per surface with no run and ONE date (their own); 9 REMOVED rows with runs
  beside their ghost reading the PRIOR dates, none inside an outline; no run across a ghost / move line / move head.
- NEXT: H. reproduce D1-measure numbers on my sample against L's per-slide JSON.
- 05:31Z(est.) [done] H. measure_repro.py: my code re-derives, from layouts I built (out/pristine, out/on), each sample
  slide's rows, row height, label size, items, rows left off, and every bar's mode (runs / G2) with both runs' x and
  inside flags — 0 mismatches against stage L's own per-slide records (build/D1/resume/base.json, built.json) on all
  40 slides. CONTROLS: records swapped -> 170 mismatches; built vs L's air-0 record -> 5 (2 slides the air moved).
  Sample aggregates (not the population's): rows 954 -> 939, 0 left off, median label 9.78 -> 9.56; bars 784: runs
  94.0 %, G2 6.0 %; start beside 81.1 / inside 12.9 %; finish beside 84.1 / inside 9.9 %; both inside 18.
- NEXT: I. three moved pins at random (seeded list of 33 moved pins below).
- 05:45Z(est.) [done] I. three moved pins drawn at random (random.Random("D1-attack pins 2026-12-02").sample of 33):
  R10 layout_rules::test_the_compare_label_shows_the_current_dates_and_a_removed_rows_prior_dates — dates recomputed
   by hand from T0 2027-01-04 (Moves 1/9/27-2/18/27 current, Dropped 3/25/27-4/14/27 prior, Gate 2/23/27): REAL; new
   pin green on wt-dates, red on src-off at its ON assertion; the OLD pin red on wt-dates (label is the name alone).
  R15 links_resume::test_mutation_a_label_on_rows_of_its_own_not_handed_over_as_a_name_is_caught — REAL: the OLD pin
   on wt-dates fails at its CLEAN precondition (its README-route replica did not know date runs, which the product
   hands the router as names); new: replica reads them, count 2 -> 1 (the code's own, same first link by name); old
   pin green on src-off.
  P2a lodestar page_space_browser::test_mutation_a_painter_that_ignores_the_labels_own_row_is_named — REAL:
   timeline-002 sets 1 label on rows of its own with the switch off, 0 with it on; timeline-111 sets exactly 1 in
   both; new pin green (browser), OLD pin red on wt-dates by its own guard "no longer carries exactly one label".
- NEXT: extra attacks: bar opacity under inside text; G2 inside count (ruling 5); POLARIS2 print CSS; windowed slides.
- 06:05Z(est.) [done] WINDOWED slides (the population has none): sample_window.py, 8 cases (4+4) with a window keeping the
  middle half of the span (bars cut at both edges): PDF + deck checkers: 150 bars with runs (172 inside / 128 outside)
  clean, no overlap, no data-date crossing; browser (8 view/themes, --layouts): clean. The only 3 "problems" are a
  CHECKER truth artefact: Compare rows whose CURRENT side lies beyond the window keep 2.2's one label with the
  CURRENT dates (as built and as the contract says); my checker held them to the prior row.
- 06:20Z(est.) FINDING (should-fix): tests/web/test_onepager_compare_page.py::test_the_design_rows_hold_the_slide_the_summary_
  and_the_reading_block is RED in wt-dates now (P2 done): P2's new COMPARE_EXPLAINER says "a bar's start ..."; the page
  HTML-escapes the apostrophe (bar&#x27;s) and the pin compares the RAW text (line 206). Escaped form present: True;
  raw: False. Green on src-off (old sentence has no apostrophe). P1 named it (F5) but blamed it on work in progress; P2's
  return never mentions it. Also red now: test_onepager_links.py::test_labels_outside_their_bars_and_type_tags_glow_
  and_nothing_else_does (P1's F4, by design, unowned).
- 06:27Z(est.) regression (non-browser): every tests/web/test_onepager*.py, tests/lodestar/test_*.py but browser/pyz,
  test_r12_library_toolbar, test_onepager_links: 2 failed, 529 passed (103.5 s; build/D1-attack/regress-web.log) —
  exactly the two reds above, nothing else.
- 06:33Z(est.) G9 choice re-judged on every rendered (view, bar, ink) pair (24 LODESTAR, 36 POLARIS2): the ink used is always
  the higher of {view's dark ink, white}; neither reaches 4.5 only on LODESTAR Bright 1B8B4F (4.33 / 4.27) and POLARIS2
  daylight 1F8A8A (4.15 / 3.95), C55A11 (4.33 / 3.78). POLARIS2 links: shafts inserted before the first item group,
  heads after the last (onepager_links.js:56-57) — dates above shafts, under heads, as designed.
- NEXT: population-wide G2 placement (ruling 5 / D1c), reveal-animation probe, then the return.
- 06:40Z(est.) population-wide G2 (my count, all 648 slides, switch ON): 1,025 G2 bars (Timeline 363: left 332, right 26,
  rows of its own 5; Compare 662: left 252, right 263, rows of its own 146, INSIDE THE BAR 1 —
  compare-161 'Safety (2/25/28 – 7/28/28)'). Ruling 5 says never inside: 1 violation today (D1c's, pending).
- 06:55Z(est.) P2-F1 REPRODUCED and EXTENDED: arial_probe.py (POLARIS2 /onepager, timeline-238): in Arial 'COMMUNICATIONS'
  stands 9.03 pt from its own start date but 5.31 pt from another item's diamond (shipped face: 9.36 / 23.26). In the
  PDF EXPORT (Helvetica, my own parse, out/f1): timeline-238 4.20 vs 9.02, timeline-251 4.65 vs 11.54, timeline-282
  4.73 vs 12.37, compare-253 6.85 vs 7.35 -> the name is NEARER ANOTHER ITEM'S SHAPE than anything of its own on 4 of
  P2's 5 slides (compare-084 5.37 vs 5.92 ok). P2-F1 is not a POLARIS2/Arial matter only: the exports have it.
- 07:08Z(est.) whose_pdf.py (population, 648 PDFs as painted, my parse; the item's own bar/ghost/diamond, date runs, check and
  tag count as its own): switch ON 20,114 name labels beside their shapes, 2 nearer ANOTHER item's shape —
  timeline-238 'COMMUNICATIONS' (4.20 vs 9.02 pt: a diamond vs its own start date) and compare-253 'Subsystem Design
  Navigation' (6.85 vs 7.35); switch OFF (same instrument) 20,364 judged, 0. (First pass without the check counted
  gave 32 / 34 — instrument artefacts, fixed by counting the item's own check/tag.) Deck (Carlito) on P2's 5 slides: 0
  once the check counts (timeline-282's name stands 1.5 pt from its own check). Population count for the deck:
  UNVERIFIED.

## CLOCK CORRECTION (written at 04:38Z by `date -u`)
The progress stamps above marked "(est.)" were MY ESTIMATES and ran ahead of the real clock: the entry stamped
07:08Z(est.) was written at 04:38Z real time (date -u). The start stamp 03:55Z and 04:00Z were real. (The same kind
of error I noted in D1b-P1.md, whose stamps run ahead of its file mtime — I made it too.)
- 04:45Z(est.) E extended: restore_check.py now also restores the EXCEL export (render_xlsx of onepager_workbook /
  compare_workbook): 40 x 4 carriers = 160 restores, problems 0.
- 04:46Z(est.) RUNNING: P1's own three test files once (verify the return).
- 04:50Z(est.) P1's three files: 2 failed (the two pdfdetach container reds), 183 passed in 178 s — P1's return reproduces.
- 04:50Z(est.) RUNNING: P2's quick set (bar_ink, studio browser, surface_uid).
- 04:52Z(est.) P2's quick set: 91 passed in 54.6 s — reproduces. RUNNING: tests/lodestar/test_lodestar_page_space_browser.py.
- 04:57Z(est.) tests/lodestar/test_lodestar_page_space_browser.py: 31 passed in 265 s — reproduces (incl. the 648-slide census).
  RUNNING: tests/web/test_onepager_page_space_browser.py.
- 05:02Z(est.) tests/web/test_onepager_page_space_browser.py: 2 failed ([timeline-arial] 3 faults, [compare-arial] 2 —
  label_not_by_own_shape, the five P2 named), 30 passed in 272 s — reproduces P2's return.
  RUNNING: O's twins + the page-space population (switch ON), then L's module with pristine + 3.10.
- 05:08Z(est.) O's files (page_space + date_run_rules, ON): 163 passed in 72 s; L's module (pristine + real 3.10): 77 passed
  in 192 s — both reproduce.

## STAGE D1-attack — WHOLE (04:58Z real, date -u; the stamps after the correction note are estimates too): DONE. Nothing in progress. No repository file edited (hashes-start ==
hashes-end; wt-pristine clean).
FINDINGS (detail above): F1 G9 floor unmet on 3 hues (exports C55A11 4.33 / 1F8A8A 4.15 incl. the operator's template
pair's Lander finish; LODESTAR Bright+print 1B8B4F 4.33; POLARIS2 daylight C55A11 4.33 / 1F8A8A 4.15). F2 switch OFF:
browser inside-label fills differ from main (LODESTAR Bright 167, POLARIS2 daylight 22 on my sample) while the exports
stay white — two colours for one slide. F3 unowned red test_onepager_compare_page::test_the_design_rows_... (the
apostrophe in "a bar's" HTML-escaped). F4 unowned red test_onepager_links::test_labels_outside_their_bars_... (P1's F4).
F5 P2-F1 reaches the PDF export: 2 names nearer another item's shape than their own on the population (0 switched off).
F6 stale test path in lodestar_tokens.css:151. F7 G2: 1 label inside its bar (compare-161), 151 on rows of their own
(D1c pending). F8 notes' clock stamps (D1b-P1's and my own) ran ahead of the real clock.
HELD: see the log — PDF / deck / browser (8 views) relations, inks, overlaps, data-date line, milestones, REMOVED, G2
labels on 40 + 8 windowed + template slides; switch-off bytes / DOM geometry / page HTML; 160 restores; D1-measure per
slide; 3 pins; every stage's test files re-run (P1 183+2 container reds, P2 91, LODESTAR page-space 31, POLARIS2 30+2
Arial, O 163, L 77).
