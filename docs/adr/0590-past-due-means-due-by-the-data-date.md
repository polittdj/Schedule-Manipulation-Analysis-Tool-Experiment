# ADR-0590 — Past due means due by the data date, not in its month

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s5-due-by-the-data-date` · **Ships:** v1.0.334 · **Amends:** ADR-0182 (the performance summary) · **Closes:** stress item S5 · **Operator:** David Politte

## Context

The performance page compares months. In the data date's own month it counted all work baselined for that month as due, also what was due after the data date. Hard_File_updated, statused in mid-month, showed **45 past-due finishes where 10 were due**, and its BEI and HMI curves ended in a drop that was not there.

## Decision

1. **Past due, and the denominators of the BEI and HMI curves,** take work whose baseline date is at or before the data date, to the minute.
2. **Their numerators** take starts and finishes dated by the data date. An actual dated later is a date to question, not performance.
3. **The monthly bars and the cumulative counts stay whole months**, as in the operator's reference workbook, and the page's hints say so: right of the data date's month a bar below the axis is work whose turn has not come, not a broken promise.
4. **BEI on this page still counts work done ahead of its baseline**, as the workbook does, where the BEI tile counts only the work that was due. The hint names the difference (Hard_File_updated: 0.50 and 0.27).

## What was attacked, and what fell

- An independent tester recounted 6,304 cells: none wrong. It also showed that the words around the figures had become untrue; decision 3 and 4 answer that.

## How it is held

`tests/engine/metrics/test_performance_summary.py`: due the day before, on, and the day after the data date; an actual after it; a data date at 08:00 against work due at 17:00; the operator's file counted from its task fields.

## Deliberately NOT done

- The two definitions of BEI are not merged. That is the operator's choice, and both are labelled.
