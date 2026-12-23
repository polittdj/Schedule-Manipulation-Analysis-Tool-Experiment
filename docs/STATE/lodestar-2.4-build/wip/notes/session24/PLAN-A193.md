# LODESTAR 2.9.0: waterfall order, a line between swimlanes, task splits drawn
Lead A193 · branch `claude/tender-fermi-5b8l4g` · one draft PR · ships LODESTAR 2.9.0, package 1.0.326, ADR-0582

## Context
2.8.1 is on `main` (`efa90cea`, #767). You asked on 2026-12-22 for swimlanes that read "like a waterfall" (earliest finish to latest), a line between swimlanes
("You choose"), and MS Project's task splits. NOT in this build: the three-tier timescale (2.10.0), moving tasks by hand (2.11.0), Marco, the .exe.

**What you will do:** (1) approve this plan, (2) say yes or no to the pictures, (3) test one build and say PASS or FAIL per line.

## Main's own CI for the 2.8.1 merge: one job red, not because of the code
- `lodestar on Python 3.10 (macos-latest)`: GitHub never gave it a Mac ("not acquired by Runner", 0 steps ran). `check` was skipped because of it.
- The very same files (identical tree `864763ed`) passed that Mac job in pull request #767. Your standing OK covers one re-run: step 0.
- When this was written the browser job was still running; every other job was green.

## What the waterfall costs (measured in memory; nothing is built)
| List | Today | One task per row |
|---|---|---|
| Your 18 tasks, 1 swimlane | 1 slide, 13.9 pt | 1 slide, 13.9 pt |
| Large Test File, 46 tasks | 1 slide, 6.0 pt | 1 slide, 5.0 pt |
| Large Test File, 75 tasks | 1 slide, 5.0 pt | **2 slides**, 6.0 pt |
| Hard_File, 110 tasks, and its three comparisons | 3 slides | 3 slides |
| Made-up: 120 tasks in 3 swimlanes | 1 slide | **3 slides** |

## What I assumed, and what broke (five readers, then four attackers, on untouched 2.8.1)
| Assumption | Result | Change to the plan |
|---|---|---|
| Tasks can share a row where there is room, to save slides | FELL: it saved no slide on any real file | strictly one task per row |
| The new file format is needed only when a split is ON the slide | FELL: 2.8.1 would open such a file and shade straight across a stop | format 8 whenever ANY selected task has a split, prior side included |
| 2.9.0 can open its own PowerPoint after another program strips the hidden record | FELL: it refused all three tried | rebuilt instead, and the message says the stops were lost |
| A damaged Excel export is refused | FELL: a deleted row came back as a solid bar, silently | a count of split tasks travels with it |
| The prior ghost can stay one outline | FELL: beside a broken bar it reads as a NEW stop; false in 6 of 11 gaps on your tasks | the ghost is drawn in its own pieces |
| "Never close a gap" is enough of a rule for tiny pieces | FELL: one version closed a real stop, another left a worked day invisible | 1.5 pt minimum, taken from the wider gap |
| Names stay inside a piece, dates at the bar's ends | FELL under a date window: labels dropped to their own rows in 47 of 66 month views | text may stand in one piece OR one gap, never across an edge |
| The done mark goes where the work stopped | FELL: on 4 real tasks it would float in a gap | only inside a piece, clipped to it |
| The darker line fits under a White last swimlane | FELL: it cuts the top of the "Data date" caption | half a point higher |
| POLARIS²'s page needs no line | FELL: its exports would show a line its page does not | the same line there |
| Draw the splits, then change the file format | FELL: any slide exported in between would lie | file format first, drawing second |
| One byte check at the end | FELL: a fault would have three stages to hide in | after every stage (about 4 minutes) |
| Finish order, ties by earlier start | HELD | |

## Design (the rules the builders follow)
**O. Waterfall** (`reports/onepager.py` `_timeline` and `take_row`; `reports/onepager_compare.py` `sort_key`)
1. In a swimlane: by finish, then start, then row, then place in the list. Milestones and risks stand at their date. Compare uses the finish its label states (REMOVED: the prior one).
2. One item per row; a label that needs its own rows keeps them right under its shape. A swimlane that goes on to another slide goes on in the same order.
3. The swimlanes' own order, the Excel tables and the DATA drawer do not change. One page is still tried first (your ruling). A row's label may grow a little (`LABEL_F` 0.60 to 0.66)
   if it looks right in the pictures: it wins back about half of the lost type size.

**L. The line** (`lane_dividers` stays the one rule; its positions travel in the layout, so no painter works them out)
4. Thin dark grey (0.6 pt, `5B6675`) in the gap between every two swimlanes, across the name column and Compare's CHANGE SUMMARY; under the last one only when it is White, as today.
   Today's line colour is almost invisible (1.5:1 on white); this one is at least 3.6:1 on every tint. The page's fainter line goes. All four views, print, PowerPoint, PDF.

**S. Splits** (`web/lodestar_schedule.py` `document`; both layouts; `lodestar_slide.js`; `reports/pptx.py`; `reports/pdf.py`)
5. New last field `OnePagerItem.pieces` (dates) from the reader's `SchedTask.segments`, already held to MPXJ and to your MS Project screenshot. No pieces: one bar, as today.
6. Pieces joined by a dotted grey line; the task's own start and finish never move. A stop too short for the day grid (2 tasks in Hard_File) is drawn one day wide.
7. The finished part is shaded on the pieces only, up to the file's Stop, as MS Project does.
8. The layout hands painters finished lists (pieces, dots, shaded, mark); no painter computes a date. PowerPoint keeps ONE shape per task, so one click selects it.
9. Legend "Dotted: work stopped", only on a slide that draws one. The hover gives each piece's true dates.
10. A stop under one working day is still no split (the reader's rule, unchanged). Work records that cannot be read: one bar, unshaded and named, at 0 % too.
11. Compare still compares dates: a stop that changed while the dates did not reads "unchanged". Said in the README.

**R. Record format 8** (`reports/session_payload.py`, `web/onepager_actions.py`)
12. As the table says; with no split anywhere the record is byte for byte 2.8.1's. 2.8.1 refuses 8 by name (run on the released archive). At most 5,000 pieces. Bad pieces are refused by name.
13. A restored schedule list with no pieces says once that the file may not record stops, and to load the schedule to check. Never for an Excel list.
14. LAW 1: what newly travels is the dates of a selected split task's pieces and its done part. No name, no unselected task. Said in the README and the ADR.

## Steps
0. **Housekeeping.** Re-run the one cancelled Mac job, once. `pip install -e ".[dev,browser]"`.
1. **PICTURES, then I stop.** From a scratch copy, before beside after: (a) your 18 tasks, with the four split bars and the three summary bars pointed out; (b) several swimlanes
   with the line, White and Grey among them; (c) the 75-task list, one slide against two; (d) a Compare with split bars and ghosts. **Nothing is built before your yes.**
   I will ask then: one task per row even when a long list takes more slides? the line? the dotted splits? may a flagged summary bar stand below its own children (its finish is later)?
2. **Builder 1** (Opus, high): O and L. First a table of every test expected to go red, each marked "true change" or "needs a new witness"; a red outside it stops the builder.
3. **Builder 2:** `pieces` as data, format 8 and every way in and out. The slide still looks as after step 2.
4. **Builder 3:** the drawing: layouts, three painters, Compare, legend, notices, README. One builder at a time: they share files.
5. **Byte check after EVERY stage (lead).** One helper, `as_2_8_1` in `tests/conftest.py`, puts 2.8.1's order, packing, line and undrawn splits back. Under it the 761-case population's PowerPoint, PDF,
   Excel, record and layout must equal `efa90cea`'s byte for byte (a rehearsal gave 0 of 470 different), and a planted fault must be seen. So those changes are the only cause of anything that moved.
6. **Verify.** You report Fable at 92 % until Thursday 12:01 AM, so: a blind Opus verifier (high) on the frozen tree at once, then **Fable 5.2 (high) after its reset, before the merge**.
   I ask you for its % again first. If Fable is not available, a second blind Opus takes its place and ADR-0582 says so.
7. **Test build** with a download command, the hash and a checklist, after the Opus round. If Fable then changes the program, a short second test covers it. **Your PASS on every line is the merge gate.**
8. **Close-out.** ADR-0582, README, USER-GUIDE, DESIGN-SYSTEM, HANDOFF, SESSION-LOG, LESSONS, next kickoff, versions, the pyz, then the wheel and nine installers LAST. CI green, then I squash-merge.

## How this can still fail, and the guard
- **You hate the longer decks:** picture (c) comes before any code.
- **Green under the helper, wrong in the program:** only byte pins use the helper; each thing it puts back has a second test without it, seen red on its own mutant.
- **A split test that holds no split** (only 2 of the 761 cases have one): split tests run on the real Large Test File pair and Hard_File and first count what they saw.
- **Old "break it on purpose" tests lose their target:** each gets a new target seen red; no assert is deleted without a lead note.
- **The page differs from the exports:** a browser test reads the lines and pieces off the page and compares them with the layout.
- **The marking (LAW 1):** held on decks of two or more slides with a split on each, both markings, PowerPoint and PDF.
- **The session dies:** agents keep notes on disk; work goes to the draft PR after each stage.

## Verification
- Each commit: `ruff check .`, `ruff format --check .`, `mypy src/`, `bandit -q -r src`, `node --check`, `build_lodestar.py --check`, and the tests the change touches, run side by side.
- Order against the source rows; pieces against `tests/reports/splits_oracle.py` (MPXJ and your MS Project screen), never against our own output; the line read back out of the PowerPoint, PDF and page.
- Full suite once per stage, in CI (about an hour). Between stages only the installer lockstep test may be red, by design. The test build is smoke-tested on Python 3.10 first.

## Limits to disclose
- 2.8.1 cannot open a slide that has a split task selected. An older export opened in 2.9.0 is redrawn in the new order and may take more slides; it cannot show stops.
- A logic link whose two ends land on different slides is not drawn; it is named in the notes, as today. Longer decks have more of these.
- On a crowded slide (100 split bars) a two-day stop is a notch, not a dotted line.
- UNVERIFIED until your test: real PowerPoint and Edge; what MS Project itself draws for tasks whose work pauses only over nights and weekends (Unique IDs 621, 732, 5259, 5766, 5767, 7376, 7378).
