# LODESTAR 2.3 — stage S0c (population) — working notes

Role O (the instruments' author). Files owned: `tests/reports/page_space_population.py`
(append only), `tests/reports/test_onepager_deck.py`, `tests/reports/test_onepager_page_space.py`.
No file under `src/` is edited by this stage.

- Start: Tue Dec  1 22:44:08 UTC 2026 (`date -u`).
- Branch `claude/lodestar-app-updates-q4xos3`, HEAD at start `ed7420fc` (S0b's last commit).
- Earlier attempt at THIS stage: none (`git log --oneline --grep "LODESTAR 2.3 S0c"` empty;
  no `build23/S0c.md` in the scratchpad before this file).
- End: Wed Dec  2 00:58 UTC 2026. STATUS: done. The last commit that changes an instrument is `47915385`; this
  file is committed after it. Commits of the stage: `d3294641`, `66f2735d`, `ad707064`, `b8c813fa`, `7d539b09`,
  `1099c283`, `ff5f9cec`, `a969cb82`, `0a8f969c` (these notes, first), `47915385`, `b415b095`, `8649c2b3` and
  `07288ea1` (notes) and the one that carries these notes as they stand.
- READ FIRST: the HAND-OVER (the eight skip lines; WHO OWES WHAT), DISPUTE 1 and OPEN FOR THE LEAD.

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
- 23:40-23:42 the shim run REPEATED on the changed files (`out/gates_open_shim_v2.log`): **86 failed, 536 passed in
  49.9 s** - the 84 of before and the two S2i sweeps, now red by "nothing to sweep". Every failure is an
  `AssertionError` of a test's own claim but one (`AttributeError`: `onepager` has no `LABEL_LADDER` - the ladder
  test's point); no `KeyError` / `TypeError` of my own code under a deck. And the family reds ARE the families'
  assertion: with `assert not hits` deleted from `_none` on that scratch tree the same 356 family ids give
  `40 failed, 316 passed` -> `356 passed`.
- 23:44-23:47 FOUR CHANGES after re-reading my own tests for what a LATER stage could break without being wrong
  (a builder cannot edit them): (1) a case whose deck cannot be built - the seam raises, the intake refuses an
  at-limit list after S2b lowers a limit - is ONE named fault of its planner (`deck not built`, `judge_case`), not an
  exception that costs every family its verdict (`test_a_case_whose_deck_cannot_be_built_...`); (2) the appended
  cases' one-slide layouts are laid out when a proof asks for one, not all in one fixture; (3) the capacity proof
  asserts the six capacities (39 / 38 / 35, 63 / 62 / 59) from the slide's own zone, no longer the zone's 421.5 pt
  itself (the raise may move it by a point); (4) the risks-and-links tally no longer re-asserts S0a's invariant.
- 23:47-23:51 **MUTATION RUN v3, on the committed files** (the last is v5, below) (`1099c283`: population `52d7cee8`, deck tests
  `eea2fe68`, page-space tests `fbaa6308`; `out/mutants_v3.txt`): **68 mutants, 68 RED by a test's name, 0 holes,
  0 that did not land** (257 s). What they are: the expectation without risks / links / the removed rows / the change
  log / the counts; a named link never made, made to the wrong row, refused in silence; each appended family
  weakened ONE way (a stack one row short or not sharing a day; one-line names; two rows in a "one-row" swimlane;
  the far row 100 days out; 30 years for 40; 35 rows between a link's ends; a log with no change; a control that
  changed everything; 119- and 499- and 999-character names; a refused list AT its limit or naming the cell above);
  the first 648 moved (a word, a profile); the sample (everything / without the appended); the adapter (page not
  set, only when not the default, both pages set, the other page's seam, the one-slide seam, another data date,
  called twice, not cached, cached by case alone); `owed_as` (six routes), `OWES` (a kind moved, a kind owed by
  nobody); `other_page_faults` (four branches); the known-answer arithmetic (four); `deck_facts` (five);
  `judge_deck` / `judge_case`.
- 23:52-00:01 THE BROWSER MODULES that judge with `pop.expect` (it now states risks and links), on `1099c283`, one
  browser at a time through `browser_chrome.chrome_kwargs()`: `tests/lodestar/test_lodestar_glyph_table_browser.py`
  19 passed (58.0 s), `tests/lodestar/test_lodestar_page_space_browser.py` 31 passed (220.2 s),
  `tests/web/test_onepager_page_space_browser.py` 26 passed, 1 warning (223.6 s). Their subjects carry 0 risks and
  0 links, so the fuller expectation asks nothing new of them. NOT re-run after `1099c283`: every later change to
  the population module is inside the appended section (`git diff 1099c283 HEAD -- tests/reports/page_space_population.py`:
  `YEARS_THAT_FIT`, the `years_case` helper, two cases added last), which those modules do not read.
- 23:55-00:05 A REAL 2.2 DEFECT CLASS THE FIRST 648 NEVER REACH, found while re-reading the shim run's planner
  family (`text_on_text` on an 11 x 17 stand-in, 57 faults on `years-60`): LODESTAR 2.2 writes a year in every band
  WIDER THAN 18 pt (`reports/onepager.py:1428` `YEAR_MIN_BAND`, `:2616`), and a year label is 20 pt wide (7-pt mono,
  0.8 tracking: `year_label_half`). A band of 18 to 20 pt therefore carries a label wider than itself and every
  neighbouring pair of year labels is named `text_on_text` by the page oracle. Re-measured on the pristine src
  (`probes/years_probe.py <tree> 34 48`, `out/years_probe.log`; the recipe of the population's own `years_case`):
  | 16:9 slide | span | middle year bands | years labelled | `text_on_text` (year on year) |
  |---|---|---|---|---|
  | Timeline | 34 to 41 years | 24.5 to 20.3 pt | all but the data date's | 0 |
  | Timeline | **42 to 46 years** | **19.85 to 18.08 pt** | all but the data date's | **39, 40, 41, 42, 43** |
  | Timeline | 47 years and more | 17.7 pt and less | NONE | 0 |
  | Compare | 34, 35 years | 20.8, 20.2 pt | all but the data date's and the 1.8-pt edge band | 0 |
  | Compare | **36 to 39 years** | **19.69 to 18.13 pt** | the same | **33, 34, 35, 36** |
  | Compare | 40 years and more | 17.7 pt and less | NONE | 0 |
  What overlaps is the labels' ADVANCE boxes (by 0.15 to 1.9 pt - the oracle's measure); that the INK touches is
  UNVERIFIED (no render made here). The contract's own example, 40 years, sits just outside the class on both page
  kinds (Timeline 20.8 pt: every label fits; Compare 17.7 pt: none is written). TWO CASES ADDED LAST so that the
  population reaches it on a 16:9 slide: `timeline-A28-years-44` (bands 18.9 pt) and `compare-A19-years-38`
  (18.6 pt) - no earlier ident moves. `pop.YEARS_THAT_FIT` now states, per years case, the pages on which every
  band holds its label; the page-space proof measures each entry on the bands.
  WHO OWES IT: a fault between two YEAR labels is cured by ruling 6's tier (every k-th year), which is S2g's - so
  `owed_as` now routes the four text kinds (`off_slide`, `text_on_text`, `today_line_on_text`, `marker_on_text`) by
  the ROLE of the texts the fault names: year labels alone -> S2g (`text_on_text[year]`), a legend entry alone ->
  S2d (`off_slide[legend]`: 2.2 draws the 500-W swimlane's chip at 2.0 pt from x 121 to 1017, off a 16:9 slide;
  the wrap that cures it is S2d's). Everything else stays the planner's. Two twins, four census checks, four
  mutants. And `test_a_list_of_whole_stacks_...` (S2b's known answers) no longer reads `deck_marks` (S2e's field).
  The shim run on those files (`out/gates_open_shim_v3.log`): 90 failed, 573 passed in 52.6 s; the planner family
  is red by `row_missing`, `rows_too_close`, `text_under_floor[label]` and `[badge]` ONLY (14 ids). Both
  population modules today: 517 passed, 508 skipped in 84.7 s. Committed `ff5f9cec`.
- 00:05-00:10 MUTATION RUN v4 on `ff5f9cec` (`out/mutants_v4.txt`): 72 mutants, 72 red by a test's name, 0 holes, 0
  that did not land (290 s).
- 00:10-00:13 STEP 7 REPEATED ON THE FINAL POPULATION (648 + 49; `out/measure_16x9_final.log`, 69.8 s;
  `out/measure_11x17_final.log`, 50.0 s). The first-648 columns are IDENTICAL to the table above; the appended
  columns of that table were of 47 cases. Final, 16:9 (decks named / faults):
  | family: name | first 648 - Timeline | first 648 - Compare | appended - Timeline (29) | appended - Compare (20) |
  |---|---|---|---|---|
  | planner: `row_missing` | 18 / 344 | 18 / 337 | 7 / 194 | 2 / 91 |
  | planner: `rows_too_close` | 50 / 653 | 73 / 931 | 20 / 69 | 7 / 32 |
  | planner: `text_under_floor[label]` | 120 / 8,027 | 149 / 9,174 | 24 / 1,789 | 14 / 1,239 |
  | planner: `text_under_floor[badge]` | 0 | 147 / 948 | 0 | 2 / 52 |
  | S2d: `legend_chip_missing` | 19 / 618 | 21 / 641 | 3 / 115 | 1 / 38 |
  | S2d: `off_slide[legend]` | 0 | 0 | 1 / 1 | 1 / 1 |
  | S2d: `text_under_floor[lane-name]` | 141 / 1,856 | 154 / 2,083 | 22 / 234 | 11 / 107 |
  | S2g: `text_on_text[year]` | 0 | 0 | 1 / 41 | 1 / 35 |
  | S2g: `year_label_missing` | 3 / 3 | 5 / 5 | 4 / 4 | 3 / 3 |
  | S2h: `change_missing` | - | 322 / 6,150 | - | 19 / 1,316 |
  | S2h: `change_not_shown` | - | 324 / 3,454 | - | 20 / 165 |
  | S2h: `counts_not_once` | - | 324 / 2,672 | - | 20 / 100 |
  | S2h: `text_under_floor[summary]` | - | 324 / 14,598 | - | 20 / 1,328 |
  | S2i: `text_under_floor[tier B]` | 324 / 11,196 | 324 / 13,280 | 29 / 876 | 20 / 715 |
  | a fault of any kind | 324 of 324 | 324 of 324 | 29 of 29 | 20 of 20 |
  THE 682, EXACTLY: 36 decks (18 + 18) are named `row_missing`, by 681 faults (344 + 337) for 682 missing drawings
  = 344 Timeline rows + 335 Compare rows + 3 Compare risks: ONE fault (`compare-312-...`, the row 'Fabrication')
  is "asked for 2 time(s) and drawn 0" - checked by listing every fault whose asked - drawn is not 1.
  11 x 17 under S0a's patch (a stand-in): first 648 - rows missing on 0 decks, labels under 7 pt on 72 + 87 = 159
  decks, names 112 + 130 = 242, `rows_too_close` 15 + 21 = 36; appended - rows missing on 2 decks (the two
  200-row stacks: 15 + 19 rows), `text_on_text[year]` on 1 (`years-60`, 57 faults: 18.3-pt bands there).
- 00:13 THE SAME ON EVERY SUPPORTED PYTHON, repeated for the final population (`probes/py_versions_digest.py`):
  3.11.18, 3.12.3 and 3.13.18 give the same three digests - first 612 `648d03c8f4ff...`, the 49 appended
  `7a6053a4dccb...`, the 4 refused `b75213a28764...`.
- 00:13-00:24 A CONFLICT BETWEEN TWO ORACLE RULES THAT THE YEARS CASES REACH (-> DISPUTE 1, OPEN FOR THE LEAD 1).
  Every years case has its data date in the middle of the scale. Where every band holds its label, the band the
  DATA-DATE MARKER stands in is 20 to 28 pt wide; a 20-pt label and the marker's 6-pt head with its 2-pt gap do not
  fit side by side in it. `probes/marker_band_probe.py <tree>` (`out/marker_band_probe.log`) takes the pristine
  layout, in memory, and tries EVERY place of that label inside its own band (0.25-pt steps):
  | case, page | the marker's band | label not drawn (2.2) | label drawn, any place in the band |
  |---|---|---|---|
  | `timeline-A20-years-40`, 16:9 (the shipped layout) | '2046', 20.8 pt | `year_label_missing` | 4 places: clean at 0 - `marker_on_text` and `today_line_on_text` at all 4 |
  | the same, 11 x 17 (stand-in) | 27.4 pt | `year_label_missing` | 30 places: clean at 0 |
  | `compare-A05-years-40`, 11 x 17 (stand-in) | '2046', 24.3 pt | `year_label_missing` | 18 places: clean at 0 |
  | `timeline-A28-years-44`, 11 x 17 (stand-in) | '2048', 25.0 pt | `year_label_missing` | 20 places: clean at 0 |
  | `compare-A19-years-38`, 11 x 17 (stand-in) | '2045', 25.5 pt | `year_label_missing` | 23 places: clean at 0 |
  The contract (D7 as amended) says "Every year is labelled. A label is centred in its band when the band holds
  it; an EDGE band lets it run OUTWARD ... keeping the marker's clearance" - and the attack's 8 undrawn years were
  ALL edge bands. It is silent on a MIDDLE band that holds its label but not beside the marker. By the product's
  own constants (`reports/onepager.py:1432`: head half 3, gap 2, edge 1; label half 10) a label stands clear of
  the marker inside its band only when 26 pt of the band lie on one side of the marker: never in a band of 20 to
  26 pt (a 16:9 Timeline of 32 to 41 years, a Compare of 28 to 35), by the day of the year in a band of 26 to
  52 pt (ARITHMETIC - measured here only on the five rows above and on the 34-to-41-year probe rows). As the
  two rules stand S2g cannot make those five decks clean by placing a label.
  WHAT I CHANGED IN MY OWN TEST, so that the conflict is judged in ONE place (the oracle's `year_label_missing`,
  in S2g's family test) and not twice: `test_a_long_time_scale_labels_every_year_...` (S2g's known answers) asked
  "no bare year" where the labels fit; it now asks "no bare year OTHER THAN the marker's band"
  (`deck_facts`: `bare years off the marker`, `_stands_in`). And its tier branch, which 2.2 passed by accident
  ("some bare" was satisfied by the marker's one bare band), is now "a third of the years bare at the very
  least, never all". Seen red on the pristine stand-in BY EACH OF ITS THREE LINES: `out/gates_open_shim_v4.log`
  (**89 failed, 574 passed in 49.6 s**; six of the seven years ids red on 16:9 - four by "never all" (60, 90,
  Compare 40 and 60: none labelled), two by "a third bare" (Timeline 44, Compare 38: all written on each other);
  the 40-year Timeline PASSES, as it should - 2.2 leaves bare only the marker's band) and, with the 16:9 page
  taken out of the loop (`-p s0c_only11`, `out/years_11x17_shim.log`: 5 failed, 2 passed), the fits line by
  Compare 38 and 40 (2.2 leaves the 2-pt edge band '2025' bare - D7's outward rule). 10 mutants added (4: the
  years table and the two added cases; 6: the new fact) and run with the 6 older years and facts mutants: 16 red
  by name (one older mutant had to be re-aimed - the line it anchored on had changed, and it said so: "DID NOT
  LAND"). Committed `a969cb82`.
- 00:24-00:30 **THE FINAL MUTATION RUN, on the committed files** (`a969cb82`: population `8989566a`, deck tests
  `e584822d`, page-space tests `877f5e2a`; `out/mutants_v5.txt`): **82 mutants, 82 RED by a test's name, 0 holes,
  0 that did not land** (317 s). The 68 of v3 and: `owed_as` by role (4), the years table and the two added cases
  (4), `deck_facts`' marker fact (6).
- 00:30-00:34 THE CLOSING RUNS on the same files, one pytest process at a time: the two population modules
  together **517 passed, 508 skipped in 80.0 s**; the four other report modules that import the population
  (`test_onepager_label_drop.py`, `_label_ghost.py`, `_painters.py`, `_painters_render.py`) 143 passed in 83.9 s;
  1,025 tests collected in the two modules (663 + 362). And who is owed DISPUTE 1, executed: on
  `timeline-A20-years-40` as 2.2 draws it S2g is owed `year_label_missing` (1) and S2b NOTHING; with the label
  drawn in the middle of its band S2g is owed `marker_on_text[year]` and `today_line_on_text[year]`.
- 00:36-00:39 STEP 2 RE-PROVEN ON THE FINAL MODULE (the proof at 23:08 was of this stage's first version of it):
  `python probes/digest_pop.py <repo> <repo>/tests/reports/page_space_population.py out/digest_after_final.json`
  (648 cases, 56.8 s; src = `88fd0cf8`: `git diff 88fd0cf8 HEAD -- src/` empty) and
  `python probes/digest_cmp.py out/digest_before.json out/digest_after_final.json` ->
  **layouts: 648 of 648 equal, 0 differ** (exit 0). Red control on the same module,
  `ident=compare-197-capacity+risks+long-files`: **layouts: 647 of 648 equal, 1 differ** (exit 1).
  (The comparer also reports `repr(case)`: 0 of 648 equal - the dataclass gained `link_pairs`; the INPUTS are
  held by the pinned digest, the layouts by this.)
- 00:39 THE GUARDS: `tests/test_state_docs.py`, `tests/guards/test_precommit_blocklist.py`,
  `tests/test_standing_rules.py` 110 passed (24.2 s, with this file in the tree);
  `python docs/STATE/lodestar-2.3-build/check_instruments.py` -> OK, 32 commits in `d70eb7d8..HEAD`, 24 change an
  instrument, each an O stage's; `ruff check` and `ruff format --check` clean on the three files.
- 00:40-00:48 THE LAST COMMIT THAT CHANGES AN INSTRUMENT, `47915385`: three sentences made exact after a last
  reading of my own comments (a comment said "the 47 appended"; the years family is 38 to 90 years, in the module
  docstring and in `ADDED_FOR`) - no code. A CORRECTION of this log: the pre-stage population file has NINE lines
  replaced, not eight (`git diff ed7420fc HEAD -- tests/reports/page_space_population.py | grep -c '^-[^-]'`: 2
  imports; in `expect()` one docstring line and the six lines of its body); the page-space test module has 0 lines
  removed; the deck test module 8 (two lines of the module docstring, one import, and S0b's ladder test's `def`,
  docstring and own skip line - it takes the S2b gate now).
  On `47915385` (population `bfb4ab17`, deck tests `f40803da`, page-space tests `877f5e2a`):
  the two population modules together **517 passed, 508 skipped in 78.2 s**; **MUTATION RUN v6
  (`out/mutants_v6.txt`): 82 mutants, 82 RED by a test's name, 0 holes, 0 that did not land (323 s)**; and SIX
  MORE for a rule that had none - the skip-line test itself (`out/mutants_v6_skip.txt`): two lines naming one
  stage, a line naming no stage, a stage nobody planned, a gate that is ONLY its skip line (deleting it leaves a
  function with no body), a `pytest.mark.skip` instead of a line, a line too long for one line - 6 red by
  `test_each_layout_stage_has_one_skip_line_and_deleting_it_leaves_a_module_that_compiles` (17 s). 88 in all.
- 00:48-00:51 READ, because it landed while this stage was closing (QC-2): the lead's `15b50872` .. `b758b110`
  (the gate between stages, `gate.py`; the contract's new paragraph on what a BUILDER declares). This stage is
  role O; what the gate will see of it: 0 tests removed or renamed; S0b's `test_the_planners_ladder_is_the_contracts`
  was skipped by its own line and is skipped by the S2b gate; 436 tests are BORN skipped behind the eight lines.
  AND THE GATE'S STATICS FOUND A FAULT OF MY OWN: `ruff format --check .` (the whole tree - what CI runs) named
  **3 files that would be reformatted**: `docs/STATE/lodestar-2.3-build/S0a.md`, `S0b.md` and THIS file - ruff 0.16
  formats fenced python blocks inside Markdown (`pyproject.toml`, `[tool.ruff.format]`: only `audit/*.md` is
  excluded). I had run ruff on the three test files, never on the tree. Mine is repaired: the probes' sources in
  this file are now ruff-formatted (`ruff format docs/STATE/lodestar-2.3-build/S0c.md`), and
  `ruff format --check .` names **2** files - S0a's and S0b's notes, which are not mine to touch
  (-> OPEN FOR THE LEAD 13). `ruff check .` exit 0.
- 00:52-00:57 CONFIRMED ON THE HEAD OF THE INSTRUMENTS (`07288ea1`: population `bfb4ab17`, deck tests `f40803da`,
  page-space tests `877f5e2a` - the files of `47915385`), so that no result above rests on "only a comment
  changed since": the digest proof again (**layouts: 648 of 648 equal, 0 differ**, exit 0;
  `out/digest_after_head.json`); the gates-open run under the stand-in (**89 failed, 574 passed in 51.2 s**,
  `out/gates_open_shim_v5.log` - the same 89 ids); the four other report modules that import the population
  (143 passed in 88.2 s).

## RUNTIMES (one pytest process at a time; this container, 4 CPUs)

| module | result | runtime |
|---|---|---|
| `tests/reports/test_onepager_page_space.py` + `tests/reports/test_onepager_deck.py` TOGETHER (the default run of the two population modules, TODAY, final files) | 517 passed, 508 skipped (S0a's S1b line: 72; this stage's eight: 436 = S2b 121, S2c 102, S2d 34, S2e 40, S2f 44, S2g 27, S2h 54, S2i 14) | **80.0 s** (wall 81.0 s); 78.2 s on `47915385` |
| - of which `test_onepager_page_space.py` (362 tests) | 648 one-slide layouts built and judged: 55.3 s (ONE fixture's setup); the 49 appended slides about 8.5 s | about 65 s (before this stage: 58.8 s) |
| - of which `test_onepager_deck.py` (663 tests) alone | 227 passed, 436 skipped | 15.1 s (wall 16.0 s; before: 13.3 s) |
| `test_onepager_deck.py`, ALL EIGHT GATES OPEN, on the pristine tree under the dressed stand-in (218 one-slide "decks" built and judged) | 89 failed, 574 passed | 49.6 s (wall 51.3 s) |
| the same 1,394 decks (FULL population, both pages), built and judged by `measure_decks.py` | - | 69.8 s + 50.0 s |
| `test_onepager_label_drop.py`, `_label_ghost.py`, `_painters.py`, `_painters_render.py` (every other report module that imports the population), final files | 143 passed | 83.9 s |
| on `1099c283`: `test_onepager_layout_rules.py`, `_legend_caption`, `_label_ghost`, `_label_drop`, `_log_counts`, `_painters` | 190 passed | 80.3 s |
| on `1099c283`: the three browser modules (glyph table / LODESTAR page space / web page space) | 19 / 31 / 26 passed | 58.0 / 220.2 / 223.6 s |
| the 82 mutants (one pytest process each), final files; + the 6 skip-line mutants | 82 red; 6 red | 323 s; 17 s |

WHAT THE DEFAULT RUN WILL COST ONCE THE GATES ARE OPEN (an ESTIMATE - no planner exists; UNVERIFIED):
page-space module about 65 s + about 40 s when S1b opens the 11 x 17 population (S0a measured 95 to 99 s for that
module then; + 8.5 s of mine) = about 115 s; deck module = 15 s + 218 deck builds (session 0.05 to 0.11 s measured
+ the planner, budgeted by the lead at 0.5 s for the LARGEST list, 0.18 s on the attack's prototype + the judge
0.03 s -> about 0.3 s each = 65 s; 110 s if every build took the whole budget) + the sweep (2 decks x 105 pinned
builds at about 0.25 s = 52 s, judged twice) = about 135 to 185 s. **Together about 4 to 5 minutes.** The knobs,
should a real planner be slower: `pop.SAMPLE_STRIDE` (11: one constant) and the sweep's default (one deck a kind).
WHAT IS SAMPLED BY DEFAULT: of the first 648 cases every 11th of each kind (30 + 30, all 18 profiles) and all 49
appended = 109 cases, both pages = 218 decks; the minimal-count sweep on one paginating deck a kind. THE FULL
SWEEP: `LODESTAR_DECK_POPULATION=full LODESTAR_DECK_SWEEP=full python -m pytest tests/reports/test_onepager_deck.py -q`
(697 cases, 1,394 decks; every paginating deck swept over 105 pinned plans).

## HAND-OVER (S0c -> V0, S0-fix and the layout stages)

### What this stage leaves

| file | what changed |
|---|---|
| `tests/reports/page_space_population.py` | The first 648 cases and `_PROFILES` untouched (9 lines of the old file replaced - `git diff ed7420fc HEAD`: 2 imports; in `expect()` one docstring line and the six lines of its body). `Case.link_pairs` (defaulted). `expect()` fills `risks` and `links`. APPENDED under the seed "ADR-0546": `appended_cases()` (49: 29 Timeline, 20 Compare; nine families - `ADDED_FOR`), `refused_cases()` (4 lists one character past a limit) with `upload()`, `stack_of` / `lanes_of` / `rows_between`, `YEARS_THAT_FIT`, `deck_cases(kind)` (the default sample), `deck_expect`, **`build_deck(case, page)` - THE adapter**, `deck(case, page)` (the last 128 builds kept). |
| `tests/reports/test_onepager_page_space.py` | + the frozen pin of the first 648 (`FIRST_648`, `PROFILES`); the expectation's risks and links, with teeth on real slides; one proof per appended family that it reaches what it was added for; the refused lists' own shape. S0a's tests untouched (the `found` fixture also tallies what was asked). 362 tests. |
| `tests/reports/test_onepager_deck.py` | + "THE POPULATION'S DECKS" (second half): `OWES` / `owed_as`, `other_page_faults` (ruling 10), `deck_facts`, `judge_deck` / `judge_case` / `judged`, the EIGHT gates and their families, known answers. S0b's half untouched but `test_the_planners_ladder_is_the_contracts`, which now takes the S2b gate (its own skip line is gone: S2b deletes ONE line), two lines of the module docstring and one import. 663 tests (227 run today, 436 behind the eight gates). |

### The eight skip lines (ONE per layout stage; `tests/reports/test_onepager_deck.py`)

Each is a module fixture whose body is `pytest.skip("LODESTAR 2.3: deleted by S2x when ...")` and a `return`. Deleting
the line leaves a module that compiles, passes `ruff format --check` and `ruff check` (tested, and done on a scratch
tree with all eight gone). `check_instruments.py` lets a builder delete exactly that line.

| gate | deleted by | tests behind it today | switches on (all at BOTH pages) |
|---|---|---|---|
| `s2b` | S2b | 121 | Timeline decks: `test_no_deck_..._its_planner_owes[timeline-*]` (48 names x 2 pages: rows and risks once, ONE time scale / name column / label / page, lane identity, the pair, the count tight, every 2.2 slide rule, labels and tags at the floor, `deck not built`), `..._decks_of_several_slides...`, the KNOWN ANSWERS of 12 whole-stack lists, `other_page` (ruling 10), the minimal-count sweep, `test_the_planners_ladder_is_the_contracts`, the A7 stability pair, ruling 4's four refusals and the at-limit lists |
| `s2c` | S2c | 102 | the same families for the Compare decks (`[compare-*]`) |
| `s2d` | S2d | 34 | `..._its_names_or_its_legend_owe` (`word_broken_needlessly`, `legend_chip_missing`, `label_not_by_own_shape`, `text_under_floor[lane-name]`, and a text fault of legend entries alone - `off_slide[legend]` ...); two-line names really drawn; the 500-character chip WRAPS |
| `s2e` | S2e | 40 | `..._its_marks_owe` (tag, notes, part marks, parts, ONE title / subtitle size, the header's edge, `deck_marks` / `mark` / `part` / `more` stated); marks counted: a tag a slide, two notes a break |
| `s2f` | S2f | 44 | `..._its_links_owe`; KNOWN: with 45 (16:9) / 70 (11 x 17) stacked rows between its ends a link is one OUT and one IN stub on two slides; on an 11 x 17 page the 45-row Timeline list is ONE slide and every link whole |
| `s2g` | S2g | 27 | `..._a_year_without_its_label` (`year_label_missing`, and a text fault between year labels alone - `text_on_text[year]` ...); KNOWN (`pop.YEARS_THAT_FIT`): where every band holds its label no year is bare but the data-date marker's own; elsewhere ruling 6's tier - a third of the years bare at least, never all |
| `s2h` | S2h | 54 | `..._its_change_log_owes` (+ every fault on a change-log slide); KNOWN: 160 changes of one swimlane and 3 x 60 end the deck with change-log slides, a comparison with no change has none, a deck has one exactly when a box points |
| `s2i` | S2i | 14 | tier B (`text_under_floor`, every other role); and LAST `test_no_slide_of_any_deck_..._has_a_fault_of_any_kind` + the sweep with nothing filtered |

A family is `kind x page x name` (380 ids: planner 192, S2d 32, S2e 36, S2f 40, S2g 20, S2h 52, S2i 8); run one
stage's part with `-k its_planner_owes`, `-k names_or_its_legend`, ... An earlier stage's families stay switched on:
they are the regression net of every later stage.

### WHO OWES WHAT (`OWES`, `owed_as` - S0b's table, the lead's grouping; one line to move a kind)

`planner` = S2b on a Timeline deck, S2c on a Compare deck: every rule a 2.2 slide keeps (the page oracle's default
kinds, R1-R5 included) and the deck's rows / time scale / count; `text_under_floor` by ROLE (label, badge -> planner;
lane-name -> S2d; deck-mark -> S2e; link-key -> S2f; summary -> S2h; every other role -> S2i); `field_missing` by
FIELD (`deck_marks*`, `lanes[i].mark|part|more` -> S2e; `link_key*` -> S2f; `year_pt|sum_head_pt|caption_pt` -> S2i;
else the planner); `slide_tag_wrong[slide]` (the slide's own numbers) -> the planner, the painted tag -> S2e;
`label_not_by_own_shape` -> S2d (the gap repair: `compare-179`, `compare-197` are red at the end of S2c BY DESIGN);
`header_short_of_edge` -> S2e; ANY fault on a change-log slide -> S2h.
**By the ROLE of the texts a fault names** (`TEXT_KINDS` = `off_slide`, `text_on_text`, `today_line_on_text`,
`marker_on_text`): year labels ALONE -> S2g (`text_on_text[year]`: ruling 6's tier is the cure); legend entries ALONE
-> S2d (`off_slide[legend]`: the wrap is the cure); any other mixture stays the planner's. NOTE: a
`marker_on_text[year]` - the data-date marker on a year label - is therefore S2g's too (DISPUTE 1).
The count's five over the ladder are the sweep's; `marking_missing` is a painter's (S3d / S3e) and has no
population family here. A kind an oracle gains and nobody is given fails
`test_every_fault_a_deck_can_be_named_for_is_owed_by_exactly_one_stage` BY NAME, and the last family is red
wherever it stands. A case whose deck cannot be built at all (the seam raises, the intake refuses it) is ONE fault of
its planner, `deck not built`, with what was raised - the other families still get their verdict.

### What is built by default, and the full sweep

- DEFAULT: `pop.deck_cases(kind)` = every appended case + every 11th of the first 324 (30; all 18 profiles) = 59
  Timeline + 50 Compare cases, x 2 pages = 218 decks; the minimal-count sweep on ONE paginating deck of each kind
  (105 pinned plans each; the second of `deck_oracle.sweep_sample`'s four).
- FULL: `LODESTAR_DECK_POPULATION=full` builds all 353 + 344 cases x 2 pages = 1,394 decks;
  `LODESTAR_DECK_SWEEP=full` sweeps every paginating deck. **A layout stage's own proof is the FULL run of both**
  (`LODESTAR_DECK_POPULATION=full LODESTAR_DECK_SWEEP=full python -m pytest tests/reports/test_onepager_deck.py -q`);
  the default is what keeps the two population modules together under about five minutes.
- Before S2i the sweep judges a pinned deck by what its PLANNER owes (and a broken word): `minimal_faults` takes a
  pinned deck for a plan only when NO rule names it, and until S2i every deck owes tier B - unfiltered it would be
  `floor_plan_faulty` on every swept deck and vacuous on the other three kinds. The unfiltered sweep is S2i's.

### What a builder must know

- `pop.build_deck` sets `onepager_page_size` / `onepager_compare_page_size` ALWAYS (the default too) on a fresh
  `SessionState`, then calls `web.onepager.onepager_deck(st, today)` / `web.onepager_compare.onepager_compare_deck(st,
  today)` and `reports.onepager.deck_json(deck)`. A seam that returns `None` for a population case is a failure.
- The expectation: `DeckExpect(page, title, rows, risks, links, changes, counts)` - rows in the list's own order
  (Compare: current rows, then the prior rows the list no longer has); links = the SESSION's record in the order made;
  changes = `change_log(change_log_doc(st))` as `(lane, uid, name, text)`; counts = per swimlane the comparison's
  non-zero counts in 2.2's words (`slipped 3`, `pulled in 1`, `start moved`, `unchanged`, `new`, `removed`,
  `ambiguous`, `complete`, `renamed`, `swimlane changed`) - the WHOLE swimlane's, so a part's box that counts only its
  own rows is named.
- Ruling 4: the limits are `pop.LANE_NAME_LIMIT = 500` / `pop.ITEM_NAME_LIMIT = 1000`. The at-limit cases
  (`*-limits-widest`: ONE unbroken word of "W", the long-named swimlane itself 46 rows tall - a split included;
  `*-limits-words`, with a 1,000-character RISK name) are in the population; the refusal test wants the slot's error
  flag, the CELL (`A5`, `C5`, `B3`), the length and the limit in the message (commas ignored), the file's name or
  the worksheet's ("Sheet1"), and nothing loaded in the refused list's place. If S2b LOWERS a limit the ruling lets
  it: the two constants are an arbiter's edit (the cases are generated from them).
- Known answers read the lanes zone the deck's own slides state and nothing else of the planner: a whole-stack
  band is `rows x 1.5 L + 5`, 2 pt apart, next-fit, a tall swimlane split by rows from the room left. The contract's
  own numbers are written out for seven (39 -> 1 slide at 7.0; 40 -> 2 at 13.5; 150 -> 4 at 7.0; on 11 x 17: 63 -> 1
  at 7.0, 64 -> 2 at 13.5, 40 and 3 x 20 -> ONE page). S2b's known answers read no field another stage owes.
- The years known answers rest on `pop.YEARS_THAT_FIT` - measured at the NARROWEST name column (108 pt, 2.2's for
  these short names; D2: a one-slide list is drawn as 2.2 draws it). The 40-year Timeline holds every label on a
  16:9 slide by 0.79 pt a band (31.6 pt of chart): a ruling that moves the chart there is an arbiter's edit of
  that table. 11 x 17 entries have 1.7 pt a band and more to spare even at the widest column.

### DIFFERS FROM THE CONTRACT (its numbers are testimony; each of these is mine, by my command)

Reproduced EXACTLY: rows missing on the pristine one-slide decks **36 decks, 682** (344 + 335 rows, 3 risks - by 681
faults: one row is asked for twice); labels 269, tags 147 / 948, names 295, chips 40 / 1,259, years 8, change lines
324, every text 648 of 648; capacity 39 / 38 / 35 and 63 / 62 / 59 from the zone ((421.5 - 5n - 2(n - 1)) / 10.5 =
39.67, 38.33, 35.0; +252 pt: 63.67, 62.33, 59.0); under S0a's stand-in patch on 11 x 17: rows missing 36 -> 0,
labels under 7 pt 269 -> 159. What differs:

1. **A 40-year TIMELINE does not reach ruling 6's tier.** At the default name column its bands are 20.8 pt and a
   year label needs 20.0 (7 pt mono, 0.8 tracking): every label fits, by 0.8 pt. Only the 16:9 Compare of 40 years
   has a middle band narrower than its label (17.7 pt); on an 11 x 17 page a 40-year Compare holds every label
   (24.3 pt). So the population has 38, 40 (the contract's), 44, 60 and 90 years, and the known answers say per
   page which.
2. **"At 60 years no year band [is labelled]" is one end of a class the contract does not name.** Between 18 and
   20 pt of band - a 16:9 Timeline of 42 to 46 years, a Compare of 36 to 39 - 2.2 labels EVERY year and each label
   stands on its neighbour (`text_on_text`, 33 to 43 a slide). The first 648 never reach it; two appended cases do.
3. **"Every year is labelled" cannot be met in the band the data-date marker stands in** where that band is 20 to
   26 pt wide (and by the day of the year up to 52 pt): DISPUTE 1.
4. **"Links that cross" cannot be measured without a planner** (the contract's 38 of 68 is the attack's planner's);
   the appended cases GUARANTEE a crossing instead - more stacked rows between two ends (45 / 70) than a slide holds.
   Rows inside one swimlane are packed by date, not in sheet order: "39 rows apart" is provable only across swimlanes.
5. **Both file names at the 120-character cap** are wider than a 16:9 header at 7 pt only in LODESTAR's mono
   (1,012 pt against 930); in the exporters' Helvetica at 8.47 pt they are 864.9 pt, and on 11 x 17 (1,194 pt) the two
   names alone fit. The claim "cannot stand on one line" is made of the 16:9 page and "fits in EVERY face".
6. **The default run SAMPLES**: 60 of the first 648 cases (every 11th) and all 49 appended; D9's "every slide of every
   deck of the population" is the FULL run (two environment variables).
7. `other_page_wrong` (ruling 10) is judged by a function of the TEST module (`other_page_faults`: it needs BOTH
   pages' decks), not by a kind of `deck_oracle.DECK_KINDS`.
8. 2.2's intake takes a 501-character swimlane name and a 1,001-character item / risk name (measured:
   `pop.upload` on the four refused lists) - the refusal is new in S2b, and red until then.

### DISPUTES

1. **`year_label_missing` against `marker_on_text` / `today_line_on_text` (both `page_space_oracle.py`), in a MIDDLE
   year band the data-date marker stands in.** Reproducer: `probes/marker_band_probe.py <tree>` (source below; log
   at 00:13-00:24): on `timeline-A20-years-40`, 16:9, the shipped layout - band '2046', 20.8 pt: the label not
   drawn is `year_label_missing`; drawn at any of the 4 places inside its band it is `marker_on_text` and
   `today_line_on_text`. Clean at 0 of 4; under the 11 x 17 stand-in clean at 0 of 30, 18, 20 and 23 places on four
   decks. The contract (D7 amended): "Every year is labelled. A label is centred in its band when the band holds
   it; an EDGE band lets it run OUTWARD ... keeping the marker's clearance" - nothing for a middle band. A ruling
   is owed before S2g: the marker yields (and how), or that ONE year may go bare as in 2.2 (then `_year_faults`
   exempts the band the marker stands in when no place in it is clear - S0-fix's file). My own known answer does
   not prejudge it (`bare years off the marker`); S2g's family and S2i's last test are red on five decks until it
   is ruled.

### OPEN FOR THE LEAD

1. **DISPUTE 1 needs a ruling before S2g** (above).
2. **The 18-to-20-pt year band is a defect of the SHIPPED 2.2** (differs 2): year labels written on each other on
   a 16:9 Timeline of 42 to 46 years and a Compare of 36 to 39. S2g's tier cures it; the lead may want it named in
   ADR-0546 as found, not only as "every year labelled". Whether the INK touches was not rendered here.
3. **Rulings 9, 11, 12, 13 are NOT built here.** They are rules of `page_space_oracle.py` / `deck_oracle.py`, which
   this stage's row does not own (S0-fix's, by the rulings' own words). When their kinds exist the census names each
   until it is given a stage in `OWES` - suggested: ruling 11's and 13's legend kinds -> S2d, ruling 12's subtitle
   text -> S2e, ruling 9's sizes -> S2i (`field_missing[sizes]` is already routed).
4. **Ruling 10 lives in the test module** (`other_page_faults`, 15 hand-written twins). S0-fix may move it into the
   deck oracle (a `DeckExpect` field the adapter fills with the other page's slide count) - say if it should.
5. **Who runs the FULL population and the FULL sweep?** My hand-over tells every layout stage to (its own proof);
   S8c's gate and CI run the default unless they set the two variables.
6. **The sweep before S2i monkeypatches `deck_oracle.judge`** for the length of `minimal_faults` (a planner-only
   filter). A `judge=` parameter on `minimal_faults` would be cleaner - S0b's file, not mine.
7. **`DeckExpect.counts` is in 2.2's words.** If S2h rewords a swimlane's counts, `_COUNTED` (one tuple of the
   population) is an arbiter's edit. And the deck oracle matches a fragment as a squashed SUBSTRING ("slipped 1" is
   found in "slipped 12"; "removed 3" in "...: removed" + "3 ...") - `counts_not_once` can under- or over-read a
   multi-box swimlane.
8. **My reading where the stage plan is silent** (all in `OWES` / `ROLE_OWED`, one line each to move): the 2.2
   slide rules and R1-R5 are the planner's from the first deck on; `label_not_by_own_shape` is S2d's; a change-log
   slide's every fault is S2h's, its slide tag included; a text fault between year labels alone is S2g's and of
   legend entries alone S2d's (so S2b / S2c are NOT red for the 500-W chip off the slide, nor for years written on
   each other - S2d and S2g are).
9. **The known answers hold S2b to the contract's capacity** through the zone the deck states. If the raise (S2i)
   moves the lanes zone by more than 7 pt, "39 rows on one slide at 7.0" - the contract's own sentence, and D8's
   "about 39 rows" - goes red there: the lead's call, not a builder's.
10. **A7(3)'s stability claim is tested on ONE pair** (a row added inside the span), and A8's bound
    (n <= 2 x row-fill - 1) on none: neither is a rule of D9. The half-a-slide lists sit AT that bound (3 slides
    against a row-fill of 2).
11. The browser page-space modules judge with `pop.expect`, which now states risks and links; the cases they open
    through a real page carry none (checked: 11 subjects, 0 risks, 0 links). A future subject WITH them must upload
    the register and make the links, or it is `risk_missing` / `link_missing`.
12. "Names the sheet" (ruling 4) is read as: the uploaded file's name or the worksheet's.
13. **`ruff format --check .` is red on the tree for S0a's and S0b's notes** (`docs/STATE/lodestar-2.3-build/S0a.md`,
    `S0b.md`: python fences ruff 0.16 would reformat; both last changed before this stage). CI runs exactly that
    command, and `gate.py` counts it among the statics. Either `ruff format` the two files or add the directory
    to `[tool.ruff.format] exclude` beside `audit/*.md` (they quote probes verbatim) - a file of another stage
    and `pyproject.toml`: not this row's. This stage's own notes pass.

### UNVERIFIED (what would settle each)

1. **No real deck has gone through the adapter.** Deck-side, everything was run on hand-built decks and on 2.2's
   one-slide layouts dressed as decks (a scratch stand-in). The known answers have never been GREEN on a planner
   (they agree with the contract's own examples and with S0b's small planner for all 15 ladder sizes). S2b settles it.
2. **The runtime of the gated families on real decks**: 218 builds and 210 pinned plans by default; estimated
   from the ruling's planner budget, not measured (RUNTIMES).
3. **Every 11 x 17 number here** is 2.2's layout under S0a's 13-global patch, or arithmetic (+252 pt of zone,
   +264 pt of chart): no 11 x 17 slide exists before S1a. That includes four of DISPUTE 1's five decks and every
   11 x 17 entry of `YEARS_THAT_FIT`.
4. **The minimal-count hook on a real planner** (`LABEL_LADDER` / `GUTTERS` patched for one build on a fresh
   session), and whether one deck of each kind is a fair default sweep.
5. The 36 template cases under Python 3.12 / 3.13 (their rows are behind the fastapi import there); the generated
   612 + 49 + 4 are identical on 3.11.18, 3.12.3 and 3.13.18.
6. That each "must overflow" comparison still overflows once a split swimlane has a box per part: proven for a
   slide that holds the whole swimlane (entries + 1 > the 7-pt lines its box holds); the known answer asks for a
   change-log slide only where one slide's boxes cannot hold the log at all (160 entries; 3 x 60).
7. That year labels in an 18-to-20-pt band touch in INK: what was measured is the oracle's boxes (advance widths),
   which overlap by 0.15 to 1.9 pt. A render of `timeline-A28-years-44` settles it.
8. The reach of DISPUTE 1 below 34 years of span (bands over 24.5 pt): arithmetic from the product's constants
   (26 pt of band on one side of the marker), not a measurement.
9. That the tier is satisfiable beside the marker (a phase of every k-th year that leaves the marker's band
   unlabelled): reasoned for k = 2 on the 44-year Timeline and the 38-year Compare, not built.

## THE PROBES (the scratch directory is not durable: their sources, as run)

All under `build23/S0c/probes/` of the session's scratch directory; `pristine23` is `git archive 88fd0cf8`
(201 files `cmp`-equal to git), `<repo>` the working tree. None writes to the tree it reads.

```
# 1. step 2 - the first 648 cases lay out to the same digests (and the red control)
PYTHONPATH=<tree>/src python probes/digest_pop.py <tree> <population file> <out.json> [ident=<case ident>]
python probes/digest_cmp.py digest_before.json digest_after_v1.json          # exit 0: 648 of 648 equal
python probes/inputs_digest.py <tree> <population file>                      # the pinned digest, per module file
<pythonX.Y> probes/py_versions_digest.py <repo>                              # 3.11 / 3.12 / 3.13
# 2. red first and step 7 - a scratch tree of PRISTINE src + this stage's instruments, all eight gates open
probes/mk_tree.sh tree_gates --gates-open
cd tree_gates && PYTHONPATH=$PWD/src:<probes> python -m pytest tests/reports/test_onepager_deck.py -p s0c_shim -q
cd tree_gates && PYTHONPATH=$PWD/src:<probes> python <probes>/measure_decks.py $PWD 16x9   # and 11x17
# 3. the mutants (a scratch copy of the working tree; one pytest process at a time; about 5.5 minutes)
python probes/mutants.py <scratch tree> <repo> [name-substring ...]
# 4. the 2.2 year-label class, and DISPUTE 1 (the year the data-date marker stands in)
cd tree_gates && python <probes>/years_probe.py $PWD 34 48
cd tree_gates && PYTHONPATH=<probes> python <probes>/marker_band_probe.py $PWD
cd tree_gates && PYTHONPATH=$PWD/src:<probes> python -m pytest tests/reports/test_onepager_deck.py -p s0c_shim -p s0c_only11 -q -k long_time_scale
```
`page_patch23.py` (the 13-global 11 x 17 stand-in the shim uses) is S0a's: its source is in `S0a.md`.
The python sources below are the probes as run, then passed through `ruff format` and nothing else (the
repository's `ruff format --check .` reads python fences in Markdown - found at the end of the stage, see the
last log entry; a formatter changes no token of a program).

### `build23/S0c/probes/digest_pop.py`

```python
"""S0c: the first 648 cases of the population, digested - the case's INPUTS and the LAYOUT the
real intake and the page's own seam make of it.

Usage: PYTHONPATH=<tree>/src python digest_pop.py <tree> <page_space_population.py> <out.json> [perturb]
  <tree>        whose tests/ directory supplies `reports.page_space_oracle` and `web.onepager_twin`
  <population>  the population module FILE to load (so two versions can be compared on one tree)
  perturb       "ident=<case ident>"  - the red control: that one case's first row is renamed
                (in memory, through dataclasses.replace) before it is laid out
Out: {"cases": {ident: sha256 of repr(case)}, "layouts": {ident: sha256 of the layout's JSON}}
"""

import dataclasses
import hashlib
import importlib.util
import json
import os
import sys
import time

tree, pop_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
perturb = sys.argv[4].split("=", 1)[1] if len(sys.argv) > 4 else None
sys.path.insert(0, os.path.join(tree, "tests"))
import schedule_forensics  # noqa: E402

assert os.path.realpath(schedule_forensics.__file__).startswith(os.path.realpath(tree)), (
    schedule_forensics.__file__,
    tree,
)
spec = importlib.util.spec_from_file_location("s0c_population", pop_path)
pop = importlib.util.module_from_spec(spec)
sys.modules["s0c_population"] = pop
spec.loader.exec_module(pop)


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


t0 = time.time()
cases, layouts = {}, {}
assert perturb is None or perturb in {
    c.ident for c in (*pop.timeline_cases(), *pop.compare_cases())
}, f"no case {perturb!r}: nothing would be perturbed"
for case in (*pop.timeline_cases(), *pop.compare_cases()):
    if perturb is not None and case.ident == perturb:
        first = case.rows[0]
        case = dataclasses.replace(
            case, rows=((first[0], first[1], first[2] + " (perturbed)", *first[3:]), *case.rows[1:])
        )
    cases[case.ident] = sha(repr(case))
    lay, _expect = pop.build(case)
    layouts[case.ident] = sha(json.dumps(dataclasses.asdict(lay), sort_keys=True, default=str))
json.dump({"cases": cases, "layouts": layouts}, open(out, "w"), indent=0, sort_keys=True)
whole = sha(json.dumps([cases, layouts], sort_keys=True))
print(
    f"{len(cases)} cases digested in {time.time() - t0:.1f}s from {pop_path} on {tree}: {whole[:16]} -> {out}"
)
```

### `build23/S0c/probes/digest_cmp.py`

```python
"""S0c: compare two digest files of the first 648 cases (digest_pop.py): which layouts differ.
Usage: python digest_cmp.py <before.json> <after.json>     exit 0: every layout equal; 1: named"""

import json
import sys

a, b = (json.load(open(p)) for p in sys.argv[1:3])
la, lb = a["layouts"], b["layouts"]
assert list(la) == list(lb) and len(la) == 648, (len(la), len(lb))
differ = [ident for ident in la if la[ident] != lb[ident]]
same_inputs = sum(1 for ident in a["cases"] if a["cases"][ident] == b["cases"][ident])
print(f"layouts: {len(la) - len(differ)} of {len(la)} equal, {len(differ)} differ {differ[:5]}")
print(
    f"repr(case): {same_inputs} of {len(a['cases'])} equal (the dataclass gained a field: its repr moved)"
)
raise SystemExit(1 if differ else 0)
```

### `build23/S0c/probes/inputs_digest.py`

```python
"""S0c: the digest of the first 648 cases' INPUTS, by the rule the test pins
(tests/reports/test_onepager_page_space.py::_inputs) - from a population module FILE, so the
module as it was BEFORE this stage and as it is now can be compared without the layout.

Usage: PYTHONPATH=<tree>/src python inputs_digest.py <tree> <page_space_population.py>
"""

import hashlib
import importlib.util
import os
import sys

tree, pop_path = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(tree, "tests"))
spec = importlib.util.spec_from_file_location("s0c_population", pop_path)
pop = importlib.util.module_from_spec(spec)
sys.modules["s0c_population"] = pop
spec.loader.exec_module(pop)
h = hashlib.sha256()
first = (*pop.timeline_cases(), *pop.compare_cases())
for c in first:
    rows = () if "template" in c.traits else (c.rows, c.prior)
    h.update(
        repr((c.ident, c.kind, c.traits, c.today, c.files, rows, c.risks, c.links)).encode("utf-8")
    )
profiles = hashlib.sha256(repr((pop._PROFILES, pop._EXTRA)).encode("utf-8")).hexdigest()
print(len(first), "cases", h.hexdigest(), "profiles", profiles, "<-", pop_path)
```

### `build23/S0c/probes/py_versions_digest.py`

```python
"""S0c: is the population the SAME on every supported Python? The generator's inputs (every case
of the first 648 that is not a template case, and the 47 appended), digested under THIS
interpreter - with the product's WEB modules stubbed (they need fastapi; the layout modules are std-lib only and real) (this interpreter may not have
the product's dependencies; the generator needs only `random`, `datetime`, the vocabulary and
the advance tables, which are pure Python).

Usage: <pythonX.Y> py_versions_digest.py <repo>
"""

import hashlib
import sys
import types

repo = sys.argv[1]
sys.path[:0] = [f"{repo}/src", f"{repo}/tests"]


def stub(name, **attrs):
    mod = types.ModuleType(name)
    mod.__dict__.update(attrs)
    sys.modules[name] = mod
    return mod


class _Any:
    def __getattr__(self, name):
        return _Any()

    def __call__(self, *a, **k):
        return _Any()


HEAD = ("Swimlane Name", "Unique ID", "Task", "Start", "Finish", "Complete")
ROW = ("L", "1", "T", "1/1/2027", "1/2/2027", "")
import schedule_forensics.reports.onepager_metrics  # noqa: E402,F401  (pure Python: the real one)

web = stub("schedule_forensics.web")
web.__path__ = []
stub("schedule_forensics.web.onepager", TEMPLATE_HEADER=HEAD, TEMPLATE_ROWS=(ROW,) * 6)
stub("schedule_forensics.web.onepager_actions")
stub("schedule_forensics.web.onepager_compare")
stub("schedule_forensics.web.lodestar_actions", EXAMPLE_PRIOR_ROWS=(ROW,) * 6)
stub("schedule_forensics.web.state", SessionState=_Any)
for name in ("onepager", "onepager_actions", "onepager_compare", "lodestar_actions", "state"):
    setattr(web, name, sys.modules[f"schedule_forensics.web.{name}"])
from reports import page_space_population as pop  # noqa: E402


def digest(cases):
    h = hashlib.sha256()
    for c in cases:
        h.update(
            repr(
                (
                    c.ident,
                    c.kind,
                    c.traits,
                    c.files,
                    c.rows,
                    c.prior,
                    c.risks,
                    c.links,
                    c.link_pairs,
                )
            ).encode()
        )
    return h.hexdigest()


first = [c for c in (*pop.timeline_cases(), *pop.compare_cases()) if "template" not in c.traits]
print(
    sys.version.split()[0],
    "| first 648 less the 36 template cases:",
    len(first),
    digest(first)[:24],
    "| appended:",
    len(pop.appended_cases()),
    digest(pop.appended_cases())[:24],
    "| refused:",
    digest([r.case for r in pop.refused_cases()])[:24],
)
```

### `build23/S0c/probes/mk_tree.sh`

```bash
#!/bin/bash
# mk_tree.sh <name> [--gates-open]: a scratch tree under build23/S0c/ = the PRISTINE src (git archive 88fd0cf8)
# with the WORKING TREE's tests/reports instrument and call-site files laid over the pristine tests.
# --gates-open: every "deleted by S2x" skip line of tests/reports/test_onepager_deck.py is deleted
# (what the layout stages will do, all at once) - the S1b line of the page-space module stays.
set -e
name=$1
T=<scratch>/build23/S0c/$name
rm -rf $T; mkdir -p $T
cp -r <scratch>/pristine23/src <scratch>/pristine23/tests <scratch>/pristine23/pyproject.toml $T/
for f in page_space_oracle.py deck_oracle.py test_onepager_page_space.py test_onepager_deck.py page_space_population.py test_onepager_layout_rules.py test_onepager_legend_caption.py; do
  cp /home/user/Schedule-Manipulation-Analysis-Tool-Experiment/tests/reports/$f $T/tests/reports/$f
done
if [ "$2" = "--gates-open" ]; then
  n=$(grep -c 'pytest.skip("LODESTAR 2.3: deleted by S2' $T/tests/reports/test_onepager_deck.py)
  sed -i '/pytest.skip("LODESTAR 2.3: deleted by S2/d' $T/tests/reports/test_onepager_deck.py
  echo "$n skip line(s) deleted"
fi
echo $T
```

### `build23/S0c/probes/s0c_shim.py`

```python
"""A SCRATCH-ONLY stand-in for the deck seams, loaded as a pytest plugin (-p s0c_shim) or imported
by a probe. It is NOT a planner: the page's "deck" is the ONE slide LODESTAR 2.2 lays out, DRESSED
as the one-slide deck 2.3 would hand over for it (kind, slide 1 of 1, no marks, no key lines, every
band a whole swimlane, other_page None). On the pristine tree it shows what every population-deck
test says of 2.2 - red, by name - and exercises the adapter and the fixtures end to end.

11 x 17: the slide is laid out under S0a's 13-global patch (page_patch23) for the length of the
call - the crudest stand-in for S1a + S1b. Nothing here is the product.
"""

import dataclasses

import page_patch23
from schedule_forensics.reports import onepager as layout_engine
from schedule_forensics.web import onepager as page_timeline
from schedule_forensics.web import onepager_compare as page_compare


def _laid_out(real, st, today, page):
    if page != "11x17":
        return real(st, today)
    mods = page_patch23.modules()
    old = {g: getattr(mods[g[:2]], g[3:]) for g in page_patch23.GLOBALS}
    for g, v in page_patch23.values(mods).items():
        setattr(mods[g[:2]], g[3:], v)
    try:
        return real(st, today)
    finally:
        for g, v in old.items():
            setattr(mods[g[:2]], g[3:], v)


def _dressed(lay, page):
    slide = dataclasses.asdict(lay) | {
        "kind": "list",
        "slide": 1,
        "slides": 1,
        "deck_marks": [],
        "link_key": [],
        "page_size": page,
    }
    slide["lanes"] = [dict(b) | {"mark": "", "part": 0, "more": False} for b in slide["lanes"]]
    return {
        "page_size": page,
        "slides": [slide],
        "label_pt": slide["label_pt"],
        "lane_col_x1": slide["lane_col_x1"],
        "links": [],
        "notes": [],
        "other_page": None,
        "link_notes": list(slide.get("link_notes", ())),
    }


def onepager_deck(st, today, prepared=None):
    page = getattr(st, "onepager_page_size", "16x9")
    lay = _laid_out(REAL["timeline"], st, today, page)
    return None if lay is None else _dressed(lay, page)


def onepager_compare_deck(st, today, prepared=None):
    page = getattr(st, "onepager_compare_page_size", "16x9")
    lay = _laid_out(REAL["compare"], st, today, page)
    return None if lay is None else _dressed(lay, page)


REAL = {"timeline": page_timeline.onepager_layout, "compare": page_compare.onepager_compare_layout}
page_timeline.onepager_deck = onepager_deck
page_compare.onepager_compare_deck = onepager_compare_deck
layout_engine.deck_json = lambda deck: deck
```

### `build23/S0c/probes/measure_decks.py`

```python
"""S0c, step 7 - the ONE-TIME MEASUREMENT: today's one-slide layouts wrapped as one-slide decks
(s0c_shim), every case of the population, judged by the deck oracle through the population's own
adapter and the test module's own bookkeeping (judge_deck / owed_as). Per stage and name: how many
decks are named, and how many faults - the first 648 cases and the appended 47 apart.

Usage (cwd = a scratch tree of PRISTINE src + this stage's instruments):
    PYTHONPATH=$PWD/src:<probes> python measure_decks.py <tree> <page> [out.json]
<page> 16x9: the pristine layout itself. 11x17: under S0a's 13-global patch (a stand-in).
"""

import collections
import json
import os
import re
import sys
import time

tree, page = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(tree, "tests"))
import schedule_forensics  # noqa: E402

assert os.path.realpath(schedule_forensics.__file__).startswith(os.path.realpath(tree)), (
    schedule_forensics.__file__,
    tree,
)
import s0c_shim  # noqa: E402,F401
from reports import page_space_population as pop  # noqa: E402
from reports import test_onepager_deck as t  # noqa: E402

t0 = time.time()
decks_named = collections.defaultdict(set)  # (part, stage, name) -> idents
faults = collections.Counter()
missing = collections.Counter()
n = collections.Counter()
timing = []
for kind in ("timeline", "compare"):
    for case in pop.deck_cases(kind, full=True):
        part = "appended" if "-A" in case.ident[:12] else "first 648"
        n[(part, kind)] += 1
        t1 = time.time()
        deck, ask = pop.build_deck(case, page)
        timing.append((time.time() - t1, case.ident))
        seen = t.judge_deck(case, page, deck, ask)
        for (stage, name), found in seen.owed.items():
            family = "planner" if stage in ("S2b", "S2c") else stage
            decks_named[(part, kind, family, name)].add(case.ident)
            faults[(part, kind, family, name)] += len(found)
            if name == "row_missing":
                for f in found:
                    asked, drawn = map(
                        int,
                        re.search(r"asked for (\d+) time\(s\) and drawn (\d+)", f.detail).groups(),
                    )
                    missing[(part, kind, "risk" if "the risk" in f.detail else "row")] += (
                        asked - drawn
                    )
        decks_named[(part, kind, "ANY", "any fault")].update([case.ident] if seen.owed else [])
print(f"page {page}: cases {dict(n)} built and judged in {time.time() - t0:.1f}s")
order = ["planner", "S2d", "S2e", "S2f", "S2g", "S2h", "S2i", "ANY"]
rows = []
for family in order:
    names = sorted({k[3] for k in decks_named if k[2] == family})
    for name in names:
        row = [family, name]
        for part in ("first 648", "appended"):
            for kind in ("timeline", "compare"):
                key = (part, kind, family, name)
                row += [len(decks_named.get(key, ())), faults.get(key, 0)]
        rows.append(row)
print(
    "family  | name                              | first 648: T decks/faults  C decks/faults | appended: T decks/faults  C decks/faults"
)
for r in rows:
    print(
        f"{r[0]:7s} | {r[1]:33s} | {r[2]:4d} / {r[3]:6d}   {r[4]:4d} / {r[5]:6d} | {r[6]:3d} / {r[7]:6d}   {r[8]:3d} / {r[9]:6d}"
    )
print(
    "row_missing, what is missing:",
    {f"{k[0]} {k[1]} {k[2]}": v for k, v in sorted(missing.items())},
)
timing.sort(reverse=True)
print(
    "slowest builds:",
    [(round(s, 2), i) for s, i in timing[:5]],
    "| mean",
    round(sum(s for s, _ in timing) / len(timing), 3),
)
if len(sys.argv) > 3:
    json.dump(
        {
            "page": page,
            "rows": rows,
            "missing": {f"{k[0]}|{k[1]}|{k[2]}": v for k, v in missing.items()},
        },
        open(sys.argv[3], "w"),
        indent=1,
    )
```

### `build23/S0c/probes/years_probe.py`

```python
"""The 2.2 year-label finding, re-measured: `python years_probe.py <tree> [first last]`.

For a time scale of N years (the recipe of the population's `years_case`), one 16:9 slide laid
out by the page's own seam on <tree>'s src: the middle year bands' width, how many years carry
a label (the layout's own `label_x`), and what the page oracle names - `year_label_missing` is
opt-in there and asked for here (2.2 moves or drops the label under the data-date marker: that
is the one it names on a scale whose every band holds its label). Reads only; writes nothing."""

import dataclasses
import datetime as dt
import sys
from collections import Counter

tree = sys.argv[1]
lo, hi = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (33, 49)
sys.path[:0] = [f"{tree}/src", f"{tree}/tests", f"{tree}/tests/reports"]
from reports import page_space_oracle as oracle  # noqa: E402
from reports import page_space_population as pop  # noqa: E402


def years_case(kind: str, years: int) -> pop.Case:
    sheet = pop._Sheet(f"{kind} years {years}")
    first, last = dt.date(2026, 1, 1), dt.date(2026 + years, 1, 1) - dt.timedelta(days=1)
    sheet.add("Program Reviews", "Authority to Proceed", first, first)
    for i in range(1, years, 3):
        when = dt.date(2026 + i, 1 + sheet.rng.randrange(0, 12), 1 + sheet.rng.randrange(0, 28))
        lane = ("Program Reviews", "Flight Units", "Ground Segment")[i % 3]
        end = when if i % 2 else when + dt.timedelta(days=sheet.rng.randrange(200, 900))
        sheet.add(lane, pop._task_name(sheet.rng, ()), when, min(end, last))
    sheet.add("Ground Segment", "Program Closeout", last, last)
    files = (f"y{years}.xlsx",) if kind == "timeline" else (f"p{years}.xlsx", f"c{years}.xlsx")
    prior = pop._earlier(sheet.rng, sheet.rows) if kind == "compare" else ()
    today = dt.date(2026 + years // 2, 6, 15)
    return pop.Case(
        f"{kind}-years-{years}",
        kind,
        ("years", str(years)),
        today,
        files,
        tuple(sheet.rows),
        tuple(prior),
    )


for kind in ("timeline", "compare"):
    for years in range(lo, hi + 1):
        case = years_case(kind, years)
        layout, expect = pop.build(case)
        lay = dataclasses.asdict(layout)
        bands = lay["years"]
        middle = [b["x1"] - b["x0"] for b in bands[1:-1]]
        shown = sum(1 for b in bands if b["label_x"] is not None)
        found = oracle.faults(lay, expect=expect, also=("year_label_missing",))
        kinds = Counter(f.kind for f in found)
        between_years = sum(
            1 for f in found if f.kind == "text_on_text" and f.detail.count("year:") == 2
        )
        print(
            f"{kind:8s} {years:2d} years: {len(bands)} bands, middle {min(middle):.2f}..{max(middle):.2f} pt,"
            f" {shown} labelled; text_on_text {kinds['text_on_text']} (year on year {between_years}),"
            f" year_label_missing {kinds['year_label_missing']}"
        )
```

### `build23/S0c/probes/marker_band_probe.py`

```python
"""Can the year the data-date marker stands in be labelled at all? `python marker_band_probe.py <tree>`

For each `years` case of the population, on a 16:9 slide (the pristine layout) and on an 11 x 17
page (the same under S0a's 13-global patch - a stand-in): every band that is wider than a year
label (20 pt) and carries none - what the page oracle names when that label is NOT drawn
(LODESTAR 2.2's choice), and what it names for EVERY position of the label inside its own band
(0.25-pt steps). The layout is changed in memory only. Reads only; writes nothing.

PYTHONPATH must hold the probes directory (s0c_shim, page_patch23)."""

import copy
import dataclasses
import sys
from collections import Counter

tree = sys.argv[1]
sys.path[:0] = [f"{tree}/src", f"{tree}/tests", f"{tree}/tests/reports"]
import s0c_shim  # noqa: E402
from reports import page_space_oracle as oracle  # noqa: E402
from reports import page_space_population as pop  # noqa: E402

ALSO = ("year_label_missing",)
HALF = 10.0
for case in pop.appended("years"):
    for page in ("16x9", "11x17"):
        st = pop.session(case)
        setattr(st, pop.PAGE_SIZE_ATTR[case.kind], page)
        lay = dataclasses.asdict(s0c_shim._laid_out(s0c_shim.REAL[case.kind], st, case.today, page))
        expect = pop.expect(case, st, page)
        bands, today = lay["years"], lay.get("today_x")
        bare = [
            i for i, b in enumerate(bands) if b["label_x"] is None and b["x1"] - b["x0"] > 2 * HALF
        ]
        before = Counter(f.kind for f in oracle.faults(lay, expect=expect, also=ALSO))
        middle = [b["x1"] - b["x0"] for b in bands[1:-1]]
        head = f"{case.ident} {page}: {len(bands)} bands of {min(middle):.1f}..{max(middle):.1f} pt"
        if not bare:
            print(f"{head}; no band wider than its label is bare")
            continue
        for i in bare:
            b = bands[i]
            clean, named, tried = 0, Counter(), 0
            x = b["x0"] + HALF
            while x <= b["x1"] - HALF + 1e-9:
                trial = copy.deepcopy(lay)
                trial["years"][i]["label_x"] = x
                after = Counter(f.kind for f in oracle.faults(trial, expect=expect, also=ALSO))
                new = +(after - before)
                clean += not new and after["year_label_missing"] < before["year_label_missing"]
                named.update(new.keys())
                tried += 1
                x += 0.25
            where = (
                "the marker's band"
                if today is not None and b["x0"] <= today <= b["x1"]
                else "NOT the marker's band"
            )
            print(
                f"{head}; band {i} {b['label']!r} ({b['x1'] - b['x0']:.1f} pt, {where}) is bare:"
                f" year_label_missing {before['year_label_missing']}; its label drawn at each of {tried}"
                f" places inside the band: clean at {clean}, named {dict(named)}"
            )
```

### `build23/S0c/probes/s0c_only11.py`

```python
"""SCRATCH ONLY (-p s0c_only11, with -p s0c_shim): a test that loops over the two pages sees
the 11 x 17 page alone - so an assertion a 16:9 failure would never let it reach is seen too."""

import pytest


@pytest.fixture(autouse=True)
def _only_the_large_page(monkeypatch, request):
    monkeypatch.setattr(request.module, "DECK_PAGES", ("11x17",), raising=False)
```

### `build23/S0c/probes/mutants.py`

```python
"""S0c: do the population's own tests have TEETH? ONE mutation at a time of the population module
or of the deck tests' bookkeeping, on a SCRATCH copy of the working tree (never the repository);
after each, the tests named for it are run in one pytest process and the mutant must turn at
least one of them red - by a test whose NAME contains the expected word.

Usage: python mutants.py <scratch tree> <repo> [name-substring ...]
"""

import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

tree, repo, only = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
POP = "tests/reports/page_space_population.py"
DECK = "tests/reports/test_onepager_deck.py"
PAGE = "tests/reports/test_onepager_page_space.py"
#: the appended cases' proofs (no `found` fixture: 648 builds are not needed for these)
CASES = (
    "first_648 or appended_cases_are or holds_39 or stack_of or tall_case or tall_cases or "
    "half_case or one_row_case or far_row or years_case or links_case or log_case or "
    "files_case or limits_case or refused_case"
)
REAL = "dropped_from_a_real"
BOOK = (
    "adapter or expectation_is or owed_by or other_page or known_answers or skip_line or "
    "hand_built_decks or census or exactly_one_stage"
)

# (name, file, old, new, test file, -k, a word of the test that must go red)
M = [
    (
        "expect: no risks",
        POP,
        "page=PAGES[page], risks=asked_risks(case), links=asked_links(case, st)",
        "page=PAGES[page], risks=(), links=asked_links(case, st)",
        PAGE,
        REAL,
        "dropped_from_a_real",
    ),
    (
        "expect: no links",
        POP,
        "page=PAGES[page], risks=asked_risks(case), links=asked_links(case, st)",
        "page=PAGES[page], risks=asked_risks(case), links=()",
        PAGE,
        REAL,
        "dropped_from_a_real",
    ),
    (
        "asked_risks: the first risk only",
        POP,
        "return tuple((lane, name) for lane, name, *_rest in case.risks)",
        "return tuple((lane, name) for lane, name, *_rest in case.risks[:1])",
        PAGE,
        REAL,
        "dropped_from_a_real",
    ),
    (
        "asked_links: the other page's links",
        POP,
        'made = st.onepager_compare_links if case.kind == "compare" else st.onepager_links',
        'made = st.onepager_links if case.kind == "compare" else st.onepager_compare_links',
        PAGE,
        REAL,
        "dropped_from_a_real",
    ),
    (
        "named links: never made",
        POP,
        "    _add_link_pairs(st, page, case)\n    return st\n",
        "    return st\n",
        PAGE,
        CASES,
        "links_case",
    ),
    (
        "named links: the row below the one named",
        POP,
        'act.edit_links(st, page, "add", key_of[a + 2], key_of[b + 2], kind)',
        'act.edit_links(st, page, "add", key_of[a + 2], key_of[b + 3], kind)',
        PAGE,
        CASES,
        "links_case",
    ),
    (
        "named links: a refused link passes in silence",
        POP,
        "        assert not refused, (case.ident, a, b, kind, said)\n",
        "",
        PAGE,
        "never_passed_over",
        "never_passed_over",
    ),
    (
        "stack: one row short",
        POP,
        "        for i in range(n):\n            if whole:",
        "        for i in range(n - 1):\n            if whole:",
        PAGE,
        CASES,
        "tall_case",
    ),
    (
        "stack: the bars do not share a day",
        POP,
        "            finish = mid + _days(self.rng.randrange(1, half + 1))",
        "            finish = mid + _days(self.rng.randrange(1, half + 1)) if i % 2 else start",
        PAGE,
        CASES,
        "tall_case",
    ),
    (
        "stack_of: every swimlane's rows",
        POP,
        "        if name == lane:\n            edges +=",
        "        if name:\n            edges +=",
        PAGE,
        CASES,
        "stack_of",
    ),
    (
        "stack_of: a shared boundary day is no overlap",
        POP,
        "edges += [(start, 1), (finish + _days(1), -1)]",
        "edges += [(start, 1), (finish, -1)]",
        PAGE,
        CASES,
        "stack_of",
    ),
    (
        "rows_between: the two ends' own swimlanes too",
        POP,
        "return sum(stack_of(case, lane) for lane in order[first + 1 : last])",
        "return sum(stack_of(case, lane) for lane in order[first : last + 1])",
        PAGE,
        CASES,
        "stack_of",
    ),
    (
        "one-row: names of one line",
        POP,
        "fits = 1.15 * NAME_ROOM <= wide <= 1.6 * NAME_ROOM and word <= NAME_ROOM / 3",
        "fits = 0.5 * NAME_ROOM <= wide <= 0.9 * NAME_ROOM and word <= NAME_ROOM / 3",
        PAGE,
        CASES,
        "one_row_case",
    ),
    (
        "one-row: two rows in a swimlane",
        POP,
        "            sheet.add(_two_line_name(sheet.rng, taken), name, start, finish)\n",
        "            lane = _two_line_name(sheet.rng, taken)\n            sheet.add(lane, name, start, finish)\n"
        "            sheet.add(lane, name + ' B', start, finish)\n",
        PAGE,
        CASES,
        "one_row_case",
    ),
    (
        "far-row: the far row is 100 days out",
        POP,
        "late = max(row[4] for row in sheet.rows) + _days(400)",
        "late = max(row[4] for row in sheet.rows) + _days(100)",
        PAGE,
        CASES,
        "far_row",
    ),
    (
        "far-row: the inside row is outside",
        POP,
        "    inside = _T0 + _days(180)\n",
        "    inside = _T0 + _days(1800)\n",
        PAGE,
        CASES,
        "far_row",
    ),
    (
        "years table: 44 years said to fit a 16:9 Timeline",
        POP,
        '    ("timeline", 44): ("11x17",),\n',
        '    ("timeline", 44): ("16x9", "11x17"),\n',
        PAGE,
        CASES,
        "years_case",
    ),
    (
        "years table: the 38-year Compare forgotten",
        POP,
        '    ("compare", 38): ("11x17",),\n',
        "",
        PAGE,
        CASES,
        "years_case",
    ),
    (
        "years: the 44-year case is 41 years",
        POP,
        '    years_case("timeline", 44)\n',
        '    years_case("timeline", 41)\n',
        PAGE,
        CASES,
        "years_case",
    ),
    (
        "years: the 38-year Compare is 35 years",
        POP,
        '    years_case("compare", 38)\n',
        '    years_case("compare", 35)\n',
        PAGE,
        CASES,
        "years_case",
    ),
    (
        "years: thirty of the forty",
        POP,
        "first, last = dt.date(2026, 1, 1), dt.date(2026 + years, 1, 1) - _days(1)",
        "first, last = dt.date(2026, 1, 1), dt.date(2026 + years - 10, 1, 1) - _days(1)",
        PAGE,
        CASES,
        "years_case",
    ),
    (
        "links: 35 rows between",
        POP,
        '        sheet.stack("Manufacturing", between, _T0, two)\n        b = list(range(mark, mark + between))',
        '        sheet.stack("Manufacturing", between - 10, _T0, two)\n        b = list(range(mark, mark + between - 10))',
        PAGE,
        CASES,
        "links_case",
    ),
    (
        "log: nothing changed",
        POP,
        '    sheet.spread("Verification Events", 160, _T0, two)\n    case("compare", "log", "one-lane-160", sheet)',
        '    sheet.spread("Verification Events", 160, _T0, two)\n    case("compare", "log", "one-lane-160", sheet, prior=tuple(sheet.rows))',
        PAGE,
        CASES,
        "log_case",
    ),
    (
        "log: the control changed everything",
        POP,
        'case("compare", "log", "fits", sheet, prior=_earlier(sheet.rng, sheet.rows, share=0.1))',
        'case("compare", "log", "fits", sheet, prior=_earlier(sheet.rng, sheet.rows, share=1.0))',
        PAGE,
        CASES,
        "log_case",
    ),
    (
        "files: one character under the cap",
        POP,
        '    body = FILE_NAME_CAP - len(".xlsx")\n',
        '    body = FILE_NAME_CAP - len(".xlsx") - 1\n',
        PAGE,
        CASES,
        "files_case",
    ),
    (
        "limits: a 499-character swimlane name",
        POP,
        "        lane = WIDEST * LANE_NAME_LIMIT\n",
        "        lane = WIDEST * (LANE_NAME_LIMIT - 1)\n",
        PAGE,
        CASES,
        "limits_case",
    ),
    (
        "limits: a 999-character item name",
        POP,
        "        sheet.add(lane, WIDEST * ITEM_NAME_LIMIT, year, year)",
        "        sheet.add(lane, WIDEST * (ITEM_NAME_LIMIT - 1), year, year)",
        PAGE,
        CASES,
        "limits_case",
    ),
    (
        "limits: the long swimlane is short",
        POP,
        '        sheet.stack(lane, 45, _T0, two)\n        sheet.scatter("Launch Site", 4, _T0, two)\n        case(kind, "limits", "widest", sheet)',
        '        sheet.stack(lane, 30, _T0, two)\n        sheet.scatter("Launch Site", 4, _T0, two)\n        case(kind, "limits", "widest", sheet)',
        PAGE,
        CASES,
        "limits_case",
    ),
    (
        "refused: AT the limit, not past it",
        POP,
        'at = made.add(WIDEST * (LANE_NAME_LIMIT + 1), "Fit Check", _T0, _T0)',
        'at = made.add(WIDEST * LANE_NAME_LIMIT, "Fit Check", _T0, _T0)',
        PAGE,
        CASES,
        "refused_case",
    ),
    (
        "refused: names the cell above",
        POP,
        "    cell = f\"{_column(head, 'swimlanename')}{at + 2}\"",
        "    cell = f\"{_column(head, 'swimlanename')}{at + 1}\"",
        PAGE,
        CASES,
        "refused_case",
    ),
    (
        "the first 648 moved: one word of the vocabulary",
        POP,
        '    "Avionics",\n    "Propulsion",',
        '    "Avionic",\n    "Propulsion",',
        PAGE,
        CASES,
        "first_648",
    ),
    (
        "the first 648 moved: a profile",
        POP,
        '    ("typical",),\n    ("long-lanes",),',
        '    ("long-lanes",),\n    ("typical",),',
        PAGE,
        CASES,
        "first_648",
    ),
    (
        "the sample is every case",
        POP,
        "    kept = first if full else first[::SAMPLE_STRIDE]",
        "    kept = first",
        PAGE,
        CASES,
        "first_648",
    ),
    (
        "the sample forgets the appended cases",
        POP,
        "    return (*kept, *(c for c in appended_cases() if c.kind == kind))",
        "    return (*kept, *(c for c in appended_cases() if c.kind == kind and full))",
        PAGE,
        CASES,
        "first_648",
    ),
    (
        "appended: not a pure function of the seed",
        POP,
        '        self.rng = random.Random(f"{SEED_0546} {name}")',
        "        self.rng = random.Random()",
        PAGE,
        CASES,
        "appended_cases_are",
    ),
    (
        "deck_expect: no change log",
        POP,
        "        changes = tuple((e.lane, e.uid, e.name, e.text) for e in log)",
        "        changes = ()",
        DECK,
        BOOK,
        "expectation_is",
    ),
    (
        "deck_expect: the removed rows are not asked for",
        POP,
        "    return tuple((lane, name) for _uid, lane, name, *_rest in (*case.rows, *gone))",
        "    return tuple((lane, name) for _uid, lane, name, *_rest in case.rows)",
        DECK,
        BOOK,
        "expectation_is",
    ),
    (
        "deck_expect: no counts",
        POP,
        '            counts[lane.lane] = tuple(s for s in said if not s.endswith(" 0"))',
        "            pass",
        DECK,
        BOOK,
        "expectation_is",
    ),
    (
        "deck_expect: zero counts stated",
        POP,
        '            counts[lane.lane] = tuple(s for s in said if not s.endswith(" 0"))',
        "            counts[lane.lane] = said",
        DECK,
        BOOK,
        "expectation_is",
    ),
    (
        "deck_expect: the page is always 16:9",
        POP,
        "    return DeckExpect(\n        page,",
        "    return DeckExpect(\n        DEFAULT_PAGE,",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: the page size is not set",
        POP,
        '    setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n    if case.kind == "compare":\n        built',
        '    if case.kind == "compare":\n        built',
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: the default page is not set",
        POP,
        '    setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n    if case.kind == "compare":\n        built',
        '    if page != DEFAULT_PAGE:\n        setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n    if case.kind == "compare":\n        built',
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: BOTH pages' settings are set",
        POP,
        '    setattr(st, PAGE_SIZE_ATTR[case.kind], page)\n    if case.kind == "compare":\n        built',
        '    st.onepager_page_size = st.onepager_compare_page_size = page\n    if case.kind == "compare":\n        built',
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: the Timeline's seam for a Compare",
        POP,
        "        built = page_compare.onepager_compare_deck(st, case.today)",
        "        built = page_timeline.onepager_deck(st, case.today)",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: the one-slide seam",
        POP,
        "        built = page_timeline.onepager_deck(st, case.today)\n    assert built is not None",
        "        built = page_timeline.onepager_layout(st, case.today)\n    assert built is not None",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: another data date",
        POP,
        "        built = page_timeline.onepager_deck(st, case.today)\n    assert built is not None",
        "        built = page_timeline.onepager_deck(st, dt.date(2026, 1, 1))\n    assert built is not None",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "adapter: the seam is called twice",
        POP,
        "    assert built is not None, case.ident\n    return layout_engine.deck_json(built), deck_expect(case, st, page)",
        '    assert built is not None, case.ident\n    built = page_compare.onepager_compare_deck(st, case.today) if case.kind == "compare" else page_timeline.onepager_deck(st, case.today)\n    return layout_engine.deck_json(built), deck_expect(case, st, page)',
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "deck: not cached",
        POP,
        "    return _deck(case, page)\n",
        "    return build_deck(case, page)\n",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "deck: cached by case alone",
        POP,
        "    return _deck(case, page)\n",
        "    return _deck(case, DEFAULT_PAGE)\n",
        DECK,
        BOOK,
        "adapter",
    ),
    (
        "owed_as: a change-log slide's faults by their kind",
        DECK,
        '    if fault.slide in log:\n        return "S2h", LOG_SLIDE\n',
        "",
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: a name under the floor is the planner's",
        DECK,
        '    "lane-name": "S2d",',
        '    "lane-name": "planner",',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: tier B is the planner's",
        DECK,
        '            return "S2i", "text_under_floor[tier B]"',
        '            return planner, "text_under_floor[label]"',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: a mark's field is the planner's",
        DECK,
        'if where.startswith("deck_marks") or re.fullmatch(r"lanes\\[\\d+\\]\\.(mark|part|more)", where):',
        'if where.startswith("deck_marks"):',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: every slide tag is S2e's",
        DECK,
        '        return (planner, "slide_tag_wrong[slide]") if where == "slide" else ("S2e", fault.kind)',
        '        return ("S2e", fault.kind)',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: a Compare's planner is S2b",
        DECK,
        "    planner = PLANNER[kind]\n    if fault.slide in log:",
        '    planner = "S2b"\n    if fault.slide in log:',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: year labels on each other are the planner's",
        DECK,
        'ROLE_OWED = {"year": "S2g", "legend": "S2d"}',
        'ROLE_OWED = {"legend": "S2d"}',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: a legend entry off the slide is the planner's",
        DECK,
        'ROLE_OWED = {"year": "S2g", "legend": "S2d"}',
        'ROLE_OWED = {"year": "S2g"}',
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "owed_as: ANY year label's fault is S2g's",
        DECK,
        "            if roles == {role}:\n",
        "            if role in roles:\n",
        DECK,
        BOOK,
        "exactly_one_stage",
    ),
    (
        "owed_as: every kind is routed by its texts' roles",
        DECK,
        "    if fault.kind in TEXT_KINDS:\n",
        "    if True:\n",
        DECK,
        BOOK,
        "exactly_one_stage",
    ),
    (
        "OWES: the chips are the planner's",
        DECK,
        '    "S2d": ("word_broken_needlessly", "legend_chip_missing", "label_not_by_own_shape"),',
        '    "S2d": ("word_broken_needlessly", "label_not_by_own_shape"),\n    "S2g": ("year_label_missing", "legend_chip_missing"),\n    "_": (),'.replace(
            '    "_": (),', ""
        ),
        DECK,
        BOOK,
        "owed_by",
    ),
    (
        "OWES: a kind owed by nobody",
        DECK,
        '        "row_twice",\n',
        "",
        DECK,
        BOOK,
        "exactly_one_stage",
    ),
    (
        "other_page: its own count",
        DECK,
        '    want = ("11x17", n11) if n16 > 1 else None',
        '    want = ("11x17", n16) if n16 > 1 else None',
        DECK,
        BOOK,
        "other_page",
    ),
    (
        "other_page: a one-slide deck is not judged",
        DECK,
        '    want = ("11x17", n11) if n16 > 1 else None\n    got = tuple(said16) if isinstance(said16, (list, tuple)) else said16\n    if got != want or',
        '    want = ("11x17", n11) if n16 > 1 else None\n    got = tuple(said16) if isinstance(said16, (list, tuple)) else said16\n    if n16 > 1 and got != want or',
        DECK,
        BOOK,
        "other_page",
    ),
    (
        "other_page: the 11 x 17 deck is not judged",
        DECK,
        "    if said11 is not None:\n",
        "    if False:\n",
        DECK,
        BOOK,
        "other_page",
    ),
    (
        "other_page: a count may be any number",
        DECK,
        "(isinstance(got, tuple) and type(got[1]) is not int)",
        "False",
        DECK,
        BOOK,
        "other_page",
    ),
    (
        "known: a swimlane that fits an empty slide is split",
        DECK,
        "            take = left if fit >= left else 0 if whole_on_empty or fit < 1 else fit\n            if take == 0:\n                slides.append(here)\n                here, room = [], zone\n                continue\n            here.append(take)",
        "            take = left if fit >= left else 0 if fit < 1 else fit\n            if take == 0:\n                slides.append(here)\n                here, room = [], zone\n                continue\n            here.append(take)",
        DECK,
        BOOK,
        "known_answers",
    ),
    (
        "known: a band has no pads",
        DECK,
        "    pads, gap = 2 * decks.LANE_PAD, decks.LANE_GAP\n    slides: list[list[int]] = []",
        "    pads, gap = 0.0, decks.LANE_GAP\n    slides: list[list[int]] = []",
        DECK,
        BOOK,
        "known_answers",
    ),
    (
        "known: the smallest label that reaches the count",
        DECK,
        "    label = max(size for size, plan in plans.items() if len(plan) == fewest)",
        "    label = min(size for size, plan in plans.items() if len(plan) == fewest)",
        DECK,
        BOOK,
        "known_answers",
    ),
    (
        "known: the count at the floor, not the fewest",
        DECK,
        "    fewest = min(len(plan) for plan in plans.values())",
        "    fewest = max(len(plan) for plan in plans.values())",
        DECK,
        BOOK,
        "known_answers",
    ),
    (
        "facts: every break is a split",
        DECK,
        '"splits": sum(1 for a, b in pairwise(bands) if a and b and a[-1] == b[0]),',
        '"splits": sum(1 for a, b in pairwise(bands) if a and b),',
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: every chip is a wrapped chip",
        DECK,
        'if e.get("kind") == "lane" and len(e.get("lines") or ()) >= 2',
        'if e.get("kind") == "lane"',
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a bare year under the marker counts as off it",
        DECK,
        "sum(1 for y in bare if not _stands_in(marker, y)),",
        "sum(1 for y in bare),",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: every bare year is the marker's",
        DECK,
        "sum(1 for y in bare if not _stands_in(marker, y)),",
        "sum(1 for y in bare if not y),",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a marker left of the band stands in it",
        DECK,
        "    return bool(x0 <= marker <= x1)\n",
        "    return bool(marker <= x1)\n",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a marker right of the band stands in it",
        DECK,
        "    return bool(x0 <= marker <= x1)\n",
        "    return bool(x0 <= marker)\n",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a band with no edge holds the marker",
        DECK,
        "    if marker is None or x0 is None or x1 is None:\n        return False\n",
        "    if marker is None:\n        return False\n    if x0 is None or x1 is None:\n        return True\n",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a marker not drawn stands in every band",
        DECK,
        "    if marker is None or x0 is None or x1 is None:\n        return False\n",
        "    if marker is None:\n        return True\n    if x0 is None or x1 is None:\n        return False\n",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: every year is a bare year",
        DECK,
        'bare = [y for y in (years[0] if years else ()) if y.get("label_x") is None]',
        "bare = [y for y in (years[0] if years else ())]",
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: a deck that states no other_page says None",
        DECK,
        '"other_page": deck.get("other_page", _UNSAID),',
        '"other_page": deck.get("other_page"),',
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "facts: the key lines are the stubs",
        DECK,
        '"key lines": sum(len(s.get("link_key", ())) for s in lists),',
        '"key lines": links["stub-out"],',
        DECK,
        BOOK,
        "hand_built_decks",
    ),
    (
        "skip: two lines name S2b",
        DECK,
        '"LODESTAR 2.3: deleted by S2c when onepager_compare_deck',
        '"LODESTAR 2.3: deleted by S2b when onepager_compare_deck',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "skip: a line that names no stage",
        DECK,
        'pytest.skip("LODESTAR 2.3: deleted by S2e when every slide carries its tag, notes and marks")',
        'pytest.skip("not yet")',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "skip: a stage nobody planned",
        DECK,
        '"LODESTAR 2.3: deleted by S2g when every year',
        '"LODESTAR 2.3: deleted by S9z when every year',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "skip: a gate that is only its skip line",
        DECK,
        '    """S2e\'s ONE line: the slide tag, the notes and the continued marks."""\n    pytest.skip("LODESTAR 2.3: deleted by S2e when every slide carries its tag, notes and marks")\n    return "S2e"\n',
        '    pytest.skip("LODESTAR 2.3: deleted by S2e when every slide carries its tag, notes and marks")\n',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "skip: a mark instead of a line",
        DECK,
        "def test_the_count_is_minimal_with_every_rule_switched_on(",
        '@pytest.mark.skip(reason="later")\ndef test_the_count_is_minimal_with_every_rule_switched_on(',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "skip: a line too long for one line",
        DECK,
        '"LODESTAR 2.3: deleted by S2h when the change log is complete on the deck"',
        '"LODESTAR 2.3: deleted by S2h when the change log is complete on the deck and nothing else is owed by it"',
        DECK,
        BOOK,
        "skip_line",
    ),
    (
        "judge_case: a deck that cannot be built is passed over",
        DECK,
        "        return Judged(case, page, deck_facts({}), {(PLANNER[case.kind], NOT_BUILT): (fault,)})",
        "        return Judged(case, page, deck_facts({}), {})",
        DECK,
        BOOK + " or cannot_be_built",
        "cannot_be_built",
    ),
    (
        "judge_deck: nothing is owed",
        DECK,
        "        owed.setdefault(owed_as(fault, log, case.kind), []).append(fault)",
        "        pass",
        DECK,
        BOOK,
        "owed_by",
    ),
]

shutil.rmtree(tree, ignore_errors=True)
tree.mkdir(parents=True)
for part in ("src", "tests", "pyproject.toml"):
    src = repo / part
    (shutil.copytree if src.is_dir() else shutil.copy)(src, tree / part)
red = holes = unlanded = 0
t00 = time.time()
for name, file, old, new, test_file, select, word in M:
    if only and not any(o in name for o in only):
        continue
    path = tree / file
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        unlanded += 1
        print(f"DID NOT LAND ({text.count(old)} anchors)  {name}")
        continue
    path.write_text(text.replace(old, new), encoding="utf-8")
    try:
        done = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                test_file,
                "-q",
                "-p",
                "no:cacheprovider",
                "-k",
                select,
                "-x",
            ],
            cwd=tree,
            capture_output=True,
            text=True,
            env={
                "PYTHONPATH": str(tree / "src"),
                "PYTHONDONTWRITEBYTECODE": "1",
                "PATH": "/usr/bin:/bin:/usr/local/bin",
            },
        )
    finally:
        path.write_text(text, encoding="utf-8")
    failed = re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", done.stdout, flags=re.M)
    hit = [f for f in failed if word in f]
    if hit:
        red += 1
        print(f"RED   {name:55s} -> {hit[0][:90]}")
    else:
        holes += 1
        tail = done.stdout.strip().splitlines()[-1:] or [done.stderr.strip()[-200:]]
        print(f"HOLE  {name:55s} failed={failed[:2]} {tail}")
print(
    f"{red + holes + unlanded} mutants: {red} red by test name, {holes} holes, {unlanded} that did not land ({time.time() - t00:.0f}s)"
)
```
