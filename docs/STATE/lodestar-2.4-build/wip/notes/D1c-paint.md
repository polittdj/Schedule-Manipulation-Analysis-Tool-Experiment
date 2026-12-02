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
- RED (the claim false today): out/off-before.json = src-before (snapshot of wt-dates/src at 05:35Z, P2's painters)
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
