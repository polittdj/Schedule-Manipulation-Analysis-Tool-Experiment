# PLAN 10 (LODESTAR 2.5.0) — what the slide draws (stage D2 as rulings 22 and 24 change it) AND MORE THAN ONE SLIDE (rulings 23, 25-28)

Planner `D3-plan`, session 8, 2026-12-06 from 00:02Z (`date -u`). Model: NOT the lead's — every fact carries the command that printed
it; the lead re-runs before use. B = `/tmp/claude-0/s/422178489013/scratchpad/build`, S = `$B/scratch/D3-plan`, M = the main tree.
TREE JUDGED: `2ba98ec3` (all of stage C but ruling 16) as `$S/tree` = `git -C $M archive 2ba98ec3 src tests tools pyproject.toml
lodestar | tar -x` (import proven: `cd $S/tree; PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` →
`…/D3-plan/tree/src/schedule_forensics/__init__.py`). The main tree's head is `36466642` = `2ba98ec3` + two planning documents
(`git diff --stat 2ba98ec3 36466642` → 2 files under `docs/…/session8/`).
THE PROTOTYPE `$S/r28` = that copy + ruling 28 ALONE (4 hunks in `reports/onepager.py`: `READABLE = FLOORS[0]`; `fit_rows`' ladder
`(READABLE,)` and its last check at `READABLE`; `emergency_gutter` at `READABLE`; import proven `…/D3-plan/r28/src/…/onepager.py`,
`o.READABLE` → `(7.0, 5.0)`). Its red twin `$S/r28m` (`LABEL_MAX` 14 → 13). Probes: `$S/probes/`. Notes: `$B/notes/D3-plan.md`.
NOTHING of the repository was edited; no git write; one process at a time; nothing left running.
REVISED by `P10-revise` (2026-12-06 from 00:51Z) after the attacks `truth` and `build`: every ruling, with its evidence line, is in
`$B/plan10/REVISION-10.md`; a change an attack caused is marked `REVISED [id]`. The rewritten parts: b.2, b.3, b.4, b.6-b.8, b.10,
(c), (d), (e), (f), (g), (h), HOW TO RUN, HOW LONG.

READ WHOLE: COMMON-S8, the brief; CONTRACT: the ask, rulings 1-5 and 19-28 (verbatim sections), D6, D7, G34, G35, G38, G43, G49, G50,
R-L1 (head); STAGE-RULES (head only — UNVERIFIED that nothing else in it bears); plan9 `D2-PLAN.md`, `REVISION-D2.md`, the six briefs'
OWN/order blocks and `_COMMON-D2.txt` (head); both maps of `maps10`; `S8-lead.md` (the LESSONs, group 5, the entries since 12:55Z).
NOT READ: ADR-0545's text (the map did not either); `onepager.js` / `onepager_compare.js` (plan9 did not either).

## (a) THE RULINGS AGAINST THE TREE AND AGAINST PLAN9

| ruling (its words, CONTRACT) | the tree `2ba98ec3` | plan9 | this plan |
|---|---|---|---|
| 22 "A": a lighter shade of the bar's colour (darker for the dark colours in PowerPoint and PDF) plus a thin line where "done" ends | nothing drawn (`grep -rn ADDED_2_5 src` → none, carried from plan9 row 1) | O1-A = b.3 span + DONE MARK, b.7 tone rule "35 % away from the inside ink" | KEPT whole (D2t, D2c, D2p) |
| 24 "I want you to match how Microsoft project does it." | `schedule_read` keeps `std:Stop` on every in-progress task: `p_stop.py ltf1` → `'partial': 108, 'partial has Stop': 108`; ltf2 `92 / 92` | b.2: `progress_x` = percent × the bar's calendar length | b.2 FALLS: the finished part ends at the file's own INSTANT, drawn as the FRACTION `done_part` of the bar (REVISED [P10T-01]), from ONE function with ONE switch (b.2 below) |
| 23 "no task dropped … go to two only if you have to" | `settle_capacity` step 3 leaves the LAST rows off by name (READ) | b.8: rows left off by name past the floors | b.8 FALLS: pages (b.3-b.9) |
| 25 "B": a label never loses a field | — | b.4 extras folded into `label`: KEPT | KEPT; nothing yields but the legend's chips (b.4) |
| 26 "A": as many slides as the tasks need | — | — | N slides, no cap (b.3) |
| 27 "A": Excel lists too | Excel lists leave rows off today | — | every LODESTAR document pages (b.3) |
| 28 "B": the text stops at a readable size (5.0 pt) | `FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))`, `EMERGENCY = (3.6, 3.4)` (READ) | — | the ladder ENDS at `READABLE = FLOORS[0]` (b.1) |

## (b) THE DESIGN

