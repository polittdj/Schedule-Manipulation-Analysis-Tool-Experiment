# Brief Pa — THE LAYOUT'S PAGES: `Deck`, `build_deck`, `build_compare_deck`, one page first, the seams (group G2, beside D2b, D2t, D2c)

Your id: `Pa`. Group G2: AFTER G1 (D2a and P0) is carried in; beside D2b (oracle files), D2t (CSS), D2c (pptx/pdf) — no file shared.
Your worktree `$B/wt/Pa` is made by the LEAD at G1's carried-in head. Read `$B/planP/briefs/_COMMON-P.txt` WHOLE (part of this brief),
then `$B/planP/P-PLAN.md` (b) WHOLE — b.2, b.3, b.4, b.5, b.11, b.12 are what you build — and (d), (e), (f). The lead's rulings on
LP1-LP15 are named at your launch; absent: build to the DEFAULTS of `$B/planP/REVISION-P.md`. THE FLOOR IS RULING 28's [PB-01]:
`DECK_FLOOR` = `FLOORS[0]` = (7.0, 5.0) — the deck path never goes below a 5.0-pt label (O-P1 is struck). D2a's fields (`ADDED_2_5`, `progress_x`, the extras in the label, `stop`) are IN your head: never move them.

## You OWN
src: `src/schedule_forensics/reports/onepager.py`, `src/schedule_forensics/reports/onepager_compare.py`,
`src/schedule_forensics/web/onepager.py`, `src/schedule_forensics/web/onepager_compare.py`.
tests: `tests/reports/test_onepager_deck.py` (ONLY its skip lines "deleted by Pa …": delete them; nothing else), NEW
`tests/reports/test_onepager_deck_layout.py`.
NOT owned: the oracle files (D2b), `deck_oracle.py` / `deck_population.py` (P0's — if they are wrong, STOP and say which rule, with
the case), every painter, the studio, the actions, the record.

## IN — anchors by name (find each in YOUR worktree first; QC-3)
`reports/onepager.py`: `FLOORS`, `EMERGENCY`, `LABEL_MAX`, `LABEL_F`, `GUTTERS`, `LEGEND_CHIPS_YIELD`, `fit_rows`, `RowsAt`, `Frame`,
`_band`, `_with_names`, `emergency_gutter`, `capacity_prefix`, `frame_lanes`, `_Trial`, `settle_capacity`, `build_layout` (`all_items`,
`all_risks`, `plot_window`, `scene`, `pack`, `draw`, `late`/`gone`, `missing`, `_logic`, `left_off_subtitle`, `fit_header`,
`place_legend`), `Lane`, `Layout`, `layout_json`, `LEFT_OFF_TASKS_REASON`, `drawn_dates`, `_lane_key`, `LANE_COLORS`;
`reports/onepager_compare.py`: `build_compare_layout` (`scene`, `pack` with `sort_key`, `draw`), `CompareLayout`, `compare_layout_json`,
`_summary_box`; `web/onepager.py`: `onepager_layout`, `_onepager_layout` (its two `build_layout(` calls), `slide_sentences`;
`web/onepager_common.py::cached_layout` (read-only: call it, do not edit); `web/onepager_compare.py`: `onepager_compare_layout`.

## What you build (P-PLAN b.12's names, exactly)
1. THE TRIAL AT A SIZE: `emergency_gutter(…, size=EMERGENCY)`, `fit_rows(…, size=None)`, `frame_lanes(…, size=None)` — `None` / the
   default is TODAY's behaviour, unchanged (U4: the 648 digest, the date-runs and window pins prove it). With `size=(row_min, L)`:
   the rows are tried at that pair only, the label FIXED at L, the pitch filling the page (`max(row_min, avail / rows)`).
