# D1c-layout — stage notes (ruling 5 / G2 placement, the name-by-its-own-item fix, the G20 layout field)

Agent label "D1c-layout" (wf_0ab4f5c1-bfa). Started 2026-12-02 (date -u at start below). No predecessor notes existed.
Worktree S/wt-dates (branch wip/dates-2-4). Pristine S/wt-pristine. S = the scratchpad.
Scratch: S/build/D1c-layout/ (probes, logs).

## Status
- [in progress] step 0: read CONTRACT, STAGE-RULES, D1-attack, D1b-P1, D1b-P2, D1-L, D1-O, D1-R, D1-measure (done reading notes)

## G20 FIELD NAME (05:03Z, date -u) — AGREED with D1c-paint's proposal (D1c-paint.md, 05:06Z)
    date_runs: bool = False   # top-level, on BOTH Layout and CompareLayout (asdict -> JSON key "date_runs")
Set by the two build functions to onepager.DATE_RUNS at build time (True with the switch on, False off).
Listed in ADDED_2_4 (appended LAST, after start_w / finish_w), so a switch-off digest strips it.
Status: being built now by D1c-layout; this heading will say "LANDED" with the hash once it is in the file.

## Step 1 — my own census instrument (05:05-05:12Z): build/D1c-layout/census.py
`PYTHONPATH=<tree>/src [CENSUS_TESTS=<tests dir>] python -B census.py <tree> on|off <out.json> plex,arial,carlito`
(1) G2 placement of every bar that draws no runs (right / left / inside / own line); (2) the oracle's
judge with every label + date run RE-BOXED in a face from its anchor (plex = model; arial = Helvetica
table; carlito = PIL/FreeType of Carlito-Regular/Bold), counting label_not_by_own_shape.
- wt-dates AS FOUND (census-on-start.json/.log, 83.7 s): Timeline G2 363 = left 332 / right 26 / own 5;
  Compare G2 662 = left 252 / right 263 / own 146 / INSIDE 1 (compare-161 'Safety (2/25/28 – 7/28/28)')
  -> REPRODUCES the attack's population G2 count exactly. Whose, arial: Timeline 5 (056 item 0, 125
  item 77, 238 item 16, 251 item 16, 282 item 44), Compare 1 (253 item 2); plex 0; carlito 0.
  vs the browser Arial census (P2): 238/251/282/253 reproduced; compare-084 NOT (table margin
  ~0.1 pt, as P2 found); 056 + 125 are table-only.
- wt-pristine src judged by the 2.4 oracle (census-pristine.log, CENSUS_TESTS=wt-dates/tests): arial
  whose = 1, timeline-056 item 0 — a MILESTONE's 2.2 label, flagged on PRISTINE too => pre-existing,
  not the dates' (the browser Arial census passes it on main and now). Reported, not chased.
- MECHANISM (probe_item.py on the witnesses; all neighbours on the SAME row): the name stands
  LABEL_GAP beyond its outside date's RESERVED cell (widest face = Plex for digits); in Helvetica the
  date's ink is shorter by the cell's slack (0.044 em per digit + 0.105 em per slash, ~0.45 em),
  so the run (name + its check/tag) stands 3 + slack from its own date ink, while the next item
  packed 4 pt beyond the name's reserved end stands 4 + (the name's own slack) away. timeline-238:
  'COMMUNICATIONS' caps (Helvetica IS its widest face: name slack 0), date slack 6.02 -> 9.02 vs 4.2.

## Step 2 — PLAN (05:16Z) and its QC-3 attack (qc3_a1_a3.py, run on wt-dates as found)
P1 G20: `Layout.date_runs` / `CompareLayout.date_runs: bool = False` (last field), set to DATE_RUNS by both
   builders; ADDED_2_4 = the ten item names + "date_runs", with the split named in the module
   (ADDED_2_4_ITEMS = the ten, ADDED_2_4_SLIDE = ("date_runs",)); digests strip both levels.
P2 ruling 5: `place_label(..., inside=True)`; False skips steps 0 and 3 (never inside the bar). Both
   packers' fallback passes inside=False exactly when DATE_RUNS is on and the row has a bar (place_runs
   answered None) -> beside (right, left, gap: 2.2's order) else rows of its own.
P3 name air: `name_air(name, date, pt, tag_far)` = max over LABEL_FACES of (date cell slack - the name's own
   slack; 0 credit when a tag ends the run) — the run then stands >= 1 pt further from anything not its
   own than from its own date's ink, in every face the layout sizes for. place_runs: the extent grows by
   it where the name ENDS the extent beyond an outside date; in a ghost's gap the ghost is held
   LABEL_GAP + 1 + air off (the gap's ghost end shifted by the shortfall against max(GHOST_CLEAR, pt)).
Assumptions attacked BEFORE the first edit:
 A1 compare-161's inside G2 label comes from place_label step 3 after place_runs refused a finish date
    inside across the row's low connector — SURVIVED (executed): place_runs -> None (finish inside
    799.58..815.12 under the shaft 763.78..817.12), fallback -> inside True at 669.755 (clear of the shaft).
 A3 the slack formula predicts the witnesses' distances — SURVIVED: predicted own 9.02 / 4.98 / 5.37 /
    5.15 / 7.35 vs census 9.0 / 5.0 / 5.4 / 5.1 / 7.4 (timeline 238 / 251 / 282 / 125, compare 253);
    neighbour >= 4 + name slack (0.00..0.05) vs census 4.2 / 4.6 / 4.7 / 4.7 / 6.9.
 A2 (only compare-161's G2 placement moves), A4 (0 whose faults after, table AND browser Arial), A5 (the
    air's cost is small), A6 (no adjacent-row shape causes one), A7 (switch off = main) — to be MEASURED
    after the build; A8 no test pins the layout's top-level key set — grep: none outside my module and
    test_onepager_window.py (layout tests).
