# Brief Pa (PLAN-R, G2) — THE PAGES: `Deck`, `build_deck`, `build_compare_deck`, one page first at 5.0 pt, the seams
> **LEAD RULINGS A177** (`$B/planR/LEAD-RULINGS-A177.md`): R-1 — the GA-Pa-14 join is the lead's at carry-in (re-run the probe, report its lines); R-5 — your default order stands, report the cost count.


id `Pa` · group G2 (beside D2b, D2c; no file shared) · HEAD `e3c2e81` · worktree `$B/wt/Pa` (`git -C $B/wt/Pa rev-parse HEAD` printed
`e3c2e81acdb3383ee8969e3be67e1aa71640152a`) · read `$B/planR/briefs/_COMMON-R2.txt` WHOLE — part of this brief (its A177 BLOCK wins).
Then `$B/planR/LEAD-RULINGS-A176.md`, PLAN-R 1.2 / 2 (Pa) / 3 / 4 (L-7..L-11), `$B/planP/P-PLAN.md` b.2-b.5, b.11, b.12, (d), (e),
(f) [GA-Pa-01: (e) added — E17/E18 are this brief's U3/U4], `$B/planP/REVISION-P.md` (LP defaults; PT/PB rows) [GA-Pa-01]
(amended by PLAN-R 1.2 and WHAT FELL), `$B/planR/JUDGE-P.md` rows 1-19, F-1..F-4. This brief's probes (tree = `$PWD`):
`$B/scratch/Pa-brief/probes/` (`census.py` → `census.out`, `census_proto.py`, `real.py`); the attack's re-runs
`$B/scratch/Pa-attack/probes/` (`census.out` re-run, `breakdown.py`, `f1.py`) [GA-Pa-01].

## You OWN (exactly; anything else: write `OWNS-CHANGE REQUESTED: <file> because <printed line>` and do not touch it)
src (under `src/schedule_forensics/`): `reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager.py` (the seam
`onepager_deck` + its private helpers, and `slide_sentences` ONLY), `web/onepager_compare.py` (the seam `onepager_compare_deck` + its
private helpers ONLY — not its own `slide_sentences`, not the page body: Pq's). tests: `tests/reports/test_onepager_deck.py` (ONLY
deleting its six `pytest.skip("LODESTAR 2.5 P: deleted by Pa when the deck seam exists")` lines), `tests/reports/deck_population.py`
(the `trial` wiring only), NEW `tests/reports/test_onepager_deck_layout.py`. NOT yours: painters, exporters, actions, routes, studio,
record, `page_space_*` (D2b), `deck_oracle.py` (P0's: a wrong rule → STOP with the case). No product caller moves to the deck in Pa.

## IN — anchors by name (each found by grep on HEAD in `$B/scratch/Pa-brief/t`; re-find them in YOUR worktree first)
`reports/onepager.py`: `FLOORS` (printed `((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))`), `EMERGENCY` (`(3.6, 3.4)`), `LABEL_MAX`,
`LABEL_F`, `GUTTERS`, `NAME_FLOOR, NAME_MIN`, `name_lines`, `LANE_COLORS`, `fit_rows`, `emergency_gutter`, `capacity_prefix`,
`frame_lanes`, `settle_capacity`, `size_notes`, `fit_header`, `Lane`, `Layout`, `shade_part` (printed `(milestone, percent,
done_part, schedule)`), `build_layout` (`scene` — `shown = all_items[: min(k, …)]`, `risks_in`, `listed`, `far`, `merged`, `chips` —,
`pack`, `draw` — `late = all_items[len(sc.shown) :]`, `gone`, `Lane(…, li, …, li % LANE_COLORS, …)`, `missing`, `_logic(…)`,
`left_off_subtitle` —) [GA-Pa-02: `late`/`gone`/`merged` added], `layout_json`, `subtitle_for`, `_lane_key`, `timescale`.
`reports/onepager_compare.py`: `build_compare_layout` (`sort_key`, `scene` — `rows = all_rows[: min(k, …)]`, `compared_lanes`,
`merged` (NO far-risk note in Compare at HEAD) —, `draw` — `late = all_rows[len(sc.rows) :]`, `gone`, `lane_rows` from `all_rows`,
`by_summary`, `_summary_box(counted, lane_rows[lane], li, …)`) [GA-Pa-02], `lane_key` (Compare's own merge key, not `_lane_key`),
`compare_layout_json`, `compare_subtitle`, `_summary_box`; `settle_capacity` imported BY NAME (line 158). `reports/onepager_links.py::
route_links` (read). `web/onepager.py`: `onepager_layout`, `_onepager_layout` (`subtitle_for(doc, len(lay.lanes), …)`),
`slide_sentences` (printed `(lay, view, doc, win, today, chosen)`). `web/onepager_compare.py`: `onepager_compare_layout`.
`web/onepager_common.py::cached_layout` ("One entry per page"). Tests: `deck_population.py` `deck_expect`, `build_deck` (calls
`seam(st, today(dc))`, `deck_json` / `compare_deck_json`, `layout_engine.deck_notes` on the OBJECT for BOTH kinds), `AT_THE_FLOOR`.
ABSENT at HEAD (grep `class Deck\b|def build_deck|DECK_FLOOR|DECK_LADDER|def onepager_deck|ON_SLIDE_REASON|def slide_of|def deck_`
over `src` prints NOTHING; a separate `grep -rnE '\bCONTINUED\b' src` prints only `ai/narrative.py:24 … CONTINUED it …` — Pa-attack
re-run [GA-Pa-02]). `test_onepager_deck.py` + `test_record_2_2.py` at HEAD: `64 passed, 6 skipped` (re-run by Pa-attack: `64 passed,
6 skipped in 4.06s`).

## WHAT FELL (older claims false at HEAD or overridden)
1. planP "POLARIS² keeps the old seam": OVERTURNED (JUDGE-P 19) — one deck function for both programs, one floor (L-8).
2. planP b.3 NEXT-FIT: OVERRIDDEN by L-9 — fewest slides (fill); whole swimlanes only when that costs no slide.
3. planP d.12 / F2 "K = 1 on 526": AMENDED to 531 (526 byte-equal + the five `AT_THE_FLOOR` at 5.0). RE-RUN here (`census.py`, a
   monkeypatched prototype: ladder `(FLOORS[0],)` only, `emergency_gutter` at it, step 1 only): `population 648: one page 531
   byte-equal 526`; the five old 4.6 → 5.0, rows 7.058-7.333; `deck23/timeline [29, 11, 11]`, `deck23/compare [20, 11, 11]`,
   `schedule/timeline [28, 12, 12]`, `schedule/compare [3, 1, 1]` ([cases, one page, byte-equal]); `time 163.6s`. TRAP (my first
   run): Compare imports `settle_capacity` BY NAME — patch a name where it is CALLED.
4. planP-Pa "the 85 that fit only below 5.0 → K ≥ 2": FALSE for the five above — 80 of the 85 plus the 37 left-off = 117 K ≥ 2.
5. planP-Pa "D2a's … `stop`": no `stop` field — `OnePagerItem.done_part`; `shade_part` takes FOUR arguments (L-1).
6. planP's `deck_pptx`/… action names: GONE (the old names become the deck's — Px).
7. `$B/scratch/P-plan/x/L*.xml`: GONE. The real files are COMMITTED MSPDI (no Java): `tests/fixtures/golden/fuse_ltf/
   Large_Test_File.mspdi.xml.gz` (L1), `…File2…` (L2); lane `Event` `ext:188744015`, flags `Handoff` `ext:188743760`, `Critical Path
   Flag` `ext:188743758`, `Honeycutt` `ext:188743754`.
   `real.py` (data date 2025-06-01, old seam): `L1 Handoff items=185 lanes=6 left_off=0 label=3.40 | at 5.0: NO (pages)`;
   `L2 Handoff items=186 lanes=5 left_off=17 label=3.40 old 0.75s | NO`; `L2 Critical Path Flag items=70 label=4.60 | NO`;
   `L1 Honeycutt items=75 label=5.00 | one page 5.00`; `L1 Plng Pkg items=46 label=6.02 | one page`.
8. planP b.6 "far-risk note judged over the WHOLE deck (UNVERIFIED)": READ — `scene()` judges it over `shown`, and the "named only in
   the risk register" note over `listed` (the scene's items): on a page selection both judge ONE page. Build item 4.
9. P0's finding, load-bearing: d.5 compares `months`/`years` x, which move with the gutter — executed `months equal at gutters
   108/125: False 112.0 129.0`. ONE gutter per deck (item 3c); PLAN-R is silent — the default is the lead's to rule.
10. `route_links` writes one note per link NOT drawn (READ): a page handed every link names links whose ends are elsewhere. Item 6.
11. `web/onepager_compare.py` has its OWN `slide_sentences(cdoc, …)` ("On this slide …"): not Pa's (Pq/Pb words).
12. PLAN-R 1.1's witness values: SUPERSEDED (A177); no Pa test asserts a D2a value.

## BUILD (numbered; NUMBERS / LAW 1 marked; names exactly as `_COMMON-R2.txt` "THE NAMES PLAN-R FIXES")
1. THE TRIAL AT A FLOOR AND AT A SIZE (U4: defaults = HEAD's behaviour, byte for byte). Keyword-only, defaults `None`:
   `fit_rows(pack, avail, *, floor=None, label=None)` — `floor` given: the ladder is `(floor,)` and its last check AND the fallback
   are at `floor` (never `EMERGENCY`); `label` given: the label FIXED at `label`, the pitch `max(row_min, avail / rows)` (fill).
   [GA-Pa-03] A ladder pair is passed as `floor=pair, label=pair[1]` (`row_min` = `pair[0]`); with `label` the iteration is `fit_rows`'
   own floor pass with `nl` PINNED to `label` (iterate the pitch only; the "a row more: size down to it" step kept), so `glyph_h` is
   the pitch the rows were PACKED at (today's two-cycle rule) — a page drawn at a fill pitch that packs into one row more would
   otherwise overflow (page_fault). At `DECK_FLOOR` on a K ≥ 2 deck the label is fixed at 5.0 too (3e: "every page drawn at it").
   `emergency_gutter(…, *, size=EMERGENCY, gutters=GUTTERS)`, `frame_lanes(…, *, floor=None, label=None, gutters=GUTTERS)`. TRAP
   F-1: never reach the floor via `== EMERGENCY` or by rebinding `EMERGENCY` (every list lands at 5.0 pt). `settle_capacity`
   unchanged. `DECK_FLOOR`, `DECK_LADDER` read at CALL time. (`census.py`'s `fit_rows_deck` is a working sketch of `floor=`.)
2. NAMES. `DECK_FLOOR = FLOORS[0]` — NUMBERS; `DECK_LADDER` = `(DECK_FLOOR, *((L / LABEL_F, L) for L in 5.5, 6.0 … 14.0))` (19
   pairs, none below a 5.0 label) — NUMBERS [GA-Pa-03: built from integers, `L = k / 2 for k in range(11, 29)` (5.5 … 14.0, 18
   values; executed: `len(range(11, 29)) + 1` → `19`), never by adding 0.5 in a loop]; `CONTINUED = " (continued)"`; `slide_of(k, n)` → `f" · slide {k} of {n}"`;
   `ON_SLIDE_REASON = "is on slide {m}"`; frozen `Deck` EXACTLY `pages`, `size`, `continued`, `more` (the last two: lane POSITIONS
   on page k continued from / onto another page); `deck_json` → `{"pages": [layout_json(p)…], "size", "continued", "more"}`
   (`compare_deck_json`: `compare_layout_json`); `deck_lanes`/`deck_links`/`deck_link_notes`/`deck_notes` take EITHER program's deck
   (the population reads `onepager.deck_notes` for Compare too). NO new field on `Layout`, `CompareLayout`, `Lane`, `Placed*`.
3. ONE PAGE FIRST, then THE PAGES (`build_deck(...)`: build_layout's parameters exactly; `build_compare_deck`: build_compare_layout's).
   a. One-page try = `settle_capacity` step 1 ONLY (whole list, whole legend, chips KEPT [PT-01]) with `frame_lanes(…, floor=
      DECK_FLOOR)` (its `emergency_gutter` at `size=DECK_FLOOR`). Fits → `Deck((layout,), (layout.row_h, layout.label_pt), ((),), ((),))`, the layout BYTE-EQUAL to `build_layout`'s
      wherever the old seam fits at ≥ 5.0 (526), the five at 5.0 — NUMBERS. Else:
   b. UNITS in deck order: swimlanes first-seen (items in sheet order, then risk-only lanes; `_lane_key` merges kept); inside a
      swimlane `pack`'s order (Timeline `(drawn_dates, row)`, Compare `sort_key`); a risk rides its swimlane; a Compare row is ONE
      unit (ghost, shape, arrow, label, slack run), REMOVED rows and risks units of their swimlane.
   c. ONE GUTTER (WHAT FELL 9; default, the lead's to rule): the narrowest `GUTTERS` column where every swimlane name of the list
      is set whole (`name_lines(…, break_words=False)` at `NAME_FLOOR`, then `NAME_MIN`), else steps 4-5's; every page at it.
      [GA-Pa-05] "else" is exactly `GUTTERS[-1]` (words broken where the line ends, frame_lanes step 5) — "steps 4-5's" names no
      single scene on a deck. Every page's frame (and `fits`) is `frame_lanes(…, floor=…, label=…, gutters=(g,))`: steps 1-5 at
      that ONE column, so a short continued part still gets the blank rows its (marked) name needs (`_with_names`) — never a frame
      that ignores name height (`lane_name_cut` on d.1).
   d. `fits(selection, size)` = a scene over an EXPLICIT selection at that size and gutter, its OWN legend (chips always) — ONE
      function for the count, the cut, the size search and `trial` (item 9). K_min = FILL at `DECK_FLOOR`: each page the longest run
      in deck order that fits, a swimlane cut at its longest date-ordered PREFIX (bisection); an empty page takes ≥ 1 unit (one that
      fits no page: drawn FORCED, said — never a loop). L-9: whole swimlanes when that gives the SAME K.
      [GA-Pa-04] THE EXPLICIT SELECTION. `scene` and `draw` take the page's units instead of `k`; the OLD call `scene(k, …)` is the
      selection "first k" and stays byte-identical (pins). On the deck path `late` / `gone` (both draws: `all_items[len(sc.shown):]`,
      `all_rows[len(sc.rows):]`, `all_risks[len(sc.risks):]`) are EMPTY — an item not on page k is on another page, never "left
      off": computing them by prefix slicing on a selection fills `left_off` and the "does not fit" `size_notes` (d.2 / d.17 red).
      `missing` on page k = `{key: ON_SLIDE_REASON…}` for keys on other pages ∪ HEAD's `absent`. `fits` hands a selection EXACTLY the
      links its drawn page is handed (item 6's rule; page 1 also the no-end links): the legend's link entry is reserved from them,
      so the count and the drawn page cannot disagree. A longer prefix never fits where a shorter does not (rows and legend only
      grow) — bisection is sound; state it in the docstring.
      [GA-Pa-08] Guard: when 3a fails the fill's K_min is ≥ 2 (a fill at one column cannot beat frame_lanes over every column on
      the same whole selection). Print the disagreements over the population (`0` expected); > 0 → STOP with the case.
   e. ONE SIZE PER DECK: the first pair of `DECK_LADDER` TOP-DOWN (14.0 first) whose fill still needs K_min pages (a trial abandoned
      past K_min); every page drawn at it (`label` fixed, pitch fills its page); `Deck.size` that pair — NUMBERS.
      [GA-Pa-06] ORDER (PLAN-R 1.2 is silent; default, the lead's to rule): the size by FILL first; THEN at that size the L-9 cut
      (whole swimlanes iff their count at that size == K_min, else fill). Print the decks where a SMALLER pair would have allowed
      whole swimlanes at K_min (the cost of this order, for the lead).
   f. Per page: `subtitle + slide_of(k, K)` (K ≥ 2); a continued part's `Lane.name`, `lines` AND chip read `name + CONTINUED` (laid
      out with it), its position in `Deck.continued[k]` / `more[k]` — judged by them, never by the suffix; `Lane.index` = the DECK
      first-seen index, `Lane.color` and chip colour `index % LANE_COLORS`; `Placed.lane` / `PlacedCompare.lane` / `SummaryBox.lane`
      stay the PAGE position (the oracle reads `page.lanes[item.lane]`); `left_off == []`, `legend_note == ""` [PT-01].
      [GA-Pa-07] A page names each swimlane by the DECK's first-seen spelling (+ `CONTINUED` on a later part) and `Lane.merged` is
      the WHOLE list's variants — never the page's own first-seen item (a page-2 part whose first item spells it "alpha " would be
      drawn under another name; d.8/d.13 red). Timeline `_lane_key`, Compare `lane_key`.
   g. `t0`/`t1` stay the WHOLE list's (READ: they are today).
4. NOTES OVER THE WHOLE LIST (WHAT FELL 8): the far-risk note and the risk-only-swimlane note (Timeline `listed`; Compare
   `compared_lanes`) are judged over ALL items/rows, written on the page that draws the risk; the window-cut note per page (its own
   items). [GA-Pa-07] The "merged into" note likewise over the WHOLE list, once, on the page of the swimlane's first part. Compare
   has NO far-risk note at HEAD (READ `scene`): none is added. `deck_notes` = the pages' notes once each, page order. A K ≥ 2 deck's page 1 notes BEGIN with (default words, the
   operator's; "5.0" from `DECK_FLOOR[1]`) "This schedule needs {K} slides so that its labels stay readable (at least 5.0 pt): every
   flagged task is drawn once." (list: "This list … every row of the list …"; Compare: "This comparison … every compared row …") —
   NUMBERS / LAW 1 (counts only). Never "left off", "to fit one slide", "two one-pagers", "Dense" (d.17).
5. COMPARE (LP6 — NUMBERS): every part of a split swimlane draws `_summary_box` for the SWIMLANE's rows (keep `lane_rows` from
   `all_rows` and `by_summary` from `doc.lanes`, as HEAD); a short part ends `+N more in the change log` as today.
6. LINKS: page k is handed only links with at least one end on page k; `absent` for an end on page m = `ON_SLIDE_REASON.format(
   m=m + 1)` (other reasons as HEAD); a link with NO end on any page goes to page 1 (one note, HEAD's words). `deck_links` = the
   drawn links in page order; `deck_link_notes` each note once, page order [PT-06].
7. SEAMS: `web.onepager.onepager_deck(st, today, prepared=None) -> Deck | None` — `onepager_layout`'s snapshot and key, OWN slot
   `"onepager-deck"` [PB-11]; subtitle `subtitle_for(doc, <distinct _lane_key over items then risks>, …)` (= `deck_lanes` — NUMBERS
   [PT-03]; at K = 1 = the old first build's `len(lay.lanes)`: prove it); `onepager_compare_deck`, slot `"onepager-compare-deck"`.
8. `slide_sentences(lay, view, doc, win, today, chosen, slides=1, lanes=None)`: defaults → today's three strings EXACTLY; `lanes` →
   that swimlane count; `slides >= 2` → "… activities on {slides} slides — …" and "⤓ POWERPOINT exports the {slides} slides as
   native, editable shapes" — NUMBERS (a risk is never a milestone here [PT-04]: `view.items` only, as HEAD).
9. `deck_population.py` (wiring only): `trial` from ONE private helper per seam (e.g. `web.onepager._deck_trial(st, today)`) running
   3d's `fits` on the given keys at the deck's size and gutter, set in `build_deck` (`dataclasses.replace`). `slide_minimal` stays
   ADVISORY; print its count.
   [GA-Pa-14] CARRY-IN HAZARD (not Pa's to fix; the lead's to rule BEFORE G2's carry-in): P0's `deck_cases()` takes
   `getattr(pop, "schedule_cases", None)` and wraps each as a `Case` (`DeckCase(…, "d2b", case=c)`); D2b (G2, same group) adds
   `page_space_population.schedule_cases()` returning its NEW `ScheduleCase` (no `files`, `rows`, `risks`). Executed with D2b's
   brief's shape behind the hook (`$B/scratch/Pa-attack/probes/breakdown.py`): `d2b cases in deck_cases: 1 total 729` /
   `session RAISED AttributeError 'ScheduleCase' object has no attribute 'files'` / `_items RAISED AttributeError … 'risks'`. So
   after the carry-in `test_every_schedule_of_the_deck_population_draws_a_correct_deck` (whose skip Pa deletes; it judges family
   `schedule` AND `d2b`) crashes. In Pa's worktree there is no `schedule_cases` (green). Pa does NOT widen `deck_cases()` (outside
   "the trial wiring only"): Pa re-runs this probe on its worktree + a copy of D2b's brief shape, puts the printed lines in its
   notes and RETURN as `OWNS-CHANGE REQUESTED: tests/reports/deck_population.py because <line>` for the lead to rule.
10. Delete the six skip lines of `test_onepager_deck.py` (nothing else) once items 1-9 hold.

## TESTS — NEW `tests/reports/test_onepager_deck_layout.py` (each SEEN red first — names missing on the unchanged worktree — AND
## by its named twin in a scratch copy; command + summary line in your notes)
- `test_compare_rows_pack_prefix_stable` (U1) FIRST: must PASS on the UNCHANGED tree; twin: a non-prefix subset. Fails → STOP.
- `test_a_list_that_fits_one_page_is_the_old_slide` (F2, 526) / `…_a_schedule_…` (F3: the schedule family's 12 + 1 fitting, a
  `_pair`): page 1 == the old `layout_json` by `json.dumps`. Twin: a `build_deck` that always re-lays at the deck ladder. U4: the
  default path is proven by `SWITCH_OFF_POPULATION_SHA256` and `test_onepager_window.py` (twin: `floor` defaulting to (7.0, 5.0)).
- `test_the_largest_size_that_keeps_the_fewest_pages` (top-down; name a population case where K is NOT monotone in the size, else
  UNVERIFIED); `test_fewest_slides_and_whole_swimlanes_when_free` (L-9; JUDGE-P j2's `timeline-176` K_fill 2 / K_lane 3 — re-measure,
  else hand lanes of 58, 2, 58, 2 rows; and a list where whole lanes cost nothing → no `continued`).
- `test_one_size_one_gutter_one_timescale_on_every_page` (`x0`, `t0`, `t1`, `months`, `years`, `today_x`, `label_pt`). [GA-Pa-09]
  The hand list must make the pages WANT different columns (page 1 short swimlane names; a later page a swimlane whose one word
  needs 125 at `NAME_FLOOR`), else mutant 6 (a gutter per page) cannot go red; print each page's would-be column.
- `test_a_tall_swimlane_continues_marked_on_its_name_and_chip`; `test_a_real_swimlane_named_continued_is_not_a_continuation`.
- `test_a_swimlane_keeps_its_deck_colour_on_every_page` (11 lanes: index ≥ 10 on page 2). [GA-Pa-09] Page 2 must START at a deck
  index d with `d % 10 != 0` and hold index 10 (e.g. pages [0..4], [5..10]): if page 2 held index 10 alone, the page position (0)
  and `10 % 10` agree and mutant 3 SURVIVES. Assert `index` = deck first-seen and `color == index % LANE_COLORS` for every lane AND
  the chip colours; print `(page, position, index, color)`.
- `test_a_cross_page_link_is_named_not_drawn` (both end pages: `ON_SLIDE_REASON` + the other end's name; a page with neither end:
  nothing; both ends gone: one note, page 1). [GA-Pa-12] LAW 1: one end's task is named with the five marks `Area & "Team" <b>'s`
  (verbatim in the note string and in `deck_json`'s JSON string value — no markup is made from it) and an UNSELECTED field holds
  `S1<b>&"'` (in no page's text, note or `deck_json`).
- `test_the_notes_are_judged_over_the_whole_list` (a far risk; a continued part holding only risks → no "named only in the risk
  register"). Twin: notes from the page's `shown`. [GA-Pa-07] Plus a swimlane spelled "Alpha" on its page-1 items and "alpha "
  on every item of its page-2 part: page 2 draws "Alpha (continued)", the merge note appears ONCE in `deck_notes`. Twin: the page's
  name from its own first-seen item → red (mutant 12b).
- `test_the_k_slides_sentence` (three variants; K = 1 never; once in `deck_notes`).
- `test_the_chips_never_yield_and_nothing_is_left_off` (the 7 old chip-note and 37 old left-off cases). [GA-Pa-15] Re-run by
  Pa-attack over the 648 old layouts (`breakdown.py`, 51.7 s): `('fits','-','>=5'): 526, ('fits','-','<5'): 78, ('fits','note','<5'):
  7, ('left_off','note','<5'): 34, ('left_off','-','<5'): 3` — so 44 cases (7 + 37; 41 carry a chip note). Select them from the
  OLD layouts in the test (never a typed list), print the three counts.
- `test_the_subtitle_and_headline_count_the_deck` (NUMBERS; re-find a list whose old first build draws fewer swimlanes than it has —
  b4 named `timeline-006-many-lanes` 35 of 38; `slide_sentences` defaults == HEAD's strings; `slides=2, lanes=n` words).
- `test_a_split_swimlanes_summary_box_is_the_swimlanes` (Compare, LP6). `test_the_deck_has_its_own_cache_slot` (PB-11).
- `test_deck_ladder_and_floor_are_read_at_call_time`. `test_the_progress_legend_is_per_page` (shaded task on page 1 only).
  [GA-Pa-10] Under THE A177 BLOCK: the page-1 shaded task is a non-summary schedule task `0 < % < 100` with a Stop, its expected
  done part BY HAND (start, finish, Stop, drawn days, k half-up; literals with the arithmetic beside them — never `_done_part`),
  its done point NOT on a window's first day (L-16); page 2 holds a COMPLETE SUMMARY (L-1 reversed: nothing, no legend) and a 0 %
  task, and NO complete non-summary task (that one carries `done_part` 1.0 and IS shaded whole: it would put the legend on page
  2). Assert `PROGRESS_LEGEND` on page 1's legend, absent on page 2's; the page-1 item's `done_part` == the hand value.
- [GA-Pa-11] `test_the_deck_adds_no_value_of_an_item` (LAW 2): over the schedule family's K ≥ 2 decks (both kinds), every placed
  item's `done_part`, `progress`, `uid`, `start`, `finish` (Compare: and `slack`) equal the READER's item by key (`doc.items` /
  `doc.rows` — `OnePagerItem.done_part` is the reader's value, never recomputed by Pa); `done_part is None` ⇒ `progress_x is None`
  and no span; no page adds a field `layout_json` of the old seam lacks. Twin: a deck that recomputes `done_part` per page as
  `percent / 100` → red by name.
- `test_the_deck_time_on_a_big_schedule` (the 300-task, 8-lane, 6-extra case ≤ 3 s; print the time).
Then `test_onepager_deck.py` WHOLE, skips deleted: P0's population (648 + 49 + 31 in Pa's worktree; D2b's cases join at the
carry-in — GA-Pa-14) judged; `…census_is_531_526_and_the_five` and
F-1's `…five_task_list_keeps_its_fourteen_point_label…` GREEN; print the K histogram per family (NUMBERS: 117 K ≥ 2 of 648).

## MUTANTS [GA-Pa-13: was "up to 6" — the cap is RAISED so EVERY test above has a named twin that can really fail; at most 20,
## each a one-line edit in a scratch COPY (never the worktree), only the named test(s) run, each red BY NAME; command + line in notes]
1a. size search ascending, stopping at the first pair whose count exceeds K_min and taking the pair before (the monotone
   assumption) → `test_the_largest_size…` (red only on a NON-monotone case: name it, else 1a is UNVERIFIED); 1b. the first
   ascending hit (always `DECK_FLOOR`) → `test_the_largest_size…` (red on any deck sized above the floor). 2. split at SHEET order,
   not date order → P0's `split_order` (population) and `test_a_tall_swimlane…`. 3. `Lane.color` from the page position →
   `test_a_swimlane_keeps_its_deck_colour…` + P0 d.13 (needs GA-Pa-09's page 2). 4. F-1, WRITTEN INSIDE the deck path [GA-Pa-13:
   rebinding `EMERGENCY` globally moves the OLD layout too and reds the test's PREMISE `old.label_pt > floor + 1`, not its claim]:
   `fit_rows(floor=…)` starts its pass from the EMERGENCY branch (`label_pt, row_h, ratio = last_label, last_row, …`) → `test_a_five_
   task_list_keeps…` red on `deck label == old label`. Executed (`$B/scratch/Pa-attack/probes/f1.py`): `old label 14.0 | deck proto
   14.0 | mutant (a) floor via EMERGENCY branch 5.0`. 5. NEXT-FIT (whole swimlanes always) → `test_fewest_slides…`. 6. one gutter
   per PAGE → `test_one_size_one_gutter…` (needs GA-Pa-09's list) + P0 d.5. 7. `build_deck` always re-lays at the deck ladder →
   `test_a_list_that_fits_one_page…`, `…_a_schedule_…`. 8. L-9 dropped (fill always) → `test_fewest_slides…` (its "whole lanes cost
   nothing → no `continued`" half). 9. a continued part's CHIP from the bare name → `test_a_tall_swimlane…`. 10. continuation judged by
   the suffix (`name.endswith(CONTINUED)`) → `test_a_real_swimlane_named_continued…`. 11. every page handed every link (HEAD's
   route) → `test_a_cross_page_link…` (the page with neither end names it). 12a. notes from the page's `shown` →
   `test_the_notes_are_judged…`; 12b. a page's lane name from its own first-seen item → the same test (GA-Pa-07). 13. the K-slides
   sentence written on K = 1 too → `test_the_k_slides_sentence`. 14. 3a through `settle_capacity` whole (steps 2-3 kept) →
   `test_the_chips_never_yield…`. 15. the subtitle from the first build's `len(lay.lanes)` (HEAD) → `test_the_subtitle_and_headline…`
   (`timeline-006-many-lanes`: 35 vs 38, re-run by Pa-attack: `old drawn lanes 35 distinct item lane keys 38 left_off 5`). 16.
   `_summary_box` over the PART's rows → `test_a_split_swimlanes_summary_box…`. 17. the deck slot shared with `"onepager"` →
   `test_the_deck_has_its_own_cache_slot`. 18. `DECK_LADDER` bound as a default argument (import time) → `test_deck_ladder_and_floor…`.
   19. the progress legend judged over the WHOLE list → `test_the_progress_legend_is_per_page`. 20. `done_part = percent / 100` per
   page → `test_the_deck_adds_no_value_of_an_item`. `test_compare_rows_pack_prefix_stable`'s twin is its non-prefix subset (in-test);
   `test_the_deck_time…`'s twin: the same body with a 0.001-s bound → red (the clock is read).

## MUST HOLD (the planner's guess; PLAN-R 3's G2 set decides; one pytest at a time)
`test_record_2_2.py` (`22 passed`); `test_onepager_date_runs.py` (`92 passed, 1 skipped`), `_window.py` (`15 passed`),
`_page_space.py`, `_progress_layout.py`; each file of `grep -rlE "settle_capacity|emergency_gutter|frame_lanes|fit_rows|
slide_sentences|capacity_prefix|build_layout|build_compare_layout|onepager_layout|onepager_compare_layout|subtitle_for|
compare_subtitle" tests` (37 at HEAD; browser ones the lead's); the twelve POLARIS² non-browser files. `test_lodestar_pyz.py`
lockstep: EXPECTED red (all four files are archive members: printed `True` ×4) — "REBUILD NEEDED". Grep `tests/` for every name you
change or add and run each file that names it.

## NUMBERS and LAW 1 lines for stage E (list each in your RETURN with the line that proves it)
NUMBERS: `DECK_FLOOR`; `DECK_LADDER`; the census 531 / 526 / five; 117 K ≥ 2 and the K histogram; one size per deck; the fill and the
L-9 cut; one gutter; subtitle = `deck_lanes`; the headline; each split swimlane's CHANGE SUMMARY; the K-slides sentence; the real
files' K and size (L1/L2 Handoff, L2 Critical Path Flag, L1 Honeycutt; 0 and 4 extras — a PROBE in `$B/scratch/Pa/`) and time. LAW 1: d.14 per page (extras only for SELECTED fields; the UNSELECTED sentinel `S1<b>&"'` on no page); "(continued)" only a drawing
(`Deck.continued` gives Px the bare name); cross-page notes name drawn tasks only (a stored end label: HEAD's); K-slides sentence: counts.
[GA-Pa-12] the five marks reach a cross-page note and `deck_json` as text only; the sentinel in no note and no `deck_json`.
LAW 2 [GA-Pa-11] (the brief had no LAW 2 line): the deck computes NO value of an item — every page's `done_part` / `progress` /
`progress_x` / `slack` / dates are D2a's `draw` over the reader's item (a missing value draws nothing on every page; no page
recomputes a part from a percent); `Deck.size` is the size drawn, never a guess; a page with no shaded item has no progress
legend (L-1: a complete summary is never shaded on any page). Proven by `test_the_deck_adds_no_value_of_an_item` (+ mutant 20).

## UNVERIFIED (carried)
Compare prefix stability here (until your first test); a non-monotone case; L2 Handoff + 4 extras ≤ 3 s (LP11); the one-gutter
default's cost (count cases whose K rises against a per-page gutter; the lead rules); the real files' K (estimates: Handoff ≈ 3, L2 CPF 2).

## RETURN (≤ 300 words, to `$B/notes/Pa-RETURN.md` and as your answer)
The common list, plus: the census line, the K histogram, the real-file lines (K, size, time), the population pass time and advisory
counts (`room_left`, `slide_minimal`), the one-gutter cost, every NUMBERS / LAW 1 / LAW 2 line, any `OWNS-CHANGE REQUESTED`
(GA-Pa-14's line expected), GA-Pa-06's cost count, GA-Pa-08's disagreement count.

## G2 ATTACK (Pa-attack, 2026-12-06, Opus; my copy `$B/scratch/Pa-attack/t` = `git -C $M archive e3c2e81 src tests tools
## pyproject.toml lodestar`, import proven `…/Pa-attack/t/src/schedule_forensics/__init__.py`; probes `$B/scratch/Pa-attack/probes/`)

| id | kind | the printed evidence line | ruling |
|---|---|---|---|
| GA-Pa-01 | GAP (sources) | READ: the brief's reading list omitted P-PLAN (e) and REVISION-P, both named sources of this stage | ACCEPTED |
| GA-Pa-02 | NOTE (anchor) | `grep -rnE 'class Deck\b\|…\|def deck_' src` → (nothing); `grep -rnE '\bCONTINUED\b' src` → `ai/narrative.py:24`; `onepager.py:3776 late = all_items[len(sc.shown) :]`, `onepager_compare.py:2052 late = all_rows[len(sc.rows) :]` | ACCEPTED |
| GA-Pa-03 | GAP (build 1) | READ `fit_rows` (onepager.py:2026): `glyph_h` is the pitch the rows were PACKED at (two-cycle); the brief's `label=` gave the pitch only; `len(range(11, 29)) + 1` → `19` | ACCEPTED |
| GA-Pa-04 | DEFECT-RISK (build 3) | `draw`: `late = all_items[len(sc.shown) :]` / `gone = [...]` → `left_off=gone`; Compare `:2052-2072` the same — prefix slicing on an explicit selection fills `left_off` and the "does not fit" notes (d.2/d.17) | ACCEPTED |
| GA-Pa-05 | GAP (3c) | READ `frame_lanes` steps 4-5 call `emergency_gutter` over a SCENE; a deck has none; `frame_lanes` names name HEIGHT via `_with_names` only through steps 4-5 | ACCEPTED |
| GA-Pa-06 | GAP (3e / L-9) | READ PLAN-R 1.2 rows 2-3: size rule and cut rule each stated, their ORDER not | ACCEPTED (default; lead's) |
| GA-Pa-07 | DEFECT-RISK (3f / item 4) | READ `scene`: `lane_names.append(it.lane)` at the FIRST-SEEN item of the scene; a "merged into" note per scene; Compare `scene` has no `far` | ACCEPTED |
| GA-Pa-08 | GUARD | READ: 3a = frame_lanes over all `GUTTERS`; fill = one column → fill fitting the whole selection implies 3a fits; printed count required | ACCEPTED |
| GA-Pa-09 | TEETH (tests) | arithmetic: page 2 = [index 10] alone → position 0, `10 % 10 == 0` → mutant 3 green; gutter 108 vs 125 → `x0` 112.0 vs 129.0 (`X0 112.0`, `CHART_GAP 4.0` printed) only when the pages want different columns | ACCEPTED |
| GA-Pa-10 | RULE (A177 BLOCK) | READ the brief's progress-legend test: no L-1 / L-15 / L-16 constraint; a complete NON-summary on page 2 (done part 1.0) would legitimately shade | ACCEPTED |
| GA-Pa-11 | GAP (LAW 2) | `grep -c 'LAW 2' Pa.md` before the attack → `0` | ACCEPTED |
| GA-Pa-12 | GAP (LAW 1 sink) | READ `route_links` (onepager_links.py:425): the note carries `names.get(…)` — a drawn task's name — a new per-page sink not fed the five marks | ACCEPTED |
| GA-Pa-13 | TEETH (mutants) | the old list named twins for 7 of 20 tests; `f1.py`: `old label 14.0 \| deck proto 14.0 \| mutant (a) floor via EMERGENCY branch 5.0` | ACCEPTED |
| GA-Pa-14 | CARRY-IN (cross-brief: P0 hook × D2b) | `breakdown.py`: `d2b cases in deck_cases: 1 total 729` / `session RAISED AttributeError 'ScheduleCase' object has no attribute 'files'` / `_items RAISED AttributeError 'ScheduleCase' object has no attribute 'risks'` | ACCEPTED — LEAD RULING NEEDED before carry-in (not a Pa-build blocker) |
| GA-Pa-15 | NOTE (counts) | `breakdown.py`: `{('fits','-','>=5'): 526, ('fits','-','<5'): 78, ('left_off','note','<5'): 34, ('fits','note','<5'): 7, ('left_off','-','<5'): 3}` | ACCEPTED |
| GA-Pa-R1 | claim: census 531 / 526 / five wrong | `census.py` re-run: `population 648: one page 531 byte-equal 526`, the five at 5.0 rows 7.058-7.333, `time 155.1s` (brief: 163.6 s) | REFUTED (brief right) |
| GA-Pa-R2 | claim: OWNS ≠ PLAN-R 2 Pa row / shared with D2b or D2c | READ PLAN-R §2 Pa row = the brief's OWNS; D2b owns `page_space_*`, `test_onepager_page_space.py`, `test_onepager_progress_oracle.py`; D2c owns `pptx.py`, `pdf.py`, `test_onepager_painters.py`, `test_onepager_progress_exports.py` — no file twice | REFUTED |
| GA-Pa-R3 | claim: anchors / premises false at HEAD | every IN name found by grep in my copy (FLOORS `((7.0, 5.0), (6.0, 4.6), (5.5, 4.2))`, EMERGENCY `(3.6, 3.4)`, `shade_part(milestone, percent, done_part, schedule)`, Compare `:158 settle_capacity`, `cached_layout` "One entry per page"); `64 passed, 6 skipped in 4.06s`; 37 must-hold files; four archive members (`build_lodestar.py:45,49,64,65`); `real.py` lines identical (L1 Handoff 185/6/0/3.40 NO; L2 Handoff 186/5/17/3.40 NO; L2 CPF 70/4.60 NO; L1 Honeycutt 75/5.00 one page; L1 Plng Pkg 46/6.02 one page); field keys `Event ext:188744015`, `Handoff ext:188743760`, `Critical Path Flag ext:188743758`, `Honeycutt ext:188743754` | REFUTED |
| GA-Pa-R4 | claim: sources misread (spot-checks) | (1) P0-verifier-RETURN's independent count "526 … 78 … 7 … 34 … 3" = my `breakdown.py`; (2) P0-builder-RETURN finding "d.5 … forces ONE gutter" = WHAT FELL 9; (3) JUDGE-P row 3 "chips kept → 531" and F-1 = WHAT FELL 3 / mutant 4; D2a fix2 RETURNs: `shade_part` four args at HEAD (printed) | REFUTED |

Counts: 15 ACCEPTED (one a cross-brief LEAD RULING at carry-in: GA-Pa-14), 4 REFUTED. Nothing blocks Pa's build in its worktree.
