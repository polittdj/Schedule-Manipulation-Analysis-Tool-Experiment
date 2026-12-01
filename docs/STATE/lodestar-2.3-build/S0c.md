# LODESTAR 2.3 — stage S0c (population) — working notes

Role O (the instruments' author). Files owned: `tests/reports/page_space_population.py`
(append only), `tests/reports/test_onepager_deck.py`, `tests/reports/test_onepager_page_space.py`.
No file under `src/` is edited by this stage.

- Start: Tue Dec  1 22:44:08 UTC 2026 (`date -u`).
- Branch `claude/lodestar-app-updates-q4xos3`, HEAD at start `ed7420fc` (S0b's last commit).
- Earlier attempt at THIS stage: none (`git log --oneline --grep "LODESTAR 2.3 S0c"` empty;
  no `build23/S0c.md` in the scratchpad before this file).

## Log (appended as each result lands)

- 22:44–22:58 READ (QC-2): the WHOLE contract draft (1,196 lines: the operator's ask and rulings, D1–D10, A1–A12 as
  amended, the rulings the lead owes, the field table, the seams, the kill map, the stage plan, RULINGS, "Names fixed by
  the lead", "The lead's changes to the stage plan", "Field contract (S0b)"); S0a's hand-over (998 lines) and S0b's
  (1,116 lines) — scratch copies `cmp`-equal to the committed ones; `tests/reports/page_space_population.py` (519
  lines) and `tests/reports/deck_oracle.py` (1,470 lines) in full.
- 22:58 NEW SINCE I STARTED: the lead committed `353903b0` (rulings 9-14) at 22:44:58Z. Read. What binds THIS stage:
  ruling 10 (`Deck.other_page` IS judged, kind `other_page_wrong`; "the adapter builds both pages") - mine, in the
  population's deck tests; rulings 9, 11, 12, 13 are rules of the two ORACLE files, which my row does not own
  (-> OPEN FOR THE LEAD: S0-fix's). Ruling 14 accepts S0b's names and readings.
- 22:51-22:53 BASELINE DIGESTS, before any edit of mine (`build23/S0c/probes/digest_pop.py`; per case sha256 of
  `repr(case)` and of the layout's JSON through the real intake and the 2.2 seam):
  * pristine copy (`git archive 88fd0cf8`), its own 2.2 population module: 648 cases in 53.3 s -> whole `ff8ddb948f588a41`
  * the working tree (src `git diff 88fd0cf8 HEAD -- src/` EMPTY = pristine), the population module as S0a left it
    (`git show HEAD:tests/reports/page_space_population.py`, sha256 `0b435e1b...`): 648 in 55.0 s -> `ff8ddb948f588a41`
  The two digest files are BYTE-EQUAL (`cmp`), 648 distinct layout digests.
- 22:53-23:05 EXPLORED on the pristine tree (probes `exp1.py`, `exp2.py`, scratch only) before designing a case:
  * ONE swimlane of N whole-span bars is N rows in 2.2 (39 -> 39 rows, row pitch 10.68, label 6.41; 40 -> 10.41 / 6.25;
    150 -> 115 drawn + 35 left off). Lanes zone 75.0..496.5 = 421.5 pt: (421.5 - 5) / 10.5 = 39.67 -> 39 rows at the
    floor pair, the contract's number; an 11 x 17 page is 252 pt taller -> (673.5 - 5) / 10.5 = 63.67 -> 63.
  * rows inside a swimlane are NOT in sheet order (packed by date): "ends a 39-row slide would separate" is only
    provable ACROSS swimlanes - the stacks of the swimlanes strictly between the two ends.
  * a year label needs 20.0 pt (7 pt mono, 0.8 tracking). 40 years: Timeline bands 20.8 pt (every label fits; 2.2 leaves
    one EDGE band bare), Compare bands 17.7 pt (a MIDDLE band narrower than its label - 2.2 labels NONE of the 40);
    60 and 90 years: none labelled on either page kind. On 11 x 17 a 40-year Compare has 24.3-pt bands (all fit).
  * the widest LETTER of every face a name or label is set in is "W" (0.891-0.949 em); "%" and "@" are wider, not letters.
  * 2.2's intake TAKES a 500- and a 501-character swimlane name and a 1,000- / 1,001-character item name (no limit).
  * `linkable_items` / `linkable_rows` give each row's SHEET row (index + 2): a named link finds its ends by it.
- 23:05-23:20 `tests/reports/page_space_population.py`: 8 lines of the pre-stage file changed (2 imports, the body of
  `expect()`), nothing else above the new section (`git diff HEAD | grep '^-'`). Added: `Case.link_pairs` (defaulted,
  last); `_add_link_pairs` (each named link must be TAKEN by the action); `expect()` now fills `risks` and `links`
  (`asked_rows` / `asked_title` / `asked_risks` / `asked_links`); and the APPENDED section under the seed "ADR-0546":
  47 cases (28 Timeline, 19 Compare) in nine families, 4 lists the intake must refuse (`refused_cases`), `deck_cases`
  (the default sample), `deck_expect`, `build_deck` (THE adapter) and `deck` (cached per case and page).
  `exp3.py`: all 47 go through the real intake and the 2.2 seam in 8.4 s.
- 23:21 S0a's population tests on the changed module (`pytest tests/reports/test_onepager_page_space.py -k population`):
  75 passed, 72 skipped (the S1b line), 59.5 s - with risks AND links now expected, 0 faults on 648 pristine slides.
