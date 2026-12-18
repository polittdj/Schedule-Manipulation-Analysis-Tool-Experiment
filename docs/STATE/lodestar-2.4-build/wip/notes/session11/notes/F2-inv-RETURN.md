# F2-inv RETURN (A177): DONE
Uptime at the end was 19:45, load 2.3. Everything is in `$B/scratch/F2-inv/`. `wt/G2` was untouched (status md5 f0b81c62).

## The 11 decks
compare-024, 095, 096, 158, 174, 203, 222, 258, 269, 312, and timeline-212.
- My HEAD-layout model found the 10 compare decks.
- timeline-212 shows up only without status column 'F', which JOIN-v-r1 left out. Without it the legend is one row shorter (legend_y0 487.0 against 477.5).

## Step and numbers
On all 12 refused pages, `fit_rows`'s first check fails: item rows × the floor pitch is more than avail. Steps 1-3 then break and `emergency_gutter` returns None. No swimlane name adds a row, so JOIN-v-r1's "3-line name" cause is REFUTED.

| Deck | Rows × pitch | Avail |
|---|---|---|
| 024 | 24×14.167 | 332.5 |
| 095 | 33×12.5 | 395.5 |
| 096 | 29×10.833 | 306 |
| 158 | 27×10.833 | 285 |
| 174 | 39×10 | 388.5 / 381.5 |
| 203 | 38×10.833 | 395.5 |
| 222 | 28×10 | 276 |
| 258 | 29×11.667 | 325 |
| 269 | 39×10 | 388.5 |
| 312 | 28 / 27 ×11.667 | 325 / 311 |
| timeline-212 | 25×11.667 | 285 |

## Class (a) on all 11: the model is wrong
- **The window switches on a rule.** With `window=W`, HEAD applies its window-only `no_other` clause (`onepager_compare.py` ~1950). That puts unchanged rows' labels inside their bars: 1-12 per page with the window, 0 without it.
- **Without the window HEAD overflows too.** With no window and the timescale pinned, HEAD leaves 1-5 rows off every page.
- **Population check.** This no-window model fits the next size at K on 0 of 164 decks. At the product's own size it matches the product's K on 164 of 164.
- **Hand-built decks at the bigger size.** d.1 finds 1-20 `page_fault` on each.
- **Control.** The same build at each deck's own size gives 0.

## One column
When each page may take its own column:
- **Fewer slides on 2 decks.** timeline-176 goes from 3 slides at 7.0 pt to 2 at 5.0 pt. timeline-A14 goes from 3 to 2.
- **Bigger at the same K on 18 decks.**
- **Why.** On the deck's column (176), a page packs 1-4 more rows. On timeline-A14 and compare-A04, the deck's column (108) gives swimlane names extra rows.
- **What the oracle says.** 16 of the 20 decks fail `timescale_differs`. Four are clean, each with one shared narrower column: timeline-158, timeline-176, compare-032 and compare-096. Those four are class (b): `deck_gutter`'s 6.0-pt default costs them size, or a slide.

## UNVERIFIED
- I made no renders.
- Whether swimlane names below 6.0 pt are acceptable is the lead's ruling.
