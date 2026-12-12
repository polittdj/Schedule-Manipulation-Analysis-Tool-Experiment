# M3 — split bars: EVERY PAINTER AND EXPORT that draws a bar (mapper, read-only)
Tree: /tmp/claude-0/s/563901153162/scratchpad/wt-738 @ 403324c (branch claude/nice-fermi-vwsjau). Started 2026-12-10.
Status: IN PROGRESS (written as I go). Paths below are relative to src/schedule_forensics/ unless they start with tests/ or tools/.

## 0 Inputs read (whole)
- LEAD-RULINGS-A181.md R-78 (read). splitprobe.txt (whole, 84 lines). PROBE.md (whole as written: steps 1-5 done; step 6 not
  written). msproject.webp (Read): split gaps drawn as a THIN DOTTED line at the bar's mid-height, same blue as the bar; the
  dark progress line (a thin darker stripe in the bar's middle) is BROKEN at every gap (PROBE §1: D runs skip the dotted pixels).
- Sibling maps exist: M1-data.md, M2-model-layout.md (read M2 §2, §6, §7 — M2 already names pptx.py:1463 / pdf.py:958
  `_finished_part` as "one span today"; this map goes painter by painter).

## 1 The grep (done-part names) — who draws a done part at all
`grep -rnE "done-span|done_part|Done part:|lss-done-span|op-done-span|opc-done-span|shade_part|done-mark|Done mark"` over
src/ tools/ (not the .pyz) hits ONLY: reports/onepager.py, reports/onepager_compare.py, reports/pdf.py, reports/pptx.py,
reports/session_payload.py, web/lodestar_schedule.py, web/static/lodestar_slide.js, web/static/lodestar_studio.css.
- `op-done-span` / `opc-done-span`: ZERO hits anywhere. POLARIS²'s painters web/static/onepager.js (255 lines) and
  web/static/onepager_compare.js (336 lines) draw NO finished part: their only "done" is the check badge `doneBadge`
  (onepager.js:22, onepager_compare.js:59) at `p.done_x` (onepager.js:139, onepager_compare.js:189). They never read
  `progress_x` (grep `progress_x|shade` in onepager*.js: 0 hits). CHECKED.
- CONSEQUENCE: a bar's finished part is drawn by exactly FOUR painters, all reading the layout's ONE `progress_x`:
  (1) LODESTAR studio/print SVG `web/static/lodestar_slide.js:149 finishedPart` (Timeline AND Compare — one painter for both,
      `compare = !!L.summaries` lodestar_slide.js:252); (2) PPTX `reports/pptx.py:1464 _finished_part`; (3) PDF
      `reports/pdf.py:959 _finished_part`; (4) the legend glyph in each (below). POLARIS²'s onepager.js / onepager_compare.js
      draw ONE plain rect per bar and nothing else on it (see §5).

## 2 LODESTAR's studio painter — web/static/lodestar_slide.js (502 lines, read WHOLE) — CHECKED
- THE BAR: `paint` (lodestar_slide.js:249), items loop 330-384. A non-risk, non-milestone item is ONE `<rect>` (355):
  `box = {x: p.x0, y: p.y - barH/2, width: max(0, p.x1 - p.x0), height: barH, rx: 1.2}` (354), `fill: c` (= `var(--viz-H)`,
  `laneColor` 74, H = `laneHue` 69-73 from `L.lanes[i].color` through `PAL=[3,1,2,5,4,6]` 51), class `lss-glyph`, style
  `origin` = `transform-origin:x0 y; --d:…` (350, the reveal animation `ls-grow` lodestar_studio.css:459 scales it).
- THE DONE SPAN: `finishedPart(g, clip, id, p, box, hue, origin)` (149-154), called right after the bar (356). It draws a
  COPY of the bar's box clipped by a `<clipPath>` rect `x0 .. progress_x` (`clipped`, 138-145; the clipPath goes into the
  slide's one `<defs>`, made lazily by `clip()` 262-265 right after the ground rect so a slide with nothing finished is
  unchanged), fill `var(--viz-H-done)`, class `lss-glyph lss-done-span`. THE MARK: a second clipped copy
  `max(x0, px - 1) .. px`, class `lss-glyph lss-done-mark`, only when `px < p.x1` (153). Clip ids `sid + "-" + i` /
  `+ "-m"` (356; `sid = "lss-pc-" + (++serial)` 261) — unique per paint.
  So: TODAY the span is clipped by ONE band [x0, progress_x]. A segment rule = one clipped copy per SHADED RUN (or one
  `<clipPath>` holding SEVERAL rects — an SVG clipPath is the union of its children, so ONE span element can carry N runs:
  `clipped` would take a list of bands). UNVERIFIED in a browser.
