# ADR-0588 — Only baselined work earns its place on the SPI(t) curve

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s3-spi-t-baselined-only` · **Ships:** v1.0.332 · **Amends:** ADR-0089's count-based earned schedule · **Closes:** stress item S3 · **Operator:** David Politte

## Context

SPI(t) = ES ÷ AT, where ES is the time by which the baseline had planned to finish as many activities as are finished. "As many as are finished" counted every finished activity, also those that were never baselined. They add no planned finish to the curve, so each of them walked ES one planned finish further: one of four due activities done read 0.25 FAIL, and the same job with three finished, never baselined extras read 1.00 PASS.

## Decision

Only an activity that is **on** the curve, with a baseline finish at or after the project start, can earn a step of it. SPI(t), SVt, the earned-schedule forecast and the WBS breakdown share the function and change together.

| File | Before | Now |
|---|---|---|
| TP4 data center v3, FX01 | 0.81 | 0.73 |
| Large_Test_File | EV 699 | EV 698 |
| Large_Test_File2 | EV 724 | EV 721 |

## What was attacked, and what fell

- "Count the extras in the denominator instead" (as Acumen's own SPI(t) does with started work): that is another metric, `spi_t_acumen`, which this tool shows beside it and which does not change.
- An independent tester recounted 358 groups (whole files and top WBS levels) with its own code: 358 of 358 agree.

## How it is held

`tests/engine/metrics/test_evm.py`: the padded job reads what the plain one reads; the same extras with a baseline do count; work baselined before the project start does not; a start milestone at the very start does.

## Deliberately NOT done

- With no finished activity on the curve there is no figure (N/A), as before.