### b.1 The readable size — NUMBERS — the lead's model checks this
`READABLE = FLOORS[0] = (7.0, 5.0)`: row pitch 7.0 pt, label 5.0 pt. In the paged path `fit_rows` tries ONLY that floor (its
label rides at `max(5.0, min(LABEL_MAX, row × LABEL_F))`, READ: so a label is ≥ 5.0 whenever the pack at (7.0, 5.0) fits) and the
capacity trial (`emergency_gutter`) packs at `READABLE`. The smaller floors and `EMERGENCY` are never reached by a LODESTAR document.
- DEFINED BY THE LABEL, NOT BY THE PITCH: today 8 population slides have a pitch ≥ 7.0 with a LABEL of 4.6 pt (floor 2) —
  `odd28.py` → `timeline-053 … row_h 7.510 label 4.600`, `-161`, `-210`, `-228`, `compare-066`, `-084`, `-095`, `-282 … label 4.600`.
  A rule on `row_h` (as `size_notes`' "Dense" test is written) would miss them; the trial at (7.0, 5.0) does not.
- CAPACITY at the readable size (`p_cap.py` on `$S/tree`): `lanes=1 largest n with row_h>=7.0: 59 (label 5.00)`, `lanes=6 … 54`;
  at the old smallest size `lanes=1 fits 115 (row_h 3.62 label 3.40)`, `lanes=6 fits 105`.
- THE "Dense" / "Extremely dense" SENTENCES: NO case remains for a LODESTAR document. `dense28.py` → tree: timeline `Dense` 11,
  `Extremely dense` 17; compare 14, 35; r28: neither appears (`[(('compare', 'does not fit one slide even at the smallest size'), 67),
  (('timeline', …), 47)]`). `size_notes` keeps both for POLARIS² (b.10); the paged path never calls them.
- Lane NAMES keep their own ladder (`NAME_FLOOR, NAME_MIN = 6.0, 4.5`, READ) and the legend its own (`LEGEND_SIZES = (6.5, 5.75,
  5.0)` then `legend_zone`'s emergency): ruling 28 names "a label"; LEAD Q2.

### b.2 Where the finished part ends — ONE function, ONE switch — NUMBERS — the lead's model checks this
`reports/schedule_slack.py`:
- `PROGRESS_END = "stop"` — the switch; its other value `"walk"`.
- `walk_through(calendar, project_start, start, minutes) -> dt.datetime`: the earliest instant at which `_Ruler.offset` has advanced
  `minutes` working minutes from `start` (LODESTAR carries `_Ruler`; it has `offset` and NO forward walk — READ). EXECUTED as a probe
  (`p_walk.py`, bisection on `_Ruler.offset`) against the product engine's `engine.cpm._advance_wall` (code LODESTAR does NOT carry:
  an independent oracle): ltf1 `mine==engine 108`, ltf2 `mine==engine 92`; against `Stop`: `mine==Stop 86` / `70`; UID 6997
  `mine 2024-12-09 17:00:00 engine 2024-12-09 17:00:00 Stop 2025-02-07T17:00:00`.
- `done_through(task, schedule, rule=PROGRESS_END) -> dt.datetime | None` — an INSTANT (REVISED [P10T-01]):
  `task.summary` or `task.milestone` → None (MS Project draws no progress on a summary: all 30 saved views, map msp §1, carried);
  `percent <= 0` → None (even with a Stop: 3 such tasks per file, `p_stop.py` → `'zero% with Stop': 3`); `percent >= 100` → the
  task's FINISH (the whole bar); else `rule == "stop"` → `value(task, "std:Stop")`, `rule == "walk"` → `walk_through(cal, project_start,
  Actual Start, Actual Duration minutes)` in the task's own calendar (`calendars[calendar_uid]`, else the project's); a missing or
  unreadable field → None (NEVER a percent guess, Law 2). The key names are MS Project's: `std:Stop`, `std:Actual Start`, `std:Actual
  Duration` (map msp §4; `p_walk.py` read all three).
- `done_part(task, schedule, rule=PROGRESS_END) -> float | None` (REVISED [P10T-01]) — THE NUMBER THE SLIDE DRAWS: the share of the
  task's own wall-clock span the file says is done, `round((done_through − Start) / (Finish − Start), 6)`, ≤ 0 → None, ≥ 1 → 1.0, 100 %
  → 1.0. WHY: the slide draws a bar from its start DATE to its finish DATE (`x_of(d)` takes a `dt.date`; `b = max(x_of(f), a + 3)`, READ),
  so the plan's first text — `x_of(done_through)` at day granularity, `b` when `done_through >= finish` — drew a 90 % task whose Stop is
  13:00 on its last day WHOLE and a 20 % task whose Stop is 17:00 on its first day NOT STARTED (`r24_false.py`, re-run by P10-revise:
  `shaded fraction of bar 1.0` / `None`). MS Project's progress bar ends at the Stop INSTANT on a time-linear bar that runs from Start
  to Finish, so the same FRACTION of LODESTAR's bar is MS Project's look, whatever the day granularity of LODESTAR's own bar ends.
  EXECUTED (`$B/scratch/P10-revise/probes/p_frac.py`): hand-built `UID 2 pct 90.0 frac 0.9853`, `UID 3 pct 20.0 frac 0.0857`, `UID 4 pct
  60.0 frac 0.5429`; real files: `in-progress task` 108 / 92, `Stop <= Start` 0, `Stop >= Finish` 0 (so the whole bar is never drawn
  under 100 % on the real files), `frac min 0.0026 max 0.9963` / `0.0023 … 0.956`; UID 6997 (`Large Test File.mpp`) `frac 0.7376`; UID
  4593 (1 %, Stop 9 hours after its Start, on its start day) `frac 0.0026` — a sliver, no longer "nothing".
- THE STATUS DATE (REVISED [P10T-02], a note): 3 in-progress tasks of `Large Test File` have their Stop AFTER the file's status date
  (UIDs 5505, 4616, 1489; status 2025-02-07; `r24_census.py` → `'task: Stop AFTER the status date': 3`; the second file 0). With the
  slide's data date set to the status date their shading runs past the today line — as MS Project's own bar runs to Stop (UNVERIFIED by
  eye). The oracle must not call it a fault (D2b'); the slide says nothing of it.
- The LAYOUT: `progress_x(a, b, drawn, done_part)` = `None` when `done_part is None`; else `a + done_part × (b − a)` on the UNCUT bar
  (`a`, `b` as `draw()` places the bar, the 3-pt floor included); `None` when it is `<= drawn[0]` (the done part wholly before a window's
  left edge); clamped to `drawn[1]`. `Placed.progress` = the clamped percent exactly when `progress_x` is set (plan9 L4 kept). The legend
  entry and the DONE MARK follow plan9 b.5 / b.3 unchanged (one computation).
- The number reaches the layout: `OnePagerItem.done_part: float | None = None` (LAST field, added by P1a; an Excel list never sets it —
  its record and exports do not move), set in `web/lodestar_schedule.document` (S); Compare takes CURRENT's:
  `CompareRow.current_done_part` (beside plan9's `current_percent`, D2a2).
- THE RECORD — a restore holds no schedule (G10), so a number not carried is LOST: the format-4 values row gains a 12th cell, "Done
  part" (`repr` of the float, `""` when none) — `VALUES_WIDTH` 11 → 12; a restored slide is drawn EXACTLY as the live one (the 6-place
  rounding happens before the live layout, so the two are equal). EXECUTED by the planner: the released 2.2.2 and 2.4.0 readers refuse
  ANY format-4 record before its width is read (`p_fmt4_read.py`, Python 3.10 `-I`, on an 11- and a hand-made 12-cell record →
  `PayloadError the record is format 4; this program reads formats 1 and 2`, both archives, both records); this tree's reader refuses 12
  today (`schedule_from_record` → `PayloadError a values row of the record's list schedule is wider than eleven cells`; 11 → `restored
  items 2`). So the width moves only 2.5.0's own (unreleased) pins; an 11-cell record from the operator's TEST BUILD pads to 12 (G44's
  padding) and restores with no finished part. An Excel list's record has no values row: `test_record_2_2.py` does not move.
- LAW 1 — the lead's model checks this. CORRECTED (REVISED [P10T-05]): the first text said the shading "shows it on the slide's face
  anyway" — FALSE in three cases: `build_payload` writes `_list_record` for BOTH "prior" and "current" and `_list_record` writes a values
  row for EVERY item (READ, `session_payload.py`), so the cell travels for PRIOR items that Compare never shades, for items outside the
  window, and for any item whose shading is a sliver. It is a field the analyst did not SELECT (ruling 3, G7). Precedent: `Percent
  complete` already leaves in every values row of both documents, unselected (READ `_values_row`). As a FRACTION it carries less than
  the date did (no calendar date leaves). LEAD Q6 decides: keep (default) or write it for the "current" slot only (one line in S).
- Moving the switch to `"walk"` COSTS: one constant; the two branches are BOTH built and BOTH tested from the start (sub-stage W);
  the default-naming test renames; on the real files the finished part moves on exactly 22 of 108 and 22 of 92 in-progress tasks
  (`r24_census.py`, re-run: `stop==walk (instant)` 86 / 70, `(date)` 86 / 70); the page's "no Stop" sentence becomes "no Actual Start /
  Actual Duration". No new code, no new archive member (`schedule_slack.py` is carried). An hour of one builder and the lead's re-check.

### b.3 What is split, and in what order
- The PAGED path (LODESTAR: every document, Timeline and Compare, schedules and Excel lists): the rows in the sheet's / schedule's own
  lane order (first seen, as today), each lane's rows in their own order — never re-sorted — and each lane's RISKS right after its
  rows (REVISED [P10T-03]: a risk is drawn IN its lane's band — `p_risk.py` → `risk placed key R1 lane index 0`, re-run by P10-revise —
  so "risks last" across the whole list would either break a lane across slides or leave the risk off: `risk in left_off: ['risk: Lane
  A · Risk one …']`; a risk now rides on the slide that holds its lane's LAST row).
