# LODESTAR 2.3 — the lead's contract (DRAFT; the close-out folds this into ADR-0546 and deletes this file)

Base: `main` @ `88fd0cf8` (#735, ADR-0545, v1.0.300, LODESTAR 2.2.0). Target: v1.0.301, LODESTAR 2.3.0, ADR-0546.
Both programs share the One-Pager modules: one layout, five painters.

## The operator's ask (2026-12-01, verbatim)

> Reverse this decision "A list too big for one slide leaves its last rows off by name and says so, instead of
> drawing them off the page."  Instead always try and fit everything so that it is readable and legible and a
> reasonable font size but if unable note the first slide that it continues and move the remainder to a second
> slide.  If it helps you can also consider using 11" x 17" for your page size in order to fit all requested
> information. Do not ever omit anything because it doesn't fit.

## The operator's four rulings (2026-12-01, answered to the lead's questions)

1. **Smallest readable task label: 7 pt.** Below it the list continues on another slide.
2. **Page size is the operator's choice:** a page-size setting on each page — 16:9 widescreen by default, 11 x 17 in
   when they pick it. When a list spills onto a second 16:9 slide, the page says whether 11 x 17 would hold it on one.
3. **"Never omit" covers everything:** changes that do not fit a CHANGE SUMMARY box go on a "Change log
   (continued)" slide at the end of the deck, and the legend ALWAYS keeps its swimlane colour chips. Nothing is
   left only in the Excel export.
4. **Slides break between swimlanes:** a swimlane stays whole on one slide whenever it fits (a slide may end
   with empty space); a swimlane too big for one slide is split and marked "continued".

## The lead's decisions (each is a claim to attack before it is built — QC-3)

- **D1 — one floor.** No text the layout sizes is drawn under 7 pt to make a list fit: item labels, swimlane
  names, CHANGE SUMMARY lines. `FLOORS` / `EMERGENCY` below that go. OPEN FOR THE ATTACK: text whose DESIGN size
  is already under 7 pt today (legend 6.5, subtitle 6.2, summary lines, month / year labels, the data-date
  caption, the exporters' source / read-me / marking lines) — measure every one, and price raising each to 7 pt
  against leaving it at its design size and never stepping it DOWN. The lead rules after the measurement.
- **D2 — the fit ladder.** At the chosen page size: one slide, labels from the design size down to 7 pt. If
  that does not hold the list, paginate: FEWEST slides first (found at the 7-pt floor), then the LARGEST label
  size that keeps that count, the same size on every slide of the deck.
- **D3 — where it breaks.** Swimlanes in the list's own order (no reordering). A swimlane that fits an empty
  slide but not the space left starts the next slide. A swimlane taller than a slide is split by rows; every
  part carries the whole name, the later parts marked "(continued)".
- **D4 — what every slide repeats.** Title with "slide k of n", subtitle, the SAME time scale on every slide
  (bars compare across slides), the data-date line, the legend, and the continuation notes: "Continues on slide
  k+1" on every slide but the last (the operator's words: note on the first slide that it continues),
  "Continued from slide k-1" on every slide but the first.
- **D5 — the change log on the deck.** A CHANGE SUMMARY box that cannot hold its swimlane's changes ends "+N
  more on slide m"; the deck then ends with "Change log (continued)" slide(s) carrying every change that fit no
  box, grouped by swimlane, at 7 pt or more. A split swimlane's box: the attack proposes (counts once, lines
  per part). The Timeline deck has no change log.
- **D6 — page size.** Two pages: 960 x 540 pt (13.333 x 7.5 in) and 1224 x 792 pt (17 x 11 in, landscape). A
  per-page session setting, default 16:9, carried in the record so export -> restore returns the same deck. One
  size per deck. All five painters draw either size (the .pptx's slide size, the PDF's MediaBox, the three
  browser painters' viewBox). When a 16:9 list spills, a notice says how many 11 x 17 pages it would take.
- **D7 — nothing else dropped for space.** Legend chips always stay (`LEGEND_CHIPS_YIELD` goes). A year label in
  a band too narrow for it is still drawn (the attack proposes how). A logic link whose two ends are on
  different slides is still shown (a stub at each end naming the slide and the item it runs to — the attack
  proposes). The "rows left off the slide" path (subtitle count, warning, deck notes, the PDF's annex page) is
  REMOVED: there is nothing left off. NOT a fit omission, unchanged: the operator's own date window (R3 stays
  open by decision), the 120-character file-name cap (said at upload), month letters on a narrow axis.
- **D8 — exports and restore.** .pptx: n slides. PDF: n pages. Excel: unchanged tables plus what the deck's
  slides hold (a "Slides" table: which swimlanes and rows on which slide). Each restores to the same deck.
  LODESTAR's studio shows one slide with a pager; the two Polaris² pages show the deck's slides in order.
- **D9 — the proof.** The page-space oracle judges EVERY slide of every deck of the population (zero faults),
  and the deck: every row of the list drawn exactly once; every change on a box or a continuation slide; no
  sized text under the floor; the same time scale on every slide; the continuation notes present and right; no
  slide count above the minimum for its floor. Each new rule red first, each with a hand-built twin.
- **D10 — close-out.** As ADR-0545's: pyz, the gate in chunks, ADR-0546, the state docs, wheel + nine
  installers LAST. ADR-0545's open item 18 (the "LibreOffice drops the alt text" sentence) rides this `src`
  change. Flags F4 and F6 are REVERSED by this unit; F1, F2, F3, F5 stand.

## Assumptions to attack (A1-A12)

A1 the layout can be re-entered per slide with a row subset and a fixed time scale, without rewriting the packer ·
A2 `W`, `H` and every zone constant derived from them can become a page parameter without a silent 960 / 540
left in a painter, a test helper or the oracle · A3 the three browser painters size their viewBox from the
layout (`w`, `h`) · A4 the .pptx writer and the reader take n slides and a slide size; the PDF writer n pages and
a MediaBox · A5 the record (format 1 / 2) can carry a deck and a page size, and a 2.2 program refuses or reads a
2.3 export honestly · A6 at 7 pt a 16:9 slide holds about 40 rows and an 11 x 17 page about 64 (the lead's
arithmetic: lanes zone 421.5 pt, pitch 1.5 x label) — measure on the population · A7 "fewest slides, then
largest label" is well defined and stable (adding a row never REDUCES readability by more than one step) · A8
a swimlane-boundary break never needs more slides than a row-fill break by more than a stated bound · A9 the
CHANGE SUMMARY column still fits at 7 pt and the continuation slide's table has a layout the five painters can
all draw · A10 logic links and risk rows survive a split · A11 the studio, the tour, the DATA drawer and both
Polaris² pages have ONE seam for "which slide" · A12 the population, its digests and the 2.2 pins move for
named reasons only.

## AMENDMENTS after the QC-3 attack (these OVERRIDE the text above)

Attacked 2026-12-01 by six refuters — G1 pagination · G2 geometry · G3 exports and the record · G4 sizes and
the change log · G5 links and the surface · G6 removal and pins — each on a `git archive` copy of `742f8010`
(`main` @ `88fd0cf8` + this draft); the repository was never written (`git status` empty after every run).
Their notes and probes are `ATTACK/G*.md` and `ATTACK/G*/probes/`, where
`ATTACK = /tmp/claude-0/-home-user-Schedule-Manipulation-Analysis-Tool-Experiment/f4c2be1c-7a82-5681-b6db-ec9da3490bb2/scratchpad/attack23`.
**That directory is not durable** (a restart can clear it): every number the build relies on is copied here,
and a probe that has vanished is re-derived, never trusted. "The population" is the 648 cases of
`tests/reports/page_space_population.py` (324 Timeline + 324 Compare), laid out through the real intake.

**The synthesizer's own runs** (`ATTACK/SYNTH/`, pristine copy; `NOTES.md` there has each result as it landed):

- *G3 against G6 — how many slides can stay as 2.2 drew them.* Both are right about their own predicate, and
  G6's binds. Labels of 7 pt or more: 204 Timeline / 175 Compare (G3's "at most"); with every swimlane name at 7
  or more: 159 / 127; "clean" (also nothing left off, chips in, every year labelled, legend 6.5, subtitle 6.2):
  **158 Timeline, and 0 Compare** once CHANGE SUMMARY lines must be 7 pt (the largest summary size anywhere is
  6.0) — `SYNTH/probes/s1_digest.py`, `SYNTH/out/s1_report_base.txt`.
- *G6 against G3 + G4 — the PDF annex.* G6 proposed re-using `_annex` as the PDF painter of "Change log
  (continued)". G3 and G4 are right: `_annex` wraps (`pdf.py:1000`) and paginates (`:1003-1004`) inside the
  painter, so a slide drawn by it is a slide the oracle and the other painters never see. What stays is
  `_document`'s extra-page numbering (`pdf.py:628-703`) — the n-page door all three agree on.
- *G6 against G1 + G4 — `capacity_prefix` inside a split swimlane.* G1 is right (executed: cut by packed row
  groups, 0 faults, every row once); G4 showed a sheet-order prefix puts one swimlane's parts on slides 1, 2,
  3 and 5. `capacity_prefix` goes with the path it served.
- *G1's two repairs, measured on what neither attacker measured* — the 648 one-slide layouts of the pristine
  tree (`SYNTH/out/s1_report_variants.txt`). **R2** (no whole-row rounding, `onepager.py:1781`) moves 17 + 19
  layouts and NONE of the 204 + 175 whose labels are 7 pt or more today: it is neutral where 2.3 could match
  2.2. **The packing-gap repair** (`max(4, 1.25 × label)`, `onepager.py:2174`, `:2178`) moves 84 + 71 layouts,
  39 + 35 of those 204 + 175 and 27 + 16 of the clean ones: right about the cause, too wide as written.
- *G1's P15 (computed, not rendered) — rendered.* A 14-swimlane list in the real LODESTAR page: swimlanes 11
  to 14 are painted with a band of one colour and a legend chip of another (swimlane 11: band `--viz-4`, chip
  `--viz-3`); 1 to 10 agree (`SYNTH/probes/s2_chip_render.py`, `SYNTH/out/s2_chip_render.json`). Pre-existing
  in 2.2, LODESTAR's painter only (`lodestar_slide.js:43-46` reads `Lane.index % 6`, `:154` reads
  `LegendEntry.color % 6`, and the layout sets `color = index % 10`).
- *The seam list below was checked, not copied*: 432 (file, line, token) triples at `742f8010` in two passes —
  365 on the exact line, 52 within three lines, 15 read by hand, of which 6 line numbers were corrected
  (`SYNTH/probes/s3_seams.py`, `s3b_seams.py`; red control: a token that is not there is reported). The kill
  map's 176 test lines were each checked to be a test's `def` (`s4_killmap.py`).
- *Not a disagreement of fact:* G4 recommends RAISING every design size to 7 pt, G3 and G6 want them HELD (byte
  identity, fewer pins). Their censuses are identical; it is ruling 1. And G1's prototype wrote "slide k of n"
  into the title, the notes into the subtitle and "(continued)" into the swimlane's name — G3 and G6 showed
  each breaks something (the download's file name, `title_cut`, nine swimlanes restored for eight, four
  digests): all three are fields of their own (D3, D4).

### Assumptions

- **A1 — PARTLY.** G1's scratch prototype (`ATTACK/G1-pagination/probes/apply_proto.py`; `pack`, `take_row`,
  `place_label` byte-identical by AST hash) draws the 648 lists and 114 synthetic decks with every row exactly
  once, one time scale and 0 oracle faults but two (D1). But the FRAME is not re-enterable as it is: the ladder
  picks the name column per slide (77 of 179 decks would draw `x0` up to 102 pt apart —
  `p13_per_slide_ladder.py`), `scene(k)` takes a sheet PREFIX, and swimlanes are numbered and coloured per
  scene (a real list re-entered as two halves: `t0` moves a month and 6 of 6 swimlanes change colour —
  `ATTACK/G6-removal-pins/probes/p10_oracle_deck.py`).
  **Amended:** the packer is reused unchanged; the frame is re-entered with a SELECTION of swimlane parts and
  with the deck's ONE name column and ONE label size pinned; the time scale (`t0`, `t1`, `x0`, `x1`, months,
  years, `today_x`) is the whole list's; a swimlane's index and colour are the whole list's; `fit_rows` takes
  `(floors, cap)`; `settle_capacity` is replaced, not extended.
- **A2 — PARTLY (the parameter HELD; "without a silent 960 / 540" FELL).** G2's prototype
  (`ATTACK/G2-geometry/probes/prototype_page.py`, 63+ / 27− in two files): 16:9 layouts byte-identical on
  648 / 648, 11 x 17 equal to the 13-global patch on 648 / 648, 0 faults; of the 1,131 tests in
  `tests/reports/test_onepager*.py` 1,128 pass, 1 skips and 2 fail on stand-in signatures. But changing only
  `W`, `H` gives **0 oracle faults on 648 slides** while Timelines emit 1224 x 792 with 16:9 zones and
  Compares stay 960 x 540 (`pb_population.py`); 5 of 13 page constants are silent to the oracle when
  forgotten (`pb2_omit.py`); the oracle defaults `w` / `h` to 960 / 540 (`page_space_oracle.py:341`); 944.0
  (three sites) and 522.5 are bare literals.
  **Amended:** `W`, `H` and the zones derived from them are properties of a frozen `Page(name, w, h)` that the
  layout takes — `right = w − 16`, `legend_y0 = h − 36`, `legend_floor = h − 17.5`; `PAGE_16X9 = Page("16x9",
  960, 540)`, `PAGE_11X17 = Page("11x17", 1224, 792)` — defined INSIDE `reports/onepager.py`. The old names
  (`W`, `H`, `X1`, `HEAD_X1`, `LEGEND_Y0`, `LANES_Y1`, `LEGEND_FLOOR`; Compare's `X1`, `SUMMARY_X0`,
  `SUMMARY_X1`) stay, DERIVED from `PAGE_16X9`, so the 13 by-name imports and 53 attribute reads keep working
  unedited. Six functions take the page: `legend_zone`, `fit_header(right=)`, `build_layout`,
  `build_compare_layout`, `_summary_box(x0=, x1=)` and the deck planner. No painter, exporter, helper or
  oracle default supplies a page dimension the layout did not emit: the oracle REQUIRES `w` and `h`, and gains
  `Expect.page` with rules R1–R6 (D9).
- **A3 — PARTLY (the viewBox HELD; LODESTAR's stage FELL).** All three browser painters take the viewBox from
  `L.w` / `L.h`: 1,242 slides painted at 17 x 11, 156,842 texts measured, 0 faults, 0 squeezes
  (`pd4_population.py`, `pd5_polaris_population.py`). But LODESTAR's stage box is CSS `aspect-ratio:16/9` with
  `overflow:hidden`: the bottom 92.9 px = 103 pt of an 11 x 17 page — the last rows, the data-date caption and
  the WHOLE legend — is cut off, and full screen leaves 95.9-px bands (`pd1_lodestar.py`; G5 independently,
  100 px at its viewport: `ATTACK/G5-links-surface/probes/p4c_box_1117.py`). No test measures the slide's box.
  **Amended:** each painter sizes its viewBox from the layout AND the box its SVG is shown in takes the
  page's aspect (`lodestar_studio.css:202`, `:203`, `:303` read a custom property that one script line sets
  from `L.w / L.h`; candidate measured in `pd3_stagefix.py`: clip −92.9 → +0.3 px, 16:9 boxes unchanged).
  Proved in PIXELS in a browser — the page's four corners inside the stage and the full-screen box — because
  the oracle works in user units and cannot see it.
- **A4 — HELD for both writers and both readers; PowerPoint UNVERIFIED.** G3's prototype over the unchanged
  2.2 painters: 2- and 12-slide decks at 960 x 540 and 1224 x 792, 0 structural faults; LibreOffice 24.2.7
  renders n pages at the exact size, page k = slide k, 0 words off-page; given ONE slide the n-slide writer
  equals 2.2's bytes in 228 / 228 decks and 228 / 228 PDFs (`ATTACK/G3-exports-record/probes/p1_identity.py`,
  `p2_two_slides.py`, `p10_twelve.py`). The 2.2 reader, unchanged, returns the record, the first Title's
  settings and every item of every slide in part-number order; it never reads `sldSz` or `sldIdLst`.
  `_document(annex=)` already numbers extra pages after every other object. No PowerPoint here: only
  LibreOffice opened an n-slide or an 11 x 17 deck, and the operator's check of 2026-10-02 was a one-slide 2.1
  deck (ruling 8).
  **Amended:** the slides sit at `rId2..rId(n+1)` (as the PowerPoint-authored six-slide deck in the intake
  has them) with one `<Override>` and one `sldId` each and `<Slides>n</Slides>`; `sldSz` is
  `_emu(lay.w) × _emu(lay.h)` with no `type` attribute; the page size is read from the record or the Title's
  settings, never from `sldSz`; only the FIRST slide's Title carries the settings (the reader takes the
  first it meets, and a 200-link deck's settings are about 150 KB as one attribute); `_document`'s extra-page
  numbering is the n-page door (page 1 stays objects 3 and 4, so a one-page file keeps its bytes) and a
  `_Page` carries its own height for the y flip.
