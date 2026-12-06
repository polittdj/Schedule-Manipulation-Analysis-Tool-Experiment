# D1c-verify — independent verification of the D1c fixes (notes, written as I go)

Started 2026-12-02 06:26Z (date -u). No predecessor (agent_tail: only my own transcript).
Checkout under test: worktree scratchpad/wt-dates (branch wip/dates-2-4). Pristine: scratchpad/wt-pristine.
I edit NO repository file. Probes and reproducers live under scratchpad/build/D1c-verify/.

## Plan (claims to refute)
1. Ruling 5 / G2: no fallback label inside a bar; each beside (right first, then left) or own line; both dates in it.
2. No name nearer another item's shape than its own: PDF, deck, browser; shipped faces and Arial.
3. G19: >= 4.5:1 for every inside text on every hue x view, colours as actually painted.
4. G20: switch off == main, geometry AND fills, all eight views/themes and exports.
5. Operator ask #1 on a fresh sample of 20 slides.
6. The four tests the attack found red now pass, for a reason (open each).

## Steps done
(none yet)
- 06:28Z [done] start hashes (build/D1c-verify/hashes-start.txt, 37 files) == the fixers' final hashes (onepager
  cdd3368d, compare 79ac8474, pptx b9bed81a, pdf 6f6ccd5a, 3 JS + 4 CSS as D1c-paint lists); oracle d1c41631 and
  page_space_painters 56e92805 UNCHANGED since the attack's start (the 0-fault verdicts are not a loosened oracle).
- 06:29Z [done] my own src-off = wt-dates/src with the ONE line DATE_RUNS = False (build/D1c-verify/src-off; diff -rq
  names only onepager.py). No other module binds the switch by value (grep: onepager_common reads _layout.DATE_RUNS at
  call time; compare reads date_runs_on(); pptx/pdf read lay.date_runs).
- 06:31Z [done] FRESH SAMPLE scripts/vsample.py, seed "D1c-verify-2026-12-02", 10 Timeline + 10 Compare, excluding the
  attack's and D1c-paint's 40+40: timeline 032 076 087 091 096 098 139 203 212 225; compare 042 063 086 222 242 251 265
  273 300 306(template). Built ON (wt-dates), OFF (src-off), PRISTINE (wt-pristine), through the export actions.
  G20 exports: 40 files (deck + PDF) OFF == PRISTINE byte for byte: 0 differ; CONTROL ON: 40 of 40 differ.
  G20 layouts: OFF == PRISTINE once exactly the 11 ADDED_2_4 keys are stripped (date_runs + 10 item keys): 0 differ;
  the OFF layouts add exactly those 11 keys, carry no run, date_runs False; CONTROL ON: 20 of 20 differ.