- WHAT ELSE IS ON THE BAR (all drawn AFTER the bar, so on top of anything drawn into a gap): the done badge
  `doneBadge` at `p.done_x` (359, beside the bar); the two date runs `dateRuns` (360; 123-134) — inside the bar when
  `p.start_inside` / `p.finish_inside` (class `is-in`, ink `--bar-ink`, NO halo); the label (366-377; inside when `p.inside`,
  no halo); the Compare tag `p.badge` (378-381). The hit rect `lss-hit` (340) spans `extent` = outer x0..x1 + label + dates
  (108-118) — fine for a gap. The ghost (Compare prior) is drawn BEFORE the current bar (343-347) as a DASHED OUTLINE
  rect (`lss-ghost`, lodestar_studio.css:388 `stroke-dasharray:1.6 1.2`). The move arrow (348). Rings `ringBox`
  (442-445) use `shapeX` = outer x0..x1 — fine.
- THE "CUT" at a window edge: the painter draws nothing special — the layout already moved x0/x1 to the window edge
  (M2 §2, onepager.py pack 4266-4269); the cut note is a TEXT the layout writes (M2: 4189-4196). No arrow glyph in the
  painter (grep `cut` in lodestar_slide.js: 0 hits). So a gap run must arrive ALREADY clipped to [x0, x1].
- DASHED LINES ALREADY DRAWN (no new mechanism needed — SVG `stroke-dasharray` in CSS): month grid `.lss-month-line`
  `stroke-dasharray:1 2` (css:375, a DOTTED line, the closest existing look to MS Project's gap); the data-date line
  `.lss-dd line` `3 2` (css:429); the ghost `1.6 1.2` (css:388); legend ghost/dd (434-435); FROM ring (445); drag lead (454).
  A gap = one `<line x1=gap0 y1=p.y x2=gap1 y2=p.y>` in the item's group, class e.g. `lss-gap` with stroke `var(--viz-H)`
  (the bar's own hue, as MS Project draws its dotted stretch in the bar's colour — screenshot) and a dasharray.
  NOTE `.lss.is-reveal .lss-shaft{stroke-dasharray:var(--len)}` (460) — the reveal animation OVERRIDES the dasharray of
  shafts; a gap line must NOT carry `lss-shaft` or `lss-glyph`'s `ls-grow` transform without checking it (the reveal scales
  glyphs from `transform-origin` x0: a gap line given `lss-glyph` + `origin` grows with the bar — probably wanted).
- PRINT: the studio prints the SAME SVG (`.ls-print-zone #lsSlide svg`, `.ls-print-host svg`, lodestar_studio.css:503-526,
  `print-color-adjust:exact`). No separate print painter: the print sheets inherit whatever `paint` draws. CHECKED (CSS).
  The deck print pages `#lsPrintPages` (built lodestar_studio.js:735-750) are painted by the SAME `LSSlide.paint`
  (lodestar_studio.js:763, and 775; the studio view 340). CHECKED by grep: three call sites, one painter.
- COLOUR TOKENS (lodestar_tokens.css): bar `--viz-N` (N 1..6), done tone `--viz-N-done` defined in FIVE blocks:
  `:root` (22; done 171-176), `[data-theme="bright"]` (203; 271-276), `[data-theme="contrast"]` (288; 345-350),
  `[data-theme="console"]` (363; 420-425), `@media print` (641; 708-713); `[data-theme="dark"]` (194) inherits :root's.
  Tone rule comment 166-170, inside ink `--viz-N-contrast` (161-165 + per view), carried as `--bar-ink` on the item group (336) ONLY when
  `L.date_runs`. A dotted gap in the bar's hue needs NO new token (`var(--viz-N)` — the bar's own fill). If the gap must
  differ from the bar (e.g. the done tone over a gap left of the Stop, as MS Project's dark line is BROKEN, not dotted
  dark — screenshot/PROBE §1), still no new token: `--viz-N` or `--viz-N-done`. A NEW class rule in lodestar_studio.css
  is needed (stroke width / dasharray) — tokens only, DESIGN-SYSTEM.

## 3 The PPTX writer — reports/pptx.py — CHECKED (read: 130-175, 252-310, 520-830, 1044-1085, 1380-1545, 1584-1830, 1990-2200)
- THE BAR: Timeline `_timeline_slide` (pptx.py:1584); the bar = `s.shape(p.x0, p.y - bar_h/2, p.x1 - p.x0, bar_h, hue,
  prst="roundRect", line=_WHITE, name=f"Activity: {p.name}", descr=descr)` (1712-1723), then
  `_finished_part(s, lay, p, lay.lanes[p.lane].color)` (1725). Compare `_compare_slide` (1849): the CURRENT bar the same
  (2076-2087) + `_finished_part` (2089); the PRIOR ghost = `s.shape(..., None, prst="roundRect", line=hue, line_pt=0.75,
  dash="dash", name=f"Prior activity: {p.name}", descr=ghost_descr)` (2018-2030) — never shaded.
  ONE roundRect with a WHITE 0.5-pt outline (`line_pt` default 0.5, `shape` 572-593). `hue = LANE_PALETTE[color % 10]`
  (130-141, ten print hues).
