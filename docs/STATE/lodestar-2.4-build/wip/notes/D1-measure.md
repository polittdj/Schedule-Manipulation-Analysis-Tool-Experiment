# D1 — STEP 1: measure before building (QC-3, contract assumption 6)

Stage L, 2026-12-01. Nothing of the worktree was changed for this step: the three-run rule was
patched IN MEMORY (`build/D1/proto.py`) over `wt-dates` (byte-equal to `wt-pristine` under `src/`
at the time: `diff -rq` printed nothing), and the 2.2 side was run from `wt-pristine`.

## How it was measured

- Population: `tests/reports/page_space_population.py` — `timeline_cases()` (324) and
  `compare_cases()` (324), each through the REAL intake (`pop.session(case)`: `twin_xlsx` →
  `load_list` / `load_compare` / `load_risks` / `edit_links`) and the page's own layout function
  (`web.onepager.onepager_layout`, `web.onepager_compare.onepager_compare_layout`) — exactly how
  `tests/reports/test_onepager_page_space.py::found` builds its 648 slides (`pop.build`).
- 2.2: `cd wt-pristine && PYTHONPATH=wt-pristine/src python -B -u build/D1/measure.py wt-pristine base build/D1/base.json`
- new: `cd wt-dates && PYTHONPATH=wt-dates/src python -B -u build/D1/measure.py wt-dates proto build/D1/proto.json`
- compared by `python -B build/D1/compare.py build/D1/base.json build/D1/proto.json`
- The prototype's rule is contract D1's, with the readings listed under "Readings" below.
- No window is set anywhere in the population (window-cut bars are covered by hand-built tests).

## Result, 2.2 -> three runs (prototype)

| | Timeline (324) | Compare (324) | both (648) |
|---|---|---|---|
| slides whose rows are unchanged | 177 | 149 | 326 |
| slides whose rows GREW | 50 (+1: 36, +2: 7, +3: 3, +4: 1, +5: 1, +6: 2) | 44 (+1: 34, +2: 9, +3: 1) | 94 |
| slides whose rows SHRANK | 97 (-1: 56, -2: 30, -3: 8, -4: 3) | 131 (-1: 80, -2: 39, -3: 9, -4: 1, -5: 2) | 228 |
| rows in all | 7,708 -> 7,636 | 9,105 -> 8,961 | 16,813 -> 16,597 |
| change in rows per slide | median 0 %, p5 -11.6 %, p95 +6.2 %, min -26.7 %, max +30.8 % | median 0 %, p5 -16.7 %, p95 +5.9 %, min -25.0 %, max +16.7 % | |
| MEDIAN label size | 9.95 -> 10.17 pt | 7.83 -> 8.11 pt | 8.72 -> 9.14 pt |
| mean label size | 9.49 -> 9.69 | 8.56 -> 8.76 | 9.03 -> 9.22 |
| slides at the 14-pt cap | 112 -> 122 | 83 -> 88 | 195 -> 210 |
| slides below 5.0 pt (first floor) | 52 -> 49 | 74 -> 71 | 126 -> 120 |
| slides below 4.6 pt | 42 -> 40 | 62 -> 63 | 104 -> 103 |
| slides below 4.2 pt | 37 -> 36 | 55 -> 54 | 92 -> 90 |
| slides at EMERGENCY (3.4 pt) | 26 -> 26 | 38 -> 38 | 64 -> 64 |
| label smaller / larger / same (per slide) | 5 / 104 / 215 (worst -1.25 pt, best +2.50) | 8 / 111 / 205 (worst -0.42, best +2.87) | 13 / 215 / 420 |
| SLIDES WITH ROWS LEFT OFF | 18 -> 18 | 18 -> 19 | 36 -> 37 |
| rows left off in all | 344 -> 338 | 338 -> 339 | 682 -> 677 |
| items drawn | 11,246 -> 11,252 | 11,716 -> 11,715 | 22,962 -> 22,967 |
| layout time (the 648 layout calls) | 16.37 -> 20.07 s | 18.09 -> 20.95 s | 34.46 -> 41.03 s (+19 %, prototype overhead included) |

The one slide that newly leaves a row off: `compare-287-capacity+long-tasks+renames+reordered`
(0 -> 1 row; 92 -> 94 rows at 3.4 pt). Left-off changes on the slides that leave any:
-3 x1, -2 x1, -1 x6, 0 x25, +1 x3, +3 x1.

### Where the dates went (bars only)

| | Timeline (6,447 bars) | Compare (6,737 bars) | both (13,184) |
|---|---|---|---|
| three runs | 6,084 (94.4 %) | 6,076 (90.2 %) | 12,160 (92.2 %) |
| G2 fallback (drawn as 2.2 drew it) | 363 (5.6 %) | 661 (9.8 %) | 1,024 (7.8 %) |
| START outside-left | 5,763 (89.4 %) | 5,573 (82.7 %) | 11,336 (86.0 %) |
| START inside-left | 321 (5.0 %) | 503 (7.5 %) | 824 (6.2 %) |
| FINISH outside-right | 5,167 (80.1 %) | 5,271 (78.2 %) | 10,438 (79.2 %) |
| FINISH inside-right | 917 (14.2 %) | 805 (11.9 %) | 1,722 (13.1 %) |
| both dates inside | 157 | 41 | 198 |
| complete bars carrying an inside date | 213 | 241 | 454 |