- 06:32Z [done] the ATTACK'S OWN checkers on my fresh sample (ON): pdfcheck.py -> 482 bars with runs, 40 G2, 363
  milestones, 5 REMOVED with runs, 142 inside / 822 outside runs, PROBLEMS 0, inside-run min ratio 4.79, BELOW 4.5 [];
  pptxcheck.py -> same counts, PROBLEMS 0, spill 0, BELOW 4.5 []. (Their G19 check covers the date RUNS only; the
  inside NAME and the G2 label's placement are judged by my population script next.)
(stamps above corrected to date -u at 06:33Z; from here every stamp is read from date -u)
- 06:43Z [done] POPULATION CENSUS OF THE EXPORTS, my own: scripts/pop_exports.py (648 slides, ON, 137 s; out/pop-on.json).
  Deck + PDF through the export actions, read back by the attack's no-product readers. RESULTS (current tree):
  R5 (painted geometry, PDF and deck agree): Timeline G2 363 = left 332 / right 26 / own line 5; Compare G2 662 =
   left 252 / right 263 / own line 147 (20 of them REMOVED rows beside their ghost); INSIDE 0; OTHER 0.
   == D1c-layout's numbers exactly. Right-first (my reading, layout numbers; refined to count a prior DIAMOND's half
   as drawn): every left / own-line G2 label had no room on the right; 1 apparent exception compare-058 'STATIC
   SIMULATION WBS 1.4.2' (own line though ~470 pt free on the left) EXPLAINED by a place_label spy: 2.2's whose-shape
   rule takes a side only where the row ENDS with the current shape, and the ghost diamond's RESERVE (half 7.88, wider
   than the drawn diamond) ends the row 0.9 pt left of the bar -> 2.2 semantics, unchanged by D1c (note for the lead).
   Both dates in every G2 label: the attack's own checker flags 4 Timeline own-line labels + 1 Compare name only
   because the wrapped lines are joined without the space ('(11/30/28 –' / '12/31/28)'): both dates ARE there. HELD.
  G19 exports (every text inside a solid bar: names + runs; WCAG on the painted fills; no alpha anywhere): 4,506
   inside texts per export, all 10 hues; black on C55A11 (min 4.845), B8860B (6.45), 1F8A8A (5.06); white on the
   seven others (min 4.783 on 8C6D46). Below 4.5: NONE. Every inside text within its bar, bold, no halo. HELD.
  WHOSE (one-line name labels beside their shapes; own = bar/ghost/diamond/triangle + own runs + check + tag):
   PDF (Helvetica AFM) 20,113 judged: nearer another item's SHAPE 0 (true diamond extent) / 0 (box); nearer another
   item's TEXT 0. Deck (Carlito, raqm and basic) 20,282 judged: 0 / 0. HELD on the exports.
  The attack's own check() on all 648: 19 PDF / 18 deck "problems", every one an instrument artefact, each opened:
   (a) 5 wrapped labels (above); (b) 8 Compare slides where an INSIDE finish run lies over its OWN prior-MILESTONE
   ghost diamond (ghost at the bar's end, PAINTED BEFORE the bar: '% Prior milestone' precedes '% Activity') -
   rendered at 1200/2400 dpi (out/ghostms/c201-1.png, c012-1.png): the diamond's left half is hidden under the
   opaque bar, the run is over the bar only (the oracle's 'over a ghost that bar already covers' rule; the attack's
   exemption covered 'Prior activity' only); (c) 6 runs meeting a link-type tag text ('SS'/'FF') - advisories by G3.
  RED CONTROL (same script on build/D1c-paint/src-before = the tree before both D1c stages; out/pop-red-before.json):
   R5 INSIDE 1 (compare-161 'Safety (2/25/28 – 7/28/28)', PDF and deck), own line 146; ink: 1,221 inside texts
   below 4.5 (white on C55A11 4.33 / 1F8A8A 4.15, names and runs); PDF whose-shape 2 (timeline-238 'COMMUNICATIONS'
   4.20 vs 9.02, compare-253 6.85 vs 7.35 = attack F5), whose-TEXT 4 (compare-121 x2, compare-319 x2: a name nearer
   another item's text than its own - also gone now). The instrument goes red by name. Deck whose: 0 before AND
   after -> its teeth still to be shown by a mutant (next).
- 06:58Z INSTRUMENT BUG FOUND BY MY OWN RED CONTROL (and fixed): browser_probe.py's lite selector was
  `cfg.item + ' *'` = "g.op-item, g.opc-item *" -> the POLARIS2 TIMELINE items' children were never dumped, so the
  first browser ink / whose verdicts for POLARIS2 covered Compare only. The red control (pre-fix layout, Arial) named
  P2's two Compare witnesses but none of the three Timeline ones, which exposed it. Fixed (selector per item kind);
  every POLARIS2 browser verdict below is from the re-run.
- 07:01Z [done] BROWSER, my own probe + judge (scripts/browser_probe.py dumps every element of the painted SVG with
  computed styles; scripts/judge_dom.py judges, no product import). Set: my 20 fresh + 11 witnesses (timeline 238
  251 282 125 056, compare 253 084 161 306 012 201) + 7 compare slides with a NEW tag inside its bar (001 019 022 023
  027 041 045) = 37 slides (out/br-set.txt). LODESTAR dark/bright/contrast/console + bright under PRINT media;
  POLARIS2 console/daylight/apollo/jarvis (shipped face = Carlito here) + daylight with Arial forced.
  G19 (inside = by GEOMETRY: the glyphs over the bar, and the topmost shape under the text is the bar; colours
   composited with fill-opacity x alpha x effective opacity over the ground): 355 inside texts per view (names +
   runs), all 6 LODESTAR hues and all 10 POLARIS2 lanes; minimum per view: LODESTAR bright 4.85 (1B8B4F, black), print
   4.85, dark 7.07, contrast 8.37, console 7.07; POLARIS2 daylight 4.78 (8C6D46 white; black on C55A11 4.84, B8860B 6.45,
   1F8A8A 5.06), console 5.73, apollo 7.89, jarvis 5.17 (translucent ink composited). BELOW 4.5: NONE. No inside text
   carries a halo. Tag texts over a bar (a NEW tag inside its bar: 10 per view here; layout census: 51 on main -> 81
   with the switch on) are judged against their HALO (stroke, paint-order stroke): >= 5.37 everywhere; rendered and
   looked at (out/shots/ls-dark-compare-001.png, ls-bright-...): 'NEW' legible by its halo. HELD.
  WHOSE (one-line name labels beside their shapes; a polygon by its real extent at the label's height; own = its
   group's shapes but its PRIOR ghost, plus its other texts; a REMOVED row's ghost is its shape): 1,615 judged per
   view: nearer another item's SHAPE 0, nearer another's TEXT 0, nearer its OWN ghost 0 - in all 5 LODESTAR views,
   4 POLARIS2 themes AND POLARIS2 in Arial. (8-9 per view stand nearer ANOTHER ROW's tag box than their own shape:
   a 4.08-pt REMOVED/NEW badge of the row below reaching 0.33 pt into a descender band at 3.4-pt capacity slides
   compare-042/251 - not an item shape; checked against main below.)
  RED CONTROL (D1c-layout's src-before, the pre-fix layout, POLARIS2 Arial, witnesses): names timeline-238
   'COMMUNICATIONS' 5.32 vs 9.04 (P2: 5.31/9.03), compare-253 7.01 vs 7.39, compare-084 6.07 vs 6.15; the current
   tree: 0. timeline-251/282 are not named by my judge because it counts the item's own CHECK as its own shape (as the
   attack's whose_pdf did); the oracle counts the check as part of the label's run - the semantic D1c-layout raised.
- 07:08Z [done] G20, my own instruments, all HELD:
  BROWSER DOM (full dumps, scripts/browser_probe.py without --lite; scripts/judge_dom.py diff): the 37-slide set
   painted by src-off (my one-line switch-off copy of the worktree: its layouts AND its served painters/sheets) vs
   wt-pristine, LODESTAR dark/bright/contrast/console + bright under print media (185 slide-views, 98,145 elements)
   and POLARIS2 console/daylight/apollo/jarvis (148 slide-views, 67,640 elements): DIFFERENCES NONE on every field
   (tag, every attribute incl. a group's style, text, getBBox, glyph advance, computed fill / stroke / stroke-width /
   opacity / fill-opacity / stroke-opacity / weight / family / size / paint-order / visibility / display, effective
   opacity, item index, data-key). RED CONTROL: the same probe on D1c-paint's src-before with the one line switched
   off (P2's ungated --bar-ink): LODESTAR 9,000 attrs + 152 computed fills differ (bright / print inside names),
   POLARIS2 7,200 attrs + 14 fills (daylight) - named by field and view.
  SERVED PAGES (the attack's pages_text.py on src-off / pristine / on): LODESTAR studio pages byte-equal to main;
   POLARIS2 /onepager and /onepager-compare equal once the per-process sf-launch token is blanked; ON differs.
  EXPORTS + LAYOUTS, WHOLE POPULATION (scripts/pop_digests.py; out/dig-*.json): 648 slides x {deck with its record,
   PDF with its payload, layout JSON stripped of the 11 ADDED_2_4 keys}: switch-off == main 0 differ in each;
   control switch-on vs main: 613 / 613 / 613 differ (the 35 others carry no run). OFF layouts carry 0 runs.
- 07:17Z [done] THE FOUR TESTS THE ATTACK FOUND RED - each opened, run, and made to fail by my own mutant:
  F3 test_onepager_compare_page::test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block (+ the latent
   twin ::test_the_words_on_the_page_describe_the_new_rules): 2 passed. Change: the explainer sentences are looked for
   html.escape()d (the page writes "bar&#x27;s"). scripts/f3_probe.py: the page's READER-VISIBLE text (tags stripped,
   unescaped) carries What / How / Why; the old raw pin is False on the page (why it was red), the escaped pin True;
   page mutants (the apostrophe word dropped; 'why' altered) make the new pin False; switched off the old sentence has
   no apostrophe and both forms hold. PASSES FOR A REASON.
  F4 test_onepager_links::test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does: 5 glow tests
   passed. Change: date runs join the label's outside / inside sets by their *_inside; a precondition makes each
   slide carry a run beside AND inside. My mutants (plugins/mut_f4.py): an OUTSIDE START run without its glow -> RED
   ("Start date: ... wanted True"); the switch off (no runs) -> RED at the precondition. BUT an INSIDE FINISH run
   painted WITH the glow -> GREEN: none of the test's three slides has an inside FINISH run (every inside run there is
   a START run: route Concept, slipped Frame, tagged Long base / Fresh long new bar). The painter decides the glow
   for both runs on one line (pptx.py:1294 glow=not inside), and my export census judged every inside run of the
   population (deck: no inside run glows) - so the product holds; the TEST's coverage has a hole (note).
  [timeline-arial] / [compare-arial] test_onepager_page_space_browser::test_no_painted_slide_of_the_population_has_a_
   fault_or_needs_the_squeeze: the census code is UNCHANGED since P2's red run (diff vs D1c-paint's P2 copy: only
   BELOW_AA and the new G19/G20 tests move). GREEN on the worktree: 2 passed in 122.7 s (out/arial-census-on.log).
   MY RED CONTROL: build/D1c-verify/src-noair = the worktree with ONE change, name_air() returns 0.0 -> 2 FAILED in
   121 s, [timeline-arial] 3 faults (238 'COMMUNICATIONS' 5.3 vs 9.0, 251 4.8 vs 5.0, 282 4.8 vs 5.4), [compare-arial]
   2 (084 6.1 vs 6.2, 253 6.9 vs 7.4) = P2-F1's five exactly (out/arial-census-noair.log). PASSES FOR A REASON: the
   name's air, and nothing else.
- 07:23Z [done] OPERATOR'S ASK #1 on the FRESH 20 (seed "D1c-verify-2026-12-02"; none of the attack's or D1c-paint's):
  522 bars: start LEFT of its bar 434 (83.1 %), INSIDE at its left end 48 (9.2 %), in the G2 label beside / own
  line 40 (7.7 %; ruling 5's case, both dates in the label, never inside). Finish RIGHT 388 / INSIDE right end 94.
  The ATTACK'S BROWSER CHECKER (browser_check.py --layouts out/on-pages + br_analyze.py) on these 20 in all 8
  views/themes: 482 runs (822 outside / 142 inside), 40 G2, 363 milestones, 5 REMOVED rows with runs: PROBLEMS 0 in
  every view (advance at 5.0 / 2.0 +-0.1 pt, own dates, halo outside / none inside, inside run painted after its
  bar, no overlap, data-date line crosses none); min inside ratio 7.11 dark / 4.85 bright / 8.37 contrast / 7.07
  console / 5.73 polaris console / 4.78 daylight / 7.89 apollo / 5.17 jarvis. With pdfcheck + pptxcheck above (0
  problems each) the fresh sample is clean on all three surfaces. RENDERED AND LOOKED: out/look/pdf-compare-306-
  template.png (Lander: '4/20/27' left of the orange bar, '6/20/27' inside its right end in BLACK), pdf-timeline-203
  (dense: inside starts '9/2/26' at each full-span bar's left end, G2 labels left of tiny bars at the right edge with
  both dates), ls-bright-compare-306 (black '6/20/27' on teal), op-daylight-compare-306 (black on C55A11). HELD.
- 07:23Z [done] THE CHECK'S ROLE (D1c-layout's question for the lead), measured on the PDF of all 648 slides
  (scripts/check_semantics.py; 4,167 one-line labels with a check): check = the item's OWN shape -> 0 nearer another
  item's shape; check = part of the LABEL'S RUN (the oracle's reading) -> 1: timeline-056 item 0 'STRUCTURES
  VIBRATION THE LOGISTICS ROLLOUT (5/7/26)' (a milestone's 2.2 label) 7.74 pt from DESIGN's diamond vs 8.22 from its
  own - IDENTICAL on wt-pristine (main): pre-existing, not D1c's. Rendered (out/look/t056wide.png): the label's end
  stands about as near the next diamond as its check stands from its own. Note for the lead (needs the ruling).
- 07:28Z [done] G19 UNDER PRINT MEDIA, other views (scripts/browser_probe.py with '+print'): LODESTAR dark / contrast /
  console all PRINT in Bright's palette (black inside, min 4.85 on 1B8B4F); POLARIS2 print keeps each theme's tokens
  (console 5.73, daylight 4.78, apollo 7.89, jarvis 5.17). Below 4.5: none. HELD.
- 07:28Z [done] D1c-layout's MOVED PINS checked: test_onepager_window's _TIMELINE/_COMPARE_DIGEST_2_4 (e6ec9897 /
  752c773c) equal the slides now; with 'date_runs' popped they are ee1fbcb0671f / 03bb4fb153fc = the OLD pins, and the
  pre-D1c tree (D1c-paint/src-before) gives exactly those old pins -> the move is the new key alone. HELD.
- 07:28Z [done] D1c-layout's MEASURED numbers re-derived by MY OWN script (scripts/measure_mine.py; out/measure-*.json):
  now 16,637 rows (Timeline 7,649 / Compare 8,988), median / mean label 9.14 / 9.22 pt, 37 slides / 678 rows left off;
  L's build (D1c-paint/src-before) 16,612; 2.2 base 16,813 (8.72 / 9.03; 36 / 682). L -> D1c: rows changed on 28
  slides (25 grew, 3 shrank, +25), label smaller on 10 (worst -0.66 pt, timeline-237), larger on none, left-off
  unchanged. Every number of the return REPRODUCES.
- 07:29Z [done] Python 3.10.20 (-I, path set by hand): onepager / onepager_compare / pptx / pdf import from the worktree;
  DATE_RUNS True, ADDED_2_4 11 names, ADDED_2_4_SLIDE ('date_runs',), date_runs_on() True; contrast_ink black on
  C55A11 / B8860B / 1F8A8A, white on 8C6D46 / 2E5C9A.
- NEXT: the fixers' own test files once more on the final tree (chunks < 600 s, one pytest at a time), end hashes.
- 07:32Z [done] D1c-layout's 3 files (date_runs, label_ghost, window; pristine + 3.10 env set): 140 passed in 211.8 s, no skip (out/reg-layout.log).
- 07:35Z [done] D1c-paint's 6 non-browser files: 2 failed, 281 passed in 195 s - the two failures are exactly test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes and ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants (the container's pdfdetach reds STAGE-RULES names) (out/reg-paint.log).
- 07:38Z [done] the other 23 tests/reports/test_onepager*.py: 1048 passed in 161 s (out/reg-rest.log).
- 07:40Z [done] 21 non-browser tests/web/test_onepager*.py + tests/lodestar/test_lodestar_*.py (pyz lockstep excluded: the archive is not rebuilt): 456 passed in 98 s (out/reg-web.log).
- 07:41Z [done] browser: studio + links/onepager/compare pages: 113 passed in 86 s (out/reg-br1.log) (= D1c-paint's 55 + 58).
- 07:46Z [done] tests/lodestar/test_lodestar_page_space_browser.py (incl. the 648-slide census + D1c-paint's G19/G20 cases): 41 passed in 293 s (out/reg-br-ls.log).
- 07:51Z [done] tests/web/test_onepager_page_space_browser.py (incl. the population census in the shipped face AND Arial, + D1c-paint's G19/G20 cases): 42 passed in 290 s (out/reg-br-op.log). Every count the two fixers returned REPRODUCES.
- 07:55Z [done] WINDOWED SLIDES, WHOLE POPULATION (D1c-layout's unverified): pop_exports.py with WINDOW=mid (a date window
  keeping the middle half of each list's span, set as the page sets it; 622 slides, 26 with nothing in the window
  skipped; out/pop-win-mid.json): R5 (painted PDF and deck agree) Timeline G2 left 112 / right 97 / own line 2,
  Compare G2 left 252 / right 213 / own line 236 (220 of them rows whose only shape is a ghost), INSIDE 0, OTHER 0;
  G19: 9,502 inside texts, min 4.783 (deck) / 4.788 (PDF), none below 4.5, all within their bars, bold, no halo;
  WHOSE: PDF 0 / 0 / 0, deck 0 / 0. The attack checker's 293 'problems' here are its truth artefacts: 262 G2 + 6
  milestone labels on rows whose CURRENT side lies beyond the window (it holds them to the PRIOR row) - my own check
  (scripts/win_g2_dates.py) finds EVERY windowed label's dates are the ones the contract names (2,485 + 624 current,
  102 + 77 prior: all OK); 20 wrapped labels joined without spaces; 6 inside runs over their own prior diamond
  (opaque bar covers it). My right-first reading flagged 2 own-line labels: both are wider than the whole chart
  (995.8 / 860.2 pt at 14 pt) - my reading used the WRAPPED width; place_label's own rule is right. HELD.
- 07:58Z [done] WINDOWED G20, whole population (pop_digests.py WINDOW=mid): decks, PDFs and stripped layouts switch-off == main on all 648 (26 with nothing in the window compare equal as messages); control ON differs on 599 each. HELD.
- 08:02Z [done] RULING 5 IN THE BROWSER (scripts/dom_r5.py on the 37-slide dumps): 76 G2 labels per view, LODESTAR 5 views + POLARIS2 4 themes + Arial: left 30 / right 28 / own line 18, INSIDE 0, OTHER 0, both dates in every one; compare-161 'Safety' on its own line under its bar. MARGINS of the whose rule (nearest other shape minus nearest own): PDF population min 1.19 pt (11,319 labels; none under 1), deck min 2.85 (basic) / 3.12 (raqm), browser LODESTAR min 2.44, POLARIS2 shipped 3.12, POLARIS2 Arial 1.62.
- 08:07Z [done] outside date runs (ask #1's "contrasting font colour" beside the bar): every outside run carries a halo
  in every view incl. print; text vs halo min 14.05 (jarvis) .. 20.03 (LODESTAR contrast). HELD.
- 08:07Z [done] EXCEL export (scripts/pop_xlsx.py, 648 slides): switch-off == main on all 648; switch ON differs on 15
  (the notes name which rows a full slide leaves off - capacity moved, as measured). G20 HELD for the Excel too.
- 08:07Z [done] TAG BOXES near labels (judge_dom whose, 'TAG box'): 9 / 8 per view on the current tree, the SAME 9 / 8 on
  main's 37 painted slides (g20-pristine) -> pre-existing at 3.4-pt capacity slides, not D1c's.
- 08:07Z [done] END: hashes-end.txt == hashes-start.txt (37 files): I edited no repository file; wt-pristine clean.

## STAGE D1c-verify — WHOLE (08:07Z, date -u): DONE. Nothing in progress. No repository file edited.
REFUTED: nothing of substance. Every claim the brief named HELD under my own instruments, each shown red first
(R5 census red on the pre-D1c tree: compare-161 inside; ink census red: 1,221 inside texts < 4.5; PDF whose red:
timeline-238 / compare-253; browser whose red: P2's witnesses in Arial; G20 DOM diff red: 9,000 + 7,200 attrs and
152 + 14 fills with P2's ungated painters; the Arial census tests red with ONLY name_air() zeroed).
FINDINGS (all notes): N1 F4's glow test judges no inside FINISH run (an inside finish run with a glow passes it);
N2 the check's role (oracle vs whose_pdf) - timeline-056 item 0 nearer another diamond under the oracle's reading in
Helvetica, identical on main; N3 compare-058: own line although the left has room, by 2.2's whose-shape rule with a
ghost diamond's RESERVE (wider than drawn) ending the row; N4 the attack's checkers carry artefacts on the full
population (wrapped labels, own prior diamond under the bar, windowed ghost-only truth, link tags) - not product
faults, but they would be false reds if reused as gates.
UNVERIFIED: real PowerPoint / Calibri / Acrobat (Carlito via PIL and LibreOffice 24.2 only); browsers other than this
container's Chromium; Windows / macOS; the LODESTAR.pyz (not rebuilt: its two lockstep tests stay red, not run).