- THE DONE SPAN: `_finished_part` (1464-1489): `done_span_points(p.x0, p.x1, y0, bar_h, px)` (288-~320: the bar's ROUNDED
  outline as a polygon, corner `min(w,h)*_ROUND_F` 265, `_ARC_STEPS` 267, clipped to `x <= px`, and with `left` to
  `x >= left`) written as ONE `s.freeform(..., fill=LANE_TONE[color % 10], closed=True, name=f"Done part: {p.name}")`
  (1481) — no outline (`line=None`). MARK: `done_span_points(..., left=max(x0, px-1))` as freeform
  `name=f"Done mark: {p.name}"` in `inside_ink(lay, hue)` (252-262), only when `px < p.x1` (1482-1488).
  `done_span_points` ALREADY takes a band [left, px] — a run [r0, r1] is `done_span_points(x0, x1, y0, h, r1, left=r0)`:
  the clip machinery for N runs exists; the bar's rounded corners are only at the OUTER ends (x0, x1), so an inner run
  is a plain rectangle (correct only if each SEGMENT is to look square-ended — MS Project rounds nothing; UNVERIFIED
  what the operator wants at a segment's ends).
- ALT TEXT / NAMES (LAW 1): `s.freeform` writes `_cnv(name)` only (770-~808: no `descr` parameter) — the Done part / Done
  mark shapes carry the item NAME only, no alt text. The bar's alt text is `_item_descr(carrying, ...)` (1044-1048) =
  `ITEM_DESCR + json.dumps(fields)` with lane, name, start, finish, complete, key, kind, prob, impact, uid and the handed
  facts `shape` / `percent` (`_handed` 1064-1070, `_ids` 1051-1061). A gap shape named `Gap: <name>` (or
  `Work stopped: <name>`) carries the item's name ONLY — a name already on the slide (`Activity: <name>`). Nothing new
  leaves unless a builder adds segment DATES to `_item_descr` (then the alt text carries dates already in the file — but
  the record reader must accept them: see §7 the record / M2 §6 VALUES_WIDTH).
- DASH ALREADY WRITTEN: `_ln(color, width_pt, dash)` (524-528) writes `<a:prstDash val="{dash}"/>`; used by `shape`
  (dash kw 583), `vline` (709-726, dash kw). Presets in use: `"sysDot"` (month lines 1640, 1904), `"dash"` (ghosts
  2014/2028, legend ghost 2145). NOT dashable today: `hline` (728-737: no dash kw), `segment` (614-~642: no dash kw),
  `freeform` (770: `<a:ln ... cap="rnd">` no prstDash). So a dotted gap = either `s.hline` + a new `dash` kw (two
  lines of code: pass `dash` into `_ln`), or `s.segment`/`freeform` + dash. `sysDot` is DrawingML's dotted preset —
  the month grid already uses it (as a 0.4-pt line). A gap is a `<p:cxnSp>` line shape: it adds ONE shape (and one
  shape id: `_id` 560-562 counts every shape — every LATER shape's id moves by one per gap; any test pinning ids or
  shape counts moves).
- WHAT ELSE IS ON THE BAR: `_done_badge` (1724 / 2091; def 1805) beside it; `_label` (1395-1412; inside -> bold,
  `inside_ink`, no glow); `_dates` (1509-1526; `date_run_blocks` — inside a bar in contrast ink, no glow); the Compare
  tag (2104-2126); `_link_shafts` UNDER every item (1701), `_link_heads` OVER (1734); `_today` (1529-1541) over items.
  Z-ORDER for a gap: drawn right after the bar (inside the item, before the label/dates), so text stays on top.
- LEGEND: `e.kind == "progress"` -> `_progress_legend(s, x, cy, label)` (def 1495; Timeline 1764, Compare 2175):
  a 10x5 roundRect in LANE_PALETTE[0] + a freeform `done_span_points(x, x+10, cy-2.5, 5, x+6)` in LANE_TONE[0],
  both named `Legend: <label>`. A new legend KIND for a gap (e.g. "gap" / "stopped") needs a branch in BOTH slide
  loops (1745-1790 and 2133-2192) or it falls to the `else` lane-swatch branch (1787-1789 / 2189-2191 — draws a lane
  colour chip with `e.color` — for `-1` that is `LANE_PALETTE[-1 % 10]` = index 9: a WRONG glyph, silently).
- COLOURS: print hues `LANE_PALETTE` (130-141), done tones `LANE_TONE` (150-161, tone rule 142-149), inks `_INK _MUTED
  _LINE _GRID _TODAY _WHITE` (162-163). A gap in the bar's own hue needs no new constant.

## 4 The PDF writer — reports/pdf.py — CHECKED (read: 130-145, 300-520, 956-1070, 1176-1258, 1356-1400)
- A line-for-line twin of the deck writer (`_Page`, doc 300-305: "so the two painters read line for line"); every shape
  is preceded by a `% <name>` COMMENT in the content stream (`_mark` 309-310) — the tests count shapes by it.
- THE BAR: `_timeline_page` (pdf.py:1176): `pg.shape(..., hue, prst="roundRect", line=_WHITE, name=f"Activity: {p.name}")`
  (1212-1221) + `_finished_part(pg, lay, p, color)` (1222). Compare `_compare_page` (1273): ghost dashed (1320-1344,
  `dash="dash"`), current bar 1381-1391 + `_finished_part` (1392). PDF items carry NO alt text (no `descr` anywhere).
- THE DONE SPAN: `_finished_part` (959-977): `pg.clipped((p.x0, px), p.x0, y0, w, bar_h, tone, line=_WHITE, name=
  f"Done part: {p.name}")` (972) — DIFFERENCE from the deck: the PDF span RE-STROKES the bar's white edge (`line=_WHITE`);
  the deck's freeform has `line=None`. MARK `pg.clipped((max(x0, px-1), px), ..., ink, name=f"Done mark: {p.name}")`
  (974-977) when `px < p.x1`. `clipped` (407-434): `q <x0 y w h re W n> <state> <roundRect path> <op> Q` — a single clip
  rect. For N runs: N `clipped` calls (N `% Done part:` marks), or extend `clipped` to a union of rects (PDF clip with
  several `re` before `W n` = union under nonzero rule: works). UNVERIFIED: not executed.
- DASH: `_DASHES = {"sysDot": (1.0, 2.0), "dash": (4.0, 3.0)}` (139-140), applied in `_paint` (316-330) only when a
  LINE is stroked; `shape` (389-405) and `vline` (482-499) take `dash`; `hline` (501-510), `segment` (462-480) and
  `clipped` (`_paint(..., None)` 431) do NOT. A gap needs `hline` + dash (or `segment` + dash) — the same two-line change
  as the deck. `sysDot` at 0.4 pt is the month grid (838).
- LEGEND: `_legend_glyph` (1013-1069) — `progress` at 1037-1039; any unnamed kind -> lane swatch `else` (1066-1068) —
  same silent-wrong-glyph trap as the deck.

## 5 POLARIS²'s painters — web/static/onepager.js (Timeline) and onepager_compare.js (Compare) — CHECKED (bar code read)
- THE BAR: onepager.js:137 `el("rect", {x: p.x0, y: p.y - barH/2, width: p.x1 - p.x0, height: barH, rx: 1.2, fill: laneVar(
  color), class: "op-bar"})` inside the items loop 129-145 (`laneVar` 30: `var(--lane-((i % 10)+1))`). onepager_compare.js:187
  the same for the CURRENT bar; ghost 180-182 (`opc-ghost`, outline). NO finished part, NO progress legend branch: a
  legend entry of kind `progress` falls to onepager.js:155's (and onepager_compare.js:213's) `e.kind !== "link"` -> a lane chip `laneVar(e.color)` with
  e.color = -1 -> `var(--lane-0)`?? (`(-1 % 10) + 1` = 0 in JS) — a token that does not exist. PRE-EXISTING, reachable
  only if a POLARIS² layout ever carries a `progress` entry: OnePagerItem is built with `done_part` ONLY in
  web/lodestar_schedule.py:209-221 (`grep "OnePagerItem("` in web/: one hit) and restored in session_payload.py:513;
  POLARIS²'s web/onepager.py never calls lodestar_schedule (grep: no import). A non-schedule item with percent >= 100
  shades the whole bar (`shade_part` onepager.py:3298-3312) — whether a POLARIS² list ever carries a percent:
  UNVERIFIED (not traced).