Fallback by reason: the bar cannot hold the date(s) it has no chart room for — 363 (Timeline) + 425
(Compare); a date would have to stand inside ACROSS the row's own low connector — 216 (Compare, small
rows); a ghost-only (REMOVED / DUPLICATE prior copy) bar with no chart room beside it — 19; the
item's own check or tag would stand on a date (their last resort is ON the bar) — 1.
Fallback by profile is uneven by construction of the population: `edge` profiles 34.0 %
(Timeline) / 20.6 % (Compare); `template` 0 %; `capacity` 2.0 % / 9.6 %.

### Where the NAME went (bars)

| | 2.2 (one label) | three runs |
|---|---|---|
| right of the shape | 7,090 (53.8 %) | 7,282 (55.2 %) |
| left of it | 3,937 (29.9 %) | 3,546 (26.9 %) |
| inside the bar | 1,579 (12.0 %) | 1,917 (14.5 %) |
| rows of its own | 573 (4.3 %) | 439 (3.3 %) |

Why capacity does not fall: the name alone is shorter than `Name (start – finish)`, so more names
fit inside their bars and fewer fall to rows of their own; the two dates take about what the
parenthesis took, split between the two ends.

## STOP RULE

- slides with rows left off: 36 -> 37 (+2.8 %; Timeline 18 -> 18, Compare 18 -> 19, +5.6 %) — not
  "more than a quarter".
- median label size: 8.72 -> 9.14 pt (it ROSE; Timeline +0.22, Compare +0.28) — not "falls by more
  than 1 pt".

NOT TRIPPED. The build goes on.

## What the measurement found that the contract does not say (for the lead)

1. NEIGHBOURS — text now faces text more often. On a shared row the packer still keeps 4 pt between
   two items (smallest 4.003 pt, as in 2.2), but what stands either side of that gap changed:
   pairs under 5 pt apart in which TEXT faces TEXT: 13 (2.2) -> 46; under 8 pt: 52 -> 187; under
   14 pt: 136 -> 441 (of ~7,280 pairs). In 31 pairs under 5 pt (124 under 8 pt, 299 under 14 pt) a
   NAME or a FINISH date is followed by the NEXT item's START date: `[A] 12/5/26 Name A | 1/4/27 [B]`
   — the name is 3 pt from its own date and 4 pt from the other item's date. A date run stands
   5 pt from its own bar (G3) and may stand 4 pt from another item: 2 outside date runs of 21,774
   have another item's SHAPE nearer than their own bar, 40 another item's TEXT.
   Not a fault of the "nothing overlaps" kind; a WHOSE-IS-IT risk of the kind
   `label_not_by_own_shape` was written for. One-place remedy if the lead wants it: have an item's
   extent keep air beyond an outside date run (2 pt would restore "nearer its own shape than any
   other's"). NOT built — the contract says "first-fit unchanged".
2. A complete bar can now carry an inside DATE (454 bars): ADR-0526's "a complete bar never takes
   an inside label" still holds for the NAME (the check stays with it), not for a date — that is
   the operator's ruling 1 ("or inside the bar extents if necessary").

## Readings the prototype took (all carried into the build; each is one place)

- R-a. A REMOVED row (and a DUPLICATE NAME prior copy) hugs its ghost from OUTSIDE only: a ghost is
  not a solid bar (2.2 never sets a label inside one), so "no chart room beside it" is G2.
- R-b. On Compare a date takes a side only where the row ends with the current bar, else the free
  span between ghost and bar when 2.2's own `gap` rule allows a label there (connector clear,
  `max(GHOST_CLEAR, label_pt)` from the ghost), else inside — and never inside ACROSS a low
  connector (`shaft`). These are `place_label`'s own three rules, applied to a date.
- R-c. The name is then placed by `place_label` itself, handed the bar plus its outside dates as the
  shape and, as the bar, the room the inside dates leave.
- R-d. A name on rows of its own begins under the BAR's left end (not under its start date), so it
  still shares x with its own bar.
- R-e. When the item's own check or tag would land on a date (their last-resort places are on the
  bar), the item is 2.2's (G2).

---

# AFTER THE BUILD (same population, same instrument: `build/D1/measure.py ... built`)

## The prototype and the build agree — exactly

`python -B build/D1/agree.py build/D1/proto2.json build/D1/built-final.json` ->
`648 slides, 13183 bars compared · slides that differ (rows / items / left off / name column /
label size / row pitch): 0 · bars whose runs differ (mode, side, inside, name placement, x beyond
1e-06 pt): 0; largest x difference 0.000e+00 pt`.

