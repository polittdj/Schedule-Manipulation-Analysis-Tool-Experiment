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
- 23:27-23:30 RED FIRST for the population's deck tests, on the PRISTINE tree. No layout draws a deck, so the "state
  where the claims are false" is: scratch tree `build23/S0c/tree_gates` = pristine `src` (git archive 88fd0cf8) + this
  stage's instruments with ALL EIGHT skip lines deleted (`probes/mk_tree.sh tree_gates --gates-open`; the module still
  passes `ruff format --check` and `ruff check` with the lines gone), under `probes/s0c_shim.py` - a SCRATCH-ONLY
  stand-in for the two deck seams: the page's "deck" is the ONE slide 2.2 lays out, dressed as a one-slide deck
  (11 x 17: laid out under S0a's 13-global patch). `cd tree_gates && PYTHONPATH=$PWD/src:<probes> python -m pytest
  tests/reports/test_onepager_deck.py -p s0c_shim -q` (default sample: 58 Timeline + 49 Compare cases, both pages):
  **84 failed, 537 passed in 47.2 s** (`out/gates_open_shim_v1.log`). Red BY NAME, per gate:
  | gate | red tests (ids) | what named 2.2 |
  |---|---|---|
  | s2b / s2c | `..._has_a_fault_its_planner_owes` 17 ids | `row_missing`, `rows_too_close`, `text_under_floor[label]` at both pages and both kinds; `[badge]` (Compare); `off_slide` (the 500-W swimlane's legend chip at 2.0 pt: x 121..1017); `text_on_text` (11 x 17) |
  | | `..._whole_stacks_is_the_deck_the_contracts_arithmetic_gives` 11 of 12 ids | 40 rows: one slide, not two; ... (the 12th, 40 rows on 11 x 17, PASSES: 2.2's fill at 10.03 pt IS the 2.3 slide) |
  | | `..._decks_of_several_slides_and_swimlanes_split...` 4, `..._says_what_the_other_page_would_take` 2, `..._count_..._is_minimal_over_the_ladder` 2, `test_the_planners_ladder_is_the_contracts` 1, `..._one_character_past_a_limit_is_refused_by_name` 4 | no deck spills; no `LABEL_LADDER`; 2.2 TAKES a 501-character swimlane name and a 1,001-character item / risk name |
  | s2d | `..._its_names_or_its_legend_owe` 7 ids; `..._two_line_names_and_a_legend_entry_that_must_wrap` 2 | `legend_chip_missing`, `text_under_floor[lane-name]` |
  | s2e | `..._decks_that_owe_every_mark` 4 (the family's 36 ids are green on one-slide decks: nothing is owed - the "judged something" test is what is red) | no deck of 3 list slides |
  | s2f | `..._no_slide_can_hold_is_two_stubs...` 3 (the family's 40 ids green: 2.2 draws every link whole on its one slide) | no stub |
  | s2g | `..._a_year_without_its_label` 4; `..._labels_every_year_where_they_fit...` 5 | `year_label_missing` |
  | s2h | `..._its_change_log_owes` 8; `..._overflows_ends_the_deck...` 2 | `change_missing`, `counts_not_once`, `change_not_shown`, `text_under_floor[summary]` |
  | s2i | `..._under_seven_points` 4; `..._has_a_fault_of_any_kind` 4 | tier B on every deck |
  HOLE FOUND BY THIS RUN: `test_the_count_is_minimal_with_every_rule_switched_on` (S2i) PASSED - with no deck that
  paginates it swept nothing. It now asserts it had something to sweep, as the S2b / S2c sweep already did.
- 23:30-23:33 STEP 7 - THE ONE-TIME MEASUREMENT: today's one-slide layouts wrapped as one-slide decks, EVERY case
  (648 + 47), through this stage's own adapter and bookkeeping (`probes/measure_decks.py <tree> <page>`; pristine src;
  16:9 in 65.5 s, mean build 0.086 s, slowest 1.22 s `timeline-107`). Decks NAMED / faults, per stage's family:
  | family: name | first 648 - Timeline | first 648 - Compare | appended - Timeline (28) | appended - Compare (19) |
  |---|---|---|---|---|
  | planner: `row_missing` | 18 / 344 | 18 / 337 | 7 / 194 | 2 / 91 |
  | planner: `rows_too_close` | 50 / 653 | 73 / 931 | 20 / 69 | 7 / 32 |
  | planner: `text_under_floor[label]` | 120 / 8,027 | 149 / 9,174 | 24 / 1,789 | 14 / 1,239 |
  | planner: `text_under_floor[badge]` | 0 | 147 / 948 | 0 | 2 / 52 |
  | planner: `off_slide` | 0 | 0 | 1 / 1 | 1 / 1 |
  | S2d: `legend_chip_missing` | 19 / 618 | 21 / 641 | 3 / 115 | 1 / 38 |
  | S2d: `text_under_floor[lane-name]` | 141 / 1,856 | 154 / 2,083 | 22 / 234 | 11 / 107 |
  | S2g: `year_label_missing` | 3 / 3 | 5 / 5 | 3 / 3 | 2 / 2 |
  | S2h: `change_missing` | - | 322 / 6,150 | - | 18 / 1,301 |
  | S2h: `change_not_shown` | - | 324 / 3,454 | - | 19 / 162 |
  | S2h: `counts_not_once` | - | 324 / 2,672 | - | 19 / 97 |
  | S2h: `text_under_floor[summary]` | - | 324 / 14,598 | - | 19 / 1,291 |
  | S2i: `text_under_floor[tier B]` | 324 / 11,196 | 324 / 13,280 | 28 / 868 | 19 / 702 |
  | a fault of any kind | 324 of 324 | 324 of 324 | 28 of 28 | 19 of 19 |
  **Rows missing on the first 648: 36 decks (18 + 18), 682 = 344 Timeline rows + 335 Compare rows + 3 Compare risks -
  the attack's "36 slides, 682 rows" and S0b's count, reproduced through MY adapter.** Every other number of the first
  648 equals S0b's (labels 269, tags 147 / 948, names 295, chips 40 decks / 1,259, years 8, change lines 324, every
  text 648 of 648, `rows_too_close` 123 decks / 1,584). No deck rule of S2e or S2f names a ONE-slide deck (no mark is
  owed; 2.2 draws its links whole) - those two families are seen red on the hand-built twins and by their
  known-answer tests. The appended 47 add: rows missing on 9 more decks (285 rows).
  The same on 11 x 17 UNDER S0a's 13-GLOBAL PATCH (a stand-in, not the product; 45.2 s): first 648 - rows missing on
  **0** decks; labels under 7 pt on 72 + 87 = **159** decks (the contract's D6: "36 -> 0", "269 -> 159" - both
  reproduced); names under 7 pt 242; `rows_too_close` 36 decks. Appended: rows missing on 2 decks (stack-200 x 2).
- 23:34 IS THE POPULATION THE SAME ON EVERY SUPPORTED PYTHON? (CI runs 3.11 and 3.13; the new frozen pin and the
  appended generator would be red there if a stream differed.) `probes/py_versions_digest.py <repo>` - the generator's
  inputs with only the product's WEB modules stubbed (the other interpreters have no fastapi; the layout modules are
  std-lib only and real): **3.11.18, 3.12.3 and 3.13.18 give the same three digests** - the 612 first cases that are
  not template cases `648d03c8f4ff...`, the 47 appended `1ff9ff94fb56...`, the 4 refused `b75213a28764...`.
  NOT checked there: the 36 template cases (their rows are the product's `TEMPLATE_ROWS`, behind the fastapi import).
- 23:33-23:38 MUTATION RUN v1 of the population's own tests (`probes/mutants.py <scratch tree> <repo>`: ONE mutation
  at a time on a scratch copy, one pytest process each; `out/mutants_v1.txt`): **62 mutants, 59 red by test name,
  3 holes** - closed, none by loosening:
  1. "a named link made to the wrong row": the mutant died in a FIXTURE (the action refused a self-link), not in the
     links test -> the links test now checks, by NAME, that each named link joins the two rows the case names (the
     session's record carries both ends' labels), and a new test proves a refused named link stops the session
     (`test_a_named_link_the_action_refuses_is_never_passed_over`).
  2. "the removed rows are not asked for": my expectation test had picked a Compare case with NO removed row (its
     `removed == 0` assertion was vacuous) -> it now takes a case with two or more.
  3. "every break is a split": the clean hand-built deck's one break IS a split -> a deck of three whole swimlanes
     (0 splits), a wrapped chip, a bare year and an unstated `other_page` are now read off twins too.