- THE SPLIT (REVISED [P10T-04]; the planner's "whole swimlanes" REFUTED its own row 16: `p_greedy.py` on the r28 prototype, re-run by
  P10-revise → `[30,30,30,30]` whole-lane 4 slides vs filled 3; `[20,45,20,45]` 4 vs 3; `[58,2,58,2]` 4 vs 3; `[40,40,40]` 3 vs 3;
  `[10]*12` 3 vs 3): FEWEST SLIDES FIRST — the operator's "only if you have to" (ruling 23) — by filling each slide to the bottom in
  that order; and when cutting ONLY between whole swimlanes gives the SAME number of slides, cut only there. One named constant
  `SPLIT_KEEPS_LANES_WHOLE = "free"` (other value `"always"`: whole swimlanes whatever the count — OPERATOR O2's B); both built and tested.
  A lane cut by a slide's bottom continues on the next slide; there its drawn name reads `<name> (continued)` — in `Lane.lines` ONLY,
  measured by the trial; `Lane.name` stays the plain name (REVISED [P10T-06]: an item's alt text carries `lay.lanes[p.lane].name`,
  READ in `pptx.py`, so a name carrying the suffix would come back from a deck without its record as a SECOND swimlane; every painter
  draws `lines` — `pptx._lane_name`, `pdf` `lane.lines`, `lodestar_slide.js` `ln.lines.forEach`, READ). P1b delivers the splitter as ONE
  GENERIC function `split_slides(units, fits)` that P2 calls with Compare's own trial (REVISED [P10B-08]: today's `scene(k)` takes a
  GLOBAL PREFIX of the items, READ — there was nothing for P2 to call). Compare: a matched pair is ONE row (prior ghost and current
  shape on the same row), so it can never be split.
- "Fits" is the ONE trial today's capacity step already uses (`emergency_gutter` at `READABLE`, the legend of THAT slide included).
  The legend's swimlane chips still give way before a new slide is added (`LEGEND_CHIPS_YIELD`, "only if you have to"), per slide.
- A slide always draws at least one row. The only case found where one row does not fit is a degenerate swimlane name: `p_one.py`
  → `lane 8000 name 10: items 1 left_off 1` (tree AND r28; 3000 characters fit; MS Project's Text fields hold 255 — UNVERIFIED by
  me). Then that slide is drawn FORCED (`frame_lanes(force=True)`, as today) and the page says so; never a loop, never an empty slide.
- POPULATION under ruling 28 (`pop28.py` on r28): timeline `left_off>0` 47 of 324 (1,323 rows), compare 67 of 324 (2,175 rows) —
  each needs ≥ 2 slides; `off>drawn` 4 and 8 — each needs ≥ 3; worst `timeline-107-capacity+long-tasks` 103 off / 77 drawn. (Today,
  at the smallest size: 18 and 19.)

