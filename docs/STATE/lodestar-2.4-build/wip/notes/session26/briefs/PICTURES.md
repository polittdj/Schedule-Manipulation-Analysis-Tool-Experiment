# Pictures of LODESTAR 2.10.0, before any code (rules: COMMON.md)
The operator judges pictures before anything is built. Make a MOCK in a scratch copy and draw what the plan promises. Nothing in the main checkout changes.
- S = /tmp/claude-0/s/136670852619/scratchpad. `S/base` = clean 2.9.0 (never edit). Work in `S/pictures/`: `mock/` (your copy: only `src tests tools lodestar pyproject.toml` of base), `shots/`, `NOTES.md`.
- Write `mock/src/schedule_forensics/reports/onepager_tiers.py` for real (Design rules 1 to 6 and R-A195-1 to 7): it is the prototype the builder will start from. Pure functions, dates in, bands and labels out; no drawing. Then teach
  `static/lodestar_slide.js` to draw `tiers`. The choice may be handed to the mock by an environment variable; no record, no Undo.
- Start from session24's `pictures/drive.py.txt` (Server helper, the operator's 18 tasks with Text4 / Flag13, painting a layout into a 1440 x 810 div).
- Slides, all in the Bright view, 2x: 
  (a) the operator's 18-task list on Large Test File: today, then Fiscal years (October) / Quarters `Q1` / Months `Jan`;
  (b) the long list (Large_Test_File2, swimlane Event, include Handoff; 11 to 12 years): today, then Fiscal years / Quarters / Months asked for, months left out because they do not fit;
  (c) the same file as (a), or TP4_DataCenter, with a 3-month date window that holds real bars: today, then Months / Weeks / Days, so that the day's label on the line and the bars' ends can be judged; if days do not fit
      3 months in the real chart width, use the longest window where they do and say so;
  (d) a Compare (session24's job d): today, then Fiscal years / Quarters / Months;
  (e) the box itself, "Timescale", as it would look in LODESTAR's page: a static pane built from the page's own components and CSS (copy the Swimlane backgrounds pane's markup): Top row, Middle row, Bottom row, Years run,
      the button, and the sentence for a row that does not fit. Not wired.
- Compose sheets for a person: PNG, 1800 px wide at most, "TODAY" above "2.10.0", one plain title line, and under each pair a 3x crop of the header strip, because 6-pt type is what he must judge. No arrows over data. No text that
  is not true of the picture. Put them in `S/pictures/sheets/` as 1-fiscal.png, 2-long-list.png, 3-days.png, 4-compare.png, 5-box.png. LOOK at every one before you return it.
- Measure and return: for each slide the rows drawn, their form and type size, the narrowest band and its label width; whether any label overlaps another, the data-date marker or a band edge; whether every bar, piece and lane is where
  it was (compare the layout JSON of base and mock below y = 75).
