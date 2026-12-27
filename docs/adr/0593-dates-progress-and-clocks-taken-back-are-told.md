# ADR-0593 — A date taken off, progress taken back and days hidden in another clock are told

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s8-dates-and-progress-taken-back` · **Ships:** v1.0.337 · **Extends:** ADR-0130 (constraint abuse), ADR-0162 and ADR-0586 (the per-change effects) · **Closes:** stress item S8, A0923-CPM-015 · **Operator:** David Politte

## Context

Three ways to make a schedule look better left no finding at all: removing a deadline or a no-later-than constraint (the negative float goes with the date it was measured to), lowering a percent complete that had been reported, and turning 3 working days into 1 elapsed day (both are 1,440 minutes).

## Decision

1. **MANIP_DATE_LIMIT_LOOSENED:** incomplete work whose deadline or hard constraint was removed or moved later. HIGH where the activity would now miss the date it had, else MEDIUM. What counts is whether ANY limit it still carries holds it to that date: a constraint traded for a deadline on the same day loosens nothing, nor does "start by the 6th" traded for "finish by the 17th" on ten days' work. A start limit is spent once the activity has started in time. Where the activity's own float still says that it is late against the old date, by a deadline further down its path, nothing went out of sight. Dates compare as days, on the activity's own hours. Deadlines on summaries count, and are kept by the child that ends them.
2. **MANIP_PROGRESS_ROLLED_BACK,** HIGH: the percentage fell and so did the days performed, by more than a rounding of the percentage.
3. **A duration cut is told on either clock,** by the working time the activity occupies, and the per-change table on /integrity has the row, each side in the days of its own clock.
4. A Primavera file has no deadlines for this tool to read, so their absence there says nothing. Where no deadline is left in a file the finding says that a column left out looks the same, and with several gone at once it is MEDIUM. That excuses no lost constraint.

| File | Newly told |
|---|---|
| Large_Test_File → Large_Test_File2 | four activities (5637 to 5640) fell from 100 % to 0 % |
| the same pair | UID 7550's Must-Start-On was removed |
| TP4 data center v3 → v4 | UID 19's progress fell |

## What was attacked, and what fell

| Premise | Result |
|---|---|
| Compare the old constraint date with the new one | FELL: a limit on the start and one on the finish are different dates for the same limit |
| A start is told like a finish | FELL: a Monday start was printed as the Friday before, and so missed nothing |
| A start is told as the next morning | FELL: a milestone behind Friday's work falls on Friday evening, and 23 of 23 milestones of the Hard_File were accused once their must date was traded for a deadline |
| A date taken off a late activity hides it | FELL: moved to the milestone behind it, on the same day, it shows the same negative float |
| Any child with a date holds its summary | FELL: only the one that ends it does |
| A lower percentage with fewer minutes is a roll-back | FELL: a finished milestone turned into real work, and two days performed on another clock |

All were found by the independent tester.

## How it is held

`tests/engine/test_manipulation.py` and `tests/engine/test_duration_restore.py`: dates, progress and clocks, each kind with its twin.

## Deliberately NOT done

- Performed work that falls while the percentage does not (10 days at 50 % turned into 5 days at 50 %): the shortened-duration finding tells it.
- Whether a released date had been agreed cannot be known from the files. The finding asks.
- On the project's axis Friday 17:00 and Monday 08:00 are the same minute. A milestone that a start-no-earlier-than date holds to Monday morning is read as Friday evening, so a Friday deadline taken off it is told as MEDIUM and not as missed. Its float against that deadline was 0 before, so no negative float went out of sight. Found at the landing.
