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

## The operator's answers to the pictures (2026-12-24), verbatim
> The fiscal year goes from Oct 1st to Sept 30th of the year.  Omit all the other fiscal year options.  They make no sense.  A summary task should also show the % complete for that summary bar.  I want to also be able to show or
> not show the % complete of tasks as an option.

Questions 1, 2, 3 and 5 were not answered; each stated its default ("if you say nothing"): 1 the three-row look yes, 2 a row that cannot fit is left out and named yes, 3 the box yes, 5 the vertical lines in PowerPoint and PDF stay as today.
- **R-A195-15** (replaces R-A195-3) "Years run" has two choices: "January to December (calendar years)" and "October to September (fiscal years): FY2027 ends September 30, 2027". No other start month anywhere: not in the box, the
  value, the record or the words. The value holds `fiscal`, yes or no; October is one constant.
- **R-A195-16** % complete: two new requests, both in 2.10.0, as a stage of their own after the timescale's painters. (a) a flagged summary's bar shows its % complete; (b) a switch shows or hides the % complete. (a) changes a default slide
  and reverses CONTRACT ruling 24 for summaries, on the operator's word. Not decided yet: shading, a number, or both. Pictures first. The trap (lead, read from the raw XML of Large_Test_File): UID 6528 is a summary, 58 %
  complete, bar 10/8/24 to 3/31/25, Stop 11/1/24. Shading it to its Stop as a task's would show about 14 % of the bar.
- The byte check of the timescale's stages stays "equal with no choice"; the % complete stage gets its own named exceptions.

## Stage 1 done (Builder 1: 8ac85b9, 3428a73), and the % complete research (PERCENT-A195.json), 16:10Z
- **R-A195-17** Every format 9 carries the four timescale lines in Excel, "not shown" and "calendar years" included, whatever other key made it a 9: once the % complete key joins, a workbook with all four lines deleted would otherwise
  restore without a word (Builder 1's finding).
- % complete, what fell: a summary's Stop is the EARLIEST Stop among its tasks (1,170 of 1,186 in-progress summaries in the .mpp files), so shading to it is wrong for the percent by a median of 294 days in Large_Test_File; walking the
  percent through the calendar passes the status date on 75 of 161. MS Project's own Gantt Chart draws no progress on a summary (19 of 19 stored views); its Tracking Gantt does, to a field (Summary Progress) that no file here gives us.
  So only a NUMBER is exact; a shaded share of the bar would need its own look and the words "not a date".
- The lead's proposal to the operator: the number ("58%") after the name, on summaries and on tasks in progress, with ONE show/hide switch for number and shading together. Waiting for the answer.

## The operator's answer to picture 6 (2026-12-24), verbatim: "Build B with the switch"
- **R-A195-18** The % complete stage (Builder 4). The number is the file's own `PercentComplete`, written "58%" after the bar's name and never parted from it, on every selected bar with 0 < percent < 100 that comes from a schedule: tasks and
  summaries. As in the picture: a bar at 0 % and a finished one carry no number (a finished one has its check), a milestone none, an Excel list's or a hand item's none. A summary's bar is still not shaded (ruling 24 stands for the shading).
- **R-A195-19** One switch per slide, "% complete", starting ON (the operator did not answer the second question; its default was yes). Off takes away the number, the shading with its end mark, a split bar's shaded pieces, their two legend entries, and
  the notices that only explain missing shading. It keeps the check mark and its entry (a status), the dotted line, and the notice about work records that could not be read, reworded where it speaks of shading.
- **R-A195-20** The legend's key for the number is "%", not "58%": a sample number on a slide that has no such bar is a small untruth. Words: "The file's own % complete".
- **R-A195-21** Record: ON needs nothing new (each row carries its percent already), so no format number. OFF is a key of format 9, because 2.9.0 would show what the operator hid. Excel's restore sheet and the alt texts keep the percent.
- **R-A195-22** Compare: the number is the CURRENT bar's; the prior outline and a REMOVED row carry none.
- **R-A195-23** Byte proof: one constant in `reports/onepager.py`, as `DATE_RUNS` is, writes no number; with it off, 2.10.0 with no timescale must equal 2.9.0 everywhere. With it on, only cases that hold a schedule bar in progress may differ, listed by name.

## Stage 2 done (Builder 2: a3d892f to acc0f59) and verifier 1 on stage 1 (VERIFY-A195-opus1.json), 17:55Z
- **Lead's byte check, stage 1 (3428a73):** 1,174 cases, 142,799 cells, EQUAL to 2.9.0 with no choice made; only `static/lodestar_studio.js` itself changed.
- Verifier 1, blind: no PRODUCT, no LAW 1 finding; 86 mutants, 5 that live and matter (teeth): given to Builder 3, tests only. A lone surrogate in a JSON body to `/api/timescale` answers 500, as three older actions do: backlog.
- Four defects of the picture prototype were found and fixed by Builder 2 (B2-NOTES.md 4 and 5): none shows in the approved pictures.
- **R-A195-24** Accepted: with half years, quarters or a finer unit as the TOP row, the one band under the data-date marker may stay blank when no form fits beside the marker. Nothing false is written; the row below still says its period.

## Stage 3 done (Builder 3: fc5d0d0 to a437e34); Builder 4 stopped as told, 19:20Z
- **Lead's byte check:** stage 2 (af06869) EQUAL, 142,799 cells. Stage 3 (a437e34): exports, record, layout and painted slides EQUAL; the page differs in the menu bar alone (the entry "Timescale…" and its box), 198 page cases.
- CI on af06869: the whole suite, only the installer lockstep test red; the macOS job passed.
- Builder 4 measured before building: the number, as part of the name's text, makes the labels smaller on 3 of the slides measured (the operator's pair in a two-month window 14.0 to 11.36 pt, in a three-month window 10.87 to 10.00; three TP4
  schedules on one Timeline 7.81 to 7.57). No slide is gained anywhere. The research's "nothing moves" held only for the lists it ran.
