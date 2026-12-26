# ADR-0583 — LODESTAR 2.10.0: up to three timeline rows, calendar or fiscal years, and the file's % complete in one look

**Status:** Accepted: the operator passed test 2 (2026-12-26) · **Date:** 2026-12-26 · **Session:** leads A195 (`…yx3ZH4fURJ56FX32HX`, the build) and A196 (`…yuraB8YB2MRpH5WLXy`, the one look and
the close-out) · **Branch:** `claude/amazing-archimedes-78n7r7`, PR #769 (base `main` bee6f306) · **Ships:** LODESTAR **2.10.0** (`web/lodestar_shell.py` `VERSION`), package **1.0.327** · **Extends:** ADR-0582
(2.9.0; its limits §7.6 and §7.11 end here), ADR-0564 (§2 records deviations) · **Operator:** David Politte

> **Evidence.** Paths are repository-relative. The running records are `docs/STATE/lodestar-2.4-build/wip/notes/session26/` (S26: PLAN-A195.md, LEAD-A195-LOG.md, READERS-, PLAN-ATTACK- and PERCENT-A195.json,
> B1- to B4- and FIX-NOTES.md, VERIFY-A195-opus1 to 4.json, pictures/, test-build/) and `session27/` (S27: LEAD-A196-LOG.md, briefs/). A figure is the agent's or probe's as printed; one a lead measured is
> marked **(lead)**. R-n is ruling R-A195-n; A196's are written R-A196-n.

## 1. Context

The operator's words, verbatim.
- 2026-12-22: "I want to be able to edit the Timeline in the OnePager. I want to have three tiers available like in MS Project. I want to be able to make choices such as if I want to see calendar years or fiscal years, what I
  want to show in each tier (years, half years, quarters, months, weeks, days, etc.). I also want the ability to edit the format of how each of those selections is displayed."
- 2026-12-24, on the pictures: "The fiscal year goes from Oct 1st to Sept 30th of the year.  Omit all the other fiscal year options.  They make no sense.  A summary task should also show the % complete for that summary bar.  I want to also be able to show or
  not show the % complete of tasks as an option."
- 2026-12-24, on picture 6: "Build B with the switch"
- 2026-12-25, test 1: "I want when I tell it to show % complete to be uniformly shown the same way in all swimlanes in the same color.  Everything else is a pass."
- 2026-12-26: "My test 1: everything passed. My one wish: % complete must look the same in all swimlanes, in the same color. I pick Look 1 of picture 7."

## 2. Deviations from ADR-0564

- **Verifiers.** The five blind verifiers of the stages were Opus; Fable 5.2 verified last. The operator approved that with the plan (S26/PLAN-A195.md) and gave its weekly meter for the end (2026-12-26). The lead ran Fable
  BEFORE the operator's test 2, not after it, so that what it found was mended before that test.
- **After Fable.** Its two reports led to one change of the program, which Fable checked again (R-A196-10), and that check to one more (R-A196-13), which was held by Fable's own script and the suite, not by another Fable run.

## 3. Decision

### A. The rows above the swimlanes (`reports/onepager_tiers.py`, new)
- Up to three rows: Top, Middle, Bottom, each a unit and how it is written. Years `2027`/`'27` · half years `1st Half`/`H1` · quarters `Qtr 1`/`Q1` · months `January`/`Jan`/`J` · weeks `Jan 3`/`1/3` · days `Mon 4`/`4`.
  The longest unit is drawn on top. The same unit twice, or no row at all, is refused by name (R-2).
- "Years run": January to December, or October to September. A fiscal year is named for the year it ends in (R-15). Months, weeks and days are calendar ones; weeks start on Sunday. The file's own fiscal and week-start fields are not read: 24 of 24 readable
  files hold the defaults (R-9).
- The swimlanes never move: the rows share the strip of the two old ones (R-1). No choice made: the usual timeline, and `timescale()` / `year_labels()` are untouched.

### B. When a row is written
- Whole, or not there. Each label fits its own band, in the chosen form, else a shorter one. The unit is never changed for the operator. No writable row: the usual timeline, and the reason (R-5, R-11).
- The year is always readable: the top row carries it, a fiscal year says FY, a two-digit year only when every year on the slide is 2000 to 2068 (R-7).
- A day's label stands on its own line and a week's just right of it, because every bar ends at the start of its finish day (R-6). Rows are parted by hairlines and the top row is bold (R-12, R-14).
- Where the data-date line or the slide's edge leaves no room for a top-row name with its year, that one name is written without it, beside a neighbour that says its year; a year keeps its year (R-27, R-34).
- What is left out is said under its row and in the page's notes, with a limit that is true for the rows as chosen (R-13, R-28, R-29, R-33).

