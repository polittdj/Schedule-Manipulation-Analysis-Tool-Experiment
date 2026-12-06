# D3-map-pages — PART `pages`: more than one slide, and labels that give way first (rulings 23; 22/24 not mapped here)

Mapper `D3-map-pages`, 2026-12-05 from 23:47Z (`date -u`). Model: NOT the lead's. Tree: `e9b7dca7` as a scratch copy
`S=$B/scratch/D3-map-pages`, `S/tree` = `git -C <main> archive e9b7dca7 src tests tools pyproject.toml lodestar docs/adr | tar -x`.
Import proven: `cd S/tree; PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` →
`…/scratch/D3-map-pages/tree/src/schedule_forensics/__init__.py`. D2's prototype: `$B/scratch/D2-plan/proto` (tree 254ea1f9 + the
planner's make_proto patches; prints `…/D2-plan/proto/src/schedule_forensics/reports/onepager.py`). Probes and outputs: `S/probes/`
(`*.py`, `*.out`). Every probe run is `cd <tree>; PYTHONPATH=$PWD/src python -u S/probes/<probe>.py [args]`. Nothing in the repo
was edited; no git write. Notes: `$B/notes/D3-map-pages.md`.

## (1) TODAY, when a list does not fit

THE DECISION (READ, `reports/onepager.py`):
- `FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))` (row pt, label pt), stepped down only when the slide would overflow;
  `EMERGENCY = (3.6, 3.4)` "the smallest sizes a slide is drawn at". `W, H = 960.0, 540.0`. `fit_rows` tries each floor then
  EMERGENCY; `emergency_gutter` is "THE CAPACITY TRIAL … Capacity is ROWS"; `capacity_prefix` bisects the longest sheet-order prefix.
- `settle_capacity(total, scene, draw)` — "THE CAPACITY DECISION, shared by both slides": (1) whole list + whole legend; (2) the
  legend's swimlane chips give way (`LEGEND_CHIPS_YIELD = True`) only if that draws more rows; (3) "leaves the LAST rows of the sheet
  off the slide, by name". Called by `build_layout` (Timeline) and `onepager_compare.build_compare_layout` (Compare).
- `build_layout.scene(k, with_chips)`: `shown = all_items[:k]`, then risks — a GLOBAL sheet-order prefix across all swimlanes
  (items first, risks last), never per swimlane. The timescale is the WHOLE list's ("a row left off at capacity does not move the
  others": `lo/hi` from `all_items`).
- What is said: `size_notes` (density sentences; past the floors "…consider splitting the list into two one-pagers"; when rows are
  off: "This {list|schedule} does not fit one slide even at the smallest size: the last N … left off the slide (named below) …"),
  `left_off_note` ("left off the slide (… fit one page; still in the data and the Excel export): a; b; …"), `left_off_subtitle`
  (subtitle gets "· N rows left off (does not fit one slide)"), `legend_chips_note`. `Layout.left_off` / `CompareLayout.left_off`:
  the rows named `lane · name (dates, row N | Unique ID N)` (Compare: `lane · name — status (when)`). A link with an end left off:
  `LEFT_OFF_REASON` / `LEFT_OFF_TASKS_REASON` into `link_notes`.
- Where it goes: page — `web/onepager.py::left_off_notice` / `left_off_block` (Polaris², `id=opLeftOff`),
  `web/lodestar_studio.py::_left_off_notices` / `_left_off_titled` (LODESTAR notice `left-off`, "Rows left off the slide — N");
  pptx — `pptx.left_off_text` → speaker notes (`_package(notes=)` adds notesMaster/notesSlide parts); pdf — `pdf._annex` pages AFTER
  the slide ("Rows left off the slide (k of n)"); Excel — `web/onepager_actions._left_off_notes` → the workbook's Notes table; the
  record — carries every row (session_payload has no `left_off`: `grep -n left reports/session_payload.py` → only `left_out`).
- EXECUTED `over_export.py` (130 overlapping items, 1 lane): `drawn 115 left_off 15 subtitle '15 rows left off (does not fit one
  slide)'`; `pptx parts 21 slides ['ppt/slides/slide1.xml'] notes parts [notesMaster1.xml, …, notesSlide1.xml, …]`; `pdf /Count 2`.

