# JOIN-v-r2 RETURN (A177): PASS on everything that ran. No defects. Several items are UNVERIFIED (listed below); the run was stopped.
I never edited wt/G2: its content md5 was 295ee255 at the start. The scratch folder is $B/scratch/JOIN-v-r2/, holding head, join, pre and mut/ (copies) and probes/. Every import path was printed.

## DEFECTS
None.

## Nits
1. The schedule test prints "schedule : 64 decks" as one total. It does not split it into d2b 33 and schedule 31; my own probe printed those per-family totals.
2. In the deck test, the timeline window reaches 9 of the 10 windowed d2b timelines without being checked. MJ6, which drops the timeline window, is red only on t3, with task_unknown 1256.

## LENS J
- **R-1.**
  - schedule_cases() has 33 cases and the d2b family has 33, with the same idents in the same order. Family totals: population 648, d2b 33, deck23 49, schedule 31.
  - Pre-join gives "AttributeError: 'ScheduleCase' object has no attribute 'files'", "1 failed".
  - The d2b wiring reads the files the way build_schedule does.
  - No d2b case yields an advisory, so none is excused (the ledger census pins d2b's 31 fits).
- **R-13 OD-1.**
  - The producers are onepager.py, f"{i.lane} · {i.name} (…", and onepager_compare.py, f"{r.lane} · {r.name} — {r.status} (…". _names_row matches both.
  - My twin, Pile / Sheet Pile, is clean on the joined tree. It is RED 4 under the pre-join oracle and RED 2 under substring-with-matching.
- **R-13 OD-2.** The greedy mutant is red by name (test_d14_matches_namesakes…).
- **R-12.**
  - The pre-join words file gives "1 failed, 110 passed"; the joined tree gives 111 passed.
  - These names exist in the code: _timeline.draw, _compare, _compare.draw, _compare.scene, slides_note. The old names are gone.
- **Earlier survivors.**
  - m13: compare 252/324, deck23 2/49, schedule 4/64.
  - MB: compare 221/324, deck23 2/49, schedule 4/64.
- **Red before green.** The joined tree's rules file on the pre-join code gives 9 FAILED by name.

## LENS B
I made 10 mutants of my own, and every one went red by name:
- Rules-file mutants: MJ1prejoin 4, MJ2 2, MJ3 1, MJ4 1, MJ5 1, MJ8 2.
- Deck-test mutants: MJ6, MJ9 (task_unknown 8) and MJ7 (slide_pair 20).

The test diffs remove no assertion. The only skips removed are the six "deleted by Pa" lines.

## LENS A (partial)
- **Joined dump:**
  - 597 decks fit one page and 164 need two or more.
  - 592 one-page decks are byte-equal to the old seam, 526 of them from the population. The five AT_THE_FLOOR cases are each drawn at [5.0].
  - Each deck uses one label size and one column. No unit is drawn twice.
  - "(continued)" appears only in lanes/name, lanes/lines and legend/label.
- **The K sentence, one of each:**
  - list: "every row of the list"
  - schedule: "every flagged task"
  - pair of schedules: "every compared task"
- **HEAD probe** (FLOORS and EMERGENCY set to (7.0, 5.0), chips kept): interrupted. The last printed line: 150 timeline-150-many-lanes 43 {'old_seam_equal': 151, ('one_page', True): 125, ('one_page', False): 26, ('K_agree', True): 26} Counter({'unmapped': 0})
- **LAW 1:**
  - 267 deck pages were painted to PPTX and PDF, and 64 x 3 action exports were scanned. There were 0 hits.
  - The marks are escaped, and no <b> element appears.
  - The teeth work: a planted sentinel is caught in PPTX and PDF, on both Timeline and Compare.

## MUST-HOLD (wt)
| Test file | Result |
|---|---|
| deck | 48 passed, 0 skipped |
| rules | 34 passed |
| page_space | 203 passed |
| progress_oracle | 34 passed |
| exports | 167 passed |
| painters | 100 passed |
| words | 111 passed |
| record_2_2 | 22 passed |

## UNVERIFIED (not run)
- The HEAD K and one-page probe over the full population (it agreed on the 14-case trial with BAD 0; the interrupted full run had not printed its result).
- The mixed-pair sentence.
- The R-9 time.
- test_onepager_deck_layout.
- The gate (ruff, format, mypy, bandit).
- The Python 3.10 probe.
- The pyz lockstep (REBUILD NEEDED is expected).
