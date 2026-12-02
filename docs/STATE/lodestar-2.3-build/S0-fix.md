# LODESTAR 2.3 - stage S0-fix (role O): the instruments mended after V0's attack

Started: Wed Dec  2 01:48:22 UTC 2026
Head at start: 9df850c14268130f28c3038197315724bb60c2fe
Branch: claude/lodestar-app-updates-q4xos3
Earlier attempt at this stage: none (git log --grep "LODESTAR 2.3 S0-fix" -> 0 lines; no S0-fix.md in build23/).

## Log

- 01:48-02:20 READ (QC-2): the WHOLE contract draft (1,301 lines: ask, rulings, D1-D10, A1-A12 amended, seams, kill map,
  stage plan, RULINGS 1-22, names, the lead's changes, Field contract (S0b)); LEAD.md (probe 1, ruling 15); the hand-overs
  S0a.md (to the appendix), S0b.md (to the probes), S0c.md (log, runtimes, hand-over, disputes, open, unverified);
  V0.md (log + task tables; probes' sources as needed); `tests/reports/page_space_oracle.py` (1,844 lines) and
  `tests/reports/deck_oracle.py` (1,470 lines) in full.
- FACTS at start: `git diff --stat 88fd0cf8 HEAD -- src/` empty (src IS LODESTAR 2.2); the five instrument files in
  `scratchpad/v0/tree` (V0's copy, 952265b0) are `cmp`-equal to HEAD's - V0's reproducers run on the head's instruments.
- 01:55 V0's two self-contained reproducers on the head's instruments (`cd scratchpad/v0/tree && PYTHONPATH=$PWD/src python
  ../probes/r01_selfcontained.py`, `r02_selfcontained.py`; logs `build23/S0fix/out/v0_r01_before.log`, `v0_r02_before.log`):
  every line as V0 reports it - F-A (both) `{}`, F-D `{}`, F-C `{}`, R-12 `{}`, R-11 `{}`, R-19 `{}`, D5 `{}`, D9 `{}`;
  the author's twin `count_not_tight` x 3 and `{}` once no slide states `lanes_y0`. REPRODUCED.
- 02:00 MY OWN DUMPS of the population as LODESTAR 2.2 draws it (src = 88fd0cf8), all 697 cases (648 + 49 appended),
  through `pop.build` (`build23/S0fix/probes/dump_all.py <repo> <mode> <out>`): 16:9 in 59.8 s; 11 x 17 under S0a's
  13-global stand-in (`page_patch23.py`, mode `full`) in 38.0 s. Each line: the layout as `dataclasses.asdict`, what the
  case asks (lanes, rows, title, risks, links).
- 02:05 MEASURE 1 (`probes/measure1.py <dump>`; `out/measure1_16x9.txt`, `out/measure1_11x17.txt`) - what the mended
  rules may read, measured before any rule was written (QC-3: each premise attacked on the population first):
  | fact of the 2.2 layouts | 16:9 (697) | 11 x 17 stand-in (697) |
  |---|---|---|
  | links asked / drawn / not drawn | 195 / 190 / 5 | 195 / 195 / 0 |
  | a link NOT drawn although both its ends have a current shape (`x0`) | **0** (all 5: an end is a row left off) | 0 |
  | year bands / with a blank label / whose label is not the calendar year of the band's middle (t0, t1, x0, x1) / duplicate labels | 2,331 / 0 / **0** / 0 | 2,331 / 0 / 0 / 0 |
  | bands / first band not at `lanes_y0` / last not at `lanes_y1` / a gap other than 2.0 pt / band != `rows` x `row_h` + 5 | 5,671 / 0 / 0 / 0 / 0 | 6,010 / 0 / 0 / 0 / 0 |
  | a band whose LAST row holds no shape and no label line (a band as tall as its NAME) | 218 | 136 |
  | shapes / `x0` != x of the item's start date on the stated scale | 25,769 / **0** | 26,641 / 0 |
  | bars whose `x1` != x of their finish date (a least bar width) | 80 | 48 |
  | `today_x` == x of `today_iso` on the scale / no data date drawn | 683 / 14 | 683 / 14 |
  | one-slide lists at 7 pt or more: label 14 (the cap) / label over row pitch otherwise | 200 / 0.30 to 0.60 (22 at 0.6000) | 402 / - |
  WHAT FELL (QC-3): (1) "a one-slide deck's label is min(14, max(7, 0.6 x row pitch))" (V0-16's sentence, the
  contract's D2 "the label 0.6 of the row pitch") is NOT a fact of 2.2's slides: `fit_rows` (`onepager.py:1696`) only
  ever SHRINKS the label while the rows re-pack, and the pitch then fills the zone - label / row_h runs 0.30 to
  0.60 on 190 one-slide lists. No geometry-only rule can state the fill's label; (2) "a band's last row is never
  empty" is false of 218 bands (a band bound by its name) - not a rule; (3) the 2.2 COMPARE legend is a FIXED set
  (344 of 344 slides carry `activity`, `ghost`, `slip`, `pull`, `new`, `removed`; `done` on 330): ruling 11's rule is
  FALSE on 2.2 Compare slides, so it is an OPT-IN rule (asked for by the deck oracle), never a default kind.
- 02:10 MEASURE 2 (`probes/measure2.py <repo> <dump>`; `out/measure2_16x9.txt`, `out/measure2_11x17.txt`), both pages:
  every item's row centre is ON its band's row grid (`y0 + 2.5 + (r + 0.5) x row_h`, r a whole number inside the
  band's `rows`): 26,195 / 27,128 items, 0 off; NO header line wider than its zone in any painter's face (736 + 712
  title and subtitle lines at 16:9, 699 + 726 at 11 x 17); no one-line subtitle under 6.2 pt that fits a point larger
  (39 slides set it under 6.2 at 16:9, 2 at 11 x 17); a legend entry's advance is `13 + its text in the WIDER of the
  two legend faces + 9.0` on 8,570 / 10,163 entries (to two decimals), entries of a row stand `x + w` apart, and NO
  row breaks although the next entry's advance fits before `w - 16` (667 / 635 row breaks; in 61 / 45 the next
  entry's INK alone would fit - the product wraps by the advance). The legend's own order: activity, milestone |
  ghost, slip, pull, new, removed | done | today | risk-high, -medium, -low | link | the chips.
  WHAT A 2.2 LEGEND CARRIES AGAINST WHAT ITS SLIDE DRAWS (ruling 11): every kind of thing drawn has its entry on
  697 of 697 slides at both pages; the reverse is false of 2.2 - a Compare carries `new`, `removed`, `ghost`,
  `slip`, `pull` whatever it draws (344 of 344), a Timeline `activity` on 16 slides with no bar, `milestone` on 11
  with none, `done` on 15, `today` on 8.
- 02:15-03:05 THE PAGE ORACLE, first cut of the mended rules (`tests/reports/page_space_oracle.py`), and the two test
  modules re-derived where a twin now says more (each with a dated comment; nothing loosened):
  * V0-01 `link_missing`: a link whose two ends are drawn on the slide (each item a current shape, each END inside the
    operator's date window - `Expect.window`, new, `None` by default) is DRAWN: no note stands for it.
  * V0-02 `year_label_missing`: a band is labelled when a TEXT is painted (a blank `label` at a stated `label_x` is no
    label), and a label is its band's own calendar year on the stated scale (`t0`, `t1`, `x0`, `x1`; unreadable:
    `field_missing[t0]`).
  * V0-03 R5 also holds `lanes_y1` to the bands as DRAWN (`lanes_short_of_caption[bands]`).
  * V0-05 `lanes_y0` joined `REQUIRED` (19 fields).
  * V0-06 2.2's pointer is read at the END of a box line (`+N more in the change log`), never in the operator's words.
  * V0-07 ruling 11 = `legend_not_what_is_drawn` (OPT-IN, asked by the deck oracle); ruling 13 = `legend_wrapped_short`
    (R7, default-on: 0 on 1,394 real layouts), judged by the oracle's own advance, never by an entry's `w`.
  * V0-08 ruling 15: `today_y0` read (the year row's top when absent; stated, it is the row's top or its foot
    `year_y1`, else `field_missing[today_y0]`); the head and the line start there; a lowered start owes a gap over the
    year row (`today_line_on_text[today_gaps]`).
  * V0-09 ruling 9: with `text_under_floor` asked, `year_pt` / `sum_head_pt` / `caption_pt` not stated by a slide that
    draws the text are `field_missing` by field.
  * V0-12 R6: a header line wider than its zone (a painter must squeeze it) and a one-line SUBTITLE under 6.2 pt that
    fits a point larger are `header_short_of_edge`.
  * V0-13 `marking_faults(..., readme=)` and `Expect.readme`.
  Re-derived twins (the oracle was right each time): an off-slide title is also a header line its zone does not hold;
  a band moved without `lanes_y1` is also R5's; a legend entry dropped to a row of its own / a wrapped entry its row
  holds whole are also ruling 13's; `REQUIRED` 18 -> 19; the HAND-BUILT DECK gained a "Logic link" legend entry on
  the slides that draw a link (ruling 11 named the instruments' own clean deck: it drew links and said nothing);
  `_years` states the scale its bands are the years of; a size that is not stated is ruling 9's twin.
  `python -m pytest tests/reports/test_onepager_page_space.py tests/reports/test_onepager_deck.py -q` ->
  **526 passed, 518 skipped in 73.1 s** (before the stage: 517 / 508).