CAPACITY, MEASURED (`cap.py` on S/tree, DATE_RUNS patched in memory; `cap.out`). ONE slide holds **115 rows (1 swimlane) / 105 rows
(6 swimlanes)** at row 3.62/3.63 pt, label 3.40 pt. Tasks that fit depend on how many share a row:
| dates | label | 1 lane, DATE_RUNS off / on | 6 lanes, off / on |
|---|---|---|---|
| all overlap (1 task per row) | any | 115 / 115 | 105 / 105 |
| chain (1/week, 14 d) | `Task 000` | 925 / 1020 | 765 / 891 |
| chain | 28-char name | 552 / 571 | 513 / 519 |
| chain | 28-char name + ~50 chars of extras | 287 / 295 | 237 / 243 |
At the READABLE floors (`floors.py`, overlap): row ≥ 7.0 (label 5.0): **59 / 54**; row ≥ 5.5 (label 4.2): **75 / 69** (1 / 6 lanes).
At 76 the slide already says "Extremely dense one-pager: 76 items in 76 rows — labels at 4.2 pt are too small to read comfortably;
consider splitting the list into two one-pagers."
REAL extras on D2's prototype (`cap_proto.py`, `cap_proto_k.py`, `extras_text`, 3 fields `Stage/Owner/Area`): 1 lane 571 → 295;
6 lanes **0 fields 519 · 1: 387 · 2: 285 · 3: 243** (= the name-append approximation exactly). label0 printed:
`'Pour the foundation footings 000 · Stage S1-North · Owner R. Example · Area Zone 4'`.
Glitch seen: 1 lane chain short, n = 1021 → `left_off=2` (the layout drew 1020 as a whole; the trial `emergency_gutter` at EMERGENCY
kept 1019) — cause UNVERIFIED.
POPULATION (`pop.py`, `tests/reports/page_space_population.py` sessions through `web.onepager.onepager_layout` /
`onepager_compare_layout`): timeline **18/324** leave rows off (338 rows), compare **19/324** (340); max 36 off; cases with more
off than drawn: **0 and 0** — by count, none needs a third page. ADR-0545 itself: UNVERIFIED (not read; `docs/adr` copied, not opened).

## (2) EVERYTHING THAT ASSUMES ONE SLIDE (READ unless marked)
- Layout objects: `onepager.Layout` (fields `left_off`, `legend_note`, `subtitle`; one `w,h`, one `legend`, one `today_x`, one
  `t0/t1`), `onepager_compare.CompareLayout` (same + `summaries`). `layout_json` / `compare_layout_json` = one dict.
- Entry points, SHARED by Polaris² and LODESTAR: `web/onepager.py::onepager_layout` → `_onepager_layout` (two `build_layout` calls)
  and `web/onepager_compare.py::onepager_compare_layout` (`build_compare_layout`). LODESTAR: `lodestar/server.py` imports
  `web.onepager_actions as actions`; its state implements `web/onepager_common.OnePagerSession` (a Protocol).
- Painters: `lodestar_slide.js::paint(host, L, opts)` one SVG `viewBox 0 0 L.w L.h`; `onepager.js::paint` (`opHost`/`opData`),
  `onepager_compare.js::paint` (`opcHost`/`opcData`); `pptx.render_onepager_pptx` / `render_onepager_compare_pptx` → `_package` writes
  `ppt/slides/slide1.xml` only, `_PRESENTATION` has ONE `<p:sldId id="256" r:id="rId2"/>`; `pdf.render_onepager_pdf` /
  `render_onepager_compare_pdf` → `_document(page, annex=…)`: ALREADY multi-page (`/Kids [3 0 R …] /Count 1+len(annex)`).
- Record: pptx — custom XML (`customXml/item1.xml`, related from the PRESENTATION, not a slide) + alt text `LODESTAR slide:` (Title
  shape) / `LODESTAR item:` (each item shape); pdf — catalog `/EmbeddedFiles` (not a page). `pptx_read._alt_text` reads EVERY
  `ppt/slides/slideN.xml` in number order; settings = the FIRST. EXECUTED `two_slide_write.py` + `two_slide_read.py` (released
  readers under 3.10 `-I`, `git show 92d64277|bb33bd23:lodestar/LODESTAR.pyz`, sha 3e0a0898… / 5dd622eb…): both print
  `two payload b'{"probe": 1}' settings {'probe': 'slide'} items 4 error None` (one-slide: `items 2`). So 2.2.2 and 2.4.0 READ a
  two-slide deck (record whole; alt-text items of both slides). Their full restore/re-layout of it: UNVERIFIED (not run).