Two things to know about that sentence:

1. It was first true for the contract-literal rule: the build as first written against the STEP-1
   prototype (`proto.json` vs `built0.json`: 0 slides, 0 of 13,184 bars, 0.0 pt).
2. The build then gained ONE thing the STEP-1 prototype did not have — `DATE_AIR` (2 pt of air
   beyond an outside date that ends its item's extent; the deviation is explained in `D1-L.md`).
   The prototype was given the same rule (`proto.py`, `air`) and re-run over the PRISTINE tree
   (`proto2.json`); that is the pair compared above. So the table below differs from the STEP-1
   table by exactly the air's effect, which is itemised.

## Final numbers, 2.2 -> built (`python -B build/D1/compare.py build/D1/base.json build/D1/built-final.json`)

| | Timeline (324) | Compare (324) | both (648) |
|---|---|---|---|
| rows unchanged / grew / shrank | 177 / 52 / 95 | 147 / 48 / 129 | 324 / 100 / 224 |
| growth, by how much | +1: 39, +2: 7, +3: 3, +4: 1, +6: 2 | +1: 37, +2: 10, +3: 1 | +1: 76, +2: 17, +3: 4, +4: 1, +6: 2 |
| shrinkage, by how much | -1: 54, -2: 30, -3: 10, -4: 1 | -1: 81, -2: 36, -3: 11, -5: 1 | -1: 135, -2: 66, -3: 21, -4: 1, -5: 1 |
| rows in all | 7,708 -> 7,638 | 9,105 -> 8,974 | 16,813 -> 16,612 |
| MEDIAN label size | 9.95 -> 10.17 pt | 7.83 -> 8.11 pt | 8.72 -> 9.14 pt |
| slides at the 14-pt cap | 112 -> 122 | 83 -> 88 | 195 -> 210 |
| below 5.0 / 4.6 / 4.2 pt | 52/42/37 -> 50/40/36 | 74/62/55 -> 71/63/54 | 126/104/92 -> 121/103/90 |
| at EMERGENCY (3.4 pt) | 26 -> 26 | 38 -> 39 | 64 -> 65 |
| label smaller / larger / same | 5 / 103 / 216 (worst -1.25 pt) | 9 / 111 / 204 (worst -0.42) | 14 / 214 / 420 |
| SLIDES WITH ROWS LEFT OFF | 18 -> 18 | 18 -> 19 | 36 -> 37 |
| rows left off in all | 344 -> 338 | 338 -> 340 | 682 -> 678 |
| items drawn | 11,246 -> 11,252 | 11,716 -> 11,714 | 22,962 -> 22,966 |
| layout time (648 layout calls) | 16.37 -> 18.56 s | 18.09 -> 19.18 s | 34.46 -> 37.74 s (+9.5 %) |

Bars: 13,183 drawn. Three runs 12,158 (92.2 %; Timeline 6,084 = 94.4 %, Compare 6,074 = 90.2 %);
drawn as 2.2 drew them (G2) 1,025 (7.8 %; Timeline 363, Compare 662). START beside 11,332
(86.0 %), inside 826 (6.3 %); FINISH beside 10,436 (79.2 %), inside 1,722 (13.1 %); both inside
198; complete bars carrying an inside date 455; ghost-only (REMOVED) bars with runs 162 of 182.
G2 by reason: the bar cannot hold the date(s) it has no chart room for 363 + 426; inside would be
ACROSS the row's own low connector 216; a ghost with no chart room beside it 19; the item's own
check or tag would stand on a date 1. The NAME: right 7,246 (55.0 %), left 3,540 (26.9 %), inside
1,958 (14.9 %), rows of its own 439 (3.3 %) — 2.2's one label: 53.8 / 29.9 / 12.0 / 4.3 %.

STOP RULE on the built numbers: slides with rows left off 36 -> 37 (+2.8 %); median label size
+0.42 pt. Not tripped.

## What the 2 pt of air cost and bought (build without it -> build with it)

| | air 0 (the contract's letter) | air 2 (built) |
|---|---|---|
| rows in all | 16,597 | 16,612 (+15: Timeline +2, Compare +13) |
| slides whose rows moved | — | Timeline 7 (-4: 1, +1: 6), Compare 10 (+1: 7, +2: 3) |
| median label size | 9.14 pt | 9.14 pt |
| slides below 5.0 pt / at EMERGENCY | 120 / 64 | 121 / 65 |
| slides with rows left off / rows left off | 37 / 677 | 37 / 678 |
| outside date runs with ANOTHER item's shape nearer than their own bar | 2 | 0 |
| ... with anything of another item within 6 pt | 79 (8 shapes, 71 texts) | 0 |
| neighbour pairs under 5 pt in which text faces text | 46 | 7 (6 name-to-name, 1 tag-to-name; 2.2 had 13) |
| ... in which a name or a finish date faces the NEXT item's start date | 31 | 0 |
| ... the same under 8 pt / under 14 pt | 124 / 299 | 66 / 240 |
