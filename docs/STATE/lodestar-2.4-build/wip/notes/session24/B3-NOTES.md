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
- **A name under a move** (Compare, R-A193-19). In a stop the connector may run above a name only where the name's halo leaves half of its line (`stop_clear`): so 6997's name stands in its gap as in the approved picture (d) up to a label
  of about 11.8 pt, and takes a row of its own at larger sizes. The rule for a text between a ghost and its bar (the whole line) is untouched.
- **Rules asked on their own** (lead note where an old answer changed). New `tests/reports/test_onepager_splits.py` (50): pieces and stops at MPXJ's table on four files (130 split bars, 205 stops), the four bars at MS Project's screen, no stop over
  a raw `TimephasedData` block, the shading's end worked from the raw Start, Finish, Stop and percent; the geometry by hand and on 4,000 made-up bars; windows; texts; Compare; the oracles' own teeth. Every slide in it is also judged by
  `page_space_oracle`, which learned pieces (`split_field`, `split_text`, `split_shade`; 47 kinds); `deck_oracle` counts `shaded`.
- **Judged besides, not kept as tests** (page oracle, 0 faults): every month, quarter and year of Large_Test_File, File2, Hard_File_updated and _updated2; Compare L to L2, L2 to L, Hard_File to _updated by quarter and year, with a third and a half of
  the tasks removed; 369 NEW split rows by month. Found and fixed on the way: a REMOVED row's label under a stop where nothing is drawn; a NEW tag across a piece's edge.
- **Mutants** (`mut.py` in the scratchpad, each in a scratch copy): 46, 45 red by name. Nine lived at first and each has a witness now. The one alive is equivalent: "text measured on the widened piece" (a widened piece is at most 3 pt and
  a text needs 4 pt of pad).
- **Old rules put back** (`put_back_2_8_1`): no stop shows (`stretches` answers `()`) and `_done_part` withholds as 2.8.1 did; checked against a clean `efa90cea` on 9,817 tasks of 15 files (0 differ; 99 done parts came back in 2.9.0).
- **Speed.** At the record's cap: one task of 5,000 pieces 0.17 s; 100 tasks of 50 pieces 3.8 s (0.4 s with none); JSON 0.5 MB. Large_Test_File2's 100: 1.8 s.
- **Not covered.** A bar with fewer days than stops (no real file) shares its 3 pt out equally. A one-day piece between two stops of under 1 pt has no width and shows nothing: seen on no real file (the smallest piece drawn is 1.22 pt).
  A name that a slide's own row cannot hold under a low connector: as above.
- **Byte check, final source:** 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back. Plants on the two cases that hold split tasks (t3, c3): the pieces left in move the PowerPoint, the PDF and the layout; the done
  parts left in move the workbook and the record too.
- **Gates (3a).** The 186 modules that name the One-Pager or LODESTAR, a module at a time, four side by side, from a frozen copy; then the 22 the later commits touch or that had been red, on the final source. Red at the end: this
  container's four known ones only (2 `pdfdetach`, 2 `test_onepager_caption_browser`). `test_lodestar_progress_page.py` had two time-outs under load (the verifier ran beside it) and passes on the second run. Python 3.10 and PowerPoint: UNVERIFIED.
- **Looked at** with a throwaway drawing of the layout (not a painter): the operator's 18 on L, whole and January to March 2025, and Compare L to L2. No text over an edge; 5543's stop reads as a notch of three dots at 2.1 pt a day.
