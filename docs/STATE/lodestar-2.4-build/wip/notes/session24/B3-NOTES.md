# Builder 3 notes: the splits drawn
## 3a (the layout), 2026-12-23
- **Geometry, once.** New module `reports/onepager_splits.py` (dates and numbers only; archive 61 to 62 members). `stretches(pieces, window)`: the pieces and stops in view, in whole days, `()` when no stop shows (the bar is
  then the solid bar it was, byte for byte). `split_x(...)`: the same on the bar as drawn, short pieces widened. Both slides call them from their packer; the texts are placed by `op.SplitRow` (`rooms`, `dates`, `settle`), which
  `place_runs` takes as `split=`.
- **Fields** (`ADDED_2_9_ITEMS`, `ADDED_2_9_GHOST`, last on both placed items; `plain_items` strips them): `pieces`, `dots`, `shaded`, `mark`; Compare also `ghost_pieces`.
  - `pieces is None`: a solid bar. **`pieces == []`: a date window wholly inside a stop** (key present in the JSON, `[]` is truthy in JavaScript): draw the dots alone, NEVER a solid bar. Ask `is None`, not falsy.
  - `ghost_pieces` the same way: `None` one outline (`ghost_x0..x1`), `[]` no outline.
  - `dots` are already broken under every text and the check that stands in a stop. `shaded` runs each lie in one piece. `mark` is one run or `None`.
  - **A split bar's `progress_x` is always `None`** (a run from the bar's left end would cross its stops); `progress` (the percent) is set when anything is shaded. So a painter that knows nothing of pieces shades nothing.
- **Half done until 3b.** The painters draw a split bar solid and unshaded, as 2.8.1 did, but a name or a date the layout put in a stop is painted over that solid bar in the outside ink; on Compare the ghost is one outline;
  the legend's "Shaded" may stand on a slide whose only shaded bars are split. The notice "does not draw work stoppages yet" and `STOPPED` are gone already (the reason went with the rule that returned it).
- **For 3b.** (1) Legend entry: `any(stretches(i.pieces, window) for i in shown)` on the Timeline, `r.current_pieces` on Compare (a ghost has no dots), in `scene`'s `head`; it changes the legend zone, so rows move. (2) The hover needs the
  true dates: no layout field carries them yet; `OnePagerItem.pieces` / `CompareRow.current_pieces`, `prior_pieces` do. (3) Date runs in a stop are `*_inside: False` with `start_anchor: "start"` / `finish_anchor: "end"`. (4) Tests that say
  "until builder 3b": `test_lodestar_stopped_tasks.py` (the SSI slides' two bars; the count of `Done part:` shapes, 2 now, 7 then). (5) A REMOVED row in a window wholly inside its prior's stop has no shape at all: its click and
  alt text need one.
- **Measured** (every split task of the file in one swimlane; pt a day; "short" = under 3 pt):

  | File | split, pieces, stops | pt/day | pieces under 1 / short | stops under 1 / under 2 / closed | days overstated, worst piece |
  |---|---|---|---|---|---|
  | Large_Test_File, 27 | 27, 86, 59 | 0.516 | 0 / 4 | 0 / 7 / 0 | 56, 5.8 |
  | Large_Test_File, operator's | 4, 10, 6 | 2.101 | 0 / 0 | 0 / 0 / 0 | 1, 1.4 |
  | Large_Test_File2, 100 | 100, 242, 142 | 0.255 | 0 / 11 | 3 / 17 / 0 | 295, 11.7 |
  | Large_Test_File2, operator's | 7, 18, 11 | 0.569 | 0 / 0 | 0 / 0 / 0 | 5, 5.3 |
  | Hard_File; _updated; _updated2, all 110 | 1, 2, 2 bars | 5.438 | 0 / 0, 0, 1 | 0 / 0 / 0 | 1, 2, 0 |

  The 295 days are the 3-pt floor's (R-A193-17), as a one-day task's: the attacker measured 266 to 293 for it.
- **What the labels cost** (split against the same list with no pieces): the operator's 18, Compare L to L2: 9.26 pt against 9.61, 9 names on rows of their own against 8. Worst found: L2 to L, 2025 only, the 27: 5.55 against 5.95 pt, 17 against 10.
- **A date and its end.** The brief says "the start date takes the first piece in view, the finish date the last". Built literally, UID 5541 in January 2025 carries its finish "3/3/25" inside the end of the piece that ended 1/10/25, and
  6997 its start "11/1/24" at the head of a piece that began 1/6/25: each reads as that piece's own date (LAW 2). So where a date window's edge cuts a STOP, the date stands in that stop at the edge, as in the approved
  sketch (its `cells[0]`, `cells[-1]`) and the attack's words ("the first piece or gap in view"), and where it does not fit there the bar keeps one label with both dates. Cost on 132 monthly views of the 27: 7 names on rows of
  their own against 1. To go back: `SplitRow.dates`' first line.