- Page: `#lsSlide` (`lodestar_studio.py` → `lodestar_studio.js::paintSlide`, `S.layout`), full screen `openFull` (`lsFullBox`,
  `S.layout`), print `lodestar_studio.css` `@page{size:landscape}` + `.ls-print-zone{position:fixed;inset:0}` (one sheet), the tour
  `TOUR` (7 steps; `window` step "items left off are named"), `/api/state` `"layout": _layout_blob(model)` (one), server POST preview
  `out = {"page", "layout", "dataDate"}`.
- Oracle: `tests/reports/page_space_oracle.py` — `Scene(w=960, h=540)`, fault `item_missing` "an expected row is neither drawn nor
  named in `left_off`"; population `N_TIMELINE = N_COMPARE = 324`, trait `capacity` = 8–13 lanes × 9–16 rows (no lane > one page).
- Links: `_logic(..., missing)` — an end on a left-off row → `link_notes`; cross-page links need a new reason or a stub.
- Legend / today / window / notes: per layout (one each). G49 "drawn": D2's Q8 reads it as a SELECTED row (`SlackInfo.target_name`),
  which pages do not change.
- LAW 1: a left-off row today leaves BY NAME in speaker notes, PDF annex, Excel Notes (G50, ruled default). With pages nothing is
  left off: those sentences vanish and the same names stand on slide 2 — nothing leaves that does not leave today. The page-only
  names are G35's `left_out` (selection), unaffected.

## (3) BYTE PINS
- `tests/reports/test_record_2_2.py` (14 sha256): `RECORD_2_2` four carriers + `EXPORTS_2_4_0` six exports of a 4-row list that FITS.
  A list that fits stays byte-equal iff the one-page path is untouched (pptx `_package` adds parts only when asked, as for notes;
  pdf `_document` with `annex=()` is "byte for byte, the one-page file it always was").
- No sha pin on an over-capacity export: `grep -cE '[0-9a-f]{64}'` → 0 in `test_onepager_painters.py`, `test_onepager_layout_rules.py`,
  `test_onepager_legend_caption.py`, `test_onepager_painters_render.py`. Structural pins that MOVE if lists paginate (by name):
  `test_onepager_layout_rules.py::test_capacity_is_the_rows_the_lane_area_holds_at_the_smallest_size`, `…::test_what_is_left_off_is_the_end_of_the_sheet_named_counted_and_kept_out_of_the_links`,
  `…::test_whole_swimlanes_are_left_off_and_the_risks_before_any_item`; `test_onepager_painters.py::test_rows_left_off_are_named_in_the_decks_speaker_notes`,
  `…::test_rows_left_off_are_named_on_a_page_after_the_pdfs_slide`, `…::test_many_rows_left_off_take_as_many_pages_as_they_need_each_row_once`,
  `…::test_mutation_an_exporter_that_drops_the_left_off_rows_is_named`; `test_onepager_painters_render.py::test_poppler_reads_the_rows_left_off_on_the_page_after_the_slide`,
  `…::test_libreoffice_reads_the_rows_left_off_in_the_decks_notes`; `test_onepager_legend_caption.py` (6 over-capacity tests, 158–261);
  `test_onepager_links.py::test_a_link_to_a_row_left_off_the_slide_is_named`; `test_onepager_log_counts.py` (143–177);
  `test_onepager_window.py::test_the_compare_excel_states_the_window_and_names_every_row_it_left_off`;
  `tests/web/test_onepager_surface_uid.py` (667–704), `tests/lodestar/test_lodestar_surface_uid.py` (388, 411),
  `test_lodestar_schedule_words.py` (2556, 2603), `test_lodestar_schedule_card.py::test_the_left_off_lead_of_a_schedule_slide_is_said_in_tasks`,
  `tests/web/test_onepager_change_log_complete.py::test_over_capacity_every_surface_states_the_same_counts_and_the_same_worst_slip`.
  (28 test files mention left-off: `grep -rlE "left_off|left off|LEFT_OFF|left-off|opLeftOff" tests`.)
- An Excel list that does NOT fit exports TODAY: one slide with its last rows off + subtitle count; pptx speaker notes naming them;
  pdf slide + annex page(s); xlsx every row in the tables + the Notes sentence and names; record every row.