- DESIGN-SYSTEM.md:240-242 binds "every painter of the One-Pager slide — LODESTAR's, both Polaris² pages, the .pptx and
  the PDF — and the LAYOUT owns" the geometry. If the shared layout (reports/onepager.py) gains segment runs, the two
  POLARIS² painters will draw ONE solid rect over the gaps unless they too read the runs. Today they also ignore
  `progress_x`, so the precedent is "POLARIS² draws no progress"; a ruling is owed whether gaps follow that precedent
  (schedule-only data -> POLARIS² never receives it) — LEAD RULING, not mine.
- Tokens there: `--lane-K` / `--lane-K-done` / `--lane-K-ink` in sf-themes.css:41/58/75/103 (`--lane-K-done` is
  DEFINED but has NO consumer: `grep -- "-done)"` in web/static: only app.css:75 `--gantt-done` and lodestar_slide.js).

## 6 XLSX tables, the DATA drawer, the record — per-item rows
- LODESTAR's list workbook: route `/export/xlsx/onepager` (lodestar/server.py:948-967, file "one-pager-list.xlsx") ->
  `onepager_workbook` (web/onepager_actions.py:1233) -> `onepager_tableset` (reports/onepager.py:4818-4877). Items table
  columns: Swimlane, Item, Type, Start, Finish, [Source row], [Unique ID], [selected fields] (4842-4864). Its docstring:
  "This table has no complete column, and gains none" (4832). NO percent, NO done part, NO Stop/Resume. A per-item row
  WOULD be the natural carrier of segments (e.g. one text cell "work stopped 2024-11-04 – 2025-01-03") — appended as a
  LAST column, per the ADR-0545 precedent "appended, so every column an older export had keeps its letter" (4826-4827).
  Compare: `compare_workbook` (onepager_actions.py:1259) -> `compare_tableset` (onepager_compare.py:2792) — not read.
