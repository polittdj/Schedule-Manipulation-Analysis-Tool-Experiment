# D2 map — PART `paint` (id D2-map-paint) — facts about tree 254ea1f9 (read-only)

Scratch copy: `$B/scratch/D2-map-paint/t` = `git -C <main> archive 254ea1f9 src tests tools pyproject.toml lodestar docs/STATE/lodestar-2.4-build/{CONTRACT,NEXT-SESSION}.md`.
Anchors are NAMES. "RAN:" = command executed by me with the line it printed. "READ:" = read in source, not executed.

## 1. The layout — `src/schedule_forensics/reports/onepager.py`

- READ: `ADDED_2_5` DOES NOT EXIST anywhere. RAN: `grep -rn "ADDED_2_5" src tests tools --include=*.py` -> no hit
  (only `ADDED_2_4`, `ADDED_2_4_ITEMS`, `ADDED_2_4_SLIDE`). D6 says the new layout fields "stand in `ADDED_2_5`": D2 must CREATE it.
- READ: `ADDED_2_4_ITEMS` = the 10 date-run fields (`start_label` … `finish_w`); `ADDED_2_4_SLIDE = ("date_runs",)`;
  `ADDED_2_4 = (*ADDED_2_4_ITEMS, *ADDED_2_4_SLIDE)`. Readers of them (grep): 
  `tests/reports/test_onepager_date_runs.py` (asserts `set(added_fields(op.Placed, PLACED_2_2)) == set(op.ADDED_2_4_ITEMS)`,
  same for `oc.PlacedCompare`; `added_fields(op.Layout, LAYOUT_2_2) == op.ADDED_2_4_SLIDE`, same for `oc.CompareLayout`;
  `len(as_json["items"][0]) == len(PLACED_2_2) + len(op.ADDED_2_4_ITEMS)`; a digest of 648 layouts with `ADDED_2_4` stripped),
  `tests/reports/test_onepager_window.py` (strips `op.ADDED_2_4` to compare to 2.2's four pins; asserts every item has
  `ADDED_2_4_ITEMS` keys and none set when `DATE_RUNS` off). CONSEQUENCE: any new field on `Placed` / `PlacedCompare` / `Layout`
  / `CompareLayout` breaks those exact-set assertions unless they also strip/allow an `ADDED_2_5` — the planner must name each.
- READ: `Placed` (frozen dataclass) has NO `progress`, `progress_x`, extras or slack field today. Fields: name, lane, row, milestone,
  start, finish, x0, x1, y, label, label_x, label_anchor, label_w, inside, done, done_x, done_r, key, ms, kind, prob, impact,
  lines, label_y, uid, + the 10 `ADDED_2_4_ITEMS`.
- READ: `Layout` (frozen) ends with `date_runs: bool = False` (the only 2.4 slide field). Docstring: "Everything either painter
  needs, in slide points. No painter computes geometry."
- READ: `build_layout(items, today, title, subtitle="", window=None, links=(), names=None, absent=None, status_column="",
  risks=(), risk_impacts=None, derived="")` takes `OnePagerItem`s, NOT the document: it does not receive `extra_fields` (the
  labels), `SlackInfo` (target / `show_slack` / `show_change` / `target_name`) — only what each item carries
  (`OnePagerItem.percent`, `.extras` (KEY, value) pairs, `.slack_days`). A painter-visible label for an extra needs
  `OnePagerDoc.extra_fields` passed in (new parameter) — the KEY alone is not the label.