### C. The box, the saved choice
- **Format ▸ Timescale…**, with one **Apply**: nothing is drawn, sorted or refused before it (R-32). "Back to the usual timeline" acts at once.
- One value per slide (Timeline, Compare): in Undo; Clear drops it, Swap keeps it (R-4). It is in no slide's cache key: a pick runs the rows as a pass over the cached deck (R-30).
- The exports' foot names the rows. POLARIS²'s pages offer no control.

### D. % complete
- The FILE's `PercentComplete`, written "58%" after the name, on every selected bar with 0 < percent < 100 that comes from a schedule, tasks and summaries (R-18). None at 0 %, none finished (it has its check), none on a milestone, an Excel list's or a hand item. On Compare the current bar's (R-22).
- A summary's bar is not shaded: CONTRACT ruling 24 stands for shading. A summary's Stop is the EARLIEST among its tasks (1,170 of 1,186 in-progress summaries in the .mpp files; S26/PERCENT-A195.json), so shading to it would be wrong.
- A crowded slide may take smaller type for the numbers; no list tried gains a slide (R-25).

### E. The switch
- **Format ▸ Hide % complete / Show % complete**, one per slide, starting on. Off takes the number, the shading, its end mark and their legend entries; the check and a stop's dotted line stay (R-19).
- Hide removes nothing from a file. The PowerPoint and the PDF keep every percent in their hidden record, the Excel file in an open (restore) sheet, the PowerPoint also in each bar's alt text; the message on hiding says so (R-35).

### F. One look in every swimlane (R-A196-1 to 13; picture 7, Look 1)
- **One colour** for the finished part in all ten swimlane colours: `1A1A1A` in Bright, print, PowerPoint and PDF; `E9EDF3` in Dark and Console, `FFFFFF` in High contrast. A split bar's finished pieces and the legend's key too. A finished task's bar is wholly that colour, with its check;
  a finished milestone keeps its swimlane's colour.
- **The end line**: the last point of the finished part in the opposite colour, never more than half of the finished run it closes: on a very short part it hid all of it, and the bar seemed to start late (R-A196-7).
- **Every letter is whole, in the ink of the ground it stands on.** The page cuts names and dates exactly at the edge, with a third ink on the end line. A letter in the PowerPoint or the PDF has one ink, so there the end line is LEFT OUT where a letter crosses it, or where a white letter stands less than half a point from it
  (R-A196-10, 13): "11/6/25" could read "1/6/25", and "Phase II" as "Phase I". R-A196-6 and 9, which weighed the inks on the line, are replaced.
- **The number is one tag**: ground the opposite of the finished part, ink the finished part's colour, bold; size the larger of 85 % of the label's and the smaller of the label's and 5 pt. In PowerPoint a highlighted run (`a:highlight`) of the same text, between two left-to-right marks after a name written right to left (R-A196-8).
- **Nothing moves**: every layout key stays equal to d97671d's (R-A196-4).
- CONTRACT ruling 22's tone rule ("a shade of the bar's own colour") ends on the operator's word. `LANE_TONE` left the exports' code, `--lane-N-done` and `--viz-N-done` both programs' sheets; POLARIS²'s two One-Pager pages never painted them (run in four themes with the tones turned magenta: 0 magenta pixels).

### G. Record format 9, and who opens what
Written only when a slide has rows of its own, or hides the % complete of a schedule (R-17, R-21). Otherwise the record is the one 2.9.0 writes. In Excel a 9 carries the four timescale lines and the percent line; a deleted line is refused by name. The Title of a stripped deck still says it held split tasks.

| The slide | Format | 2.9.0 and 2.8.1 | 2.5.0 to 2.8.0 |
|---|---|---|---|
| usual rows, % shown | as before | as a 2.9.0 export (2.9.0 draws no numbers) | as a 2.9.0 export |
| own rows, or % hidden | **9** | refuse by name; 2.9.0: "the record is format 9; this program reads formats 1, 2, 4, 5, 6, 7 and 8" | refuse with the record; open a PowerPoint that lost it, without a word |

Released archives run: 2.9.0 and 2.8.1 refused 144 of 144 (VERIFY-opus1) and 56 of 56 hidden files (B4-NOTES). 2.5.0 to 2.8.0, run on the final writer (18 tasks): 24 of 24 files refused, 8 of 8 stripped PowerPoints opened without a word.

## 4. QC-3 — premises attacked

