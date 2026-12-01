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
- 22:53-23:00 EXPLORED on the pristine tree (probes `exp1.py`, `exp2.py`, scratch only) before designing a case:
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
- 23:00-23:05 `tests/reports/page_space_population.py`: 8 lines of the pre-stage file changed (2 imports, the body of
  `expect()`), nothing else above the new section (`git diff HEAD | grep '^-'`). Added: `Case.link_pairs` (defaulted,
  last); `_add_link_pairs` (each named link must be TAKEN by the action); `expect()` now fills `risks` and `links`
  (`asked_rows` / `asked_title` / `asked_risks` / `asked_links`); and the APPENDED section under the seed "ADR-0546":
  47 cases (28 Timeline, 19 Compare) in nine families, 4 lists the intake must refuse (`refused_cases`), `deck_cases`
  (the default sample), `deck_expect`, `build_deck` (THE adapter) and `deck` (cached per case and page).
  `exp3.py`: all 47 go through the real intake and the 2.2 seam in 8.4 s.
- 23:06 S0a's population tests on the changed module (`pytest tests/reports/test_onepager_page_space.py -k population`):
  75 passed, 72 skipped (the S1b line), 59.5 s - with risks AND links now expected, 0 faults on 648 pristine slides.
- 23:08-23:12 STEP 2 - THE FIRST 648 CASES LAY OUT TO THE SAME DIGESTS (the proof, and its red control):
  | run (`python build23/S0c/probes/digest_pop.py <tree> <population file> <out.json> [ident=...]`) | result |
  |---|---|
  | BEFORE - pristine copy, 2.2's population module | 648 cases, 53.3 s |
  | BEFORE - working tree (src = 88fd0cf8), the module as S0a left it | 648 cases, 55.0 s - byte-equal to the row above |
  | AFTER - working tree, the module of this stage | 648 cases, 53.5 s |
  | `python build23/S0c/probes/digest_cmp.py digest_before.json digest_after_v1.json` | **layouts: 648 of 648 equal, 0 differ** - exit 0 |
  | RED CONTROL - the same, `ident=compare-197-capacity+risks+long-files` (its first row renamed in memory) | **layouts: 647 of 648 equal, 1 differ ['compare-197-capacity+risks+long-files']** - exit 1 |
  (My first red control named an ident that does not exist and would have perturbed nothing: the probe now refuses
  an unknown ident - `assert perturb in {idents}`. A control that cannot go red is not one.)
  The INPUTS too, by the rule the new test pins (`build23/S0c/probes/inputs_digest.py <tree> <population file>`):
  `c42d7b04b671...` and the profile table `676c6395d168...` from ALL THREE module files - 2.2's
  (`pristine23/tests/reports/page_space_population.py`), S0a's (`git show ed7420fc:...`) and this stage's. The pin in
  `test_the_first_648_cases_have_not_moved_and_the_new_ones_are_appended` is therefore a value DERIVED on 2.2's module.
- 23:12-23:20 the population's tests in `tests/reports/test_onepager_page_space.py` (481 lines added, none removed):
  the frozen pin; "an expectation carries every risk and every link" (189 risks in 54 cases; 150..173 links in 50..60
  cases - the action refuses a duplicate and a loop); the teeth on REAL slides (a risk / a link taken off a population
  slide is `risk_missing` / `link_missing`, and with the pre-2.3 expectation the same broken slide has NO fault); and
  one proof per appended family that it reaches what it was added for (below).
  TWO OF MY OWN ASSUMPTIONS FELL on the first run (2 failed, 56 passed): no Compare case of the first 324 has BOTH
  risks and links (the teeth test now takes a case for each); and the two 120-character file names are NOT wider than
  the header in the exporters' Helvetica (864.9 pt against 930) - only in LODESTAR's mono (1,012 pt): "fits" is
  "fits in EVERY face", so the claim is made of the mono face, and of the 16:9 page only (on 11 x 17 the two names
  alone fit a 1,194-pt header).
- 23:15-23:27 THE POPULATION'S DECK TESTS in `tests/reports/test_onepager_deck.py` (second half of the module; S0b's
  half untouched but for ONE test: `test_the_planners_ladder_is_the_contracts` lost its own skip line and now takes
  the S2b gate, so that S2b deletes exactly ONE line). What is there:
  * `OWES` / `owed_as(fault, log slides, kind) -> (stage, name)`: every fault either oracle can name on a deck is owed
    by exactly ONE layout stage (S0b's table, the lead's grouping): planner kinds by S2b on a Timeline deck and S2c on
    a Compare deck; `text_under_floor` split by ROLE, `field_missing` and `slide_tag_wrong` by WHERE; any fault on a
    change-log slide is S2h's. A census test fails BY NAME on a kind nobody was given.
  * EIGHT gates - module fixtures `s2b` .. `s2i`, each ONE physical line `pytest.skip("LODESTAR 2.3: deleted by S2x
    when ...")` - and under each ONE parametrised family ("no deck of the population has a fault <stage> owes",
    kind x page x name) plus that stage's known answers and its "judged something" test.
  * known answers written from the contract's arithmetic (`_next_fit`, `_known`): checked TODAY against the contract's
    own examples (39 rows one slide; 40 -> 20 + 20 at 13.5 pt; 150 -> 39, 39, 39, 33 at 7.0; 63 on 11 x 17) and against
    S0b's small planner for all 15 ladder sizes.
  * ruling 10: `other_page_faults` (kind `other_page_wrong`) with 15 hand-written twins (3 clean, 12 red by place).
  * `test_each_layout_stage_has_one_skip_line_and_deleting_it_leaves_a_module_that_compiles`.
  First runs: 3 of MY hand expectations were wrong and the code right (a twin I took for a Compare deck is a
  Timeline's - its planner is S2b; the clean deck has 2 two-line names and 1 year band, not 1 and 2).