- **A5 — PARTLY.** A `page_size` key written ONLY when the page is not 16:9 leaves the default record and all
  three export files byte-identical to pristine 2.2 (16 / 16) and keeps the `RECORD_2_1` pin green — red when
  the key is always written (`p7_page_size_roundtrip.py`; G6 independently, `p6_record.py`). But the built
  LODESTAR 2.2.0 archive restores a two-slide export in format 1 or 2, with or without `page_size`, silently
  as ONE 960 x 540 slide at 5.0 pt; it refuses format 3 by name in .pptx, PDF and .xlsx; and a deck stripped
  of its record restores silently at ANY format (`p5_run22.py`). And "a deck" is derived, not stored: laid
  out 1 to 400 days later with no data date set, the rows per swimlane change in 104 of 324 Timeline and 99
  of 324 Compare cases (`p6_today.py`).
  **Amended:** the record gains ONE key, `page_size`, ABSENT at 16:9 — likewise a "page size" row on the
  settings sheet and a key in the Title's alt-text settings, each only then. The deck is not stored: a
  restore lays the lists out again (D8). The format rule is ruling 2. A 2.2 program cannot refuse on the
  shapes path, and the README says so.
- **A6 — PARTLY.** Measured through the real intake (`ATTACK/G1-pagination/probes/p20_capacity.py`; G6
  independently 39 / 35 / 29 rows for 1 / 8 / 16 swimlanes, `p9_capacity.py`): with labels of 7 pt and rows
  10.5 pt apart one 16:9 slide holds **39 rows for ONE swimlane, 38 for three, 35 for eight** (32–33 with
  long names) and only 23 of 30 one-row swimlanes; an 11 x 17 page **63 / 62 / 59** and 43–44. "Pitch 1.5 x
  label" is no constant of the code (`FLOORS` run 1.40 to 1.06; `LABEL_F` is 1 / 1.667): 1.4 gives 42 / 68
  and 1.2 gives 49 / 79, with 0 faults on all 224 capacity slides. Rows are not items: 60–109 typical items
  on a 16:9 Timeline slide, 42–65 on a Compare.
  **Amended:** the floor is a PAIR — rows 10.5 pt apart, labels 7.0 pt — and capacity is stated per swimlane
  count: 39 / 38 / 35 rows on 16:9 and 63 / 62 / 59 on 11 x 17 for 1 / 3 / 8 swimlanes, fewer with long names
  or many swimlanes. At that pair 179 of the 648 population lists become decks on 16:9 (481 slides, at most
  5); 79 of them fit ONE 11 x 17 page and 100 still need 2 or 3. The contract's 1.5 stands unless the lead
  changes it (a 9.8-pt row: 453 deck slides; 8.4: 400).
- **A7 — FELL.** slides(label) is not monotone in 6 of 179 population decks, and the fewest count is not at
  the floor: 57 one-row swimlanes need 5 slides at 7 pt and 4 at 9 to 10 pt (`p42_floor_not_fewest.py`). One
  added milestone dated a year past the last finish turns 2 slides at 10.0 pt into 2 slides at 7.5 pt — five
  steps down on every slide — and, in another list, 2 slides into 1 (`p41_shift.py`). It held only inside
  the list's own date span: 756 one-row additions, never more than one 0.5-pt step down, the count never
  down (`p40_stability.py`). The cause of the first: a band bound by its swimlane's NAME is paid in WHOLE
  rows (`onepager.py:1781`).
  **Amended:** (1) the search is a stated ladder — label sizes 7.0 to 14.0 by 0.5 — searched EXHAUSTIVELY:
  "fewest" is the minimum over the whole ladder and every name column, not the count at the floor. (2)
  Repair R2: a name-bound band is as tall as its name, not rounded up to whole rows — slides(label) is then
  monotone on all 648, 9 population cases take one slide fewer, no new fault, and no layout that 2.2 drew at
  7 pt or more moves (above); `Lane.rows` becomes fractional for such a band. (3) The stability claim is
  "a row added INSIDE the plotted span lowers the labels by at most one 0.5-pt step and never lowers the
  slide count". A row that widens the time scale re-places every label and may move the count either way:
  inherent in a whole-list time scale, and D8 tells the operator so.
- **A8 — HELD, with its bound stated.** Population at pitch 1.5: the swimlane-boundary break needs the same
  slides as row-fill in 166 of 179 decks and one more in 13, never two (481 against 468); 160 random stacked
  lists: up to four more, worst ratio 1.6; a built worst case 10 against 6 (`p50_bound.py`). The bound
  n ≤ 2 × row-fill − 1 was never exceeded — measured, NOT proved. No population swimlane is taller than a
  slide (tallest 25 rows): the population cannot test a split.
  **Amended:** "at most twice the row-fill count less one (measured, unproved); one slide more in 7 % of
  population decks". D9's population gains swimlanes taller than a slide and just over half a slide.
- **A9 — the column FELL; the table HELD.** At 7 pt in the 118-pt column 61.6 % of boxes overflow, 74.5 % of
  the change lines leave their box, 508 boxes cannot show even counts and worst slip whole, and 98 fall to
  the last fallback, "N items" with NO pointer (`onepager_compare.py:2137`) — an omission with no notice
  (`ATTACK/G4-sizes-summary/probe_summary.py`). Widening the column to 220 pt still overflows 36.5 % and
  costs 266 rows. At deck level a continuation is the NORM: 249 of 324 Compare decks (77 %) carrying 4,749 of
  6,289 entries (`sim_log.py`); 215 decks at 6.0 pt. The table IS drawable: both exporters rendered it with
  their existing primitives (pdftotext: 0 words off-page; LibreOffice: no cell overrun) and 15,907
  pre-wrapped lines measured in Chromium in LODESTAR's and Polaris²'s faces are 0 wider than their cell
  (`proto_log.py`, `proto_browser.py`). FOUR painters draw it: `onepager.js` never draws a Compare slide.
  **Amended:** see D5.
- **A10 — links FELL; risks HELD.** Routing is per slide, so re-entry drops a crossing link and mis-reports
  the others: of the 68 links in the 21 population decks that carry links, **38 cross slides** (two
  independent planners agree on 38: `ATTACK/G5-links-surface/probes/p2b_links_deck.py`,
  `p2a_own_planner.py`), and every slide routes every link — 163 "is on slide k" sentences for 68 links, a
  link drawn whole on one slide being reported "not drawn" on the others. The contract's in-row text stub
  fits the free span of its row for 35 of 76 ends on its own side (51 on either side); reserved in the
  packer it has NO fixed point in 3 of 20 decks (plan → crossing set → reserve → plan … cycles:
  `p2c_stub_designs.py`). Risks: 189 in, 189 drawn, none twice, at both page sizes — a risk rides
  its swimlane's rows. But the oracle is blind to both: every risk, or every link, removed from a layout is
  0 faults (`p6_oracle_blind.py`).
  **Amended:** see D7 (links) and D9 (`Expect` carries risks and links).
- **A11 — PARTLY.** There IS one seam per page — 19 slide-bearing requests each reach exactly one of
  `onepager_layout` / `onepager_compare_layout`, once, 0 bypasses (`p4_surface_seam.py`) — but it returns ONE
  `Layout` to 12 consumer sites (6 per page); its cache key names 7 fields and is blind to the page size (the
  same 16:9 object comes back after the page changes: `ATTACK/G2-geometry/probes/pg_cache.py`); the cache
  holds ONE entry per page, so a second plan for the "11 x 17 would take n" notice evicts the slide's own
  (`p4b_cache_thrash.py`); the word "page" already names WHICH PROGRAM PAGE everywhere (the record's key,
  `/api/state?page=`, `perform()`); and the undo list (`lodestar_history.CONTENT`) is pinned by nothing — a
  field left out of it is silently not undoable.
  **Amended:** the seam returns a `Deck` (below). "Which slide" is NOT session state: LODESTAR's pager is
  view state in the page, and both Polaris² pages show every slide in order. The setting is `page_size`,
  never `page`: session attributes `onepager_page_size` / `onepager_compare_page_size` in the protocol, the
  snapshot, both session classes, the undo list — with a NEW pin that the undo list holds every
  operator-owned attribute — both cache keys and the record. What the other page size would take is computed
  WITH the deck (a plan, no drawing, no second cache entry). "Clear list" does not reset the page size: it
  is the page's setting, as the data date is.
- **A12 — PARTLY.** Of the 648 one-slide layouts, D1 as written lets at most 158 Timeline and ZERO Compare
  layouts stay as 2.2 drew them (above). Failing tests in `tests/reports`, the whole directory per variant
  (2 on the pristine tree, both the `pdfdetach` shim): the floor with the chips kept 103, HOLD 108, RAISE 142
  (G4). Removing the left-off path and the yielding chips turns 60 tests red in 14 files, every mutant
  together 98 in 20 (the kill map below; the browser modules were not killed — 3 reach the path and 2 read
  `layout["left_off"]`). Patched to 17 x 11, 114 existing tests fail on literal, digest or subject pins (G2):
  the 2.2 pins prove nothing about 11 x 17. The window test's four digests move for ANY added field unless it
  joins a stripped tuple (as `_ADDED_0545` did), for a title that gains "slide 1 of 1" and for any raised
  design size (`p3_digests.py`). Population cases are referenced by index or ident in 30+ places and
  `_PROFILES` is index-keyed.
  **Amended:** the named reasons are six — (1) the floor (labels, tags, names, change lines), (2) the chips
  always stay, (3) the left-off path removed, (4) the change-log pointer reworded, (5) every year labelled,
  (6) design sizes raised, IF ruled. A one-slide 16:9 deck adds NO text to its slide and its new fields join
  a stripped tuple `_ADDED_0546`. Existing tests are NOT parametrised over the page: the 11 x 17 page gets
  subjects and hand-built twins of its own, and the population is judged at both pages. New population cases
  are APPENDED under a new seed; the index-keyed profile table gains no entry. Every moved pin is re-derived
  by field diff with a dated comment, never by pasting a new value. Byte identity with 2.2 is promised for
  the RECORD at the default page size (a `RECORD_2_2` pin derived on pristine `88fd0cf8` beside
  `RECORD_2_1`) — not for whole exports.

### Decisions

- **D1 — PARTLY.** With labels, names and change lines floored at 7 pt, the legend held at 6.5 and the chips
  always in, the oracle finds 0 faults on 648 first slides (`ATTACK/G6-removal-pins/probes/p11_floors_faults.py`):
  the floor is feasible. Three things fell. (a) THE NAME FLOOR breaks words: 72 names get a word broken across
  lines on 41 slides, because steps 4–5 of the name ladder (`onepager.py:1867-1882`) take the column needing
  the fewest ROWS and let a word break although a wider column holds it whole — a 176-pt word broken while the
  210-pt column fits it (`ATTACK/G4-sizes-summary/probe_names.py`); the oracle cannot see it. (b) THE FLOOR
  MEETS AN ABSOLUTE CONSTANT: two Compare decks, at 7.5 and 8.0 pt, fault `label_not_by_own_shape` — a tagged,
  end-anchored label stands 7.7–8.2 pt from its own shape while `take_row` packs the next extent 4 pt away
  (`onepager.py:2174`). (c) D1 NAMES THREE SIZED TEXTS WHERE A SLIDE HAS A DOZEN (G4's census of all five
  painters, `census_base.txt`, `census_export_base.txt`, `census_browser_base.txt`): the NEW / REMOVED /
  DUPLICATE NAME tags are set at the label's size (948 of 1,228 under 7 pt today); the title steps to 5.0
  (`TITLE_MIN`; never under 11 in the population); and at a DESIGN size under 7 pt: legend 6.5 (stepping to
  5.0, and to 2.0 for one long entry — `onepager.py:2235`), subtitle 6.2 in LODESTAR (to 4.0), month labels
  6.5 / 5.5, the data-date caption 6, the CHANGE SUMMARY header 5.5, the link type tag 5, LODESTAR's legend
  "NEW" (text, 5), the marking strips 6, the source line 5.5 (to 3.75) and the read-me 5.5. A size also lives
  in second copies outside the layout: the 7.5 / 6.2 and 16 / 15 export factors (`onepager.js:35`,
  `onepager_compare.js:72`, `tests/reports/page_space_painters.py:276`), the link tag's 5 px
  (`lodestar_studio.css:350`, which ignores the layout's `tag_pt`), the oracle's own (`page_space_oracle.py:124`,
  `:130`, `:139`).
  **Amended:** no text the layout sizes is drawn under 7 pt — item labels, the tags set at the label's size,
  swimlane names, CHANGE SUMMARY lines; the title never under 7. `FLOORS` / `EMERGENCY` become the one pair
  (10.5, 7.0); `NAME_FLOOR` / `NAME_MIN` become 7; `SUMMARY_FLOOR` / `SUMMARY_MIN` go. NO ladder steps a text
  DOWN for space any more: the lower `LEGEND_SIZES` and the 2.0-pt step for a long entry go (a legend entry
  wider than a row WRAPS). Under the floor the name ladder takes the narrowest column in which NO word
  breaks; a word breaks only when it is wider than the widest column's cell at 7 pt. The packer's 4-pt gap is
  repaired NARROWLY — only where a tagged, end-anchored label is followed on its row — accepted when 0 of the
  204 + 175 one-slide layouts whose labels are 7 pt or more today move, and pinned by `compare-179` and
  `compare-197`. Text at a design size under 7 pt: ruling 1. Screen-only overlays are not slide text
  (LODESTAR's FROM / TO ring tags and drag hint; Polaris²'s pick tag): the floor does not bind them, and the
  pick tag keeps DESIGN-SYSTEM §1's 8 px at 1440 on BOTH pages (it is 6.38 px on an 11 x 17 page today:
  `tests/reports/test_onepager_links_resume.py:742` fails there).
- **D2 — PARTLY.** "Found at the 7-pt floor" is false (A7). The name column is an unstated third variable:
  the count depends on it in 15 of 179 decks, and in 8 the narrowest column costs a slide
  (`ATTACK/G1-pagination/out/p10_r15.json`). The pitch above 7 pt is unstated. 39 stacked rows draw at 7.0 pt
  on one slide; 40 at 13.5 pt on two (20 + 20). The balancing is right: with the label pinned at 7 pt the
  last slide is under a third as full as the fullest in 41 of 179 decks and holds 5 rows or fewer in 11; with
  D2, never (mean deck label 8.47 pt). With the slide count written into the title and the notes into the
  subtitle, the subtitle fell under 6.2 pt on 37 of 269 Compare deck slides and its size differed between
  slides of one deck in 8.
  **Amended:** at the chosen page size — ONE SLIDE when the list fits it with labels of 7 pt or more and
  rows 10.5 pt or more apart, drawn by the fill exactly as 2.2 draws it (the label 0.6 of the row pitch,
  capped at 14 pt): the rows and labels of every list 2.2 drew at 7 pt or more are sized as before (its
  names, legend and change lines move only where D1 moves them — 158 Timeline slides do not move at all),
  and about 90 population lists drawn under 7 pt today also fit one slide at 7 (36 + 57 at the label floor
  alone, 34 + 56 with every floor on — G6 `p4_digests.py`, `p11_floors_faults.py`). Otherwise a DECK: n* =
  the FEWEST slides over EVERY label size L of the ladder (7.0, 7.5 … 14.0) and EVERY name column that breaks
  no word, a plan at L keeping its rows at least 1.5 × L apart; then the LARGEST L that reaches n*; then the
  NARROWEST column that reaches (n*, L). ONE label size, ONE name column, ONE title size and ONE subtitle
  size for the deck (the header is fitted once, against its longest variant). Rows FILL each slide's lanes
  zone, so the row pitch and the bars may differ from slide to slide; the labels do not.
- **D3 — PARTLY.** As written it is NEXT-FIT, and it works: 0 faults and every row once, splits included
  (150 stacked rows in one swimlane draw as 39, 39, 39, 33 — `p30_decks.py`). Unstated: where a too-tall
  swimlane starts (the space left against a fresh slide: 3 slides against 4, 4 against 6; one to three slides
  more in 27 of 160 random lists); the cut unit; the swimlane's identity — today's oracle reports every row
  of a "(continued)" band missing (40–123 per deck), and with the mark inside `Lane.name` a deck stripped of
  its record restores NINE swimlanes for eight (`ATTACK/G3-exports-record/probes/p8_traps.py`); and one
  indivisible unit taller than a slide — a 3,599-character swimlane name is accepted by the intake and drawn
  off the slide (`off_slide` × 247, `p50_bound.py`).
  **Amended:** swimlanes in the list's own order, NEXT-FIT (a later swimlane never goes back into an earlier
  slide's free space). A swimlane that fits an empty slide but not the space left starts the next slide. A
  swimlane taller than an empty slide is split by its packed ROW GROUPS, starting in the space left; a cut
  never falls between a shape's row and its label's own rows; the parts are contiguous and in order (the walk
  is swimlane by swimlane — no sheet-order prefix is reused); every part pays its own name block, the name
  as shown. Every part carries the whole name; a later part's mark "(continued)" is a FIELD of the band,
  painted after the name — `Lane.name`, the item record's `lane`, the legend, the CHANGE SUMMARY's key and
  every Excel table keep the swimlane's own name. One indivisible unit taller than a slide: ruling 4.
- **D4 — PARTLY.** A title carrying "— slide 1 of 2" names the download `list-012___slide_1_of_2.pptx` and
  the PDF's Title (`web/onepager_actions.py:854`, `:883`, `:918`, `:948`; `pdf.py:1121`, `:1327`), is a
  `title_cut` to the oracle, and moves all four window digests even on a one-slide deck. A header fitted per
  slide gives one deck several title and subtitle sizes (D2). D4 and D9 never require the CUI marking on
  every slide: every page has two today only because every page is a whole layout, and the change-log slide
  is a NEW kind of page (Law 1). 7 of 35 prototype deck slides carried a risk legend entry with no risk on
  the slide.
  **Amended:** every slide repeats — the deck's title (its text unchanged); the SLIDE TAG "slide k of n" and
  the continuation notes as fields of their own, painted in the header zone at its right edge, the header
  fitted ONCE per deck with room for their widest form; the subtitle; the SAME time scale AND the same name
  column; the data-date line and its caption; the legend (of what the slide draws — ruling 5); and the CUI
  marking top and bottom with the source and read-me line on EVERY slide and every PDF page, the change-log
  slides included (Law 1 — D9 has a rule for it). "Continues on slide k+1" stands on every LIST slide but the
  last list slide, "Continued from slide k−1" on every list slide but the first; n counts every slide of the
  deck, change-log slides included. A one-slide deck paints none of them.