- The DATA drawer (studio HTML): `_data_drawer` (web/lodestar_studio.py:1112-1164) — Swimlane, [Unique ID], Item, Type,
  Start, Finish, Complete, [Row], [fields]. No done part. DESIGN-SYSTEM.md:311 "LODESTAR lists the same rows in its DATA
  drawer" — if the workbook gains a segments column, the drawer must too (or the two stop being "the same rows").
- The RECORD (what a restore reads): xlsx `_with_record` (called onepager_actions.py:1256) and the deck's customXml + alt text.
  session_payload.py:97-110 header "Done part", `_values_row` 248-266 writes `repr(done_part)` as the 12th cell; M2 §6:
  `VALUES_WIDTH` 12 refuses a 13th cell (session_payload.py:715-716). A restored deck with no segments in its record
  redraws ONE solid bar where the original drew gaps — a LAW 2 drift between a deck and its own restore. Persistence
  layer's call (M2/M1), listed here because every export carries the record.
- PPTX alt text: the record is read back by `pptx_read._alt_text` (reports/pptx_read.py:195-229) from EVERY `cNvPr` whose
  `descr` starts with `ITEM_DESCR = "LODESTAR item: "` (pptx.py:202). One item = ONE such shape today (`Activity:`).

## 7 Test oracles that READ painted output (each must learn the gap, or it passes a wrong slide / fails a right one)
- tests/reports/page_space_oracle.py (1880 lines; read 136-190, 340-360, 884-905, 1185-1200, 1540-1640):
  builds the scene from the LAYOUT (not the paint): ONE `bar` glyph x0..x1 (892), `done-span` x0..progress_x (899),
  `done-mark` (902); `DONE_KINDS = ("done-span", "done-mark")` (353) skipped by the overlap sweep (1140); an inside label
  is OK on `shape.kind == "bar" and text.owner in inside_of` (1197) — so a NAME OR DATE INSIDE A BAR OVER A GAP PASSES.
  `_expected_x` (1556-1583) recomputes the span END from done_part (one number) — keeps working if the END is unchanged;
  it has no notion of shaded RUNS. A gap needs: a glyph kind (e.g. "gap") per gap from layout fields, excluded from the
  bar's inside-text allowance, and a rule "no span over a gap" written FROM THE FILE (independent oracle: QC-1 — the
  oracle must not read the layout's own run list to judge the layout's run list; it needs segment dates from the
  case, as `Expect.summaries` (484) is the caller's file reading).
- tests/reports/test_onepager_progress_oracle.py:91 pins `oracle.DONE_KINDS == ("done-span", "done-mark")`; 438-466 one
  done-span per shaded item.
- tests/reports/deck_oracle.py (1015 lines): grep `done|Done|glyph|dash` -> NO done-span / done-mark glyphs (the brief's
  "deck_oracle glyphs done-span, done-mark" is page_space_oracle's, not deck_oracle's). deck_oracle judges pages / items /
  links / legend (d01-d20). CHECKED by grep only.
- tests/reports/test_onepager_progress_exports.py:683-770: per format (pptx, pdf) `[names of "Done part: "] ==
  [one per shaded item]` (713), extent x0..progress_x (719), fill LANE_TONE (721), `order[i-1] == "Activity: <name>"`
  (722: the span IMMEDIATELY after its bar), Label after (724); marks: one per `progress_x < x1` (757), right after its
  span (766). => a builder who draws N "Done part:" shapes, or draws a gap shape BETWEEN the bar and its span, turns these
  red; a lead note is owed (ADR-0564 anti-weakening) for any changed assert.
- tests/reports/test_onepager_painters_render.py:976-995 counts `Done part:` / `Done mark:` shapes (pptx) and `% Done part:`
  blocks (pdf). tests/reports/test_onepager_deck_exports.py:1163 `_x_extent(slides[where], f"Done part: {name}")` (one).
- Browser (Chromium) tests: tests/lodestar/test_lodestar_progress_browser.py:236-241 (`glyphs = .lss-glyph` per item;
  `first` must be the bar with fill `var(--viz-N)` 521; span/mark `at >= 1` and `aria-hidden` 526); 858 / 924;
  test_lodestar_progress_page.py:1017-1058 (counts of .lss-done-span / .lss-done-mark); test_lodestar_deck_browser.py:494;
  test_lodestar_studio_browser.py:1356-1381 (`bar = item.querySelector('.lss-glyph:not(.lss-done-span):not(.lss-done-mark)')`
  — a gap line carrying `lss-glyph` and drawn before the bar would be taken as "the bar"), 155 (`_centre`: the first
  `.lss-glyph` — on 6997 a one-day first segment would be the click target if segments are separate rects);
  test_lodestar_page_space_browser.py:343-406, 969, 1029 (`rect.lss-glyph` = the bar whose hue colours inside text).
