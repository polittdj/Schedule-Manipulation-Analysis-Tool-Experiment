# ADR-0585 — The DCMA link checks, CPLI and BEI count as Acumen Fuse does, and DCMA-12 cannot pass a test in which nothing moved

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/pensive-curie-rec7ub` · **Ships:** v1.0.329 · **Amends:** ADR-0280 (parity mode), ADR-0279 (CPLI), ADR-0474 (the injected delay) · **Operator:** David Politte

## Context

The operator said that some of the 14 DCMA checks were wrong, and then: "Count it the same way Acumen does." Every check was compared, in Acumen parity mode (the app's default), with every whole-schedule
DCMA ribbon among the operator's Fuse v8.11.0 exports: 30 schedules. Checks 1 and 5 to 11 agreed on all 30. The rest did not:

| Check | Where | Tool | Fuse | Cause |
|---|---|---|---|---|
| 3 Lags | the four Large Test File saves | 5 (0.2 %) | 8 (1 %) | activities counted, over every link of the file |
| 4 SS/FF % | the same four | 3 % | 6 % | the same denominator |
| 13 CPLI | Hard_File_updated2 / updated3 / updated4 24 h / logic re-established | 0.78 / -1.66 / -9.28 / 0.69 | 0.93 / 0.11 / -2.50 / 0.89 | slack minutes of a 24-hour calendar divided by the project's 8-hour day |
| 14 BEI | Hard_File_updated4 24 h | 0.83 | 0.85 | the baseline-duration test on the project's day |
| 2, 3, 4, 13 | the two un-baselined "Jacked Up" files | figures, one a CPLI FAIL | N/A | no baselined population was required |
| 12 Critical path | ten files | PASS | (see below) | nothing had moved: 0 = 0 |

The library had the formulas all along. `tests/engine/test_aft_formula_audit.py` listed Leads, Lags and the two relationship shares as NOT_IN_BIBLE; they are "2. Leads", "3. Lags", "4. SS/FF Relations" and "4. SF Relations".

## Decision

1. **Leads and Lags count links** (`SUM(NumberOfLeads)`, `SUM(NumberOfLags)`), and Leads, Lags, SS/FF and SF divide by `SUM(NumberOfPredecessors)` of the filtered activities (planned + in progress, Baseline Duration > 0).
   `offender_uids` stays the activities, as in DCMA-09. With no such link the check is N/A.
2. **The FS share** has no tile in the library. It is taken over the same links, so that the three shares add up to 100 %. The Large Test File's reads 93.6 % where it read 95.0 %.
3. **CPLI** takes the smallest Total Float FIELD (days of each activity's own day, ADR-0514 / 0516) over the tile's own filter, and is N/A with nothing in it.
4. **BEI** tests the Baseline Duration FIELD (ADR-0518), as every other parity population does.
5. **DCMA-12, both modes.** The delay goes in through the solver's `duration_overrides`. Rewriting the stored duration lengthened neither a resource-driven activity (its legs are work ÷ units ÷ stored duration, so the ratio shrank)
   nor a started one (its finish is placed by its remaining duration). A PASS now also requires that the tested activity moved; one that a finish pin holds still reads FAIL.
   **An open end is not the finish because it ends last:** an activity with no successor passes only when no other unfinished open end exists. With its links deleted, Project5 FX05's UID 131 WAS the project finish, so "the finish" followed it while the completion chain sat at day 10.
6. **Pure-logic mode** keeps the handbook's activity counts. Over 34 files, DCMA-12 is the only cell of it that changed (6 files).
7. **The Analysis page's panel** says that parity is the default (it named pure logic in three places, though ADR-0287 had changed that) and how Leads and Lags count.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| The operator's "Logic" tab shows five open ends that the tool misses | FELL: they are the five activities of the Lags tab of the second workbook, and each has predecessors and successors |
| Two Large Test File ribbons (66 high float for 814) are oracles | FELL: a restricted filter, as ADR-0520 measured |
| An activity that the delay does not move should read N/A | FELL: a Must-Finish-On pin would then hide the very failure the check looks for. It reads FAIL |
| Fuse's DCMA-12 mark can be the oracle | FELL: for 6 of 30 schedules its own reports print both ✓ and x while every other tile is equal |
| A longer stored duration delays an activity | FELL on ten files |

## Consequences

- Checks 2, 3, 4 (SS/FF, SF), 13 and 14 agree with every whole-schedule Fuse tile of the 30 schedules.
- DCMA-12 agrees with Fuse on 21 of the 24 schedules on which Fuse agrees with itself (16 before). EVM1 and TP4 FX01, FX02 and FX03 turn from FAIL to PASS; Project5 FX05 from PASS to FAIL. The Large Test File turns from PASS to FAIL: 100 days on critical UID 5263 leaves the project finish where it is.
- Tests: 33 red on `main` first; FX05's shape red on the first version of this fix. Each repaired check has a file that must PASS and the same file, one thing spoiled, that must FAIL. Eight mutants of the fix, each red by name; the one that survived at first led to decision 5's last sentence.

## The stress test (the operator: "try to break every one of the metrics")

A tester that had not seen `dcma14.py` rebuilt checks 1 to 11, 13 and 14 from the library's text alone, then compared: 406 of 406 counts and populations of 29 committed schedules were equal, and 14 of 14 mutants were caught. On more than 23,000 random schedules it found these, each reproduced red here before it was fixed:

| Broken | Now |
|---|---|
| BEI's missing-baseline term read raw minutes where its other terms read whole days: a half-day activity without a baseline made 1.00 read 0.50 | the duration field in every term |
| DCMA-12 false FAIL on sound chains with calendars of their own (137 of 3,000): the same slip lands on other weekends | on mixed calendars the instants are compared, and less than a week of a 100-day slip is that re-landing; 0 of 4,500 fail |
| DCMA-12 false FAIL where the activity's link goes into a summary (this ADR's own first version) | the solver's links, carried to the children |
| DCMA-12 false PASS where the only successor is already finished | only unfinished work counts as driven |
| level-of-effort work and "1. Logic"'s summary ends were not read as the library's filters say | they are; no committed file has either, so UNVERIFIED against Fuse |

No tile of the 34 schedules moved by these. The same attack on 6,000 new seeds then left check 9's completion boundary (ADR-0520) and the first line below.

## Deliberately NOT done, and UNVERIFIED

- **A file that stores no dates** (JSON only): "11. Missed" passes an overdue activity that has no stored finish, and check 9 counts one field for two.
- **Logic cut further down the chain than the tested activity** still passes DCMA-12: Project5 itself has five open ends, so one file cannot tell a cut from its normal shape. Comparing two versions does (the deleted-logic finding).
- **A Primavera XER** carries no baseline duration, so in parity mode checks 1 to 11 and 13 read N/A and BEI reads 0.00, by the library's formula. Pure-logic mode is the one to use there. Nothing on the page says so.
- **"10. Resources"**: the tool passes at 5 %; the library colours any exception.

- **DCMA-12 still differs from Fuse on three files, on purpose:**
  - **Project5 FX06** (tool PASS, Fuse x). Its network equals FX04's in every field and link that the engine schedules from: 0 of its activities and 0 of its links differ, only baselines do. Fuse prints ✓ for FX04 and x for FX06 in one report, so its mark is not a function of the logic.
  - **Jacked Up Schedule 1** (tool FAIL, Fuse ✓). The tested UID 1 is named "Dangling Finish": its only link leaves its START, so it can run 10 days longer and move nothing; 100 days move the finish 82.
  - **Jacked Up Schedule 2** (tool FAIL, Fuse ✓). UID 29 is critical only against a Must-Finish-On milestone; 10 days move nothing, 100 move the finish 87.
  - The library's own remark names a slip of 600 days and a finish delayed "in proportion". 600 days move these two by 582 and 587, which a loose reading of "in proportion" would pass. That Fuse reads it so is an INFERENCE; its algorithm is not published in the intake.
- **"2. Leads":** no held export contains a lead. It follows the library's formula and its twin, "3. Lags". What settles it: a Fuse DCMA ribbon of a file with two leads into one activity.
- **Links that touch a summary:** the Leads and Lags filters include summaries and a summary counts as a predecessor, by the library's text. No committed file has such a link.
- `cpm.injected_finish_wall` has no caller in the product now. It is kept with its tests.
