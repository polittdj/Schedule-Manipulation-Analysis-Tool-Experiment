# ADR-0587 — TCPI fails once more than the budget is spent, and the page says so in words

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s2-tcpi-overspent` · **Ships:** v1.0.331 · **Extends:** ADR-0410 (TCPI passes at 1.0 or less) · **Closes:** stress item S2 · **Operator:** David Politte

## Context

TCPI = (BAC − BCWP) ÷ (BAC − ACWP): how well the remaining work must do to land on the budget. Past the budget the divisor is negative and so is the index, and "at most 1.0" is true of every negative number. /evm and the EVM pages of the operator's 24-hour Hard_File, which had spent 148,972.60 of 133,400 with work still to do, read **TCPI −1.21 PASS**.

## Decision

1. **The figure stays the reference library's** (`sum(BaselineCost−BCWPEV) / sum(BaselineCost−ACWPAC)`): −1.21. Only the verdict changes: **FAIL** once more than the budget is spent, also on a finished job.
2. **Exactly the budget spent** leaves nothing to divide by and stays N/A. What is left is counted in cents, so that work priced at 33.3333 on a budget of 33.33 is on its budget and not over it.
3. **The page says it in words** under the table, in both cases, because neither can be read off the figure. That includes a TCPI that fails below 1.0 because its bookings earned more than the budget.
4. No "-0.0".

| File | Before | Now |
|---|---|---|
| Hard_File_updated4, 24 h | −1.21 PASS | −1.21 **FAIL** |
| every other file of the set | — | unchanged |

## What was attacked, and what fell

- "Print N/A instead of a negative figure": rejected, because the operator reconciles the figure with Acumen Fuse, which prints it.
- "To a hundredth of a cent": FELL to the independent tester. Work priced at 33.3333 on a budget of 33.33 read "already more than the whole budget". Money is counted in cents.
- The tester confirmed the library text and the arithmetic by hand, and found a "-0.0", a failing 0.6 without a sentence, and five deliberate breaks no test noticed. All are fixed and tested.

## How it is held

`tests/engine/metrics/test_evm.py` and `tests/web/test_evm_view.py`: each overspent case has a twin with money left. Five of them are red on v1.0.330.

## Deliberately NOT done

- A TCPI above 1.0 on an overspent budget (more than twice the budget earned) fails without the sentence.
- Not checked in Fuse: Fuse shows the figure and has no such verdict.
