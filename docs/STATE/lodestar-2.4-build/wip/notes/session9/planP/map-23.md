# map-23 — what the shelved LODESTAR 2.3 unit decided and built, and what can be rebuilt on H (1807d003)

Author: sub-agent P-map23 (plan only; nothing in the main checkout was written). Notes as worked:
`/tmp/claude-0/s/015439778365/scratchpad/build/notes/P-map23.md`. Scratch trees:
`/tmp/claude-0/s/015439778365/scratchpad/build/scratch/P-map23/{t23,tH,tU,mf,src}`.

## 0. The headline fact (measured)

2.3 = `origin/claude/lodestar-app-updates-q4xos3` @ `580e652e`, 52 commits on merge-base `88fd0cf8` (2.2, #735).
`git diff 88fd0cf8 580e652e --name-only` touches ONLY:

- `docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md` (1,385 lines) and `docs/STATE/lodestar-2.3-build/` (11 files:
  S0a/S0b/S0c/S0-fix/V0 notes, LEAD.md, GATE-V2-SPEC.md + notes, gate.py, check_instruments.py,
  b2-layout.workflow.js);
- `pyproject.toml` (a ruff-format exclude for the build notes);
- 7 files of `tests/reports/` (the instruments).

**`src/` is untouched. NO pagination product code was ever built** — no `Page`, no `Deck`, no planner, no
painter, seam, export or record change. The last commits are "S0-fix: WIP checkpoint ... first cut" (`f2d4f7b3`)
and "gate v2 — the implementer's notes ... no code yet" (`580e652e`). So the unit stopped at the end of
workflow B1 (the instruments), mid-repair: V0's review returned 16 findings, S0-fix's mend is a first cut, S0d
(rulings 23 and 26) never ran, and stage S1a (the first layout stage) never started.

What is worth carrying is therefore (a) a reviewed SPEC — the operator's 2.3 rulings, the lead's decisions D1–D10
and rulings 1–33, the Field contract — and (b) ~8,900 lines of unfinished instruments.

## 1. What 2.3 decided (the contract draft; its RULINGS section overrides everything above it)

The operator's 2.3 ask (2026-12-01): never omit anything because it does not fit; fit one slide at a readable
size, else continue on a second slide, noting it on the first; 11 x 17 allowed. The operator's four rulings that
day: (1) smallest label 7 pt; (2) page size is a per-page setting, 16:9 default, 11 x 17 on request, and a 16:9
spill says whether 11 x 17 would hold it on one; (3) "never omit" covers the change log (a "Change log
(continued)" slide) and the legend chips; (4) slides break between swimlanes, a too-tall swimlane is split and
marked "continued".

| topic | 2.3's decision (where) |
|---|---|
| how pages split | D2 + ruling 7: one slide first, labels from the design size down to 7 pt; else paginate — FEWEST slides (found at 7 pt), then the LARGEST label that keeps that count; ONE label size and ONE name column (`GUTTERS` choice) per deck. D3: swimlanes in list order, next-fit; a swimlane that fits an empty slide but not the room left starts the next slide; a taller one is split by packed ROW GROUPS (a shape's row + the label rows under it), later parts marked `(continued)` (`Lane.mark/part/more`). Minimal count judged "tight to one row". |
| the floor | D1 + ruling 1: no sized text under 7 pt; `FLOORS`/`EMERGENCY` go from the deck path. Ruling 1 (a) RAISE every design size under 7 (legend 6.5, subtitle 6.2, caption 6, summary head 5.5, month letters, marking/source lines) — as the LAST layout stage S2i, cuttable (then HOLD, never step down). Ruling 4: refuse by name a swimlane name > 500 chars or an item name > 1,000 chars (no second sizing path). |
| page size | D6 + ruling 3: 16:9 = 960 x 540 pt, 11 x 17 = 1224 x 792 pt landscape; 16:9 furniture and margins on the big sheet; sizes in slide points; one size per deck; a per-page session setting; ruling 10: `Deck.other_page = ("11x17", n)` on a multi-slide 16:9 deck. |
| legend per page | ruling 5/11: a slide's legend is exactly what THAT slide draws (its own swimlanes' chips, its symbols, risk entries); `LEGEND_CHIPS_YIELD` goes (chips always stay); a long entry wraps (`legend[].lines`, ruling 13: never wrapped short of `w − 16`). |
| headline / furniture words | D4: every slide repeats title, subtitle (ruling 12: the deck's one text), the SAME time scale, data-date line, legend, marking; `deck_marks` placed text reading `slide k of n`, `Continues on slide k+1`, `Continued from slide k-1` — fields of their own, never written into the title or a swimlane name. |
| links | D7/S2f: a link with both ends on one slide is drawn whole; across slides, a numbered OUT stub and IN stub plus a `link_key` line `<n>  <lane> · <item> to slide m: <lane> · <item> (<type>)` in the legend zone. |
| change log (Compare) | D5/S2h: a CHANGE SUMMARY box at 7 pt shows what it can and ends `+N more on slide m`; the deck ends with `LogSlide`s (`Change log (continued)`), grouped by swimlane, counts written once. |
| year labels | ruling 6: named tiers (months, letters, bare ticks; years every k-th band, never none); ruling 15: a year label is always drawn — an EDGE band runs outward, a stuck MIDDLE band makes the data-date marker yield (`today_y0`); 2.3-ruling 16: `YEAR_MIN_BAND` 18 vs a 20-pt label overlaps on 36–46-year scales (a 2.2 defect). (Not 2.5's ruling 16.) |
| exports | D8/S3d/S3e/S4b: .pptx n slides at the page size, PDF n pages (`pdf.py::_document`'s extra-page numbering is the n-page door; `_annex` is NOT reused — it wraps and paginates inside the painter), Excel gains a "Slides" table; restore re-lays the deck. |
| the browser view | S4c: the two Polaris² pages draw n SVGs in one panel + page-size control + spill notice; S4d: LODESTAR studio gets a pager, page-size control, stage aspect, print on the page's paper. |
| the record | ruling 2: format 3 exactly when `page_size` is not the default; 16:9 records byte-equal to 2.2's (`RECORD_2_2` pin). |
| left-off path | D7 + S5a/S5b: the space left-off path (subtitle count, warning, deck notes, PDF annex, `Layout.left_off`, `legend_note`) REMOVED after every consumer moved; ruling 27: the old one-slide seams frozen (2.2's answer field for field) until removal. |
| names fixed | `reports/onepager.py`: `Page`, `PAGE_16X9`, `PAGE_11X17`, `PAGES`, `Deck`, `build_deck(..., page=)`, `deck_json`, `LABEL_LADDER` (7.0, 7.5 … 14.0, read at call time); `reports/onepager_compare.py`: `build_compare_deck`, `LogSlide`; web: `web/onepager.py::onepager_deck(st, today, prepared=None)`, `web/onepager_compare.py::onepager_compare_deck(...)`. Every slide has `kind` "list"/"log". |
| process | 5 workflows (B1 instruments, B2 layout, B3 painters/surface, B4 removal/review, B5 close), ~30 stages S0a…S10, roles O/L/P/W/V; instrument files editable by builders only by deleting a named skip line (`check_instruments.py`); `gate.py` between stages. |

Measured facts the 2.3 contract carries (testimony on H — see §3): at 7 pt about 39 rows per 16:9 slide (one
swimlane) / 35 (eight), 63 / 59 on 11 x 17; 269 of 648 population slides drew labels under 7 pt; 179 become
decks; 79 of those fit one 11 x 17 page; 38 of 68 deck links cross a break; 249 of 324 Compare decks gain
change-log slides; LODESTAR chips past swimlane 10 mismatch their band colour (`lodestar_slide.js`
`laneHue` reads `index % 6`, the legend chip `color % 6`, the layout sets `color = index % 10`).

## 2. What 2.3 built (all in `tests/reports/` and `docs/STATE/lodestar-2.3-build/`)

| file | lines (+) | what |
|---|---|---|
| `tests/reports/page_space_oracle.py` | +1,022 net (1,091 → 2,113) | S0a: `PAGES`, `PAGE_RIGHT`, `REQUIRED`/`REQUIRED_COMPARE`/`REQUIRED_DATED` + `FieldMissing` (no defaults for page/zones/sizes), `Expect.page`, rules R1–R6 (`page_not_asked`, `content_right`, `chart_meets_summary`, `legend_not_at_foot`, `lanes_short_of_caption`, `header_short_of_edge`) in `_page_faults`/`_header_faults`, `PAINTER_SIZES` pinned to the stylesheet. S0b: `OPT_IN_KINDS` (`legend_chip_missing`, `year_label_missing`, `text_under_floor`, `change_not_shown`, `word_broken_needlessly`, `marking_missing`), `FLOOR_PT`, `FLOOR_TIER_A`, `NAME_COLUMNS`, `BOX_FIELDS`, `_chip_faults`, `_year_faults`, `_floor_faults`, `_change_faults`, `marking_faults`. S0-fix WIP edits (V0-01/02/03/05/06/07/08/09/12/13 "first cut"). 54 top-level names H does not have. |
| `tests/reports/deck_oracle.py` | 1,470 new | `judge(deck, DeckExpect)`: every row/risk drawn exactly once, one time scale, continuation marks right, minimal + tight count, `other_page`, stubs/link key, change-log accounting (`pointer_wrong`, `log_group`, `counts_not_once`), `minimal_faults`. Imports the page oracle only, nothing of the product. |
| `tests/reports/test_onepager_deck.py` | 4,393 new | hand-built twin decks (each rule red by name + a clean twin), the population-deck tests behind ONE skip line per layout stage S2b…S2i (`pytest.skip("LODESTAR 2.3: deleted by S2x when …")`), a test that the skip lines are the only switches. |
| `tests/reports/page_space_population.py` | +725 (508 → 1,233) | 49 appended cases under a new seed (tall swimlanes > 39 rows, middle year bands, crossing links, overflowing change logs, two-line names, 120-char file names), `refused_cases()`/`upload()` (ruling 4), `deck_cases`, `deck_expect`, `build_deck` adapter (calls `onepager_deck`/`onepager_compare_deck`), `PAGE_SIZE_ATTR`, `Expect` with `risks`/`links`; the first 648 cases' INPUTS pinned by sha256. |
| `tests/reports/test_onepager_page_space.py` | +1,216 | R1–R6 twins, the 11 x 17 hand-built twin, the 11 x 17 population behind a skip line "deleted by S1b", the inputs digest. |
| `test_onepager_layout_rules.py`, `test_onepager_legend_caption.py` | +5 / +4 | small re-aims. |
| `docs/STATE/lodestar-2.3-build/gate.py`, `check_instruments.py`, `b2-layout.workflow.js`, `GATE-V2-SPEC.md` | 492 / 176 / 223 / 184 | the stage gate v1 (79-file population), the instrument-edit census, the B2 workflow script; gate v2 specified, NOT built. |

## 3. Runs (this agent, scratch copies; one pytest at a time)

- `580e652e` copy (`t23`): `tests/reports/test_onepager_deck.py` → **229 passed, 444 skipped in 12.79s**;
  `tests/reports/test_onepager_page_space.py` → **297 passed, 74 skipped in 59.73s** (the 74: "deleted by S1b").
  The 444 skips are the whole population-deck family (no deck seam exists): only the hand-built twins run.
- H copy with the five 2.3 instrument files dropped in WHOLE (`tH`): `test_onepager_deck.py` → **229 passed,
  444 skipped in 14.75s** (the twins do not depend on H's layout); `test_onepager_page_space.py` → collection
  ERROR: `page_space_painters.py:154` needs `oracle.START_ROLE` — the 2.3 oracle has no 2.4 date-run rules.
- Three-way text merge onto H (`git merge-file`, base `88fd0cf8`): population, `test_onepager_page_space.py`,
  `test_onepager_layout_rules.py`, `test_onepager_legend_caption.py` merge with 0 conflicts (H's population is
  byte-equal to 2.2's: 508 lines both); `page_space_oracle.py` has **6 conflict hunks** (both sides added text at
  the same anchors: the module docstring, the kind tables, `Scene`/`scene()`, the rule functions). A mechanical
  `--union` merge parses but **202 failed, 27 passed, 444 skipped**: `scene()` bodies interleave
  (`TypeError` at `page_space_oracle.py:1162`, `sc.dated[key]`). The oracle needs a hand merge.
- `deck_oracle.py`/`test_onepager_deck.py` need from the oracle 12 / 13 names that H's oracle lacks
  (`OPT_IN_KINDS`, `FLOOR_PT`, `PAGES`, `NAME_COLUMNS`, `marking_faults`, `TITLE_SET`, `_fits` …); the 2.3
  `test_onepager_page_space.py` needs 18 (`REQUIRED*`, `FieldMissing`, `PAINTER_SIZES` …).

## 4. Does what 2.3 aimed at still exist in that shape on H? (AST compare `88fd0cf8` → `1807d003`)

`reports/onepager.py` (3,307 → 4,056 lines): 204 top-level definitions SAME, 17 changed, 31 new, 0 gone.
SAME: `W, H = 960.0, 540.0` (line 1515), the zone constants, `GUTTERS`, `FLOORS`, `EMERGENCY`,
`LEGEND_CHIPS_YIELD`, `capacity_prefix`, `settle_capacity`, `take_row`, `year_labels`, `Lane`, `layout_json`.
CHANGED: `build_layout` (401 → 452 lines; the nested scene/pack/draw), `place_label` (127 → 138), `size_notes`,
`Layout`, `left_off_note`/`left_off_subtitle`/`legend_chips_note`, `_logic`, `subtitle_for`, `window_items`.
NEW (2.4/2.5): `DateRun`, `place_runs`, `DATE_*`, `SlackInfo`, `Words`/`words`, `LEFT_OFF_TASKS_REASON`,
`drawn_dates`, `item_done`.
`reports/onepager_compare.py`: `build_compare_layout` changed (561 → 612), `CompareLayout`, `compare_subtitle`,
and new `SUMMARY_COUNTS_ALL_TASKS`, `extras_headers`, `slack_cell`, `_slack_change`. `reports/onepager_links.py`:
all 27 SAME. `reports/pdf.py`: `_annex`, `_document` SAME; `render_onepager_pdf`/`_compare_pdf` changed.
`reports/pptx.py`: `year_label_box` SAME; `render_onepager_pptx`/`_compare_pptx`, `_Slide` changed.
`web/onepager.py::onepager_layout` and `web/onepager_compare.py::onepager_compare_layout` SAME (the old seams);
`left_off_notice`, `slide_sentences`, the page bodies changed. `reports/session_payload.py`: `FORMAT = 2`,
`SCHEDULE_FORMAT = 4`, `FORMATS = (1, 2, 4)` — format 3 refused by name (2.5 ruling 9). None of 2.3's new names
(`Page`, `Deck`, `LogSlide`, `LABEL_LADDER`, `build_deck`, `onepager_deck`, `page_size`) collides with anything
in H's `src/`.

Separate mechanisms on H, as the operator's requirement needs: space left-off = `settle_capacity` +
`capacity_prefix` → `Layout.left_off`, `LEFT_OFF_REASON`/`LEFT_OFF_TASKS_REASON` ("do not fit one page"),
`web/onepager.py::left_off_notice`; REAL-reason left-out = `reports/schedule_read.py::LEFT_OUT_REASONS =
("lane", "undated", "inactive", "nameless", "reversed", "project")`. 2.3's D7 removes only the first.

## 5. Per piece: REUSABLE / REWRITE / OBSOLETE

| piece | verdict | reason |
|---|---|---|
| Operator's 2.3 rulings 1–4 (7-pt label, page-size setting, never omit incl. change log + chips, break between swimlanes) | REUSABLE (as testimony to re-confirm) | They are the operator's own words of 2026-12-01 and match the 2026-12-06 requirement ("show all … even two pages or more; keep it on one page"). The 2.5 contract shelved the UNIT, not these words; the lead should ask whether 11 x 17 is still wanted (the new ask names only "pages"). |
| D2 fit ladder + ruling 7 (one slide first; fewest slides then largest label; one label size and one name column per deck) | REUSABLE | Exactly "one page first, more only when it cannot fit"; `GUTTERS` unchanged on H. The extras D2 folds into labels make labels longer → more label rows per item; 2.3's unit of breaking (a shape's row + the label rows under it) already covers multi-row labels. |
| D3 split rules + `Lane.mark/part/more`, "(continued)" as a field | REUSABLE | `Lane` is AST-identical on H. |
| D4 deck marks (`slide k of n`, continues / continued-from) as placed fields, same time scale per deck | REUSABLE | Furniture zone constants unchanged on H. |
| D7: remove `LEGEND_CHIPS_YIELD`, `EMERGENCY`, the space left-off path; keep reason left-outs | REUSABLE | Same code shape on H (`settle_capacity`, `capacity_prefix`, `LEGEND_CHIPS_YIELD` AST-identical); must spare the schedule's `LEFT_OUT_REASONS` (the requirement: real exclusions stay named). |
| Ruling 4 (refuse > 500-char swimlane / > 1,000-char item name) | REWRITE | The intake on H now also takes `.mpp` (`schedule_read.py`) and the record format 4; the refusal must be placed in both intakes and the schedule path; limits re-proven at H's label (name + date runs + extras). |
| Rulings 5/11/13 (a slide's own legend; wrap, never short) | REUSABLE (decision); REWRITE (code) | H's legend gained date/progress/slack entries (2.4, D2 planned); "exactly what the slide draws" must cover those kinds. |
| Ruling 6/15 + 2.3-ruling 16 (year labels always; marker yields; 18-pt band defect) | REUSABLE | `year_labels`, `year_label_box` AST-identical on H; the defect and the six bare-band slides are likely still present — UNVERIFIED on H (not re-measured). |
| D5/S2h change log continuation + `LogSlide` + box pointer `+N more on slide m` | REWRITE | H's CHANGE SUMMARY box changed (`SUMMARY_COUNTS_ALL_TASKS`, slack change lines, `extras_headers`; `build_compare_layout` +51 lines). NUMBERS — the lead's model checks this: the box counts and `+N` pointers are counts the slide states; their accounting (each entry once, counts once per swimlane) must be re-derived against H's change log, not 2.3's. |
| D6/ruling 3 page 11 x 17 (`Page`, `PAGES`, `W,H` as a parameter) | REUSABLE (design) — build is new | `W, H` still module constants on H (line 1515), so A2's "no silent 960/540 left" census must be redone on H (painters gained date-run code since). LAW 1 — the lead's model checks this: 2.3 left UNVERIFIED whether the marking strips print at 100 % on 11 x 17 paper, and required every page incl. change-log pages to carry the marking twice + the source line (`marking_faults`). |
| Ruling 2 record format 3 for 11 x 17 | OBSOLETE | 2.5 ruling 9: nothing reserves format 3; H writes 1/2/4 and refuses 3. A page size in the record needs a NEW rule on top of format 4 (and what 2.2.x / 2.4.0 readers do with it). |
| Ruling 10 `other_page` (11 x 17 would hold it in n) | REUSABLE if 11 x 17 stays | Pure deck field. |
| Ruling 27 old seams frozen until removal | REUSABLE | `onepager_layout`/`onepager_compare_layout` AST-identical on H — but H's pins of those seams are 2.4/2.5's, so "2.2's answer" becomes "H's answer". |
| Names (`Page`, `Deck`, `build_deck`, `deck_json`, `build_compare_deck`, `LogSlide`, `LABEL_LADDER`, `onepager_deck`, `onepager_compare_deck`) | REUSABLE | No collision on H. |
| The Field contract (S0b) | REUSABLE with additions | Must gain H's fields: date runs (`DATE_RUNS` …), progress shading and extras (D2 — planned, not built), slack. NEW rule the operator's 2026-12-06 requirement needs and 2.3 never had: every SELECTED field shown on every drawn task (an `extra_not_shown`-type deck rule). |
| Exports: n-slide .pptx, n-page PDF via `_document`, Excel "Slides" table, restore re-lays the deck | REWRITE | `render_onepager_pptx/pdf` and `_Slide` changed on H (date runs, contrast ink); the "same deck on restore" claim now also needs the schedule path (format 4). `_annex`/`_document` themselves are unchanged. |
| Browser view (S4c Polaris² n SVGs; S4d studio pager) | REWRITE | `lodestar_studio.py` +1,207 lines, `lodestar_studio.js` +168, `onepager_compare.py` (web) +196 since 2.2; the plan's function list is stale. ZF-09 (NUMBERS — the lead's model checks this): the headline "400 activities on one slide" while 115 are drawn is exactly the sentence a deck must replace (count drawn across n slides, "k slides"). |
| The seam list (432 triples) and kill map (176 test lines) | OBSOLETE | Line numbers at `742f8010`; onepager.py alone grew 749 lines. Re-derive on H. |
| The measured counts (39/63 rows at 7 pt; 269/648; 179 decks; 79 fit 11 x 17; 249/324 log slides; 38/68 links) | REWRITE (re-measure) | Zones unchanged, but H's labels carry date runs and will carry extras: every count is testimony. The prototypes that produced them (`apply_proto.py` etc. in the attack directory) are GONE (checked: the directory does not exist). |
| `deck_oracle.py` | REUSABLE (near as-is) | Runs on H: 229 passed / 444 skipped, identical to 2.3's tree. Needs the merged page oracle's names, then the new extras rule; V0's findings on it are only partly mended (S0-fix WIP), S0d never ran. |
| `test_onepager_deck.py` | REUSABLE (finish first) | Same; its skip-line protocol (one line per stage) is the carry-in pattern; stage names must be re-mapped to 2.5's groups. |
| `page_space_oracle.py` 2.3 additions | REWRITE (hand port) | 6 conflict hunks with 2.4's date-run rules; union merge breaks 202 twins. The RULES (R1–R6, the six opt-in kinds, `FieldMissing`) carry over; the merge is a stage of its own (role O), red-first per rule on H. |
| `page_space_population.py` +725 | REUSABLE | Merges with 0 conflicts (H's population = 2.2's). Lacks any schedule-derived (.mpp) case and any case with selected extras: a NEW family is owed for the 2026-12-06 requirement. |
| `test_onepager_page_space.py` +1,216 | REUSABLE after the oracle port | Merges with 0 text conflicts but needs 18 oracle names. |
| `gate.py`, `check_instruments.py`, `GATE-V2-SPEC.md`, `b2-layout.workflow.js` | OBSOLETE (ideas reusable) | Paths and populations are 2.3's (79 files, `lodestar-2.3-build/`); gate v2 was never built; 2.5 carries groups in by S8-lead.md's procedure. The "builder may only delete a skip line naming its own stage" check is worth keeping as an idea. |
| D9 proof shape (every slide of every deck judged; row once; minimal count; red-first twins) | REUSABLE | The method is independent of the code. |
| Ruling 1 RAISE of every design size to 7 pt (S2i) | REWRITE / operator's call | Needs a footer zone the layout sizes (ruling 31, never ruled); H's 2.4 date runs and contrast ink add texts. Separate from "nothing dropped": may be left as HOLD (never step down). |
| D10 close-out (F4, F6 of ADR-0545 reversed) | REUSABLE | F6 = `LEGEND_CHIPS_YIELD` still on H; F4 (left-off by name) still on H. |

## 6. UNVERIFIED (what would settle each)

- That H still draws the 8 bare-year slides and the 18–20-pt band overlap (re-run 2.3's probe on H's population).
- That H's LODESTAR legend chips past swimlane 10 mismatch their bands (code shape unchanged at
  `lodestar_slide.js:56` vs `:195`; not rendered here).
- Every count in §1's measured facts on H (re-measure with date runs on; again after D2's extras).
- Whether the hand-ported oracle keeps all of S0a/S0b's twins red-by-name on H (port, then the mutation run).
