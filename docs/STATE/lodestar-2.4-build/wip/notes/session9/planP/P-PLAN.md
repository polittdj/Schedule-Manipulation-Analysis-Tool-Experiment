# STAGE P (LODESTAR 2.5.0) — PAGES: every selected field on every task, one page first, more only when it cannot fit — THE PLAN

REVISED by `P-revise` (A175, 2026-12-06) after the attacks P-truth and P-build: every change is marked [PT-nn] / [PB-nn] and
ruled in `$B/planP/REVISION-P.md` (the run line of each). THE BIG ONE [PB-01]: CONTRACT rulings 25-28 (on the branch at `49dad5fc`,
after H) were not in this plan — 25 a label never loses a field; 26 as many slides as the tasks need; 27 Excel lists go to more
slides too; 28 THE TEXT STOPS AT A 5.0-PT LABEL. Ruling 28 answers the old O-P1 (= B): it is struck, and the deck's floor is
`FLOORS[0]` = (7.0, 5.0), not `EMERGENCY`.

Planner `P-plan`, session 9 (A175), 2026-12-06 (from ~00:20Z). Model: Opus, NOT the lead's Fable — every fact below carries the
command or probe that printed it; the lead re-runs before use. PLAN ONLY: no product code was written.
B = `/tmp/claude-0/s/015439778365/scratchpad/build`. Tree judged: H = `1807d003` as `$B/scratch/P-plan/t` (`git archive 1807d003 src
tests tools pyproject.toml lodestar`; import proven: `…/scratch/P-plan/t/src/schedule_forensics/__init__.py`). The main checkout's
head is `6f9e1f19` (documents only over `1807d003`: `git diff --stat 1807d003 6f9e1f19` → two files under `wip/notes/session9/`).
Probes: `$B/scratch/P-plan/probe/q1.py … q4.py`, outputs `q1.out … q4.out` (real files: `$B/scratch/P-plan/x` → P-mapnow's MSPDI
of Large Test File / Large Test File2 — reference inputs, non-CUI per CLAUDE.md). Notes: `$B/notes/P-plan.md`.
Read whole: `$B/planP/map-23.md`, `$B/planP/map-now.md`, the two map returns, `$B/plan9/D2-PLAN.md` (a)–(c), `briefs/D2a.md`,
`briefs/_COMMON-D2.txt`, `briefs/D2a-r2.md` (head + OWNS), `docs/STATE/lodestar-2.4-build/wip/notes/session9/S9-lead.md` (at `6f9e1f19`).
Code read (H): `reports/onepager.py` `fit_rows`, `emergency_gutter`, `capacity_prefix`, `frame_lanes`, `settle_capacity`,
`build_layout` (scene/pack/draw, L3367-3818), `Lane`; `reports/onepager_compare.py` `build_compare_layout` doc, `_summary_box`;
`web/onepager.py::slide_sentences`; `web/onepager_compare.py::slide_sentences`; `web/onepager_actions.py` the four export actions;
`reports/pptx_read.py` `_alt_text`; `web/static/lodestar_slide.js` `laneHue`; `web/static/lodestar_studio.js` keyboard, print,
full screen; `tests/reports/page_space_oracle.py` `judge`, `faults`, `_lane_faults`, `_expect_faults`; `page_space_population.py`
`session`, `expect`, `build`. NOT read whole: the painters' bodies (pptx/pdf/JS), `lodestar_studio.py`, `server.py`.

SCOPE. IN: the operator's requirement of 2026-12-06 (below) for LODESTAR's two slides. OUT: ruling 16 in every form; every NUMBER
the slide computes (P adds none — counts it states are marked); 11 x 17 paper (O-P3); the change log's continuation slides (LP7);
POLARIS²'s One-Pager (O-P2 default: unchanged while POLARIS is frozen).

THE REQUIREMENT (the operator, 2026-12-06, verbatim): "Figure out a way to show all request fields on all tasks even if you have
to go to two pages or more.  The goal is to keep it all on one-page." Asked when: "Inside 2.5.0".

## (a) The requirement against the tree (H), line by line

