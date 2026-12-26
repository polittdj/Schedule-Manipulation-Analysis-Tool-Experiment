# LODESTAR 2.10.0: up to three timeline rows, calendar or fiscal years, and how each row is written (approved by the operator 2026-12-24)
Lead A195 · branch `claude/amazing-archimedes-78n7r7` · one draft PR · ships LODESTAR 2.10.0, package 1.0.327, ADR-0583

## Context
2.9.0 is on `main` (`bee6f306`, #768) and its CI is all green. On 2026-12-22 you asked for "three tiers available like in MS Project", "calendar years or fiscal years, what I want to show in each tier (years, half
years, quarters, months, weeks, days, etc.)" and "the ability to edit the format of how each of those selections is displayed". Today the slide has two fixed rows: years over months.
NOT in this build: moving tasks by hand (2.11.0), Marco, the .exe.

**What you will do:** (1) approve this plan, (2) say yes or no to the pictures, (3) test one build and say PASS or FAIL per line.

## What you will get
A new box, **Format > Timescale…**, with four choices and one button:

| Choice | What it offers |
|---|---|
| Top row, Middle row, Bottom row | "Not shown", or a unit and how it is written, in one list: Years `2027` or `'27` · Half years `1st Half` or `H1` · Quarters `Qtr 1` or `Q1` · Months `January`, `Jan` or `J` · Weeks `Jan 4` or `1/4` · Days `Mon 4` or `4` |
| Years run | January to December (calendar), or one of eleven fiscal years, such as "October to September: FY2027 ends in September 2027" |
| Back to the usual timeline | Today's two rows |

What fits (measured on the real chart width, October fiscal year):

| Length of the slide | Fiscal years, quarters, months | Months, weeks, days |
|---|---|---|
| 3 months | FY2027 / Qtr 2 / January | January 2027 / Jan 3 / 4 |
| 1 year | FY2027 / Qtr 1 / October | October 2026; weeks and days do not fit |
| 5 years | FY2027 / Qtr 2 / J | the usual timeline, and why |
| Your 12-year Large Test File | FY2025 / Q1; **months do not fit** | the usual timeline, and why |

## What I assumed, and what broke (six readers, four attackers, all on untouched 2.9.0)
| Assumption | Result | What the plan does now |
|---|---|---|
| Three taller rows can push the swimlanes down | FELL: tasks moved to other slides, type shrank, the name column widened | the swimlanes never move; the rows share today's strip |
| Tall rows when the title leaves room, small ones when not | FELL: setting a date window or data date could flip the header's size | one size: three rows of 8 pt with 6-pt type (months are 5.5 or 6.5 today) |
| One pick list per unit is simpler than three rows | FELL: more steps, more refusals, and not what you asked for | Top, Middle and Bottom, as in MS Project |
| One setting for both slides | FELL: weeks for a 3-month Compare would strip an 11-year Timeline | each slide has its own, like its date window |
| Read the fiscal year from the file | FELL: 24 of 24 project files say January, the default nobody touched | you choose it; the file is not read |
| A day's name goes in the middle of its column | FELL: a task that finishes on the 8th would seem to stop on the 7th | a day's or a week's label stands on its own line, where the bars end |
| A quarter needs no year when a Years row is there | FELL: a sliver of FY2017 has no room for its name, so its "Q4" had no year | such a quarter stays blank |
| Lines without names are better than nothing | FELL: an axis with no word on it | a row is written, or it is not there |
| Backlog ruling R-A193-27 (V3-1) can go in as written | FELL: it would silence a true warning | left out; the cautious sentence stays |
| The old byte check sees everything | FELL: it was blind to LODESTAR's own page | the page is hashed too |
| Lay the slide out as today, then add the rows | HELD on 203 decks | |
| Released 2.9.0 refuses the new file format by name | HELD, run on six released versions | |
| The fiscal arithmetic | HELD: 140,256 days walked, 0 wrong | |