- READ: the label after a name. In `build_layout.scene.pack`: a bar's label is `slide_label(it.name, it.start, it.finish, runs=True)`
  placed by `place_runs(...)`; else `place_label(label, left, right, bar, chart, label_pt, extra_w=..., done_r=..., inside_first=...,
  inside=not (DATE_RUNS and bar is not None))`. The ONLY "run after the label" today is a RISK's impact: `extra_w =
  mono_width(f" {impact}", label_pt)`; if `extra_w > (x1-x0)/2` the impact is folded INTO the label text. NOTE: on the Timeline
  `place_runs(...)` is called WITHOUT `extra_w` (risks never take that path). `Placed.impact` carries the run's text.
- READ (compare): `build_compare_layout(doc: CompareDoc, today, title, subtitle="", window=None, links=(), absent=None, risks=(),
  risk_impacts=None, full=None)`. Its pack computes `extra_w = text_w(f" {delta}", label_pt, MONO_CHAR_W)` and `bw =
  tag_width(badge, label_pt)` and passes BOTH `extra_w` and `tag_w` to `place_runs` AND `place_label`. `PlacedCompare.delta` is
  the run after the label: today it is "" for every non-risk row because `LABEL_VARIANCE = False` (`_label_for` returns
  `delta if LABEL_VARIANCE else ""`). So the compare slide has a working, painted-everywhere, oracle-judged "mono run after the
  label in its own ink" slot (`delta`) that is EMPTY today — the natural carrier for `DS 12.00 d (was …)` (choice for the planner).
- READ: a compared item carries (`CompareRow`): `prior_slack_days`, `current_slack_days`, `slack_change_days` (Decimal|None),
  `prior_extras`, `current_extras` ((KEY, value) tuples). `PlacedCompare` carries none of them, and no percent.
- READ: the legend. `scene.head: list[tuple[kind, label, color]]` built BEFORE the rows (it is sized into capacity):
  Timeline kinds `activity`, `milestone`, `done` (only when any `item_done(i) is not None`), `today`, `risk-<p>`; then `link`
  (reserved as `_LINK_LEGEND_MAX`), then `lane` chips (`li % LANE_COLORS`). Compare kinds: `activity` ("Current / unchanged
  (solid)"), `ghost`, `slip`, `pull`, `new`, `removed`, `done` (when `doc.completion`), `today`, `risk-<p>`. Sizing:
  `legend_zone(reserve, X1)` -> `(legend_pt, legend_y0)`; placement `place_legend(entries, pt, y0, x_right)` ->
  `LegendEntry(kind,label,x,y,w,color)`. TO ADD AN ENTRY: append `(kind, label, -1)` to `head` in BOTH `scene()`s (onepager +
  onepager_compare) — it then costs legend rows (capacity) — AND teach every painter the kind (see §2 hazard).
- READ: density floors: `FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))` (row h, label pt), `EMERGENCY = (3.6, 3.4)`; past that
  `settle_capacity` / `capacity_prefix` leave the LAST rows off (`Layout.left_off`, `LEFT_OFF_REASON` / `LEFT_OFF_TASKS_REASON`),
  chips yield first (`LEGEND_CHIPS_YIELD = True`, `legend_chips_note`). A longer label run widens the label's extent in
  `place_label`/`place_runs` -> `take_row` packs more rows per lane -> lower floor / more rows left off. `size_notes(...)` writes
  the floor sentences (builder F is editing `size_notes` now — re-read it after F lands).
- RAN (scratch copy, `PYTHONPATH=$PWD/src`, import proven: `.../scratch/D2-map-paint/t/src/schedule_forensics/__init__.py`):
  `Placed fields 35 []` (no field named prog*/slack*/extra*); `build_layout params ['items', 'today', 'title', 'subtitle',
  'window', 'links', 'names', 'absent', 'status_column', 'risks', 'risk_impacts', 'derived']`; an item with `percent=40.0,
  extras=(('owner','Bob'),), slack_days=Decimal('12.00')` lays out as `label 'Alpha' impact '' start/finish runs 1/5/26 2/5/26`
  — the data is IGNORED by the layout today; `legend kinds ['activity', 'milestone', 'done', 'today', 'lane']` (the `done`
  entry appears because `item_done` reads `percent`: `it.percent >= 100 if it.percent is not None else it.complete` — so a
  schedule list with any percent already gets the "Complete" legend entry and a check at 100 %); `LABEL_VARIANCE False
  DATE_RUNS True`.
- The pair's layout carries the doc: `CompareDoc` has `extra_fields` (CURRENT doc's (key,label)), `prior_slack`,
  `current_slack` (`SlackInfo`); helpers `has_slack(doc)`, `same_slack_day(prior,current)`, `slack_day_note(doc)`,
  `_slack_change(pri,cur,same_day)`. So `build_compare_layout` can read everything; `build_layout` (Timeline) cannot without a
  new parameter. Callers: `web/onepager.py::_onepager_layout` (calls `build_layout` TWICE, passes `doc.items`, `derived`),
  `web/onepager_compare.py::_onepager_compare_layout` (passes `doc`). LODESTAR reaches both via `lodestar_studio`/`server`.

## 2. THE FIVE PAINTERS (established, not assumed)

Source: `tests/reports/page_space_painters.py` docstring "What the five painters REALLY drew"; `test_onepager_painters.py`
docstring "the three browser painters in the two `*_page_space_browser.py` modules". EXCEL IS NOT A PAINTER (the xlsx export
is tables only). The five:

| # | painter | file | entry | layout it gets |
|---|---|---|---|---|
| 1 | LODESTAR slide (both slides) | `web/static/lodestar_slide.js` | IIFE; `paint(host, L, opts)` | `layout_json`/`compare_layout_json` = `dataclasses.asdict(layout)` (via `lodestar_studio._layout_blob`, `/api/preview`, `server`) |
| 2 | Polaris² Timeline page | `web/static/onepager.js` | IIFE painting `L` | `layout_json` JSON blob in `web/onepager.py` |
| 3 | Polaris² Compare page | `web/static/onepager_compare.js` | IIFE painting `L` | `compare_layout_json` blob in `web/onepager_compare.py` |
| 4 | PowerPoint | `reports/pptx.py` | `render_onepager_pptx(layout,*,marking,source,product,payload,settings,facts)`, `render_onepager_compare_pptx(...)` | the dataclass |
| 5 | PDF | `reports/pdf.py` | `render_onepager_pdf(layout,*,marking,source,product,payload,made)`, `render_onepager_compare_pdf(...)` | the dataclass |

LODESTAR ships painters 1, 4, 5 (`lodestar/server.py::STATIC_ASSETS` lists `lodestar_slide.js`, `lodestar_tokens.css`,
`lodestar_studio.css` … — NOT `onepager*.js`, NOT `sf-themes.css`; `tools/lodestar/build_lodestar.py::MODULES` carries
`reports/pdf.py`, `reports/pptx.py`). Painters 2-3 are Polaris²'s pages (they can show a schedule-derived document only if a
format-4 record is restored there — `web/onepager_actions.py` restores format 4; whether Polaris²'s page route reaches it:
UNVERIFIED).

How each paints (READ):
- BAR: 1 `rect` rx 1.2 `fill: laneColor` class `lss-glyph`; 2/3 `rect` rx 1.2 `fill: laneVar(color)` class `op-bar`;
  4 `s.shape(..., hue, prst="roundRect")`; 5 `pg.shape(..., hue, prst="roundRect", line=_WHITE)` — PDF's roundRect corner is
  `min(w,h) * _ROUND_F` (16.667 %, DrawingML's default), the browser's a fixed 1.2 pt: the "bar's shape" differs by painter.
- MILESTONE: diamond polygon (1-3) / `prst="diamond"` (4-5); risk = triangle.
- CLIPPING: RAN `grep -ci clip` -> 0 in `pdf.py`, `pptx.py`, `lodestar_slide.js`, `onepager.js`, `onepager_compare.js`. No
  painter clips anything today. "Clipped to the bar's shape" is new machinery in all five (SVG `clipPath`; PDF `W n` with
  `_Page._path`; PPTX has no clip — a `custGeom` freeform (`_Slide.freeform` exists) or a partial roundRect).
- `color-mix`: RAN `grep -c color-mix` -> 0 in `lodestar_tokens.css`, `lodestar_studio.css`, `sf-themes.css`; 17 in `app.css`
  (Polaris²). A "35 % toward the ink" tone is not expressed anywhere yet.
- A LABEL RUN WITH MORE THAN ONE INK (the only precedent): the run after the label.
  1 `lodestar_slide.js`: `var extra = risk ? (p.impact || p.delta) : p.delta;` appended to the LAST line as
  `tspan class="lss-delta " + (risk ? riskClass(p) : "is-st-" + slug(p.status))`; `lodestar_studio.css` `.lss-delta
  {font-family:var(--font-mono);font-weight:600}` and `.is-st-slipped{fill:var(--status-fail)}` … `.is-st-unchanged
  {fill:var(--text-muted)}`. 3 `onepager_compare.js`: `if (p.delta) t.appendChild(el("tspan", { class: "opc-delta
  opc-delta-" + st }, …))`; `app.css` `.opc-delta-slipped{fill:var(--bad)}` etc. 2 `onepager.js`: NO run after the label (no
  `tspan`/impact/risk at all). 4 `pptx._label(s, lay, p, extra, hue)`: `extra=(text, colour)` appended as a bold run to the last
  paragraph; Compare passes the status colour. 5 `pdf._label(pg, lay, p, extra, hue)`: same; Compare `delta_color =
  {"slipped": _SLIP, "pulled in": _PULL}.get(p.status, _DUP)`.
  => PUTTING THE SLACK RUN IN `PlacedCompare.delta` WOULD PAINT IT IN THE DATE-STATUS COLOURS in painters 1, 3, 4, 5 —
  D6 forbids that ("a neutral ink, never the date-status colours"). It needs its own field or a painter change in each.
- LEGEND ENTRY: 1 `legend(svg,L,right,fits)` branches on `e.kind` (activity, milestone, done, today, ghost/removed, slip,
  pull, new, risk-*, link) `else` -> a swimlane chip `fill: var(--viz-PAL[e.color mod 6])`. 2 `onepager.js`: activity, done,
  milestone, today, `else if (e.kind !== "link")` -> lane chip `laneVar(e.color)`. 3 `onepager_compare.js`: same pattern.
  4 `pptx` Timeline loop: activity, milestone, done, today, link, risk-*, `else` -> `LANE_PALETTE[e.color % 10]` chip.
  5 `pdf`: activity, milestone, else `_legend_glyph(...)` whose `else` is a lane chip. HAZARD: a NEW kind not taught to a
  painter is silently painted as a lane-colour chip (color -1). RAN: `pptx.LANE_PALETTE[-1 % 10]` -> `8C6D46`.
- HUE OF A BAR: 1 `laneHue(L,i) = PAL[lane.index mod 6]`, `PAL = [3,1,2,5,4,6]`, `fill = var(--viz-N)`; inside-text ink
  `--bar-ink: var(--viz-N-contrast)` set on the item group only while `L.date_runs`. 2/3 `laneVar(i) = var(--lane-((i%10)+1))`
  with `i = lane.color`, inside ink `var(--lane-N-ink)`. 4/5 `LANE_PALETTE[lane.color % 10]` (`reports/pptx.py::LANE_PALETTE`,
  ten print hues; `pdf.py` imports it), inside ink `pptx.inside_ink(lay, hue) = contrast_ink(hue) if lay.date_runs else
  _WHITE`. NOTE: LODESTAR's browser slide has SIX hues (by `lane.index`), its exports TEN (by `lane.color = li % 10`): lane 7
  is `--viz-PAL[0]` on screen and `LANE_PALETTE[6]` in the deck — screen and export hues are different tables by design.
- The painter is ALSO handed data outside the layout: `render_onepager_pptx(..., facts=...)` (`_ids`, `_handed`: a schedule
  item's `shape`/`percent` written into the shape's alt-text record `ITEM_DESCR` JSON) — percent already reaches the deck's
  alt text by that channel, not by the layout.

## 3. Tokens

- LODESTAR: `web/static/lodestar_tokens.css` — four views on `<html data-theme>`: `dark` (`:root` default), `bright`,
  `contrast`, `console` (+ `@media print { :root, :root[data-theme] {…} }` = Bright's values, "Console is never carried into a
  print"). Hue tokens `--viz-1..6`; inside ink `--viz-N-contrast` per view (dark/contrast/console: `--accent-contrast`;
  bright & print: `--ink-darkest` = `#000000`); `--ink-darkest`. View switch: `lodestar_view.js` (`VIEWS = ["dark","bright",
  "contrast","console"]`, localStorage key `lodestar-view`). Studio sheet `lodestar_studio.css`: `.lss-label,.lss-date
  {fill:var(--text-primary);…stroke:var(--bg-panel)…}`, `.lss-label.is-in,.lss-date.is-in{fill:var(--bar-ink,
  var(--accent-contrast))}`.
- Polaris²: `web/static/sf-themes.css` — `html[data-theme=console|daylight|apollo|jarvis]`, `--lane-1..10`, `--lane-N-ink`,
  `--ink-darkest`.
- "A table for print" = the exports' `reports/pptx.py::LANE_PALETTE` (10 hues, white ground) + `_INK "1C2330"`, `_WHITE`,
  `_DARKEST "000000"`; `contrast_ink(fill)` picks the highest-WCAG of white/_INK/black; `inside_ink(lay,hue)`. The browser's
  print is the `@media print` block of `lodestar_tokens.css` (LODESTAR) — a different table (`--viz-*` Bright values).
- RAN (`tests/web/test_onepager_bar_ink.py::_all_views`, imported from the scratch copy):
  `['lodestar:bright', 'lodestar:console', 'lodestar:contrast', 'lodestar:dark', 'lodestar:print', 'polaris:apollo',
  'polaris:console', 'polaris:daylight', 'polaris:jarvis']`; `verdicts(...)` -> `0` problems (G19 holds today).
- RAN — THE PROGRESS TONE vs TODAY'S INSIDE INK (probe `$B/scratch/D2-map-paint/tone_probe.py` and an inline pptx probe;
  ASSUMPTIONS, mine: "the theme's ink" = the view's label ink (`--text-primary` / `--ink`; print `pptx._INK`), mix = per-channel
  sRGB `hue*0.65 + ink*0.35`; CSS `color-mix(in oklab, …)` would give other numbers — UNVERIFIED):
  * print palette: inside ink on the shaded tone falls under 4.5:1 on exactly the three black-ink hues —
    `C55A11 shaded 8A471C ink(hue) 000000 … on shaded 3.00 best(shaded) FFFFFF 7.00`; `B8860B … on shaded 3.73 best FFFFFF
    5.63`; `1F8A8A … on shaded 3.16 best FFFFFF 6.64`; the seven white-ink hues rise (e.g. `2E5C9A … on shaded 9.23`).
  * `lodestar:bright` and `lodestar:print`: ALL SIX hues under 4.5:1 (`bar-ink on tone min 2.83`, best candidate 5.34..7.43);
    `polaris:daylight`: hues 2, 5, 6 (`2.93`, `3.68`, `3.11`); dark views fine (min 6.07..11.52).
  * separation hue:shaded tone: dark views `1.0 - 1.42` (apollo/jarvis min `1.0`: the tone is lighter and of EQUAL luminance
    to some hues — shading visible by hue shift only), light views `1.39 - 1.93`.
  => A text inside a bar that crosses `progress_x` cannot keep one ink on those hues; D6 is silent: a second ink token per
  hue/view/tone ("tone" in the stage table's "contrast computed for every hue, view and tone") or a rule that splits the text.

## 4. The oracle — what holds the five painters to the layout and to one another today

- `tests/reports/page_space_oracle.py` (tests only; independent of the layout): `scene(layout, …)` turns the layout's FIELDS
  into boxes via `_Builder.text(role, text, x, baseline, pt, face, owner, *, anchor, track, extra, where)` and
  `_Builder.glyph(kind, owner, x0, y0, x1, y1, form)`; `judge(sc, *, expect, furniture) -> (faults, advisories)`; rule
  functions `_sweep`, `_lane_faults`, `_string_faults` (`label_cut`: `_squash(name) not in _squash(painted)` — a label that
  becomes "Name · Owner Bob" still passes; `ellipsis`), `_today_faults`, `_whose_label_faults`, `_date_faults`,
  `_expect_faults`; lists `FAULT_KINDS`, `DATE_FAULT_KINDS`, `ADVISORY_KINDS` (`inside_overflow`, `reserve_short`, …).
  A label's run after it: `extra = (impact or delta) if risk else delta`, measured in `om.MONO` and folded into the label's box
  (`_Builder.text(..., extra=run)`): a NEW run field (slack) the oracle does not read is NOT in any box -> overlaps unseen.
  ITEM GLYPHS: `bar`, `diamond`, `triangle`, `ghost`, `check`, `connector` (`ITEM_KINDS = ("bar","diamond","triangle")`).
  HOW A NEW MARK IS ADDED: emit a glyph/text in `scene()` from the new layout field (e.g. the completed span as a `glyph`
  inside its bar, or the slack run as `extra`/its own text role), add fault kinds to `FAULT_KINDS` with a `_*_faults` rule,
  and a `test_mutation_*` twin (as `tests/reports/test_onepager_date_run_rules.py` does for the date runs: "the page-space
  oracle's own twins").
- `tests/reports/page_space_painters.py` (what a painter REALLY drew -> oracle boxes): `SVG_TEXTS` (in-page JS), `dom_scene(
  layout, texts, roles)`, `unplaced`, `misplaced`, `judged`; `pdf_words` (poppler `pdftotext -bbox`), `pdf_scene`,
  `libreoffice_pdf` (deck -> PDF), `pdf_pixels`/`pixels_under`; role maps `LODESTAR_ROLES` (`lss-label`->label,
  `lss-start-date`, `lss-finish-date`, `lss-badge`, `lss-tag`, `lss-legend-text`, …) and `POLARIS_ROLES` (`op-*`/`opc-*`).
  A painted string that is neither a model text nor furniture "is reported". A new painted text class must enter these maps.
- `tests/reports/page_space_population.py`: `timeline_cases()` (324), `compare_cases()` (324), `build(case)` via the Polaris²
  page functions (`page_timeline.onepager_layout`, `page_compare.onepager_compare_layout`) on a `SessionState`. RAN `grep -n
  "percent\|slack\|extras" tests/reports/page_space_population.py` -> no hit on any of the three: THE POPULATION HAS NO
  SCHEDULE DATA. D2's oracle rules need schedule-shaped cases added (percent, extras, slack, a target).
- Judges by file: `tests/reports/test_onepager_page_space.py` (layout vs oracle, whole population);
  `tests/reports/test_onepager_painters.py` (the two exporters' BYTES vs the layout: `_blocks`, `_run_problems`,
  `test_both_exporters_paint_each_date_run_in_the_cell_the_layout_reserved`, `test_a_name_inside_its_bar_is_set_in_the_bars_
  inside_ink`, `_DOM_CLASSES`, `test_the_exports_take_the_switch_from_the_layout_they_paint`, `test_mutation_*`);
  `tests/reports/test_onepager_painters_render.py` (poppler + LibreOffice); `tests/reports/test_onepager_date_run_rules.py`;
  `tests/reports/test_onepager_legend_caption.py`; browser: `tests/lodestar/test_lodestar_page_space_browser.py` (painter 1)
  and `tests/web/test_onepager_page_space_browser.py` (painters 2-3; `test_every_text_inside_a_bar_is_set_in_its_bars_
  contrast_ink`). NOT RUN by me (browser files forbidden by my brief).
- CONTRAST IS COMPUTED in four places: product `reports/pptx.py::contrast_ratio`, `_luminance`, `contrast_ink`, `inside_ink`
  (exports); tests `tests/reports/test_onepager_painters.py::_luminance`, `_ratio`, `_inside_ink`, `_short_print_hues`
  (typed from WCAG, not imported; `test_every_print_hue_reaches_4_5_to_1_with_its_inside_ink` pins min `4.783`);
  `tests/web/test_onepager_bar_ink.py::ratio`, `candidates`, `verdicts`, `PROGRAMS`, `_all_views` (reads the CSS tokens of all
  nine views; `_over` composes a translucent ink); browser `tests/lodestar/test_lodestar_studio_browser.py::_sweep` /
  `test_every_text_reaches_wcag_aa_in_every_view[view]` (computed colours in Chromium; it requires a `text.is-in` on the
  compare example and judges it "against that bar" — a text over a shaded span would need its tone known there: UNVERIFIED
  how `_sweep` finds a text's background). None of them knows a "tone".

## 5. The byte pins

- `tests/reports/test_record_2_2.py`: `RECORD_2_2` (four carriers x two slides, LODESTAR 2.2.2's bytes) —
  `test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote`; `RESTORED_2_2` — `test_the_session_2_2_2_restores_from_its_
  own_record_is_restored_here`; `EXPORTS_2_4_0` (sha256, length of the six exports: timeline/compare x pptx/pdf/xlsx) —
  `test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes`; mutation twins `test_mutation_*`. Oracles are the released
  archives (2.2.2 `92d64277`, 2.4.0 `bb33bd23`) via a `derive_record_2_2.py` kept in stage B0's notes, NOT run here.
  RAN `PYTHONPATH=$PWD/src:$PWD/tests python -u -m pytest tests/reports/test_record_2_2.py -q -p no:cacheprovider -x` ->
  `22 passed in 2.82s` (pristine 254ea1f9 copy).
- RAN `$B/scratch/D2-map-paint/pin_probe.py` (in-memory mutants against `EXPORTS_2_4_0` via the test's own `_exports()`):
  `pristine moved: []`; `A: defaulted Placed/PlacedCompare fields moved: []` (subclasses adding `progress`, `progress_x` =
  None); `B: legend zone sized for one more entry moved: []` (this small session's zone did not change size);
  `C: + one PAINTED legend entry moved: [('compare', 'pdf'), ('compare', 'pptx'), ('timeline', 'pdf'), ('timeline', 'pptx')]`.
  => new defaulted layout fields do not move the export pins; any new mark/entry/run PAINTED on an Excel list's slide does
  (xlsx untouched by painting). The legend entries and runs must be conditional on schedule data.
- LAYOUT digests that DO move with a defaulted field: `tests/reports/test_onepager_date_runs.py::SWITCH_OFF_POPULATION_SHA256`
  (648 layouts, `strip_added` drops `op.ADDED_2_4` only; its `_WORKER` drops `getattr(op, "ADDED_2_4", ())`) and the
  exact-field-set pins (`added_fields(op.Placed, PLACED_2_2) == ADDED_2_4_ITEMS`, `len(as_json["items"][0]) ==
  len(PLACED_2_2) + len(op.ADDED_2_4_ITEMS)`, `added_fields(op.Layout, LAYOUT_2_2) == op.ADDED_2_4_SLIDE`);
  `tests/reports/test_onepager_window.py` (strips `op.ADDED_2_4` to equal 2.2's four pins). RAN `$B/scratch/D2-map-paint/
  digest_probe.py`: `timeline-000-template pristine ed146449a48be00d with a defaulted progress field f729c759fd17b77e MOVED`.
  => `ADDED_2_5` must be stripped wherever `ADDED_2_4` is (or these pins re-pinned by name).
- Released archives run on 2.5 exports: NOT a committed test. Stage B5's PART 3 (`docs/STATE/lodestar-2.4-build/wip/notes/
  session6/B5.md`, "scratch, not a test"): archives 2.2.1 `78685917`, 2.2.2 `92d64277`, 2.4.0 `bb33bd23` under Python 3.10 on
  tree-written exports; its scripts lived in session 6's build dir (`released/scripts/make_exports.py`, `read_exports.py`) —
  whether they survive: UNVERIFIED. A painting change in D2 re-opens that question for stage E.
- Deck alt text: `pptx._item_descr` / `_ids` / `_handed` write `facts` (shape, percent) only when handed (Excel lists: none).

## 6. Print and the four views

- LODESTAR on screen: `<html data-theme>` dark|bright|contrast|console (`lodestar_view.js`); every slide colour is a token
  (`lodestar_slide.js` header: "Every colour is a token (lodestar_tokens.css), so the four views restyle the slide").
- LODESTAR browser print: `lodestar_tokens.css` `@media print` forces Bright's values in every view (Console never printed);
  `lodestar_studio.css` `@media print` shows only `.ls-print-zone` (the slide + marking), `print-color-adjust:exact`, hides
  `.lss-rings`, `.lss-drag`. Proved by `tests/lodestar/test_lodestar_studio_browser.py::test_print_is_the_slide_alone_marked_on_
  white_on_one_sheet` and `test_lodestar_page_space_browser.py::_inside_inks` (`page.emulate_media(media="print")`). NOT RUN.
- Exports (pptx/pdf) are always the white print table (`LANE_PALETTE`), whatever view is on screen.
- Polaris² pages: `sf-themes.css` four themes; their print path: not read (UNVERIFIED).

## 6b. Slack text a painter can call (painter-side only; the data part owns the rest)

- `reports/schedule_slack.py::format_days(value)` (a VALUE; ASCII minus) and `format_signed_days(value)` (a CHANGE; U+2212,
  always signed, `+0.00 d`), `MINUS = "−"`, `delta_days(current, prior)`. `schedule_slack.py` is a LODESTAR member
  (`build_lodestar.MODULES`), std-lib, so the layout can call it. RAN: `format_days` on 12, -3.5, -0.004, 0 ->
  `['12.00 d', '-3.50 d', '0.00 d', '0.00 d']`; `format_signed_days` on -3, 0, -0.004, 2.125 -> `['−3.00 d', '+0.00 d',
  '+0.00 d', '+2.13 d']`.
- The studio's drawer (`web/lodestar_studio.py::_days`) writes a negative VALUE with U+2212 (`format_days(v).removesuffix(" d")
  .replace("-", MINUS)`), `_signed_days` the change; the Excel tables write raw floats (`onepager_compare.slack_cell`:
  "General", `0.0` never `-0.0`) under `SLACK_HEADERS` "(working days)". So "the same function" exists for the CHANGE
  (`format_signed_days`); for a negative VALUE the drawer and `format_days` disagree on the minus — the slide must pick one.

## 7. Where D6 and the tree DISAGREE, or D6 is silent (choices for the planner)

1. `ADDED_2_5` does not exist; every exact-field-set pin and both 2.2 layout digests strip `ADDED_2_4` only (§5): adding
   any field moves them (RAN: digest MOVED). D6 names the constant, not the pins it must join.
2. "The completed span … mixed 35 % toward the theme's ink (a token per hue and view; a table for print)": no such tokens
   exist (no `color-mix` in LODESTAR's sheets; no tone in `LANE_PALETTE`). Mixing space (sRGB vs oklab) and "the theme's ink"
   (label ink? `--ink-darkest`?) are unstated. On light views/print the existing inside ink fails 4.5:1 on the tone for every
   LODESTAR hue and the three black-ink print hues (§3 RAN); dark views: tone ~ hue luminance (separation 1.0-1.42). D6 is
   silent on the ink of a text (a date run, an inside name, extras) that sits over the completed span or straddles
   `progress_x`.
3. "Clipped to the bar's shape": no painter clips; PPTX has no clip primitive; the bar's corner differs by painter (1.2 pt rx
   vs 16.667 % roundRect).
4. `progress_x` formula: linear in calendar days over the drawn bar? over the TRUE dates when a window cuts the bar? percent
   outside 0..100 (NEXT-SESSION.md: "B4's reader accepts a percent outside 0..100" — testimony, not re-run)? a milestone, a
   risk, a REMOVED row's ghost, the prior ghost: progress or not? D6 silent.
5. Legend: "Shaded: % complete" when any item carries a percent — the `done` ("Complete") entry ALREADY appears for a schedule
   list with any percent (RAN). Each new kind must be taught to all five painters' legend branches or it paints as a
   lane chip (RAN: fallback hue `8C6D46`). A painted entry on an Excel list moves the four deck/PDF pins (RAN, mutant C).
6. Slack run carrier: `PlacedCompare.delta` exists, is painted/oracle-measured everywhere, and is blank (LABEL_VARIANCE=False)
   — but every painter colours it by date status (§2), which D6 forbids. New field(s) + a neutral-ink token (none named in
   D6; `--text-muted` is what `.is-st-unchanged` uses) are needed in 1, 3, 4, 5 (and 2 has no run mechanism at all).
7. Order and composition of runs after the name: extras (` · <label> <value>`) and the slack run — which first; one string
   or two runs (extras in label ink, slack in neutral ink); with `DATE_RUNS` the label is the name alone between the date
   runs — do extras ride inside a bar (`inside_first`)? D6 silent. Compare: which side's extras (`current_extras` vs
   `prior_extras`; a REMOVED row has only prior) — silent.
8. `build_layout` (Timeline) has no access to `extra_fields` labels (only (KEY, value) per item): a parameter is needed. D6's
   slack is Compare-only; the Timeline gets progress + extras.
9. G49 "the target's name only while it is drawn": the layout knows what it DREW (`placed`, `left_off`, window); `SlackInfo.
   target_name` is set by the derivation ("a DRAWN row of this document"), before capacity/window. Which "drawn" the legend
   follows (row of the document vs placed on this slide) is a choice. A long target name lengthens a legend entry that is
   sized into capacity (`legend_zone` before the rows).
10. Negative slack VALUE minus sign (ASCII per `format_days` vs U+2212 per the drawer's `_days`): D6 pins only the change.
11. Longer labels reduce capacity (more rows -> lower `FLOORS` -> `left_off`): D6 silent on whether extras/slack yield
    before rows are left off (as chips do under `LEGEND_CHIPS_YIELD`).
12. Painters 2-3 (Polaris² pages) see schedule data only through a restored format-4 record (UNVERIFIED that their page route
    accepts one); D6's "five painters agree" includes them.

## 8. Not reached / UNVERIFIED

- No browser file run (forbidden): every browser fact above is READ, not run. `_sweep`'s background model for a text inside a
  bar: not read.
- Full `test_onepager_date_runs.py` / population runs not run (load rule): the digest move was shown on ONE case.
- The tone numbers rest on my two assumptions (sRGB mix; "theme's ink" = label ink).
- Polaris² page print path; `onepager_compare.js` `laneInk` details beyond the grep; PDF compare legend `else` branch read
  only by grep line numbers 1336-1357.
- The released-archive scripts of B5 (existence).
