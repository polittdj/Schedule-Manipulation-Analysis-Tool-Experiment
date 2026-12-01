# LODESTAR 2.3 — stage S0b (oracle-deck) — working notes

Role: O (instruments' author). Branch `claude/lodestar-app-updates-q4xos3`.
Started: Tue Dec  1 19:31:05 UTC 2026. HEAD at start: 3c6894a1 (S0a's last commit).
No earlier S0b attempt: `git log --oneline --grep "LODESTAR 2.3 S0b"` -> empty; no build23/S0b.md before this file.

## Log (appended as each result lands)

- 19:31 UTC start. `git status --short` empty; branch correct.
- 19:31–19:42 READ (QC-2): the WHOLE contract draft (1,051 lines: RULINGS, AMENDMENTS, the table "The layout's new
  fields", "Names fixed by the lead", "The lead's changes to the stage plan"); S0a's hand-over (998 lines; scratch copy
  == committed copy, `diff` SAME); `tests/reports/page_space_oracle.py` (1,435 lines), `test_onepager_page_space.py`
  (1,573), `page_space_population.py` (519); the layout's dataclasses (`Layout`, `CompareLayout`, `Lane`, `Placed`,
  `PlacedCompare`, `SummaryBox`, `LegendEntry`, `Band`, `Tick`, `PlacedLink`, `ChangeEntry`) and `build_layout`.
- FACT (grep, 5 painters): every painter ties an item / a summary box to its band by POSITION — `L.lanes[p.lane]`
  (`lodestar_slide.js:44`, `onepager.js:130`, `onepager_compare.js:166,177`, `pptx.py:1308,1532,1555`,
  `pdf.py:1063,1162,1185`) — so on a deck slide `items[].lane` / `summaries[].lane` stay the position in THAT slide's
  `lanes`, and `Lane.index` / `Lane.color` are the whole list's (the Field contract says so).
- FACT: `tests/reports/test_onepager_page_space.py` is NOT in my row (S0a's). Its population tests are parametrised over
  `oracle.FAULT_KINDS` and call `faults(layout, expect=expect)` with no switch: any new rule that is false on today's
  one-slide layouts must therefore be OFF in `faults()` by default, and its kinds kept out of `FAULT_KINDS`.
- 19:42–19:49 THE FIELD CONTRACT, FIRST (committed 3af8d191, pushed) (appended to `docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md` as
  "### Field contract (S0b)", 119 lines). Decisions taken there, each from the contract's words (not the layout's code):
  * `items[].lane` = POSITION in the slide's `lanes` (the painters' own read); `Lane.index` / `.color` the whole list's.
  * a stub's identity is its NUMBER (`tag`), so `PlacedLink.kind` can be `stub-out` / `stub-in` and no new field
    carries the relationship type (the key line and the expectation do).
  * `summaries[]` gain `head`, `counts`, `entries[{uid, name, n}]`, `more`, `more_slide`, `more_slide_to` — DECLARED,
    and each verified against the box's own lines (an entry's lines carry its item's name and every signed day
    figure; the pointer line carries N and the slide; the lines are all accounted for) — never trusted.
  * `LogSlide`: `x0`, `x1`, `size`, `pitch`, `head_y`, `columns[{block, key, label, x0, x1}]`,
    `rows[{kind: group|entry, block, y, swimlane, color, lines|cells, continued, more, counts}]`.
  * the header edge of a deck slide (S0a's open item 1) is DERIVED by the deck oracle from the marks' own ink
    (leftmost mark of any slide, less 12 pt) — no new layout field.
  * three OPTIONAL size fields (`year_pt`, `sum_head_pt`, `caption_pt`) answer S0a's open item 2: S2i's row owns the
    layout modules only, so "text_under_floor for EVERY text ... then 0" is unreachable unless the layout states them.
  * the minimal-count hook: `onepager.LABEL_LADDER` (NEW name) and `onepager.GUTTERS` read as module attributes at call
    time by BOTH planners; a pin is two `monkeypatch.setattr` on a fresh session. (`onepager_compare.py:157-158` imports
    `FLOORS` / `EMERGENCY` by name today — the trap the contract's wording closes.)
  * tightness is judged to ONE ROW (soundness: the oracle sees the rows as drawn, the planner fits at 1.5 x L).
- 19:50 pristine copy `scratchpad/pristine23` re-verified against git: 200 files of `src/schedule_forensics/reports`,
  `src/schedule_forensics/web`, `tests/reports` (+ 2 helpers) `cmp`-equal to `git show 88fd0cf8:<file>`, 0 differ.
- 19:52 my own dump of the pristine population: `cd pristine23 && PYTHONPATH=$PWD/src python
  build23/S0b/probes/dump_pop.py $PWD build23/S0b/dumps/pristine_16x9.jsonl.gz` -> 648 cases in 61.0 s. Each line: the
  layout as `dataclasses.asdict`, the case's lanes / items / title, its risks, the SESSION's links
  (`st.onepager_links` / `st.onepager_compare_links`) and, for a Compare, the whole comparison's change log
  (`change_log(change_log_doc(st))` - the comparison engine's record, not the layout's).
- 19:53–19:56 THE SLIDE RULES in `tests/reports/page_space_oracle.py` (first cut): `OPT_IN_KINDS` = legend_chip_missing,
  year_label_missing, text_under_floor, change_not_shown, word_broken_needlessly, marking_missing - each judged ONLY when
  the caller names it: `faults(layout, also=...)` / `judge(sc, also=...)` (HOW THEY ARE SWITCHED ON: `deck_oracle.judge`
  passes `also=SLIDE_RULES` for every slide of a deck; a hand-built twin passes `also=`). `FAULT_KINDS` (what S0a's
  population tests are parametrised over) gains only `risk_missing` / `link_missing`, which need `Expect.risks` /
  `.links` and are 0 on the pristine population with both filled (below).
- 19:57 S0a's file on the new oracle: `python -m pytest tests/reports/test_onepager_page_space.py -q -p no:cacheprovider`
  -> exit 0, 63.7 s wall (72 skipped = the ONE S1b skip line; 4 more than before because `FAULT_KINDS` grew by 2).

### RED FIRST - the slide rules on the pristine population (my command, my counts)
`python build23/S0b/probes/red_slide_rules.py tests/reports/page_space_oracle.py build23/S0b/dumps/pristine_16x9.jsonl.gz`
(12.6 s; `out/red_slide_rules_v1.txt`). With NO `also=` the same 648 slides have 0 faults (incl. risks + links expected).

| rule | pristine population (648 slides) | the attack's number |
|---|---|---|
| `legend_chip_missing` | **40 slides** (19 T + 21 C), 1,259 chips (618 + 641) | 40 slides, 1,259 chips - SAME |
| `year_label_missing` | **8 slides** (3 T + 5 C), 8 bands | 8 - SAME |
| `text_under_floor` [label] | **269 slides** (120 + 149), 17,201 labels | 269 - SAME |
| `text_under_floor` [badge] (the NEW / REMOVED tags) | **147 slides**, 948 tags | 147 slides, 948 tags - SAME |
| `text_under_floor` [lane-name] | **295 slides** (141 + 154), 3,939 lines | 295 - SAME |
| `text_under_floor` [summary] (change lines) | **324 slides**, 14,598 lines | 324 - SAME |
| `text_under_floor`, every text (tier B) | **648 of 648** (legend 648, month 648, subtitle 648, caption 634, summary-head 324, link tag 56) | 648 of 648 - SAME |
| `change_not_shown` [a 2.2 pointer "in the change log"] | **93 slides, 782 boxes** | 782 boxes on 93 slides - SAME |
| `change_not_shown` [the box does not state what it shows] | 324 slides, 2,672 boxes (every box: a 2.2 box has none of the fields) | - (new) |
| `word_broken_needlessly` | **0** - 2.2 breaks NO word at all (0 of 5,356 names: `segmentation`) | 72 names / 41 slides were measured on a VARIANT, not on the pristine tree |

`word_broken_needlessly` is therefore red only where names are floored: scratch tree `build23/S0b/tree_floor` = pristine
+ 4 constant edits in `reports/onepager.py` (FLOORS -> ((10.5, 7.0),), EMERGENCY -> (10.5, 7.0), the fit loop over
FLOORS only, NAME_FLOOR = NAME_MIN = 7.0), dumped the same way (73.7 s): **103 needlessly broken words in 77 names on 44
slides** (17 T + 27 C). DIFFERS from the attack's 72 names on 41 slides (its variant also floored the title ladder and is
not reproducible here; mine is the four edits above; no rule was tuned to either number).
- 20:04 checkpoint d5ca4027 (the slide rules + the red-first table), pushed.
- 20:04–20:19 `tests/reports/deck_oracle.py` (first cut, 42 kinds) and `tests/reports/test_onepager_deck.py` (the
  hand-built deck: 3 swimlanes, 64 rows, two list slides + a change-log slide, a split swimlane, a crossing link as two
  numbered stubs + key lines, a whole link, a link not shown with its note; a registry of red twins by kind; a small
  next-fit planner written from the contract's arithmetic for the minimal-count twins).
  FIRST RUN: the clean deck GREEN at once; 101 passed, 17 failed, 1 skipped (the S2b skip line) - WIP, being worked.
- 20:19 WIP checkpoint 397735c8 (pushed). 20:19–20:23 the 17 failing twins closed, each by what the oracle SAID (no rule
  was loosened to pass a twin): 9 twins named more than one rule and now say so (`also=`), 4 were my own wrong
  arithmetic (the small planner sends a swimlane that fits an empty slide to the next slide whole, so 6.0 pt is three
  slides; a "one row free" plan that was two slides wasteful elsewhere - the oracle was right both times), 4 were
  twin construction (a second key line on a slide stands beside the first; a duplicate row belongs to its band's
  swimlane). ONE oracle change: `word_broken_needlessly` names a word broken twice ONCE.
  `python -m pytest tests/reports/test_onepager_deck.py -q` -> **119 passed, 1 skipped in 12.2 s** (the skip is the ONE
  line `pytest.skip("LODESTAR 2.3: deleted by S2b when the planner states its ladder (LABEL_LADDER)")`).
- 20:23 checkpoint fd64f8e6 (pushed): the deck twins green. Then 5 more twins (first-fit order, a whole link on a
  slide that holds neither end, a box whose stated counts are other counts, the header held to the widest mark of the
  WHOLE deck, the year rule's regularity where it alone speaks): `pytest tests/reports/test_onepager_deck.py`
  -> 123 passed, 1 skipped in 12.3 s.
- 20:26 the MUTATION run started (scratch tree `build23/S0b/tree_mut`, `probes/mutants.py`: 128 mutants, one at a time).
- 20:26–20:32 `docs/STATE/lodestar-2.3-build/check_instruments.py` and its proof in a SCRATCH CLONE
  (`probes/prove_check_instruments.sh <repo> build23/S0b/clone`, log `out/check_instruments_proof.txt`):
  **19 cases, 19 as expected** - RED (exit 1, the commit named with its lines): a builder edits a rule; deletes the
  skip line AND the assertion under it; ADDS a skip line; a LEAD-checkpoint of a builder's edit; an O stage only
  mentioned in the subject ("S2b: S0b: ..."); a look-alike ("S0bx:"); an added line that begins "++"; an instrument
  file deleted; a merge with an edit of its own. GREEN (exit 0): the real history (12 commits since d70eb7d8, 9 change an
  instrument, all O); a builder deleting ONE skip line; S0c; an arbiter; LEAD-checkpoint(S0c); non-instrument files; a
  merge taking one side whole; a clean merge of two O edits to one file; a clean merge of a skip deletion with an O
  edit. Exit 2: a range that cannot be read. Two defects of my first cut found by the proof and fixed: a diff line
  "+++ ..." was taken for a header (an added line beginning "++" went unseen), and a clean merge of two branches that
  both touch one instrument was a false violation (now judged against git's own merge of the parents:
  `git merge-tree --write-tree`, which writes unreferenced objects only).
- 20:39 MUTATION RUN v1 done (`out/mutants_v1.txt`): 128 mutants, one at a time, `pytest tests/reports/test_onepager_deck.py`
  per mutant: **124 red by test name, 3 holes, 1 mutant that did not land**. The holes, each closed by a twin that is
  red under the mutant (not by loosening anything): (1) a slide's `page_not_asked` not passed on by the deck judge ->
  `test_every_slide_of_a_deck_is_held_to_the_page_that_was_asked_for`; (2) "an entry may stand under another group"
  (the per-block check was shadowed by the per-swimlane one) -> a group that goes on in the next block without its name;
  (3) "a mark sized in LODESTAR's face alone" (the mono face is the wider for every real mark) -> a face test with wide
  capitals, and the same for a key line.
- 20:32–20:45 my own re-read of `deck_oracle.py` (QC-2 on my own file), each change with a twin:
  * `count_not_tight` now counts a band never shorter than its NAME as painted (`_name_block`, `_least`) - the first cut
    could have named a slide for not taking a swimlane whose name would not fit the room (unsound). Twin: Dallas under a
    20-line name is not named behind 288 pt; under its own name it is.
  * an entry with no Unique ID shows the dash, never an empty cell (`log_cell`) - the first cut read an empty cell as
    "no id" and passed it.
  * the change-log slide's header is held to REAL overlaps only (the first cut named a line that passed the deck's
    reserved mark column without touching anything - under the name `text_on_text`, which it was not).
  * a fault names an item as the list spells it (was the squashed key, 'TaskB24').
  * D5's two UNVERIFIED items settled as rules with twins: a list with NO Unique ID column; a date window (the pointer
    counts the swimlane's WHOLE change log; an entry of a row the window leaves off is on the change-log slide and can
    not be claimed by a box).
  `pytest tests/reports/test_onepager_deck.py -q` -> **137 passed, 1 skipped in 11.9 s**.
- 20:44–20:58 MUTATION RUN v2 done (`out/mutants_v2.txt`; the instruments at 4806dc30, sha256 deck_oracle `51e0ad53`,
  page_space_oracle `40f038a6`, test file `5b0b55ea`): **146 mutants, 145 red by test name, 1 HOLE, 0 that did not land**.
  The hole: "links: a stub of a number no link has" (a stub tagged with a number outside the operator's list is not
  told apart from one that is). To close with a twin, not by loosening.
- 20:58 the lead committed my uncommitted contract amendment (the plan's arithmetic as the oracle judges it + "How a rule
  is asked for") as `138d038a LODESTAR 2.3 LEAD-checkpoint(S0b)` for the stop hook. Tree clean at 138d038a.
- PLANNED after the run (each with a twin, then the affected mutants again): (a) `_tight` picks its unit by swimlane
  IDENTITY (the band's own name) instead of `lanes[].part` / `.more`, so the tight rule does not wait for S2e's fields
  when S2b's proof needs it; (b) the group row's "(slides k–m)" is read with a hyphen as well as the en dash.
- 21:00–21:12 after run v2, three changes, each RED FIRST by a named test on the unchanged oracle (4806dc30):
  * the HOLE closed: the old twin (a stub tagged "9") was named `stub_key_wrong` by its KEY line too, so the tag check
    could be switched off unseen. Three twins whose key line AGREES with the stub, so only the operator's list can tell:
    `a_stub_and_its_key_line_under_a_number_no_link_has`, `..._under_another_links_number`,
    `a_stub_numbered_zero_when_the_last_link_is_its_own` (a number counts from 1: Python's `asked[-1]` is not "link 0").
  * `count_not_tight` no longer reads `lanes[].part` / `.more`: the unit that begins a slide is told by the swimlanes'
    IDENTITY (a LATER part = the first band of slide k+1 is the swimlane of the last band of slide k; a FIRST part =
    alone on its slide and its swimlane heads the slide after). RED on the unchanged oracle:
    `test_the_count_is_judged_by_the_swimlanes_themselves_not_by_what_a_band_says_it_is` - with the two fields deleted
    (S2b's deck, before S2e) the split twin was NOT named (`[] == [count_not_tight slide 1]`): a split passed as "a
    whole swimlane too big". Green after: the same faults with the fields, without them, and with fields that lie.
  * a change-log group row's "(slides 1-2)" is read with a hyphen or any dash (the page oracle's pointer rule already
    was): RED `test_a_group_row_joins_its_slides_with_a_hyphen_or_a_dash_as_a_box_pointer_does` (`pointer_wrong` on a
    true line), green after; "(slides 1-3)" stays `pointer_wrong`.
  `python -m pytest tests/reports/test_onepager_deck.py -q -p no:cacheprovider` -> **146 passed, 1 skipped in 12.6 s**.
- 21:03 checkpoint 7908ca61 (pushed). Then the mutants the edits touch, re-run with FINER ones added
  (`probes/mutants.py ... "tight:" "group:" "links: a stub"`, logs `out/mutants_v3_affected.txt`, `out/mutants_v3_group.txt`):
  20 mutants -> 19 red, 1 HOLE (a first group row that does not spell its swimlane's name); a second finer mutant ->
  1 more HOLE (a first group row that says "(continued)"). Both closed, red first by twin name on the then-current
  oracle (`log_group did not name it (['pointer_wrong'])`): a first group row's IDENTITY faults (no name; says or is
  flagged "(continued)") are now `log_group`, and `pointer_wrong` is left to what the row counts (N, `more`, the slides).
  Twins: `a_first_group_row_that_does_not_name_its_swimlane`, `..._that_says_continued`, `..._flagged_as_a_continuation`.
  The 8 group mutants: 8 red, 0 holes. `pytest tests/reports/test_onepager_deck.py` -> **149 passed, 1 skipped, 12.7 s**.
- 21:08 checkpoint c9e3a4ed (pushed). 21:09–21:21 THE TESTS I COULD HAVE BROKEN, by file, one pytest process at a time,
  on the instruments as committed (page_space_oracle sha256 `40f038a6`, unchanged since run v2):
  | command (`python -m pytest <file> -q -p no:cacheprovider`) | result | runtime |
  |---|---|---|
  | `tests/reports/test_onepager_deck.py` (mine) | 149 passed, 1 skipped (the S2b line) | 12.7 s |
  | `tests/reports/test_onepager_page_space.py` (S0a's; the oracle it uses is mine now) | 229 passed, 72 skipped (S0a's S1b line) | 58.8 s (S0a: 59–64 s) |
  | `tests/reports/test_onepager_layout_rules.py test_onepager_legend_caption.py test_onepager_label_ghost.py test_onepager_label_drop.py test_onepager_log_counts.py test_onepager_painters.py` | 190 passed | 84.4 s |
  | `tests/reports/test_onepager_painters_render.py` | 33 passed | 13.6 s |
  | `tests/test_state_docs.py tests/guards/test_precommit_blocklist.py tests/test_standing_rules.py` | 110 passed | 23.5 s |
  | `tests/lodestar/test_lodestar_glyph_table_browser.py` (one browser) | 19 passed | 59.2 s |
  | `tests/lodestar/test_lodestar_page_space_browser.py` | 31 passed | 223.7 s |
  | `tests/web/test_onepager_page_space_browser.py` | 26 passed (1 third-party deprecation warning) | 227.5 s |
- 21:22 THE DECK RULES ON THE PRISTINE POPULATION (the stage row's "rows 36") - no layout draws a deck, so each one-slide
  2.2 layout is DRESSED as the one-slide deck 2.3 would hand over for it (kind, slide 1 of 1, no marks, every band a whole
  swimlane) and judged by `deck_oracle.judge` with what the CASE asks (rows, risks, links, the whole change log):
  `PYTHONPATH=pristine23/src:<repo>/tests python build23/S0b/probes/red_deck_rules.py build23/S0b/dumps/pristine_16x9.jsonl.gz`
  (4.9 s, log `out/red_deck_rules_v1.txt`):
  * `row_missing` **36 slides (18 T + 18 C): 682 = 679 rows + 3 risks** - the contract's "36 slides, 682 rows" EXACTLY.
  * `rows_too_close` 123 slides (50 T + 73 C), 1,584 faults - EVERY one at a label under 7 pt (row_h / label 1.06 to
    1.48); **0 on the 379 lists 2.2 draws at 7 pt or more** (the pair holds on every slide S2b must leave equal to 2.2's).
  * `change_missing` 6,150 on 322 Compare slides and `counts_not_once` 2,672 on 324 (a 2.2 box states none of the fields).
  * through the deck judge the slide rules give the SAME counts as by themselves: chips 1,259 on 40 slides, year 8,
    change_not_shown 3,454 (= 782 + 2,672) on 324, text_under_floor on 648.
  * NOT ONE fault of `lane_identity`, `chip_colour`, `squeeze_needed`, `label_size_differs`, `field_missing`,
    `page_size_differs` or any link rule - and they had something to judge: 165 links in 59 cases (160 drawn whole,
    5 noted), 4,097 chips (each its band's colour), 5,356 bands.
- 21:24 IS THE TIGHT COUNT'S MODEL OF A BAND TRUE OF REAL SLIDES? `probes/band_model.py` on the same dump
  (log `out/band_model_v1.txt`): the bands as drawn fill the lanes zone on 648 of 648 (sum of heights + 2-pt gaps);
  5,356 of 5,356 bands are `rows x row_h + 5`; none is shorter than its name block as the oracle counts it
  (`lines x 1.2 x name_pt + 1`); and on the 379 slides at the pair the bands at 1.5 x label never need more than the
  zone they are drawn in (room >= 0 on 379 of 379).
- 21:26 MUTATION RUN v4 started on the instruments as they stand (deck_oracle `996ef878`, page_space_oracle `40f038a6`,
  test file `694ffc0d`; the runner now works from a SNAPSHOT taken at its start): **275 mutants = 158 hand-written +
  a CENSUS of 117 - every place either oracle raises one of my faults (96 sites of deck_oracle.py, 21 of the 2.3 rules
  in page_space_oracle.py), silenced ONE AT A TIME.** A smoke run of four census mutants already found 2 holes (an
  empty deck; a slide that is neither 'list' nor 'log' - both `field_missing` sites with no twin).
- 21:27 checkpoint beba6c36 (pushed). 21:26–21:59 RUN v4 (`out/mutants_v4.txt`): the 158 hand-written mutants ALL RED
  (0 holes); of the census's first 85 sites (every `d.fault(` of deck_oracle.py) **58 red, 27 HOLES** - then the runner
  itself fell over on a mutant that was no rule's site (the one `self.out.append` every fault passes through; fixed).
  What the census showed that the hand-written mutants could not: a rule raised in SEVERAL places, and a twin that
  two of them name proves neither (the stub hole of run v2 was the first of these).
- 21:59–22:08 the 27 holes closed, none by loosening: 2 twins by kind (`a_deck_with_no_slide`,
  `a_slide_of_a_kind_the_contract_does_not_name`) and a table of 25 twins (`SITES`) each asked for the fault of ITS
  place BY ITS WORDS (kind, `where`, a phrase only that place writes):
  `test_mutation_every_place_a_deck_fault_is_raised_is_reached_by_its_own_words[...]` - 25 of 25 hit on the first
  run (checked by plain python before pytest). One oracle change, red first: a change-log slide's mark is named by the
  role a list slide's has (`deck-mark`, tier A) - it was `deck-mark:slide`, which no role filter would have matched.
  `pytest tests/reports/test_onepager_deck.py` -> **176 passed, 1 skipped in 14.1 s**.
- 21:39 the contract's "2,010 entries" reproduced: the N of 2.2's "+N ... in the change log", summed over the 782
  boxes on 93 slides = 2,010 (plain python over the pristine dump).
- 22:02 checkpoint e456a9d3 (pushed). 22:02–22:12 THE CENSUS ON THOSE FILES (`out/mutants_v5_census.txt`; deck_oracle
  `3ffcfd2b`, page_space_oracle `40f038a6`, test file `416331a1`): **116 places** (95 of deck_oracle.py, 21 of the 2.3
  rules of page_space_oracle.py), each silenced alone: **114 red by test name, 2 holes** - the two guards of
  `minimal_faults` for a deck whose label is no size of the ladder / whose column is no candidate (the same kinds are
  raised lower down when a larger label / a narrower column reaches the count). Closed by asking for them in THEIR
  words (`... which is no size of the ladder`, `... which is no candidate`).
- 22:04 the slide rules' red-first counts RE-RUN ON THE FINAL page oracle (`out/red_slide_rules_final.txt`, 10.8 s):
  identical to the first cut's - chips 40 slides / 1,259; year 8; floor label 269 slides (17,201 texts), badge 147
  (948), lane-name 295 (3,939), summary 324 (14,598), every text 648 of 648 (legend 648, month 648, subtitle 648,
  caption 634, summary-head 324, link tag 56); change 782 boxes / 93 slides (+ 2,672 boxes that state no fields);
  `word_broken_needlessly` 0 on pristine, 77 names on 44 slides on `tree_floor`; with NO `also=` 0 faults on 648.
- 22:05–22:12 A HAND-BUILT 11 x 17 DECK (was UNVERIFIED): the same list by the same builder on a 1224 x 792 page at 13 pt
  (`next_fit(13.0)` = two list slides, the 40-row swimlane split 21 + 19, and a change-log slide): **0 faults on the
  first run**; a row dropped -> `row_missing`; a split that leaves 75.5 pt -> `count_not_tight` on slide 1 only; labels
  at 6 pt -> 64 x `text_under_floor[label]`; judged against a 16:9 ask -> 2 x `page_not_asked` + `page_size_differs`.
  One of my own predictions was wrong and the oracle right (a 7-pt plan drawn at 6 pt is two slides with room: it
  named the room). `test_the_deck_rules_judge_an_11_x_17_deck_as_they_judge_a_16_9_one`.
  `pytest tests/reports/test_onepager_deck.py` -> **177 passed, 1 skipped in 13.3 s**.
