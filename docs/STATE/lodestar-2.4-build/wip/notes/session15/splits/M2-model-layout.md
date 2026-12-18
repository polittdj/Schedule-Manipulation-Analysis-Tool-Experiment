# M2 — split bars: THE MODEL AND THE LAYOUT (mapper, read-only)
Tree: /tmp/claude-0/s/563901153162/scratchpad/wt-738 @ 403324c (branch claude/nice-fermi-vwsjau). Written as I go.
Paths below are relative to the tree's `src/schedule_forensics/` unless written in full.

## 0 Facts read (not mine; testimony re-read)
- R-78 (LEAD-RULINGS-A181.md:66-75): operator said "YES" to drawing gaps "like MS Project"; WHEN not decided; nothing built.
- splitprobe.txt (MPXJ's own answer): 6997 two work splits [2024-11-01 08:00-17:00] [2025-01-06 08:00 - 2025-03-14 17:00];
  Stop 2025-02-07 17:00 = status date; 34 tasks of 2126 have >1 split; summaries 0 ranges; every other flagged leaf ONE range = Start..Finish.
- Screenshot (msproject.png, read): 6997 row = a 1-day block on 11/1, a DOTTED line to Jan 6, a solid bar to 3/14; the dark progress
  line is drawn on the first block and on the second block up to the red status line — NOT along the dotted stretch.
  5541 / 5540: two dotted stretches; the second crosses the red line; progress ends at the end of the 2nd segment (2025-01-10) = their Stop.
- The converted MSPDI (checked by me): 6997's assignment (UID 21828) has `<ResourceUID>-65535</ResourceUID>` and four
  `<TimephasedData>`: T2 11-01 8h | T2 11-04..2025-01-03 with NO `<Value>` | T2 2025-01-06..02-07 192h | T1 02-10..03-14 192h.
  READER TRAP (not my layer, noted once): `reports/schedule_read.py:1113 _refuse_unread_assignments` `continue`s on
  `resource_uid < 0` (line 1120) — the product's own reading of assignments skips an unassigned (-65535) booking. A split
  reader that copies that rule sees NO time-phased data for 6997.

## 1 One task, reader row -> drawn bar (Timeline)
1. `web/lodestar_schedule.py:180 document()` — for each selected `SchedTask` (`reports/schedule_read.py:203`, fields: uid, id,
   name, start, finish (datetimes), percent, milestone, summary, …, `values` = (key, stored text) pairs; NO segment / timephased
   field exists on SchedTask — checked the whole dataclass, lines 203-224) builds `OnePagerItem(lane, name, start.date(),
   finish.date(), row, None, "", uid, percent=, shape=, extras=, done_part=_done_part(task))` (lines 208-222).
   `_stored_dates` (787) = `task.start.date(), task.finish.date()`.
2. `lodestar_schedule.py:794 _done_part(task)` — None for summary / milestone / percent<=0; 1.0 at >=100; else Stop read from
   `value(task,"std:Stop")` (817); num=(Stop-Start) µs, den=(Finish-Start) µs, days=(finish.date()-start.date()).days;
   k = half-up(num*days/den) (828); part = round(k/days, 6). Stop/Start/Finish only — no segment, no Resume.
3. `reports/onepager.py:499 OnePagerItem` — frozen dataclass; 2.5 fields percent, shape, extras, slack_days, done_part (540-544),
   done_part LAST. `__repr__` = `_repr_since_2_4` (484): a post-2.4 field is printed ONLY while != its default.
4. `onepager.py:3945 build_layout` -> `_timeline` (4028) -> `scene().pack` (4231) and `draw` (4362).
   - x scale: `x_of(d, x0) = x0 + (d - t0).days / days * (x1 - x0)` (4069-4070): WHOLE CALENDAR DAYS, a date's x = its 00:00.
   - pack (4246-4310): `start, finish = drawn_dates(it)`; `xs, xe = x_of(start), x_of(finish)`; bar: `xe = max(xe, xs+3)` (4265);
     window cut `xs, xe = max(xs, x0), min(xe, x1)` + 3-pt floor inside the chart (4266-4269); `bar = (xs, xe)` (4271) — ONE
     interval. Labels: `place_runs(name, mdy(it.start), mdy(it.finish), bar, (x0,x1), …)` (4280) or `place_label(label, left,
     right, bar, …)` (4296) — both take ONE `bar` tuple. Packing extent: `take_row(row_end, label_rows, spot, …)` (4308).
     `_Row(it, row, xs, end, spot, label, impact, done_r)` (4310) — x0/x1 only.
   - draw (4415-4463): `part = part_of(it)` = `shade_part(it.milestone, it.percent, it.done_part, bool(it.shape))` (4072-4075);
     if `shade_shows(*drawn_dates(it), part, window)` (4423): `a = x_of(start)`, `b = max(x_of(finish), a+3)`,
     `shaded = progress_x(part, a, b, (p.x0, p.x1))` (4424-4426). `Placed(... x0=p.x0, x1=p.x1, ..., progress=min(100, percent),
     progress_x=shaded, done_part=part)` (4428-4462).
   - legend: `("progress", PROGRESS_LEGEND)` iff any shown item `shade_shows(...)` (4211-4216) — decided in DAYS before the x scale.
5. `onepager.py:2995 Placed` — x0, x1 (ONE rectangle), label_*, done/done_x/done_r (the CHECK disc), 2.4 date runs (3047-3056),
   2.5 `progress, progress_x, slack, done_part` LAST (3067-3070).
6. `onepager.py:4768 layout_json = asdict(layout)` — EVERY Placed field goes to the painters' JSON (and so into every digest
   that hashes `asdict`), unless stripped by name. `deck_json` (3908) = `[layout_json(p) for p in deck.pages]` + size/continued/more.