- tests/web/test_onepager_bar_ink.py:573 — done-mark contrast per view (a gap colour would need the same contrast proof
  against the lane BAND, `.lss-band` fill `var(--viz-N)` at `fill-opacity:.07`, lodestar_studio.css:379).
- No "cut" glyph exists in ANY painter (grep `cut` in pptx.py / pdf.py / lodestar_slide.js / onepager.js: only prose
  hits, pptx.py:1287/1469, pdf.py:1091/1474). A window cut is purely the layout moving x0/x1 + a text note.

## 8 What drawing N solid segments joined by a dotted stretch takes, painter by painter
Premise (DESIGN-SYSTEM.md:241-242, lodestar_slide.js:3-5, pdf.py:300-305): the LAYOUT owns geometry; every painter reads.
So the layout must emit, per Placed / PlacedCompare, the GAP x-runs (already clipped to the drawn [x0, x1] and to a
window cut) and the SHADED x-runs (= [x0, progress_x] ∩ solid runs) — M2 §2/§7 names the fields; a painter computes none.
- SVG (lodestar_slide.js `paint` 349-357): keep the bar's `<rect>` first? NO — a solid rect under a gap hides nothing
  the gap line would show (the gap must be ground, not bar). Two shapes possible:
  (a) ONE bar element clipped by a `<clipPath>` holding one rect per SOLID run (the existing `clipped` 138-145 with a
      list of bands) — the bar stays ONE element and the item's FIRST `.lss-glyph` (browser pins §7 hold), its
      `transform-origin` reveal unchanged; inner segment ends are square (clip), outer ends keep `rx: 1.2`.
  (b) N `<rect>`s, one per segment — the first becomes "the bar" for every `.lss-glyph` query (§7: `_centre`,
      `rect.lss-glyph`, `first`) — on 6997 that is a 1-day sliver.
  Then the span: `finishedPart` with a clipPath of the SHADED runs (one element, still one `.lss-done-span`), the mark
  unchanged (1 pt before progress_x). Then the gaps: one `<line>` per gap at `y = p.y`, stroke `var(--viz-H)`, a new
  class (e.g. `lss-gap`, lodestar_studio.css: stroke-width + `stroke-dasharray`), `aria-hidden`, drawn AFTER the span
  and mark (so the browser pins' order "bar, span, mark" holds) and BEFORE the badge / dates / label (so text stays on
  top). If the gap carries `lss-glyph` + `origin` it grows with the reveal; it must NOT carry `lss-shaft` (460).
- PPTX (pptx.py `_timeline_slide` 1712-1725, `_compare_slide` 2076-2089): the `Activity: <name>` shape carries the ITEM
  RECORD (`descr`) — keep it ONE shape: a `custGeom` with one `<a:path>` per segment (DrawingML's `pathLst` takes several
  paths; `freeform` 770-~808 writes ONE path today and has no `descr` kw) — or keep the roundRect and LIFT nothing.
  N shapes named `Activity: <name>` would each need (or lack) the descr: the record reader takes EVERY descr (§6).
  Span: `done_span_points(x0, x1, y0, h, r1, left=r0)` per shaded run (288-~320 already clips a band), ideally as ONE
  freeform with several paths so `Done part: <name>` stays one shape (§7 pins). Gap: `s.hline(g0, g1, p.y, hue, w,
  dash="sysDot", name=f"Gap: <name>")` — needs a `dash` kw on `hline` (728-737) passed into `_ln` (524-528).
- PDF (pdf.py `_timeline_page` 1212-1222, `_compare_page` 1381-1392): bar = `shape` roundRect + white edge; segments =
  either `clipped` with a union clip (several `re` then `W n`) of the outer roundRect, or N roundRects. Span = one
  `clipped` with a union clip of the shaded runs (keeps one `% Done part:` block). Gap: `hline` + new `dash` kw
  (`_paint` 316-330 already turns `"sysDot"` into `[w 2w] 0 d`).
- LEGEND (if the slide must say what the dotted stretch means — MS Project's own legend is not on the screenshot): a new
  kind in the LAYOUT's legend head (onepager.py:4203-4218; Compare onepager_compare.py:~1928) decided like
  `shade_shows` — and a branch in lodestar_slide.js `legend` (214-246), pptx.py's two legend loops (1745-1790,
  2133-2192), pdf.py `_legend_glyph` (1013-1069), and POLARIS²'s two legend loops (onepager.js:151-155,
  onepager_compare.js ~209-213) — every one of them otherwise falls to a LANE CHIP with color -1 silently. Words =
  the operator's (like PROGRESS_LEGEND, onepager.py:3295): NOT the builder's to invent.