- **D5 — PARTLY (the lead's split-swimlane sketch FELL).** A9, and: the pointer "+N more on slide m" fits ONE
  line at 7 pt in the 113-pt wrap up to "+9999 more on slide 99" (92.4 pt), while today's one-line form "1
  item · +1 in the change log" is TWO lines at 7 pt — why 98 boxes fell to the pointerless form. For a split
  swimlane (`ATTACK/G4-sizes-summary/probe_rule.py`, 48 split swimlanes in 154 parts): "counts once, on the
  FIRST part" leaves 4 of 48 swimlanes' counts on NO box (a first part of 3–5 rows cannot hold a 5–12-line
  head); "on the first part that HOLDS them" leaves none. Unchanged code puts the WHOLE swimlane's box on
  part 1 (76 lines at 4.42 pt) and no box on the continuation (`ATTACK/G1-pagination/probes/p14_compare_parts.py`).
  **Amended:** box lines are 7 pt in the 118-pt column (the width does not change). A box that cannot hold
  its swimlane's changes ends "+N more on slide m" — exactly ONE line, RESERVED before the lines are chosen,
  so no box's content depends on m; a one-line box reads "N items · +M on slide m"; the pointerless form "N
  items" is deleted; m is the slide where the swimlane's group begins ("slides m–n" when it crosses). The deck
  ends with "Change log (continued)" slides — a layout object of its own, every cell PRE-WRAPPED by the
  layout (no painter wraps or measures): two blocks side by side, each UNIQUE ID · ITEM · CHANGE, one tinted
  group row per swimlane (its colour, its whole name, "N more than its box holds (slide k)", and its COUNTS
  when no box held them), the entries in the swimlane's own rank order, 7 pt at a pitch of 1.25 em — about 52
  entries on a 16:9 slide and 90 on an 11 x 17 page; a group that crosses a block or a slide repeats its name
  "(continued)", and a group row is never the last line of a block. FOUR painters draw it. A SPLIT swimlane
  (rule L2): its counts and worst slip are written ONCE, in the first part's box that holds them whole, said
  as the whole swimlane's ("all 157 items, slides 2–4:"); every other part's box opens "(continued from slide
  k)" or "(counts on slide k)"; each part lists only the changes of the rows drawn beside it and ends with
  its OWN pointer (in a one-line box the pointer wins over the marker; lines a part does not need stay
  empty); when no part holds the counts they head the swimlane's group on the continuation slide.
  The Timeline deck has no change log. Expect a continuation on MOST Compare decks (249 of 324 in the
  population; 264 continuation slides). UNVERIFIED by the attack, each settled by a red-first test in S0b:
  the continuation under a DATE WINDOW (2.2's pin is kept — "+N more" counts the swimlane's whole change log,
  `tests/reports/test_onepager_log_counts.py:315` — and the group row says what it counts), and a list with
  NO Unique ID column (every subject measured carried ids).
- **D6 — PARTLY (the exporters HELD; an unstated premise FELL).** With three exporter constants following the
  layout, 8 of 8 exports show MediaBox 1224 x 792 and `sldSz` 15544800 x 10058400, a LibreOffice page of
  1224.0 x 792.0 pt, every model text found, 0 problems (`ATTACK/G2-geometry/probes/pc_exports.py`); left
  alone, the exporters crop the page to its top-left 960 x 540 — loudly (20–206 problems a file). Nothing
  scales text with the page: sizes are SLIDE points on both. So the premise "11 x 17 buys readable text"
  fails off paper: on one screen an 11 x 17 slide is drawn at 78.4 % of the 16:9 scale (a 7-pt label is about
  6.4 px at 1440), and LODESTAR's browser print sets a 7-pt label at 4.2 pt on Letter and 6.2 pt on Tabloid
  (`pf_print.py`); only the PDF export and the .pptx at 100 % are 1:1. What it does buy, 16:9 → 11 x 17 on the
  population: cases leaving rows off 36 → 0, cases with labels under 7 pt 269 → 159. The nearest per-page
  setting, the date window, lives at 19 sites in 9 files.
  **Amended:** two pages through a `Page` parameter (A2); the header, timescale, legend and margin zones keep
  their 16:9 sizes in points on the larger page (ruling 3). Sizes are slide points: the 7-pt floor is in slide
  points, 1:1 in the PDF export and in the .pptx at 100 %, and the page-size control says so in one sentence.
  A per-page session setting `page_size` (A11), default 16:9, in both layout cache keys, the undo list, the
  record and the deck's settings alt text (A5); one size per deck. All five painters draw either size — the
  viewBox AND the box it is shown in (A3), `sldSz`, the MediaBox and the y flip from the layout (A4) —
  and LODESTAR's print sheet asks for the page's paper (`lodestar_studio.css:450` says only `landscape`).
  When a 16:9 list spills, a notice says how many 11 x 17 pages it would take — computed with the deck.
- **D7 — PARTLY.** G5's census finds 26 things the layout, a painter or the surface drops, cuts or steps
  down (`ATTACK/G5-links-surface.md`, "CENSUS"); D7 names five. YEAR LABELS: 8 are undrawn on 8 of 648 slides,
  by TWO mechanisms — the data-date marker leaves no side (3 Timeline slides; the band is 21–33 pt, not "too
  narrow") and the band is 18 pt or less (5 Compare slides; ADR-0545's open item 9 counted only the first) —
  all of them EDGE bands, reproduced by render (`p3_year_render.py`); an outward rule draws all 8 with 0
  faults on 648 (`p3b_year_rule.py`), but the exporters' `year_label_box` (`pptx.py:962-970`, used by
  `pdf.py:777`) gives a NEGATIVE width for a label outside its band. Past about 11 years NO month tick
  carries a label, and at 60 years no year band does (`p3c_long_span.py`) — a drop for space D7 does not
  name. LINKS: A10; a NUMBERED stub with a key in the slide's legend zone, counted inside the planner's fit
  test, needs no iteration and costs one slide in the population (`p2c_stub_designs.py`). THE REMOVAL is 19
  rows (`ATTACK/G6-removal-pins.md`, table (a)); five of them D7 does not name. CHIPS: LODESTAR already
  paints a chip in another colour than its band past the tenth swimlane (above).
  **Amended:**
  - *Legend.* The swimlane chips always stay (`LEGEND_CHIPS_YIELD` and the `with_chips` parameter go); a
    legend entry wider than a row wraps; every painter colours a chip and its band from the same field.
  - *Year labels.* Every year is labelled. A label is centred in its band when the band holds it; an EDGE band
    lets it run OUTWARD past the chart's edge — never into the neighbouring year — keeping the marker's
    clearance; `year_label_box` becomes `label_x` ± half the label. A MIDDLE band narrower than its label (a
    scale of 40 years or more) and the month ticks of a scale past about 11 years: ruling 6.
  - *Links.* Routed ONCE per deck. Both ends on one slide: drawn there, as today. Otherwise a numbered OUT
    stub on the predecessor's slide and a numbered IN stub on the successor's — the number is the link's row
    in the "Logic links" table — and one KEY line per stub in that slide's legend zone ("3  <swimlane · item>
    to slide 2: <swimlane · item> (FS)"), whole names, wrapped, the zone growing upward and counted by the
    planner's fit test (reserved for a two-digit slide number, so no key depends on the plan). Link notes are
    the DECK's: one sentence per link not shown at all (window, gone, no current side), never "is on slide k".
  - *Removed* — the consumers first (S5a), the layout's fields last (S5b): `settle_capacity`'s left-off branch with
    `emergency_gutter`, `capacity_prefix` and `frame_lanes(force=)`; `left_off_note`; all three sentences of
    `size_notes`; `LEFT_OFF_REASON`; `left_off_subtitle`; the page warning (`left_off_notice`, `LEFT_OFF_LEAD`,
    `left_off_block`, LODESTAR's "left-off" notice); the deck's speaker notes (`left_off_text` and the notes
    parts); the PDF's `_annex` (not `_document`'s page numbering); `legend_chips_note`. And five things D7 did
    not name: `SUMMARY_COUNTS_ALL`; the left-off lines of the workbook's Notes; the restore sentence's clause
    "or past what one slide holds" with the README's "but not the rows the slide left off"; the link reason
    "runs off the bottom of the slide" (`onepager_links.py:400-407` — unreached by the suite and by the
    population); and the FIELDS `Layout.left_off` / `.legend_note`, which two browser tests, the oracle and
    two digests read.
  - *Not a fit omission, unchanged, and now NAMED:* the operator's own date window (R3 stays open by
    decision); the 120-character file-name cap (said at upload); the 120-character TITLE cap — silent today
    through `/api/title` and a restore (`web/onepager_actions.py:303`): it is SAID where it cuts; month
    letters on a narrow axis; the 200-link cap (refused by name at add); the link picker's 56-character
    option text (page chrome — its `title` attribute keeps it whole); a data date outside the plotted span
    (said); Excel's 28-character sheet names; the undo log's 60 steps. The painters' squeeze (`textLength` /
    `Tz`) stays as a backstop, and D9 asserts that no slide of any deck needs it.
- **D8 — PARTLY ("each restores to the same deck" and "unchanged tables" FELL).** A5 (the data date). On the
  shapes path the sheet's row order never survives (0 of 54 on `main`) and risks are absent. The workbook's
  Notes table carries the left-off text in 36 of 36 population workbooks with rows left off. A "Slides" sheet
  placed before LODESTAR's own is ignored by the 2.2 program and by restore, and survives a LibreOffice
  re-save (`ATTACK/G3-exports-record/out/p12/report.json`). Restore exists in LODESTAR only.
  **Amended:** .pptx: n slides. PDF: n pages. Excel: the tables as they are LESS the left-off notes, PLUS a
  "Slides" table (which swimlanes and rows are on which slide) — a REPORT of the exported deck that restore
  never reads, written before the record's sheets, never first, and only when n > 1. Each restores the same
  lists, links, risks, settings and page size; the deck is LAID OUT AGAIN — the same deck at the same data
  date. A deck stripped of its record restores what its shapes carry, and says so. The slide count is not
  recorded. LODESTAR's studio shows one slide with a pager; the two Polaris² pages show the deck's slides in
  order.
- **D9 — PARTLY.** The oracle as it stands cannot judge a page or a deck. It judges ONE layout; it defaults
  `w` / `h`; it has no rule tying a zone to the page (0 faults on a 1224 x 792 slide drawn in its top-left
  960 x 540); `Expect` carries no risk and no link; it identifies a row by its band's NAME; it wants every
  legend chip to name a band of THIS slide; and it is SILENT on a legend with no chips, a year band with no
  label, every label at 3.4 pt and a box ending "+3 more in the change log"
  (`ATTACK/G6-removal-pins/probes/p10_oracle_deck.py`). "No sized text under the floor" is red on 648 of 648
  unless "sized" is a NAMED list of roles: every legend, month, subtitle, caption, summary header and link
  tag is under 7 pt at its DESIGN size (`p5_roles.py`). The prototype's deck judge has teeth
  (`ATTACK/G1-pagination/probes/p11_teeth.py`: a row dropped, a row twice, a planner told "all fits", a floor
  of 6.0 — each seen by name).
  **Amended:** the oracle and the population are written by someone who does not write the layout, BEFORE it
  (S0), against the field names fixed below; the layout stages may delete a skip line in those files and
  nothing else (checked by `git diff`). Every rule is red first and has a hand-built twin.
  - *Every slide* (`page_space_oracle.py`): `w` and `h` REQUIRED; `Expect.page` with R1 `page_not_asked`, R2
    `content_right` (`summary_x1` or `x1` = `w − 16`), R3 `chart_meets_summary`, R4 `legend_not_at_foot`, R5
    `lanes_short_of_caption`, R6 `header_short_of_edge` — measured: 0 of 1,296 layouts falsely accused, all 11
    live omissions caught (`ATTACK/G2-geometry/probes/pb3_rules.py`); `Expect` carries the risks and the
    links; a row's swimlane is the band's own name whatever its mark; `item_missing` loses its left-off
    clause when the path goes (S5b, not before). New, each red on the pristine population first:
    `legend_chip_missing` (40 slides, 1,259 chips), `year_label_missing` (8 slides), `text_under_floor` by
    named role (labels 269 slides, tags 147, names 295, change lines 324 — and every text, if ruling 1
    raises), `change_not_shown` (782 boxes on 93 slides, 2,010 entries), `word_broken_needlessly` (a broken
    word that fits the widest column), the marking and source line present.
  - *Every deck* (a new module beside it): every row of the list and every risk of the register drawn on
    exactly one slide (red today: 36 slides, 682 rows); ONE time scale, name column, label size, title size,
    subtitle size and page size; a swimlane keeps its index and its colour, and its chip is its band's colour;
    the slide tag right on every slide, the notes present and right, the mark on every later part and on no
    first part, parts contiguous and in order; every link drawn whole on one slide OR with exactly one OUT and
    one IN stub of one number on the right slides, its key naming the slide where the ORACLE finds the other
    end, both names whole, and no note saying "is on slide"; per swimlane, the lines its boxes show plus its
    entries on the continuation slides equal its change-log entries, each once, with the counts once; the
    marking on every slide and page; no painter's squeeze needed on any slide; and the COUNT — tight from
    geometry alone (no whole swimlane on slide k+1 fits the space left on slide k; no next row group of a
    split part fits the space before it) and minimal over the ladder (the planner pinned at every column and
    label needs at least n slides, and no larger label reaches n).
  - *The population:* judged at BOTH pages; appended cases under a new seed for what it cannot test today —
    swimlanes of 40 to 200 rows, swimlanes just over half a slide, 30 to 60 one-row swimlanes with two-line
    names, a pair of lists differing by one far-dated row, a scale of 40 years, links that cross, a
    comparison whose change log overflows, long file names on a Compare; 11 x 17 subjects of its own.
  - *In a browser, in pixels:* the page's four corners inside LODESTAR's stage and full-screen box at both
    sizes. *On the exports:* n pages at the page's exact size, page k = slide k, 0 words off-page (LibreOffice
    and poppler), the marking twice per page. *A budget:* the deck build's time on the largest population
    list is measured and pinned (the exhaustive ladder was not timed by the attack).
- **D10 — PARTLY.** ADR-0545's open item 18 has THREE `src` copies, not one — `web/lodestar_studio.py:1553`,
  `reports/pptx.py:28-31` ("alt text is a property every editor keeps": false for LibreOffice 24.2, measured
  0 of 5) and `reports/pptx_read.py:9-11` — plus `lodestar/README.md:46`. The test asserts two of the
  sentences (`tests/lodestar/test_lodestar_surface_uid.py:463-466`) and forbids the word "unverified" in every
  corpus text (`:447-450`); the measured rule is by version (`tests/reports/test_pptx_libreoffice_interop.py:273`:
  24.2 drops the alt text, 26.2 keeps it). `docs/STATE/HANDOFF.md:9` still says #735 is NOT merged — `main` IS
  `88fd0cf8`. The archive's lockstep reddens on ANY edit of a carried file and its member count (54) is
  pinned (`tests/lodestar/test_lodestar_pyz.py:553`). CI's browser job fails on ANY skip and installs
  LibreOffice AFTER its census step (`.github/workflows/ci.yml:153-187`).
  **Amended:** as ADR-0545's close-out, with these named: all four copies of item 18 reworded with no
  "unverified" in them, the two assertions re-derived and a mutation twin naming the 2.2 sentence put back;
  LODESTAR 2.3.0 (`web/lodestar_shell.py:34`, `lodestar/README.md:181`, the pins at
  `tests/lodestar/test_lodestar_launch.py:88` and `test_lodestar_surface_uid.py:483-485`) and 1.0.301
  (`pyproject.toml:19`); the README's "opening a 2.2 export in LODESTAR 2.1" paragraph gains its 2.3 twin
  (ruling 2 decides its words; it writes "LODESTAR 2.2", never "2.2.0" — the pin at
  `test_lodestar_surface_uid.py:485` forbids the previous full version in the README); the archive rebuilt
  ONCE, after the last `src` edit — the 2.2.0 archive for the cross-version probe is
  `git show 88fd0cf8:lodestar/LODESTAR.pyz` (sha256 `31fed6df…`, 1,226,272 bytes);
  no new module unless the lead accepts the three packaging pins it moves; a render (soffice, pdftotext) and a
  browser launch never share a test module; the handoff rotated, its stale status with it; i18n entries for
  the new strings; the gate in chunks, `tests/web` never as one process; wheel and nine installers LAST.
  Flags F4 and F6 are REVERSED; F1, F2, F3 and F5 stand (a stub's shaft, head and number are link furniture
  under F5; its KEY line is text and is judged as text).

### Rulings the lead owes

Eight. Each blocks the stage named; each is answerable in a sentence. 7 and 8 are the operator's. Order: 1, 3
and 5 before S0 starts; 4 before S2b; 6 before S2g; 2 before S4a.

