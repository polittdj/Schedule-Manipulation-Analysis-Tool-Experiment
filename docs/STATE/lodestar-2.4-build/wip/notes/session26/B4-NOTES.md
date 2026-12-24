# Builder 4 of LODESTAR 2.10.0: notes. First part: STOPPED on item 3 of the brief (type size is lost)
- State: `src/`, `tests/` and the archive are as Builder 3 left them. The unfinished code is `b4/wip-layout.diff.txt` (applied in 39554a3 and then taken away): the number in both layouts, `PERCENT_NUMBERS`, `show_percent` (the layouts' side of the switch), the legend entry in the
  three painters, the hover. NOT TESTED: no suite was run on it, no mutant, no picture looked at. The instruments of item 1 were not written first, as the brief asks: I built the layout first to measure item 3. Whoever goes on writes them before trusting the patch.
- Measured (`b4/hash.py.txt`, `b4/cmp.py.txt`): the layouts of all 761 deck cases, their |chosen and |window variants where a number is possible, the byte check's 24 real-file cases and the kit's 14 real decks: 857 layouts. Tree a437e34 against the patch.
  Constant OFF: 857 of 857 equal. Constant ON: 102 differ, each has a number, and none without a number differs. 29 of the 761 deck cases. No slide is gained anywhere.
- LOST TYPE SIZE (labels), number on: the operator's pair (Large Test File against 2, his 18 tasks), window 2025-01-15 to 03-15: 14.0 to 11.36 pt; window 01-15 to 04-15: 10.87 to 10.00; TP4 v1+v2+v3 on one Timeline: 7.81 to 7.57.
  Legend only: t3-ssi-timeline-window, narrowed again: 5.75 to 5.0. The two windows are Compare slides with usual rows (the timescale is not in play). His 18-task Timeline, his whole pair, the long list, the long pair and Hard_File keep page count, size and rows.
- The rest of what moves at the same size: a second legend row on 5 cases (a third on t3-ssi-timeline-window|chosen); t3-ssi-timeline-window: 25 of its items on another of its 29 slides; TP4 v3/v4 with Pushed by: one row more.
- WHY (`b4/pair.py.txt`): one name decides. In the two-month window only UID 5540 matters (its number left off: 14.0 again; any other left off: still 11.36). At 14 pt its one label, name and dates, stands in the
  stop of its split bar (290 pt wide); with "85%" it is 323 pt and that place no longer holds it, so the slide takes the smaller size. The next size down is not near, because the size also decides which other names fit.
- A shorter legend text helps only one case (18-like list with risks and a window keeps one legend row with "% complete in the file"); it changes no label size (`b4/why.py.txt`).
- Earlier "nothing moves" (PERCENT-A195.json) held for the lists it ran: the 18-task Timeline and its whole Compare, the 185-task list, 64 schedule cases. Windows on the operator's pair and TP4 on one Timeline were not among them.
- Switch and size: with the number on or off, such a slide also changes its type size when the switch is pressed.
- For the wrap: `with_percent` / `tied` in the patch hold the number to the last word of the name by a private character; a name of one word wider than the chart keeps a letter with it.
- POLARIS²: read, not run: its two pages take Excel lists only (no percent), so the number cannot appear there.

## Second part, after R-A195-25 and 26
- [0] The box's two words (4efc850): tests first, 24 red; then green.
- [1] Instruments (e0a4d03): `tests/reports/percent_oracle.py` reads percent, Milestone, Summary and dates from the raw XML by itself, reads labels, dates, bars, legend and hover back from the PowerPoint, the PDF and the page, and names 19 planted faults. On the tree without the number: 25 of 27
  export tests and 16 of 16 page tests red ("missing: Unique ID 6528 says nothing, the file says 58%"). After the patch: green on eleven real decks (`tests/lodestar/percent_kit.py`), PowerPoint, PDF and page.
- [2] The number (39554a3; that commit alone has 7 page tests red, the page-space oracle learned the number in 17bd2d4). POLARIS²'s two pages read Excel lists only, so no number can appear there; nothing of them changed.
- [3] `b4/changed-cases.txt`: the 102 layouts that change, by name, with what else moved. Final code: constant off equals a437e34 on 857 of 857; on, 29 of the 761 deck cases, typed in `tests/reports/test_onepager_percent.py`; no slide gained.
- [4] The switch (17bd2d4). `onepager_percent` / `onepager_compare_percent`, verb `percent` (`on` / `off`), record key `percent: false`. Hidden is written only on a page that holds a schedule: a page of Excel lists keeps 2.9.0's record even with the switch off.
- A record that hides it is read whatever its lists are: a PowerPoint of several schedules that lost its record comes back as a plain list and still says "hides the % complete".
- In Excel all five lines are in every 9; a deleted line is named before any other fault, the years line before "no row".
- Notices: "so LODESTAR cannot tell how much of the bar is done" was no longer true beside a number; it now ends "so there is no date to shade to. The number after its name is the file's own % complete." Hidden: no such notice; a bar whose work could not be read moves to "Work stops that could not be read".
- [5] Released archives RUN on the exports (`b4/make9.py.txt`, `b1/drop9.py`): 2.9.0 and 2.8.1 refuse 56 of 56 hidden ones by name; 2.9.0 opens 28 of 28 shown ones; 2.8.0 opens only a PowerPoint that lost its record (disclosed in the README).
- Shots looked at (18 tasks and pair, Bright and Console, on and off; two-month pair, several schedules with a bar by hand, Hard File in Dark; the menu): every number whole and readable; "79%" is crossed by the shading's end mark and stays readable.
