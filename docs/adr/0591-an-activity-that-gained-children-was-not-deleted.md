# ADR-0591 — An activity that gained children was not deleted

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s6-broken-down-not-deleted` · **Ships:** v1.0.335 · **Amends:** the version diff's added / deleted sets · **Closes:** stress item S6 · **Operator:** David Politte

## Context

The version diff works on activities and leaves summary rows out. An activity broken down into children becomes a summary, so it vanished from the diff's view and was reported as **deleted from the critical path, HIGH**, with its links as removed logic, although its UniqueID is still in the file.

## Decision

1. **Deleted and added mean what they say:** the UniqueID, or the link, is in one file and not in the other at all.
2. **A finding of its own, MANIP_BROKEN_DOWN.** Breaking work down is ordinary planning: LOW. It is also a way to shorten an activity without a changed duration to show for it, because a summary's duration is a roll-up. So the durations of its children are set beside the duration it had:
   - together less: MEDIUM, and HIGH when it was on the prior critical path;
   - together enough, but side by side in less time: MEDIUM, and said as that.
   What a child already held as an activity of its own was never the parent's and does not count for it. A twentieth of a day per child, half a day at the most, is rounding (3 × 3.33 days are 10).
3. **Children are found by MS Project's outline number,** and by the WBS only where a file has none.
4. **Finished or inactive work holds no time to take out,** and where one child is finished its duration is what it took, so the item stays at MEDIUM.
5. **An untouched row of one day at most, without a link, a crew, a budget or a place on the critical path, was a heading** typed before its tasks. The day that MS Project gives such a row was never work.
6. **The compare page tells rows that changed kind.** It said "the two versions are identical" about them.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| The WBS code tells who is under a summary | FELL: 11 summaries of Large_Test_File2 have children by outline and none by WBS. "Its 0 child activities take 0 wd", HIGH, about a summary with 21 children |
| Compare the time from the first child's start to the last one's finish | FELL: a gap hides a cut, and a night crew's day is no time at all on the project's axis |
| The compare page needs no change | FELL: it called two different versions identical |
| All that is under the summary replaces its work | FELL: an existing activity moved under it hid that twenty critical days were gone |
| A row that nothing is linked to was a heading, whatever its duration | FELL at the landing: twenty days, 40 % done, with a budget of 50,000, cut to two days under one child read LOW without a word of the time taken out |

The first four were found by the independent tester, the last by the session that landed this. In 33 files (the operator's and the test projects) one unfinished activity has no link, no crew and no place on the critical path, and it holds one day.

## How it is held

`tests/engine/test_manipulation.py` and `tests/web/test_compare_picker.py`: outline without WBS, WBS of the project's own, unknown children, finished before and in between, inactive, gap, side by side, elapsed, night crew, work brought along, rounding, a heading and five rows that only look like one.

## Deliberately NOT done

- **The solver itself still finds a summary's children by WBS** when it carries a link on a summary to them (ADR-0043). On a file whose WBS column is custom such links move nothing. Found here, recorded for a pull request of its own.