## (4) LABELS GIVING WAY
- How a label is measured: its width at `label_pt` (`label_width`) gives the item's extent `ext0..ext1`; `take_row` is first-fit
  ("the first row whose last extent ends 4 pt before this item's own begins"); a label that fits nowhere beside goes to rows of its
  own (`spot.below`, `lines`, `rows_below`). Longer labels → fewer tasks share a row → more rows; with one task per row (overlap)
  extras cost NO rows (115 either way) unless they wrap.
- D2's design folds extras INTO `label` (D2-PLAN b.1/b.4, `extras_text`), so "giving way" must be decided where the label is made
  (`build_layout`'s pack) — the layout must know the extras apart from the name.
- Mechanics (measured as counts, 6 lanes chain): ALL tasks drop ALL fields 243 → 519; drop fields LAST-SELECTED-FIRST for all tasks:
  243 (3) → 285 (2) → 387 (1) → 519 (0). Per-task dropping ("only the tasks that do not fit"; "from the end of the sheet", a
  bisection like `capacity_prefix`) NOT measured — UNVERIFIED; it gives a slide where some labels have fields and some do not.
- The slide must SAY it: candidates — a subtitle phrase (as `left_off_subtitle` does), a legend/notes sentence (as
  `legend_chips_note`), and the exports' notes/annex/Excel Notes (as `left_off_text`). None exists today.

## (5) DESIGN OPTIONS
- A. By swimlane: a lane never split while it fits a page; pages fill in lane order. Cost: a packing over lanes; Compare's
  CHANGE SUMMARY boxes stay whole per lane. Breaks: sheet order across lanes is kept (lanes are first-seen order). A lane > one page
  (115 rows) must still split by rows (population: none).
- B. By rows (today's prefix continued): page 1 = `capacity_prefix`, page 2 = the rest. Cost: smallest change to
  `settle_capacity`. Breaks: a lane split mid-way; its summary box on which page.
- Common: same timescale (`t0/t1` of the WHOLE list — already computed so), same legend kinds, "Page 1 of 2" words (subtitle or
  footer), cross-page links (reason or stub), today line + caption per page, notes on page 1 or last.
- Past two pages: the ruling names two ("go to two"); population never needs three; a 1-lane overlap list > 230 tasks would.
OPERATOR's: (a) order — extras off first, then a second page; or a second page before any field is dropped; (b) more than two
pages — allow N pages, or two then left-off as today; (c) Excel lists — paginate too, or keep 2.4.0's left-off; (d) how small text may
get before a second page (EMERGENCY 3.4 pt as today, or a readable floor 5.0/4.2 pt: 54–75 tasks per page instead of 105–115).
LEAD's: by-lane vs by-row split; which fields drop first and whether all tasks at once; the "page k of n" and fields-dropped words;
cross-page links; where notes go; Polaris² keeps one slide (an opt-in on the two shared entry points) or follows.

## (6) SIZE OF THE WORK (file groups that share no file)
- G-layout: `reports/onepager.py` (`settle_capacity`, `build_layout`, `size_notes`, `left_off_*`, a page list / timescale param),
  `reports/onepager_compare.py`, `web/onepager.py`, `web/onepager_compare.py` — D2a OWNS the first three: AFTER D2a.
- G-export: `reports/pptx.py` (`_package`/`_PRESENTATION` N slides), `reports/pdf.py` (`_document` N slide pages) — D2c owns: AFTER D2c.
- G-paint: `lodestar_slide.js` (D2p), `lodestar_studio.js` (free), `lodestar_studio.css` (D2p), `onepager.js`/`onepager_compare.js` (D2p).
- G-page: `web/lodestar_studio.py` (D2e), `lodestar/server.py`, `web/onepager_actions.py` (Excel Notes, exports) — the last two FREE of D2.
- G-oracle: `tests/reports/page_space_oracle.py`, `page_space_painters.py`, `page_space_population.py` (D2b): AFTER D2b.
- Buildable BEFORE D2: nothing in `src` that matters except `onepager_actions.py` / `server.py` plumbing, and red tests of the rule.
  `pptx_read.py` / `session_payload.py` need no change (measured above). Archive rebuild LAST.

## NOT REACHED / UNVERIFIED
ADR-0545 text (not opened); released archives' full restore of a 2-slide deck; LibreOffice/PowerPoint opening a 2-slide deck of this
writer; per-task field dropping counts; by-lane split counts on the population; the Compare-side capacity table (only Timeline
measured; Compare uses the same `settle_capacity`, READ); `onepager.js`/`onepager_compare.js` beyond their `paint` heads.
