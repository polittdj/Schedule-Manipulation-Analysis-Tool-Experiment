# ADR-0596 — Six small false statements

**Status:** Accepted · **Date:** 2026-12-27 · **Branch:** `claude/stress-s11-small-false-verdicts` · **Ships:** v1.0.340 · **Amends:** ADR-0130 (added constraints), ADR-0176 (booking edits), ADR-0182 (the census) · **Closes:** stress item S11 · **Operator:** David Politte

## Decision

| | Was said | Is said now |
|---|---|---|
| a | A finish-no-later-than date a year away "is holding the date" of an activity on the critical path | Only one with no working time left before it, counted on the activity's own calendar. A must date always is |
| b | A start that the link's own lead allows is "out of sequence" | It is in sequence. The lead is counted in the crew's working time, against a finish that is never before the data date |
| c | Inactive work is in the work-to-go census | It is not |
| d | PASS on a population of nobody | N/A, in the schedule-quality checks and in the scorecard's out-of-sequence row |
| e | "600 % of the elapsed schedule" since the last finish | At most 100 % |
| f | A renamed resource is one crew taken off and another put on | No booking was edited. The rename is told as a rename, LOW |

## Why f reads the bookings twice

Fuse matches resources by name, and a file whose resource ids were dealt out anew can be matched in no other way. A renamed crew keeps its id. Both readings are made, and the one that leaves fewer bookings changed is taken, the name's on a tie, so that the Fuse parity rows stay exact. The ids are trusted only while no name that both files know sits under another id, and no id went from a crew to a material.

## What was attacked, and what fell

| Premise | Result |
|---|---|
| Solve again without the constraint, and tell only one that moves something | FELL here: it silenced a must date that freezes an activity where it already is, which an older guard rightly demands |
| Measure leads on the project calendar | FELL to the independent tester: two crews on a weekend are 47 hours apart and on that calendar at the same minute |
| A forecast finish can be trusted | FELL to it too: a forecast left behind the data date allowed every start |
| Fewer changed bookings are always the truer reading | FELL to it too: in a rebuilt file, two crews that changed places read "No booking was edited" |

## How it is held

`tests/engine/test_small_false_verdicts.py`: each of the six with its twin, so that none is "fixed" by falling silent. On the operator's files one verdict moves: 629 → 630 of the Large Test File used its lead of two days to the day and is no longer out of sequence.

## Deliberately NOT done

- Names handed on from crew to crew (A becomes B, B becomes C) cannot be told from crews that changed places, and are told as edits.
- A lead in ELAPSED days is stored by the importer as if it were working time, so three times as much of it is allowed for. No file of the operator's has one.
- A no-later-than date exactly on the finish of an activity that is late against an older deadline is still named, because it does hold the date.
