# The fixer of LODESTAR 2.10.0: notes as I go (verifier 2's findings, R-A195-27 to 30)
- [1] Read: COMMON, FIX, LOG, PLAN, V2's report and scripts, B1 to B4 notes, the rows' module, its oracle and tests, the four cached builds.
- Order: the second calendar learns R-A195-27 first (red on the tree as it is), then the rows, the sentences (28, 29), the cache (30), the demo test, the words, mutants.
- [2] R-A195-27. RED on 0c7eef8 with the new oracle: `test_every_span...[0-3]`, `test_every_data_date_on_the_long_list...` (6 of 6). Every day of the long list as data date: 2,868 (fiscal) and 3,924 (calendar) of 4,169 put a half year's name beside the line without its year, none is left blank; quarters
  on top (six years) 1,696 and 2,234, 14 blank and said; months (19 months) 506 and 506. The numbers 2,868 and 3,924 are verifier 2's count of blanks: the same places, now named.
- [3] R-A195-28. The limit of a row is the least of its own and of each row above it (`_longest`). RED: `test_every_limit_a_note_gives...` at all four widths (first: quarters under half years "19 years"), the typed notes (13 of them). "Show Years above them" is said only where a trial with Years on top draws the row; with three rows
  chosen the finest gives way and is named ("in place of months").
- [4] R-A195-29. "140 days" failed from 1/29/2001 in the last digit: the room test and the limit now share one tolerance (`_SAME`). True reasons for a first day, one day, the data date (`TierBand.why`).
- FOUND BY A WITNESS: two digits were refused in calendar years on a slide that ends October to December 2068, because its FISCAL year is 2069, which that slide does not say. Mended (`_two_digits`).
- [5] R-A195-30. `with_rows` (`web/onepager_common.py`), 20 lines; the choice is in none of the four keys. RED: `test_a_pick_lays_no_slide_out_again` on both pages.
- [6] The demo test: RED 2 of 2 on the old test with the preview answered 2.45 s late (`fix/slowserver.py.txt`); green with the new one. The PROGRAM has a fault of its own there: see the return.
