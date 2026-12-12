# map-now.md — today's capacity machinery on H = 1807d003 (P-mapnow, session 9 / A175)

PLAN ONLY. Nothing here is product code. Every line below was read on `git archive 1807d003` into
`$B/scratch/P-mapnow/t` (import proven: `IMPORT .../scratch/P-mapnow/t/src/schedule_forensics/__init__.py`
on every probe). Probes: `$B/scratch/P-mapnow/probe/p1..p7.py`, outputs `p2.out p3.out p5.out p6.out p7.out`.
Numbers the slide reports are marked **NUMBERS — the lead's model checks this**. Ruling 16 is out of scope.

## 0. The one-line answer

Today there is ONE page shape (960 x 540 pt, 16:9) and ONE slide per layout. Both layouts decide
capacity through ONE shared function, `reports/onepager.py::settle_capacity`, which steps sizes down to
`EMERGENCY` (row 3.6 pt, label **3.4 pt**) before it leaves the LAST rows off by name. Nothing is
paginated anywhere in Python, JS or the record. The shelved 2.3 unit built NO product code (see §8).

## 1. How a slide decides what fits (both layouts)

`reports/onepager.py` (constants L1514-1690):
- `W, H = 960.0, 540.0` (L1514); `X0, X1 = 112, 944`; `GUTTERS = (108,125,...,210)`; `LANES_Y0 = 75`;
  `LEGEND_Y0 = H - BOTTOM - LEGEND_H`; `CAPTION_ZONE = 7.5`; `HEAD_X1 = W - 16` (L1687).
- `FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))` (row pitch, label pt) L1551; `EMERGENCY = (3.6, 3.4)` L1554.
- `LABEL_MAX = 14.0`, `LABEL_F = 0.6` (label follows row x 0.6), `NAME_FLOOR, NAME_MIN = 6.0, 4.5`,
  `LEGEND_SIZES = (6.5, 5.75, 5.0)`, `TITLE_PT, SUB_PT = 15.0, 6.2`, `TITLE_MIN, SUB_MIN = 5.0, 4.0`.
  Compare adds `SUMMARY_FLOOR, SUMMARY_MIN = 3.6, 3.2` (onepager_compare.py L1253) and narrows the chart
  (`X1 = 944 - 118 - 5`, L1225).

The ladder, top to bottom:
1. `fit_rows(pack, avail)` (L2003) — for each FLOORS pair then EMERGENCY: skip the pair if even its own
   sizes overflow; else iterate label/row to a fixed point (label capped 14, follows row x 0.6); returns
   `(row_h, glyph_h, label_pt, fits)`; `fits` == "rows packed at EMERGENCY fit avail".
2. `frame_lanes(lane_names, avail, rows_at, force)` (L2126) — swimlane-name ladder: column as is (names
   >= 6 pt) -> wider GUTTERS -> names to 4.5 pt -> blank rows under a tall name (only while
   `emergency_gutter` says the rows still fit at EMERGENCY) -> break words. `None` = does not fit.
3. `emergency_gutter` (L2095) — THE capacity trial: any GUTTER at which every row fits at EMERGENCY.
4. `capacity_prefix(total, fits)` (L2110) — bisection for the longest sheet-order PREFIX that fits.
5. `settle_capacity(total, scene, draw)` (L2209) — (a) whole list + whole legend; (b) else drop the
   legend's swimlane colour chips if that draws more rows (`LEGEND_CHIPS_YIELD = True`, L1678;
   `legend_chips_note`); (c) else draw the prefix at the smallest sizes, the rest LEFT OFF.
- `take_row(row_end, label_rows, spot, label_pt, row_h)` (L2707) — first-fit packing inside a swimlane:
  the first row whose last extent ends 4 pt before this item's; a label that sits on rows of its own
  (`spot.below`) reserves `rows_below(lines, label_pt, row_h)` rows that no shape may take.
- Label placement: `place_runs` (bar: start date left, finish right, name apart — DATE_RUNS) else
  `place_label` (one label: milestone, risk, bar with no room) — `build_layout.scene.pack` (L3560-3640).

`build_layout` (L3367) = `scene(k, with_chips)` (the first k rows + risks, legend zone, avail, packer)
+ `draw(sc, frame, chips_saved)` + `return settle_capacity(total, scene, draw)` (L3818).
`build_compare_layout` (onepager_compare.py L1555) is the same shape: `return settle_capacity(total,
scene, draw)` (L2166). The timescale is always the WHOLE list's (onepager.py L3437 / onepager_compare.py L1606) — a left-off row moves
no other.

## 2. How a task is "left off by name" — where the names go

