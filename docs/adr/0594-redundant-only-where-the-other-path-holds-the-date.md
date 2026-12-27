# ADR-0594 — A link is redundant only where the other path really holds the date

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s10-redundant-links` · **Ships:** v1.0.339 · **Amends:** the redundant-logic check of the logic-integrity panel · **Closes:** stress item S10 · **Operator:** David Politte

## Context

The check called a direct link A → C redundant wherever another path from A to C existed. A direct link with 20 days of lag beside a plain path A → B → C is what drives C, and it was called redundant; an analyst who deletes it moves the finish. On random networks 442 of 1,038 links called redundant moved a date when they were deleted.

## Decision

1. **Redundant means that the other paths guarantee at least as much,** by their link types and lags and with every duration at its least, so for all durations.
2. **A path counts only through links that really placed their successor.** An activity scheduled by hand or on a must date stands where that puts it, and one that finished without waiting for its predecessor did not wait: such a path holds nothing back. Of one that is under way and did not wait, the rest still does, so its finish is held.
3. For a successor whose dates no link moves any more (finished, must-dated, by hand) the logic is read as drawn.
4. Several direct links between two activities count once, and only when all of them are superfluous.
5. **Most links are settled at a glance,** by whether a path of plain finish-to-start links exists. The rest are weighed against the activities between their two ends, within a budget; a network that exceeds it reads "Not evaluated" and why. 4,000 activities with 12,000 links take 0.1 to 1.3 seconds. The scorecard runs only the check that it shows.

| File | Before | Now |
|---|---|---|
| Large_Test_File | 426 of 2,702 | 375 |
| Large_Test_File2 | 425 of 2,698 | 377 |

## What was attacked, and what fell

| Premise | Result |
|---|---|
| Lags and link types are the whole story | FELL to the independent tester: with a Must-Start-On in the middle the last activity started seven days earlier once the link was gone |
| Then no path through a started activity counts | FELL here: 97 links dropped out, most of them through work that had waited and so did hold the date |
| Work that started without waiting holds nothing | FELL to an older test of the panel: its rest waits |
| Fast enough on the operator's files is fast enough | FELL twice: a dense network took 24 seconds a page, and after the first cure one with long links took 40 |

## How it is held

`tests/engine/test_logic_integrity.py`: 160 networks with random durations and 6,000 with activities on dates of their own or under way; every link called redundant is deleted and the network solved again, and no date moves. The tester's own fuzz (12,561 links) found the same. The fast walk and the slow one agree on 24,199 links of 4,000 networks.

## Deliberately NOT done

- An activity that started out of sequence in a file without Stop and Resume, beside a successor with them, can still hide a link that holds (1 of 7,758 in the last fuzz; no activity in 26 files has that shape).
- With elapsed durations or several calendars a deleted link can move a milestone from 17:00 to 08:00 of the next day, and in 8 of 9,868 cases an offset.