| Premise | Result |
|---|---|
| Taller rows; one pick list per unit; one setting for both slides; the file's fiscal year | **FELL**, all four (tasks changed slides; more steps; weeks for one slide strip the other; 24 of 24 files say January) |
| A day's name mid-column; a bare quarter under any Years row; lines without names; R-A193-27 as written; the old byte check | **FELL**, all five (R-A193-27 silenced a true warning; the check never read LODESTAR's page) |
| Lay the slide out as today, then add the rows; 2.9.0 refuses format 9; the fiscal arithmetic | HELD (203 decks; six released versions; 140,256 days, 0 wrong) |
| A blank band at the data date is fine, "the row below still says its period" (R-24) | **FELL** (verifier 2) → R-27 |
| Lists that commit themselves | **FELL** when the test zip was driven → Apply (R-32) |
| The % number moves nothing | **FELL**: 14.0 to 11.36 pt on the operator's pair in a two-month window |
| Over a black finished part, names must move or take one ink; only names are at risk; the tag needs its own shape; the byte check needs the old look in the product | **FELL**, all four (S27/LEAD-A196-LOG.md) |
| At 85 % the tag fits the width the label already reserves | HELD |
| A letter on the end line is a small limit to disclose (R-A196-6, 9) | **FELL** (Fable): it can change a date → R-A196-10 |