In `build_layout.draw` (L3649-3656): `late = all_items[len(sc.shown):]`; `gone = ["lane · name (when,
Unique ID n | row n)", ..., "risk: ..."]` (risks go first: the prefix is items then risks).
Compare: `"lane · name — status (when)"` (onepager_compare.py L1942).
They land in:
| place | anchor | words |
|---|---|---|
| `Layout.left_off` (list) | onepager.py L3120 / compare L1450 | the names |
| `Layout.notes` | `size_notes` L1901 (count sentence) + `left_off_note` L1968 (one joined sentence) | schedule: "flagged tasks", "Flag fewer tasks, or split them between two one-pagers" |
| subtitle (ON the slide) | `left_off_subtitle` L1994 | "· 17 tasks left off (does not fit one slide)" |
| link ends to a left-off row | `LEFT_OFF_TASKS_REASON` L3341 | "is left off the slide (the selected tasks do not fit one page)" |
| Polaris² page | `web/onepager.py::left_off_notice` L502 / `left_off_block` L541 | notice "Rows left off the slide — N", id opLeftOff |
| LODESTAR studio | `web/lodestar_studio.py::_left_off_notices` L359 / `_left_off_titled` L369 | "Tasks left off the slide — N" (schedule) |
| .pptx speaker notes | `reports/pptx.py::left_off_text` L1149 -> `_package` notesSlide1 | ALWAYS list words (see §9 F2) |
| .pdf annex page(s) after the slide | `reports/pdf.py` L1014-1075, `/Count 1+annex` L675 | same `left_off_text` |
| .xlsx Notes table | `web/onepager_actions.py::_left_off_notes` -> `extra_notes` (L1217-1253) | layout's own sentence + names |
The items table of the .xlsx holds EVERY task (left-off ones too). The RECORD does not store `left_off`
(it is recomputed from the rows on restore).

## 3. How many tasks the real files leave off (product's own path)

