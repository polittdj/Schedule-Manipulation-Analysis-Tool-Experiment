# ADR-0589 — Margin that has been used is not margin

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s4-margin-left` · **Ships:** v1.0.333 · **Extends:** ADR-0254 (the margin window), ADR-0266 (the zero-margin curve), ADR-0517 (a started activity finishes at Resume + remaining) · **Closes:** stress item S4 · **Operator:** David Politte

## Context

A schedule margin of 20 days of which 18 were used still counted as 20 days, in the total and in the effective margin, on the analysis panel, the margin dashboard and the risk page. The total added up whole durations. The effective margin zeroed the activity and solved again, and the solver put a started activity with a zero override back at its **actual start**: the days already used came back as protection, and the finish "without margin" could lie before the data date.

## Decision

1. **Total margin is what is left:** all of it before it starts, the recorded remaining once it has, nothing when it is finished. Where the file leaves the remaining out, a recorded Stop or Resume makes it zero, as the solver reads it; without one the percentage decides.
2. **The solver reads a zero override as "nothing is left".** The override of a started activity whose file records where its work resumes is its remaining duration (ADR-0517), and 0 is a remaining like any other: the activity ends where it would have resumed, and still waits for its predecessors. A STORED zero is read as before.
3. **One helper**, `without_margin`, gives the override to the panel, the dashboard and the risk bounds; the "Zero margin" risk curve zeroes the same activities. All four agree.
4. The words say it: the card reads "Total margin (days left in it)", and the panel, the dashboard and the user guide define it so. The list of margin activities keeps showing their planned duration.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| Mark a used margin as finished at its Stop (the idea of ADR-0586) | FELL to the independent tester: what follows it then no longer waits for a predecessor that is still running. A margin with 6 days left "protected" 8.5 |
| The risk page's curve follows the bounds by itself | FELL: it had its own zeroing, and ended the margin before the data date |
| Resume directly follows Stop | FELL: MS Project puts the rest of a late activity off to the data date. The gap is not margin |
| A margin with no actual start is unstarted | FELL: 50 % complete without a start read 10 total and 20 effective |
| A zero override needs no plan | FELL: a margin worked by a round-the-clock crew ended on the project's day shift, half a day off |
| Leaving finished margins out of the curve is harmless | FELL: a margin confirmed on an older version and gone since answered HTTP 500. The solver leaves finished work alone by itself |

## How it is held

`tests/engine/metrics/test_margin.py` (untouched, used, on a rival chain, ahead of its predecessor, put off, without dates, elapsed), `tests/web/test_zero_margin_sra.py` (the curve lands on the bound). 1,405 engine tests and 584 parity, risk and audit tests pass unchanged on the solver rule.

## Deliberately NOT done

- **No file of the operator's holds an activity named "margin"**, so no figure of theirs moves. The real-file cases confirm an ordinary activity as margin.
- Where a file gives a started activity no remaining, the risk engine takes its whole duration (as before), and its margin window is wider than the panel's. The same holds in a file without Stop and Resume (Primavera).
