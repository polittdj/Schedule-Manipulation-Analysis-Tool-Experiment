# D1b-P2 — the three JavaScript painters and their colours (notes, written as I go)

Agent label: "D1b-P2 js + colours" (wf_fe65e557-4c1, agent-a53c85eafb3faa325). Started 2026-12-02 02:48Z.
No predecessor: the notes file did not exist; `agent_tail.py --list` shows only this agent under that label.
Model: Opus 5.5 (the session's current model).

Worktree: /tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/wt-dates (branch wip/dates-2-4)
Pristine: /tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/1eaa49fa-a386-5323-a882-02cf8bd1bf72/scratchpad/wt-pristine

## Status

- [x] step 0: read CONTRACT.md, STAGE-RULES.md
- [x] step 1: read D1-L / D1-O / D1-R / D1-measure notes; DESIGN-SYSTEM.md; ui-change skill (02:55Z)
- [x] step 2: read the three JS painters, the layout diff (place_runs, Placed fields), the oracle's date
      rules, page_space_painters.py (role maps), the two page-space browser modules, the studio browser
      module's halo + contrast sweeps, the token files (lodestar_tokens.css, sf-themes.css, app.css) (03:05Z)
- [ ] step 3: plan + QC-3 attack on the plan (IN PROGRESS)

## Facts found while reading (03:05Z) — each to be verified by running before it is built on
- LINE PINS on the POLARIS2 painters: tests/web/test_dd_line_ledger.py TIME_AXIS ("onepager.js", 162),
  ("onepager_compare.js", 220) and tests/web/test_r11_panel_contract.py AXIS_CALL_SITES (same lines + md5 of
  the axisTitles call). => edits ABOVE those lines must be same-line-count; new helpers go BELOW them
  (function declarations hoist inside the IIFE) — the ADR-0460 pattern the ui-change skill names.
- Mutation ANCHORS in the served scripts (tests rewrite them): lodestar_slide.js `function ownRows(p) {...}`,
  `function labelY(p) {...}`, `L.today_label_x, L.today_label_anchor, L.today_gaps);`,
  `header(L.title_lines, L.title, L.title_pt || 15, L.title_y, "lss-title");`, the year-label line,
  `function fitAll(fits) { fits.forEach(function (f) { squeeze(f[0], f[1], f[2]); }); }`,
  `    svg.appendChild(items);\n`; onepager.js `var own = !!(p.lines && p.lines.length), lines`, year line;
  onepager_compare.js `slideMarker(SFGantt.dataDateLine(`, the title header line, its fitAll line, year line.
  lodestar_studio.css anchors: `.lss-lane-name{...}`, `.is-st-start-moved,.is-st-duplicate-name,.is-st-ambiguous{`,
  `.lss-sum-text{...}`, `.ls-table-wide{white-space:nowrap}`. KEEP ALL BYTE-EQUAL.
- tests/reports/page_space_painters.py LODESTAR_ROLES / POLARIS_ROLES map a painted class to an oracle role
  (first match wins). The runs need classes mapped to "start-date" / "finish-date" (oracle START_ROLE /
  FINISH_ROLE). The PDF/PPTX side (pdf_scene) matches by characters, needs no map => the two DOM maps are mine
  (not in the brief's owned list; necessary: "role maps are extended, never bypassed").
- The studio's _SVG_SWEEP judges an INSIDE text against the slide's ground, not its bar: a blind spot for G9
  (an inside text in dark ink on a dark slide would read 1.1:1 to it). The sweep must take the bar under it.
- G9 applies to EVERY text inside a bar (contract), i.e. the inside NAME too ("an activity draws THREE runs ...
  and its name" — the name is a run). LODESTAR's inside label today: --accent-contrast (dark in Dark/Contrast/
  Console, WHITE in Bright and print); POLARIS2's: --panel (dark in console/apollo, translucent dark in jarvis,
  WHITE in daylight). pptx: white (_WHITE) inside, _INK 1C2330 outside.
- Page sentences that describe the label (grep, 03:05Z): web/onepager.py slide_sentences "Every bar is
  labelled with its name and its start and finish dates, every diamond with its name and its date" (Polaris2
  takeaway line AND LODESTAR's studio); web/onepager.py panel read-me "each labelled with its name and its
  dates"; web/onepager_common.py COMPARE_EXPLAINER[0] "drawn solid and labelled with its own dates"
  (chrome._EXPLAINERS + LODESTAR "How to read this"); web/onepager_compare.py _RULES "its label carries the
  item's own dates" (also LODESTAR _RULE_PARAS at import), compare sub "labelled with its own dates", compare
  panel read-me "every item labelled with its name and its own dates". docs/DESIGN-SYSTEM.md §7c rule (2)
  "a label carries the item's own dates — Name (m/d/yy – m/d/yy) for a bar" is a DOC (stage F's), flag only.
- [ ] step 4: implement painters
- [ ] step 5: contrast tokens (G9) computed per hue per view
- [ ] step 6: sentences on the pages
- [ ] step 7: browser tests pins
- [ ] step 8: render + look; switch OFF = pristine DOM
- [ ] step 9: browser test files once each + census module

Exact next step: step 1.

## G9 contrast table, measured from the tokens as they stand (03:10Z)
Script: build/D1b-P2/scripts/contrast_table.py (reads lodestar_tokens.css / sf-themes.css, resolves var() per
view, WCAG 2 relative luminance; no product code). Output saved: build/D1b-P2/contrast-before.txt.
- LODESTAR Dark / Contrast / Console: the dark ink (--text-inverse, == --accent-contrast, the 2.2 inside ink)
  wins on all six hues, >= 7.07:1. => G9 = 2.2's ink there, no visual change.
- LODESTAR Bright and print (print = Bright's values): dark ink --text-primary #0C1420 wins on --viz-1/2/3/4/6
  (5.57 6.69 5.18 4.61 4.86); --viz-5 (green-600 #1B8B4F): dark 4.27, white 4.33 -> white, BELOW 4.5. FINDING.
  (2.2 set white on all six in Bright/print: 3.32 2.76 3.57 4.01 4.33 3.80.)
- POLARIS2 console / apollo / jarvis: the 2.2 inside ink --panel (knock-out) wins everywhere: console >= 5.73,
  apollo >= 7.89, jarvis (translucent rgba(7,25,40,.8), composited over the bar) >= 5.17. --bg would be higher.
- POLARIS2 daylight (2.2: --panel = WHITE on every lane): G9 picks --ink #16202E on lane-5 #b8860b (5.04; white
  3.25 — the "3.25:1 on the amber hue" G9 names) and white elsewhere; lane-2 #c55a11 (white 4.33, ink 3.78) and
  lane-6 #1f8a8a (white 4.15, ink 3.95) are BELOW 4.5 with either ink. FINDING. pptx.LANE_PALETTE == daylight's
  ten hues, so the print table (D1b-P1's) meets the same two with _INK 1C2330 / white.
- DEFINITION taken (one rule both programs): "the view's dark label ink" = the view's 2.2 inside-label ink where
  that ink is dark (LODESTAR --accent-contrast/--text-inverse in Dark/Contrast/Console; POLARIS2 --panel in
  console/apollo/jarvis), else the view's label ink (LODESTAR --text-primary in Bright/print; POLARIS2 --ink in
  daylight) — the pptx analogue: 2.2's inside ink is white, so the dark candidate is _INK.

## PLAN (03:20Z) and its QC-3 attack
Build:
1. lodestar_slide.js — dateRuns(g, L, fits, p): per run with label+x, a <text class="lss-date lss-date-start|
   lss-date-finish [is-in]"> at (start_x|finish_x, y + 0.35 em), text-anchor = the layout's anchor, font-size
   label_pt, outside: the label's halo (stroke-width 0.42 em); fits [t, start_w|finish_w, tol]; drawn after
   the check, before the name. The item <g> gets style "--bar-ink:var(--viz-K-contrast)" (K = its hue).
   extent() takes the runs (hit area). laneHue() factored out of laneColor().
2. onepager.js / onepager_compare.js — the same, as class "op-date op-date-start|op-date-finish [op-date-in]",
   with SAME-LINE-COUNT edits above the line pins (group style on the group's line; the dates() call on an
   existing line) and the helpers BELOW the axisTitles call site (hoisted).
3. Tokens: lodestar_tokens.css --viz-1..6-contrast in :root (dark views: var(--accent-contrast)), the Bright
   block and the print block (per hue: var(--text-primary) or #FFFFFF by the G9 rule); sf-themes.css
   --lane-1..10-ink per theme (console/apollo/jarvis var(--panel); daylight var(--ink) on lane 5, #FFFFFF else).
   lodestar_studio.css `.lss-label,.lss-date{...}` `.lss-label.is-in,.lss-date.is-in{fill:var(--bar-ink,...)}`;
   app.css `.op-label,.op-date{...}` `.op-label-in,.op-date-in{fill:var(--bar-ink,var(--panel));...}`.
4. page_space_painters.py role maps: lss-date-start/-finish, op-date-start/-finish -> start-date/finish-date.
5. Sentences (switch-aware): web/onepager.py slide_sentences + read-me (render time, read op.DATE_RUNS);
   web/onepager_compare.py compare sub + read-me (render time) and _RULES (import time — LODESTAR reads its
   paragraphs at import); web/onepager_common.py COMPARE_EXPLAINER (import time — identity-pinned in chrome).
6. Tests: a token-level G9 test (new); the studio's _SVG_SWEEP judges an inside text against its bar; the
   halo checks (LODESTAR _HALO, POLARIS2 _ZORDER) cover the runs; a POLARIS2 inside-ink check per theme;
   witness pins moved by name where the dates moved them.
Load-bearing assumptions (status):
 A1 the ten fields reach the painters in the JSON, both slides — VERIFIED 03:12Z (operator pair: Lander has
    start beside + finish INSIDE on Compare; MET beside/beside).
 A2 the DOM census goes red while the painter draws no run — VERIFIED 03:14Z: test_the_slide_as_painted_keeps_
    the_page[compare-operator] `assert 61 == 65` (4 run texts in the model, none painted), 1 failed in 2.78s.
 A3 an end-anchored SVG text's measured advance end == its x (the oracle's 5.0 +- 0.1 gap) — UNTESTED, the
    census after the build decides.
 A4 Plex Sans 400 dates fit start_w / finish_w (no squeeze) — UNTESTED, the population census decides.
 A5 --bar-ink on the item <g> inherits to its texts in Chromium SVG — UNTESTED, computed style decides.
 A6 the line pins hold under same-line-count edits — UNTESTED, test_dd_line_ledger + r11 decide.
 A7 switch OFF: text + boxes of the slide DOM == pristine — UNTESTED, the page diff decides.
 A8 "dark label ink" = the darker of {the view's 2.2 inside ink, its label ink} — a READING (documented), not
    testable; recorded for the lead.

## BUILD LOG (newest last)
- 02:58-03:03Z (real clock; earlier stamps in this file were estimates, +~20 min) BUILT (not yet verified): lodestar_slide.js (laneHue/laneInk, RUNS/runSpan, dateRuns, extent takes
  the runs, item <g> style --bar-ink); lodestar_studio.css (.lss-label,.lss-date / .is-in -> var(--bar-ink));
  lodestar_tokens.css (--viz-1..6-contrast in :root, Bright, print); sf-themes.css (--lane-1..10-ink, 4 themes);
  app.css (.op-label,.op-date / .op-label-in,.op-date-in -> var(--bar-ink,var(--panel))); onepager.js +
  onepager_compare.js (group style + dates() call on EXISTING lines; laneInk()/dates() BELOW the axis call site —
  axisTitles still at 162 / 220). node --check: all three exit 0. Every mutation anchor present once.
- 03:04Z COORDINATION: D1b-P1 had ALREADY extended tests/reports/page_space_painters.py's role maps (its P-a,
  03:16Z) with the classes lss-start-date / lss-finish-date and op-start-date / op-finish-date (listed before the
  label's) and pinned them in tests/reports/test_onepager_painters.py::test_the_dom_role_maps_read_a_bars_date_runs_
  by_their_own_classes. I RENAMED my run classes to those (I had lss-date-start...). So page_space_painters.py is
  NOT edited by me. Runs carry: "lss-date lss-start-date [is-in]" / "op-date op-start-date [op-date-in]" (the
  shared lss-date / op-date class is the styling hook; the label class is NOT carried — a date is not a label).
- 03:05Z GREEN (run by me): tests/lodestar/test_lodestar_page_space_browser.py::test_the_slide_as_painted_keeps_the_page
  -> 8 passed in 5.62s (was RED 61 == 65 before the build: A2). So A3 holds on the 8 subjects (each outside run's
  measured gap 5 +- 0.1, each inside run 2 +- 0.1 in, oracle date rules on MEASURED boxes), no squeeze, strings,
  baselines and sizes = the model's.
- 03:05:50-03:07:57Z GREEN: ...::test_no_painted_slide_of_the_population_has_a_fault_or_needs_the_squeeze -> 2 passed
  in 126.42s: 648 slides painted WITH runs, no fault, NOT ONE squeeze (A4 holds for LODESTAR's vendored Plex Sans).
- 03:08:12-03:10:28Z the rest of tests/lodestar/test_lodestar_page_space_browser.py (switch ON, my painter):
  `7 failed, 22 passed, 2 deselected` — every red is a WITNESS or a STRING the dates moved (layout), none a painter
  fault: (1) ..._ignores_the_labels_own_row_: timeline "long-lanes" has 0 labels on rows of its own now;
  (2) ..._two_line_cap_restored_: on COMPARE the long-lanes pair's names are set at 6.5 pt (2.2: 6.572 — the rows the
  dates moved), so the 90-char name is cut "Flight Softwar…" not "Flight Software Verificatio…" (probe
  scripts in build/D1b-P2/scripts; Timeline's cut unchanged); (3) ..._variance_run_restored_: the moved rows' labels
  are names now ("Uncrewed Lander Campaign", "MET Testing"); (4-7) the two _UNDER witnesses (compare 0, timeline 31)
  set no label on rows of their own now.
- 03:12Z witness search (build/D1b-P2/scripts/witnesses.py, dates ON): Timeline _UNDER shape: ONLY timeline-111
  (row_h 67.083); Compare: NONE (D1-R and D1b-P1 found the same). Timeline slides with exactly one label on rows of
  its own: 25 (15, 16, 33[2 lines], 39, 46, 51, ... 111).
- 03:14Z hand-made Compare witness (build/D1b-P2/scripts/compare_witness.py): the TEMPLATE pair (compare-000) with
  the Lander campaign (UID 103) named "Uncrewed Lander Campaign Integrated Descent Stage" (49 chars) -> exactly one
  label on rows of its own, ONE line, row_h 67.08, 14 pt, label_x == its bar's x0 372.05 (bar 372.05..450.97),
  start beside, finish INSIDE. Names of 35..60 chars all qualify (n = 4..7 words), so 49 sits mid-range.
- 03:13-03:20Z PINS MOVED BY NAME in tests/lodestar/test_lodestar_page_space_browser.py (all with a dated comment):
  * ::test_mutation_a_painter_that_ignores_the_labels_own_row_is_named — witness timeline "long-lanes" (2) ->
    pop.timeline_cases()[111] (sets 0 labels on rows of its own with the dates at the bar; 111 sets exactly one).
  * ::test_mutation_the_two_line_cap_restored_paints_cut_swimlane_names_by_name — the cut tail per kind:
    timeline "Flight Software Verificatio…" (unchanged), compare "Flight Softwar…" (names at 6.5 pt, 2.2 6.572).
  * ::test_mutation_the_variance_run_restored_overflows_its_row_and_is_named — moved == ["Boots 1 (6/27/27)",
    "Uncrewed Lander Campaign", "MET Testing"]; squeezed labels "... −25 cal d" / "MET Testing +30 cal d"; the dense
    pair's fault set gains "date_run_on_text" (measured: the one landing run lies on the next item's start date,
    build/D1b-P2/scripts/probe_variance.py output: date_run_on_text 1, named).
  * _UNDER = {"compare": 0 + _UNDER_NAME (hand-made, template pair, UID 103 named "Uncrewed Lander Campaign
    Integrated Descent Stage"), "timeline": 111} (was {compare 0, timeline 31}); docstring "rows 67 pt apart".
  RESULT 03:14:12-03:14:17Z: the 6 witness tests `6 passed`; 03:20Z variance test `1 passed`. ruff check + format OK.
  RED for these moved pins: TO DO against a src-off tree (DATE_RUNS = False) — the old witnesses/strings return there.
- 03:22-03:33Z SENTENCES (switch-aware; web/onepager_common.py gains dates_at_the_bar(), reading op.DATE_RUNS when
  asked): web/onepager.py takeaway line ("Every bar carries its name, its start date at its left end and its finish
  date at its right end — beside the bar, or inside it where there is no room beside it (a bar with no room for its
  dates either way keeps both after its name); every diamond carries its name and its date") and panel read-me;
  web/onepager_compare.py sub ("an unchanged item is drawn once, with its own dates, a bar's start at its left end and
  its finish at its right end"), panel read-me, and _RULES ("— it writes each item's own dates, a bar's at its two
  ends and a diamond's after its name —", filled at IMPORT: LODESTAR reads the paragraphs at import);
  web/onepager_common.py COMPARE_EXPLAINER[0] (at IMPORT: chrome._EXPLAINERS holds the tuple by identity).
  PROOF (build/D1b-P2/scripts/page_words.py, the four texts incl. both page bodies less the JSON blob):
  wt-dates with DATE_RUNS False == wt-pristine BYTE-EQUAL (cmp, 03:31Z); with True the five sentences differ as above.
- PIN MOVED: tests/web/test_onepager_surface_uid.py::test_the_takeaway_lines_describe_the_labels_and_the_matching_
  as_drawn — "its name and its start and finish dates" in timeline -> "its start date at its left end and its finish
  date at its right end" in timeline (and the old one NOT); NEW twin at its end: with op.DATE_RUNS False the old line
  returns. Comment at the rules test re-quoted. Module: 29 passed (03:33Z).
- 03:35-03:42Z NEW tests/web/test_onepager_bar_ink.py (G9 from the token files; WCAG typed in the test; one module for
  both programs — the CSS comments name it): 7 tests GREEN (`7 passed in 0.48s`). RED vs the PRISTINE sheets
  (sandbox build/D1b-P2/sbx-pristine-ink: the file + a src symlink to wt-pristine): `3 failed, 4 passed` (no ink
  token in any view). SHEET MUTANTS (sandbox build/D1b-P2/sbx-mut-ink, one token each): Bright --viz-3 -> white:
  named ('lodestar:bright', 3, 'its ink reads 3.57:1, not 5.18'); daylight --lane-5 -> white: named
  ('polaris:daylight', 5, '3.25:1, not 5.04'); print --viz-5 -> label ink: named ('lodestar:print', 5, '4.27:1, not
  4.33') — 2 failed each (the rule + the words pin). In-memory twins (4 cases) name exactly the hues they break.
  BELOW_AA pinned: lodestar bright/print --viz-5 4.33; polaris daylight --lane-2 4.33, --lane-6 4.15 (FINDING).
- 03:45-03:52Z tests/lodestar/test_lodestar_studio_browser.py edited: _HALO also reads text.lss-date (+ "date" flag);
  _halo_problems(labels, dates="outside"|"inside") requires a date run there; test_outside_labels_... also loads the
  Compare EXAMPLE and checks its inside date (no halo); mutation param (".lss-date{paint-order:normal}", "halo:");
  NEW test_mutation_a_haloed_inside_date_is_named; _SVG_SWEEP reads an `is-in` text against its item's .lss-glyph
  (composited) — MOVED BY NAME with the reason; _contrast_failures appends "no text inside a bar to judge" when the
  Compare example sets none. VERIFIED (build/D1b-P2/scripts/example_inside.py): PRISTINE examples set NO text inside a
  bar (Timeline, Compare); with the dates at the bar the Compare example sets ONE: the Lander finish "6/20/27".
- 03:22:55-03:23:44Z the WHOLE studio browser module: `1 failed, 50 passed` — my own sample rule (the Compare example
  has an inside DATE but no inside NAME); _halo_problems(..., inside_label=False) for that slide -> 03:27Z the halo +
  wcag + pre-fix tests `11 passed`. NEW test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[bright|dark]
  (2.2's Bright ink white / the light label ink in Dark, injected): `2 passed` = both named by class + text.
- 03:30Z INSTRUMENT RED (build/D1b-P2/scripts/probe_old_sweep.py: the PRISTINE _SVG_SWEEP's JavaScript run on the
  built slide): the G9-correct inside date "6/20/27" reads 1.08 (dark) / 1.05 (contrast) / 1.01 (console) against the
  slide's ground -> the OLD sweep FAILS a correct slide; the NEW sweep (against the bar) passes all four. Comment fixed.
- 03:25:00-03:25:22Z tests/web/test_onepager_page_space_browser.py (all but the population): `6 failed, 16 passed` —
  the SAME witness/string classes as LODESTAR (compare cut tail, variance strings, the two _UNDER witnesses); the 8
  subjects through the app PASSED (runs painted where the layout put them, no fault, no squeeze, DD line ok).
  Pins moved by name exactly as in the LODESTAR module (same witnesses, same hand-made Compare pair) -> `7 passed`.
- 03:33Z NEW in that module: test_every_text_inside_a_bar_is_set_in_its_bars_contrast_ink[4 themes] (Compare operator
  + dense; every inside text's computed ink == its hue's --lane-N-ink, and >= 4.5:1 vs its bar but the BELOW_AA pairs at
  that very ratio) and test_mutation_a_text_inside_a_bar_in_the_lower_ink_is_named[daylight-dense white on lane 5 |
  console-operator light ink on lane 2]: `6 passed`. _open gained theme= (sf-theme init script).
  MEASURED (build/D1b-P2/scripts/probe_polaris_ink.py), inside texts per theme: console 6.59..10.68; apollo
  8.75..13.53; jarvis 5.17..8.16; daylight 4.33 (the TEMPLATE pair's "6/20/27" on lane 2 — the named shortfall: the
  operator's own example shows it) and 5.00..6.89 elsewhere. FINDING for the lead (the template pair in daylight).
- 03:27:47-03:31:33Z POLARIS2 population census (tests/web/test_onepager_page_space_browser.py::test_no_painted_slide_
  of_the_population_has_a_fault_or_needs_the_squeeze): [timeline-shipped] PASS, [compare-shipped] PASS,
  [timeline-arial] FAIL 3, [compare-arial] FAIL 2 — ALL `label_not_by_own_shape` of a NAME label, none a date-run rule,
  none an overlap, no squeeze:
    timeline-238-caps 'COMMUNICATIONS' 5.3 pt from item:14's diamond, 9.0 from its own shape;
    timeline-251-capacity 'Mission Review Harness Fire MRR' 4.8 from item:19's diamond, 5.0 from own;
    timeline-282-long-lanes+dense 'Procurement SRR' 4.8 from item:45's diamond, 5.4 from own;
    compare-084-long-lanes+dense+renames+reordered 'Structures Mechanism for Control' 6.1 from item:29's ghost, 6.2 own;
    compare-253-typical+renames 'Subsystem Design Navigation' 6.9 from item:3's diamond, 7.4 from own.
  MECHANISM (FINDING P2-F1, for the lead; not a painter error — the painter sets each text at the layout's anchor):
  the layout places the name 3 pt beyond its date's RESERVED cell (start_w / finish_w, sized in the widest face —
  for digits and "/" that is Plex Sans: 0.600 / 0.383 em against Helvetica/Arial 0.556 / 0.278). In Arial the
  date's INK is ~0.39-0.47 em shorter than its cell and hugs the bar (its anchor), so a gap of 3 + that slack opens
  between the name and its date; the oracle's F2 rule counts the item's own date runs at their MEASURED ink as "its
  shape", so a neighbour 4-6 pt from the name's far end is nearer than its own date. 2.2 had no such gap (the label
  stood 3 pt from its BAR, whose box no face changes). LODESTAR (Plex, the reserving face) is clean (648 slides).
  One-place remedies, the lead's to rule: the oracle takes a date run's share of "its own shape" at its widest-face
  extent (`_widest(t, anchor, LABEL_FACES)`, as it already judges a run's containment); or the layout keeps air
  beyond the name too. The two [*-arial] census cases stay RED (painter-independent).
  MECHANISM CHECK (QC-1; build/D1b-P2/scripts/arial_mechanism.py, no browser: the oracle judges each slide with every
  label and date run set in HELVETICA from its anchor): at the dates' Helvetica INK the oracle names
  label_not_by_own_shape on timeline-238 / 251 / 282 and compare-253 (4 of the 5, same labels, same neighbours); with
  the dates at their RESERVED cell it names none. compare-084 (6.1 vs 6.2 pt in the browser — 0.1 pt) does not
  reproduce on the Helvetica table: Arial and the table differ by a hair there. Mechanism SURVIVED.
- 03:33:38-03:34:06Z tests/web/test_onepager_links_browser.py (edited: _ZORDER reads `.op-label, .op-date` with a
  date/inside flag; the z-order test requires a date run beside its bar on both pages; mutation param "no date halo")
  -> `45 passed in 27.04s` (the date-halo mutant named).
- 03:34Z tests/web/test_onepager_browser.py `4 passed`; tests/web/test_onepager_compare_browser.py `9 passed`;
  tests/web/test_onepager_caption_browser.py `2 failed, 1 passed` — test_the_data_date_captions_box_clears_the_last_
  band_on_both_pages[3] and [40] (box_top 495.978 vs band_y1 496.5 on /onepager) — IDENTICAL on the PRISTINE checkout
  (run 03:35Z from wt-pristine: same 2 failed, same numbers): this container's face for the 6-px caption, not this
  stage. Named, not chased.
- 03:35Z RED CONTROLS vs build/D1b-P2/src-off (= wt-dates/src with DATE_RUNS = False; one pytest each):
  * LODESTAR page-space (the 7 moved): `4 failed, 3 passed` — red: two_line_cap (compare tail), variance_run (2.2
    labels), _UNDER[timeline] x2 ("the line starts under the bar"); still green: own_row (timeline-111 sets exactly one
    such label in 2.2 too) and _UNDER[compare] x2 (the hand-made pair takes rows of its own in both) — their teeth are
    their own mutation twins (label_drop = row_h; labelY = p.y), which stay in the module.
  * POLARIS2 page-space (7 moved + 6 new): `10 failed, 3 passed` — red: cut tail, variance strings, _UNDER[timeline] x2,
    the G9 render test x4 ("0": 2.2 sets no text inside a bar on these subjects — the found >= 4 guard), the two lower-
    ink mutations (nothing to name).
  * surface_uid takeaway: `1 failed` (the new sentence absent with the switch off).
  * studio halo / wcag / lower-ink: `9 failed, 2 passed` — "sample: no date run outside a bar" / "... inside a bar",
    "<view> compare slide: no text inside a bar to judge" x4, the two lower-ink mutations; green: the two label-halo
    mutations (labels exist either way).
- 03:36:23-03:36:34Z PAINTER MUTANTS (build/D1b-P2/scripts/painter_mutants.py; served asset rewritten in memory; the
  unmodified census checks): LODESTAR "anchor ignored" -> named (compare-operator 5: date_run_not_beside_bar,
  date_run_by_ghost...; timeline-dense 57; timeline-wrapped 6 incl. off_slide); "finish never drawn" -> "in the model,
  never painted: ('finish-date', n)" (2 / 55 / 3); "cell ignored" (width 1) -> squeezed 4 / 110 / 6 (the census's
  squeezed == [] names them); POLARIS2 compare "anchor ignored" -> 5 / 50 named; "dates never drawn" -> 4 / 90 named.
  "set on the label's row" named 0 on those subjects (no run-bearing item has a label on rows of its own there) ->
  03:37Z on the two _UNDER witnesses (scripts/painter_mutant_row.py): as built 0, MUTANT 3 each (unplaced baselines
  of both runs + date_run_on_text). Every painter mutant RED by name.
- 03:37:20-03:38:06Z SWITCH-OFF PROOF ON PAGES (build/D1b-P2/scripts/dom_dump.py + dom_compare.py): 32 painted slides
  — LODESTAR studio (views dark + bright) x {Compare, Timeline} x the 4 subjects (operator, long-lanes, dense, wrapped),
  POLARIS2 pages (themes console + daylight) x {Compare, One-Pager} x the same 4 — dumped from wt-pristine and from
  build/D1b-P2/src-off (my painters, CSS, tokens and sentences; DATE_RUNS False): 11,040 elements each; every element's
  tag, class, text, attributes (a group's style aside) and getBBox: 0 DIFFERENCES. Apart: the item groups carry the new
  --bar-ink style; 7 TEXT FILLS differ — inside labels on the long-lanes Compare pair: 6 in LODESTAR Bright (white ->
  #0C1420) and 1 in POLARIS2 daylight (white -> #16202E, on lane 5 amber). That is G9 itself (the contract: "where
  2.2 set white on every hue"), which is NOT behind DATE_RUNS. FINDING for the lead: if switch OFF must also be
  colour-identical, G9 needs a switch of its own (one place: the .is-in / -in CSS rules read --bar-ink).
- 03:38:40-03:45Z RENDERED AND LOOKED (build/D1b-P2/shots/, deviceScaleFactor 1): LODESTAR studio Timeline example,
  Compare example and the dense Compare pair in Dark, Bright, High contrast, Console (12 PNGs); POLARIS2 One-Pager
  and Compare (operator) and the dense Compare in console, daylight, apollo, jarvis (12 PNGs); close-ups of the
  texts inside bars (zoom-*.png; a 3400-px viewport so the slide itself renders large, still DSF 1). Seen: every
  start date left of its bar, every finish right of it or inside its right end; the Lander campaign's finish INSIDE
  its bar on the Compare example in the dark ink in every LODESTAR view; inside dates readable on every hue looked
  at; POLARIS2 daylight's template-pair finish "6/20/27" white on the orange lane 2 (4.33:1 — the named shortfall).
  ALSO SEEN (P2-F1's face effect, cosmetic): on the POLARIS2 pages (Calibri/Arial, narrower digits than the Plex
  the layout reserves) the space between a finish date and a name after it reads wider than in LODESTAR.
- 03:47Z static checks on my files: mypy (web/onepager.py, onepager_compare.py, onepager_common.py) Success, exit 0;
  ruff check + ruff format --check on the 3 src + 6 test files: clean. Python 3.10.20: the three changed archive
  members import from a SCRATCH archive built in memory by tools/lodestar/build_lodestar.build() into
  build/D1b-P2/scratch-LODESTAR.pyz (lodestar/LODESTAR.pyz NOT touched: `git status lodestar/` empty);
  dates_at_the_bar True, the explainer and the rules say the new words, no placeholder left.
  (A bare `import schedule_forensics.web.*` under 3.10 from src/ fails at web/__init__ -> app -> uvicorn: that is
  Polaris2's package init, which the archive replaces with _pyz_web_init.py — not a defect.)
NEXT: node --check each JS (one per call); final runs of the touched browser files once each.
- 03:48Z node --check (one per call): lodestar_slide.js 0, onepager.js 0, onepager_compare.js 0. Line pins (A6):
  tests/web/test_dd_line_ledger.py + test_r11_panel_contract.py + test_axis_titles.py + test_target_and_theme.py +
  test_home_shell.py -> `128 passed, 3 skipped` (the skips structural: an empty parameter set, two incidental SVGs).
- 03:42:33-03:46:53Z FINAL tests/lodestar/test_lodestar_page_space_browser.py (whole, incl. the 648-slide population):
  `31 passed in 259.39s`, exit 0.
- 03:47:00-03:47:49Z FINAL tests/lodestar/test_lodestar_studio_browser.py (whole): `53 passed in 48.25s`, exit 0.
- 03:47:53-03:52:11Z FINAL tests/web/test_onepager_page_space_browser.py (whole, incl. the population in both faces):
  `2 failed, 30 passed in 256.90s` — the two reds are exactly P2-F1's [timeline-arial] (3) and [compare-arial] (2),
  the same five labels as at 03:31Z. Everything else green, incl. the 4-theme G9 render check and its 2 mutants.
- 03:53-03:57Z the item's hit area takes its runs (extent()): PROBE (scripts/probe_hit.py) a click on the example's
  first start date "4/20/27" picks its item; with the extent WITHOUT the runs (served asset patched in memory) the same
  click picks nothing. PINNED: NEW tests/lodestar/test_lodestar_studio_browser.py::test_a_click_on_a_bars_date_picks_
  its_item[as-built | mutation-extent-without-dates] -> `2 passed` (the mutant case asserts the click picks NOTHING).
- 03:53:26-03:54:19Z FINAL tests/lodestar/test_lodestar_studio_browser.py + tests/web/test_onepager_bar_ink.py +
  tests/web/test_onepager_surface_uid.py: `91 passed in 52.24s`, exit 0. Final hashes: build/D1b-P2/final-hashes.txt.

## STAGE D1b-P2 — WHOLE (03:55Z): DONE except the two P2-F1 census reds (the lead's ruling). Nothing in progress.
Files changed by me (uncommitted in wt-dates; hashes in final-hashes.txt): the three painters; lodestar_tokens.css,
lodestar_studio.css, sf-themes.css, app.css; web/onepager.py, web/onepager_compare.py, web/onepager_common.py (the
sentences); tests: NEW tests/web/test_onepager_bar_ink.py; edited tests/lodestar/test_lodestar_page_space_browser.py,
tests/lodestar/test_lodestar_studio_browser.py, tests/web/test_onepager_page_space_browser.py,
tests/web/test_onepager_links_browser.py, tests/web/test_onepager_surface_uid.py. NOT edited by me:
tests/reports/page_space_painters.py (its role maps are D1b-P1's, 03:16Z; I took its class names). lodestar/LODESTAR.pyz
untouched (lockstep reds expected until the lead rebuilds).
FINDINGS FOR THE LEAD: P2-F1 (POLARIS2 Arial census, 5 label_not_by_own_shape; mechanism proven); G9 shortfalls
(LODESTAR Bright/print --viz-5 4.33; POLARIS2 daylight --lane-2 4.33 [the template pair's inside finish shows it] and
--lane-6 4.15; the print palette = daylight's hues, so the exports meet the same two); G9 is not behind DATE_RUNS
(switch OFF: 7 inside-label fills differ on 32 slides, text and boxes 0); docs still describing the dates in the label
(DESIGN-SYSTEM.md §7c rule (2) l.246-247, docs/USER-GUIDE.md l.299, lodestar/README.md l.10-11) are stage F's;
tests/web/test_onepager_caption_browser.py [3]/[40] red on pristine too (container face).
UNVERIFIED: real Calibri (the POLARIS2 slide's first face; this container has none); PowerPoint/Acrobat (not mine);
the reduced-motion reveal with an inside date (an inside run may stand over the bar's growing animation for
0.55 s in the dark views — reduced motion stills it; not rendered).
- 03:56Z PRINT (scripts/probe_print_ink.py, emulate_media print, the Compare example, each view): the inside date
  "6/20/27" computes #0C1420 on cyan-600 #0E9E93 (5.57:1) in Dark, Bright, High contrast and Console; slide sweep clean.
