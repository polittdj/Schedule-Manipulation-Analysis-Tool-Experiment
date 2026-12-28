# ADR-0586 — A restored duration puts back what the solver reads, so a crew-driven or started cut is no longer "no effect"

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/busy-cannon-a1ie2m` · **Ships:** v1.0.330 · **Extends:** ADR-0162 (per-change effects), ADR-0062 (the critical-path counterfactual) · **Closes:** stress item S1, A0923-CPM-010 (U32) · **Operator:** David Politte

## Context

/integrity, /evolution and Ask-the-AI answer "where would the finish be if this duration had not been changed?" by giving the activity its prior duration back and solving again. Both modules that do it, `engine/change_effects.py` and `engine/path_counterfactual.py`, rewrote `duration_minutes` alone. The solver takes an activity's length from that field only when it is unstarted and has no crew of its own:

- **A crew-driven activity** runs its bookings, and a booking's leg is work ÷ units ÷ STORED duration (ADR-0474). Doubling the stored duration halves the share, so the leg keeps the length the cut gave it.
- **A started activity** finishes at Resume + REMAINING duration (ADR-0517). The total is never read.

The rewrite then moved nothing, and the page printed "no effect".

| Pair | Truth | Before | Now |
|---|---|---|---|
| Hand network, crew-driven, 12 → 6 days | +5 wd | no effect | +5 |
| Hand network, started, 12 → 6 days | +6 wd | no effect | +6 |
| Hard_File and Hard_File_updated, a crew on another calendar, cut by half (the stress test's case) | up to 5 wd | 36 of 36 "no effect" | all measured |
| Large_Test_File2 → Large_Test_File, UID 5539 (A0923-CPM-010) | ≥ 623 wd | 0 | ≥ 623 |
| **Project4 → Project5, both saved by MS Project**, all changes undone | the finish moved 51 wd | 41 | **51** |

## Decision

One rule, `engine/duration_restore.py::restored_duration`, used by both modules.

1. **The same crew in both versions:** each booking gets back the size the prior file recorded for it — work, units, own leveling delay; for a material or cost booking its recorded window. No figure is made up.
2. **Another crew:** the prior file cannot say how it would have filled the old duration, so each booking keeps its present share, through the solver's own `duration_overrides`. A crew swap is therefore not charged to the duration.
3. **Started work:** the remaining goes back, with the actual work held. Where the old duration is at or below the work done, the activity ends at its recorded Stop, and the row, its Excel export, the /integrity panel, /evolution and the AI's fact say how many days "already worked are kept".
4. **Leveling splits** stay the current version's, because MS Project's duration excludes them (ADR-0491). In a started activity every pause stays after the same amount of work as at present, so that the solver reads the restored activity as it reads the current one: no pause is waited out twice, and none is lost.
5. **Finished work** (100 %) is never reopened, with or without an Actual Finish.
6. **A booking's leveling delay goes back with its size, and the row says so.** Without it UID 398 of the Hard_File saves always read 0; with it the sign equals that of MS Project's own stored dates in all 23 version pairs, and it is 0 exactly where theirs is.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| The defect is one line in one module (S1's row) | FELL: the same line stood in `path_counterfactual.py`, which nobody had tried |
| Giving the prior bookings back wholesale is the right rule | FELL: it charges old leveling splits and crew swaps to the duration (UID 187: +960 minutes for +480) |
| The override alone is enough | FELL: it scales a material booking whose recorded window never changed (Large Test File UID 5311: +136 minutes for 0) |
| The windows of all bookings go back | FELL: a crew's window tells the solver a split from another crew's shift (Large_Test_File2 UID 5308 turned its sign) |
| FX03 and FX04 are duration cuts MS Project made, and can judge the fix | FELL: neither file holds a changed duration |

An independent tester then attacked the first version: 2,400 random pairs without a mismatch, and six defects in corners it did not draw — a finish restored to before work already done, a pause waited out twice, a cut with nothing left still reading 0, and three on milestones, clocks and unfinished 100 % records. Each was reproduced red before it was fixed.

The second round, on the corrected version, found that its own correction had closed past pauses in the restored activity and not in the current one: a cut then read as a gain of 4 days. The rule of decision 4 replaced it. It also found a wrong sign under a Must date with nothing left, and three smaller gaps; all are fixed. The tester accepted the ruling on the leveling delay, "on narrow evidence": the 23 pairs are one activity, and the figure (239 minutes) is half of MS Project's (479), because the split stays out.

On the final code the tester's extended generator (nothing left, pauses, two clocks, changed crews, constraints and links together; fresh seeds) reads 10,345 rows and aggregates right and 4 off; its first generator reads 12,323 of 12,323.

## How it is held

- `tests/engine/test_duration_restore.py`: every case that must move has a twin that must not. The oracle is the prior version's own CPM: where only durations changed, undoing them IS the prior version (300 random pairs, to the minute).
- 60 deliberate breaks of the rule and its two call sites: 59 red by name; the last changes no result (it only keeps a negative figure out of the model).
- The strict xfail marker of A0923-CPM-010 is off, and that test passes.

## Deliberately NOT done

- **The solver places a started activity with nothing recorded as left at actual start + duration**, before its Stop (Hard_File_updated4, UIDs 302 and 385). The effect is a difference and is right; the two dates behind it carry that gap. A solver change of its own.
- **Activities below 100 % whose file leaves the remaining duration out** (the converter drops a zero): in the four cases above, two rows are off by 24 and 43 minutes and two "all changes together" figures by 2 and 8 days. Each of the four holds such an activity. In the operator's files three activities have this shape, all in Hard_File_updated4.
- **A move inside the project's non-working time** (Saturday 04:15 to 05:48, UID 188) reads 0: effects are working minutes of the project's calendar.
- **3 working days turned into 1 elapsed day** are the same 1,440 minutes and get no row. Stress item S8.
- **A cut of the remaining duration alone,** with the total unchanged, is not a duration change to this table.
- Not checked in Acumen Fuse, which has no such figure. No real Primavera file was at hand; the shape (remaining, no Stop) is tested by hand.