| # | words | status on H | evidence |
|---|---|---|---|
| R1 | "all request fields" = the fields the analyst SELECTED beside the name (`FieldMapping.extras`, at most `MAX_EXTRAS` = 6) | NOT DRAWN on the slide at all; D2a (planned, not built) folds them into the label (`extras_text`, D2-PLAN b.4) | `schedule_read.py:259` `MAX_EXTRAS = 6`, `:268` `FieldMapping(lane, include, extras)`; D2-PLAN (a) row 6 |
| R2 | "on all tasks" — every kept task drawn | NOT HELD: past `EMERGENCY` (label 3.4 pt) `settle_capacity` step 3 leaves the LAST rows off by name | map-now §3: L2 Event/Handoff 169 of 186 drawn, 17 left off; Compare 142 drawn, 44 left off; population 37 of 648 (carried); q1.out `today(3.4) L2.xml inc='Handoff' … pages=[(169, 3.4), (17, 14.0)]` |
| R3 | "even if you have to go to two pages or more" | NOT BUILT: one slide per layout in every painter, export, record | map-now §4-5; `git diff --stat 88fd0cf8 origin/claude/lodestar-app-updates-q4xos3 -- src \| wc -l` → `0` (2.3 built no product code) |
| R4 | "The goal is to keep it all on one-page" | the one-page ladder EXISTS: floors → `EMERGENCY` → the legend's chips yield. [PB-01] RULING 28 cuts it on LODESTAR's deck path at a 5.0-pt label = `FLOORS[0]` (7.0, 5.0): one page is tried down to that size and no lower | `onepager.py` `FLOORS = ((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))`, `EMERGENCY = (3.6, 3.4)`, `LEGEND_CHIPS_YIELD = True`; `settle_capacity` steps 1-2; CONTRACT ruling 28 at `49dad5fc` |
| R4b | [PB-01] rulings 25-27: a label never loses a field; as many slides as needed; Excel lists too | the deck path draws every kept task, whole, on as many pages as it takes — Excel lists and schedules alike, in LODESTAR | CONTRACT rulings 25, 26, 27 at `49dad5fc` (L158-187) |
| R5 | "Inside 2.5.0" | a new stage, P, in 2.5.0's order | S9-lead.md ~00:15Z |
| R6 | (the lead's frame) tasks left out for a REAL reason stay left out and named | SEPARATE mechanism, untouched by P | `schedule_read.py:264` `LEFT_OUT_REASONS = ("lane", "undated", "inactive", "nameless", "reversed", "project")`; the date window's `omitted` (`onepager_view`) |
| R7 | ZF-09 (NUMBERS — the lead's model checks this): the headline counts the whole list and says "on one slide" while rows are left off | REPRODUCED on L2 ("164 activities on one slide", 17 left off) | `web/onepager.py:634-642`: lanes = `len(lay.lanes)` (DRAWN), milestones/activities = `view.items` (WHOLE); map-now p2 |
| R8 | extras make labels longer → more rows | PROXY (not D2's code): 4 extras → L1 Handoff 2 pages, L2 Handoff 2 pages at today's floors | q3.out `today(3.4) L1.xml inc='Handoff' extras=4 … K=2 pages=[(162, 3.4), (23, 10.5)]`, `L2.xml … K=2 pages=[(126, 3.4), (60, 5.0)]` |

## (b) THE DESIGN

### b.1 What P changes, in one paragraph
A NEW seam beside the old one: `build_deck` (Timeline) and `build_compare_deck` (Compare) return a `Deck` — `pages`, a tuple of
ordinary `Layout` / `CompareLayout` objects (no new field on `Layout`, `CompareLayout`, `Lane`, `Placed`), plus deck metadata. The
deck tries ONE page as today's step 1 does (the whole list with the whole legend) down to `DECK_FLOOR`, a 5.0-pt label (ruling 28
[PB-01]), the chips never yielding [PT-01]; when that holds, the deck is that one layout, BYTE-EQUAL to what `build_layout` returns
(526 of the 648 population cases). Where it does not — rows left off today, or a slide today drawn below 5.0 pt — the deck lays out
K ≥ 2 pages instead: nothing left off, ever, on the deck path. LODESTAR (studio, its exports, its record restore) moves to the
deck seam; POLARIS²'s One-Pager keeps the old seam unchanged (b.9). Painters keep their per-slide code: every page is a slide they
already paint; only the CONTAINERS learn K (the deck's K slides, the PDF's K pages, the studio's pager and print).

### b.2 How hard one page is tried — the floor (RULING 28; the old O-P1 is STRUCK [PB-01])
- THE RULE (CONTRACT ruling 28, the operator, verbatim "10.  B"): the text stops shrinking at a 5.0-pt label. On the deck path the
  one-page try is today's ladder from the top down to `DECK_FLOOR` = `FLOORS[0]` = (7.0, 5.0) and NO LOWER: `EMERGENCY` and the
  lower floors are never used on the deck path (the old seam keeps them for POLARIS²). [PT-01] The legend's chips NEVER yield on
  the deck path (LP4 flipped; 2.3's operator ruling 3; ruling 25's "a second slide first"): measured, every one of the 7 fitting
  population cases whose chips yield today is drawn at 3.4 pt, so they paginate under ruling 28 anyway and flipping LP4 moves no
  F2 case (`$B/scratch/P-revise/probe/r2.out`: `CHIPNOTE fitting cases … all 3.4`). So `legend_chips_note` / the chip note is never
  written on the deck path and d.2 / d.13 hold without an exception.
- WHAT IT MOVES (NUMBERS — the lead's model checks this): population 648: 37 leave rows off today; a further 85 fit only below
  5.0 pt (3.4 x28 + 3.46-4.11 x25 + 4.2 x13 + 4.6 x19) — all 122 paginate; 526 (Timeline 274, Compare 252) stay one page byte-equal
  (b3: `cases 648 left_off 37 label<5.0 122 both 37 fit-at-5.0-and-nothing-off 526`; r2: `F2 under ruling 28: 526 | twin at 3.4:
  611`). Real files: L1 Event/Handoff (185 tasks, one slide today at 3.4 pt) now paginates too (t2: `L1.xml Handoff … left_off=0 …
  label=3.40`); so does L2 Event/Critical Path (70 tasks at 4.60 pt) — r3 lists every Event mapping of both files with its size.
  The "Dense" / "Extremely dense" size sentences fire only when the row pitch is under `FLOORS[0][0]` = 7.0
  (`size_notes`, onepager.py L1952-1965), so on the deck path they never fire (ruling 28's own consequence).
- (kept for the record) the older default A (today's ladder to `EMERGENCY`, the chips yield):
- Is 2.3's 7-pt floor right against today's floors? Measured (ESTIMATES: a greedy by today's own capacity, lane breaks not
  modelled — q1.out / q3.out; NUMBERS — the lead's model checks this):

  | floor | L1 Handoff (185) | L2 Handoff (186) | L1/L2 Honeycutt (75/77) | L1/L2 CPF (71/70) | Plng Pkg, 90Day |
  |---|---|---|---|---|---|
  | today, 3.4 pt | 1 | 2 | 1 | 1 | 1 |
  | today, 3.4 pt, 4 extras (proxy) | 2 | 2 | 1 | 1 | 1 |
  | no EMERGENCY, 4.2 pt | 2 | 2 | 1 | 1 | 1 |
  | first floor, 5.0 pt | 3 | 3 | 1 | 1 / 2 | 1 |
  | 2.3's 7.0 pt | 4 | 5 | 2 | 2 | 1 |
  | 2.3's 7.0 pt, 4 extras (proxy) | 5 | 5 | 2 | 2 | 1 |

  So 2.3's floor (the operator's own 2.3 ruling 1, 2026-12-01) turns every real mapping above ~40-56 tasks into 2-5 pages and moves
  every slide drawn below 7 pt (2.3 measured 269 of 648 population slides; testimony). It is readable; it is not "one page". The
  product itself calls 3.4 pt "too small to read comfortably" (`size_notes`, map-now p2 L1 note). Hence the operator's question.
- RULING 28 IS THE TABLE'S "first floor, 5.0 pt" ROW: L1/L2 Event/Handoff about 3 pages, L2 CPF 2, the rest 1 (ESTIMATES, U5).
  `EMERGENCY` and the lower floors drop ON THE DECK PATH ONLY; the old seam keeps them (POLARIS²).

### b.3 How the deck splits into pages (Timeline; Compare in b.4)
UNITS, in DECK ORDER: the swimlanes in the order `scene()` meets them (first-seen over the items in sheet order, then a risk-only
swimlane), each swimlane's items (and its risks, packed as milestones, as today) in `pack`'s own sort order (`(drawn_dates, row)`).
- NEXT-FIT by swimlane (2.3 D3, reusable): a swimlane goes on the current page while the page, with it, still fits; one that does
  not fit the room left but fits an EMPTY page starts the next page; one TALLER than an empty page fills the room left with the
  LONGEST date-ordered PREFIX of its items that fits (bisection, as `capacity_prefix`), and the rest continues on the next page(s)
  (an empty page always takes at least one item; a non-empty page that cannot take one item ends).
- WHY A PREFIX: first-fit packing is ONLINE — an item's row depends only on the items before it — so a swimlane's first m items pack
  onto exactly the rows they hold in the whole swimlane's packing. CHECKED (q2.out): `A1 prefix-stability: checked 81 (lane, m,
  size) prefixes, differing 0`; red twin (every other item, not a prefix): `lanes whose rows differ 5 of 6`. So a split never
  re-shuffles what page 1 showed, and part 2 holds exactly the later-starting items (Compare: UNVERIFIED, Pa's first check).
- THE FIT PREDICATE is today's capacity trial generalised to a size: `emergency_gutter(lane_names, avail, rows_at)` asks "do these
  rows fit at `EMERGENCY` in some `GUTTERS` column"; Pa gives it `size: tuple[float, float] = EMERGENCY` (default = today, so
  `settle_capacity` is untouched). Cost CHECKED (q2.out): `scene(total) … 0.3 ms each`, `emergency_gutter … 1.6 ms each`, one whole
  over-full build `0.77s` (L2 Handoff).
- ONE SIZE PER DECK (2.3 D2 + ruling 7, reusable; LP1): K_min = the pages next-fit needs at `DECK_FLOOR` (= `FLOORS[0]`, b.2 [PB-01]); then the
  LARGEST pair of `DECK_LADDER` at which next-fit still needs only K_min pages — searched TOP-DOWN, first hit wins (2.3's A7 fell:
  the count is NOT monotone in the size, 6 of 179; testimony) and a trial is abandoned once it passes K_min pages.
  `DECK_LADDER` (new, `reports/onepager.py`) = `DECK_FLOOR` (= `FLOORS[0]`, (7.0, 5.0)), then `(L / LABEL_F, L)` for L = 5.5,
  6.0 … 14.0 — 19 pairs, read at call time (a test patches it) [PB-01: no pair below a 5.0-pt label]. Every page is drawn at that pair: the label FIXED at L, the row pitch filling
  each page (`fit_rows`' fill rule, so a light last page has taller rows, never a larger label). Pa adds `size=` to `fit_rows` /
  `frame_lanes` (`None` = today's ladder, untouched). `Deck.size` is DEFINED for K = 1 too [PB-10]: the one page's own
  `(row_h, label_pt)` (fit_rows' converged value, e.g. 5.37 pt), so d.6 reads one rule for every K.
- BUDGET (LP11, UNVERIFIED): ≤ 3 s for L2 Handoff with 4 extras on this machine (estimate from q2: 22 pairs × ~40 trials × ~2 ms ≈
  1.8 s + K draws ≈ 0.8 s). Pa measures and reports; over budget → coarser ladder (1-pt steps), lead's call.
- THE TIMESCALE IS THE SAME ON EVERY PAGE, by construction: `build_layout` computes `t0`, `t1` from the WHOLE list before any scene
  (L3437-3441) — CHECKED (q2.out): `A3 timescale whole-list 2017-12-01 2029-05-01 layout 2017-12-01 2029-05-01 EQUAL`. Each page
  therefore has the same months, years, data-date x.
- A SWIMLANE ON TWO PAGES: its later part(s) are drawn with the name `"<name> (continued)"` (the lane's drawn name: `Lane.name` and
  `lines` of that page — so `page_space_oracle`'s `lane_name_cut` holds as is; LP2). [PB-02] THE LEGEND CHIP OF THAT PAGE CARRIES
  THE SAME DRAWN NAME (marked): H's page oracle requires every chip to be a swimlane's name (`_string_faults`, `legend_lane_cut`),
  and a bare chip beside a marked `Lane.name` is red there — `$B/scratch/P-revise/probe/r1.py`: chip bare → `legend_lane_cut 1`;
  chip marked → no `legend_lane_cut` (the other faults it printed are the probe's own, it renamed without re-laying out). So the
  page oracle is NOT edited (it is D2b's in G2). The deck records which (`Deck.continued[k]`, `Deck.more[k]`: the lane positions on
  page k continued from / onto another page). [PT-02] THE MARK IS A DRAWING, NEVER DATA: everything that writes a lane as DATA
  (the .pptx item alt text, `pptx.py` L1452 Timeline / L1703 Compare — the only two, grep `lanes\[.*\]\.name` in src) writes the
  BARE name, taken by `Deck.continued[k]` (never by stripping the suffix: a real swimlane named "X (continued)" must survive);
  t7: with the mark the alt-text restore makes a NEW swimlane (`marked lanes read back : ['Flight Manifests (continued)']`).
- A SWIMLANE'S COLOUR is its DECK index on every page: each page's `Lane.index` and `Lane.color` are the deck order's, not the
  page's (`lodestar_slide.js:54-56` `laneHue` reads `ln.index % 6`; the chip `e.color % 6` (`:195`); `pptx.py:1431` / `pdf.py:830`
  read `lane.color`). So no painter changes for it. CHECKED (q4.out): the page oracle reads neither — `faults base 0 shifted
  index/color 0 same`; red twin `{'shape_outside_band': 52, 'lane_block_outside_band': 1}`.
- MILESTONES and RISKS are items of their swimlane: they ride with it (a risk is packed as a milestone today, `scene`).
- LINKS (LP5): a link whose two ends are on page k is drawn on page k (today's `_logic`, unchanged); a link whose ends are on
  different pages is drawn on NO page and named in each end's page's `link_notes` through `_logic`'s existing `absent` door with the
  reason `"is on slide m"` (today's `LEFT_OFF_TASKS_REASON` path, other words). No stub shapes on the slide face (2.3's D7/S2f: out).

### b.4 The Compare slide
The same algorithm over `CompareRow`s: a row (its ghost, its current shape, its arrow, its label, its slack run when D2 lands) is
ONE unit — never split. REMOVED rows and risks are units of their swimlane. The CHANGE SUMMARY box (LP6, NUMBERS — the lead's
model checks this): every part of a swimlane carries the box `_summary_box` computes today — the SWIMLANE's counts and change lines
(it already counts rows the slide does not draw: `SUMMARY_COUNTS_ALL[_TASKS]`), fitted to that part's band; where a short part's box
cannot hold its lines it ends `+N more in the change log` exactly as today. No change-log continuation slides (LP7: the Excel
export's Change log table is the complete record, as today's box already says).

### b.5 What every page carries
- Title: the same on every page. Subtitle: the deck's subtitle + `" · slide k of K"` when K ≥ 2 (LP3: in the subtitle string, so the
  five painters draw it unchanged; `fit_header` fits it per page); none when K = 1 (byte pin). [PT-03/PB-04] The subtitle's
  swimlane count (NUMBERS — the lead's model checks this) is the DECK's distinct swimlanes (bare names, `_lane_key`), never the
  lanes one page draws: `web/onepager.py::_onepager_layout` gives `subtitle_for(doc, len(lay.lanes))` a first build's DRAWN lanes —
  t3 `L2 Handoff lanes in view: 6 drawn lanes: 5`, and t2's subtitle says "5 swimlanes"; b4: 18 of 18 over-full population cases
  state fewer swimlanes than the list has. The deck seam computes the count once and gives it to every page's subtitle.
- Timescale, months, years, data-date line and caption: identical on every page (b.3).
- Legend: THE PAGE'S OWN (2.3 rulings 5/11, reusable): `scene()` of the page's items decides its entries — activity, milestone,
  `done` when a page item is done, data date, the risk kinds present, the link entry when the page draws a link, ONE CHIP PER
  SWIMLANE ON THE PAGE (always kept on a K ≥ 2 deck: LP4), and D2's `progress` / `slack` entries when a page item carries a
  `progress_x` / a slack run (D2a's one computation, per page for free since it is `scene()`'s).
- Marking, source line (LAW 1 — the lead's model checks this): every page of every export carries what one slide carries today
  (the marking strips, the source line) — Px's test, per page.
- THE HEADLINE (studio, NUMBERS — the lead's model checks this; ZF-09's fix for LODESTAR): `"{L} swimlanes, {M} milestones and {A}
  activities on {one slide | K slides} — {span}."` with L = the deck's distinct swimlanes (not page 1's), M + A = every item of the
  view — which, on the deck path, IS every item drawn (nothing is left off); a RISK is not a milestone here [PT-04]: it is drawn as
  one (`kind == "risk"`), the headline counts view items only (t6: 27 of 27 fitting risk cases differ when risks are counted).
  Pa adds `slides: int = 1` AND `lanes: int | None = None` [PB-04] to `web/onepager.py::slide_sentences` (defaults → today's words,
  POLARIS² unchanged); Pb passes K and the deck's lane count.
- [PT-13] Three more sentences say "the same slide" / "one slide" and are false at K ≥ 2: `slide_sentences`' "⤓ POWERPOINT exports
  the same slide" (web/onepager.py L657 — Pa: at `slides >= 2` "exports the K slides"), the studio's "POWERPOINT hands back the same
  slide" (lodestar_studio.py L2654) and "ONE SLIDE · ONE POWERPOINT" (L817) — Pb's item 5 names both.
  ("1 milestones" — map-now F2 — is NOT fixed here: a words finding for the lead.)

### b.6 The browser view (LODESTAR studio; LP9)
- The stage shows ONE page at a time (the 16:9 box, `.ls-slidebox`, unchanged), with a pager under it when K ≥ 2: `◀ Slide k of K ▶`
  (two buttons, `aria-label` "Previous slide" / "Next slide", the count `aria-live="polite"`); hidden when K = 1 (no DOM change then).
- Keys: ← / → and PageUp / PageDown move between pages when focus is not in a field (the global keydown already returns while
  typing, `lodestar_studio.js:589-607`) and in full screen (which shows the current page; Esc closes as today).
- Link picking (`linkable`) works on the page shown; a picked item on another page is reached by the pager.
- Print = EVERY page, one per sheet, landscape, each with its marks (LAW 1 — the lead's model checks this): a print container holds
  K SVGs with `break-after: page`; today's "the document is one page tall" (`lodestar_studio.css` print block) becomes "K pages".
  [PB-03] Today's print CSS takes the frame out of the flow (`.ls-root{position:fixed;inset:0;overflow:hidden}`, the zone fixed —
  lodestar_studio.css L484-498), so K page boxes INSIDE it print as ONE sheet while the DOM still shows all K (P-build b2_print:
  `pdf pages 1`, DOM boxes all 3; the normal-flow twin `pdf pages 3`). `#lsPrintPages` is in the NORMAL flow when K ≥ 2 and the
  check COUNTS the sheets `page.pdf()` gives (Letter and A4 == K; `_pdf_pages` of test_lodestar_studio_browser.py), not the DOM.
  The K = 1 one-sheet pins stay as they are.
- [PB-17] The pager is CREATED by the script only when K ≥ 2 (no hidden pager in the page's HTML: the K = 1 DOM and its hygiene
  censuses stay byte-equal).
- [PT-06] The studio's link notices (`_link_notices(…, lay.link_notes)`, lodestar_studio.py L469 / L586) read the DECK's links:
  `deck_link_notes(deck)` (each note once, page order), never one page's.
- `/api/state` (LP8): `"layout"` stays and is PAGE 1 (every existing consumer and test reads it unchanged); NEW `"pages"`: the K
  page layouts (page 1 included) and `"continued"` / `"more"`; `/api/preview` the same.
- [PT-05] THE NOTES: the studio's "Read with an assumption" and every export read `deck_notes(deck)` — the pages' notes once each,
  in page order — never one page's. No page's notes on the deck path carry "left off", "to fit one slide" or "two one-pagers"
  (d.17). A note judged against "the items" (the far-risk note) is judged against the WHOLE deck's items, as the timescale is
  (UNVERIFIED until Pa reads `draw`'s far-risk test).
- The studio's notices: "Tasks left off the slide — N" never appears on the deck path (no page leaves anything off); "Left out" (real
  reasons) is unchanged.

### b.7 The exports
- PowerPoint: K slides, each painted by today's per-slide code (`_Slide` …) with the marking and source; `slides/slideN.xml`, K
  `sldId`, content types and rels per slide. The `LODESTAR slide:` settings alt text on slide 1 (pptx_read reads the FIRST, `pptx_read.py:197-206`),
  each `LODESTAR item:` alt text on the one slide that draws the item (pptx_read gathers them over every slide in order) WITH THE
  BARE SWIMLANE NAME [PT-02]; the session part once. Speaker notes: a slide's cross-page links (LP5), else none; never a left-off
  list, never a chip note on the deck path [PT-01].
- PDF: K pages of 960 x 540 (the page tree `/Kids`, `/Count`, `pdf.py` L655-680); the annex pages (`_annex`, today's left-off door)
  carry only the cross-page link notes when there are any; the record attachment once.
- Excel: UNCHANGED tables. LODESTAR's route calls `deck_workbook` / `compare_deck_workbook` (`server.py`'s xlsx routes): the same
  tables, its Notes table without the left-off sentence (`_left_off_notes` of the old seam would name rows the deck DOES draw) and
  nothing new; a list that fits one page exports byte-identically (pin). [PT-06] Its "Logic links" table (`_with_links(ts, links,
  lay.links, lay.link_notes)`, onepager_actions.py L1230 / L1264) reads `deck_links(deck)` and `deck_link_notes(deck)` — from page 1
  alone a link drawn on page 2 would read "no", from every page a cross-page link's note would come twice.
- Restore: a K-slide deck restores the same session (its record), and re-lays the same deck (pages are an outcome — b.8).

### b.8 The record — NOTHING new
Pages are an outcome of the data and the settings: the record already holds every input of the deck (items, the selected extras,
title, window, data date, marking, links, risks; map-now §6), and the floors are code. `reports/session_payload.py` and
`test_record_2_2.py` do not move (CHECKED: `grep -c "left_off\|page_size\|slides" src/schedule_forensics/reports/session_payload.py`
→ `0`; `test_record_2_2.py` on H → `22 passed in 2.47s`). 2.3's format 3 is OBSOLETE (ruling 9). (D2a-r2 adds the Stop cell — its
own change, not P's.)

### b.9 POLARIS²'s One-Pager (OPERATOR O-P2; default: unchanged)
Evidence: POLARIS²'s page and exports run the SAME layout through `web/onepager.py::onepager_layout` and
`web/onepager_actions.onepager_pptx/pdf` (map-now §9; `app.py:4378`), so today it leaves rows off by name too (the 37 population
cases ARE POLARIS² sessions). The requirement's "request fields" are LODESTAR's schedule selections; POLARIS is FROZEN. DEFAULT:
POLARIS² keeps the old seam byte-for-byte — its page, its two JS painters, its exports, its left-off path and its ZF-09 headline
(recorded as an open item for when POLARIS is unfrozen). [PB-18] Ruling 27 ("an Excel list that does not fit one slide also goes
to more slides"; the lead's gloss "ends for every document") was asked about LODESTAR's lists ("what 2.4 does today"); the contract's
G11 says POLARIS²'s two One-Pager pages keep drawing the same slide; the operator froze POLARIS. So POLARIS² stays as it is until the
operator says otherwise — asked once more, plainly (REVISION-P, question 1). Cost: the old seam and the left-off path live on beside the deck; the
deck's one-page case IS the old seam's answer (b.1), so the two cannot drift silently (f, pin F2). POLARIS²'s JS painters are not
touched by P.

### b.10 Stage D2's fields on pages
D2a's fields are per item (`progress`, `progress_x`, `slack`, `stop`, the extras folded into `label`), so a page carries them as a
slide does. Its legend entries come from `scene()` — per page. Its "extras make labels longer" is exactly what P absorbs: P is the
answer to D2-PLAN b.8 ("past EMERGENCY the last rows are left off by name, as today") on the deck path. D2's per-slide painting
(span, mark, run, legend kinds) lands before P's containers (c), so no painter is reworked twice.

### b.11 What a "left out" list holds after P
On the deck path: ONLY real reasons — the schedule's `LEFT_OUT_REASONS` (named as today, "Left out of the one-pager"), the date
window's omitted tasks (named as today). Every page's `left_off` is `[]`; `LEFT_OFF_REASON` / `LEFT_OFF_TASKS_REASON`,
`left_off_subtitle`, `left_off_note`, `legend_chips_note` are never written on the deck path (they stay in the code for POLARIS²).
[PT-14] A link drawn to a task that is since left out still prints the end's STORED label in the link notes and the Excel links
table (`reports/onepager_links.py` L425 `names.get(ln.pred) or ln.pred_label`): today's behaviour, the analyst's own link, not P's —
the common brief's LAW 1 line is scoped to say so, so no P test is written to a wording H itself fails.

### b.12 The names P fixes (other sub-stages build on them)
`reports/onepager.py`: `Deck` (frozen: `pages: tuple[Any, ...]`, `size: tuple[float, float]` (row pitch floor, label), `continued:
tuple[tuple[int, ...], ...]`, `more: tuple[tuple[int, ...], ...]`), `DECK_LADDER`, `CONTINUED = " (continued)"`,
`slide_of(k, n) -> str` (`" · slide k of n"`), `DECK_FLOOR` (= `FLOORS[0]`, read at call time) [PB-01], `deck_links(deck)`,
`deck_link_notes(deck)`, `deck_notes(deck)` [PT-05/PT-06], `deck_lanes(deck) -> int` (distinct bare swimlanes, risk-only ones
included) [PT-03], `build_deck(…same parameters as build_layout…) -> Deck`, `deck_json(deck) -> str`
(`{"pages": [layout_json dicts], "size": …, "continued": …, "more": …}`), `ON_SLIDE_REASON = "is on slide {m}"`;
`reports/onepager_compare.py`: `build_compare_deck(…) -> Deck`, `compare_deck_json`; `web/onepager.py`: `onepager_deck(st, today,
prepared=None) -> Deck | None` (its OWN `cached_layout` page slot, `"onepager-deck"` — one entry per slot, so sharing
`onepager_layout`'s would evict it [PB-11]), `slide_sentences(…, slides=1, lanes=None)` [PB-04]; `web/onepager_compare.py`:
`onepager_compare_deck(st, today,
prepared=None) -> Deck | None`; `reports/pptx.py`: `render_onepager_deck_pptx(deck, …)`, `render_onepager_compare_deck_pptx`;
`reports/pdf.py`: `render_onepager_deck_pdf`, `render_onepager_compare_deck_pdf`; `web/onepager_actions.py`: `deck_pptx`,
`deck_pdf`, `compare_deck_pptx`, `compare_deck_pdf`, `deck_workbook`, `compare_deck_workbook` (same signatures as `onepager_pptx`,
`onepager_workbook`, … — LODESTAR's routes call them; POLARIS²'s keep the old ones); studio: ids `lsPager`, `lsPagePrev`,
`lsPageNext`, `lsPageOf`, `lsPrintPages`; CSS classes `ls-pager`, `ls-print-page`; `/api/state` keys `pages`, `continued`, `more`.

## (c) The sub-stages, their OWNED files, the order beside D2

| id | one line | OWNS | after | group |
|---|---|---|---|---|
| P0 | the instruments: the deck oracle (rules d.1-d.17), hand-built twin decks, the deck population (the 648 sessions + 2.3's 49 deck cases + a schedule family with extras), skip lines "deleted by Pa" | NEW `tests/reports/deck_oracle.py`, NEW `tests/reports/deck_population.py`, NEW `tests/reports/test_onepager_deck.py` | H | G1 (beside D2a) |
| Pa | the layout's pages: `Deck`, `build_deck`, `build_compare_deck`, `DECK_LADDER`, `size=` on the trial/frame, the seams, the headline's `slides=` | `reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager.py`, `web/onepager_compare.py`; `tests/reports/test_onepager_deck.py` (its skip lines only), NEW `tests/reports/test_onepager_deck_layout.py` | D2a, P0 | G2 (beside D2b, D2t, D2c) |
| Px | the exports' pages: K slides, K pages, restore of a K-slide deck, the four deck actions, the server's export routes | `reports/pptx.py`, `reports/pdf.py`, `reports/pptx_read.py`, `web/onepager_actions.py`, `lodestar/server.py` (the .pptx/.pdf/.xlsx export routes; Pb takes the file in G4); NEW `tests/reports/test_onepager_deck_exports.py` | D2c, Pa | G3 (beside D2p) |
| Pb | the studio's pages: models on the deck, pager, keys, full screen, print every page, `/api/state` `pages`, `/api/preview` | `web/lodestar_studio.py`, `web/static/lodestar_studio.js`, `web/static/lodestar_studio.css`, `lodestar/server.py` (`/api/preview`, `/api/state`); NEW `tests/lodestar/test_lodestar_deck_studio.py`, NEW `tests/lodestar/test_lodestar_deck_browser.py` | D2p, Px | G4 (alone) |
| Pe | the deck render judge (LODESTAR painter per page vs .pptx vs .pdf of the same deck), LAW 1 per page, the real-file look | NEW `tests/reports/test_onepager_deck_render.py`, NEW `tests/lodestar/test_lodestar_deck_page.py` | Pb | G5 (beside D2e) |

ORDER (proposed): G1 {D2a, P0} → G2 {D2b, D2t, D2c, Pa} → G3 {D2p, Px} → G4 {Pb} → G5 {D2e, Pe}. D2's own order is kept (D2a →
{D2b, D2t, D2c} → D2p → D2e); P adds one member to G1, G2, G3, G5 and one group (G4). D2e MOVES to the end beside Pe (it owns
`web/lodestar_studio.py`, which Pb needs in G4; D2e's single line and its render judge then see the deck, and the archive is rebuilt
ONCE at the end — the lead still rebuilds at each carry-in for the regression set).
Shared-file check (each brief's OWNS against its group's): G1 — D2a-r2 owns `onepager.py`, `onepager_compare.py`, `schedule_slack.py`,
`web/onepager.py`, `web/lodestar_schedule.py`, `session_payload.py`, and five test files; P0 owns three NEW test files: none shared.
G2 — D2b: `page_space_oracle.py`, `page_space_painters.py`, `page_space_population.py`, `test_onepager_page_space.py`, NEW
`test_onepager_progress_oracle.py`; D2t: two CSS, `test_onepager_bar_ink.py`; D2c: `pptx.py`, `pdf.py`, `test_onepager_painters.py`,
NEW `test_onepager_progress_exports.py`; Pa: the four src files above + two tests: none shared (P0 deliberately does NOT edit
`page_space_population.py` or the page oracle: it imports them read-only, so D2b owns them alone in G2). G3 — D2p: three JS, two CSS
(`lodestar_studio.css`, `app.css`), four browser tests; Px: `pptx.py`, `pdf.py` (D2c's in G2 — G3 is after), `pptx_read.py`,
`onepager_actions.py`, `server.py`, one NEW test: none shared. G4 — Pb alone. G5 — D2e: `lodestar_studio.py`,
`test_onepager_painters_render.py`, NEW `test_lodestar_progress_page.py`, the archive; Pe: two NEW tests: none shared.
NO PAINTER REWORKED TWICE: D2 changes what a slide's ITEMS and LEGEND draw (inside `_Slide`, the JS item and legend code); P changes
only the CONTAINERS (`_package`, `render_*`'s loop, `pdf`'s page tree, the studio's stage/print) — and P's container work comes
after D2's per-slide work on the same files (D2c G2 → Px G3; D2p G3 → Pb G4).
WHY NOT P FIRST: Pa's `onepager.py` refactor and D2a's `scene/pack/draw` edits are the same lines; D2a is planned, revised (L6) and
next — P after it means one merge direction. WHY P0 IN G1: it is tests only, imports read-only, and gives Pa its red-first tests.
ADDED BY THE REVISION:
- [PB-05] `tests/lodestar/test_lodestar_schedule_words.py::test_a_schedule_slide_that_leaves_tasks_off_names_them_by_unique_id`
  (L1562) pins the left-off names on `/api/state`, the .pptx notes, the PDF and the .xlsx through LODESTAR's server: it goes red
  when Px switches the export routes (G3) and again when Pb switches the studio (G4). OWNERS: Px owns that file in G3 and re-pins
  its EXPORT half (an over-full schedule exports K slides, no left-off names), red first; Pb owns it in G4 and re-pins its
  `/api/state` half. The same for every LODESTAR test the grep `left_off` in tests/lodestar names (`surface_uid`, `schedule_card`,
  `change_log_complete`, `schedule_page`): each brief runs that grep and lists what moves.
- [PB-06] THE REGRESSION SET gains the 11 non-browser `tests/web/test_onepager*.py` (16 files, 5 with a browser) from G2 on (Pa and
  Px edit modules POLARIS²'s One-Pager imports); the 5 browser files once at G5.
- [PT-07] `test_record_2_2.py` calls the OLD actions only (grep `deck_pptx|deck_pdf|deck_workbook|/export/` → `0`; server.py calls
  the old actions 6 times today): after Px it cannot see LODESTAR's routes. Px's F3 test imports its `_export_session` read-only and
  asserts the deck actions' bytes AND the routes' bytes == `EXPORTS_2_4_0` (red twin: a deck action that adds a notes part).
- [PT-02] Px OWNS two lines of `_Slide`'s item code (pptx.py L1452 and L1703: the alt text's `lane=`) — the one exception to "the
  containers only"; D2c's per-slide work is carried in by then (G2 → G3).
- [PB-09] D2b's schedule cases come in a NEW `page_space_population.schedule_cases()`, not appended: P0's `deck_cases()` takes them
  too (`getattr(pop, "schedule_cases", None)`; absent at G1 → none), so they do not silently stay out.
- [PB-14] D2e's brief still names G4 and its head: RE-BRIEF it for G5 (its files cross Pb's: `lodestar_studio.py`).
- [PB-15] The archive is binary: a carry-in needs `git diff --binary`, or (better) the lead rebuilds `LODESTAR.pyz` and runs
  `--check`. [PB-16] About 1366 s per regression set (S9-lead) and ~55 s per population pass: ~2.5 h of sets over five groups
  (testimony, not re-run here); P0 and Pa's population tests share ONE module cache.
- [PB-18] plan10 (session 8's "combined plan", launched in its own container) DUPLICATES this stage: the lead says which plan goes
  on before any P builder starts (S9-lead L58).

## (d) THE ORACLE (P0; tests only; typed from this plan, never importing the layout)
`tests/reports/deck_oracle.py::judge(deck, expect) -> list[DeckFault]` over a deck as `deck_json` gives it (a dict) or the object.
Per page it calls `page_space_oracle.faults(page)` (H's rules, unchanged: nothing off-slide, nothing on anything else, …) with an
`Expect` of that page's items — [PB-02] each item's swimlane written as THAT PAGE DRAWS IT (`"<name> (continued)"` on a later
part), and `Expect.lanes` the page's drawn names: with the bare name the oracle reports the item missing (P-build b1: `item_missing:
2`). Deck rules (kind — what it fails):

| # | kind | rule | mutant (twin deck, red BY NAME) |
|---|---|---|---|
| d.1 | `page_fault` | every page: `page_space_oracle.faults(page) == []` | a label pushed past x = 960 on page 2 |
| d.2 | `left_off_on_deck` | every page's `left_off == []` and no page's notes/subtitle/`legend_note` carry "left off" — no exception: the chips never yield on the deck path [PT-01] | page 1 with one name in `left_off`; a chip note on page 1 |
| d.3 | `task_twice` | an item key (Compare: a row's key; risks by key) on more than one page | page 2 repeats one item of page 1 |
| d.4 | `task_missing` | every expected task (from the CASE's own rows — never the product's read-back) is on exactly one page; the union of pages = the expected set (and nothing else: `task_unknown`) | drop one item from page 2 |
| d.5 | `timescale_differs` | `t0`, `t1`, `months`, `years`, `today_x` identical on every page | page 2's `t1` one month later |
| d.6 | `size_differs` | `label_pt` identical on every page and equal to `deck.size[1]` (LP1) | page 2 at a larger label |
| d.7 | `page_mark` | K ≥ 2: page k's subtitle ends `" · slide k of K"`; K = 1: no such text; `len(pages) == K` | page 2 says "slide 1 of 2" |
| d.8 | `continued_mark` | a swimlane on several pages: unmarked on its first page, `"<name> (continued)"` on every later one, listed in `deck.continued` / `deck.more` | the mark missing on page 2 |
| d.9 | `split_order` | a split swimlane's parts are consecutive runs of its date order (every item of part i sorts before every item of part i+1 by `(start, finish)`), in page order | swap one item between the parts |
| d.10 | `lane_order` | swimlanes appear in deck order across pages (first-seen in the sheet); a page never starts a swimlane before finishing the one before it | page 2 holds lane 3 and page 3 lane 2 |
| d.11 | `room_left` | NOT TIGHT. The drawn pitch FILLS each page (`fit_rows`), so free height is measured at the deck's FLOOR pitch `deck.size[0]`: `need(page) = Σ lane.rows × size[0] + n × 2·LANE_PAD + (n − 1)·LANE_GAP`, `room(page) = legend_y0 − CAPTION_ZONE − LANES_Y0`. At a boundary where page k+1 STARTS a swimlane drawn WHOLE there, `room(k) − need(k) < its rows × size[0] + 2·LANE_PAD + LANE_GAP` must hold. Other boundaries (a continued part) are not judged. ADVISORY on the population until Pa shows it holds there (a gutter chosen per page can shift a lane's rows); FAILING on the twins | page 1 with half its height free |
| d.12 | `one_page_not_tried` | [PB-01] K = 1 EXACTLY where the case's old-seam layout (`build` of `page_space_population`) leaves nothing off AND draws its label at ≥ 5.0 pt (`DECK_FLOOR[1]`, read by name) AND writes no chip note — and then `pages[0]` equals the old layout (`layout_json` equal); K ≥ 2 everywhere else (526 K = 1 / 122 K ≥ 2 on the 648 at H — NUMBERS — the lead's model checks this) | a fitting case split in 2; a 3.4-pt case left on one page |
| d.13 | `legend_not_page` | the legend's chips = exactly the page's swimlanes, each chip = that swimlane's DRAWN name on the page (marked on a later part [PB-02]) in the deck colour, on every page (the chips never yield [PT-01]); `done`/`progress`/`slack`/risk entries present iff a page item needs them; a swimlane's colour/index equal on every page | a chip of a swimlane not on the page; a bare chip beside a marked lane; colour differs on page 2 |
| d.14 | `field_not_shown` — LAW 1 — the lead's model checks this | every drawn task whose case selected extras shows, in its label, `" · <label> <value>"` for every selected field with a value, in selection order; EXEMPT [PB-08]: a Compare REMOVED row, a duplicate's prior copy and a risk (they carry none — D2-PLAN b.4, LEAD Q4); NO text of any page holds a sentinel value put in an UNSELECTED field | one item's label without its extras; a sentinel of an unselected field in a label; extras on a REMOVED row |
| d.15 | `link_wrong` | a link with both ends on one page is drawn there; a link across pages is drawn on NO page and named in each end's page's `link_notes` with "is on slide m" (m = the other end's page) | a cross-page link drawn on page 1 |
| d.16 | `headline_count` — NUMBERS — the lead's model checks this | the headline's AND the subtitle's [PT-03/PB-04] swimlanes / milestones / activities = the counts over the union of pages, counting `kind == "item"` only (a risk is drawn as a milestone and is NOT one [PT-04]) and the swimlanes as distinct BARE names (a risk-only swimlane counted, as `len(lay.lanes)` is today); "on one slide" iff K = 1, else "on K slides" | headline says one slide on a K=2 deck; a subtitle with page 1's lanes; a twin with a risk counted as a milestone |
| d.17 | `deck_words` [PT-05/PT-13] | no page's notes or subtitle on the deck path carry "to fit one slide", "two one-pagers" or "left off"; `deck_notes(deck)` holds each page note once | a page 2 note "to fit one slide"; a note twice in `deck_notes` |

P0 builds each rule red first on a hand-built TWIN DECK (two pages, plain dicts in `deck_json`'s shape) and its clean twin; each
mutant above is a one-line edit of the clean twin, red BY NAME. The population tests (648 sessions through `onepager_deck` /
`onepager_compare_deck`, 2.3's 49 deck cases, the schedule family) stand behind ONE skip line each ("deleted by Pa when the deck
seam exists"); a test asserts those skip lines are the only switches (2.3's idea, kept).

## (e) QC-3 — every load-bearing assumption of THIS plan, attacked

| # | assumption | check (executed unless READ) | result |
|---|---|---|---|
| E1 | 2.3 built no product code: P is a fresh build "on top" (ruling 9) | `git diff --stat 88fd0cf8 origin/claude/lodestar-app-updates-q4xos3 -- src \| wc -l` | `0` — SURVIVED |
| E2 | the timescale is the whole list's, so pages share it | q2: `plot_window` over all items vs the over-full layout | `EQUAL` (2017-12-01 … 2029-05-01) — SURVIVED |
| E3 | a swimlane split at a date-ordered PREFIX keeps page 1's rows (first-fit is online) | q2: 81 prefixes × 3 sizes; red twin non-prefix | `differing 0`; twin `5 of 6` differ — SURVIVED (Timeline). Compare: UNVERIFIED → Pa's first test |
| E4 | the fit trial is cheap enough to search sizes | q2 | `scene 0.3 ms`, `emergency_gutter 1.6 ms`, over-full build `0.77s` — SURVIVED as an estimate; the deck's total time UNVERIFIED (Pa, budget LP11) |
| E5 | today's floors keep almost every real mapping on one page | q1 | only L2 Handoff paginates (2 pages) without extras — SURVIVED (estimate) — MOOT [PB-01]: ruling 28 replaces today's floors on the deck path; at 5.0 pt L1 Handoff, L2 Handoff and L2 Critical Path paginate (r3) |
| E6 | 2.3's 7-pt floor is far from "one page" on real files | q1, q3 | Handoff 4-5 pages, Honeycutt/CPF 2 — SURVIVED (estimate: lane breaks not modelled) |
| E7 | a page with DECK-wide `Lane.index`/`color` is judged as before | q4 + red twin | `same`; twin faults `shape_outside_band 52` — SURVIVED |
| E8 | painters take a lane's hue from `index` (LODESTAR) / `color` (exports), never its position | READ `lodestar_slide.js:54-56,195`; `pptx.py:1431,1449`; `pdf.py:830,1097` | SURVIVED (READ; Pe renders it) |
| E9 | a K-slide .pptx restores through today's reader | READ `pptx_read.py:197-206`: alt text over EVERY slide in order, settings from the FIRST | SURVIVED (READ; Px's red-first test) |
| E10 | `test_record_2_2` stays green: its sessions fit one page | ran on H; map-now p4: both fit at 14 pt | `22 passed in 2.47s` — SURVIVED |
| E11 | the record needs nothing new | grep `session_payload.py` | `0` hits for `left_off/page_size/slides` — SURVIVED |
| E12 | POLARIS² and LODESTAR share the export actions (so P must add deck actions, not change the old ones) | READ `onepager_actions.py:1060-1200`, `server.py:919/923`, `app.py:4378` | SURVIVED — the plan's design (b.9, Px) follows from it |
| E13 | the headline mixes drawn lanes with whole-list counts (ZF-09's shape) | READ `web/onepager.py:634-642`; map-now p2 | SURVIVED |
| E14 | adding a field to `Lane`/`Layout` would move POLARIS²'s JSON | READ `layout_json` = `asdict` (D2-PLAN b.9) | SURVIVED → the design puts deck metadata on `Deck`, none on `Layout` |
| E15 | the "(continued)" mark in the drawn lines would trip the oracle unless it is the lane's NAME | READ `page_space_oracle._lane_faults`: `segmentation(name, lines)` | SURVIVED → `Lane.name` of a continued part carries the mark (b.3) |
| E16 | the CHANGE SUMMARY box may drop lines (`+N more in the change log`) — the change log is not "a field on a task" | READ `onepager_compare.py:2310-2400` | SURVIVED → LP6/LP7 |
| E17 | a fitting deck = the old layout byte for byte | NOT testable before Pa (no seam) | UNVERIFIED → Pa's pin F2 (red twin: a patched `build_deck` that always re-lays) |
| E18 | `size=` can be added to `fit_rows` / `frame_lanes` / `emergency_gutter` without moving the default path | READ: `fit_rows` loops `(*FLOORS, EMERGENCY)`, `emergency_gutter` hard-codes `EMERGENCY` | PLAUSIBLE; UNVERIFIED until Pa's pins (648 digest, date runs) hold |

What fell: nothing of the plan's premises fell; two DESIGN choices were forced by checks — E14 (deck metadata off `Layout`) and E15
(the mark in `Lane.name`, not only in `lines`).

## (f) Byte pins
MUST NOT MOVE (red = STOP):
- F1 `tests/reports/test_record_2_2.py` whole (Excel world: record, settings key order, six export digests `EXPORTS_2_4_0`).
- F2 a list that fits one page AT THE READABLE SIZE [PB-01]: for every population case whose old-seam layout has `left_off == []`
  AND `label_pt >= 5.0` AND no chip note — 526 of 648 at H (Timeline 274, Compare 252; b3 / r2; NOT 611: ruling 28 moves the 85
  that fit only below 5.0 pt, the 7 chip-note cases among them [PT-01]) — `deck_json(onepager_deck(st))` has ONE page whose
  `layout_json` == `layout_json(onepager_layout(st))`. NUMBERS — the lead's model checks this. Red twin: a scratch copy where
  `build_deck` always paginates past the first floor.
- F3 a schedule that fits one page at ≥ 5.0 pt (the schedule family's fitting members; the real-file probe on L1 Event/Plng Pkg,
  46 tasks at 6.02 pt, with L1 Event/Honeycutt (75 tasks at EXACTLY 5.00 pt) as the boundary case — NOT L1 Event/Handoff any more:
  it fits today only at 3.4 pt, so under ruling 28 it paginates [PT-11/PB-01]; r3: `L1.xml include='Plng Pkg (Flag2)' items=46
  left_off=0 label=6.02`, `… 'Honeycutt (Flag3)' items=75 left_off=0 label=5.00`; D2a's Stop/extras may tip the boundary case —
  re-measure after G1): the same
  equality, and the deck's .pptx / .pdf bytes == the old actions' bytes (`onepager_pptx` vs `deck_pptx`, same session, same fixed
  `prepared`; the old .pptx / .pdf are deterministic — t2: `pptx deterministic … equal=True`, `pdf … equal=True` [PT-11]). And
  [PT-07] the deck actions' AND LODESTAR's routes' bytes for `test_record_2_2`'s own sessions == `EXPORTS_2_4_0`.
- F4 every old-seam pin stays: `test_onepager_date_runs.py`'s 648-layout digest (strip rules D2a's), `test_onepager_window.py`,
  `test_onepager_page_space.py` (old seam, whole population), POLARIS²'s page and browser tests.
MOVE ON PURPOSE (by name, with the reason "nothing is left off on LODESTAR's deck path"): LODESTAR's over-full slides — the studio
model, `/api/state` (new keys), its exports for an over-full list (K slides / pages, no left-off notes, no annex of names), the
studio's left-off notice (gone), the headline ("on K slides"). Pa/Px/Pb list each test they re-pin, red before the re-pin.

## (g) UNVERIFIED (carried into the briefs)
- U1 the Compare pack is prefix-stable like the Timeline's (E3) — SETTLED [PT-12/PB-12]: t5 `U1 compare prefix-stability: checked
  81, differing 0` (red twin `5 of 6`), b5 on the population `checked 1484 differing 0`. Pa keeps it as its first test.
- U2 the deck's time on L2 Handoff with 4 extras ≤ 3 s (E4) — Pa measures.
- U3 a fitting deck equals the old layout byte for byte (E17) — Pa's pin F2.
- U4 `size=` leaves the default path unmoved (E18) — Pa.
- U5 the page counts in b.2's table (the 5.0-pt row is now the rule) are ESTIMATES (greedy by today's capacity, lane breaks and the one-size search not modelled; the
  extras form is a proxy, not D2a's `extras_text`) — Pa re-measures with the real deck after D2a.
- U6 the marking strips and the source line on every exported page and every printed page (LAW 1) — Px, Pb, Pe.
- U7 that a reader of the studio finds the pager (the operator's look; Pe's renders).
- U8 the "400 / 285 / 115" of ZF-09 was not reproduced with the probes' mappings (map-now) — the deck path makes the headline count
  everything drawn whatever the mapping; the lead's Fable turn checks the NUMBERS.
- U9 MS Project's own pagination of a Gantt print (if the operator compares) — not a reference here; nothing settles it in this tree.

## (h) Questions

FOR THE LEAD (each with the default the briefs build to):
- LP1 one label size for the whole deck (2.3 D2) — DEFAULT yes.
- LP2 a continued swimlane's drawn name is `"<name> (continued)"` (`Lane.name` on that page) — DEFAULT yes; REVISED [PB-02/PT-02]:
  the chip on that page carries the same marked name (H's page oracle unedited), and every DATA write of the lane (the .pptx alt
  text) carries the bare name by `Deck.continued` — DEFAULT yes.
- LP3 "slide k of K" goes at the end of the subtitle — DEFAULT yes.
- LP4 REVISED [PT-01]: the legend's chips NEVER yield on the deck path (2.3's operator ruling 3; ruling 25's order) — DEFAULT yes.
  Measured cost: none — the 7 fitting cases whose chips yield today are all at 3.4 pt and paginate under ruling 28 anyway (r2).
- LP5 cross-page links: named in each end's page's link notes ("is on slide m"), the slide's speaker notes and the PDF annex; no
  stubs on the face — DEFAULT yes.
- LP6 every part of a split swimlane carries the swimlane's CHANGE SUMMARY box — DEFAULT yes (NUMBERS: the counts are the
  swimlane's, as today).
- LP7 no change-log continuation slides — DEFAULT out of 2.5.0.
- LP8 `/api/state`: `"layout"` = page 1, NEW `"pages"` = all K — DEFAULT yes.
- LP9 the studio shows one page at a time with a pager; print prints every page — DEFAULT yes.
- LP10 POLARIS² keeps the old seam (if O-P2 = A) — DEFAULT yes.
- LP11 the deck's time budget 3 s on L2 Handoff with 4 extras — DEFAULT yes; over it, a 1-pt ladder.
- LP12 D2e moves to the last group beside Pe — DEFAULT yes (re-brief D2e [PB-14]).
- LP13 [PB-01] `DECK_FLOOR` = `FLOORS[0]` = (7.0, 5.0) is ruling 28's "5.0 pt" — DEFAULT yes (NUMBERS — the lead's model checks
  this: the ladder's pair whose label is exactly 5.0; L1 Honeycutt sits ON it at 5.00).
- LP14 [PB-05] `test_lodestar_schedule_words.py` owned by Px in G3 (export half), by Pb in G4 (`/api/state` half) — DEFAULT yes.
- LP15 [PB-18] which plan goes on: this one (P) or session 8's plan10 — DEFAULT P (it is measured against H and attacked twice);
  plan10's own findings read for anything P lacks before P0 starts.

FOR THE OPERATOR: see `$B/planP/REVISION-P.md` "WHAT THE OPERATOR MUST ANSWER" (O-P1 is STRUCK: ruling 28 answered it [PB-01];
O-P2 and O-P3 are re-worded there).

## Findings for the lead (words, not numbers; outside P's scope)
- F-a `slide_sentences` writes "1 milestones" (map-now F2) — POLARIS² shares it; not fixed by P.
- F-b `pptx.left_off_text` writes LIST words ("17 rows … Every row") on a SCHEDULE deck (map-now F1) — moot on LODESTAR's deck path
  (no left-off notes), still true on POLARIS²'s Excel-only page (where the words are right).
- F-c `cached_layout` lives in `web/onepager_common.py` (not `web/onepager.py`): Pa calls it, owns neither the helper nor its file.

## HOW TO RUN IT (the lead's sequence)
1. Rule LP1-LP15 (REVISION-P); ask the operator's questions there (they change only the scope of b.9 and 11 x 17 — P0 can start
   now).
2. G1: D2a (brief D2a-r2) and P0 together; carry in; whole regression set.
3. G2: D2b, D2t, D2c and Pa; carry in; Pa's NUMBERS lines (headline, box) re-checked on Fable after 2026-12-10.
4. G3: D2p and Px. 5. G4: Pb. 6. G5: D2e and Pe; rebuild the archive; the renders looked at.
Briefs: `$B/planP/briefs/_COMMON-P.txt` (part of every brief), `P0.md`, `Pa.md`, `Px.md`, `Pb.md`, `Pe.md`.