2. ONE PAGE FIRST: the deck's one-page try is `settle_capacity`'s step 1 ONLY (the whole list, the whole legend) on today's ladder
   cut at `DECK_FLOOR` (`FLOORS[0]`, read at call time) — never `EMERGENCY` or a lower floor, and the chips NEVER yield (step 2 is
   not taken on the deck path [PT-01]) → the layout or `None`; `settle_capacity`'s answer is byte-identical (pins). F2's population
   is the 526 of 648 the old seam draws with nothing off, at ≥ 5.0 pt, with no chip note (b3/r2 — NUMBERS — the lead's model checks
   this). The "Dense" / "Extremely dense" sentences then never fire on the deck path (`size_notes` fires them below a 7.0 pitch):
   prove it on the population (d.17).
3. THE PAGES (b.3): a scene over an EXPLICIT selection (a page's units), not a prefix; next-fit by swimlane in deck order; a too-tall
   swimlane split at the LONGEST date-ordered prefix that fits (bisection); `K_min` at `DECK_FLOOR`; the size = the largest pair of
   `DECK_LADDER` (TOP-DOWN, first hit, a trial abandoned past `K_min` pages) keeping `K_min`; every page drawn at it; per page: the
   subtitle + `slide_of(k, K)`, a continued swimlane's `Lane.name` / `lines` = name + `CONTINUED` AND ITS LEGEND CHIP the same
   marked name [PB-02] (laid out with that text — the chip is wider), each `Lane.index` / `Lane.color` = the DECK order's, the
   legend the page's own (chips ALWAYS, every page), `left_off == []`, no left-off sentence anywhere, a cross-page link's end in
   `absent` with `ON_SLIDE_REASON.format(m=…)`. `Deck.size` (K = 1 too: the page's own `(row_h, label_pt)` [PB-10]),
   `Deck.continued`, `Deck.more` as b.12. `deck_json` / `compare_deck_json`. THE SUBTITLE's swimlane count is `deck_lanes(deck)` on
   every page [PT-03/PB-04] (today's `_onepager_layout` gives `subtitle_for` a first build's DRAWN lanes: t3 `L2 Handoff lanes in
   view: 6 drawn lanes: 5`) — NUMBERS — the lead's model checks this. `deck_links`, `deck_link_notes` (each note once, page order)
   [PT-06], `deck_notes` (the pages' notes once each; the far-risk note judged over the WHOLE deck's items, as the timescale is —
   read `draw`'s far-risk test first and say what it judges [PT-05]).
4. COMPARE (b.4): `build_compare_deck` — a row is ONE unit; REMOVED rows and risks ride their swimlane; every part of a split
   swimlane carries `_summary_box` for the SWIMLANE's rows (LP6 — NUMBERS — the lead's model checks this).
5. THE SEAMS: `web/onepager.py::onepager_deck(st, today, prepared=None)` (the same inputs as `onepager_layout`, cached in its OWN
   `cached_layout` page slot `"onepager-deck"` [PB-11]: one entry per slot, a shared slot would evict `onepager_layout`'s) and
   `web/onepager_compare.py::onepager_compare_deck(…)` (slot `"onepager-compare-deck"`); `slide_sentences(…, slides=1, lanes=None)`
   [PB-04]: both defaults → today's words EXACTLY; `slides >= 2` → `"… on {slides} slides — …"` and "⤓ POWERPOINT exports the
   {slides} slides" [PT-13]; `lanes` given → that swimlane count (NUMBERS — the lead's model checks this: the deck's distinct
   swimlanes, risks NOT counted as milestones [PT-04]; Pb passes it). The old seams are not changed.
6. Delete `test_onepager_deck.py`'s skip lines that name Pa; the population families then run (P0's oracle judges your decks).

## Red first — `tests/reports/test_onepager_deck_layout.py` (RED before your edit: every name missing)
- `test_compare_rows_pack_prefix_stable` (U1, FIRST, before any edit — on the unchanged tree it must PASS for the plan to stand; its
  red twin: a non-prefix subset differs). If it FAILS: STOP — the Compare split rule needs the lead.
- `test_a_list_that_fits_one_page_is_the_old_slide[population]` (F2): every population case whose old layout has `left_off == []`,
  `label_pt >= 5.0` and no chip note: ONE page, `layout_json` equal. Red twin: a scratch copy whose `build_deck` skips `one_page`.
  Count in notes (NUMBERS — the lead's model checks this; 526 of 648 at H [PB-01], not 611).
- `test_a_slide_drawn_below_the_readable_size_paginates` [PB-01]: the 85 population cases that fit today only below 5.0 pt (and
  L1 Event/Handoff in a probe: 185 tasks at 3.4 pt) give K ≥ 2 at a label ≥ 5.0; red twin: `DECK_FLOOR` patched to `EMERGENCY`.
- `test_a_schedule_that_fits_one_page_is_the_old_slide` (F3, schedule family + `_pair`).
- `test_nothing_is_left_off_the_deck[…]` — the over-full cases: union of pages = every row, no `left_off` (P0's d.2-d.4).
- `test_one_size_and_one_timescale_on_every_page`, `test_the_largest_size_that_keeps_the_fewest_pages` (a hand-made list where the
  count is NOT monotone in the size — find one in the population or build it; else say UNVERIFIED), `test_a_tall_swimlane_continues`,
  `test_a_swimlane_keeps_its_colour_on_every_page`, `test_a_cross_page_link_is_named_not_drawn`,
  `test_the_headline_counts_every_drawn_task_and_its_slides` (NUMBERS; with a RISK, and a deck whose page 2 adds a swimlane),
  `test_the_subtitle_counts_the_decks_swimlanes` (NUMBERS [PT-03]), `test_a_continued_chip_is_the_drawn_name` [PB-02],
  `test_the_chips_never_yield_on_the_deck` [PT-01], `test_deck_ladder_is_read_at_call_time`.
- `test_the_deck_time_on_a_big_schedule` — the schedule family's 300-task, 8-lane, 6-extra case: ≤ 3 s (U2, LP11); print the time.
  The real L1 / L2 Event/Handoff and L2 Event/Critical Path with 0 and 4 extras are measured in a PROBE
  (`$B/scratch/P-plan/x/L*.xml`), time, K and the size in your notes.

## Pins that move
NONE of the old seam. If a pin of `build_layout` / `build_compare_layout` / `settle_capacity` moves, your refactor moved the old path:
STOP. Only P0's skip lines go (by name).

## MUST HOLD
`tests/reports/test_record_2_2.py`; `test_onepager_date_runs.py` (≈ 2 min), `test_onepager_window.py`, `test_onepager_page_space.py`
(whole population: one run), `test_onepager_layout_rules.py`, `test_onepager_legend_caption.py`, `test_onepager_compare*.py`,
`test_onepager_risks*.py`, `test_onepager_progress_layout.py` (D2a's), `tests/web/test_onepager*.py` without a browser, and every
file `grep -rln "settle_capacity\|emergency_gutter\|frame_lanes\|fit_rows\|slide_sentences\|build_layout\|build_compare_layout" tests`
names (list them in your notes; one at a time).

## Mutants (at most 3)
The size search BOTTOM-UP instead of top-down (red: `test_the_largest_size…`); the split at the swimlane's SHEET order instead of
its date order (red: P0's `split_order`); `Lane.color` from the page position (red: `test_a_swimlane_keeps_its_colour…`).

## Gate
The common gate; your test file; `test_onepager_deck.py` whole (P0's twins + the population, one run); the must-hold list; the 3.10
probe of `build_deck`, `build_compare_deck`, `deck_json` on a small list. Archive members changed: all four files — "REBUILD NEEDED".

## Return
The common block, plus: K and the size for L1/L2 Handoff and L2 Critical Path with 0 and 4 extras (probe), the deck time, F2's
count (526 expected), the population's advisory count (`room_left`), and every NUMBERS line (headline, subtitle, summary box).