## 5. Rulings, by number
R-A195-1 to 36 and R-A196-1 to 13 stand in the two lead logs, except: **R-A193-27 withdrawn** (R-8); **R-3 replaced** by R-15 (eleven fiscal starts → one); **R-24 withdrawn** (R-27 in its place); R-2's way of committing replaced by R-32 (its rule stays); **R-A196-6 and 9 replaced** by R-A196-10 in the exports.
For the record: R-10 (the byte check covers LODESTAR's page), R-16 (% complete a stage of its own), R-20 (the legend says "%"), R-23 (a constant writes no number, for the proof), R-26 (words of the box), R-31 (backlog), R-36 (the one-look wish).
R-A196-11 (a line of format 9 written twice: the last wins; backlog), R-A196-12 (the tag rests on text highlight; test 2 shows it in the operator's PowerPoint).

## 6. How it was checked
- Before the first edit: six readers, four attackers, the plan approved; pictures, judged by a second calendar (S26/PLAN-A195.md, LEAD-A195-LOG.md).
- **Nothing else moved (lead):** 1,174 cases: exports, record, layout and painted slides equal to 2.9.0 with no choice made, after each stage (from stage 4 on with the numbers switched off). The page differs in the menu bar, help words and two notices, all meant (LEAD-A195-LOG.md). With numbers on, 102 of 857 layouts differ, each has a number; 29 of the 761 deck cases; no slide gained (B4-NOTES.md).
- **Verifier 1** (record and choice): no PRODUCT, no LAW 1; 86 mutants, five gaps in the tests, closed.
- **Verifier 2** (rows, box): no false label or moved bar in 12,000 random axes; **two PRODUCT findings** (a blank at the data date; an untrue limit), fixed; 75 mutants, 16 alive.
- **Verifier 3** (% complete, fixes): no PRODUCT, no LAW 1; numbers 0 wrong, 17,402 tasks against MPXJ; 73 mutants, 10 alive.
- **Verifier 4** (the Apply box, the edge rule): no PRODUCT, no LAW 1; 30,500 slides, 0 false names; 34 mutants, 6 alive; its leftovers went to stage 5 (VERIFY-A195-opus4.json).
- **Test zip:** 171 of 171 script checks before the operator saw it; 2.9.0 fails the 102 new ones (test-build/TEST-BUILD-1.md).
- **The one look, built** (02cb4d6 to 05a2c2f; S27/B5-NOTES.md): a builder and four fixers, each check seen red first; 48, 42, 50, 46 and 22 mutants, those alive equivalent or unreachable. Verifier 4's leftovers (a7541ec): four witnesses, a truer sentence at the red line, and with scripting off the page says that an exported file still holds the numbers; 13 mutants red.
- **Nothing moved (the lead, with an instrument whose author did not read the builder's code; 37 planted faults named):** 1,267 cases against d97671d: 113,365 layout keys, 177,693 painted elements, every record and Excel cell equal. What differs is F's colours, end lines and tags, one sentence of the page's help and the messages of the leftovers.
- **Verifier 5** (blind, Opus): nothing holds the merge; by pixels one colour and one line in 36 of 36 places; 572 marking strips byte-equal; two small PRODUCT findings, both mended (R-A196-7, 8); 52 mutants, 4 alive that mattered, closed.
- **Fable 5.2, last, two agents on 39642c9:** both PASS. Numbers and doors, on Python 3.10 through the archive: 26 real .mpp files, 24,374 dates and 1,849 percents, 0 wrong against MPXJ and its own calendar; 444 of 444 restores; 1,964 hostile files, no false date or number restored (251 with a doubled line kept the last value, R-A196-11); 44 of 45 mutants red. What people see and read: 36 PowerPoint parts valid against
  the ISO/IEC 29500-4 schema, the marking on every slide, page, sheet and printed sheet, 29 of 29 mutants red. Its LAW 2 finding became R-A196-10. **Fable again on e477419:** PASS; about 600,000 parts of date digits and 2.9 million of names by pixels, none lost; 18 of 18 mutants red.
- **CI:** on 39642c9 every job green, macOS too, but the installer lockstep test, red by design until the wheel and the installers were rebuilt. On the first close-out head (ef49b96) every shard and the browser job were green, and the coverage report failed: a test compiled its mutant under a name that is no file. Mended in the test. The result on the last head is read off the pull request.

## 7. DISCLOSED LIMITS
1. 2.9.0 and older cannot open a slide with its own rows or a hidden % complete. From a stripped deck, 2.5.0 to 2.8.0 drop the setting without a word.
2. Months fit a slide of about 10 years or less, days about three months. Three rows are in 6-pt type, a full lower row in 5.5.
3. A top-row name can be missing: the data-date line, or the slide's edge (README "Limits of 2.10").
4. In PowerPoint and PDF the timeline's lines stop at the swimlanes; on the page they run through.
5. Not offered: thirds of months, hours, week numbers, another fiscal start month, a fiscal year named for its start, Count, Align. The file's fiscal and week-start settings are not read.
6. The numbers can make a crowded slide's type smaller. Number and shading can differ (Large Test File, UID 6997: 51 %, shaded 74 %).
7. Hide is not removal: the file still holds every percent.
8. A PowerPoint of several schedules that lost its record comes back as a plain list, with no percent.
9. In the PowerPoint the tag is a text highlight: in a program that draws none, a number that stands on the finished part cannot be seen.
10. In the PowerPoint a name with letters whose width LODESTAR does not know (Arabic, Chinese, an emoji) is white as a whole when it stands inside a bar with a finished part.

## 8. UNVERIFIED
The tag in a PowerPoint other than the operator's (theirs draws it: test 2, line 4); Edge, Firefox, Safari; printing on paper; the dark views on the operator's computer; the numbers against MS Project's own screen beyond the operator's line 6; what MS Project draws on a summary with a "Summary Progress" bar style; 3,000 tasks in one year (the first layout did not finish in verifier 2's time limit). ADR-0582 §8 still stands.

## 9. Operator's tests and backlog
- **Test 1:** `LODESTAR-2.10.0-test1.zip` (sha256 `211b9a47…`; pyz `090d944d…`), the tree of 2a3cea7 with its version line changed. Version line seen in screenshots; every line passed, one wish (§1). The file the lead asked about was a test file, the operator says.
- **Test 2:** `LODESTAR-2.10.0-test2.zip` (`S27/test-build/`, sha256 `8b33b4e3…`), the tree of a437b5f with its version line changed. The operator, 2026-12-26: "steps 1 through 5 all PASS", with the PowerPoint they exported (129 items of their test file, 15 swimlanes, 3 slides).
  No screenshot of the version line came; the file shows the build: restored in the finished 2.10.0 and exported again, all 23 parts are equal byte for byte but for the day it was prepared (**lead**).
- **Backlog:**
  - V3-1: after a restore the page can doubt a stop the file does record (ADR-0582 §7.5).
  - A demo can paint a late preview for about a second on a slow machine (R-31).
  - The Date window box loses unsent dates when the page redraws (as 2.9.0).
  - A message stands 4.2 seconds however long it is.
  - A lone surrogate in a JSON body to `/api/*` answers 500.
  - ADR-0582's V2-7 and very long list; ADR-0581's list.
  - A line or a record key of format 9 written twice with two values: the last one wins without a word, as for every older line (R-A196-11).
  - Keyboard: after Enter in a list of the Timescale box, Ctrl+Z waits until the focus leaves the list; after Hide % complete the focus falls to the page's body; Escape in a box opened from a menu leaves that menu open, a second Escape closes it.
  - On 20 of about 3,300 finished parts Fable's own reading of the work records differs from the drawn one, as it did in 2.9.0; not judged further.

## 10. Consequences
- README ("What changed in 2.10.0", limits), USER-GUIDE, DESIGN-SYSTEM §7c. Wheel and nine installers rebuilt last.
- A default slide differs from 2.9.0's: numbers on bars in progress, and the finished part's one colour.
- V3-5 is fixed: a Compare bar that the date window leaves off is no longer named for its PRIOR outline.
- **Next:** 2.11.0 moving tasks by hand; then the Marco rename, then the .exe.