## Design (the rules the builders follow)
**Layout** (new `reports/onepager_tiers.py`; `timescale()` and `year_labels()` in `reports/onepager.py` are not touched)
1. The deck is laid out as 2.9.0 lays it out. Then a pass over the finished pages sets five fields only: `tiers`, `year_y0`, `year_y1`, `today_gaps` (the stored body gaps kept, the header's made anew) and `notes`.
   No choice: no pass, and `tiers` is left out of the page's JSON.
2. Rows: three at 48/56/64/72; two at 48/60/72 in today's sizes; one at 60/72. Baseline at the row's centre + 0.35 em. The longest unit is always on top, whatever row it was picked for. x comes from the bars' own formula.
3. A row is written in the chosen form when each label fits its OWN whole band (cut bands may go blank), in the widest face of the painters with 1 pt of air; else in the next shorter form; else it is not drawn. One
   form per row, one answer per deck. The unit is never changed. If no row can be written, the usual timeline is drawn.
4. LAW 2: a fiscal year always says FY. The top row always carries its year (`Q1 FY27`, `Jan '27`). A bare quarter or half stands only under a year whose name shows. A bare day number needs a Months row, else `1/4`. Two-digit
   years only when every year on the slide is 2000 to 2068. Months, weeks and days are always calendar ones. Weeks start on Sunday. A week cut by the left edge has no label.
5. The top row carries the shade and the solid lines, the bottom row the dotted lines, the middle row lines inside the header. If the data-date marker would drop a year's name, the row takes `FY27`.
6. What was shortened or left out is said in the box and in the page's notes, with what would fit ("Months need a slide of 10 years or less. Quarters fit.").

**Painters:** `static/lodestar_slide.js`, `reports/pptx.py`, `reports/pdf.py` (Timeline and Compare). New shape names. The exported slide's foot names the rows ("Timeline: fiscal years (from October), quarters and months"),
on Compare too when a choice was made. The page's headline then gives months ("October 2025 to March 2029"). POLARIS² cannot open a LODESTAR export, so its pages do not change.

**The choice as data:** one frozen value per slide (`onepager_timescale`, `onepager_compare_timescale`): rows as unit and form words, plus the first month. In Undo and Redo, in the layout cache keys; Clear drops it with the
window, Swap keeps it. The usual rows are stored as "no choice". The same unit twice, or no row at all, is refused by name, inside the box as well.

**The record** (`reports/session_payload.py`): format 9, only when there is a choice; order 9 > 8 > 7 > 6. The hidden record's title says when a deck had split tasks, so a stripped deck still says its stops were lost. Excel: four
fixed lines; a missing one is refused by name. A restore touches only its own slide and says what it did.

**Backlog:** V3-5 (`and p.x0 is not None`, `web/lodestar_studio.py:452` and `:714`) goes in first.

## Steps
0. **Baseline** from a clean `bee6f306` tree: PowerPoint, PDF, Excel, record and layout of the 761 deck cases, plus windows, several schedules, colours, hand items and splits, LODESTAR's own page state, and the painted slide.
1. **PICTURES, then I stop.** From a scratch copy: your list with fiscal years, quarters and months; the 12-year file; a 3-month window with months, weeks and days; a Compare; and the box itself. **Nothing is built before your yes.**
2. **Builder 1** (Opus, high): V3-5, then the choice as data: value, action, Undo, record 9, every way in and out. Nothing is drawn yet.
3. **Builder 2:** the test oracles learn a third row FIRST, each red on a planted fault. Then the layout and the three painters.
4. **Builder 3:** the box, the words, README, USER-GUIDE, DESIGN-SYSTEM §7c. One builder at a time; each brief names the tests expected to go red.
5. **After every stage, my byte check:** with no choice made, 2.10.0's exports, record, layout and page equal 2.9.0's under one program name. A planted fault must be seen first. Only V3-5's two notices may differ.
6. **Verify:** a blind Opus verifier (high), then your test build (download command, hash, checklist). Your PASS on every line gates the merge. Then **Fable 5.2, effort high, last**; I ask you for its weekly % before I start it.
   If Fable changes the program, a short second test covers it.
7. **Close-out:** ADR-0583, HANDOFF, SESSION-LOG, LESSONS, next kickoff, versions, the pyz, then the wheel and nine installers LAST. CI green on a head up to date with `main`, then I squash-merge.

## How this can still fail, and the guard
- **6-pt type looks too small to you:** the pictures come before any code.
- **You pick months on the 12-year file and see none:** the box says so, and says what fits.
- **A wrong period on the slide:** the bands are judged by a second calendar that walks day by day and never imports ours, and by a table typed by hand (October, February and July starts, leap February, windows cut mid-unit, 104 to 143 months).
- **A bar moves:** for every deck case and a set of choices, every x and y in the swimlanes must be equal with and without the choice.
- **The page and the exports differ:** labels are read back out of the PowerPoint, the PDF and the page: the same in all three, inside their bands, none overlapping.
- **A stale header after a change:** four cache keys, each with a test that goes red without it.
- **The CUI marking (LAW 1):** its shapes must be byte-equal with and without a choice, on every slide, both markings.
- **The session dies:** agents keep notes on disk; work goes to the draft PR after each stage.

## Verification
- Each commit: `ruff check .`, `ruff format --check .`, `mypy src/`, `bandit -q -r src`, `node --check`, `build_lodestar.py --check`, and the touched tests. The whole suite once per stage, in CI (about 50 minutes).
- 2.9.0's records pinned from the released archive. The new archive run on Python 3.10: Timeline and Compare, PowerPoint and PDF.
- The box and the slide seen in the four views, in print, by keyboard and with scripting off.

## Limits to disclose
- 2.9.0 and older cannot open a slide with a chosen timescale. 2.5.0 to 2.8.0 open one whose hidden record another program removed, and say nothing about the timescale.
- In PowerPoint and PDF the vertical lines still stop at the swimlanes, as today; on the page they run through.
- Left out: thirds of months, hours, minutes, Count, Align, week numbers, fiscal years named for the year they START in, and the file's own fiscal and week-start settings.
- UNVERIFIED until your test: real PowerPoint and Edge.
