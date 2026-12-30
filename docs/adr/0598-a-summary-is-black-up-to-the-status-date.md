# ADR-0598 — A summary's bar is black up to the status date, or to the first day work under it was left undone (Marco 3.1.0)

**Status:** Accepted (the operator confirmed the rule on a picture, 2026-12-28, and it was merged as #786 on 2026-12-29) · **Date:** 2026-12-28 · **Branch:** `claude/lucid-ritchie-sht2g0` · **Ships:** Marco **3.1.0** (`web/lodestar_shell.py` `VERSION`)
**Extends:** ADR-0583 (the % complete, the one look; its D's "a summary's bar is not shaded" ends here), ADR-0582 (pieces) · **Operator:** David Politte

## 1. Context

The operator, 2026-12-28: "when you show a summary task I want the % complete done to use the same rules that a task uses and for it to color the portion black on the summary task that is done." And: "If all of the work to the left of the status date is updated properly the % complete of a summary task should go up to the status date as well to my knowledge. If their are subtasks that have not been completed and have work in the past then I would agree that the % complete would show to the left of the status date." They were shown a picture of the rule on their own 18 tasks and confirmed it.

To 3.0.0 a summary was never shaded, at any percent: MS Project's Gantt Chart view draws none (ruling 24), and a summary's own Stop is no measure of it.

## 2. Decision

1. **A finished summary is black whole; one at 0 %, or with no percent, not at all.**
2. **In progress, it is black from its start to the day through which nothing under it is left undone:** the file's status date, or the earliest day an unfinished task under it is undone from, whichever is first. That day is the Start of a task not started; of one in progress its Resume, or its Stop where the file stores no Resume. (`web/lodestar_schedule.py` `_done_through`, `_undone_from`.)
3. **Under it** goes by the file's outline (OutlineLevel in file order), at any depth, milestones too. Never by WBS; never an inactive task; never a summary's own dates.
4. **From there on it is a task:** the end is made whole drawn days, half up, six places, by the arithmetic a Stop gets, and never past the bar's own finish.
5. **Never a guess (LAW 2).** No status date; an unfinished task under it whose date is missing or is no date, or, in progress, whose work records could not be read; no task under it at all: no black. The page then names the bar under "Bars drawn without shading", with a reason of its own, and so it does where the end is not after the summary's Start. A *finished* task whose work records could not be read stops nothing: it leaves nothing undone. One *not started* is undone from its Start, whatever its records say.
6. **The number beside the bar stays the file's own percent.** The two can differ (UID 6528: 58 %, black for 70 %), and the guides say why.
7. **The legend says "Shaded: work done".** "Through the Stop date" is not true of a summary, and neither the layout nor a record knows which bar is one, so the words cannot follow the slide. The legend's height is still reckoned with the longer words: with the shorter ones a slide of many swimlanes would win a row, and its bars would move.
8. **No new record format.** The done part is the twelfth cell a task's row already has. An older export has none for a summary and keeps its plain bar.
9. Moving tasks by hand, which ADR-0597 calls 3.1.0, takes the next number.

## 3. QC-3 — premises attacked

| Premise | Result |
|---|---|
| A summary's own Stop could be used, as a task's | **FELL** (the lead): it is the earliest of its tasks' Stops in 159 of 162 in the Large Test File; UID 6528 would be 14 % black |
| Work up to date reaches the status date | HELD: own reading of the XML of 43 tracked files (some hold the same schedule), 725 summaries in progress. Large Test File 162, 159 of them to the status date; the other 3 (0, 1249, 6688) have UID 7551 under them, 0 %, which starts when they do, and have no black |
| A task's Resume is where the undone work begins | HELD in every file: never before its Stop or its Start; after it on 419 of 445 |
| OutlineLevel gives the same tasks as OutlineNumber | HELD on six files, 1,670 drawn summaries: every part equal to an oracle that reads the XML by OutlineNumber |
| Every task whose records are unread must stop the black | **FELL** for a finished one: the Hard File's UID 210 is 100 % and unread, and its summaries are rightly black |
| A summary always has tasks | **FELL**: one tracked file has one with none (an inserted project looks so too). Its state is unknown, also to the summaries over it |
| The legend's words can change and nothing else moves | **FELL**: with 15 or 16 swimlane names the shorter words free a row. Hence decision 7 |
| The legend can speak of summaries only where one is black | **FELL**: a record does not say which row is a summary |
| 2.10.1 opens an export of this version | HELD, with the released archive: 33 of 33 (11 decks, three files each), the same black parts; its legend keeps its old words. And 33 of 33 exports of 3.0.0 restore here with plain summaries |
| Nothing else is drawn differently | HELD: over the same 11 decks every key of the layout is equal but the summaries' done part and the legend's line |
| A task at 100 % in the file can still hide an undone milestone under a 100 % summary | None in six files; the rule would draw the summary whole, as its percent says |

## 4. How it was checked

- **Red first:** the new module on the untouched rule, 62 of its first 97 tests red; the others expect no black, or are of an older export.
- **By hand:** 30 small files, one for each branch of the rule, each expected part counted on a calendar.
- **The real files:** every summary of six (1,670 bars) against `percent_oracle.black()`: 0 differ. What is painted, read back out of the PowerPoint, the PDF and the page.
- **17 mutants of the rule, the notice and the legend's zone, all red by name**; among them the summary's own Stop used, Resume ignored, milestones ignored, the status date ignored.
- **The older tests:** those that said a summary is never shaded were each worked out again, with a dated note that names the old value. The pins of old bytes hold with the old rule put back (`tests/conftest.py`), and 2.9.0's records with the summaries' cell taken off.

- **An independent check** (a second model, blind, its own reader of the XML): GO. 531 summaries in progress of 12 files and 60 rigged ones, on the page and in the PowerPoint: 0 wrong. 15 sessions of 3.0.0 against 3.1.0: nothing else moved. 120 restores over three versions: the same black. It found one untrue reason (a task not started whose records cannot be read: decision 5, mended), one sentence of the manual that promised too much, and three mutants the tests let live; four cases by hand catch them now.

## 5. UNVERIFIED

- MS Project's own screen: its "Summary Progress" bar style was not compared (ADR-0583 §8 says so of the number too).
- The operator's own PowerPoint; Edge, Firefox and Safari; paper.
- A schedule with inserted projects, or with external tasks: no tracked file has one.
- A file whose status date is not the date the work was updated to: the black goes by the file's.

## 6. Consequences

- A slide of a schedule with a summary in progress or finished looks different from 3.0.0's. The PowerPoint, the PDF, the page, print and Compare's CURRENT bars all draw it, by the one done part.
- `tests/reports/percent_oracle.py` `black()` reads the rule from the file's XML; `tests/lodestar/test_lodestar_summary_black.py` holds the branches by hand, the real files, what is painted, the restore and the page's words. Tests that said "a summary is never shaded" say, with a dated note, what holds now.
- The guides' pictures were taken again, and `marco/manual/summary.png` is new: one summary up to date, one with a task left undone. The made-up library they show, lost since 2.10.0, is kept now with its script (`docs/STATE/lodestar-2.4-build/wip/notes/session29-marco/manual-pictures/`).
