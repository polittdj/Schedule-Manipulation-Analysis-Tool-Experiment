# ADR-0595 — A longer calendar, a reduced leveling delay, a changed budget and a summary's deleted link are told

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s9-calendars-leveling-budget` · **Ships:** v1.0.338 · **Extends:** ADR-0592 (the project calendar), ADR-0043 (links on summaries), ADR-0474 (the leveling delay) · **Closes:** stress item S9 · **Operator:** David Politte

## Context

Four edits that move dates or indices left no finding: an activity put on a round-the-clock calendar, a leveling delay taken out, a budget raised on finished work, and a link deleted from a summary (the solver carries it to the summary's children).

## Decision

1. **MANIP_TASK_CALENDAR_LOOSENED,** MEDIUM: incomplete activities whose own calendar holds more working time than before, over the weeks in which they are scheduled now, from the data date on; one that is unfinished and left behind the data date is told by the week. Activities on the project's calendar in both versions, by name or by default, are ADR-0592's. Elapsed durations, milestones, inactive work and calendars that the file does not hold are left out.
2. **MANIP_LEVELING_REDUCED,** LOW: activities that have not started and whose leveling delay, their own or a crew's, went down. Leveling is run again at most updates, so this is an item to look at.
3. **MANIP_BUDGET_CHANGE,** MEDIUM: a budget that changed, to the cent. A first budget and one gone with its column are no change of a budget.
4. **Links on summary rows are in the version diff** like all others.

| File | Newly told |
|---|---|
| Hard_File, updated3 → updated4 | three activities moved to a 24-hour calendar |
| the operator's 11 consecutive pairs | leveling delays reduced, LOW |

## What was attacked, and what fell

| Premise | Result |
|---|---|
| An activity without a calendar of its own is the one on the project calendar | FELL: most files name it on every activity. One holiday taken out of it accused 880 activities |
| A calendar uid the file does not hold means the project's | FELL: four false accusations |
| Less leveling delay moves an activity earlier | FELL: of 62 on real pairs, 31 start later, moved by something else. The words say what the delay did, not where the activity went |
| Measured over the whole project, or from the old place to the new | FELL: a holiday two years away does nothing for an activity of this month, and 176 hours were told for 8 |
| A crew keeps its id | FELL: ids dealt out anew, or a delay moved from the crew to the activity, read as reduced |

All were found by the independent tester.

## How it is held

`tests/engine/test_manipulation.py`: each finding with its twins; the golden pair Project2 → Project5 names exactly its four activities, read from the raw XML.

## Deliberately NOT done

- A budget set to 0 or from 0 is not told: 0 is what an activity without a budget holds.
- A summary's link replaced by the equal link on its child reads as one removed and one added. Both are true.