1. **Text at a DESIGN size under 7 pt (D1's open question; blocks S2i and the oracle's `text_under_floor`).**
   Options: (a) RAISE every text on the slide to 7 pt — one floor; (b) HOLD each at its design size and never
   step it down; (c) HOLD, and let the two texts that carry both file names (the Compare subtitle, the
   exporters' source line) go on stepping down. Measured on 324 + 324 decks (G4, `compare_1.txt`, `sim_all.txt`,
   `probe_footer.py`, `probe_bands.py`): RAISE against HOLD costs 6 slides in 939 and 0.4–0.5 row per
   paginating deck; failing tests 142 against 108; under RAISE no one-slide export stays byte-equal to 2.2's
   (under HOLD 158 Timeline layouts do). RAISE wraps the Compare subtitle on 128 slides (50 under HOLD), one
   header leaves its zone, and the 7-pt source line takes 2–3 lines on 50 Compare decks (44 overlapping word
   pairs as poppler reads the PDF); HOLD wraps it to 2 lines on the same 50 — onto the legend, a collision the
   suite already catches. So BOTH need the exporters' footer row to become a zone the layout sizes, and RAISE
   also needs the header zone sized by the layout (or a shorter Compare subtitle).
   **Recommendation: (a), as its own stage (S2i) AFTER the deck is proven at the held sizes** — the "158
   layouts as 2.2 drew them" instrument is spent first; if the stage does not close, 2.3 ships (b) and the
   raise is ADR-0546's first open item. Why: the operator named 7 pt the smallest readable size; a 5.5-pt box
   header over 7-pt lines and a 6.5-pt legend under 7-pt labels are an exception list that costs more to
   explain, test and keep than six slides in 939.
2. **The record's format (A5; blocks S4a).** Options: (I) formats stay 1 and 2 — a 2.2 program opens an
   11 x 17 export silently as one 16:9 slide; (II) format 3 exactly when `page_size` is not the default, the
   reader taking 1, 2 and 3 — a 2.2 program refuses an 11 x 17 export by name and opens a 16:9 deck of
   several slides as its own single slide. **Recommendation: II.** Why: executed on the built 2.2.0 archive
   (`ATTACK/G3-exports-record/out/p5_run22.json`); a 16:9 record stays byte-equal to 2.2's; four format pins
   and `lodestar/README.md:55` move by name. Neither option makes 2.2 refuse a deck stripped of its record.
3. **What the 11 x 17 page is (D6; blocks S1a).** Options: (a) the 16:9 furniture and margins on a 17 x 11 in
   sheet, sizes in slide points — prototyped, 0 faults on 648 at both pages — the control saying the size is
   true on 11 x 17 paper and in the PDF, and LODESTAR's print asking for that paper; (b) a paper page with
   print-safe margins of about 18 pt — a second geometry refactor (the top-left zones become page properties
   too) costing about three rows. **Recommendation: (a)**, with (b)'s reason carried as UNVERIFIED: the marking
   strips sit 1 pt from the top and bottom edges, inside a printer's unprintable margin at 100 % (ruling 8's
   print settles it).
4. **One indivisible unit taller than a slide (D3; blocks S2b)** — a swimlane name over about 2,400
   characters, a single label over about 11,000. Options: (a) refuse the list at upload, naming the cell and
   the limit; (b) draw that unit alone under the floor and say so; (c) cap the cell and say so.
   **Recommendation: (a).** Why: nothing is cut or shrunk, no second sizing path outlives the ladders, and a
   refusal by name has a precedent (the 200-link cap). The limit is a stated number of characters well under
   the binding lengths.
5. **What a slide's legend carries (D4, D7; blocks S0b and S2b).** Options: (a) what THAT slide draws — the
   chips of its own swimlanes, the symbols and risk entries of what is on it; (b) the whole deck's legend on
   every slide. **Recommendation: (a).** Why: it is today's rule (ADR-0544: one entry per thing drawn; the
   oracle's `legend_lane_cut`), while (b) breaks that rule eight times a slide and takes rows from every slide
   (30 long names moved the legend's rule from y 504 to 449). "The legend ALWAYS keeps its chips" is then read
   as "of the swimlanes on the slide".
6. **Long time scales (D7; blocks S2g).** Options: (a) name the tiers as "not a fit omission" — months as
   names, then letters, then (past about 11 years) unlabelled ticks under labelled years; years every band,
   and where a MIDDLE band is narrower than its label every k-th year, k the smallest that fits, never none;
   (b) something else (a decade row). **Recommendation: (a).** Why: a tick label is furniture and D7 already
   exempts month letters; the population reaches neither case, so each gets a hand-built twin.
7. **OPERATOR — D2's reading of "move the remainder to a second slide" (blocks nothing; it is what they
   will see).** Options: (a) balanced — the fewest slides, then the largest label that keeps the count (40
   rows: 20 + 20 at 13.5 pt); (b) literal — fill the first slide at 7 pt and move the remainder (39 + 1).
   **Recommendation: (a).** Why: (b) leaves the last slide under a third full in 41 of 179 population decks
   and every label at the floor; (a) never does (mean label 8.47 pt).
