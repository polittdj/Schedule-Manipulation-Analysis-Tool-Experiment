# Lead A195 log (LODESTAR 2.10.0), started 2026-12-24 13:20Z
- Meter 19.5 % at the start; `get_session`: 1,000,000 tokens. The chat is titled A196 in the app; the operator named the lead A195. Branch `claude/amazing-archimedes-78n7r7`.
- Main's CI for the 2.9.0 merge (`bee6f306`, runs 51547073286 and 51547073268): all 25 jobs and installer-smoke green on the first attempt.
- Six readers (READERS-A195.json), then four attackers on draft 1 (PLAN-ATTACK-A195.json). The operator approved the rewritten plan (PLAN-A195.md) in plan mode, 2026-12-24.
- Asked twice, not answered yet: does the fiscal year start in October and take the name of the year it ends in; Fable's weekly %.

## Rulings (R-A195-N); they win over the plan where they differ
- **R-A195-1** Three rows share today's strip (48/56/64/72, 6-pt type). The swimlanes never move. One row: 60/72. Two rows: 48/60/72 in today's sizes.
- **R-A195-2** Three picks (Top, Middle, Bottom), each option a unit AND its wording; the server puts the longest unit on top. The same unit twice, or no row at all, is refused by name, in the box as well as in the banner.
- **R-A195-3** One pick "Years run": calendar, or one of eleven fiscal starts (February to December). No January fiscal year: it draws calendar years with FY in front. A fiscal year is named for the year it ends in.
- **R-A195-4** Per slide, as the date window: Clear drops it, Swap keeps it, a restore touches its own slide only.
- **R-A195-5** A row is written or it is not there; never lines without names. The unit is never changed for the operator. No writable row: the usual timeline, and the reason.
- **R-A195-6** A day's and a week's label stands on (day) or just right of (week) its own line, because every bar ends at the START of its finish day (R-A194-2, kept). Periods (years, halves, quarters, months) are named mid-band.
- **R-A195-7** A bare quarter or half is written only under a year whose name shows; the top row carries its year itself. A bare day number needs a Months row, else 1/4. `Mon` never stands without its number (the lead's own
  probe: a Monday-to-Friday window would have said only Mon to Fri).
- **R-A195-8** R-A193-27 is WITHDRAWN: as written it silences a true warning (reader and attacker, both by running it). V3-1 stays a disclosed limit. V3-5 goes in first.
- **R-A195-9** The file's `FYStartDate`, `FiscalYearStart` and `WeekStartDay` are not read: 24 of 24 readable files hold the defaults. Disclosed.
- **R-A195-10** The byte check covers LODESTAR's own page state and the painted slide as well as the exports: session 24's script never loaded a `LodestarState` and read no script.
- **R-A195-11** In a three-row timeline a lower row tries 6 pt, then 5.5 pt (today's smallest), before a shorter form or before it is left out. So day numbers fit 92 days on the usual chart (832 pt), and an ordinary three-month window shows days.
- **R-A195-12** (the lead, on seeing the first pictures) The rows must be told apart at a glance: a hairline between rows across the strip (MS Project's "scale separator"), and the top row in bold ink. Three rows in one size and tone read as one
  three-line text.
- **R-A195-13** Words: weeks are offered as `Jan 3` and `1/3` (weeks start on Sunday, and January 3, 2027 is one). The box never says "this slide only": the setting belongs to the Timeline or to the Compare, all its slides. A limit is said for what
  was picked and for the shortest form ("This slide covers 12 years. Months fit up to 10, written J. Quarters fit."); a shortened row is said too.
- **R-A195-14** The top row's solid line is broken at a week's or a day's label (weeks do not nest in months). The layout hands out finished segments; no painter works one out.

## Pictures and baseline (2026-12-24, 14:15 to 14:43Z)
- Maker and an independent checker with its own calendar: every band edge, name and line on six slides right; nothing below y = 75 moved; three planted faults seen. First look of the lead: R-A195-11 to 13.
- Byte check written and run twice on clean 2.9.0: 1,174 cases, 142,799 cells, equal; seven planted faults each named; a version line of 2.10.0 alone raises nothing. Not seen by it: `lodestar_studio.js`, the CSS, the dark views, print.
- Second round of pictures (14:44 to 14:53Z), looked at by the lead one by one: rows apart at a glance; three-month windows show days (96 days on 832 pt, 82 on this Compare's 709). The mock is kept as `pictures/mock.diff.txt`; its
  `onepager_tiers.py` is the builder's starting point, not finished code.
