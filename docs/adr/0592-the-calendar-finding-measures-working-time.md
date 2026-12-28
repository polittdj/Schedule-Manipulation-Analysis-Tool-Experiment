# ADR-0592 — The calendar finding measures working time, not settings

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s7-calendar-working-time` · **Ships:** v1.0.336 · **Amends:** the calendar finding of audit F-05 · **Closes:** stress item S7 · **Operator:** David Politte

## Context

"Project calendar gained working time" fired when any single setting went up: a longer day, a sixth day, a holiday gone. So it accused a five-day week of 8 hours turned into four days of 10 (the same 40 hours), a week that lost hours, and a holiday moved by a day.

## Decision

1. **Both calendars are measured over the same whole weeks,** Monday to Sunday, from the data date (else the project start) to the later finish of the two versions. The finding fires where the new one holds more. Holidays and extra worked dates count only between those two dates, to the day.
2. **It says how many hours** and between which dates, and what went the other way.
3. **Time before the data date is spent:** a past holiday cleared out at an update absorbs nothing. Unfinished work left behind the data date is still to come, and is measured by that week. Where all work is finished there is nothing to tell.
4. **Time gained for four weeks or more and given back later is told too:** a holiday moved behind a milestone helps to meet it.
5. The hours are counted from the calendar, extra worked dates included, not with the solver's ruler, which leaves those out.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| Count from the project start to the finish | FELL: the part of the last week decides. 4 × 10 for 5 × 8 still fired on 20 of 25 finish days |
| Add "or the plain week is longer" for short projects | FELL: it accused a six-day week with a shutdown of a gain while it lost hours |
| Whole weeks for the holidays too | FELL: a Monday holiday cleared on the Friday after it was told as 8 hours gained |
| A project finish is never before its start | FELL: a must-finish date can put it there, and the finding raised an error that emptied the page |

All three were found by the independent tester.

## How it is held

`tests/engine/test_manipulation.py`: 25 finish days for 4 × 10 (none fires) and for 4 × 11 (all fire), holidays moved within a week, by one, three and four weeks, a shutdown, past holidays, a finish before the start.

## Deliberately NOT done

- A holiday moved by less than four weeks is not told.
- Activities on calendars of their own: ADR-0595.