8. **OPERATOR — PowerPoint and paper (A4's UNVERIFIED).** Will the operator open one three-slide 11 x 17
   export in PowerPoint (no repair prompt? Slide Size 17 x 11 in?), print it at actual size on 11 x 17 paper
   (do the marking strips print?), re-save it and restore it in LODESTAR — before 2.3 ships, or is each
   listed UNVERIFIED in ADR-0546? **Recommendation: before it ships;** the build hands over the file. Why:
   no PowerPoint and no printer exist in the build container; LibreOffice is the only program that has
   opened an n-slide or a custom-size deck.

**Defaults taken from the measurement** — not rulings; the lead may overrule one before the stage named, not
after: the floor pair (10.5, 7.0) and rows at least 1.5 × L apart on the ladder 7.0 … 14.0 by 0.5 (S2b; the
prices of 9.8 and 8.4 are in A6) · rows FILL each slide (S2b; one row pitch per deck was coded in the
prototype and NOT run) · a swimlane taller than a slide starts in the space left (S2b) · R2 everywhere and the
narrow gap repair (S2b, S2d) · the slide tag and the notes in the header zone at its right edge (S2e) · the
change-log table in two blocks grouped by swimlane (S2h; a flat four-column table also fits, about 31
entries a slide against 52) · the names `page_size` / `onepager_page_size` / `onepager_compare_page_size`
with the values `"16x9"` and `"11x17"`, and "clear list" keeping the page size (S1b) · NO new module — the
planner, `Deck` and the change-log slide live in the two layout modules, so the archive stays at 54 members
(S2b) · the slide count is not recorded and the "Slides" table is written only when n > 1 (S4a, S4b) ·
`LANES_Y1` stays a 16:9 name for the tests that read it (S1a) · the 2.2 one-slide path is kept BESIDE the
deck path, untouched and green, until every consumer has moved (S5a).

### The layout's new fields (names fixed HERE so that S0 and S2 are written apart)

The lead may rename one before S0 starts — not after.

| name | what it is |
|---|---|
| `Page(name, w, h)` | frozen; `PAGE_16X9`, `PAGE_11X17`; properties `right`, `legend_y0`, `legend_floor` (A2) |
| `Deck` | what the page seam returns: `page_size`; `slides` (list slides, then change-log slides; never empty); `label_pt` and `lane_col_x1` (the deck's ONE label size and ONE name column); `links`, `link_notes`, `notes` (the DECK's); `other_page` — `("11x17", n)` when a 16:9 deck has more than one slide, else `None` |
| `Layout` / `CompareLayout` gain | `page_size`; `slide`, `slides` (k of n — never part of `title`); `deck_marks` (the slide tag and the two notes as PLACED text: kind `slide` / `continues` / `continued-from`, lines, x, y, size, anchor — empty when n = 1); `link_key` (the stubs' key lines, placed in the legend zone) |
| `Lane` gains | `mark` (`""` or `"(continued)"`), `part` (0 for a whole swimlane or a first part), `more` (a later part follows). `lines` are the lines AS PAINTED — the name, then the mark; `name` is the swimlane's own name, always |
| a stub | a `PlacedLink` of kind `stub-out` / `stub-in`: a two-point shaft, the head, the link's NUMBER as its tag |
| `LegendEntry` gains | `lines` (an entry wider than a row wraps) |
| `LogSlide` | a "Change log (continued)" slide: `w`, `h`, `page_size`, `slide`, `slides`, the title and subtitle as a slide's, `columns`, `rows` (kind `group` / `entry`, y, swimlane, colour, the cells' lines), size, pitch — every line pre-wrapped |
| `left_off`, `legend_note` | REMOVED from both layouts — last, after every consumer (S5b) |

A one-slide 16:9 deck's slide differs from 2.2's JSON only by fields the window test strips as `_ADDED_0546`.

### Seams

Every file:line the build must touch, by stage, at `742f8010`. `R/` is `src/schedule_forensics/reports/`,
`W/` is `src/schedule_forensics/web/`, `T/` is `tests/reports/`. 432 (file, line, token) triples of this list
were checked against the tree (above); a range was checked at its ends, not line by line.

- **S0a / S0b / S0c — the instruments.** `T/page_space_oracle.py:341` (the 960 / 540 defaults), `:399` (14 /
  108), `:258` (`Expect`), `:96-98`, `:309`, `:644-646`, `:987-989` (the left-off clause — deleted in S5b,
  not before), `:787` (`lane_name_cut`), `:838-840` (`legend_lane_cut`), `:981-992` (`item_missing`), `:124`,
  `:130`, `:139` (its own copies of sizes); `T/test_onepager_page_space.py:222-223` (the hand-built twin's
  page), `:840-843`; `T/page_space_population.py:203-222` (`_PROFILES`, index-keyed — append only),
  `:446-453` (links), `:480-497` (`expect`); `T/page_space_painters.py:276`; new: `T/deck_oracle.py`,
  `T/test_onepager_deck.py`.
- **S1a — the page.** `R/onepager.py:1306` (`W`, `H`), `:1308` (`X1 = 944.0`), `:1319`, `:1333` (`LANES_Y1`,
  read by no `src` function), `:1405` (`LEGEND_FLOOR = 522.5`), `:1423` (`HEAD_X1`); `:2224` / `:2238`
  (`legend_zone`), `:2277` / `:2284` (`fit_header`), `:2704` (`build_layout`) with `:2766`, `:2848`, `:3053`,
  `:3055-3056`, `:3088`; `R/onepager_compare.py:105`, `:114` (`H`, `W` by name), `:159`, `:1038-1039` (944.0
  twice), `:1333` with `:1398`, `:1529`, `:1797`, `:1834`, `:1836-1837`, `:1851-1852`, `:1873`, `:2021` /
  `:2098` (`_summary_box`). Tests: `T/test_onepager_layout_rules.py:489`, `:595` (stand-in signatures),
  `T/test_onepager_log_counts.py:231-233`, `:261` (stand-ins that drop extra arguments).
- **S1b — the setting.** `W/onepager_common.py:75-108` (protocol), `:112-143` (snapshot), `:161-173` (one
  cache entry per page); `W/state.py:781`; `src/schedule_forensics/lodestar/server.py:202-232`
  (`LodestarState`), `:168-184` (form routes), `:738`; `W/lodestar_history.py:26-39` (`CONTENT`);
  `W/lodestar_actions.py:41` (`ACTIONS`), `:118`; `W/onepager_actions.py:302-321` (the nearest setters),
  `:351-360`, `:444-454` (the clear actions); the cache keys `W/onepager.py:203-211`,
  `W/onepager_compare.py:173-183`; `W/app.py:4297-4480` (the Polaris² routes).
- **S2a–S2e — the deck.** `R/onepager.py:1342` (`FLOORS`), `:1345` (`EMERGENCY`), `:1388` (`NAME_FLOOR`,
  `NAME_MIN`), `:1404` (`LEGEND_SIZES`), `:1414` (`LEGEND_CHIPS_YIELD`), `:1424` (`TITLE_MIN`, `SUB_MIN`);
  `:1564` (`lane_name_pt`), `:1603` (`fit_name`), `:1622` (`name_need`); `:1696-1746` (`fit_rows`);
  `:1775-1785` (`_with_names`; the rounding at `:1781`); `:1819-1882` (`frame_lanes`; the column ladder
  `:1855-1866`, steps 4–5 `:1867-1882`); `:1902-1949` (`settle_capacity`); `:2159-2190` (`take_row`; the gap
  `:2174`, `:2178`); `:2206-2238` (the legend's rows and zone; the 2.0-pt step `:2235`); `:2277-2318`
  (`fit_header`); `:2417` (`Lane`); `:2681` (`_Scene`); `:2704-3104` (`build_layout`: time scale `:2760-2765`,
  `x_of` `:2771`, the PREFIX scene `:2774-2778`, lane numbering `:2789-2809`, chips `:2844-2846`, legend zone
  and avail `:2847-2850`, `draw` `:2932`, lane index and colour `:2966-2977`, header `:3052-3053`, the return
  `:3104`). `R/onepager_compare.py:1066` (`SUMMARY_FLOOR`, `SUMMARY_MIN`), `:1312` (`_Scene`), `:1441-1446`
  (the PREFIX scene), `:1476-1496` (lanes), `:1525-1531` (chips, legend, avail), `:1663` (`draw`),
  `:1714-1725` (lane index and colour), `:1833-1837` (header, page), `:1893` (the return).
- **S2f — links.** `R/onepager_links.py:56` (`MAX_LINKS`), `:240` (`TAG_PT`), `:398-407` (`_off_slide`),
  `:410-443` (`route_links`; the absent reasons `:434-443`), `:465` (`links_table`); `R/onepager.py:3172`
  (`_logic`); `R/onepager_compare.py:1904` (`_compare_logic`), `:1972`.
- **S2g — year labels.** `R/onepager.py:1428` (`YEAR_MIN_BAND`), `:2550-2585` (`timescale`; the empty month
  label `:2584-2585`), `:2602-2626` (`year_labels`; the two drops `:2616`, `:2626`); `R/pptx.py:962-970`
  (`year_label_box`, also called at `R/pdf.py:777`).
- **S2h — the change log.** `R/onepager_compare.py:1036-1039` (the column), `:1700-1706` and `:1791-1798`
  (a box is keyed by its band's name; `:1792` a risk-only swimlane has none), `:1975-1983`
  (`SUMMARY_COUNTS_ALL`), `:2021-2137` (`_summary_box`: 6.0 at `:2104`, `:2107`, `:2111`; the two pointer
  strings `:2076`, `:2131`; the pointerless form `:2137`); tag width `:1086`.
- **S2i — the raise, if ruled.** `R/onepager.py:1404`, `:1421-1424`, `:1332`, `:1339`, `:2569` (the month
  size); `R/onepager_links.py:240`; `R/pptx.py:885` (`FOOT_PT`, `FOOT_MIN`), `:999` (`fit_footer`), `:973-978`,
  `:1201`, `:1210`, `:1229`, `:1236`, `:1261`, `:1444`, `:1451`, `:1476`, `:1508-1509`; `R/pdf.py:740`,
  `:747`, `:785`, `:919`, `:966`, `:1154-1155`; `W/static/app.css:1227-1243`; `W/static/lodestar_studio.css:337`,
  `:341`, `:350`, `:382`, `:388`; `W/static/onepager.js:35`, `W/static/onepager_compare.js:72`, `:152`;
  `T/page_space_painters.py:276`.
- **S3a — LODESTAR's painter.** `W/static/lodestar_slide.js:30` (`PAL`), `:43-46` (band colour from
  `Lane.index`), `:154` (chip colour from `color`), `:148` (the legend's "NEW" is text), `:169`, `:172`
  (viewBox, background), `:186-191` (year labels), `:199` (summary head), `:202-211` (bands, names),
  `:323-331` (the squeeze); `W/static/lodestar_studio.css:322-405` (the slide's own rules).
- **S3b / S3c — the two Polaris² painters.** `W/static/onepager.js:30` (`laneVar`), `:35`, `:41-48`, `:97-99`,
  `:118-130`, `:155-157`, `:161-168`; `W/static/onepager_compare.js:72`, `:78-85`, `:134-136`, `:152`, `:170`,
  `:194`, `:219-226`; `W/static/onepager_links.js:47`.
- **S3d — the deck writer.** `R/pptx.py:77` (`_SLIDE_W`, `_SLIDE_H`), `:105` (`_SLIDE_RIGHT`, dead: delete),
  `:167-191` (one slide `<Override>`, `:178`), `:202-217` (one `sldId`, the frozen `sldSz` string `:206`, the
  positional relationship ids), `:318`, `:338` (`<Slides>1</Slides>`), `:384` (`_Slide`), `:676-743`
  (`_package`), `:797-800` and `:1145-1162` (which Title carries the settings), `:1213`, `:1426` (the two
  render functions), `:1311`, `:1556` (the item record's `lane`), `:1096` (the notes master's 16:9 picture
  box). `R/pptx_read.py:162`, `:175` — read, not edited.
- **S3e — the PDF writer.** `R/pdf.py:96` (`PAGE_W`, `PAGE_H`), `:295-297` (`_py`, a static method on
  `PAGE_H`), `:628-722` (`_document`; MediaBox `:665`, `:702`; Kids and Count `:657`, `:664`), `:1042`,
  `:1133` (the two render functions), `:1121`, `:1327` (the Title). `R/pdf_read.py` — nothing. The 16:9 literal
  pins of both writers, which get 11 x 17 TWINS and are not parametrised: `T/test_pdf_export.py:450`, `:523`,
  `:555`, `:667`, `:775`, `:942`; `T/test_onepager_painters.py:217`, `:447`;
  `T/test_onepager_painters_render.py:376`; `T/test_onepager.py:400`; `T/test_onepager_fill_and_fit.py:547`;
  `T/test_onepager_links_console.py:152`, `:155`.
- **S4a — the record.** `R/session_payload.py:63-64` (`FORMAT`, `FORMATS`), `:109-125` (`record_format`,
  `check_format`; the sentence joins with " and " at `:123-124`), `:149-198` (`build_payload`), `:208-237`,
  `:314-336`, `:402-469`, `:497-569`; `W/onepager_actions.py:633-717` (`_payload_from_deck`; it stamps the
  format at `:706`), `:720-735` (`_record`). Pins: `T/test_session_payload_uid.py:150`, `:173`, `:301`,
  `:392-417` (`RECORD_2_1`), `tests/lodestar/test_lodestar_restore_api.py:274-289`,
  `tests/lodestar/test_lodestar_surface_uid.py:489`, `:511`; `lodestar/README.md:53-57`.
- **S4b — the seam and the exports.** `W/onepager.py:190-240` (the seam; the layout is built twice at
  `:225`, `:228`), `W/onepager_compare.py:164-207`; the 12 consumers — `lodestar/server.py:626`, `:629`,
  `W/lodestar_studio.py:260`, `:336`, `W/onepager.py:613`, `W/onepager_compare.py:680`,
  `W/onepager_actions.py:833`, `:867`, `:896`, `:931`, `:972`, `:996`; the exports `W/onepager_actions.py:821-949`
  (the file name from `lay.title` at `:854`, `:883`, `:918`, `:948`), the workbooks `:964-1012`, where a
  "Slides" table goes `:1015-1039`; the restore sentence `:553-585`.
- **S4c — the Polaris² pages.** `W/onepager.py:251` (`option_label`), `:589-590` ("… on one slide", pinned at
  `tests/web/test_onepager_page.py:77`), `:613`, `:643`, `:674` ("the slide: 16:9"), `:682-683` (one host,
  one blob); `W/onepager_compare.py:680`, `:713`, `:748`; `W/static/app.css:1221-1225`, `:1288` (the pick
  tag); `W/static/onepager_links.js`; `W/i18n.py`; `tests/web/test_onepager_compare_page.py:210` (three
  panels), `tests/web/test_ui_control_effect_census.py:326-331` (a new control on a censused page).
- **S4d — LODESTAR's studio.** `W/lodestar_studio.py:138` (`PageModel.layout`), `:239`, `:259`, `:645`,
  `:663-711` (the scrubber), `:777`, `:786-815` (`_panel`: ONE `#lsSlide`), `:1283` (step 2's form), `:1294`,
  `:1587` (`TOUR`, 7 steps — pinned at `tests/lodestar/test_lodestar_surface_uid.py:132`), `:1635`,
  `:1657-1743` (`studio_state`); `W/static/lodestar_studio.js:172-177`, `:242-265`, `:405-412`, `:502-504`,
  `:649-755`; `W/static/lodestar_studio.css:110`, `:202`, `:203`, `:303`, `:450`, `:459`;
  `W/lodestar_icons.py` (no chevron-left / -right in the sprite); `lodestar/server.py:582-632`
  (`/api/preview`); `W/onepager_actions.py:303`, `:426` (the silent title cut);
  `tests/lodestar/test_lodestar_studio_api.py:163` (the state's keys, a subset pin).
- **S5a / S5b — the removal.** `R/onepager.py:1630-1693` (`size_notes`, `left_off_note`,
  `legend_chips_note`, `left_off_subtitle`), `:1788-1816`, `:1885-1949`, `:2501-2508` (the two fields),
  `:2678`, `:2944-2958`, `:3014`, `:3047-3052`, `:3100-3101`; `R/onepager_compare.py:57-60`, `:91`,
  `:126-128`, `:142-143`, `:157-158`, `:1239-1248`, `:1665`, `:1679-1694`, `:1801`, `:1833`, `:1887-1888`;
  `R/pptx.py:47-51`, `:689-707`, `:726-741`, `:1033-1142`, `:1395`, `:1750`; `R/pdf.py:32-34`, `:87`,
  `:969-1039`, `:1125`, `:1331`; `W/onepager.py:38`, `:469-505`, `:652-653`, `:671`; `W/onepager_compare.py:61`,
  `:730`, `:745`; `W/lodestar_studio.py:50`, `:245-252`, `:295-296`, `:390-391`; `W/onepager_actions.py:34`,
  `:76`, `:569`, `:952-961`, `:977`, `:1001`. Tests: the kill map below (60 tests in 14 files), and the two
  browser tests that read `layout["left_off"]` (`tests/lodestar/test_lodestar_page_space_browser.py:195`,
  `tests/web/test_onepager_page_space_browser.py:219`).
- **S5c — item 18.** `W/lodestar_studio.py:1553`; `R/pptx.py:28-31`; `R/pptx_read.py:9-11`;
  `lodestar/README.md:46`; `tests/lodestar/test_lodestar_surface_uid.py:447-450`, `:463-466`, `:473-476`;
  the rule it must agree with, `T/test_pptx_libreoffice_interop.py:273`.
- **S8 / S9 / S10 — close-out.** `pyproject.toml:19`; `W/lodestar_shell.py:34`; `lodestar/README.md:5`, `:8`,
  `:17`, `:46`, `:49`, `:53-67`, `:181`; `docs/USER-GUIDE.md:277`, `:301-322`; `docs/DESIGN-SYSTEM.md:221`,
  `:242`, `:259-266`, `:273`, `:288`; `README.md:382`; `W/lodestar_launch.py:46-47`, `:54`, `:88`;
  `W/onepager_common.py:31`; `tests/lodestar/test_lodestar_launch.py:88`,
  `tests/lodestar/test_lodestar_surface_uid.py:17`, `:482-485`, `tests/lodestar/test_lodestar_pyz.py:553-554`,
  `:1156-1159`; `tools/lodestar/build_lodestar.py:41-73` (`MODULES`); `docs/STATE/HANDOFF.md:9`,
  `HANDOFF-ARCHIVE.md`, `SESSION-LOG.md`, `LESSONS-LEARNED.md`, `NEXT-SESSION-PROMPT.md:37`, `:40`, `:527`;
  `tests/test_state_docs.py`; `tests/installer/test_installers.py:74`, `:92`, `:126`, `:727`;
  `.github/workflows/ci.yml:113-196`, `:347`.

### The kill map (which tests each removed or changed thing turns red)

G6, generated: ONE mutant at a time on a scratch copy, over the 23 test files that reach or name the thing
(`ATTACK/G6-removal-pins/probes/mk_mut.py`, `kill.py`, `kill_lines.py`); baseline 743 passed, 0 red. `T/` is
`tests/reports/`, `tw/` is `tests/web/`, `tl/` is `tests/lodestar/`; the number is the test function's `def`
line at `742f8010` (all 176 checked), `xN` its parametrised cases. The mutants: `subtitle` (the count leaves
the subtitle) · `note` (`left_off_note`) · `size_left` ("does not fit one slide") · `size_dense` (Dense /
Extremely dense) · `reason` (`LEFT_OFF_REASON`) · `decknotes` (`left_off_text`) · `annex` (`_annex`) ·
`chipnote` (`legend_chips_note`) · `notice` (the page warning) · `xlsxnotes` (the workbook's lines) ·
`leadsentence` (`LEFT_OFF_LEAD`) · `countsall` (`SUMMARY_COUNTS_ALL`) · `lostsentence` (the restore clause) ·
`linkbottom` (`onepager_links.py:406`) · `leftfield` (`Layout.left_off` always empty) · `noyield` (the chips
always stay) · `legend_hold` (the legend only at 6.5) · `name7` (names never under 7) · `floor7` (the floor
pair alone) · `summary7` (box lines at 7) · `more` (both pointer strings reworded). It is a FLOOR, not the
whole list: the removal's mutants together are 60 tests in 14 files and all 21 are 98 in 20, but combined
variants fail more (103 / 108 / 142 in `tests/reports`, A12) and no browser module was mutated. The eight
sentence mutants together leave `tests/reports/test_onepager_page_space.py` green (87 tests): the population
oracle judges geometry, never a sentence.

- `annex` — 8 tests in 2 files: `T/test_onepager_painters.py` :778 x2, :801, :1093 x2, :1113;
  `T/test_onepager_painters_render.py` :360 x2
- `chipnote` — 7 tests in 2 files: `T/test_onepager_legend_caption.py` :138 x2, :251, :261;
  `T/test_onepager_painters.py` :1093 x2, :1113
- `countsall` — 2 tests in 2 files: `T/test_onepager_log_counts.py` :177;
  `tw/test_onepager_change_log_complete.py` :379
- `decknotes` — 14 tests in 3 files: `T/test_onepager_legend_caption.py` :261; `T/test_onepager_painters.py`
  :693 x2, :745, :778 x2, :801, :1093 x2, :1113; `T/test_onepager_painters_render.py` :360 x2, :380 x2
- `floor7` — 49 tests in 12 files: `T/test_onepager.py` :191, :200; `T/test_onepager_compare.py` :586;
  `T/test_onepager_compare_repeats.py` :412; `T/test_onepager_fill_and_fit.py` :185, :217, :550, :579 x2;
  `T/test_onepager_label_drop.py` :254; `T/test_onepager_label_ghost.py` :472, :598, :619, :648;
  `T/test_onepager_layout_rules.py` :167, :197, :217, :397 x3, :446, :476, :510, :544, :687, :714, :728;
  `T/test_onepager_legend_caption.py` :123 x4, :138 x2, :158 x2, :172 x2, :233, :251, :261;
  `T/test_onepager_links.py` :510, :532; `T/test_onepager_painters.py` :778, :1093 x2, :1136;
  `T/test_onepager_painters_render.py` :360, :424; `T/test_onepager_summary_fit.py` :213
- `leadsentence` — 0 tests in 0 files: none
- `leftfield` — 46 tests in 13 files: `tl/test_lodestar_surface_uid.py` :370 x2; `T/test_onepager.py` :200;
  `T/test_onepager_compare.py` :586; `T/test_onepager_label_drop.py` :197 x3, :254;
  `T/test_onepager_layout_rules.py` :397 x3, :421, :446; `T/test_onepager_legend_caption.py` :138 x2, :158 x2,
  :198, :214, :233, :251, :261; `T/test_onepager_links.py` :784; `T/test_onepager_log_counts.py` :143, :150,
  :157, :177, :238; `T/test_onepager_page_space.py` :131 x2, :139 x2; `T/test_onepager_painters.py` :235, :693
  x2, :778 x2, :801, :1113; `T/test_onepager_painters_render.py` :360 x2, :380 x2;
  `tw/test_onepager_change_log_complete.py` :379; `tw/test_onepager_surface_uid.py` :625, :672
- `legend_hold` — 3 tests in 2 files: `T/test_onepager_layout_rules.py` :476, :510;
  `T/test_onepager_legend_caption.py` :233
- `linkbottom` — 0 tests in 0 files: none
- `lostsentence` — 4 tests in 1 files: `T/test_session_payload_uid.py` :674, :808, :847, :866
- `more` — 9 tests in 5 files: `tl/test_lodestar_change_log_complete.py` :164;
  `T/test_onepager_layout_rules.py` :857; `T/test_onepager_log_counts.py` :150, :253, :315, :329;
  `T/test_onepager_summary_fit.py` :213; `tw/test_onepager_change_log_complete.py` :307, :379
- `name7` — 16 tests in 5 files: `T/test_onepager_label_drop.py` :254; `T/test_onepager_label_ghost.py` :568,
  :598; `T/test_onepager_layout_rules.py` :129, :167, :197, :217; `T/test_onepager_legend_caption.py` :123 x3,
  :138, :251; `T/test_onepager_painters.py` :429, :1093 x2, :1136
- `note` — 7 tests in 5 files: `tl/test_lodestar_surface_uid.py` :393; `T/test_onepager.py` :200;
  `T/test_onepager_compare.py` :586; `T/test_onepager_layout_rules.py` :421; `tw/test_onepager_surface_uid.py`
  :625, :672, :695
- `notice` — 6 tests in 4 files: `tl/test_lodestar_surface_uid.py` :370 x2;
  `T/test_onepager_legend_caption.py` :251; `tw/test_onepager_change_log_complete.py` :379;
  `tw/test_onepager_surface_uid.py` :625, :672
- `noyield` — 13 tests in 2 files: `T/test_onepager_legend_caption.py` :123 x4, :138 x2, :214, :251, :261;
  `T/test_onepager_painters.py` :1093 x2, :1113, :1136
- `reason` — 2 tests in 2 files: `T/test_onepager_layout_rules.py` :421; `T/test_onepager_links.py` :784
- `size_dense` — 4 tests in 3 files: `T/test_onepager.py` :191, :200; `T/test_onepager_compare.py` :586;
  `T/test_onepager_links.py` :510
- `size_left` — 11 tests in 9 files: `tl/test_lodestar_surface_uid.py` :370 x2; `T/test_onepager.py` :200;
  `T/test_onepager_compare.py` :586; `T/test_onepager_layout_rules.py` :421;
  `T/test_onepager_legend_caption.py` :251; `T/test_onepager_links.py` :784; `T/test_onepager_log_counts.py`
  :177; `tw/test_onepager_change_log_complete.py` :379; `tw/test_onepager_surface_uid.py` :625, :672
- `subtitle` — 7 tests in 5 files: `tl/test_lodestar_surface_uid.py` :370 x2; `T/test_onepager.py` :200;
  `T/test_onepager_layout_rules.py` :421; `T/test_onepager_log_counts.py` :157;
  `T/test_onepager_painters_render.py` :360 x2
- `summary7` — 10 tests in 7 files: `tl/test_lodestar_change_log_complete.py` :164;
  `T/test_onepager_compare_repeats.py` :412; `T/test_onepager_layout_rules.py` :819, :857;
  `T/test_onepager_log_counts.py` :329; `T/test_onepager_summary_fit.py` :213; `T/test_onepager_window.py`
  :289; `tw/test_onepager_change_log_complete.py` :307, :346, :379
- `xlsxnotes` — 3 tests in 2 files: `tw/test_onepager_change_log_complete.py` :379;
  `tw/test_onepager_surface_uid.py` :625, :672

### The stage plan (sequential; one stage is one self-contained step of 30–60 minutes)

Every stage: writes its notes file FIRST and appends each result as it lands; pushes a checkpoint commit
about every ten minutes and after every self-contained step; runs ONE pytest process and ONE browser at a
time, `tests/web` never as one process (chunks of 40 files at most); listens on no port from 8797 to 8813;
launches Chromium through `tests/web/browser_chrome.chrome_kwargs()` (python playwright's bare
`chromium.launch()` fails in this container); leaves an executable proof that was RED first. Authors: **O**
writes the instruments and never the layout; **L** the layout; **P** the painters; **W** the surface; **V**
reviews and edits nothing.

| stage | by | does | owns | the proof it leaves (red first) |
|---|---|---|---|---|
| S0a oracle-page | O | `w` / `h` required, `Expect.page`, R1–R6, an 11 x 17 hand-built twin | `T/page_space_oracle.py`, `T/test_onepager_page_space.py` | RED: with only `W`, `H` changed, 648 of 648 named (today 0); each of the 11 live page constants left at 16:9 named by its rule. GREEN: 0 of 1,296 layouts accused (pristine 16:9; the 13-global patch at 11 x 17) |
| S0b oracle-deck | O | the deck rules and the new slide rules of D9; hand-built twin decks | `T/deck_oracle.py`, `T/test_onepager_deck.py`, `T/page_space_oracle.py` | RED on the pristine population by D9's counts (chips 40 slides, year 8, floor 269 / 295 / 324 / 147, change 93, rows 36); every twin red by its rule's NAME and the clean twin green; a row dropped, a row twice, "all fits", a floor of 6.0 each seen. The population-deck tests carry ONE skip line each for S2 to delete |
| S0c population | O | appended cases (new seed), `Expect` with risks and links, a deck adapter, 11 x 17 subjects | `T/page_space_population.py` | the first 648 cases lay out to the same digests as before; each appended case reaches what it was added for ON THE PRISTINE TREE (a swimlane over 39 rows; a middle year band under its label; links that would cross; a change log that overflows) |
| S1a page-param | L | `Page`; six functions take it; the old names derived | `R/onepager.py`, `R/onepager_compare.py`; the stand-ins at `T/test_onepager_layout_rules.py:489`, `:595`, `T/test_onepager_log_counts.py:231-261` | 16:9 digests equal pristine on 648 / 648 (red control: one zone nudged); at 11 x 17, 0 faults under S0a and equal to the 13-global patch; one constant left behind → red by rule |
| S1b page-session | W | the setting in the protocol, snapshot, both sessions, the undo list (and its new pin), both cache keys, one action and route; no control yet | `W/onepager_common.py`, `W/state.py`, `lodestar/server.py`, `W/lodestar_history.py`, `W/lodestar_actions.py`, `W/onepager_actions.py`, the cache keys in `W/onepager.py` and `W/onepager_compare.py`, `W/app.py` | RED: after the page size changes the seam returns the SAME cached object; undo does not bring the size back; the new pin fails with one attribute removed. Then green; snapshot = protocol still green |
| S2a frame-reentry | L | a refactor: `fit_rows(floors, cap)`, a scene from a SELECTION of swimlane parts, a pinned frame, the whole list's lane index and colour | `R/onepager.py`, `R/onepager_compare.py` | with no deck asked, digests equal pristine on 648 / 648 at 16:9 and S1a's at 11 x 17 (red control); the One-Pager files of `tests/reports` green |
| S2b planner, Timeline | L | the planner (D2, D3, R2, the floor pair), `Deck`, the Timeline deck, `other_page`, ruling 4's refusal | `R/onepager.py` (+ the intake's refusal) | S0's Timeline deck tests un-skipped: 0 faults at both pages, every row and risk once, one time scale, the count tight and minimal; `git diff` of S0's files = the skip lines only; the 204 Timeline lists drawn at 7 pt or more equal 2.2's slide; mutants red by name (first-fit; a cut inside a label's rows; the label pinned at the floor); the build time measured and pinned |
| S2c Compare deck | L | the same for the Compare (boxes as 2.2's until S2h) | `R/onepager_compare.py` | the same on the Compare population, the 175 lists drawn at 7 pt or more equal to 2.2's slide; 0 rows missing on the appended tall cases |
| S2d names, legend, gap | L | names never under 7 with the no-broken-word column rule; the legend never stepped down, a long entry wrapped, the chips always in; the narrow gap repair | `R/onepager.py`, `R/onepager_compare.py` | RED first: 72 needlessly broken words; `compare-179`, `compare-197`. Then 0; the gap repair moves 0 of the 204 + 175 fitting pristine layouts (the blanket form moves 39 + 35 — the control) |
| S2e header, marks | L | the slide tag, the notes, the header fitted once per deck; `Lane.mark` / `part` / `more` | `R/onepager.py`, `R/onepager_compare.py` | S0's continuation rules green; ONE title size and ONE subtitle size per deck (red first: 8 decks differ); a one-slide deck paints no mark and its `title` is unchanged — the four window digests hold with `_ADDED_0546` stripped |
| S2f links | L | links routed once per deck; numbered stubs; the key in the legend zone inside the planner's fit; the deck's link notes | `R/onepager_links.py`, `_logic` in `R/onepager.py`, `_compare_logic` in `R/onepager_compare.py` | RED on S2c's tree: 38 crossing links dropped, "is on slide" sentences. Then every link whole or as one OUT and one IN stub; the planner called once per column and label (counted — no iteration) |
| S2g year labels | L | every year labelled (the outward rule; ruling 6's tiers); `year_label_box` | `year_labels` and `timescale` in `R/onepager.py`, `R/pptx.py:962-970` | `year_label_missing` red on 8 pristine slides → 0 at both pages, 0 new faults; the exporters' box width positive for a label outside its band (red: negative on `timeline-063`); the 40-year twin |
| S2h change log | L | boxes at 7 pt with the reserved pointer; the pointerless form deleted; rule L2; the change-log slides | `R/onepager_compare.py` | per swimlane, box lines + continuation entries = change-log entries, each once, the counts once (red first: 98 boxes with no pointer; 4 of 48 split swimlanes with counts on no box under the "first part" rule); every cell line inside its cell in all three width tables; the date-window twin and the no-Unique-ID twin |
| S2i raise (ruling 1) | L | design sizes to 7; the header zone and the exporters' footer row sized by the layout | `R/onepager.py`, `R/onepager_compare.py`, `R/onepager_links.py` | `text_under_floor` for EVERY text: red on 648 of 648, then 0; no header leaves its zone (red: `compare-285`); slides within the measured price |
| S3a LODESTAR painter | P | the new fields, the change-log slide, sizes' second copies, chip colour = band colour | `W/static/lodestar_slide.js`, the `.lss-*` rules of `W/static/lodestar_studio.css` | measured boxes = the layout's on a stated SAMPLE of decks at both pages (0 faults, 0 squeezes); chip fill = band fill for 14 swimlanes (red today: 11–14); `node --check` |
| S3b Timeline painter | P | the new fields | `W/static/onepager.js` | the same sample through `/onepager`'s script; `node --check` |
| S3c Compare painter | P | the new fields, the change-log slide | `W/static/onepager_compare.js`, `W/static/onepager_links.js` | the same; every change-log cell measured inside its cell in the page's face and in Arial |
| S3d deck writer | P | n slides, the slide size, the new fields, the change-log slide | `R/pptx.py` | 0 structural faults; given ONE slide, byte-equal to the 2.2 writer on a slide drawn as 2.2 drew it (red control: two slides differ); LibreOffice: n pages at the exact size, page k = slide k, 0 words off-page, the marking twice a page; the unchanged reader returns every item of every slide in order (red control: a text sort scrambles twelve) |
| S3e PDF writer | P | n pages, MediaBox and y flip from the layout, the new fields, the change-log slide | `R/pdf.py` | pdfinfo: n pages at the page's size; pdftotext: every model text found, 0 words off-page, the marking twice a page; the payload reader returns the record; a one-page file byte-equal to 2.2's for the same slide |
| S4a record | W | `page_size` through build, parse, tables, sheets, restore; ruling 2's format rule; `RECORD_2_2` | `R/session_payload.py`, `_record` and `_payload_from_deck` in `W/onepager_actions.py` | the default record byte-equal to pristine 2.2's (red when the key is always written); 11 x 17 round-trips through .pptx, PDF, .xlsx and a stripped deck; the 2.2.0 archive (from git) run on the REAL 2.3 exports — refuses by name what ruling 2 says it refuses |
| S4b seam, exports | W | the seam returns a `Deck`; four exports of n slides; the "Slides" table; the Notes without left-off lines | the seam in `W/onepager.py` and `W/onepager_compare.py`; `W/onepager_actions.py` | every slide-bearing request reaches exactly one deck seam, once (a spy; red for a consumer still on the old seam); export → restore gives the same deck at the same data date on a sample at both sizes — and a DIFFERENT one 120 days later with no data date set (the control that the claim is the narrow one) |
| S4c Polaris² pages | W | n slides in the one panel, the page-size control, the spill notice, the link picker across slides, i18n | the page bodies in `W/onepager.py`, `W/onepager_compare.py`; `W/static/app.css`; `W/i18n.py` | rendered in all four themes: n SVGs for n slides, each its layout's; the DESIGN-SYSTEM checklist; the pick tag at least 8 px at 1440 on both pages (red: 6.38); the air-gap and CSP tests |
| S4d LODESTAR studio | W | the pager, the page-size control, the notices, the stage's aspect, print on the page's paper, scrubber / full screen / demos on a deck, the title cut said | `W/lodestar_studio.py`, `W/static/lodestar_studio.js`, the stage rules of `W/static/lodestar_studio.css`, `W/lodestar_icons.py`, `/api/preview` in `lodestar/server.py` | in PIXELS: the page's corners inside the stage and the full-screen box at both sizes (red: −92.9 px); every slide reached by keyboard; a link picked FROM slide 1 TO slide 3 is recorded; print gives n sheets; the tour and state pins hold or move by name |
| S5a removal, consumers | W, P | the left-off notices, the workbook's lines, the restore clause, the deck's notes, the PDF's `_annex`; the old seam | `W/onepager.py`, `W/onepager_compare.py`, `W/lodestar_studio.py`, `W/onepager_actions.py`, `R/pptx.py`, `R/pdf.py` and the tests the kill map names | `grep` finds no caller of a removed name; each of the kill map's 60 tests gone or re-aimed BY NAME |
| S5b removal, layout | L, O | the old one-slide path, the ladders, the two fields; the oracle's left-off clause | `R/onepager.py`, `R/onepager_compare.py`, `R/onepager_links.py`; O: `T/page_space_oracle.py`, `T/test_onepager_page_space.py` | no slide's JSON has `left_off` or `legend_note`; the population at both pages 0 faults; `tests/reports`, `tests/lodestar` and the One-Pager files of `tests/web`, in chunks |
| S5c item 18 | W | four copies reworded, two assertions re-derived, a mutation twin | the four lines; `tests/lodestar/test_lodestar_surface_uid.py` | red with the 2.2 sentence put back, named by place; "unverified" in none of the six corpus texts |
| S6 review | V × 4 | a real server and their own workbook writer; ink boxes in Chromium on every painter at both sizes; the exports through LibreOffice and poppler, and the 2.2 program; the guards (each new rule's teeth on a mutated scratch copy; S0's files unchanged by L) | notes only | every finding with a reproducer |
| S7 fixes | — | ONE group of findings per stage | as each names | red first, per finding |
| S8a versions | W | 2.3.0, 1.0.301, the three version pins | `W/lodestar_shell.py`, `pyproject.toml`, the pins | the pins red on the old number, green on the new |
| S8b archive | W | `python tools/lodestar/build_lodestar.py`, once, after the last `src` edit | `lodestar/LODESTAR.pyz` | `--check` current; the four lockstep tests green; 54 members |
| S8c gate | — | the statics; the whole suite in chunks, nothing deselected | nothing | the sum of the chunks = the collected count; every red named in advance (4 installer lockstep, 2 state-doc version pins, 2 `pdfdetach`, the 3 container-font tests) or it is a failure |
| S9 documents | lead | the README, USER-GUIDE §12c, DESIGN-SYSTEM §7c; ADR-0546 (this file folded in and deleted); the handoff rotated; the session log; lessons; the kickoff prompt | the documents | `tests/test_state_docs.py`, the standing-rules guard, `tests/audit`, `tests/guards` |
| S10 packaging | lead | the wheel and the nine installers — LAST (the wheel's metadata embeds `README.md`) | the wheel, the installers | `tests/installer` green with 0 skipped (unshallow first); the wheel's files byte-equal to `src`'s |

### What the operator will see change (D8 draft)

- **Nothing is left off any more.** A list too big for one slide becomes a DECK. The subtitle's "N rows left
  off", the warning "Rows left off the slide", the deck's speaker notes and the PDF's extra page are gone,
  with the sentences "Dense" / "Extremely dense".
- **No label, swimlane name or change line under 7 pt** (they went to 3.4, 4.5 and 3.2). On the build's test
  population 269 of 648 slides drew labels under 7 pt; about 90 of those lists still fit one slide at 7, and
  179 become decks of two to five slides.
- **How much one slide holds now:** about 39 rows on a 16:9 slide for one swimlane and 35 for eight (it held
  115 and 102 at 3.4 pt); about 63 and 59 on an 11 x 17 page. A row is a line of the chart, not an item: a
  typical 16:9 Timeline slide holds 60 to 109 items.
- **A deck is laid out for reading, not filled to the brim** (flag — ruling 7): the fewest slides, then the
  largest label that still fits that many, the same size on every slide. Forty rows that miss one slide by a
  row draw as 20 + 20 at 13.5 pt, not 39 + 1 at 7 pt.
- **Every slide of a deck** says "slide k of n", "Continues on slide k+1" and "Continued from slide k−1",
  carries the same time scale (bars line up from slide to slide), the same swimlane column, the data-date
  line, its own legend, and the marking top and bottom.
- **Slides break between swimlanes.** A swimlane too tall for a slide is split and its later parts read
  "<name> (continued)". This costs a slide in about 7 % of decks against filling every slide to the last row.
- **One row can re-shape a deck.** A row dated far outside the others widens the time scale for every slide;
  the labels and even the number of slides can change. A row inside the plotted dates moves the labels by
  half a point at most.
- **A page-size setting on each page**: 16:9, or 11 x 17 in. When a 16:9 list spills, the page says how many
  11 x 17 pages it would take (79 of the 179 decks above fit ONE). Sizes are slide points: 7 pt is 7 pt on
  11 x 17 paper, in the PDF and in PowerPoint at 100 %; on the same screen an 11 x 17 slide is drawn at 78 %
  of a 16:9 slide's scale, and printed on Letter it is smaller than a 16:9 slide.
- **Compare: most decks end with "Change log (continued)" slides** (249 of 324 in the test population). At
  7 pt a CHANGE SUMMARY box holds about one line per row of its swimlane; what it cannot hold it points at —
  "+N more on slide m" — and the last slides list every such change by swimlane. A split swimlane's counts
  are written once.
- **The legend always keeps its swimlane colour chips** — those of the swimlanes on that slide (flag —
  ruling 5) — and takes the rows it needs; a very long entry wraps instead of shrinking the whole legend.
  LODESTAR's chips past the tenth swimlane now match their bands (they did not in 2.2).
- **Every year is labelled** (8 of 648 slides had a year with no label).
- **A logic link between two slides** is a numbered stub at each end with a line under the chart saying
  where it goes ("3  Structures · CDR to slide 2: Avionics · Software Build (FS)"). In the test population
  38 of 68 links in decks cross a slide break.
- **Exports:** the .pptx has n slides and the PDF n pages, each at the page's size; the Excel export loses
  the left-off notes and gains a "Slides" table. **Restore** brings back the lists, links, risks, settings
  and page size and lays the deck out AGAIN: the same deck when the data date is the same.
- **LODESTAR 2.2 and 2.3 files** (ruling 2): a 2.2 program refuses an 11 x 17 export by name; it opens a 16:9
  export of several slides as its own single slide, small labels and all.
- **If ruling 1 raises:** the legend, subtitle, month letters, data-date caption, box header and footers are
  7 pt too (they are 5 to 6.5 pt today), for about six more slides in 939.
- **Version 2.3.0.**

FLAGS (readings taken, each the operator's to reverse): the balanced deck (ruling 7); the slide's own legend
(ruling 5); "7 pt" in slide points on a 17 x 11 in sheet with 16:9 margins (ruling 3). F4 and F6 of ADR-0545
are reversed by this unit; F1, F2, F3 and F5 stand.

### UNVERIFIED (carried into ADR-0546 unless a stage settles it)

- **No painter has drawn a deck slide from a deck layout.** G1's verdicts rest on the model oracle; G2
  painted one-slide layouts at 11 x 17; G3's n-slide files were two one-slide layouts packaged together. S3
  and S4 settle it.
- **PowerPoint** with n slides and a 17 x 11 in custom size; **paper** (whether the marking strips print at
  100 %); Acrobat; Windows and macOS faces — ruling 8.
- From memory, not checked offline: the schema's slide-size range, and that PowerPoint's own "Ledger" preset
  is not 17 x 11 in (the reason to write no `type` attribute).
- **No stub, no key line and no outward year label has been painted by an exporter** (the outward label was
  rendered in LODESTAR only).
- The bound n ≤ 2 × row-fill − 1 (measured on 179 + 160 + 1 lists, not proved); the planner's time over the
  exhaustive ladder (the prototype searched 7 + 15 plans, not 7 × 15: 0.62 s at most, 0.18 s on average);
  one row pitch per deck (coded, not run).
- The change log under a date window, and for lists with no Unique ID column (D5).
- The attack ran in Chromium only, one viewport per probe; the Polaris² pages in Arial were not repainted at
  11 x 17; the browser test modules and `tests/web` were not run against any prototype.
- LibreOffice 26.2 (CI's): every render above is 24.2.7.

### Risks

1. **The container.** It has restarted five times (ADR-0545 records the first three); cause unknown. The
   stage rules above are the only defence: notes first, a checkpoint every ten minutes, one pytest and one
   browser, `tests/web` in chunks.
2. **The unit's size.** About thirty stages; ruling 1's RAISE adds two zones the layout must size (the
   header, the exporters' footer row). It is staged last among the layout stages so that it can be cut.
3. **Green that means nothing.** Today's oracle is blind to risks, links and the page's zones, and "the same
   author wrote the rule and the layout" is this repository's most-repeated defect: S0 before S1, a different
   author, every rule red first, and `git diff` proving the layout stages changed only skip lines.
4. **No painter has drawn a deck.** Every layout verdict rests on the model oracle; a deck slide, a stub, a
   key line, an outward year label and a change-log slide have never been painted by all the painters.
5. **Law 1 on paper.** The marking strips sit 1 pt from the page's edge: whether they print at 100 % on
   11 x 17 paper is unknown, and the change-log slide is a new page that nothing yet obliges to carry them.
6. **The operator's surprise.** Most Compare decks gain change-log slides; one far-dated row can re-shape a
   deck; an 11 x 17 slide is SMALLER on a screen and on Letter; a restore without a set data date can lay
   out differently; a 2.2 program opens a 16:9 deck as one slide of small labels. D8 says each; the PR must.
7. **Speed where it is felt.** The exhaustive ladder (up to 7 columns × 15 sizes) was not timed, and the
   scrubber lays the deck out on every step; a deck population also paints several times the slides in the
   browser job (the two page-space browser modules already take about 500 s here).
8. **Pins re-derived, not pasted.** About 100 tests in 20 files move by name, four digests among them, and
   114 more would fail if anyone parametrised the 2.2 tests over the page instead of giving 11 x 17 its own.
9. **The prototypes are in a scratch directory** that a restart clears: `apply_proto.py` (the deck),
   `prototype_page.py` (the page), `proto23.py` (n slides), `proto_log.py` (the change-log table). A stage
   that finds one gone builds from this contract, which is why the numbers are here.

## RULINGS (the lead's, 2026-12-01 — these OVERRIDE everything above them)

The lead read the whole of the amendments above before ruling. A stage reads this section FIRST. Where a
ruling is the operator's to reverse it says so, and a reversal is recorded HERE, dated, before the stage it
binds starts — a stage never takes a ruling from anywhere else.

1. **Text at a design size under 7 pt — (a) RAISE.** Every text painted on a slide is 7 pt or more, in slide
   points: the legend, the subtitle, the month and year labels, the data-date caption, the CHANGE SUMMARY
   header, the link tag, LODESTAR's legend "NEW", the marking strips, the source line and the read-me. Why: the
   operator named 7 pt the smallest readable size; an exception list of eight smaller texts contradicts it.
   Built LAST among the layout stages (S2i), after the deck is proven at the held sizes. If S2i does not
   close, the LEAD (not the stage) decides whether 2.3 ships with the design sizes HELD (never stepped down)
   and the raise as ADR-0546's first open item. The oracle's `text_under_floor` therefore has two tiers: A —
   labels, tags, swimlane names, change lines (its skip lines deleted by S2b–S2h); B — every text (its skip
   line deleted by S2i).
2. **The record's format — II.** Format 3 exactly when `page_size` is not the default; the reader takes 1, 2
   and 3. A 16:9 record stays byte-equal to 2.2's.
3. **The 11 x 17 page — (a).** The 16:9 furniture and margins on a 1224 x 792 pt sheet; sizes are slide
   points. Print-safe margins are NOT built; whether the marking strips print at 100 % on 11 x 17 paper is
   UNVERIFIED until the operator prints one (ruling 8).
4. **One indivisible unit taller than a slide — (a) refuse by name.** The intake (both programs, and a
   restore) refuses a list in which a swimlane name is longer than **500 characters** or an item name (task,
   milestone, risk) is longer than **1,000 characters**: the message names the sheet, the cell, the length
   and the limit, and nothing is cut. S2b PROVES the limits with worst-case twins — a list AT both limits
   (the widest glyphs; one unbroken word) plans with 0 faults on the 16:9 Compare page, a split included. If
   that proof fails the stage may LOWER a limit to a round number that passes, and says so in its hand-over;
   it never raises one. Past the limits no second sizing path exists.
5. **A slide's legend — (a) what THAT slide draws:** the chips of its own swimlanes, the symbols and risk
   entries of what is on it. "The legend always keeps its chips" is read so. (Flagged for the operator.)
6. **Long time scales — (a).** Named tiers, not a fit omission: months as names, then letters, then (past
   about 11 years) unlabelled ticks under labelled years; years on every band, and where a MIDDLE band is
   narrower than its label every k-th year, k the smallest that fits, never none. (Flagged for the operator.)
7. **OPERATOR'S — taken as (a) balanced until they say otherwise:** the fewest slides, then the largest
   label that keeps that count. Told to the operator on 2026-12-01; a reversal is recorded here before S2b.
8. **OPERATOR'S — PowerPoint and paper.** At close-out the lead hands the operator one three-slide 11 x 17
   export; every item is UNVERIFIED in ADR-0546 until they report.

**Rulings on what S0a and S0b left open (2026-12-01, 22:50Z).** 9 to 13 are OWED BY THE INSTRUMENTS: an O
stage adds each as a rule with a red twin and a clean twin (S0-fix, else the first O stage after it) before
the layout stage it binds.

9. *S0a's two open items* are settled as S0b's Field contract has them: a deck slide's header edge is judged
   from the marks' own ink (not from a field the layout states), and the three painter-only sizes are layout
   fields — `year_pt`, `sum_head_pt`, `caption_pt` — optional until the raise, REQUIRED under tier B; the
   painters read them from S3a on and their own copies go.
10. *`Deck.other_page` IS judged* (kind `other_page_wrong`): on a 16:9 deck of more than one slide it is
    `["11x17", n]` with n the slide count of the SAME list's 11 x 17 deck (the adapter builds both pages);
    on a one-slide 16:9 deck and on every 11 x 17 deck it is `None`.
11. *A slide's legend is exactly what the slide draws* (ruling 5, both ways): an entry for a kind of thing
    not drawn on that slide is a fault, and a kind of thing drawn with no entry is a fault — chips, shapes,
    the data-date line, risk entries, the NEW / REMOVED / prior marks alike.
12. *The subtitle's TEXT is the deck's:* the same on every slide of a deck, change-log slides included.
13. *A legend row wraps only when the next entry does not fit before the content's right edge* (`w − 16`): a
    legend wrapped short of it is a page fault (a 16:9 width left on an 11 x 17 page).
14. *Accepted as S0b stated them:* the names its Field contract fixes beyond the lead's table
    (`LABEL_LADDER` beside the existing `GUTTERS`; a LogSlide's and a box's fields; a wrapped legend line
    pitch of `legend_pt + 4.5`; the 12-pt gap before a deck's marks); the count judged tight to ONE row; tier
    A of `text_under_floor` holding the texts 2.3 adds (deck marks, link key lines) and a change-log slide's
    texts from S2h; `rows at least 1.5 × the label apart` asked of a one-slide deck too.

**Rulings on what S0c left open (2026-12-02, 01:10Z).** 15 is OWED BY THE INSTRUMENTS (an O stage, before
S2g); 19's two repairs are owed by the O stage that follows V0 (S0-fix, else the first O stage after it).

15. *DISPUTE 1 (S0c) — a year label and the data-date marker in one MIDDLE band.* S0c is right that
    `year_label_missing` and `marker_on_text` cannot both hold there; the contract was silent. Shipped 2.2
    LEFT THE LABEL OFF when it could not stand clear of the marker inside its own band (`year_labels`: "a
    band with no such room on either side draws no label") — the habit the operator reversed. So: **the
    label is always drawn.** Measured by the lead on the tree as 2.2 shipped it, 16:9, all 697 population
    lists (`LEAD.md`, probe 1): 2.2 leaves the marker's band bare on SIX slides — three EDGE bands
    (timeline-042, -063, -298: the first band of 4 or 5, each with a month label inside it) and three
    MIDDLE bands (timeline-A20-years-40, timeline-A28-years-44, compare-A19-years-38: no month label).
    - An EDGE band is already settled by D7 as amended: the label runs OUTWARD past the chart's edge,
      keeping the marker's clearance. The marker does NOT yield there (a month label stands under it). An
      edge band where the outward rule finds no place is OPEN FOR THE LEAD.
    - A MIDDLE band that the scale labels (ruling 6's tier may leave it bare: S2g is free to choose the
      phase that does) and that has room beside the marker: the label moves aside, as in 2.2.
    - A MIDDLE band the scale labels with NO such room: the label keeps its place and the MARKER yields —
      there the data-date line, and LODESTAR's head with it, start at the FOOT of the year row (`YEAR_Y1`)
      instead of its top. The layout states it: `today_y0`, the y the line and the head start at (the year
      row's top otherwise), and `today_gaps` covers the year row there, so that a painter that only honours
      gaps draws it right.
    The instruments (an O stage, before S2g): `year_label_missing` has NO exemption for the marker's band;
    `marker_on_text` and `today_line_on_text` judge the head and the line from `today_y0` (absent = the
    year row's top until S2g's gate is on, REQUIRED from it); twins — the stuck middle band bare is red
    (`year_label_missing`), its label under a head in the year row is red (`marker_on_text`), with
    `today_y0` at the row's foot it is clean; a lowered head over a month label is red (`marker_on_text`).
    S2g builds it and MEASURES on the full population at both pages that no month label stands under a
    lowered head (a stuck MIDDLE band is a whole year under 52 pt wide, so a month is under 4.4 pt and
    carries no label — arithmetic, confirmed on the three 16:9 cases, UNVERIFIED on 11 x 17 until S1a); a
    case where one does is OPEN FOR THE LEAD, never worked around. S3a moves LODESTAR's head to
    `today_y0`; each other painter stage PROVES on a stuck-band deck that honouring the gap is enough.
    (Flagged for the operator in D8: on a long time scale the red marker starts one row lower rather than
    a year going unlabelled.) *What fell (QC-3):* the lead's first wording of this ruling let the marker
    yield in EVERY stuck band, on the arithmetic that a stuck band has no month label; probe 1 refuted it
    for edge bands within the hour, before any stage had read it.
16. *The 18-to-20-pt year band* — a defect of SHIPPED 2.2 the instruments found (`YEAR_MIN_BAND` 18.0
    against a 20-pt label: the year labels of a 36-to-46-year scale overlap by 0.15 to 1.9 pt of advance
    box). S2g's tier is decided by the label's own width and the air the oracle asks, never by
    `YEAR_MIN_BAND`. ADR-0546 names it; whether the INK touched in 2.2 is UNVERIFIED and need not be settled.
17. *Accepted as S0c stated them:* ruling 10 judged by `other_page_faults` in the test module (it needs
    both pages' decks; it stays there); who owes what where the stage plan is silent (2.2's slide rules and
    R1-R5 the planner's from the first deck; `label_not_by_own_shape` S2d's; every fault on a change-log
    slide S2h's; a text fault between year labels alone S2g's, of legend entries alone S2d's;
    `text_under_floor` by role; `field_missing` by field); the kinds of rulings 11 and 13 owed by S2d, of 12
    by S2e, of 9 by S2i; the default run a SAMPLE (60 of the first 648 and every appended case).
18. *Who runs what in full.* A layout stage's own proof is the FULL population at both pages
    (`LODESTAR_DECK_POPULATION=full`), its count and its runtime in the hand-over. The FULL minimal-count
    sweep (`LODESTAR_DECK_SWEEP=full`, about a hundred plans a deck) is run once — by S2b for the Timeline
    decks, by S2c for the Compare decks — when the measured planner time puts it under about an hour;
    otherwise on the largest stride that fits an hour, the stride and the count stated, and V-layout sweeps
    a DIFFERENT stride. The gate between stages runs the default sample (a regression net, not a proof);
    the last gate of the build (S8c) runs both in full.
19. *Two repairs of the instruments* (role O): `deck_oracle` matches a count fragment as a squashed
    SUBSTRING ("slipped 1" inside "slipped 12") — it matches the whole number, with a twin red by
    `counts_not_once` and its clean twin; and `minimal_faults` takes a `judge=` parameter instead of the
    test module patching `deck_oracle.judge`.
20. *The known answers and the raise.* The capacities the known answers hold S2b to (39 rows a 16:9 slide
    at 7.0; 63 on 11 x 17) are read off the lanes zone the deck states. If S2i's raise shrinks that zone so
    that one of them goes red, S2i returns it as a DISPUTE with the measured zone; the arbiter re-derives
    the answer from the new zone only with the lead's word, and D8 tells the operator the new capacity.
21. *Stability (A7, 3) and the slide-count bound (A8)* are statements D8 makes to the operator, not gates:
    S2b MEASURES both on the full population (the row-added-inside-the-span claim on at least 200 one-row
    additions over 20 lists) and reports the numbers; D8 says what was measured. The one-pair test stays
    as a smoke test.
22. *The build's notes are evidence* — probe sources as they were run, output as it was printed — and ruff
    0.16 formats python fences in Markdown. `pyproject.toml`'s `[tool.ruff.format] exclude` therefore names
    `docs/STATE/lodestar-2.3-build/*.md` beside `audit/*.md` for the length of the build (the repository's
    own rule: a formatter never edits evidence). The close-out (S9) removes the entry with the directory.

**Rulings on V0's review of the instruments (2026-12-02, 02:05Z).** V0's sixteen findings of substance are
S0-fix's (each settled from the contract's own words: D2's "rows FILL each slide's lanes zone", D5, D7 and
the rulings above). What follows is the lead's, for the O stage AFTER S0-fix (S0d) unless it says otherwise.

23. *One fit tolerance, and no answer on a boundary.* A fit comparison — the planner's and the oracles'
    alike — uses ONE stated tolerance: the O stage names it in the Field contract (from the tolerances the
    page oracle already uses) and the planner states the same number as a constant of its own, held equal by
    a test. A known answer never rests on less than 0.25 pt either way: `timeline-A11-half-4x21` on 11 x 17
    (0.0000 pt to spare, V0-19) is moved off its boundary.
24. *What a painter DREW* (V0-13): the instruments that judge the five painters' output — the marking twice
    a page, every furniture text at 7 pt or more, the source and read-me lines, a deck judged from the DRAWN
    boxes at both pages — are written by an O stage at the head of B3 (**S3o**), one skip line per painter
    stage S3a … S3e. Neither S0-fix nor S0d builds them.
25. *The old seam and the population* (V0-15): `pop.build` and seven test modules reach the ONE-slide seam.
    **S5b1 (O) runs BEFORE S5a** and, besides deleting the oracle's left-off clause, re-points them to the
    deck seam — or retires a one-slide family that a deck family provably subsumes, the proof in its notes —
    so that S5a can remove the old seam.
26. *The Field contract is what the builders build to* (V0-20): where its words and a rule differ — V0 lists
    eight places — S0d makes them ONE before S1a starts; the contract's decisions and the rulings above say
    which side moves, and a point they do not settle is OPEN FOR THE LEAD. The same stage takes V0's other
    nits: V0-17 (`check_instruments.py`: a builder's one allowed change to an instrument is the deletion of a
    line that IS a skip line whose reason names that builder's own stage — not any line containing "skip"),
    V0-18 (a slide with a field missing is still judged by every rule that does not need the field; a
    wrong-typed field is NAMED, not raised), V0-19 (ruling 23) and V0-21 (no bound read from the layout's own
    word without a cap; a slide with no year band is a fault).

**Rulings after the attack on the lead's own plan for the layout stages (2026-12-02, 03:00Z).** Two agents
attacked the gate and the layout workflow before either ran (QC-3): 48 findings, both fell as written
(`lodestar-2.3-build/GATE-V2-SPEC.md` rebuilds the gate). What the attack changes in the CONTRACT:

27. *The old one-slide path is FROZEN until its removal.* The defaults above already say it — "kept BESIDE
    the deck path, untouched and green, until every consumer has moved" — and other sentences pulled the
    other way ("`FLOORS` become …", "R2 everywhere"). Read them so: from S1a until the stage that removes
    it, the 648 first population lists through the OLD seams (`onepager_layout`,
    `onepager_compare_layout`) keep 2.2's answer field for field; an added field is not a change. Every rule
    2.3 adds — the floor pair, R2, the names, the legend, the year labels, the boxes, the raise — lives in
    the DECK path; a helper both paths share takes a parameter whose default is 2.2's behaviour. The gate
    MEASURES it at every stage (`frozen648.py`). So a 2.2 test that turns red before the removal is the
    stage's own defect, never "owed": the only reds a stage may owe without the lead's word are the archive
    lockstep (S8b), the installers (S10) and the state-doc pins (S9). How a ONE-slide deck differs from
    2.2's slide is stated by each stage as a MEASURED count with the cases named (the counts above — R2's
    36, the year labels' 8 — are testimony); the gate reports the number at every stage.
28. *S2b is cut in three.* **S2b** the planner and the Timeline deck; S2c the Compare deck (S2b's names, its
    hook and its budget restated for the Compare; ruling 10's test for the Compare is S2c's); **S2j** the
    refusal — ruling 4 at the intake of both programs and at a restore (`restore_export`), nothing loaded in
    a refused slot — a lowering of a limit being an arbiter's edit of the population's two constants with
    the lead's word; **S2m** the measurements (role V: it edits nothing) — the FULL population at both pages
    and both kinds, the minimal-count sweep at the largest stride that fits ninety minutes, ruling 21's
    stability and bound — where a rule broken is a finding that stops the run for the lead. Order: S2b, S2c,
    S2j, S2m, then S2d … S2h. S0d owes the instruments for it: the refusal family behind its own switch
    ("deleted by S2j …"), tests through LODESTAR's own session and through a restore (V0-14), and a stride
    value for `LODESTAR_DECK_SWEEP`.
29. *Who owns what in the layout stages.* Every S2x builder owns the three layout modules —
    `reports/onepager.py`, `reports/onepager_compare.py`, `reports/onepager_links.py` — and beyond them only
    what its row names: S2b and S2c the one thin seam function each (and its own cache slot — never the old
    seam's: one product test calls both seams on one session and gets a layout from one and a deck from the
    other); S2g `year_label_box` in `reports/pptx.py` and its caller in `reports/pdf.py`; S2j the intake's
    and the restore's refusal. The walls stay: the instruments, the five painters, the page bodies, the
    exports, the web surface beyond those named functions. The gate names a file touched outside them.
30. *S2g and the exporters' year-label box.* For every label 2.2 could place (inside its own band) the box
    `year_label_box` returns is 2.2's, so a slide drawn as 2.2 drew it still exports byte-equal; only a label
    that leaves its band (the outward rule) takes `label_x` ± half the label, never a negative width. Both
    layouts state `today_y0` (ruling 15: a stuck MIDDLE band exists on a Compare — compare-A19-years-38).
31. *S2i is not in the first run of the layout stages.* The raise needs "the exporters' footer row sized by
    the layout", and the footer — the source line, the read-me, the foot marking — has no field, no rule and
    no input today (its text is composed by the caller and handed to the exporter). The lead owes a ruling
    on the footer zone's fields and on who supplies its text; then an O stage **S2o** (R4 reads the field;
    S2i's switch split in two — tier B, and "no fault of any kind" with the unfiltered sweep, so that a HELD
    2.3 can still throw the second); then S2i, whose commits form one range that can be reverted whole if
    the lead rules HOLD; then the review of the layout. The first run ends at S2h.
32. *How a stage reports* (the workflow's rules, binding on every stage from S0d on): its declarations live
    in a committed file, `lodestar-2.3-build/declared/<stage>.json`, kept as it works (the gate reads the
    file; nothing is re-typed); a DISPUTE travels with status "done" — the stage finishes and commits
    everything the dispute does not touch — never with "blocked"; an open item names the STAGE it blocks,
    and the run stops before that stage; an arbiter says whether its verdict LOOSENS a rule, and a loosening
    stops the run for the lead before anything builds on it.
33. *`Deck.links` and `Deck.notes`* are not read by the oracle (Field contract). S0d states in the Field
    contract what each carries, or that it is an empty list until S4b; a builder does not invent their rows.

**The defaults taken from the measurement all stand**, with one addition — the planner's budget: S2b
measures the exhaustive ladder first. It stays exhaustive when the largest population list is planned in
0.5 s or less at each page in this container; otherwise a pruned search is allowed ONLY together with a
test that it returns the exhaustive answer on every population list at both pages (monotonicity is measured,
not proved).

### Names fixed by the lead, beside the table above

- `reports/onepager.py`: `Page`, `PAGE_16X9`, `PAGE_11X17`, `PAGES` (a mapping `"16x9"` / `"11x17"` → the
  page); `Deck`; `build_deck(...)` — `build_layout`'s arguments plus the keyword `page: Page = PAGE_16X9`;
  `deck_json(deck)` (plain dicts, as `layout_json`).
- `reports/onepager_compare.py`: `build_compare_deck(...)` — `build_compare_layout`'s arguments plus `page`;
  `LogSlide`.
- The web seams, created THIN beside the old ones by S2b and S2c (the page size read from the session) and
  made THE seam for every consumer by S4b: `web/onepager.py::onepager_deck(st, today, prepared=None)` and
  `web/onepager_compare.py::onepager_compare_deck(st, today, prepared=None)`, each `Deck | None`. The
  population's deck adapter calls these two and nothing else.
- Every slide object carries `kind`: `"list"` (a `Layout` / `CompareLayout`) or `"log"` (a `LogSlide`).
- What the table leaves open (the exact JSON of a `LogSlide`'s columns and rows, of a stub, of a box's shown
  entries) is fixed by S0b in a section it APPENDS to this file, "### Field contract (S0b)" — as little as
  its rules need, inside the names above. The layout builds to it.

### The lead's changes to the stage plan

- **Five workflows, the lead between them:** B1 the instruments (S0a, S0b, S0c, then V0 — an attack on the
  instruments' own teeth); B2 the layout (S1a, S1b, S2a … S2i, then V-layout — a review BEFORE any painter is
  written); B3 the painters and the surface (S3a, LOOK — a rendered deck is looked at — S3b … S3e, S4a … S4d);
  B4 the removal, the review and its fixes (S5a, S5b1, S5b2, S5c, S6, S7); B5 the close (S8a, S8b, S8c; then
  the lead's S9 and S10).
- **Roles:** O writes the instruments and never the layout; B builds (the table's L, P and W); V reviews and
  edits nothing. Every stage is a fresh agent.
- **Instrument files** — `tests/reports/page_space_oracle.py`, `tests/reports/deck_oracle.py`,
  `tests/reports/test_onepager_page_space.py`, `tests/reports/test_onepager_deck.py`,
  `tests/reports/page_space_population.py`: a builder deletes a skip line in them and NOTHING else. A rule a
  builder believes wrong goes into its hand-over as a DISPUTE (the rule, a reproducer, the contract's words);
  an arbiter (role O, a fresh agent) settles it — it changes the instrument, red first, or returns the
  finding to the builder. `docs/STATE/lodestar-2.3-build/check_instruments.py` (written by S0b) reads the
  commit history and names any commit that broke this.
- **S5b is two stages:** S5b1 (O) deletes the oracle's left-off clause; S5b2 (B) removes the old path.
  *Changed 2026-12-02 (ruling 25):* S5b1 runs BEFORE S5a and re-points the population off the one-slide seam.
- **Two more O stages** (2026-12-02): **S0d** after S0-fix (rulings 23 and 26, and whatever S0-fix returns
  open), then a re-review of what S0-fix and S0d changed, BEFORE S1a; **S3o** at the head of B3 (ruling 24).
- **The order of the layout stages** (2026-12-02, rulings 28 and 31): S1a, S1b, S2a, S2b, S2c, S2j, S2m,
  S2d, S2e, S2f, S2g, S2h — the first run; then the footer ruling, S2o, S2i, and the review of the layout.
- **Notes** are written to the scratch directory while a stage works and COPIED to
  `docs/STATE/lodestar-2.3-build/<stage>.md` at every checkpoint commit; that directory is deleted at
  close-out with this file.
- **Commits** start `LODESTAR 2.3 <stage>:`. The lead may commit a running stage's edits as
  `LODESTAR 2.3 LEAD-checkpoint(<stage>):` — so a proof about who changed what is run on commit ranges,
  never on the working tree.
- **S2b and S2c also own the thin web seam** named above (`web/onepager.py`, `web/onepager_compare.py`: the
  one new function each).
- **The gate between stages** (the lead's instrument, `docs/STATE/lodestar-2.3-build/gate.py`, added
  2026-12-02; proven red and green on a scratch mini-repository, 14 cases): a stage's "done" is testimony,
  so after every builder stage a fresh agent runs the SAME population of test files on the COMMITTED tree
  (every `tests/**/test_*.py` whose text names the One-Pager, LODESTAR, the deck or PDF writer, the record
  or an instrument — 78 files on 2026-12-02) and compares every test with the last accepted gate. A builder
  therefore DECLARES in its result: (a) `changed_test_files` — EVERY file under `tests/` (and any
  `conftest.py` or pytest configuration) it added, changed or deleted, with why; for a test removed, renamed
  or re-aimed, the contract paragraph that changes what the test pinned (the gate names any such file left
  off the list, so every edit of a test is on a list the reviewers read); (b) `owed_reds` —
  every test it turned red that a LATER stage's work turns green again (a painter that does not draw a new
  field yet; the archive lockstep until S8b), with that stage's id and how it knows. Anything else red,
  newly skipped or gone is the stage's own, fixed before the next stage starts. A red is never "fixed" by a
  skip, an xfail or a deletion; the five instrument files stay role O's.

### Field contract (S0b)

Written by stage S0b (role O) BEFORE its rules, from the amendments and rulings above: the exact JSON that the
deck oracle (`tests/reports/deck_oracle.py`) and the 2.3 slide rules (`tests/reports/page_space_oracle.py`) READ
where the table "The layout's new fields" leaves it open. The layout stages build to it. Every field named here
is REQUIRED where it is said to stand — a missing field is `field_missing`, never a pass — unless it is marked
*optional*. "JSON" is what `deck_json(deck)` returns (plain dicts, as `layout_json`); the oracle reads the
dataclass alike. A rule a builder believes wrong is a DISPUTE for an arbiter, never an edit.

**The deck** — `{"page_size", "slides", "label_pt", "lane_col_x1", "links", "link_notes", "notes", "other_page"}`.

- `page_size` — `"16x9"` | `"11x17"`. `slides` — the list slides in order, then the change-log slides; never
  empty. EVERY slide object has `kind` (`"list"` | `"log"`), `w`, `h`, `page_size`, `slide` (k, from 1), `slides`
  (n = `len(deck.slides)`, change-log slides counted) and `deck_marks`.
- `label_pt`, `lane_col_x1` — the deck's ONE label size and ONE name column: every list slide's own `label_pt`
  and `lane_col_x1` equal them, and no item carries a `label_pt` of its own.
- `link_notes` — one sentence per link NOT shown anywhere in the deck; none for a link that is shown; none that
  says "is on slide". A slide's own `link_notes` holds nothing the deck's does not.
- `links`, `notes`, `other_page` — NOT read by the oracle (it finds every link on the slides themselves).

**A list slide** (`Layout` / `CompareLayout`, `kind: "list"`) — every 2.2 field, and:

- `items[].lane`, `summaries[].lane` — the POSITION of the band in THIS slide's `lanes` (all five painters read
  `lanes[p.lane]`). `lanes[].index` and `lanes[].color` are the WHOLE LIST's: the same on every slide a part of
  the swimlane is on; `index` is the swimlane's place in the list's own order (first seen: the rows, then the
  risks).
- `lanes[].mark` (`""` | `"(continued)"`), `lanes[].part` (0, 1, 2 …), `lanes[].more` (bool — a later part
  follows). `lines` spell `name` and then, on a later part, the mark — whole, after the name's last word or on a
  line of its own. A later part is the FIRST band of its slide and continues the LAST band of the slide before.
- `legend[].lines` — *optional*. When present and not empty they are painted instead of `label` (joined, they
  spell it): line j on the baseline `y + j × (legend_pt + 4.5)`, the text 13 pt right of `x`. A chip
  (`kind: "lane"`) carries its band's own name and its band's `color`: one chip per band of THIS slide, none for
  a swimlane that is not on it (ruling 5).
- `deck_marks` — `[{"kind": "slide" | "continues" | "continued-from", "lines": [...], "x", "y", "size",
  "anchor": "start" | "middle" | "end"}]`; `[]` on a one-slide deck. `y` is the first line's baseline; line j
  stands `j × 1.2 × size` lower. Joined, the lines read exactly `slide 2 of 3`, `Continues on slide 3`,
  `Continued from slide 1` (the slide's own numbers). Every painter sets a mark at exactly `size`, with no
  export factor — IBM Plex Mono in LODESTAR, Helvetica in the exporters and on the Polaris² pages; the oracle
  sizes it in both. THE HEADER'S EDGE on a deck (R6): let M be the leftmost ink of any mark on any slide of the
  deck; a title or subtitle line that breaks although its next word would end left of `M − 12` is
  `header_short_of_edge` on that slide, and a header line that reaches a mark is `text_on_text`.
- `link_key` — `[{"number": int, "lines": [...], "x", "y", "size"}]`, one per stub on the slide: start-anchored
  at `x`, first baseline `y`, line j `j × 1.2 × size` lower, in the legend's faces (IBM Plex Sans 400 /
  Helvetica) at `size`, inside the legend zone (under the rule; ink no lower than `h − 17.5`). Joined, the lines
  read `<number>  <own swimlane> · <own item> to slide <m>: <other swimlane> · <other item> (<type>)` for an OUT
  stub and the same with `from slide <m>` for an IN stub: both names whole, `m` the slide the other end is on.
- A STUB is an entry of the slide's `links` whose `kind` is `"stub-out"` (on the predecessor's slide) or
  `"stub-in"` (on the successor's): `pred`, `succ` (the link's two item keys), `shaft` (two points), `head`
  (three points, the tip first), `tag` (the link's NUMBER as text: its place, from 1, in the operator's list of
  links), `tag_x`, `tag_y`, `tag_anchor`, `tag_pt`. An OUT stub's shaft starts on its predecessor's shape; an IN
  stub's tip touches its successor's. A link with both ends on ONE slide is drawn whole there, as 2.2's entry.
- `summaries[]` (Compare) gain what the box shows of its swimlane's change log:
  `head` (int — how many leading lines of `lines` are the box's head: the counts and worst slip, or a later
  part's marker `(continued from slide k)` / `(counts on slide k)`); `counts` (bool — the head states the
  swimlane's COUNTS; true in exactly ONE place per swimlane of the deck — a box, or a change-log group row);
  `entries` (`[{"uid", "name", "n"}]` — the change-log entries the box shows IN FULL, in the order shown: the
  entry's Unique ID as its sheet prints it (`""`: none), its item's name, and how many lines of `lines` are its
  own; they follow the head with nothing between); `more` (int N ≥ 0), `more_slide` (m), `more_slide_to` (n ≥ m;
  both 0 when N is 0). When N > 0 the LAST line is the pointer — ONE line reading `+N more on slide m`
  (`on slides m–n` when the group crosses slides; a one-line box: `<…> · +N on slide m`) — so
  `len(lines) == head + Σ n + (1 if N else 0)`. An entry's lines carry its item's whole name and every signed
  day figure of its change (`+48 cal d`). A box shows only entries of rows drawn in its own band on its own
  slide. For every swimlane the deck draws: the entries its boxes show and its entries on the change-log slides
  are, together and each once, its entries of the WHOLE comparison's change log (a date window narrows the
  slide, not the log — 2.2's pin); Σ N over its boxes is the number of its entries on the change-log slides; and
  m (n) is the slide on which its group there begins (ends). No line of a box says "in the change log".
- *optional — read by `text_under_floor` in place of the oracle's copy of a 2.2 painter's size:* `year_pt` (7),
  `sum_head_pt` (5.5), `caption_pt` (6): the sizes of the year labels, the CHANGE SUMMARY head and the
  data-date caption. S2i's "every text" proof needs the LAYOUT to state them: no layout edit can move a size
  that only a stylesheet carries.

**A change-log slide** (`LogSlide`, `kind: "log"`) — `w`, `h`, `page_size`, `slide`, `slides`, `deck_marks` (its
slide tag; no continuation note); the header as a list slide's (`title`, `title_lines`, `title_y`, `title_pt`,
`subtitle`, `subtitle_lines`, `sub_y`, `sub_pt`; `title` begins `Change log (continued)`); `x0`, `x1` (the
content's left edge, where the header starts, and its right edge, `w − 16`); `size` (every line of the table, in
points: 7 or more); `pitch` (line pitch in em of `size`: 1.25 or more); `head_y` (the baseline of the column
heads); and:

- `columns` — `[{"block": int, "key": "uid" | "item" | "change", "label", "x0", "x1"}]`, each block's three in
  that order. `x0`..`x1` is the CELL: a line of the column starts at `x0` and its ink ends by `x1` in every face
  it is set in (IBM Plex Mono and Helvetica; column heads and group rows also Helvetica-Bold). The column's head
  is `label`, on `head_y`.
- `rows` — in reading order, each `{"kind", "block", "y", "swimlane", "color", …}`: `y` is the baseline of its
  first line, line j `j × pitch × size` lower; a row is as tall as its longest cell; rows of a block do not
  overlap; no table ink above the column heads or lower than `h − 17.5`.
  - `kind: "group"` — `lines` (painted across its block, from the block's first `x0` to its last `x1`),
    `continued` (bool), `more` (int), `counts` (bool). A swimlane's FIRST group row (`continued` false) spells
    its whole name and `N more than its box holds (slide k)` — `slides k–m` when its bands are on several —
    with N = `more` = the entries listed under it in the whole deck, and carries the swimlane's counts when
    `counts` is true. A group that goes on in another block or on another slide begins there with a group row
    again, `continued` true, spelling `<name> (continued)`. A group row is never the last row of a block, and
    every entry stands under a group row of its own swimlane in its own block.
  - `kind: "entry"` — `cells`: three lists of lines, `[uid, item, change]`, each spelling its text whole: the
    entry's Unique ID (an entry with none: the one line `—`), the item's name, and the change as the Excel
    export's "Change log" table has it (`ChangeEntry.text`).
  - `swimlane` is the swimlane's own name, `color` its band's `color`; the groups stand in the list's swimlane
    order.
- A Timeline deck has no change-log slide; a Compare deck has one or more exactly when a box has `more` > 0.

**The plan's arithmetic** (what "tight" and "minimal" are judged against). At the deck's label size L the rows
of a list slide are at least `1.5 × L` apart (`row_h ≥ 1.5 × label_pt`, on a one-slide deck too). A band is
`rows × row_h + 5` tall — `rows` the rows its items are packed into, or for a band bound by its NAME the
(fractional) rows its name needs — bands 2 pt apart, together filling the lanes zone to `lanes_y1`. A slide is
FULL when its bands at `1.5 × L` leave less room than the next unit needs at `1.5 × L`: the next WHOLE swimlane
(with the legend rows and key lines it would bring), or the next ROW GROUP of a split one (a shape's row and the
rows of the labels standing under it). The oracle judges it to ONE ROW (a slide is named only when the next unit
AND a further row at `1.5 × L` fit), counts a band never shorter than its name as painted (`lines × 1.2 ×
name_pt + 1`), and does not judge a break that a whole link would newly cross if the unit moved (its key line
was never drawn). WHICH unit begins slide k+1 is read from the swimlanes themselves, never from `lanes[].part` /
`.more` (the count is S2b's, those two words S2e's): its first band is a LATER part when it is the swimlane of
slide k's last band, a FIRST part when it is alone on its slide and its swimlane heads the slide after, else a
whole swimlane. Swimlanes in the list's own order, next-fit; parts on consecutive slides. The count that is
MINIMAL is the count of LIST slides (the change-log slides follow from what the boxes hold).

**How a rule is asked for.** The six 2.3 slide rules of the page oracle (`OPT_IN_KINDS`: `legend_chip_missing`,
`year_label_missing`, `text_under_floor`, `change_not_shown`, `word_broken_needlessly`, `marking_missing`) are
false on the slides 2.2 draws, so `faults(layout)` does NOT judge them: a caller names them —
`faults(layout, also=...)` — and `deck_oracle.judge(deck, expect)` names all but the painter's
(`marking_missing`) for every list slide of a deck. `text_under_floor` puts the text's ROLE in `where`: tier A
is `FLOOR_TIER_A` (`label`, `badge`, `lane-name`, `summary`, and the texts 2.3 adds: `deck-mark`, `link-key`),
tier B every other role. The marking is no layout field: `marking_missing` and
`deck_oracle.marking_faults(pages, slides=, page=, marking=, source=)` judge what a painter's proof read back.
A deck fault is `(slide, kind, where, detail)` — slide 0 is the deck itself — and `field_missing` puts the
FIELD's name in `where` (`lanes[1].part`, `deck_marks`, `link_key`), so a population test asks a stage for the
kinds, roles and fields that stage owes and for no others. On a change-log slide, what a swimlane's first
group row COUNTS (N, `more`, the slides — a hyphen or a dash between them) is `pointer_wrong`'s; whose group it
is (its name; never "(continued)") is `log_group`'s.

**The test hook of the minimal-count rule** — through the seams the lead named (the adapter still calls only
`onepager_deck` / `onepager_compare_deck`). BOTH planners read the ladder of label sizes as
`schedule_forensics.reports.onepager.LABEL_LADDER` (a tuple, ascending: 7.0, 7.5 … 14.0) and the candidate name
columns as `schedule_forensics.reports.onepager.GUTTERS` (their right edges — the existing name), each as an
ATTRIBUTE OF THAT MODULE AT CALL TIME: never through a by-name import into another module, a default argument
or a copy made at import. A test pins a plan with `monkeypatch.setattr(onepager, "LABEL_LADDER", (L,))` and
`monkeypatch.setattr(onepager, "GUTTERS", (c,))`, builds a FRESH session (the seam's cache is per session) and
calls the seam: every list slide of the deck that comes back has `label_pt == L` and `lane_col_x1 == c` — or
the deck is ONE slide (the list fits it at that column: D2's fill sizes its label, and only the column is
pinned). The planner pinned at the floor and the widest column (7.0, 210) draws a deck with no fault. The oracle
keeps its own copies of both tuples, written from this contract; a test pins them to the layout's.

**`Expect` gains** `risks` (every risk of the register that must be drawn, as `(swimlane, name)`) and `links`
(the operator's links in the order made, as `(pred key, succ key, type)`), both empty by default. The deck's
expectation (`deck_oracle.DeckExpect`) states the page size by NAME, the title, the rows, the risks, the links
and — for a Compare — the whole comparison's change log as `(swimlane, uid, name, text)`. S0c fills them.