- **R-A195-25** ACCEPTED: every bar in progress keeps its number, and a crowded slide may take smaller type for it, within the sizes the program already uses. Leaving numbers off some bars would make a bar without one read as "not started", which is
  worse than smaller type. Also accepted: a legend's smaller type or second row, and items moving between slides, while no slide is gained. If a real file or a deck case GAINS a slide: stop again. The operator is told, and Hide gives the larger type back.
- **R-A195-26** "Years run" reads "October to September (fiscal years)": the longer entry was cut off in the closed list, and "FY2027 ends September 30, 2027." stands under it. On the usual timeline the box adds: "Its months shorten to one letter by
  themselves when they have to."

## Stage 4 done (Builder 4: 4efc850 to 03362f0) and verifier 2 on stages 2 and 3 (VERIFY-A195-opus2.json), 22:10Z
- CI on db953d1 found one red of this build besides the installers: the census in `test_pptx_libreoffice_interop.py` did not know `onepager_timescale_refused` (a message, not the slide). Reproduced and mended by the lead in a scratch copy, and by Builder 4
  in the tree. 2,134 browser tests green.
- Verifier 2: no false label, edge, line or moved bar in 12,000 random axes and 324 decks; no LAW 1 finding. Two PRODUCT findings hold the merge; 16 of 75 mutants live.
- **R-A195-24 is WITHDRAWN.** Its premise ("the row below still says its period") is false for quarters under half years: both rows go blank at the data date, the one place everybody looks.
- **R-A195-27** (in its place) When the data-date marker leaves no room for a top-row name with its year, that ONE band is written without the year (`H1`, `Q1`, `Jan`, then `J`), provided a band beside it in the same row is named with its year; the row under it is
  named as usual. Between "H2 FY26" and "H2 FY27" an "H1" can only be H1 FY27. If even that does not fit, the band is blank and the note says so. Years keep Design rule 5 (the whole row takes FY27).