## 1b Where a segment list would live
- MODEL: a new LAST field on `OnePagerItem` (after `done_part`, 544), e.g. `segments: tuple[tuple[dt.date, dt.date], ...] = ()`
  (name is a proposal; nothing of the kind exists today — grep "segment|split" in reports/onepager.py: only `_SPLIT_RE` (92),
  a DATE-RANGE text splitter, unrelated). DEFAULT `()` MUST MEAN "one segment = the bar": a one-segment task stores `()`,
  never `((start, finish),)`, or `_repr_since_2_4` prints it, the session record grows, and equality between a restored and a
  live item changes. The gap is the COMPLEMENT of the segments inside start..finish (store segments, derive gaps; or vice versa —
  one only).
- Resolution: the item's dates are whole DAYS (`start: dt.date`); MPXJ's ranges are instants (08:00 / 17:00). Segment edges
  rounded to drawn days the way the bar's own are: a segment [d1 08:00, d2 17:00] is drawn x_of(d1)..x_of(d2) — the SAME
  convention as the bar (x_of(finish date) = 00:00 of the finish day; the probe's PROBE.md §3 "a bar runs x(start date) ..
  x(finish date) (start of the finish day)"). TRAP: a ONE-DAY segment (6997's 2024-11-01) is then 0 days wide: x_of(d)..x_of(d)
  -> needs its own floor (the bar has `max(xe, xs+3)`; nothing floors a segment).
- LAYOUT: a new LAST field on `Placed` (after `done_part`, 3070) and on `PlacedCompare` (onepager_compare.py ~1414), e.g. the
  drawn x-runs of the solid pieces (after a window's cut), default `[]` / `()`; painters compute no geometry (Layout docstring
  3156 "No painter computes geometry") so the GAP x-runs must be in the layout, not derived by JS.

## 1c Digests / pins a new field touches (no byte may move for a ONE-segment task)
- `ADDED_2_5_ITEMS = ("progress","progress_x","slack","done_part")` onepager.py:1657, `ADDED_2_5 = ADDED_2_5_ITEMS` (1659).
  Pinned EXACTLY: tests/reports/test_onepager_progress_layout.py:169-176 (`== (...)` tuple, `names[-4:]`, `names[-14:-4]`,
  `OnePagerItem` last field `== "done_part"`, `CompareRow` last two `== ["current_percent","current_done_part"]`);
  tests/reports/test_onepager_progress_exports.py:1086 (set equality); test_onepager_date_runs.py:185-186, 887 (count
  `len(PLACED_2_2)+len(ADDED_2_4_ITEMS)+len(ADDED_2_5_ITEMS)`). A new field either JOINS ADDED_2_5_ITEMS (then these pins
  change -> a LEAD NOTE under ADR-0564's anti-weakening rule) or a new tuple (ADDED_2_5_SPLITS?) must be added to EVERY strip.
- `SWITCH_OFF_POPULATION_SHA256` tests/reports/test_onepager_date_runs.py:1735 — sha over 648 slides' `asdict(layout)` with
  `ADDED_2_4 | ADDED_2_5` keys dropped (`strip_added` 1534-1539; the pristine `_WORKER` 1746 uses `getattr(op,"ADDED_2_5",())`).
  A Placed field NOT in those two tuples enters the JSON of every slide -> the digest moves for EVERY case, one segment or not.
  So: the field's name must be in a stripped tuple (both `strip_added` and `_WORKER` read the tuples by name — adding the name to
  ADDED_2_5 is enough for both).
- `_MAIN_BYTES` tests/reports/test_onepager_painters.py:1577-1612 — painter output bytes (pptx/pdf) per case; moves if an
  exporter writes anything for a one-segment bar (it must write nothing new). UNVERIFIED: which cases, I read only the
  reference lines 1577, 1609-1612.
- `Z_DIGESTS` test_onepager_progress_layout.py:186-190 — Z1 timeline / Z2, Z3 compare: (layout JSON stripped of ADDED_2_4 +
  ADDED_2_5 (`_stripped` 193-199), pptx bytes, pdf bytes), 16-hex prefixes. 0 % tasks: a new Placed key not in ADDED_2_5 moves
  the first digest; a new record cell / alt-text word moves the 2nd and 3rd ("a blank twelfth values cell on every row moves
  every pptx and pdf digest" — the test's own docstring, 221-224).
- THE SESSION RECORD (not my layer, flagged): reports/session_payload.py:95-110 `VALUES_WIDTH = 12`, `_values_row` (248-265):
  eleven cells, a twelfth (done_part) ONLY when not None; restore `schedule_from_record` (~470-513) -> `_values_of`. A segment
  list as a 13th cell is POSITIONAL: a row with segments but no done_part (e.g. 0 %? impossible for MPXJ? — a 0 % task with a
  split IS possible in MS Project) has no 12th cell to stand behind. LAW 1: segments are dates of the file's work — a stored
  field the analyst did not select travels in every export (same LAW-1 sentence as done_part, session_payload.py:97-101).

## 2 What in the layout assumes a bar is ONE rectangle (Timeline; Compare in §5)
Keep `Placed.x0/x1` = the OUTER ends (first segment's start .. last segment's end = the task's Start..Finish: MPXJ's segments
begin at Start and end at Finish on all four split tasks, splitprobe.txt). Then everything keyed on the outer ends is unchanged:
- PACKING: `pack` extent = `take_row(..., spot, ...)` over `bar=(xs,xe)` (onepager.py:4261-4310) — outer ends; unchanged.
- LINK ANCHORS: `onepager.py:4720 _logic` — `left, right = (p.x0, p.x1)` (4743); `Anchor(left, right, p.y, *drawn_dates(it))`
  (4762); `onepager_links.py:250 Anchor`, `route` (332: tip on `b[0]`, STUB_IN 6.0 / HEAD 4.2, 229-231). FS enters at the
  succ's left end = first segment's start; FF/SF end at the last segment's end — both solid ends, never in a gap. Unchanged.
  OBSTACLES: `Obstacle(p.key, p.y, left, right, …)` (4752/4756) — ONE x-extent; `crossings` (onepager_links.py:314, 325
  `it.x0 - CROSS_PAD <= cx <= it.x1 + CROSS_PAD`) counts a vertical leg through a GAP as crossing the bar (BAR_COST 10).
  Conservative (the dotted stretch is ink too) — no change needed; a builder must NOT "open" gaps to legs without a ruling.
- DATES AT THE BAR: `place_runs(name, mdy(it.start), mdy(it.finish), bar, …)` (onepager.py:2576; called 4280) — beside the
  outer ends: unchanged. BUT the INSIDE placements: `place_runs` step 2 (dates inside "at its left/right end", 2613-2616) and
  `place_label` steps 0/3 (`inside and inside_first and bar is not None and ... full_in + 4 <= bar_w` 2474; 2511) measure
  `bar_w` over the WHOLE outer span. With a gap, an inside start date at the left end of 6997 lands on the dotted stretch
  (the 1-day first segment is 0-3 pt wide), and an inside NAME may be centred across the gap — contrast ink (`start_inside`,
  set in the bar's contrast colour, Placed doc 3038-3046) on no bar. `place_runs` already has `solid: bool = True` (2584) —
  the Compare's outline-ghost rule "nothing is set inside one" (2613) — the seam a builder can reuse (inside only within a
  solid run wide enough). UNVERIFIED: whether `solid=False` alone gives the right answer (I did not run it).
- THE DONE MARK (check disc): `done/done_x/done_r` (Placed 3010-3012) stands BESIDE the shape on its label's side (DONE_F
  comment 3494-3496) — keyed on outer ends; unchanged.
- THE DONE SPAN (shading): `progress_x(part, a, b, drawn)` (3342-3349) = ONE x: shading is painted x0..progress_x as ONE
  rectangle (painters; not my layer — UNVERIFIED in JS). With gaps, x0..progress_x crosses every gap left of the Stop — the
  LAW 2 defect of §3. A segment-aware shading needs the shaded RUNS (x-intervals) in the layout (Layout docstring 3156:
  "No painter computes geometry"), not a painter clipping x0..progress_x against the solid runs.
- THE SLACK RUN: `slack` is a Compare label text (onepager_compare.py:1617 `slack_run`) — no geometry; unaffected.
- DATA-DATE LINE gaps (`line_gaps`, 4507) — text boxes only; unaffected.
- A WINDOW CUT (`pack` 4266-4269; `shade_shows` 3315-3339; `window_items` 3247 via `overlaps` 3242):
  (a) the cut falls INSIDE a gap (window [2024-12-01, …] on 6997): the drawn bar starts at x0 in the dotted stretch; the solid
      runs must be clipped to [x0, x1] too, and a run wholly outside dropped; the start date run stands beside the CUT edge
      as today (the cut note names the item, 4189-4196).
  (b) the WHOLE window inside a gap (e.g. [2024-12-01, 2024-12-31] on 6997): `overlaps(start, finish, window)` is True (3244)
      -> the item is KEPT and drawn as a bar across the whole chart — under splits, a dotted line only. Today
      `shade_shows` (3339) = `int(0.736842*133+0.5)=98 > (2024-12-01 - 2024-11-01).days=30` -> True -> the legend's
      "Shaded…" entry (4213-4216) AND `progress_x` clamped to drawn[1] (3349): the WHOLE visible width is shaded, over
      a stretch the file records no work in. A segment rule must make `shade_shows` (the legend's decision, in DAYS, before
      the x scale) segment-aware too, or the legend says "Shaded" with nothing shaded (it is "the ONE computation the legend
      and the span share" — 3315-3321, compare 1606-1614).
  (c) the 3-pt floor (4268-4269) is for the OUTER bar; a one-day segment (0 drawn days, §1b) has no floor.
- MILESTONES: `it.milestone` -> diamond at finish (`when_drawn` 3266) — segments must be ignored (MPXJ gives a milestone 1
  range or 0; UNVERIFIED for a milestone with a split — none in the 18 flagged tasks).
- `_Row` (3481-3491) carries x0/x1 only: a segment run list must be carried from `pack` to `draw` (or recomputed in `draw`
  from the item with the SAME x_of and cut — `draw` already recomputes `a, b` that way for the shading, 4424-4425).

## 3 LAW 2: the "done part" with segments
TODAY (measured, not inferred): `_done_part` on hand-built SchedTasks with the probe's instants (python, this tree):
  6997 part 0.736842, days 133, k 98 -> shaded x(2024-11-01) .. x(2025-02-07)  [= head-state.json's 0.736842, PROBE §3]
  5541 0.767857, 224, k 172 -> 2024-07-22 .. 2025-01-10 ; 5540 same ; 5543 0.892857, k 200 -> 2024-07-22 .. 2025-02-07.
  x_of puts a date at its 00:00 (onepager.py:4069-4070), so 6997's shading is drawn over calendar days 2024-11-01 .. 2025-02-06
  — ONE rectangle that covers the whole gap 2024-11-02 .. 2025-01-05 (65 calendar days; the file's no-work block is
  2024-11-04 .. 2025-01-03, MSPDI T2 block with no <Value>). MS Project (screenshot) draws progress on 11/01 and on
  2025-01-06 .. the red line (2025-02-07 end of day) ONLY — never along the dotted stretch. For 5541 / 5540 today's shading
  covers their first gaps (2024-11-02..12-04 / 2024-09-18..10-13) too. 5543: its one-day gap 2025-01-13.
  So whether or not gaps are drawn, today's shading paints "work done" across stretches the file records as no work (34 tasks
  of 2126 in this file have >1 split — splitprobe.txt last line; how many are flagged+in progress beyond these 4: UNVERIFIED).

CANDIDATE RULES (what each draws for 6997; what it needs):
- R0 status quo (no segments): above. Needs nothing. Contradicts MS Project on 4 of the 8 in-progress flagged tasks.
- R1 CLIP today's span to the solid segments: shaded = [start, start+k days] ∩ segments. `done_part` (the NUMBER, the record's
  12th cell, every L-15/L-16 pin) is UNCHANGED; only geometry changes. 6997: seg1 (11/01) + 2025-01-06 .. 2025-02-07.
  5541: seg1 + seg2 whole (k ends 2025-01-10 = seg2's end), seg3 none. 5540 the same. 5543: seg1 + 2025-01-14..02-07.
  = the screenshot's dark line on all four (PROBE §1 pixel runs) TO THE DAY, modulo the existing whole-day convention.
  Needs: segments (dates) per task + today's Stop. Layout needs shaded RUNS (list), and `shade_shows` must test
  "any shaded run inside the window" (§2 (b)).
- R2 ACTUAL-WORK blocks: shade exactly the MSPDI assignment's Type-2 blocks with work > 0 (up to Stop). On the four tasks
  identical to R1 (6997: T2 11-01 8h, T2 2025-01-06..02-07 192h). Needs the assignment time-phased data (an independent witness
  of R1, not a rule to ship: multi-resource tasks, and the -65535 skip in `_refuse_unread_assignments`, schedule_read.py:1120).
- R3 RE-SHARE over worked days (done_part = worked-to-Stop / all worked days): CHANGES the number for every split task, breaks
  `progress_x`'s `a + part*(b-a)` mapping (onepager.py:3349) on a bar with gaps, and every L-15 hand pin's meaning. Not
  compatible with today's geometry; listed only to reject.
- DRAWN-DAY CONVENTION (a ruling, not a rule): a bar is drawn x(start date) .. x(finish date) (00:00 of the finish day —
  PROBE §3 "start of the finish day"). Applied to a segment, 6997's ONE-DAY first segment is 0 pt wide (vanishes; MS Project
  shows it ~1 day / 3-4 px). Options: (i) segment end = x(end date + 1) for every segment but the last (last = x(finish),
  the bar's own end) — inconsistent ends; (ii) a per-segment 3-pt floor like the bar's (4265) — width no longer days;
  (iii) change the bar's convention to end-of-finish-day — moves EVERY bar's byte (SWITCH_OFF digest, _MAIN_BYTES, Z digests).
  Not mine to choose: lead/operator.

## 4 Summaries (L-1: never shaded)
- `_done_part` returns None for `task.summary` (lodestar_schedule.py:813); `shade_part(schedule=True)` returns the item's
  done_part (onepager.py:3310-3311) -> a summary is never shaded. A segment field defaulting to `()` draws a summary as today's
  one plain bar.
- MPXJ: `getWorkSplits()` = 0 ranges on all 3 summaries (6446, 6528, 5570 — splitprobe.txt). The MSPDI: 6528 and 5570 each
  have ONE assignment (ResourceUID -65535) with NO <TimephasedData>; 6446 none (checked by me). So a reader deriving segments
  from time-phased blocks gets nothing for them — nothing to do, PROVIDED the reader gives a summary `()` explicitly (not "one
  segment from Start..Finish" — that also stores `()` if the rule "one segment = ()" holds).
- What MS Project DRAWS for a summary over split children: UNVERIFIED — the operator's screenshot has "Summary Tasks"
  UNCHECKED (PROBE §1/§2: IDs 1239, 1244, 1251 hidden), so there is no oracle on this file. My belief (not checked): MS
  Project's Summary bar style is one bar over the children's span with no split rendering. Settle by a screenshot with
  Summary Tasks checked.

## 5 Compare (PRIOR and CURRENT, each with its own segments)
- `onepager_compare.py:247 CompareRow` — carries `current_percent`, `current_done_part` (298-300) only; pinned LAST two
  (test_onepager_progress_layout.py:175). Built in `compare_onepager_docs` (600): `from_current` (~828-851), `from_prior`
  (~853-874: NO done part — a PRIOR is never shaded), matched rows (~896-922). Segments would need `prior_segments` and
  `current_segments` there (three constructors).
- Geometry: `_compare.shape(start, finish, milestone, x0)` (1757-1776) -> ONE `(xs, xe)` per side, cut at the window, 3-pt
  floor; pack (1966-1973): `cur = shape(current…)`, `ghost = shape(prior…)` ONLY when `r.status != UNCHANGED`; draw (2229-2253):
  `px0, px1 = pk.cur`, `gx0, gx1 = pk.ghost`, shading `progress_x(part, a, b, pk.cur)` on the CURRENT bar only.
  `PlacedCompare` (1320-1415): x0/x1 (current), ghost_x0/ghost_x1 (prior), arrow, 2.5 fields last.
- TRAP — UNCHANGED is decided on DATES ONLY: `_status(start_delta, finish_delta)` (464-471); `row_changes` (1146-…) lists
  rename / swimlane / date moves only. A task whose work split APPEARED or MOVED between PRIOR and CURRENT with the same
  Start/Finish is UNCHANGED, drawn once, no ghost (1971-1973) — the prior's segments never show, and the change log says
  nothing. Whether a split change is a "change" is an operator question.
- TRAP — the ghost is already a DASHED OUTLINE (`.opc-ghost{stroke-dasharray:1.6 1.1}` web/static/app.css:1258;
  `.lss-ghost{…stroke-dasharray:1.6 1.2}` web/static/lodestar_studio.css:388; the DD line is dashed too, lodestar_studio.css:429).
  A dotted gap stretch on the CURRENT bar reads as a ghost; a ghost's own gaps (dotted inside dashed) are illegible. Painter
  vocabulary needs a ruling (painters are not my layer).
- Arrow (`_arrow` 1778-1786) runs prior_finish -> current_finish: outer ends; unchanged. Link anchors on Compare
  (`_compare_logic` 2493-2525) read the current shape's x0/x1 and the ghost's: outer ends; unchanged.
- `compare_json` (1236-1246) does `asdict(doc)` and ISO-formats only the four named date fields: a new CompareRow field
  holding `dt.date`s would reach `json.dumps` raw (TypeError). It has NO caller in src (grep) — tests only? UNVERIFIED.
- `current_shade` (1606-1614) is the legend's and the span's ONE decision on Compare — same segment-awareness need as
  `shade_shows` on the Timeline (§2 (b)).

## 6 Painters' one-rectangle assumptions met on the way (NOT my layer — read only where the shading is drawn)
- PROBE §3 (updated, read): the head draws "EVERY bar ... one solid rectangle: NO gap is drawn anywhere"; dark shading 11/1/24 ->
  red line on 6997. PROBE §4: the shading's END equals MS Project's on all 8; "what is BETWEEN start and end is not".
- `reports/pptx.py:1463 _finished_part` — `done_span_points(p.x0, p.x1, y0, bar_h, px)`: the bar's rounded outline cut at
  `progress_x`, ONE freeform `Done part: <name>`, and `Done mark: <name>` = the last 1 pt before px when `px < p.x1`.
  `reports/pdf.py:958 _finished_part` — `pg.clipped((p.x0, px), …)` the same, one span. Both ONE span from the bar's left end.
  So the exporters DO compute clip geometry from (x0, x1, progress_x) — a segment rule needs either a run list in the layout or
  these two functions looping over runs; shape NAMES would repeat per run (`Done part: <name>` twice) — any tool keyed on
  shape name (the probe's pptx_diff, alt-text record readers) sees duplicates. UNVERIFIED: the JS painters (lodestar_slide.js,
  onepager.js) — not read.
- THE DONE MARK under R1: on 5541/5540 the shading ends EXACTLY at seg2's drawn end x(2025-01-10) (k 172) — the 1-pt mark
  then sits on the segment's last point, where the dotted stretch begins; with `px < p.x1` still true it is drawn, and looks like
  the bar's end cap. A rule is owed for a done point that coincides with a segment end.
- RECORD WIDTH: `session_payload.py:715-716` refuses a values row wider than `VALUES_WIDTH` (12): "wider than twelve cells". A
  13th (segments) cell written by a later build is REFUSED by 2.5.0's reader — the record format (SCHEDULE_FORMAT 4,
  session_payload.py:88) would have to move, or segments live elsewhere in the record (persistence layer's call).

## 7 MUST CHANGE (if R1 is ruled), one per line
- web/lodestar_schedule.py:180 document() — pass the task's segments into OnePagerItem (from a reader field that does not exist yet)
- reports/schedule_read.py:203 SchedTask — no segment field today (reader layer)
- reports/onepager.py:499 OnePagerItem — new LAST field, default () = one segment
- reports/onepager.py:1657 ADDED_2_5_ITEMS (or a new stripped tuple) — the new Placed/PlacedCompare field's name
- reports/onepager.py:2995 Placed — new LAST field: solid runs (and shaded runs) in x
- reports/onepager.py:4231 _timeline.scene.pack — carry/clip the runs with the window cut (4266-4271)
- reports/onepager.py:4362 _timeline.draw — shaded runs = [a, progress_x] ∩ solid runs (4421-4426)
- reports/onepager.py:3315 shade_shows — segment-aware (legend's decision, 4214) [also onepager_compare.py:1606 current_shade]
- reports/onepager.py:2406 place_label / 2576 place_runs — no inside text over a gap (`solid` 2584 is the seam)
- reports/onepager_compare.py:247 CompareRow — prior/current segments (constructors ~828-922)
- reports/onepager_compare.py:1757 _compare.shape and 2229-2253 draw — runs per side; 1320 PlacedCompare new LAST field
- reports/pptx.py:1463 and reports/pdf.py:958 _finished_part — one span today
- reports/session_payload.py:248 _values_row / ~700 _values_of — only if segments must survive a restore
- tests: test_onepager_progress_layout.py:169-176, test_onepager_progress_exports.py:1086, test_onepager_date_runs.py:185-186/887
  (exact-name pins of ADDED_2_5 / last fields — a lead note per ADR-0564 anti-weakening)
