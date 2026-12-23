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

## 3b (the painters and the proof), 2026-12-23
- **One shape a task.** PowerPoint: `Activity: <name>` is one custom shape, a rounded box a piece (true arcs, DrawingML's own 16.667 % corner), its alt text once; under it one `Work stopped: <name>` (muted ink, `sysDot`, 1 pt); over it one
  `Done part:` and, where the work ends inside a piece, one `Done mark:`. The PDF is the same, name for name. The page: one `<path>` a bar, one a ghost, one for the dots, and copies of the bar clipped to the layout's runs. No painter computes a date.
- **A window wholly inside a stop.** The PowerPoint's `Activity:` (and a REMOVED row's `Prior activity:`) is there with neither fill nor outline and keeps the alt text a deck that lost its record is rebuilt from; the dotted line is what one sees
  and clicks. The PDF draws the dots alone. On the page the hit area and the hover stay.
- **New layout fields** `worked` and, on Compare, `ghost_worked` (last of `ADDED_2_9_ITEMS`, `ADDED_2_9_GHOST`): every piece's true dates, uncut, for the hover. "worked 2024-07-22 → 2024-11-01, ...", on Compare "prior worked" and "current worked".
- **Legend** `split`, "Dotted: work stopped", decided in days as the shading's entry is: a stop of a CURRENT bar in view.
- **One rule of 3a's made stricter** (default taken): a text in a stop leaves a dot at least on each side (`dots_air`, `SplitRow.rooms`). Before, at 8.3 pt and up, a text that just fitted a stop could hide all of its dots, with the legend still
  saying "Dotted". Judged on 239 slides (869 split bars, every month and quarter of four files): 0 faults, 13 names on rows of their own.
- **POLARIS²** is never handed a piece: its two pages read Excel lists only. Proved by dropping LODESTAR's three exports of a slide with stops on each of its doors (nothing loads), a real list beside them (it loads), and by `app.py` naming no
  module that holds a piece.
- **Proof.** `tests/reports/split_paint.py`: reads the finished pptx, pdf or page back (never the layout) and judges it against MPXJ's table and the raw Start, Finish, Stop and percent, by a ruler that is itself a bar on the slide.
  `tests/reports/test_onepager_split_exports.py` (44) and `tests/lodestar/test_lodestar_splits_browser.py` (19): all 130 split bars and 205 stops of four files in each of the three painters; Compare, 20 split bars and 24 split outlines, 6 of them
  of removed tasks; the four bars of MS Project's screen rendered by LibreOffice and poppler, pixel by pixel; both markings on a deck of two slides with splits on each; four views, reveal, reduced motion, print.
- **Oracles.** `page_space_oracle`: `split_legend` (48 kinds), and every stop must show dots, not only a text. `deck_oracle` asks the `split` entry per page.
- **Tests changed, each with a lead note:** `stopped_tasks` (3849 and 3858 are shaded on their pieces; `Done part:` 7; the notice's words, since the slide's legend says "work stopped"), `progress_exports` (SSI spans 5 and marks 3: 3849's done point
  lies in a stop; the PDF's re-stroke judged a piece at a time), `splits` (two more field names), `progress_oracle` (the count of kinds).
- **Looked at:** the operator's 18 and Compare L to L2, whole and January to March 2025: page (Bright; Compare also Dark, High contrast, Console), PowerPoint through LibreOffice, PDF, print; File2's 100 on two slides at 5 pt (PowerPoint, PDF). Pieces,
  dots and shading agree in all. 5543's stop is a notch of one to three dots; the dots of a stop under a prior outline run through it, as ruled. PowerPoint itself and Edge: UNVERIFIED.
- **For the lead.** V1-7 (a restored PRIOR with no pieces beside a CURRENT with stops: a whole outline beside a broken bar, and the page says nothing) is live now that ghosts are drawn in pieces. Not built: no ruling in the log. V1-1 likewise.
- **Mutants.** 35 in the program (each in a scratch copy; `mut.py` in the scratchpad's `b3b`), all red by name; two lived at first (no dot kept beside a text; a corner's arc turned the wrong way) and have a witness each now. Besides them 28 planted
  faults stand in the tests themselves: the same rules broken in each painter and named by the judge.
- **Byte check, final source:** 1,015 cases, 5,075 cells, 0 differ from `efa90cea` with 2.8.1's rules put back. Seen when planted: the pieces left in (PowerPoint, PDF, layout of the two cases that hold splits), the done parts left in (all five
  carriers), a tint (458 cells), the line's colour (128).
- **At the cap:** one task of 5,000 pieces: layout 0.2 s, PowerPoint 0.3 s (0.5 MB), PDF 0.7 s.
- **Gates (3b).** The 186 modules that name the One-Pager or LODESTAR, a module at a time, four side by side, from a frozen copy of the first full source; then, on the final source, the 73 that the build touches or that read its exports, oracles
  or painted page. Red at the end: this container's known ones only (2 `pdfdetach`, 2 `test_onepager_caption_browser`; the latter ran in the first round). Python 3.10, PowerPoint and Edge: UNVERIFIED.

## 3c (the words)
- Written: `lodestar/README.md` (intro, "A list too long", "Restore a slide", "What changed in 2.9.0" with "Opening a 2.x export", "Limits of 2.9"), `docs/USER-GUIDE.md` (12c and the LODESTAR history), `docs/DESIGN-SYSTEM.md` 7c (splits),
  `schedule_read.py`'s docstring (the sentence that still said a stopped bar is left unshaded). Not VERSION, not the ADR. The README's last line still says Version 2.8.1.
- Checked by running: order and a summary above its tasks; two a row at 46 to 300 tasks, one a row at 18 and 30; a zero-width stop one day wide; a window inside a stop (dots, hover dates, legend); Compare "unchanged" and a REMOVED row's
  outline in pieces; 2.8.1 (`git show efa90cea:lodestar/LODESTAR.pyz`) refuses a split Timeline's PowerPoint by name; 2.9 restores 2.8.1's with the "may not say where work stopped" notice; the record-lost sentence.
- Measured: 60 made-up lists of 10 to 199 tasks in 1 to 6 swimlanes: 19 take more slides than in 2.8.1, 0 fewer (95 slides against 75); of the 41 with the same count, 34 have smaller type, 1 larger.
- Disclosed as limits, both live (VERIFY-A193-opus1 V1-1 and V1-7): a restored withheld bar beside a split task is not named; a restored PRIOR beside a live CURRENT with stops draws whole, unsaid. If either is fixed, take its sentence out.