- **R-A195-28** A sentence that states a limit is true for the rows AS CHOSEN: at the length it names, on this slide's width, the row is drawn. When a row is missing only because nothing above it carries the year, the sentence says so and names the cure ("Show Years above them").
- **R-A195-29** "Months are written as one letter." instead of an example letter. A first day or a one-day window without a name gets its true reason. A limit in days holds from every start date.
- **R-A195-30** The usual deck is cached without the timescale, and the rows are a pass over it: a pick must not lay the whole deck out again (2,500 tasks: 25 to 37 s a pick). If that takes more than about 40 lines, stop and say so.
- The five TEETH of verifier 2 marked "worth a witness", and the minor ones that a user could meet ("1 months", the example's year), get a witness each.

## The fixes done (b1b6bbb to bc98710, FIX-NOTES.md), 2026-12-25 00:45Z
- **Lead's byte check, stage 4 (03362f0) with `PERCENT_NUMBERS` off:** exports, record, layout and painted slides EQUAL to 2.9.0 in 1,174 cases; the page differs in the menu bar, the help's words and two notices, all meant.
- CI on 0c7eef8: the whole suite, only the installer lockstep test red; macOS passed.
- **R-A195-31** The demo that paints a late preview for about a second on a slow machine (`lodestar_studio.js`, not touched by this build; nothing false is printed or exported) goes to the backlog.
- A half year cut by the slide's EDGE may stay blank with its quarters (Design rule 3): a limit to disclose, not a defect.

## The test zip was driven before the operator saw it (packager, 159 of 159 lines; 2.9.0 fails the 90 new ones), 01:12Z
- **Lead's byte check on bc98710, numbers off:** as stage 4: exports, record, layout and slides EQUAL to 2.9.0, the same 16 page cells differ and no other.
- The build was HELD BACK for one thing a person trips over at once: each list commits by itself, so the lists change places between two picks (the longest unit goes on top), and going from years / quarters / months to months / weeks / days from the top meets a refusal
  ("Months are chosen for two rows") or loses a row.
- **R-A195-32** (changes R-A195-2's way, not its rule) The box has an **Apply** button, as "Date window…" and MS Project's own dialog have: the four lists are set freely, in any order, and nothing is drawn, sorted or refused before Apply. "Back to the usual timeline" still acts at once.
  This also ends the lost second choice and the refusals half way.
- **R-A195-33** The toast says what is DRAWN; a row that was chosen and does not fit is named as not shown.

## Verifier 3 (VERIFY-A195-opus3.json) and the Apply button (bef86f8 to 2bc1482), 02:35Z
- Verifier 3, blind, on bc98710: no PRODUCT, no LAW 1 finding. Numbers: 0 wrong in 44 files and 17,402 tasks against MPXJ. 73 mutants, 10 alive, 3 of them worth a witness; verifier 2's survivors are red now.
- **R-A195-34** A top-row period cut by the slide's EDGE without room for its name is said, or named without its year, as at the red line. This replaces "a limit to disclose" above.
- **R-A195-35** Hiding the % complete says that an exported file still holds the numbers: a person may hide them because of the reader, and must know.
- Backlog: the Date window box loses unsent dates when the page redraws (as in 2.9.0; found by the second fixer); an Arabic name with a "%" after it in LibreOffice.

## Test 1 handed over (LODESTAR-2.10.0-test1.zip, sha256 211b9a47…, commit 2a3cea7), 2026-12-25 04:55Z
- Fixer 3 (11a642d to 2a3cea7): R-A195-34, 35 and five witnesses. Packager: 171 of 171 lines by script (2.9.0 fails the 102 new ones), ten of ten by eye. Verifier 4 (VERIFY-A195-opus4.json): no PRODUCT, no LAW 1; 34 mutants, 6 alive, two worth a witness (Compare's toast; the palette's
  reset while choices wait), three TEXT points. All of these are tests or words: they go in with the close-out, together with what Fable finds.
- CI on 626b995: the whole suite, only the installer lockstep test red; macOS passed.
- **Next:** the operator's PASS or FAIL per line; Fable 5.2 (high), last, after asking its weekly %; then the close-out (ADR-0583).

## The operator's test 1 (2026-12-25, evening): the version line seen, everything passed but one wish
> I want when I tell it to show % complete to be uniformly shown the same way in all swimlanes in the same color.  Everything else is a pass.

- The screenshots showed `LODESTAR 2.10.0 TEST1 2026-12-25 2a3cea7` on the operator's computer, and a Compare of two of the operator's own .mpp files with fiscal years over quarters over months. (The lead asked whether the names in one screenshot were from a real schedule; the operator, 2026-12-26: "Its just a test file".)
- CI on cbb3f17: the whole suite and the browser job, only the installer lockstep test red.
- Lead's byte check on 2a3cea7, numbers off: as before, the same 16 page cells and no other.
- The cause, seen by the lead in the long list's picture: the "done" tone is chosen per swimlane colour (`--lane-N-done`), darker in some lanes and LIGHTER in others, and the number is white inside a bar and dark beside it.
- **R-A195-36** The done part has ONE colour in every swimlane (per view: one token; one colour in the exports), and the number ONE look and colour everywhere, inside or beside a bar. Pictures first, then a stage of its own, then a short test 2.

## Picture 7 (two uniform looks) and the hand-over, 2026-12-26 01:25Z
- Cause, measured: Orange, Gold and Teal get a LIGHTER done tone, the other seven a darker one, in all four views and the exports; tone against bar only 1.56 to 1.84 : 1. The number is black in those three bars and white in the rest.
- Look 1: done part #1A1A1A in every swimlane (2.53 : 1 on Purple to 5.35 on Gold, a 1-pt white end mark between), the number a small white tag after the name; layouts identical on five files. Look 2: the number after the finish date; it lands inside the bar at the right edge (3 of 18), 2 and 3 items change row on
  two crowded files. The lead recommends look 1.
- The session is at 84 % of its context: the lead role goes to a fresh session. NEXT-LEAD-PROMPT.md is the kickoff.