Path: `java -cp 'tools/mpxj/classes:tools/mpxj/lib/*' MpxjToMspdi` -> `reports/schedule_read.read_mspdi`
-> `web/lodestar_schedule.document(schedule, FieldMapping(lane, include))` -> `LodestarState.onepager`
-> `web/onepager.onepager_layout` / `onepager_compare.onepager_compare_layout` -> `lodestar_studio.
timeline_model` / `compare_model`. Data date 2026-12-06. Lane = "Event (Text29)" (the lead's lanes[25]),
include = "Handoff (Flag9)" (the lead's flags[8]). Both files: 27 Text fields, 16 Flag fields; L2 2125
tasks. **NUMBERS — the lead's model checks this** (p2.out, printed):

```
L1.xml lane='Event' inc='Handoff': selected=185 left_out(real reasons)=1 | lanes=6 drawn=185 left_off=0 row_h=4.15 label_pt=3.40
    NOTE: Extremely dense one-pager: 185 items in 92 rows — labels at 3.4 pt are too small to read comfortably; ...
L2.xml lane='Event' inc='Handoff': selected=186 left_out(real reasons)=0 | lanes=5 drawn=169 left_off=17 row_h=3.70 label_pt=3.40
    HEADLINE: 5 swimlanes, 22 milestones and 164 activities on one slide — 2017 to 2029.
    SUBTITLE: Prepared 2026-12-06 · 186 items · 5 swimlanes · 22 milestones · 164 activities · 17 tasks left off (does not fit one slide)
    NOTE: This schedule does not fit one slide even at the smallest size: the last 17 of its flagged tasks are left off the slide (named below) and 169 are drawn, in 105 rows across 5 swimlanes. ...
COMPARE lane='Event' inc='Handoff': prior=185 current=186 | lanes=5 items_placed=142 left_off=44 row_h=3.67 label_pt=3.40
L1/L2 Honeycutt 75/77, Critical Path Flag 71/70, Plng Pkg 46/47, 90Day 39/38: left_off=0 (label 4.6-6.1 pt; L2 CPF "Dense ... 4.6 pt")
COMPARE lane='CAM' inc='Honeycutt': prior=75 current=77 | left_off=0 row_h=5.89 label_pt=4.20
```
- ZF-09's shape is REPRODUCED on L2: the headline (`web/onepager.py::slide_sentences` L624-660, counts
  `len(view.items)` = the whole document) says "164 activities on one slide" while 17 tasks are left off.
  The "400 / 285 / 115" of NEXT-SESSION.md was NOT reproduced with these mappings (UNVERIFIED which mapping
  gave it). Same function, same words, on Polaris²'s page.
- "fits" today means labels at 3.4 pt (L1 Handoff draws all 185 at 3.4 pt).
- PROXY (p5, NOT D2's code: each name lengthened in memory by its extras' values joined with " · ";
  D2b's real label form UNVERIFIED): L2 Handoff left off 17 -> 42 (2 extras) -> 60 (4 extras); L1 Handoff
  0 -> 0 -> 23 (4 extras); every <= 77-task mapping still fits (label 4.2-5.0 pt).
- In-memory patch (p6; red first: the unpatched rows of the same run differ): with no size below 2.3's
  floor pair (row 10.5, label 7.0) ONE 16:9 slide holds L1 Handoff 52/185, L2 Handoff 41/186, L1 Honeycutt
  56/75, L2 Honeycutt 52/77, L1 CPF 51/71, L2 CPF 39/70; Plng Pkg and 90Day fit. So at a 7-pt floor every
  real mapping above ~40-56 tasks needs >= 2 pages (a page count from this is an estimate: lane breaks
  are not modelled).
- Excel lists: no committed fixture is an over-full real list; the SYNTHETIC seeded population
  (`tests/reports/page_space_population.py`, built through POLARIS²'s `web.state.SessionState`) leaves
  rows off in **37 of 648** cases (18 Timeline, 19 Compare; worst 36 of 97 rows, `timeline-104-many-lanes
  +long-lanes+long-files`); 33 of the 37 carry `many-lanes`; 7 more cases drop only the legend chips;
  28 fit only at 3.4 pt (p3.out). **NUMBERS — the lead's model checks this.**

## 4. The five painters' one-slide assumptions

| painter | where ONE is assumed |
|---|---|
| `web/static/lodestar_slide.js::paint(host, L)` (LODESTAR) | one `<svg viewBox="0 0 L.w L.h">` (L210) — reads L.w/L.h, so a size is data; ONE layout `S.layout` in `lodestar_studio.js` (`paintSlide` L270, `/api/state` `"layout"`: lodestar_studio.py L2736, server.py L899 `/api/preview`); full-screen box `aspect-ratio:16/9` (lodestar_studio.css L332); slide box `aspect-ratio:16/9` (L202); print `@page{size:landscape}` + "the document is one page tall" (L483-492); demos/tour paint `S.layout` once (js L795-893; TOUR copy "Every change redraws the slide", lodestar_studio.py L2617) |
| `web/static/onepager.js` (Polaris² Timeline) | one SVG from `#opData` (L97, L198-201); comment "960 x 540 points, 16:9" (L2) |
| `web/static/onepager_compare.js` (Polaris² Compare) | same (L134, L260; comment L3) |
| `reports/pptx.py` | module doc "ONE slide" (L1); `_SLIDE_W, _SLIDE_H = 12192000, 6858000` CONSTANT (L102, not lay.w/h); one `sldId` (L281); parts `slides/slide1.xml` only (L254, L288, L796); notes only for left_off (L810); `render_onepager_pptx` "one 16:9 slide" (L1361), compare L1579. (`pptx_read.py` already READS slideN sorted, L46/L206.) |
| `reports/pdf.py` | `PAGE_W, PAGE_H = 960, 540` CONSTANT (L107); slide = page 1, annex pages after it only for left_off (L1014-1075, `/Count`, L675) |
Words that say "one": `web/onepager.py::slide_sentences` "... on one slide" (L641); read-me "What you see is
the slide: 16:9" (onepager.py L742, onepager_compare.py L904); `lodestar_launch.py` L47/56/91 ("One list.
One slide.", "on one slide"); `lodestar_studio.py::list_to_slide` "ONE SLIDE · ONE POWERPOINT" (L817);
`onepager_actions.py` "one-page PDF" (L1106, L1172), `_from_shapes` "past what one slide holds" (L613).
The legend: one per slide, zone from `legend_zone` (L2772), chips yield (F6). Headline/subtitle: `fit_header`
(L2825) on one title + one subtitle.

## 5. Page size choices

16:9 only. No setting, no field, no constant for another size anywhere in `src` (grep "11 x 17|11x17|1224":
nothing but docx.py's Letter). `Layout.w/h` exist and JS reads them; Python exporters hardcode 960 x 540
at the package level; all layout geometry constants derive from W/H = 960/540 at import.

## 6. What the record stores of layout choices

`reports/session_payload.py::build_payload` (L312): `format, program, page (timeline|compare), title,
window, today, marking, lists, links, risks`. `_list_record` (L217): `source, sheet, layout` (= the Excel
COLUMN layout start-finish/date-status, not a page layout), `rows`; a schedule adds `derived, lane,
include, extras, values, left_out` (the real-reason left-outs, not the capacity ones). FORMATS = (1, 2, 4)
(L88; 3 refused — CONTRACT ruling 9). `onepager_actions._record` (L853) settings for the deck's Title:
`page, title, window, today, marking, program, links, sources (+derived)`. NOTHING about page size, slide
count, floors or what was left off.

## 7. The Excel world's tripwire — tests/reports/test_record_2_2.py

Ran on H: **22 passed**. Its two sessions (4-row Timeline, 4+1-row Compare) FIT one slide at the 14-pt cap
(p4: timeline left_off 0, row_h 102.38, label 14.0; compare left_off 0, row_h 81.9, label 14.0; w,h 960,540).
No case of it is over-full. It pins byte for byte: the record JSON, the record sheets, the settings (KEY
ORDER and types), the Title description, the restored session, and six whole exports' sha256 (EXPORTS_2_4_0).
Consequence for a plan: any new record/settings key, any deck/PDF byte change for a FITTING Excel list turns it
red by name (its `test_mutation_*` prove each carrier reddens under a one-key mutant). It says nothing about an
over-full Excel list (37 population cases) — that world is unpinned by bytes.

## 8. The shelved 2.3 unit (origin/claude/lodestar-app-updates-q4xos3 = 580e652e)

`git diff --stat 88fd0cf8..580e652e -- src` is EMPTY: 2.3 built no product code. It holds the contract draft
(`docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md`, 1385 lines), the 2.3-build notes/gate, and INSTRUMENTS:
`tests/reports/deck_oracle.py` (+1470), `test_onepager_deck.py` (+4393), page_space_oracle/population/
page_space tests extended. Its rulings (2026-12-01): 7-pt label floor; page size a per-page setting, 16:9
default, 11 x 17 (1224 x 792) optional; "never omit" incl. change-log continuation slides and legend chips
always kept; breaks between swimlanes, a too-tall swimlane split and marked "continued". Its D2: fewest slides at
the floor, then the largest label keeping that count, same size on all slides; D4: same time scale on every
slide, "slide k of n", continuation notes. Its measured A6 (testimony): at row 10.5 / label 7.0 one 16:9 slide
holds 39/38/35 rows for 1/3/8 swimlanes, 11 x 17 63/62/59; 179 of 648 population lists become decks on 16:9.
A7 FELL there: slides(label) is not monotone (6 of 179). CONTRACT ruling 9 (L78): shelved, "if its features
return, they are rebuilt on top"; format 3 not reserved.

## 9. web/onepager.py and POLARIS²

- `web/onepager.py` is POLARIS²'s /onepager page (`app.py` L4312-4398; Excel-only: `onepager_actions.
  load_list` -> `read_list`). LODESTAR imports from it `onepager_layout`, `slide_sentences` (as
  `timeline_sentences`), `left_off_notice` (lodestar_studio.py L104-114). The layout, the five painters'
  Python half and the export actions (`onepager_actions.onepager_pptx/pdf/workbook`) are ONE code path for
  both programs (`app.py` L4371-4396 calls the same actions with "POLARIS²").
- So POLARIS²'s One-Pager ALSO leaves rows off today (the 37 population cases ARE POLARIS² sessions). Whether
  it must paginate is NOT settled by the operator's words (which speak of "request fields" — the schedule's
  selected fields, i.e. LODESTAR's schedule path) — **OPEN for the lead/operator**. POLARIS is FROZEN: any
  change in `reports/onepager*.py`, `pptx.py`, `pdf.py`, `web/onepager*.py`, `onepager_actions.py` ships to
  POLARIS² unless gated (e.g. on `doc.derived`, or on "does not fit").
- F1 (finding, words not numbers): `pptx.py::left_off_text` writes list words on a SCHEDULE slide — L2's deck
  notes read "17 rows are left off this slide ... Every row is still in the data" (p7.out), while the page says
  "Tasks left off the slide — 17". F2: `slide_sentences` says "1 milestones" on a schedule (p2: 90Day).

## 10. What a pagination plan must touch (inventory, not a design)

settle_capacity's step (c) + both `draw`s (Layout -> list of pages or a page index); `Layout`/`CompareLayout`
(+ page fields); `layout_json`/`compare_layout_json`; `slide_sentences` (ZF-09) and both subtitles;
`left_off_*` path (removed or kept for real reasons only); pptx `_package` (n slides, sldIdLst, CT overrides,
rels, notes per slide), `_SLIDE_W/H`; pdf.py page tree (kids / `/Count`, L655-680), `PAGE_W/H`; three JS painters + studio pager,
print, full-screen, demos, tour; the record (a new key breaks test_record_2_2 unless Excel-list bytes are kept);
`page_space_oracle` (judges ONE slide) and `page_space_painters`; restore from a multi-slide deck (pptx_read
already sorts slides; `_from_shapes` words).