### b.4 What EVERY slide carries
Title (the same); subtitle + ` · Slide k of n` (only when n > 1; a one-slide list's subtitle is today's bytes; NO new layout field — a slide's place is its index in the tuple, so no `ADDED_2_4`-stripped digest moves for pages); the SAME timescale
and window (`t0`, `t1`, `x0`, `x1` of the WHOLE list — today's scene already takes `lo/hi` from `all_items`, map pages §1, READ),
so a date sits at the same x on every slide; the SAME colour per swimlane on every slide — `Lane.index`, `Lane.color` and the legend
chips' colours are the swimlane's first-seen index in the WHOLE list (REVISED [P10B-05]: today they are per scene —
`lane_colour.py`, re-run by P10-revise → whole list `('C', 2, 2)`, C laid out alone `('C', 0, 0)`); the subtitle's COUNTS are the WHOLE
list's (items, milestones, activities, swimlanes, risks — LEAD Q9; `subtitle_for` takes `layout_lanes` from the layout today, READ); the today line and its caption; the legend built by today's rules FROM WHAT THAT SLIDE
DRAWS (a legend never names a kind or a swimlane the slide does not show — LEAD Q4); the CUI marking strips and the source footer
(the exporters draw them per slide). The record is ONE per deck/PDF (custom XML part of the presentation; the PDF's attachment — map
pages §2, READ), never per slide.

### b.5 Links whose ends land on different slides — never silently dropped
No arrow on either slide (an arrow cannot leave a slide). Each slide's `link_notes` names it with the slide of the other end:
`<pred> → <succ> (FS): <succ> is on slide 3` (a new reason beside `LEFT_OFF_REASON`, which the paged path no longer reaches). LAW 1:
both ends are DRAWN rows — their names are on a slide already; nothing new leaves.

### b.6 The words
- GONE from every LODESTAR document: "left off the slide (… fit one page …)", "does not fit one slide even at the smallest size: …
  left off …", the subtitle's "· N rows left off (does not fit one slide)", the PDF's "Rows left off the slide (k of n)" annex, the
  deck's left-off speaker notes, the Excel Notes' left-off names, "Flag fewer tasks, or split them between two one-pagers", "Split the
  list(s) into two one-pagers", "Dense …", "Extremely dense …" (each READ in `size_notes`, `left_off_note`, `left_off_subtitle`).
- NEW: subtitle `· Slide 2 of 3`; the layout's note and the page's notice when n > 1 — schedule: "This schedule needs 3 slides at a
  readable size (labels 5.0 pt): every flagged task is drawn once." Excel list: "This list needs 3 slides …: every row is drawn
  once." Compare: "This comparison needs 3 slides …". The legend-chips sentence: "… with them N more rows would go to the next
  slide." A lane's continuation: `(continued)`. A cross-slide link: b.5. A schedule with a selected in-progress task that has no
  `Stop` (b.2): "N in-progress tasks carry no Stop date in the file: their finished part is not shaded." (once per page).
- ALSO GONE (REVISED [P10B-10]): the DEMOS "window" line "Two dates scope the slide; items left off are named." (it is in `DEMOS`, not
  in `TOUR` — READ); `_from_shapes`' "… or past what one slide holds" on a paged deck (pinned in `tests/reports/test_deck_fallback_schedule.py`
  `_TASKS_OFF` / `_ROWS_OFF` — P5 owns it now).
- The Excel export: the same tables (every row is in them today); the Notes table carries the n-slides sentence instead of the
  left-off one. A list that fits says nothing new: its xlsx is today's bytes.

### b.7 The five painters and the three exporters
- PowerPoint: n slides (`ppt/slides/slideK.xml`, `<p:sldId id="256+k-1">`, their rels appended AFTER today's pairs so that n == 1
  writes today's sixteen parts byte for byte — the module already adds parts "only when asked", READ `_package`'s docstring); `docProps/app.xml`
  says `<Slides>n</Slides>` (today a constant 1 — REVISED [P10B-10]; the attack's recipe deck kept `1` and still opened: `nslide_write.py` →
  LibreOffice `Pages: 3`; n == 1 keeps today's bytes); the alt
  text `LODESTAR item:` on each item shape of its slide; `LODESTAR slide:` on each slide's title. EXECUTED: the released readers
  read a TWO-slide deck (hand-made: slide 2 = a copy of slide 1) — `two_slide_read.py` on 2.2.2 and 2.4.0 (Python 3.10 `-I`) →
  `two payload b'{"probe": 1}' settings {'probe': 'slide'} items 4 error None notes ()` (one slide: `items 2`).
- PDF: n slide pages (`_document` is already multi-page for its annex, READ `/Count %d`), n == 1 → today's bytes; NO annex in the
  paged path.
- Browser: `lodestar_slide.js::paint(host, L)` is unchanged — the STUDIO loops (one host per slide). POLARIS²'s `onepager.js` /
  `onepager_compare.js` are untouched by paging (b.10).

### b.8 The page, the state, the restore
- The page (`web/lodestar_studio.py` + `lodestar_studio.js` + `.css`): the n slides STACKED one under the other, each with a
  caption "Slide k of n" (no new control: scrolling is the control; LEAD Q5 / OPERATOR O3); EVERY slide host takes pick, drag, hover,
  rings and the scrub (REVISED [P10B-04]: today every handler finds `#lsSlide svg` and `view.slide` is one handle — READ); a link counts
  as "drawn" when it is drawn on ANY slide (today `drawn` reads `model.layout.links`, slide 1); full screen shows the slides stacked in
  the full-screen box (no new control); the tour stays 7 steps; DEMOS' "window" line loses "items left off are named".
- PRINT (REVISED [P10B-03]): one sheet per slide is a REDESIGN of the print CSS, not a line: today the root and the print zone are
  `position:fixed` (READ), and the attack's render (`print_stack.py`) printed 3 stacked blocks as `Pages: 1` (overlaid) and, with the
  root forced static, `Pages: 4` with items 0/1/14/0; the pins `test_print_is_the_slide_alone_marked_on_white_on_one_sheet` and
  `test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets` (which treats `.ls-root{position:static}` as a DEFECT) are pins of the
  one-sheet design and move BY NAME in P6c.
- `/api/state` and the POST preview (`out = {"page", "layout", "dataDate"}`, map pages §2): `"layout"` stays slide 1 (a one-slide
  state is today's bytes); ONE new key `"slides"`, present only when n > 1, the list of every slide's layout — the script painter
  cannot draw slide 2 without it. R-L1 allows it: every row in it is a DRAWN (selected) row, and today's `layout.left_off` already
  serves the same rows' names (READ `Layout.left_off`). LEAD Q5.
- A restore rebuilds the document from the record and lays it out again: the same slides (the split is a function of the rows,
  the sizes and the legend). A deck whose record is gone: the alt-text items of ALL its slides (as the released readers already do).

### b.9 What the record, Excel and G49 / G50 do with pages
The record does not change for pages (it carries every row today; it never carried `left_off` — map pages §1: `grep -n left
reports/session_payload.py` → only `left_out`). G50 (a flagged task left off leaves by name in notes/annex/Excel Notes) ENDS for
LODESTAR: nothing is left off; the same names now stand on slide 2 — nothing leaves that did not leave before. G49's "drawn" stays
plan9's Q8 reading (a SELECTED row), which pages do not change; the driving-slack legend entry appears on each slide that draws a
slack run.

### b.10 POLARIS² (FROZEN for merges; the layout, the exporters and `web/onepager*.py` are SHARED code)
If it followed the shared code, POLARIS²'s One-Pager would draw a too-full list on several slides at 5.0 pt — through painters
(`onepager.js`, `onepager_compare.js`) and a page that do not loop, so it would show slide 1 alone and silently drop the rest: a
regression in a frozen product. PROPOSED (LEAD Q1): ONE switch on the two shared entry points, `paged`, default `False` = today's
bytes (the floors, `EMERGENCY`, "left off the slide, named below" — ADR-0545 stands for POLARIS² only); LODESTAR's state carries
`onepager_paged = True` (`lodestar/server.py::LodestarState`), read through `getattr(st, "onepager_paged", False)` — POLARIS²'s
`SessionState` gains nothing. EVIDENCE of what the switch protects: ruling 28 applied to the SHARED code (r28) moves 41 tests in the 23
files run (c-list below) — under the switch they hold; only LODESTAR-path tests move. THE TRIPWIRE IS THOSE 41 (REVISED [P10-truth #7]):
the eleven POLARIS² non-browser `tests/web/test_onepager_*.py` files do NOT see ruling 28 on the shared default — r28 passes them with
`test_record_2_2.py` (`240 passed in 43.08s`, re-run by P10-revise). What POLARIS² would show WITHOUT the switch (`p_polaris.py`, the
attack's, POLARIS²'s own `SessionState`, 130 rows): `drawn 57 left_off 73 … label_pt 5.00` and still the sentence "does not fit one
slide even at the smallest size" — false at 5.0 pt; with the switch (today) `drawn 111 left_off 19 … label_pt 3.40`.

## (c) THE SUB-STAGES — 19, in 9 GROUPS (REVISED [P10B-09, P10B-01, P10B-02, P10B-03]; one owner per file per group; briefs in `$B/plan10/briefs/`)

THE ORDER (the planner's argument stands): D2's per-item code lives INSIDE one slide's paint and is not written twice in either order;
D2's capacity and population TESTS would be — so each file's PAGING comes before its D2 work. REVISED: three sub-stages were too big for
one builder (P1, D2a', P6 → three, two and three); the switch is turned on by ONE sub-stage (P5), which therefore owns every LODESTAR
left-off test (the attack's mutants: `m5` → `2 failed, 2 passed` in `test_lodestar_schedule_words.py`; `m6` → `2 failed, 1 passed` in
`test_lodestar_surface_uid.py` — both re-run by P10-revise — showed that the planner's G4/G5 split put those pins in the wrong hands);
print of n slides is its own sub-stage (P6c) that owns the print pins.

| id | one line | OWNS (src; tests) | after | group |
|---|---|---|---|---|
| P1a | `READABLE`, the `paged` switch on `build_layout`, the slides' words, `OnePagerItem.done_part` | `reports/onepager.py`; NEW `tests/reports/test_onepager_paged.py` | — | G1 |
| W | `PROGRESS_END`, `walk_through`, `done_through` (instant), `done_part` | `reports/schedule_slack.py`; NEW `tests/reports/test_schedule_progress_end.py` | — | G1 |
| D2t | the tones (plan9, KEPT) | `web/static/lodestar_tokens.css`, `web/static/sf-themes.css`; `tests/web/test_onepager_bar_ink.py` | — | G1 |
| P1b | `split_slides` (generic, fewest slides), `build_slides`, risks with their lane, continued lanes in `lines`, whole-list colours, cross-slide link notes | `reports/onepager.py`; NEW `tests/reports/test_onepager_slides.py` | P1a | G2 |
| S | `done_part` on a schedule's items, the no-Stop sentence, the record's 12th cell | `web/lodestar_schedule.py`, `reports/session_payload.py`; `tests/reports/test_session_payload_schedule.py`; NEW `tests/reports/test_onepager_done_part.py` | P1a, W | G2 |
| P1c | the Timeline web seam `onepager_slides`; the paged census | `web/onepager.py`; NEW `tests/reports/test_onepager_slides_census.py` | P1b | G3 |
| P2 | Compare paging through `split_slides`; `onepager_compare_slides` | `reports/onepager_compare.py`, `web/onepager_compare.py`; NEW `tests/reports/test_onepager_compare_slides.py` | P1b | G3 |
| P3 | PowerPoint (`<Slides>n</Slides>`) and PDF of n slides | `reports/pptx.py`, `reports/pdf.py`; NEW `tests/reports/test_onepager_slides_exports.py` | P1c, P2 | G4 |
| P4o | the oracle for slides, through the web seams | `tests/reports/page_space_oracle.py`, `page_space_population.py`, `test_onepager_page_space.py`; NEW `tests/reports/test_onepager_slides_oracle.py` | P1c, P2 | G4 |
| D2a1 | plan9's layout, Timeline half + the shared names; `progress_x` from `done_part` | `reports/onepager.py`, `web/onepager.py`; `tests/reports/test_onepager_date_runs.py`, `test_onepager_window.py`; NEW `tests/reports/test_onepager_progress_layout.py` | P1c, S | G4 |
| P5 | actions + server; LODESTAR turns `paged` on; EVERY LODESTAR left-off pin; `_from_shapes` | `web/onepager_actions.py`, `lodestar/server.py`; `tests/lodestar/test_lodestar_{change_log_complete,page_space_browser,schedule_actions,schedule_card,schedule_page,schedule_words,studio_api,surface_uid}.py`, `tests/reports/test_deck_fallback_schedule.py`; NEW `tests/lodestar/test_lodestar_slides_api.py` | P3 | G5 |
| D2a2 | plan9's layout, Compare half: `current_done_part`, extras, the slack run and legend, the day sentence | `reports/onepager_compare.py`, `web/onepager_compare.py`, `reports/schedule_slack.py` (`format_value_days` only); NEW `tests/reports/test_onepager_progress_compare.py` | D2a1, P2 | G5 |
| D2b' | plan9's oracle rules, `progress_x` judged from `done_part` | `tests/reports/page_space_oracle.py`, `page_space_painters.py`, `page_space_population.py`, `test_onepager_page_space.py`; NEW `tests/reports/test_onepager_progress_oracle.py` | P4o, D2a2 | G6 |
| D2c | plan9's exporters (KEPT) | `reports/pptx.py`, `reports/pdf.py`; `tests/reports/test_onepager_painters.py`; NEW `tests/reports/test_onepager_progress_exports.py` | P3, D2a2 | G6 |
| P6a | the page MODEL: `PageModel` slides, `/api/state` `slides`, notices, links "drawn" on any slide, DEMOS' words | `web/lodestar_studio.py`; `tests/lodestar/test_lodestar_{surface_uid,schedule_words,schedule_card,schedule_page}.py`; NEW `tests/lodestar/test_lodestar_slides_page.py` | P5 | G6 |
| P6b | the SCRIPT: n hosts; pick, drag, hover, rings, scrub, preview, full screen on every host | `web/static/lodestar_studio.js`; NEW `tests/lodestar/test_lodestar_slides_browser.py` | P6a | G7 |
| D2p | plan9's browser painters (KEPT) | `web/static/lodestar_slide.js`, `onepager.js`, `onepager_compare.js`, `lodestar_studio.css`, `app.css`; `tests/lodestar/test_lodestar_page_space_browser.py`, `tests/web/test_onepager_page_space_browser.py`, `tests/lodestar/test_lodestar_studio_browser.py`; NEW `tests/lodestar/test_lodestar_progress_browser.py` | D2b', D2c | G7 |
| P6c | PRINT of n slides (a redesign) and the stacked page's CSS; the print / full-screen pins | `web/static/lodestar_studio.css`; `tests/lodestar/test_lodestar_studio_browser.py`; NEW `tests/lodestar/test_lodestar_slides_print.py` | P6b, D2p | G8 |
| D2e' | plan9's page line + the five-painter judge PER SLIDE (+ the 2-host done-span test moved from D2p) + the archive | `web/lodestar_studio.py`, `tests/reports/test_onepager_painters_render.py`; NEW `tests/lodestar/test_lodestar_progress_page.py`; `lodestar/LODESTAR.pyz` | P6c | G9 |

SHARED-FILE CHECK, RE-RUN AFTER THE REWRITE (P10-revise, a script over each brief's `## You OWN` block, full paths and basenames): G1-G9
`SHARED(basename): none`. A file owned in two groups is owned in sequence (each later owner starts from the carried-in head).
PLAN9's BRIEFS: D2a CHANGED and SPLIT (D2a1 / D2a2: `done_part`; b.8 falls; on the paged layout; legend entries per slide); D2b CHANGED
(`progress_x` from `done_part`; population through P4o's seams; shading past the today line is no fault); D2t KEPT; D2c KEPT (after P3
and both D2a halves); D2p KEPT (beside P6b; its 2-host test moves to D2e'); D2e CHANGED (the judge per slide; the 2-host test).

## (d) THE ORACLE (P4o; tests only; typed from this plan, never imported from the layout)
`slides_faults(slides, expect) -> list[Fault]`, each rule a FAULT kind in `FAULT_KINDS` with a `test_mutation_*` twin red BY NAME:
- `slide_fault` — every slide passes `faults(slide, expect=<its own rows>)` on its own (today's whole page-space oracle, per slide).
- `slide_missing` / `slide_twice` — NO TASK MISSING AND NONE TWICE: the multiset of every slide's item keys (Timeline `Placed.key`;
  Compare the row key) AND RISK keys equals the expected selected set and register exactly (REVISED [P10T-03]: the first text judged
  "the selected set" only, so a paginator that dropped risks passed). MUTANT: risks dropped → `slide_missing` names the risk key. MUTANT (the brief's): the paginator drops the LAST row of slide 1
  (`slides[0]` built from `rows[:-1]`, the rest unchanged) → `slide_missing` names that row's key.
- `slide_left_off` — every slide's `left_off == ()` in the paged path.
- `slide_small` — every slide's `label_pt >= 5.0 − 1e-9` and `row_h >= 7.0 − 1e-9`. MUTANT: `READABLE = FLOORS[-1]` → red.
- `slide_order` — the slides' rows, concatenated, are the sheet's rows grouped by lane in first-seen order, each lane in sheet
  order, each lane's risks after its rows and on the slide of its LAST row (REVISED [P10T-03]); a lane spans CONSECUTIVE slides; a
  continuation's `lines` end ` (continued)` and its `name` is the plain name (REVISED [P10T-06]). MUTANT: lanes sorted by name → red.
- `slide_colour` (REVISED [P10B-05]) — a swimlane's `color` and `index` are the same on every slide and equal its first-seen index in
  the whole list. MUTANT: slide 2 laid out with its own lane order → red.
- `slide_scale` — every slide's `t0, t1, x0, x1, today_x` equal slide 1's. MUTANT: per-slide `lo/hi` → red.
- `slide_words` — n > 1 ⇔ every subtitle ends ` · Slide k of n` with k = its position; n == 1 ⇒ the subtitle is the one-slide
  layout's exactly.
- `slide_link` — a doc link whose two ends are drawn on different slides: no `PlacedLink` for it on either, and each slide's
  `link_notes` names it with the OTHER end's slide. MUTANT: the note dropped → red.
- `slide_pair` (Compare) — every matched row appears on exactly one slide WITH both its ghost and its current shape when the
  document holds both.
- `slide_minimal` — "only if you have to": the count is the FEWEST the layout's own trial allows (the fill count), and the cuts fall
  between whole swimlanes when that gives the same count (judged with the layout's `fits` — NOT independent, said so); an INDEPENDENT
  bound beside it, ONLY for the shape measured (REVISED [P10B-06]): lane names `Swimlane k`, task names `Task nnn`, ≤ 54 rows all
  overlapping in ≤ 6 lanes → ONE slide (`p_cap.py` → 54 at 6 lanes) — with long lane names it is false (`bound54.py`, re-run by
  P10-revise → `long lane names: n=54 lanes=6 row_h 6.93 label 4.60 … fits at READABLE: False`). MUTANT: split at half the capacity → red.
- THE POPULATION is laid out through the WEB seams `onepager_slides` / `onepager_compare_slides` on its own `SessionState` with
  `onepager_paged = True` set on the instance (REVISED [P10B-07]: through the reports-level functions the seam LODESTAR uses was never
  judged); P5 asserts on LODESTAR's own exports that the slides together hold every key.
THE FIVE PAINTERS AGREE PER SLIDE (P3, P5, P6b, D2e'): the deck has n `ppt/slides/slideK.xml`; the PDF `/Count n`; the page n slide
hosts; slide k's texts in each = layout k's texts (`dom_scene` per host, `pdf_scene` per page). Contrast and the done mark: plan9 (d)
as written (D2t, D2c, D2p).

## (e) QC-3 — every load-bearing assumption, attacked (EXECUTED unless said)

| # | assumption | check | result |
|---|---|---|---|
| 1 | the readable step holds 59 / 54 rows | `p_cap.py` on `$S/tree` | SURVIVED: `largest n with row_h>=7.0: 59 (label 5.00)` / `54` |
| 2 | "readable" = `row_h >= 7.0` | `odd28.py` on tree | REFUTED: 8 slides at pitch ≥ 7.0 carry a 4.6-pt label → b.1 defines it by the pack at (7.0, 5.0) |
| 3 | ruling 28 leaves a list that FITS byte-equal | r28: `pytest tests/reports/test_record_2_2.py` | SURVIVED: `22 passed in 3.38s`; red twin r28m (`LABEL_MAX` 13): `5 failed, 17 passed` incl. `…[compare-pdf]`, `test_mutation_a_changed_attachment_description_or_part_constant_moves_an_export_pin` |
| 4 | no density sentence remains | `dense28.py` tree vs r28 | SURVIVED: r28 shows neither "Dense" nor "Extremely dense" |
| 5 | the population needs pages, rarely ≥ 3 | `pop28.py` on r28 (88 s) | timeline 47 / 324 (≥ 3: ≥ 4), compare 67 / 324 (≥ 3: ≥ 8) |
| 6 | the released readers open a deck of several slides | `two_slide_read.py` (2.2.2, 2.4.0 under 3.10 `-I`; archives `git show 92d64277:`/`bb33bd23:lodestar/LODESTAR.pyz`, VERSION read `2.2.2`/`2.4.0`) | SURVIVED for a HAND-MADE deck: `items 4 error None`; their restore of it UNVERIFIED |
| 7 | a 12th values cell breaks no released reader | `p_fmt4_read.py` | SURVIVED: both refuse ANY format 4 first (`… reads formats 1 and 2`) |
| 8 | this tree's reader takes a 12th cell | `schedule_from_record` | REFUTED: `wider than eleven cells` → S widens it (b.2) |
| 9 | every in-progress task carries Stop | `p_stop.py` on both real files | SURVIVED: `108/108`, `92/92`; `start<=Stop<=finish` 108 / 92 |
| 10 | percent × calendar length is near Stop | `p_stop.py` | REFUTED: `>1d from Stop` 74 / 108 (my datetime form; the map's date form says 93 — UNVERIFIED by me) and 92 / 92 |
| 11 | LODESTAR's carried code can do the walk | `p_walk.py` (`_Ruler.offset` bisection) vs `engine.cpm._advance_wall` | SURVIVED: `mine==engine 108` / `92` |
| 12 | Stop is what MS Project's bar draws to | Microsoft: "Complete Through … calculated as the sum of TASK_ACT_START and TASK_ACT_DUR" (map msp §1, carried) | NOT SETTLED and LEANS AGAINST the default: that sentence describes the WALK; Stop and the walk differ on 22 / 108 and 22 / 92. The operator's eye on UID 6997 settles it (Stop 7 Feb 2025 vs walk 9 Dec 2024) — hence BOTH branches are built and tested |
| 13 | one row always fits a slide | `p_one.py` tree and r28 | SURVIVED but for an 8,000-character swimlane name (`items 1 left_off 1`) → b.3's forced slide |
| 14 | the switch keeps POLARIS²'s bytes | r28 = ruling 28 WITHOUT a switch, 23 files | 41 tests move (A 23, B 11, C 4, D 2, E 1: `$S/r28_batch{A..E}.txt`); with the switch they cannot (default path unchanged) — UNVERIFIED on a paged prototype |
| 15 | n == 1 through an n-slide packager is today's bytes | not prototyped | UNVERIFIED: P3 proves it with `test_record_2_2.py` as the tripwire and a red twin |
| 16 | a lane-greedy split needs no more slides than a row prefix | `p_greedy.py` (the attack's stand-in; re-run by P10-revise on r28) | REFUTED [P10T-04]: `[30,30,30,30]` 4 vs 3, `[20,45,20,45]` 4 vs 3, `[58,2,58,2]` 4 vs 3 → b.3's rule is now FEWEST slides, whole lanes only when free |
| 17 | the finished part can be placed by a DATE | `r24_false.py` (attack) + `p_frac.py` (P10-revise) | REFUTED [P10T-01]: a 90 % task with Stop on its last day drew WHOLE, a 20 % task with Stop on its first day drew NOTHING → the instant FRACTION `done_part`; on the real files Stop ≤ Start 0 and Stop ≥ Finish 0 |
| 18 | "risks last" fits a split by swimlane | `p_risk.py` on r28 | REFUTED [P10T-03]: a risk sits in its lane's band (`lane index 0`) → a risk rides with its lane's last row |
| 19 | the record's new cell is on the slide's face anyway (LAW 1) | READ `build_payload`, `_list_record` | REFUTED [P10T-05]: prior items and undrawn shading leave too → LEAD Q6 reworded |
| 20 | the eleven POLARIS² files are the switch's tripwire | r28 + those files | REFUTED [P10-truth #7]: `240 passed in 43.08s` with ruling 28 and no switch → the tripwire is the 41 `tests/reports` tests |
| 21 | a lane's colour is the same on every slide | `lane_colour.py` | REFUTED [P10B-05]: `('C',2,2)` whole vs `('C',0,0)` alone → whole-list index |
| 22 | the alt text survives a continued lane | READ `pptx._item_descr(… lane=lay.lanes[p.lane].name …)`; every painter draws `Lane.lines` (READ) | REFUTED as first designed [P10T-06] → the suffix lives in `lines` only; P5 tests a record-less restore (UNVERIFIED until then) |

## (f) THE BYTE PINS — and what ruling 28 ALONE moves (the lead sees this before anything is built)
- MUST HOLD: `tests/reports/test_record_2_2.py` (an Excel list that fits: its record = 2.2's, its six exports = 2.4.0's) — on r28
  `22 passed`, red twin `5 failed` (e, row 3). Every sub-stage that touches an export or the record runs it. THE SWITCH's tripwire is the
  41 tests below, all in `tests/reports` (in the regression set every group) — NOT the eleven POLARIS² web files (REVISED [P10-truth #7]).
- RULING 28 ALONE, applied to the shared code (r28), in the 23 files run (named in `$S/r28_batchA.txt` … `E.txt`): **41 tests**.
  RELEASED-BEHAVIOUR PINS among them (3): `tests/reports/test_onepager_date_runs.py::test_switch_off_is_the_pinned_2_2_population`
  (`SWITCH_OFF_POPULATION_SHA256`, the 648 slides as 2.2.1 @ `78685917` drew them) and
  `tests/reports/test_onepager_painters.py::test_with_the_dates_in_the_label_both_exports_are_mains_bytes[timeline-dense]`,
  `[compare-dense]` (`_MAIN_BYTES`, 2.2.1's deck and PDF). 2.4.0's six-export pins HOLD. The other 38 pin released 2.2/2.4.0
  BEHAVIOUR without bytes (the capacity numbers 115 / 102 / 86, the floors' sentences, the chips' yielding, ADR-0545's left-off):
  `test_onepager_layout_rules.py` 10, `test_onepager_legend_caption.py` 9, `test_onepager_links.py` 2, `test_onepager_summary_fit.py`
  1, `test_onepager_label_drop.py` 1, `test_onepager_painters.py` 5 more, `test_onepager.py` 2, `test_onepager_compare.py` 1,
  `test_onepager_compare_repeats.py` 1, `test_onepager_date_runs.py` 3 more, `test_lodestar_schedule_words.py` 2,
  `test_lodestar_schedule_page.py` 1. NOT RUN on r28: every browser file and every file outside those 23 — UNVERIFIED.
- UNDER THIS PLAN (the switch, b.10): the 38 shared-default tests and the 3 released pins HOLD (they lay out through the default);
  LODESTAR's own dense outputs move: of the population's 648 slides, 122 have a label under 5.0 pt today (`pop28.py` on tree →
  `label<5.0` 50 + 72), 114 of them need more than one slide at 5.0 pt (47 + 67); the LODESTAR-path tests above (3) and every
  LODESTAR left-off test the map lists move BY NAME in P5 (REVISED [P10B-01, P10B-02]: the sub-stage that turns the switch on). NEW PINS: P1c pins the paged population's slide count per case (a
  census by name); P3 pins one n-slide deck's part list.

## (g) UNVERIFIED (carried into the briefs)
ADDED by P10-revise: that MS Project's bar is a time-linear Start→Stop span, so the same FRACTION of LODESTAR's date-granular bar is its
look (the operator's eye on UID 6997 settles the date, not the geometry); the print redesign (P6c); a record-less restore of a deck with
a continued lane (P5); whether `Lane.index` is ever used as a POSITION in `lay.lanes` (P1b's QC-3 first step); the cost of the split's
two trials per cut on 2,000 rows (P1b); the print render (P10-revise READ the CSS and the pins; it did not re-render).
A paging prototype (rows 14-16); LibreOffice / PowerPoint opening an n-slide deck of THIS writer (only hand-made decks, released readers);
the released readers' RESTORE of an n-slide deck; Stop vs the walk in MS Project's own bar (row 12 — the operator's eye); MPXJ's
`Stop` stored or computed (map); the real pair's slide count at 5.0 pt (the lead's "186 flagged … 6 swimlanes" would need ≥ 4 slides
if one task per row: not run); every render; `onepager.js` / `onepager_compare.js` (not read); ADR-0545's text (not read); the cost of
the split's trials on a 2,000-task list (P1b measures); STAGE-RULES beyond its head.

## (h) QUESTIONS (REVISED by P10-revise; the operator's four, in plain words, are in `$B/plan10/REVISION-10.md` "WHAT THE OPERATOR MUST ANSWER")
FOR THE LEAD (each with the default the briefs build):
- Q1 the `paged` switch, default off (POLARIS² keeps one slide, its floors, `EMERGENCY` and "left off, named below"); LODESTAR on — YES.
- Q2 ruling 28 binds the TASK label (and the dates at the bar, which take its size); lane names keep `NAME_MIN` 4.5 pt and the legend
  its own sizes — YES (alternative: lane-name floor 5.0, more slides).
- Q3 REVISED [P10T-04]: the split — FEWEST slides, cut only between whole swimlanes when that costs no slide (`SPLIT_KEEPS_LANES_WHOLE =
  "free"`) — YES (OPERATOR O2 may choose `"always"`).
- Q4 each slide's legend from what that slide draws — YES (alternative: the whole list's legend on every slide).
- Q5 the page stacks the slides; `/api/state` gains `slides` only when n > 1 — YES (R-L1: drawn rows only).
- Q6 REVISED [P10T-05] — LAW 1: the record's "Done part" cell travels for EVERY item of BOTH documents — prior items Compare never shades
  and items whose shading is not drawn included — exactly as `Percent complete` does today — YES (alternative: the "current" slot only,
  one line in S).
- Q7 Compare's per-lane change-summary box: the WHOLE lane's counts on every slide the lane appears on — YES.
- Q8 REVISED [P10T-01]: a Stop at or before the Start INSTANT draws no finished part (0 such tasks in either file); any later Stop draws
  its fraction, a sliver included (UID 4593: 0.26 % of its bar) — YES (alternative: a 1-pt minimum).
- Q9 NEW [P10B-10]: every slide's subtitle states the WHOLE list's counts (items, milestones, activities, swimlanes, risks) + "· Slide k
  of n" — YES (alternative: each slide's own counts).
- Q10 NEW [P10T-01]: the record carries the FRACTION ("Done part", 6 places), not the Stop date — YES (alternative: the Stop instant AND
  the Start / Finish instants: three cells, and calendar dates of unselected fields leave).
- Q11 NEW [P10T-03]: a risk rides on the slide of its lane's LAST row — YES.
- Q12 NEW [P10T-06]: "(continued)" in the drawn lines only, the name plain (no new Layout field) — YES.
- plan9's L2-L5, Q1-Q8 stand as plan9's REVISION ruled them, except Q7 (FALLEN: pages) and b.2 (FALLEN: `done_part`).
FOR THE OPERATOR (at most four; wording in REVISION-10.md): O1 the one-bar check by eye (UID 6997 of `Large Test File.mpp`); O2 how a
list is split (fewest slides / swimlanes always whole); O3 slides one under another / one at a time; O4 POLARIS² stays / follows. Plus,
NOT a question (ruling 28 answered it): what ruling 28 changes for Excel lists that 2.4.0 draws on one slide today.

## HOW TO RUN IT (REVISED by P10-revise: 9 groups)
Paths: `M=/home/user/Schedule-Manipulation-Analysis-Tool-Experiment`, `B=/tmp/claude-0/s/422178489013/scratchpad/build`. The LEAD
makes each worktree at the head H it names (the previous group carried in): `git -C $M worktree add --detach $B/wt/<id> <H>` (ids with a
prime use `D2b2`, `D2e2`). A builder edits only its worktree and only its OWNED files; the lead carries in `git -C $B/wt/<id> diff <H> --
<OWNED files>`, applying the TESTS first on the unchanged source (RED, or a missing-name error), then the source (GREEN), one pytest at a
time (`python -u -m pytest <files> -q -p no:cacheprovider`), and commits (the lead alone). The archive is rebuilt by the lead at each
carry-in where an archive member moved (`python tools/lodestar/build_lodestar.py`, then `--check`); `tests/lodestar/test_lodestar_pyz.py`'s
lockstep is EXPECTED red in every builder's worktree and is said so in each return.
REGRESSION SET, once per group after its carry-in: `python -u -m pytest tests/reports tests/lodestar tests/web/test_monolith_split_contract.py
-k "not pdfdetach" -q -p no:cacheprovider` (S8-lead: group 5's ran "4227 passed, 1 skipped, 2 deselected in 1555.01s"). It CONTAINS the
switch's tripwire (the 41 `tests/reports` tests of (f)); PLUS, for a group that touches a shared entry point (G1, G2, G3, G4, G5), the
eleven POLARIS² non-browser One-Pager files (POLARIS²'s own regression — not the tripwire: REVISED [P10-truth #7]). THE LESSON (S8-lead,
thrice): a brief's must-hold list is the planner's guess; only this set finds the file nobody named.
- G1: P1a ‖ W ‖ D2t. WAITS for the lead's model: `READABLE` and the paged trial (NUMBERS); the slides' words (LAW 1); `done_through` /
  `done_part`, both branches (NUMBERS); every tone (NUMBERS).
- G2: P1b ‖ S. WAITS: the split rule and its counts (NUMBERS); cross-slide link notes (LAW 1); the 12th cell and its reader (LAW 1,
  NUMBERS); the no-Stop sentence (LAW 1: counts only).
- G3: P1c ‖ P2. WAITS: the census pin (NUMBERS); Compare's split (NUMBERS); Compare's link notes (LAW 1).
- G4: P3 ‖ P4o ‖ D2a1. WAITS: n-slide bytes with the tripwire; the oracle's union rule (risks in it) and its mutants; `progress_x` from
  `done_part` (NUMBERS); extras (LAW 1).
- G5: P5 ‖ D2a2. WAITS: the switch turned on, every moved left-off pin read by the lead; `slides` in the preview (LAW 1, R-L1); the Excel
  Notes sentence; `_from_shapes`; the slack run and legend (NUMBERS, LAW 1).
- G6: D2b' ‖ D2c ‖ P6a. WAITS: the oracle's progress rule (NUMBERS); D2c's LAW-1 sinks; `/api/state` `slides` (LAW 1, R-L1); the notices.
- G7: P6b ‖ D2p (two browser builders: each ONE browser at a time). WAITS: the lead LOOKS at one render of 3 stacked slides.
- G8: P6c alone. WAITS: the print of 3 slides — the lead LOOKS at the printed PDF.
- G9: D2e' alone; then the full gate (CLAUDE.md "Commands") and the Python 3.10 file.

## HOW LONG (an ESTIMATE, said as a range — REVISED by P10-revise)
19 sub-stages in 9 groups (3 + 2 + 2 + 3 + 2 + 3 + 2 + 1 + 1). WHAT WAS MEASURED this session (S8-lead, wave 2, each sub-stage a builder,
a verifier and a fixer): group 1 "69 minutes, nine agents"; group 2 "60 minutes, six agents"; group 3 "44 minutes, three agents"; group 5
"three agents … 66 minutes"; the regression set 1555 s (~26 min). Those sub-stages were smaller than most of these (paging is new
behaviour in seven files and a print redesign). ESTIMATE per sub-stage (builder + verifier + fixer): 1.5 to 3.5 agent-hours (P1b, P5,
P6b, P6c and D2a1 at the top); the lead per group (carry-in red-then-green, the regression set, the NUMBERS / LAW 1 re-checks on its own
model): 1 to 2 hours. TOTAL: **about 40 to 80 agent-hours, most likely about 55**; with each group's members in parallel, about **14 to 27
hours of wall time** (9 groups × 1.5 to 3 hours). The planner's 35-60 was for 14 sub-stages; the splits add overhead (three more
briefs' reading, carry-ins and verifiers), not much new work. This is an estimate, not a measurement.
