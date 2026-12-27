# D1c-paint — notes (stage started 2026-12-02 05:01Z)

Checkout: wt-dates (branch wip/dates-2-4). PYTHONPATH=<wt-dates>/src for every python.
Brief: G19 (3-candidate inside ink), G20 (switch off = main, colour included; browser reads layout's new top-level field),
attack F3 (compare page test like-with-like), F4 (glow on OUTSIDE date box), F6 (tokens css comment path).

## Status
- [ ] step 0: read contract, rules, attack, P1, P2 notes

## G20 FIELD NAME — PROPOSAL TO D1c-layout (05:06Z, date -u)
I (painters) will read ONE top-level field of BOTH layouts (Layout and CompareLayout; asdict -> JSON):
    date_runs: bool = False      # the value of onepager.DATE_RUNS when the layout was built
listed in ADDED_2_4 (so a switch-off digest strips it). Browser painters read `L.date_runs` (JS: !!L.date_runs);
pptx.py / pdf.py read `lay.date_runs` too (via getattr(lay, "date_runs", False) until the field lands), so all five
painters take the switch from the layout they paint, not from the module global at paint time.
If D1c-layout picks another name, write it in D1c-layout.md under a heading "G20 FIELD NAME" and I follow it.

## Read (05:01-05:20Z): CONTRACT, STAGE-RULES, D1-attack, D1b-P1, D1b-P2; the diffs of pptx/pdf/3 JS/4 CSS; the tests
test_onepager_bar_ink.py, test_onepager_painters.py (date-run section), the two page-space browser + studio browser
G9 parts, test_onepager_links.py::_glow_errors, test_onepager_compare_page.py:206/492. Start hashes:
build/D1c-paint/hashes-start.txt. D1c-layout AGREED the field name `date_runs` (their notes, 05:03Z) - not landed yet.

## G19 TABLE (05:20Z) build/D1c-paint/scripts/g19_table.py wt-dates (tokens as P2 left them; arithmetic typed there):
three candidates = the view's dark label ink (P2's definition: darker of 2.2's inside ink and the label ink), white,
#000000 - black a candidate ONLY in a LIGHT view (LODESTAR bright + print, POLARIS2 daylight; my reading of "(#000000
where the view is light)"). Result: EVERY pair >= 4.5:1. Light views: LODESTAR bright/print -> black on all six
(viz-5 4.85, the lowest); daylight -> black on lanes 2 (4.84), 5 (6.45), 6 (5.06), white elsewhere (lowest lane 10
4.78). Dark views unchanged (dark ink, >= 5.17 jarvis composited). NOTE: in a light view black always beats any other
dark ink (max ratio is at an extreme luminance), so the "dark label ink" candidate can only win in a dark view.