## 9 LAW 1 (what a new shape carries)
- PPTX: a gap / segment shape built with `s.hline` / `s.freeform` / `s.shape` without `descr` writes `cNvPr id name` only
  (`_cnv` pptx.py:564-570: "No descr attribute at all without one"). Its name `Gap: <item name>` repeats the item name
  already on the slide (`Activity: <name>`, `Label: <name>`). NOTHING NEW — unless a builder writes segment DATES into a
  name or the alt text: then the deck carries dates the slide does not print (the file's own dates; the deck is CUI-
  marked as a whole) — a ruling, not a default. PDF: `% Gap: <name>` comment in the content stream (`_mark` 309-310) —
  the same name. SVG: an `aria-hidden` line carries no text. XLSX/drawer: a segments column carries the file's dates
  (same class as Start/Finish already there).
- `% <name>` comments in the PDF and shape names in the PPTX are where an item name already leaves in today's exports;
  no new egress path (no network, no new file). CHECKED by reading the writers; no LAW 1 guard run.
  (Probe run: `node -e` of onepager.js's `laneVar(-1)` arithmetic -> `var(--lane-0)`, a token sf-themes.css does not
  define. Python's `LANE_PALETTE[-1 % 10]` = index 9.)

## 10 MUST CHANGE (only if a split rule is ruled; painter/export layer; layout fields are M2's list)
- web/static/lodestar_slide.js:349-357 `paint` items loop — draw segments (bar clipped to solid runs, or N rects) + gap lines
- web/static/lodestar_slide.js:138-145 `clipped` — accept a LIST of bands (one clipPath, N rects)
- web/static/lodestar_slide.js:149-154 `finishedPart` — clip to the layout's SHADED runs, not x0..progress_x
- web/static/lodestar_slide.js:214-246 `legend` — a branch for a gap kind (only if one is ruled)
- web/static/lodestar_studio.css:~388-408 — a new `.lss-gap` rule (stroke from the bar's `--viz-N`, dasharray), tokens only
- reports/pptx.py:1712-1725 `_timeline_slide` and 2076-2089 `_compare_slide` — segments + gaps; ONE record-carrying shape
- reports/pptx.py:1464-1489 `_finished_part` — shaded runs (done_span_points per run; ideally one multi-path freeform)
- reports/pptx.py:728-737 `_Slide.hline` (or 614 `segment` / 770 `freeform`) — a `dash` keyword into `_ln` (524-528)
- reports/pptx.py:1745-1790 and 2133-2192 — legend loops, a gap kind (if ruled)
- reports/pdf.py:1212-1222 `_timeline_page` and 1381-1392 `_compare_page` — segments + gaps
- reports/pdf.py:959-977 `_finished_part` and 407-434 `_Page.clipped` — shaded runs (union clip)
- reports/pdf.py:501-510 `_Page.hline` (or 462 `segment`) — a `dash` keyword through `_paint` (316-330)
- reports/pdf.py:1013-1069 `_legend_glyph` — a gap kind (if ruled)
- web/static/onepager.js:129-145 and onepager_compare.js:176-200 — ONLY if POLARIS² is ruled to draw gaps (today it draws no progress)
- reports/onepager.py:4818-4877 `onepager_tableset` and web/lodestar_studio.py:1112-1164 `_data_drawer` — only if a per-item segments column is ruled (keep them "the same rows")
- tests/reports/page_space_oracle.py:884-905 (scene: gap glyph), 1140 (sweep), 1197 (no inside text over a gap), 1556-1583 (shaded runs) — from file dates, not the layout's runs
- tests/reports/test_onepager_progress_exports.py:683-770, test_onepager_painters_render.py:976-995, test_onepager_deck_exports.py:1163, tests/lodestar/test_lodestar_progress_browser.py:236-241/521-527, test_lodestar_studio_browser.py:155/1380, test_lodestar_page_space_browser.py:343-406/1029 — re-read; any changed assert needs a lead note (ADR-0564)

## 11 TRAPS (what would bite a builder)
1. FOUR painters, one geometry: lodestar_slide.js, pptx.py, pdf.py (+ the legend in each). Changing one and not the
   others breaks "the page IS the preview of the slide". POLARIS²'s two painters ignore progress today — decide them
   explicitly (DESIGN-SYSTEM.md:241 binds them to the layout).
2. The ITEM RECORD rides on the bar shape's alt text (pptx.py:1712-1723 `descr`); the reader takes EVERY `LODESTAR item:`
   descr (pptx_read.py:221-226). Splitting `Activity: <name>` into N shapes and copying the descr = N items on restore;
   dropping it from all but one changes which shape a re-save keeps.
3. Shape-ORDER pins: the span must stay IMMEDIATELY after `Activity:` (test_onepager_progress_exports.py:722) and the mark
   immediately after the span (766); in the browser the bar must be each item's FIRST `.lss-glyph` with a `--viz-N` fill
   (test_lodestar_progress_browser.py:521). Draw gaps AFTER the mark and BEFORE the badge/dates/label.
4. Shape-COUNT pins: one `Done part:` per shaded item (…progress_exports.py:713; painters_render.py:982/994;
   deck_exports.py:1163; browser counts). N runs as N shapes turns them red — one multi-path shape / one union clip keeps them.
5. Every new PPTX shape takes an id (`_id` 560-562): every LATER shape's id shifts on a slide with a gap; a test or a diff
   tool keyed on ids/positions moves. A slide with NO split must stay byte-identical (the 2.5 rule M2 §1c states).
6. DASHED ALREADY MEANS SOMETHING: the Compare PRIOR ghost is a dashed outline (pptx `dash="dash"` 2014/2028, pdf 1329/1342,
   css `.lss-ghost` 1.6 1.2), and DESIGN-SYSTEM.md:117 "baseline = muted dashed". The gap must read as a DOTTED centre
   line in the bar's own hue (MS Project; month grid uses `sysDot` / `1 2` already) — never a dashed outline.
7. Inside text over a gap: `place_label` / `place_runs` measure the OUTER bar (M2 §2); the oracle allows any inside text
   on "its own bar" (page_space_oracle.py:1197) — so the oracle would PASS a name centred over 6997's gap. Fix the layout
   AND teach the oracle, from file dates (QC-1: an oracle independent of the thing it judges).
8. The done MARK at a segment end (5541 / 5540: Stop = end of segment 2): `px < p.x1` (lodestar_slide.js:153, pptx 1482,
   pdf 973) still draws the 1-pt mark — it then looks like the segment's end cap; a rule is owed (M2 §6).
9. One-day segment: LODESTAR puts a date at the START of its day (PROBE §4 convention note) — 6997's first segment
   2024-11-01..2024-11-01 is 0 pt wide by `x(start)..x(finish)`; the outer bar's 3-pt floor (BAR_FLOOR) does not apply
   to a segment. MS Project draws it as ~1 day (PROBE §1: x 1279-1282).
10. PDF re-strokes the white edge on the done span (pdf.py:972 `line=_WHITE`), the deck does not (pptx.py:1481
    `line=None`): a per-run span in the PDF draws a white edge at every inner run end unless the union clip is used.
11. `hline` / `segment` / `freeform` take NO dash in either writer (pptx 728/614/770; pdf 501/462/512) — only `shape`
    and `vline` do. Adding a kw is small, but `_DASHES` (pdf.py:140) knows only `sysDot` and `dash`; a new preset
    (e.g. `dot`) must be added to `_DASHES` or the PDF raises KeyError where the deck writes it.
12. The legend's catch-all: a new legend kind not named in a painter becomes a LANE CHIP with e.color -1 (pptx/pdf:
    LANE_PALETTE[9]; POLARIS²'s JS: `var(--lane-0)`, undefined) — silently wrong, no error.
13. A legend entry moves the others (PROBE §5: the Shaded entry moved two entries right by 143.18 pt) and can change
    `legend_zone` capacity -> the lanes' room -> pagination; only on slides that carry a gap.
14. The window: a gap must arrive clipped to the drawn [x0, x1]; a window wholly inside a gap leaves a bar that is ALL
    dotted line, and today's `shade_shows` says "Shaded" there (M2 §2(b)) — painters must not "fix" that locally.
15. The restore: segments not in the record (VALUES_WIDTH 12, M2 §6) => a restored deck redraws solid bars — the
    original and its restore disagree (LAW 2).
16. Reveal animation: `.lss.is-reveal .lss-glyph` scales from `transform-origin` x0 (css:459); `.lss-shaft` gets
    `stroke-dasharray:var(--len)` on reveal (460) — a gap line given `lss-shaft` loses its dots during the reveal.
17. `lodestar/LODESTAR.pyz` must be rebuilt (`python tools/lodestar/build_lodestar.py`) after editing any carried file;
    tests/lodestar/test_lodestar_pyz.py holds it byte-identical (CLAUDE.md). Contrast proofs per view
    (tests/web/test_onepager_bar_ink.py) cover the done mark; a gap colour other than the bar's hue needs its own.

## 12 UNVERIFIED (not checked in code or not executed)
- Nothing here was RENDERED: the multi-rect clipPath (SVG), the union `re ... W n` clip (PDF) and a multi-`<a:path>`
  custGeom (PPTX, and how LibreOffice / PowerPoint render it) are spec-level claims, not run.
- What the operator wants at a segment's INNER ends (rounded like the bar's outer ends, or square), the gap's stroke width,
  dot pitch, and whether the dotted stretch is in the bar's hue or a muted ink — screenshot says the bar's blue, thin;
  not measured to the pt.
- Whether a legend entry for the dotted stretch is wanted, and its words (operator's).
- Whether POLARIS² lists ever carry a percent (non-schedule shading via `shade_part`'s `percent >= 100` branch) — not traced.
- `compare_tableset` (onepager_compare.py:2792) columns — not read.
- lodestar_studio.js beyond the three `LSSlide.paint` call sites and `ringRemoved` — not read in full.
- The PRIOR (ghost) side's splits on Compare — out of this layer (M2 §5); the ghost painters draw ONE dashed outline.
- No test was run (mapper: read-only); the browser-test claims are read from the test sources.

Status: DONE (2026-12-10).