## PLAN (05:25Z) - and QC-3 assumptions (each attacked before the first edit; results below)
P1 pptx.py: token `_DARKEST = "000000"` (print is light); contrast_ink(fill) = max WCAG ratio of (_WHITE, _INK,
   _DARKEST), ties in that order (white = 2.2's ink first); inside_ink(lay, hue) = contrast_ink(hue) if
   lay.date_runs else _WHITE (G20 from the LAYOUT, as the browser). pdf.py follows (imports inside_ink).
P2 tokens: LODESTAR `--ink-darkest` (:root var(--text-inverse) = each dark view's darkest ink; bright + print
   #000000); bright + print --viz-1..6-contrast: var(--ink-darkest). POLARIS2 `--ink-darkest` per theme (daylight
   #000000; console/apollo/jarvis var(--panel) = the dark label ink); daylight --lane-2/5/6-ink: var(--ink-darkest).
P3 JS: the three painters put `--bar-ink` on an item's group ONLY when L.date_runs; else no style attribute (main's
   DOM; the sheets' var(--bar-ink, <2.2 ink>) falls back to main's ink).
P4 tests: bar_ink (3 candidates, no BELOW_AA, named failures, mutants); painters (3-candidate _inside_ink, print hues
   all >= 4.5 by name + mutant two-ink rule names C55A11/1F8A8A); POLARIS2 page-space browser (BELOW_AA gone; G20
   switch-off test + mutant); LODESTAR browser G20 test + mutant; links F4; compare page F3; tokens comment F6.
P5 proof: switch off -> browser DOM fills == pristine, 8 views/themes (scratch harness).
Assumptions: A1 every pair >= 4.5 with black in light views only (incl. pptx print with _INK 1C2330);
 A2 light/dark by ground luminance matches the list; A3 el() drops a null attribute (no style attr when off);
 A4 no other --bar-ink source (grep: only the 3 painters + 2 sheets' fallbacks); A5 fallback = main's computed fill;
 A6 pptx/pdf from lay.date_runs == from the global on built layouts; A7 F3/F4 fixes keep teeth.

## G20 PROOF HARNESS + RED (05:40Z)
scripts/g20_dom.py (48 slides: seed "D1c-paint-2026-12-02" 20 Timeline + 20 Compare, + the 4 page-space subjects x
2 kinds; each built in-process by the tree on PYTHONPATH, painted by THAT tree's painter + sheets: LODESTAR 4 views +
print media (bright), POLARIS2 4 themes; every SVG element: tag, ALL attributes incl. a group's style, text, getBBox,
computed fill/stroke/stroke-width/weight/paint-order/opacity/fill-opacity). scripts/g20_compare.py.
- out/pristine.json (wt-pristine): 432 slide-views, 200,440 elements, 81 s.
- RED (the claim false today): out/off-before.json = src-before (snapshot of wt-dates/src at 05:09Z (real), P2's painters)
  with --off vs pristine: attrs 19,566 differ (ALL `style` = the group's --bar-ink), computed style 207 (inside
  texts: lodestar bright 96, print 96, polaris daylight 15). Inside texts compared: 109 per view (names). = F2.

## STEP 1 DONE (06:00Z): JS (G20) + sheets (G19) + the token test
- JS (same-line edits above the pins; node --check x3 = 0; axisTitles still at 162 / 220): the item group carries
  style --bar-ink ONLY when L.date_runs (lodestar_slide.js:282, onepager.js:130, onepager_compare.js:178); comments
  updated (G19 three candidates, G20). el() drops a null attribute (read: all three el()).
- lodestar_tokens.css: :root --ink-darkest: var(--text-inverse) (each dark view's darkest text ink == its
  --accent-contrast: #070B11 / #000000 / #02110F); bright + print --ink-darkest: #000000 and --viz-1..6-contrast:
  var(--ink-darkest); comment F6 FIXED (named tests/lodestar/test_lodestar_bar_ink.py, which does not exist ->
  tests/web/test_onepager_bar_ink.py). sf-themes.css: --ink-darkest per theme (daylight #000000; console / apollo /
  jarvis var(--panel)); daylight --lane-2/5/6-ink: var(--ink-darkest). Sheet comments (lodestar_studio.css, app.css)
  say G19 / G20.
- tests/web/test_onepager_bar_ink.py REWRITTEN for G19 (P2's copy kept: build/D1c-paint/test_onepager_bar_ink.P2.py):
  three candidates (dark label ink, white, --ink-darkest); a view is LIGHT by its ground's luminance (> 0.5: exactly
  bright, print, daylight - asserted); darkest must be black in a light view, the dark label ink in a dark one;
  every pair's ink token = the max-ratio candidate and >= 4.5, else (view, hue, problem) - BELOW_AA REMOVED.
  PINS MOVED: ::test_every_text_inside_a_bar_takes_the_higher_contrast_ink -> ..._highest_contrast_ink (assert
  verdicts == []; was: wrong == [] and below == BELOW_AA's 4 pairs) - why: G19 closes the four; ::test_the_inks_are_
  what_this_module_says_they_are (bright/print darkest x6, daylight darkest on 2/5/6, pinned by the token WRITTEN;
  lowest ratios bright/print 4.85, daylight 4.78); ::test_mutation_an_ink_that_is_not_the_higher_one_is_named ->
  ..._highest_one_... (bright white -> {1..6} was {1,2,3,4,6}; + G9's label ink in bright -> {1..6}; daylight white
  -> {2,5,6} was {5}). NEW ::test_mutation_without_the_darkest_ink_the_short_pairs_are_named [bright 5: 4.33, print
  5: 4.33, daylight 2: 4.33 / 6: 4.15] (the "no candidate reaches 4.5" path named by view and hue) and
  ::test_mutation_a_dark_views_darkest_ink_set_to_black_is_named.
  GREEN: 12 passed (0.21 s). RED: (a) vs P2's sheets (sbx-before -> src-before): fails (KeyError --ink-darkest +
  the words pin); (b) SHEET MUTANTS on disk (scripts/sheet_mutants.py, sandbox copies): g9-choices -> 7 named
  ('lodestar:bright', 1, 'its ink reads 5.57:1, not 6.33')...; daylight lane 6 white -> ('polaris:daylight', 6,
  'its ink reads 4.15:1, not 5.06'); bright darkest = #0C1420 -> ('lodestar:bright', 0, 'its darkest ink is ...');
  jarvis darkest black -> ('polaris:jarvis', 0, ...). Every mutant named.
- MATH NOTE: with BOTH black and white candidates no opaque hue can fall under 4.58:1 (the two ratios cross at
  luminance 0.179, 4.58 each) - so in a light view the "under 4.5" failure is reachable only by a mutation; in a dark
  view (darkest = the dark label ink) it stays reachable for a mid hue.

## F3 DONE (06:10Z) tests/web/test_onepager_compare_page.py
RED (as found): ::test_the_design_rows_hold_the_slide_the_summary_and_the_reading_block -> 1 failed (the raw "a bar's"
vs the page's bar&#x27;s). FIX: `import html`; the three explainer sentences are looked for as HTML,
html.escape(what/why) at l.206-210 and html.escape(how) in ::test_the_words_on_the_page_describe_the_new_rules
(l.492, same class, latent: its sentence has no apostrophe today). GREEN: 2 passed. TEETH (plugins/mut_f3.py, in
memory): page drops the apostrophe word -> the design-rows test FAILS; "how" altered -> the words test FAILS;
DATE_RUNS False (old sentences, no apostrophe) -> 2 passed (escape is the identity there).

## F4 DONE (06:20Z) tests/reports/test_onepager_links.py
RED (as found): ::test_labels_outside_their_bars_and_type_tags_glow_and_nothing_else_does -> 1 failed ("Finish date:
Concept ('3/1/27'): glow True, wanted False" + 2 more). FIX: new helper _date_runs(lay); _glow_errors puts every
date run's box ("Start date: <name>" / "Finish date: <name>") in `outside` (wants the glow) or `inside` (wants none,
and "a label inside its bar glows" if it does) by its *_inside; the test asserts each of its three slides carries a
date run beside its bar AND one inside (probe: route 3 out / 1 in, slipped 3/1, tagged 4/2; no duplicate names).
NEW ::test_mutation_a_date_run_with_the_wrong_glow_is_named [outside-without | inside-with] (pptx._Slide.text
patched in memory for the date boxes): named = exactly the affected boxes. GREEN: 5 glow tests passed.
NOTE: like P1's date-run tests, this test now presumes the switch ON (its precondition fails with DATE_RUNS False).

## CLOCK CORRECTION (written at 05:21Z by `date -u`)
The stamps 05:40Z / 06:00Z / 06:10Z / 06:20Z above were MY ESTIMATES and ran AHEAD of the real clock (attack F8's
error, repeated): the F4 entry was written at ~05:20Z real. From here every stamp is `date -u`.
- 05:21Z D1c-layout's plan (their notes l.38): Layout.date_runs / CompareLayout.date_runs: bool = False (last field),
  set to DATE_RUNS by both builders; ADDED_2_4 gains "date_runs". NOT LANDED yet.
- 05:21Z DONE meanwhile: pptx.py (_DARKEST "000000"; contrast_ink = max of white / _INK / _DARKEST, ties earlier;
  inside_ink(lay, hue) = contrast_ink(hue) if lay.date_runs else white; the unused `_onepager` import dropped;
  docstrings), pdf.py (inside_ink(lay, hue) x2; docstrings). test_onepager_painters.py edited (P1's copy kept:
  build/D1c-paint/test_onepager_painters.P1.py) - pins listed when run.
- (05:24Z, date -u) SANDBOX build/D1c-paint/src-field = wt-dates/src + a stand-in field (date_runs: bool =
  field(default_factory=lambda: DATE_RUNS) on both layouts) to exercise my painters before D1c-layout's field
  lands; EVERY result on it is re-run on the real tree once the field lands.
  painters' tests on src-field: 2 failed / 40 passed of the date-run subset -> fixed TWO TEST bugs: (1) the
  amber-name mutation's match "B8860B" -> _BLACK_HUES (the first named name is now on the orange); (2) the
  layout-switch test needed a slide with a black-hue inside text BOTH ways (probe: compare 2 = 2 on / 3 off;
  timeline 4 = 10 / 6; the Timeline long-lanes list has none switched off) -> _BOTH_WAYS. -> green.
  RED vs P1's painters (src-field-p1 = src-field with src-before's pptx.py/pdf.py): 12 failed / 6 passed of the
  G19/G20 subset: the run-cell test on 4 subjects (inside runs on C55A11/1F8A8A/B8860B expect black), three inks,
  print hues ({C55A11: 4.335, 1F8A8A: 4.15}), the take-black mutant, a-name-inside [timeline], the layout-switch
  test x2, the two mutation tests (signature / no _DARKEST).

## BROWSER TESTS (05:29Z, date -u) - on the sandbox src-field (stand-in field); re-run on the real tree later
- tests/lodestar/test_lodestar_page_space_browser.py (P2's copy kept: build/D1c-paint/test_lodestar_page_space_
  browser.P2.py): NEW ::test_a_text_inside_a_bar_follows_the_switch_its_slide_was_laid_out_under[4 views x off/on]
  (Compare long-lanes; OFF: no g.lss-item carries a style, every text.is-in computed fill == computed
  var(--accent-contrast), in each view and, in Bright, under print media too; ON: every inside fill == its hue's
  var(--viz-N-contrast); Bright ON = rgb(0,0,0) vs main's rgb(255,255,255)); NEW ::test_mutation_a_painter_that_
  sets_the_bar_ink_whatever_the_switch_is_named[bright|dark] (served lodestar_slide.js rewritten in memory to the
  pre-G20 line). GREEN 10 passed (6.1 s). RED vs P2's painters (src-field-p2 = src-field + src-before's 3 JS +
  4 CSS): 7 failed - all 4 switch-off cases ("dark: a group carries '--bar-ink:var(--viz-3-contrast)'" ...),
  bright-switch-on (P2's tokens, not G19's black), the 2 mutation twins (their anchor is not in P2's script).
- tests/web/test_onepager_page_space_browser.py (P2's copy kept): BELOW_AA REMOVED (pin moved: the two daylight
  lanes were excused at 4.33 / 4.15); _ink_problems names any inside text under 4.5:1 with its theme. NEW
  ::test_with_the_switch_off_a_text_inside_a_bar_keeps_mains_ink[4 themes x compare/timeline] (Compare long-lanes;
  Timeline population list 4 - the Timeline long-lanes list sets NO inside name switched off: first run 4 failed
  "0 >= 2", a TEST bug, fixed by _SWITCHED_OFF_CASES; the session's onepager_cache emptied before/after - the
  cache key does not carry the switch) + ::test_mutation_a_painter_that_sets_the_bar_ink_whatever_the_switch_is_
  named[daylight|console] (served onepager_compare.js rewritten: groups named in both themes, inside names
  recoloured in daylight only). GREEN 16 passed (20 s, incl. the 4-theme G19 render test and its 2 mutants). RED
  vs P2's painters: 11 failed - G19 [daylight] "operator: daylight: op-date op-finish-date op-date-in '6/20/27' on
  --lane-2: 4.33:1" (the operator's template pair's Lander finish); all 8 switch-off cases ("console: a group
  carries '--bar-ink:var(--lane-1-ink)'" ...); the 2 mutation twins (anchor absent).
- (05:31Z) studio browser contrast / halo / lower-ink subset on src-field: 15 passed (P2's G9 sweep holds with G19).
- (05:32Z) G20 PROOF on the sandbox: out/off-field.json (src-field, --off; layouts carry date_runs False) vs
  out/pristine.json: 432 slide-views, 200,440 elements, 981 inside texts (109 per view/theme), DIFFERENCES 0 (no
  attribute - group style included -, no text, no box, no computed fill/stroke/width/weight/paint-order/opacity).
  The RED of the same instrument: off-before (P2's painters) 19,566 attrs + 207 computed styles. Re-run on the real
  tree once D1c-layout's field lands.

## ON THE REAL TREE (D1c-layout's field present in both builders: onepager.py 69ddecbb, onepager_compare.py 79ac8474)
- (05:35Z) field check: layout_json / compare_layout_json carry "date_runs" True (switch on) / False (off), both
  kinds; ADDED_2_4 ends with "date_runs".
- (05:35Z) `python -m mypy src/` (strict, 190 files): Success, exit 0 (pptx's lay.date_runs typed).
- (05:35-05:39Z) my four non-browser files (test_onepager_painters.py, test_onepager_links.py,
  test_onepager_compare_page.py, test_onepager_bar_ink.py): 195 passed in 239.8 s, exit 0 (out/real-files-1.log).
- (05:39-05:43Z) G20 PROOF ON THE REAL TREE: snapshot build/D1c-paint/src-real-1 (pptx b9bed81a, lodestar_slide.js
  24b7d4ff) --off vs out/pristine.json: 432 slide-views (LODESTAR 4 views + print, POLARIS2 4 themes; 48 slides),
  200,440 elements, 981 inside texts: DIFFERENCES 0 (attributes incl. group style, text, box, computed
  fill/stroke/width/weight/paint-order/opacity). CONTROL switch ON (out/on-real-1.json) vs pristine: 423 slide-views
  differ in element count (the runs), the other 9 (one run-less slide x 9) in 36 group styles (--bar-ink) - the
  instrument sees an ON slide.
- (05:43Z) G19/G20 browser subsets on the REAL tree: 26 passed (LODESTAR 10 + POLARIS2 16) in 23 s.
- (05:44Z) Python 3.10.20 (/root/.local/bin/python3.10 -I, src-real-1): pptx + pdf import; contrast_ink = black
  on C55A11 / B8860B / 1F8A8A, white on the other seven; a two-item layout: switch on lay.date_runs True,
  inside_ink(lay, B8860B) 000000; off: False, FFFFFF; deck 8,207 / 8,142 B, PDF 2,499 / 2,468 B.
- (05:44-05:47Z) RENDERED AND LOOKED (scripts/shots.py -> build/D1c-paint/shots/, DSF 2; inside.json = every inside
  text's computed fill): LODESTAR 4 views + print, POLARIS2 4 themes, compare-0 (the template pair: the Lander
  finish "6/20/27" inside) and compare-2 (names inside), switch ON and OFF. ON: Bright / print / daylight-black-lanes
  rgb(0,0,0); daylight white lanes rgb(255,255,255); dark views their 2.2 ink (dark 7,11,17; contrast 0,0,0;
  console 2,17,15; polaris console 14,21,34; apollo 12,15,9; jarvis rgba(7,25,40,.8)). OFF: Bright / print /
  daylight WHITE (main's), dark views unchanged. Looked at: lodestar-bright-c0-on-zoom0 (black 6/20/27 on cyan),
  polaris-daylight-c0-on-zoom0 (bold black 6/20/27 on the orange - was white 4.33), polaris-daylight-c2-on-zoom0
  (black name on the orange), lodestar-bright-c2-off-zoom0 (white name, main's), lodestar-bright-c2-on (whole slide:
  every inside name / date black and legible).
- (05:46Z) STATICS: `ruff check .` (whole tree) exit 0 "All checks passed!"; `ruff format --check` my 8 files: already
  formatted; bandit -q pptx.py pdf.py exit 0; node --check lodestar_slide.js 0 / onepager.js 0 / onepager_compare.js
  0 (one per call); line pins + sheet tests (test_dd_line_ledger, test_r11_panel_contract, test_home_shell,
  test_target_and_theme): 93 passed. mypy src/ strict: Success (05:35Z).
- D1c-layout: G20 FIELD LANDED (their notes step 4, 05:31-05:46Z); onepager.py changed again at 05:44:44 (their
  speed fix; now cdd3368d) - my final runs wait for their last product edit.
- (05:46-05:50Z) FINAL non-browser files once (onepager cdd3368d / compare 79ac8474 / pptx b9bed81a / pdf 6f6ccd5a):
  test_onepager_painters.py + test_onepager_painters_render.py + test_pdf_export.py + test_onepager_links.py +
  test_onepager_bar_ink.py + test_onepager_compare_page.py -> `2 failed, 281 passed in 192.41s` - the two are the
  container's pdfdetach reds named by STAGE-RULES (test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes,
  test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants), red on pristine main too. (out/final-nonbrowser.log)
- (05:50Z) FINAL tests/lodestar/test_lodestar_studio_browser.py once: `55 passed in 50.04s`, exit 0.
- (05:51Z) FINAL tests/web/test_onepager_links_browser.py + test_onepager_browser.py + test_onepager_compare_browser.py
  once: `58 passed in 37.18s`, exit 0.
- (05:51-05:56Z) FINAL tests/lodestar/test_lodestar_page_space_browser.py once (incl. the 648-slide census and my 10
  G19/G20 cases): `41 passed in 279.57s`, exit 0 (out/final-ls-pagespace.log).
- (05:56-06:01Z) FINAL tests/web/test_onepager_page_space_browser.py once (incl. the population census in the
  shipped face AND Arial - [timeline-arial] / [compare-arial] PASS now, D1c-layout's name air - and my 16
  G19/G20 cases): `42 passed in 278.31s`, exit 0 (out/final-op-pagespace.log).
- (06:01-06:03Z) FINAL G20 DOM PROOF on the final snapshot build/D1c-paint/src-real-2 (onepager cdd3368d, compare
  79ac8474, pptx b9bed81a, pdf 6f6ccd5a, lodestar_slide.js 24b7d4ff, onepager.js a7f72c7e, onepager_compare.js
  68df3164, lodestar_tokens.css 326e2e19, sf-themes.css 09caaad6, lodestar_studio.css 4e9de538, app.css fcabe8ad)
  --off vs pristine: 432 slide-views, 200,440 elements, 981 inside texts: DIFFERENCES 0.
- (06:03-06:07Z) EXPORTS switch-off (P1's build/D1b-P1/switch_off.py + cmp_digests.py, re-run by me, pristine
  re-generated by me): 648 slides x 4 files (deck, deck+record, PDF, PDF+payload): 0 differ from pristine.
  CONTROL switch ON: 2,452 files differ on 613 slides (the 35 run-less slides equal) = P1's control.
- (06:07Z) FINAL statics: mypy src/ strict Success (190 files) exit 0; `ruff check .` All checks passed (exit 0).
- (06:09Z) EXPORT PIXELS (scripts/ink_pixels.py = P1's probe, inside_ink(lay, hue); 288 dpi; PDF export and the deck
  through LibreOffice 24.2 + pdftoppm): compare-5 (dense): the 3 amber B8860B inside runs #000000, the others #FFFFFF
  = the painter's ink; compare-0 (the operator's TEMPLATE pair): the Lander finish "6/20/27" on C55A11 #000000 in
  both renders (was white, 4.33:1); compare-2: white runs on 3A7D44 / 7B3F9E as painted.
- F6 VERIFIED: every test path named in my sheets / scripts / pptx / pdf exists (tests/web/test_onepager_bar_ink.py,
  tests/lodestar/test_lodestar_page_space_browser.py, tests/reports/test_onepager_painters.py,
  tests/reports/test_pptx_libreoffice_interop.py); "test_lodestar_bar_ink" appears nowhere.

## STAGE D1c-paint — WHOLE (06:10Z, date -u): DONE. Nothing in progress. Nothing committed (the lead commits).
FILES CHANGED (mine): src/schedule_forensics/reports/pptx.py, reports/pdf.py, web/static/lodestar_slide.js,
onepager.js, onepager_compare.js, lodestar_tokens.css, sf-themes.css, lodestar_studio.css (comment), app.css
(comment); tests/web/test_onepager_bar_ink.py, tests/reports/test_onepager_painters.py,
tests/reports/test_onepager_links.py, tests/web/test_onepager_compare_page.py,
tests/web/test_onepager_page_space_browser.py, tests/lodestar/test_lodestar_page_space_browser.py.
Backups of the stage-start copies: build/D1c-paint/*.P1.py / *.P2.py, src-before/ (the whole src as found, copied 05:09Z).
NOT touched: onepager.py / onepager_compare.py (D1c-layout's), page_space_oracle.py, page_space_painters.py,
test_lodestar_studio_browser.py, lodestar/LODESTAR.pyz (its 2 lockstep tests stay red until the lead rebuilds).
READINGS / DEVIATIONS: (1) G19's darkest ink in a DARK view = that view's dark label ink (LODESTAR --text-inverse
== --accent-contrast; POLARIS2 --panel), not black - "(#000000 where the view is light)"; one token per view
(--ink-darkest) reverses it. (2) In a LIGHT view black always beats any other dark ink, so the "dark label ink"
candidate never wins there: Bright / print go #0C1420 -> #000000 on five hues (and green white -> black), daylight's
amber #16202E -> black. (3) pptx/pdf take the switch from the LAYOUT (lay.date_runs) like the browser, not from
the module global at paint time (inside_ink(lay, hue): signature changed). (4) F4's fixed glow test presumes the
switch ON (as P1's date-run tests do). (5) F3: the page's escaping is html.escape; the test now expects HTML.
UNVERIFIED: real PowerPoint / Acrobat / Calibri; Windows / macOS browsers; the pyz (not rebuilt, as briefed);
LibreOffice pixels only on compare-0/2/5 (XML + stream tests hold every subject).
