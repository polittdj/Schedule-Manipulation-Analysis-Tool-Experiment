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
- 20:58–21:03 after run v2, three changes, each RED FIRST by a named test on the unchanged oracle (4806dc30):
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
- 21:49–22:01 the 27 holes closed, none by loosening: 2 twins by kind (`a_deck_with_no_slide`,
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
- 22:02–22:12 A HAND-BUILT 11 x 17 DECK (was UNVERIFIED): the same list by the same builder on a 1224 x 792 page at 13 pt
  (`next_fit(13.0)` = two list slides, the 40-row swimlane split 21 + 19, and a change-log slide): **0 faults on the
  first run**; a row dropped -> `row_missing`; a split that leaves 75.5 pt -> `count_not_tight` on slide 1 only; labels
  at 6 pt -> 64 x `text_under_floor[label]`; judged against a 16:9 ask -> 2 x `page_not_asked` + `page_size_differs`.
  One of my own predictions was wrong and the oracle right (a 7-pt plan drawn at 6 pt is two slides with room: it
  named the room). `test_the_deck_rules_judge_an_11_x_17_deck_as_they_judge_a_16_9_one`.
  `pytest tests/reports/test_onepager_deck.py` -> **177 passed, 1 skipped in 13.3 s**.
- 22:13 checkpoint 4e3c4053 (pushed). 22:13–22:37 **THE FINAL MUTATION RUN, on the committed instruments**
  (`out/mutants_v6_final.txt`; sha256 deck_oracle `3ffcfd2b`, page_space_oracle `40f038a6`, test_onepager_deck
  `6083c713` - the files of 4e3c4053): **274 mutants - 158 hand-written and 116 fault sites silenced one at a time -
  274 RED by a test's name, 0 holes, 0 that did not land.** The road there, nothing loosened on the way:
  run v1 128 mutants / 3 holes; v2 146 / 1; the finer mutants of 21:03 2 more; the census of 21:26 27 + 2. Every
  hole was a place no twin reached ALONE, and each was closed by a twin - or by asking for the fault in its own
  words - never by an edit that made a rule say less.
- 22:25 `check_instruments.py` proven again in a scratch clone of the present history
  (`out/check_instruments_proof_final.txt`): **19 cases as expected, 0 wrong** (9 exit 1 with the commit named, 9 exit 0,
  1 exit 2); on the real history `python docs/STATE/lodestar-2.3-build/check_instruments.py` -> exit 0.

## RUNTIMES of every test module this stage touched or could break (final files; one pytest process at a time)

| module | result | runtime |
|---|---|---|
| `tests/reports/test_onepager_deck.py` (NEW, mine) | 177 passed, 1 skipped (the S2b line) | 13.3 s |
| `tests/reports/test_onepager_page_space.py` (S0a's; uses the oracle I extended) | 229 passed, 72 skipped (S0a's S1b line) | 58.8 s (S0a measured 59 to 64 s) |
| `tests/reports/test_onepager_layout_rules.py`, `_legend_caption`, `_label_ghost`, `_label_drop`, `_log_counts`, `_painters` | 190 passed | 84.4 s together |
| `tests/reports/test_onepager_painters_render.py` | 33 passed | 13.6 s |
| `tests/lodestar/test_lodestar_glyph_table_browser.py` | 19 passed | 59.2 s |
| `tests/lodestar/test_lodestar_page_space_browser.py` | 31 passed | 223.7 s |
| `tests/web/test_onepager_page_space_browser.py` | 26 passed | 227.5 s |
| `tests/test_state_docs.py`, `tests/guards/test_precommit_blocklist.py`, `tests/test_standing_rules.py` | 110 passed | 23.5 s |
| `tests/guards` and `tests/audit` whole (31 files, one process - run after the last commit of an instrument: does a new test module or a `.py` under `docs/` trip a census?) | 434 passed, 2 skipped and 106 xfailed (none of them mine: two loopback URL parameters, the audit's own xfails) | 210.9 s |
| `tests/test_windowless_subprocess.py`, `tests/ai/test_txlog_law1.py` (the subprocess census reads `src/` only: `check_instruments.py` is outside it) | 9 passed | 2.7 s |

The seven modules other than mine were run on page_space_oracle `40f038a6`, which has not changed since; none of them
imports `deck_oracle`. Statics on the files I touched: `ruff check` and `ruff format --check` clean. No file under
`src/` was touched (no mypy, no node --check owed).

## HAND-OVER (S0b -> S0c, V0 and the layout stages)

### What this stage leaves

| file | what it is |
|---|---|
| `tests/reports/page_space_oracle.py` | S0a's oracle + the 2.3 SLIDE rules. `OPT_IN_KINDS` = `legend_chip_missing`, `year_label_missing`, `text_under_floor`, `change_not_shown`, `word_broken_needlessly`, `marking_missing` - OFF unless asked for by name (`faults(layout, expect=..., also=(...))`); `risk_missing` / `link_missing` joined `FAULT_KINDS` and speak only when `Expect.risks` / `.links` are stated. It reads a deck slide's `deck_marks`, `link_key`, `lanes[].mark`, a wrapped legend entry's `lines` and the optional `year_pt` / `sum_head_pt` / `caption_pt`. |
| `tests/reports/deck_oracle.py` | the DECK rules: `judge(deck, expect) -> list[DeckFault]`, `minimal_faults(deck, expect, plan)`, `sweep_sample(decks)`, `marking_faults(pages, slides=, page=, marking=, source=)`, `DeckExpect`, `DECK_KINDS` (42). Imports the page oracle and nothing of the product. |
| `tests/reports/test_onepager_deck.py` | the hand-built clean deck (green) and every rule's twin, red by the rule's NAME; the four named teeth; the minimal-count twins; the pins of the oracle's constants to the layout's. |
| `docs/STATE/lodestar-2.3-build/check_instruments.py` | who changed an instrument file, read off the commits (`python docs/STATE/lodestar-2.3-build/check_instruments.py`; exit 1 names the commit). |
| `### Field contract (S0b)` in the contract draft | the exact JSON the rules read. The layout builds to it. |

### How a 2.3 rule is switched on (and why today's suite stays green)

- A slide rule: `oracle.faults(layout, expect=..., also=("legend_chip_missing", ...))`. With no `also` the page oracle
  judges exactly what S0a's did (648 of 648 pristine slides: 0 faults, risks and links expected). A name that is
  not an opt-in rule raises `ValueError` - a typo cannot pass as "no fault".
- A deck: `deck_oracle.judge(deck_json(deck), expect)` asks EVERY list slide for the five layout-judgeable slide
  rules (`deck_oracle.SLIDE_RULES`) and returns their faults under the page oracle's own kind names with the
  slide's number. A population test asks a stage only for what that stage owes by FILTERING on `kind`, on `where`
  (the ROLE of a `text_under_floor`; the FIELD of a `field_missing`) - never by editing the oracle.
- The ONE skip line of mine: `tests/reports/test_onepager_deck.py::test_the_planners_ladder_is_the_contracts`
  ("LODESTAR 2.3: deleted by S2b when the planner states its ladder (LABEL_LADDER)").
- `text_under_floor` tiers: A = `oracle.FLOOR_TIER_A` (`label`, `badge`, `lane-name`, `summary`, `deck-mark`,
  `link-key`); B = every other role (`legend`, `month`, `year`, `subtitle`, `caption`, `summary-head`, `tag`,
  `title`, `furniture`). A change-log slide's texts carry the roles `log-head`, `log-group`, `log-uid`,
  `log-item`, `log-change`, `title`, `subtitle`, `deck-mark` (7 pt or more by the Field contract).

### Which stage's proof needs which kind (MY READING of the stage table - the lead's to confirm; S0c's skip lines follow it)

| stage | kinds its proof turns green (population, both pages) |
|---|---|
| S2b / S2c (planner; Timeline / Compare) | `row_missing`, `row_twice`, `row_unknown`, `time_scale_differs`, `name_column_differs`, `label_size_differs`, `page_size_differs`, `lane_identity`, `chip_colour`, `rows_too_close`, `count_not_tight`, `squeeze_needed`, the five of `minimal_faults` (on the sweep sample), `text_under_floor[label, badge]`; `field_missing` of the deck's own fields, `kind`, `w`, `h`, `page_size`, `slide`, `slides` |
| S2d (names, legend, gap) | `word_broken_needlessly`, `legend_chip_missing`, `text_under_floor[lane-name]` |
| S2e (header, marks) | `slide_tag_wrong`, `continuation_note_wrong`, `part_mark_wrong`, `parts_broken`, `title_size_differs`, `subtitle_size_differs`, `text_under_floor[deck-mark]`, `header_short_of_edge` against the deck's marks; `field_missing` of `deck_marks`, `lanes[].mark / .part / .more` |
| S2f (links) | `link_not_shown`, `link_shown_twice`, `link_half_shown`, `stub_misplaced`, `stub_key_wrong`, `link_not_asked`, `link_note_wrong`, `text_under_floor[link-key]`; `field_missing` of `link_key` |
| S2g (year labels) | `year_label_missing` |
| S2h (change log) | `change_missing`, `change_twice`, `change_unknown`, `change_misstated`, `pointer_wrong`, `counts_not_once`, `log_cell`, `log_rows`, `log_group`, `slide_order`, `change_not_shown`, `text_under_floor[summary]` and every text of a change-log slide (`log-head`, `log-group`, `log-uid`, `log-item`, `log-change`, its `title`, `subtitle`, `deck-mark`) |
| S2i (the raise) | `text_under_floor`, every other role (tier B) |
| S3d / S3e (the writers) | `marking_missing` (`deck_oracle.marking_faults` on each export's pages) |

`count_not_tight` does NOT read `lanes[].part` / `.more` (it tells the unit from the swimlanes' identity), so S2b's
proof does not wait for S2e's fields; `parts_broken` / `part_mark_wrong` do read them and are S2e's.

### What S0c fills and calls (the deck adapter is S0c's)

- `DeckExpect(page, title, rows, risks, links, changes, counts)`: `page` the size by NAME (`"16x9"` / `"11x17"`);
  `rows` every row as `(swimlane, name)` in the list's own order (a Compare: the current rows, then the prior rows
  the current list no longer has) - THE ORDER IS LOAD-BEARING: a band's `index` is its swimlane's place in it
  (rows, then risks), true of 648 of 648 pristine slides; `risks` as `(swimlane, name)`; `links` as
  `(pred key, succ key, type)` in the order made (a link's NUMBER is its place, from 1); `changes` the whole
  comparison's change log as `(swimlane, uid, name, text)` - my dump took it as
  `[(e.lane, e.uid, e.name, e.text) for e in onepager_compare.change_log(page_compare.change_log_doc(st))]`
  (`build23/S0b/probes/dump_pop.py`), `None` on a Timeline; `counts` optional (`{swimlane: ("slipped 2", ...)}`).
- The minimal-count hook: `plan(label, column)` = `monkeypatch.setattr(onepager, "LABEL_LADDER", (label,))`,
  `monkeypatch.setattr(onepager, "GUTTERS", (column,))`, a FRESH session, the seam, `deck_json`. Then
  `deck_oracle.minimal_faults(deck, expect, plan)`: 105 pinned decks, EACH judged; `[]` is the pass.
- The default SAMPLE: `deck_oracle.sweep_sample(cases that paginate, in population order)` = `SWEEP_SAMPLE` (4)
  of them, evenly spaced, the first and the last included; `LODESTAR_DECK_SWEEP=full` in the environment runs
  every paginating deck. The sweep's runtime is UNKNOWN until a planner exists (105 deck builds + 105 judgements
  a deck; one judgement of my 3-slide hand-built deck takes 7.8 ms, measured - the builds will dominate).
- `Deck.other_page` is NOT judged by the deck oracle (D9's list does not name it, and its `n` is the OTHER
  page's count): the adapter builds both pages, so `deck16.other_page == ("11x17", len(deck11.slides))` when
  the 16:9 deck has more than one slide, else `None`, is one line there - if the lead wants it held.
- A ONE-slide deck paints no mark (`deck_marks == []`) and is still asked for `row_h >= 1.5 x label_pt`.

### What a builder must know (each of these is a rule with a twin)

- A slide of a deck that carries `deck_marks` is REFUSED by the page oracle on its own (`header_short_of_edge
  [deck_marks]`): its header's edge is the deck's (`Expect.header_x1`), which `deck_oracle.judge` derives - the
  leftmost ink of ANY mark on ANY slide, less 12 pt (`MARK_GAP`).
- A deck mark and a key line are sized in BOTH faces a painter sets them in (IBM Plex Mono / Helvetica; the
  legend's faces for a key line) and judged as wide as the wider.
- `lanes[].lines` spell the name and then the mark; `lanes[].name` is the swimlane's own name always.
- A stub's `tag` is the link's NUMBER (its place in the operator's list, from 1) and its key line's `number` is
  the same; a stub and key under a number no link has, under another link's number, or under 0 are each named.
- A box states what it shows (`head`, `counts`, `entries[{uid, name, n}]`, `more`, `more_slide`,
  `more_slide_to`): `len(lines) == head + sum(n) + (1 if more else 0)`; the pointer is ONE line, the last.
- The change-log slide: an entry with no Unique ID shows the dash (`deck_oracle.NO_ID`), never an empty cell; a
  group that goes on in another block or slide begins there with `<name> (continued)`, `continued: true`.

### DIFFERS FROM THE CONTRACT (its numbers are testimony; each of these is mine, by my command)

Reproduced EXACTLY (`python build23/S0b/probes/red_slide_rules.py tests/reports/page_space_oracle.py
build23/S0b/dumps/pristine_16x9.jsonl.gz`, and `red_deck_rules.py` on the same dump): chips 40 slides / 1,259;
year 8 slides; floor - labels 269, tags 147, names 295, change lines 324, every text 648 of 648; change 782 boxes
on 93 slides, 2,010 entries; rows 36 slides, 682. What differs:

1. `word_broken_needlessly` is **0 on the pristine tree** (2.2 breaks no word at all: 0 of 5,356 names). The
   attack's "72 names" (41 slides) is of a VARIANT it did not keep; on mine (pristine + names floored at 7 pt, four
   constant edits, `build23/S0b/tree_floor`) it is **103 broken words in 77 names on 44 slides**. Nothing was tuned
   to either number.
2. "rows 36 slides, 682 rows" is 679 rows AND 3 risks.
3. `change_not_shown` also names every box that does not STATE what it shows (2,672 boxes on 324 slides): the
   fields are the Field contract's, so every 2.2 box is red until S2h - beside the 782 with the old pointer.
4. The COUNT is judged tight **to one row** (a slide is named only when the next unit and a further row at 1.5 x L
   fit), a band is never counted shorter than its name as painted, and a break a whole link would newly cross is
   not judged. The contract's sentence has no tolerance; the oracle sees rows as drawn, not as the planner fits them.
5. Kinds beyond the literal list of D9, each from a sentence of the contract: `rows_too_close` (D2's pair - without
   it a planner reaches a smaller count by squeezing: the tooth "all fits"), `pin_not_kept` and
   `floor_plan_faulty` (what keeps the minimal rule from passing on a planner that ignores or fakes its pin),
   `squeeze_needed` ("no painter's squeeze"), `log_cell` / `log_rows` / `log_group` (a `LogSlide` is no layout
   the page oracle reads), `row_unknown` / `change_unknown` / `link_not_asked` (nothing drawn that was not asked),
   `field_missing`, `slide_order`.
6. `risk_missing` and `link_missing` are ordinary (default-on) kinds of the page oracle that speak only when the
   expectation states risks / links - so S0a's population tests are untouched until S0c fills them in.

### OPEN FOR THE LEAD

1. **Names I had to fix beyond the lead's table** (all in the Field contract): `onepager.LABEL_LADDER` (the
   minimal-count hook reads it beside the existing `GUTTERS`); the optional `year_pt`, `sum_head_pt`, `caption_pt`
   (S0a's open item 2 - without them S2i's "every text" proof has nothing to move); the header's edge on a deck
   derived from the marks with a 12-pt gap (S0a's open item 1); a `LogSlide`'s `x0`, `x1`, `size`, `pitch`,
   `head_y`; a key line's `number` and `size`; a box's `head`, `counts`, `entries`, `more`, `more_slide`,
   `more_slide_to`; a wrapped legend entry's line pitch (`legend_pt + 4.5`).
2. **`Deck.other_page` is judged by nothing** (not in D9; its `n` needs the other page's deck). One line in S0c's
   adapter would hold it - say if it should.
3. **A risk legend entry with no risk on the slide** (D4: 7 of 35 prototype slides; ruling 5 reads the legend as
   "what THAT slide draws") has no rule: D9's list names only the chips. Not added - the stage row says "exactly
   the list".
4. **The subtitle's TEXT** is not held equal across a deck's slides (D9 lists its SIZE); the title's is, by
   `Expect.title`.
5. **A legend wrapped short of the page's edge** still has no rule (S0a's open item 3).
6. **The kind -> stage table above is my reading** of the stage plan; S0c's skip lines will follow it.
7. `check_instruments.py` judges a merge against `git merge-tree --write-tree` of its parents (git 2.38 or newer;
   it writes unreferenced objects, nothing else). Two LEAD-checkpoints of this stage are in the range (6d1cf814
   changed `page_space_oracle.py`, 138d038a the contract): both pass as the lead's checkpoint of an O stage.
8. **Tier A holds the texts 2.3 adds** (`deck-mark`, `link-key`) and a change-log slide's texts are held at 7 pt
   from the stage that draws them: ruling 1 names tier A as "labels, tags, swimlane names, change lines" only.

### UNVERIFIED (what would settle each)

1. **No layout draws a deck.** Every verdict on a deck of several slides rests on hand-built decks and on a small
   next-fit planner written from the contract's arithmetic; on REAL geometry the deck rules have only judged the
   648 pristine slides dressed as one-slide decks. Settled when S2b/S2c un-skip S0c's population tests - the first
   red there is either the layout's fault or a DISPUTE for an arbiter.
2. **The minimal-count hook** (`LABEL_LADDER` / `GUTTERS` patched at call time on a fresh session through the
   seam) has never met a real planner; `test_the_planners_ladder_is_the_contracts` is skipped until S2b.
3. **The sweep's runtime** on real decks (105 builds a deck; default sample 4 decks).
4. **`count_not_tight` against a real planner's own minimums**: the band model is true of 5,356 real bands, but a
   planner that legitimately needs more room for a band than `rows x 1.5 L + 5` (and its name) would be named
   by a rule that is judged to one row only.
5. **`marking_faults`** has only read hand-built furniture boxes; no exporter's proof feeds it before S3d/S3e.
6. **11 x 17 on REAL geometry**: the deck rules judge a hand-built 11 x 17 deck clean and name its breaks
   (`test_the_deck_rules_judge_an_11_x_17_deck_as_they_judge_a_16_9_one`), but no real 11 x 17 slide exists
   before S1a - the pristine dressing above is 16:9 only.

## THE PROBES (the scratch directory is not durable: their sources, as run)

All paths are relative to the session's scratch directory; `pristine23` is `git archive 88fd0cf8` (200 files
`cmp`-equal to git), `<repo>` the working tree. The dumps are rebuilt by the first command in about a minute.

```
# 1. the pristine population, dumped once (648 cases; 61 s)
cd pristine23 && PYTHONPATH=$PWD/src python ../build23/S0b/probes/dump_pop.py $PWD ../build23/S0b/dumps/pristine_16x9.jsonl.gz
# 2. the slide rules, red first (10.8 s) - and on the names-at-the-floor variant
PYTHONPATH=pristine23/src python build23/S0b/probes/red_slide_rules.py <repo>/tests/reports/page_space_oracle.py build23/S0b/dumps/pristine_16x9.jsonl.gz
# 3. the deck rules on the same slides dressed as one-slide decks (4.9 s); the band model
PYTHONPATH=pristine23/src:<repo>/tests python build23/S0b/probes/red_deck_rules.py build23/S0b/dumps/pristine_16x9.jsonl.gz
PYTHONPATH=pristine23/src:<repo>/tests python build23/S0b/probes/band_model.py build23/S0b/dumps/pristine_16x9.jsonl.gz
# 4. the mutants (a scratch copy of the working tree's src + tests; one pytest process at a time; about 25 min)
python build23/S0b/probes/mutants.py build23/S0b/tree_mut <repo> [name-substring ...]
# 5. check_instruments.py, proven in a scratch clone (19 cases)
bash build23/S0b/probes/prove_check_instruments.sh <repo> build23/S0b/clone
```

The names-at-the-floor variant `build23/S0b/tree_floor` is the pristine tree with FOUR edits of
`src/schedule_forensics/reports/onepager.py`: `FLOORS = ((10.5, 7.0),)`; `EMERGENCY = (10.5, 7.0)`;
`NAME_FLOOR, NAME_MIN, NAME_STEP, NAME_PITCH = 7.0, 7.0, 0.5, 1.2`; and the fit loop
`for row_min, label_min in FLOORS:` (was `(*FLOORS, EMERGENCY)`).

### `build23/S0b/probes/dump_pop.py`

```python
"""S0b: build the page-space population on a tree and DUMP, per case, the layout as the JSON the
browser receives plus what the 2.3 rules are judged against - written from the CASE and the
product's non-layout records (the session's links, the comparison's change log), never from the
layout under test.

Usage: PYTHONPATH=<tree>/src python dump_pop.py <tree> <out.jsonl.gz>
Line: {"ident","kind","layout","lanes","items","title","risks","links","changes"}
"""
import dataclasses
import gzip
import json
import os
import sys
import time

tree, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(tree, "tests"))
import schedule_forensics  # noqa: E402

assert os.path.realpath(schedule_forensics.__file__).startswith(os.path.realpath(tree)), (
    schedule_forensics.__file__, tree)
from reports import page_space_population as pop  # noqa: E402
from schedule_forensics.reports import onepager_compare as oc  # noqa: E402
from schedule_forensics.web import onepager as page_timeline  # noqa: E402
from schedule_forensics.web import onepager_compare as page_compare  # noqa: E402

t0 = time.time()
n = 0
with gzip.open(out, "wt", encoding="utf-8") as fh:
    for case in (*pop.timeline_cases(), *pop.compare_cases()):
        st = pop.session(case)
        if case.kind == "timeline":
            lay = page_timeline.onepager_layout(st, case.today)
            links = [(ln.pred, ln.succ, ln.kind) for ln in st.onepager_links]
            changes = None
        else:
            lay = page_compare.onepager_compare_layout(st, case.today)
            links = [(ln.pred, ln.succ, ln.kind) for ln in st.onepager_compare_links]
            full = page_compare.change_log_doc(st)
            changes = [(e.lane, e.uid, e.name, e.text) for e in oc.change_log(full)]
        ex = pop.expect(case, st)
        fh.write(json.dumps({
            "ident": case.ident, "kind": case.kind, "layout": dataclasses.asdict(lay),
            "lanes": list(ex.lanes), "items": [list(i) for i in ex.items], "title": ex.title,
            "risks": [[r[0], r[1]] for r in case.risks], "links": links, "changes": changes,
        }) + "\n")
        n += 1
print(f"{n} cases dumped from {tree} in {time.time() - t0:.1f}s -> {out}")
```

### `build23/S0b/probes/red_slide_rules.py`

```python
"""S0b red-first: the 2.3 slide rules on a DUMP of the population (dump_pop.py), judged by an
oracle loaded from a FILE. Counts per rule: faults, slides; text_under_floor per role;
change_not_shown per reason.

Usage: python red_slide_rules.py <oracle.py> <dump.jsonl.gz> [--json out.json]
(run with PYTHONPATH=<any tree>/src - the oracle imports the advance tables only)
"""
import collections
import gzip
import importlib.util
import json
import sys
import time

oracle_path, dump = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("s0b_oracle", oracle_path)
oracle = importlib.util.module_from_spec(spec)
sys.modules["s0b_oracle"] = oracle
spec.loader.exec_module(oracle)

RULES = [k for k in oracle.OPT_IN_KINDS if k != "marking_missing"]
t0 = time.time()
faults = collections.Counter()
slides = collections.defaultdict(set)
n = collections.Counter()
default_faults = collections.Counter()
squeeze = collections.Counter()
for line in gzip.open(dump, "rt", encoding="utf-8"):
    rec = json.loads(line)
    lay, kind, ident = rec["layout"], rec["kind"], rec["ident"]
    n[kind] += 1
    ex = oracle.Expect(tuple(rec["lanes"]), tuple(tuple(i) for i in rec["items"]), rec["title"],
                       page=(lay["w"], lay["h"]), risks=tuple(tuple(r) for r in rec["risks"]),
                       links=tuple(tuple(x) for x in rec["links"]))
    for f in oracle.faults(lay, expect=ex):
        default_faults[(kind, f.kind)] += 1
    for f in oracle.faults(lay, expect=ex, also=RULES):
        if f.kind not in oracle.OPT_IN_KINDS:
            continue
        key = f.kind
        if f.kind == "text_under_floor":
            key = f"text_under_floor[{f.where}]"
        elif f.kind == "change_not_shown":
            why = ("old pointer" if "points at the change log" in f.detail else
                   "fields not stated" if "does not state" in f.detail else "other")
            key = f"change_not_shown[{why}]"
        faults[(kind, key)] += 1
        slides[(kind, key)].add(ident)
        slides[(kind, f.kind)].add(ident)
    for a in oracle.advisories(lay):
        if a.kind in ("reserve_short", "inside_overflow"):
            squeeze[(kind, a.kind)] += 1
            slides[(kind, "ADV " + a.kind)].add(ident)
print(f"cases: {dict(n)}  ({time.time() - t0:.1f}s)  oracle: {oracle_path}")
print("default-on faults (expect incl. risks + links):", dict(default_faults) or "none")
for (kind, key), c in sorted(faults.items()):
    print(f"  {kind:8s} {key:44s} faults {c:6d}  slides {len(slides[(kind, key)]):4d}")
print("slides per KIND:")
for k in oracle.OPT_IN_KINDS:
    t, c = len(slides[("timeline", k)]), len(slides[("compare", k)])
    print(f"  {k:26s} timeline {t:4d}  compare {c:4d}  total {t + c:4d}")
print("advisories a painter would squeeze on:",
      {f"{k[0]}:{k[1]}": (v, len(slides[(k[0], "ADV " + k[1])])) for k, v in squeeze.items()} or "none")
if "--json" in sys.argv:
    out = sys.argv[sys.argv.index("--json") + 1]
    json.dump({f"{k[0]}:{k[1]}": {"faults": v, "slides": len(slides[k])} for k, v in faults.items()},
              open(out, "w"), indent=1, sort_keys=True)
```

### `build23/S0b/probes/red_deck_rules.py`

```python
"""S0b red-first: the DECK rules on a DUMP of the population (dump_pop.py). No layout draws a
deck yet, so each one-slide 2.2 layout is DRESSED as the one-slide deck 2.3 would hand over
for it (kind, slide 1 of 1, no marks, no key lines, every band a whole swimlane) and judged by
deck_oracle.judge with what the CASE asks: its rows, risks, links and - on a Compare - the
whole comparison's change log. Counts per deck kind: faults, slides; and what of the
row_missing rows are.

Usage: PYTHONPATH=<any tree>/src:<repo>/tests python red_deck_rules.py <dump.jsonl.gz>
"""
import collections
import gzip
import json
import re
import sys
import time

from reports import deck_oracle as decks
from reports import page_space_oracle as oracle

dump = sys.argv[1]
t0 = time.time()
faults = collections.Counter()
slides = collections.defaultdict(set)
n = collections.Counter()
missing_rows = collections.Counter()
close = []
links = collections.Counter()
chips = collections.Counter()
for line in gzip.open(dump, "rt", encoding="utf-8"):
    rec = json.loads(line)
    lay, kind, ident = rec["layout"], rec["kind"], rec["ident"]
    n[kind] += 1
    slide = dict(lay) | {"kind": "list", "slide": 1, "slides": 1, "deck_marks": [],
                         "link_key": [], "page_size": "16x9"}
    slide["lanes"] = [dict(b) | {"mark": "", "part": 0, "more": False} for b in lay["lanes"]]
    deck = {"page_size": "16x9", "slides": [slide], "label_pt": lay["label_pt"],
            "lane_col_x1": lay["lane_col_x1"], "links": [], "notes": [], "other_page": None,
            "link_notes": list(lay.get("link_notes", ()))}
    changes = None if rec["changes"] is None else tuple(tuple(c) for c in rec["changes"])
    ask = decks.DeckExpect("16x9", rec["title"], tuple(tuple(i) for i in rec["items"]),
                           tuple(tuple(r) for r in rec["risks"]),
                           tuple(tuple(x) for x in rec["links"]), changes)
    for f in decks.judge(deck, ask):
        key = f.kind
        if f.kind == "text_under_floor":
            key = "text_under_floor (a slide rule)"
        faults[(kind, key)] += 1
        slides[(kind, key)].add(ident)
        if f.kind == "row_missing":
            asked, drawn = map(int, re.search(r"asked for (\d+) time\(s\) and drawn (\d+)", f.detail).groups())
            missing_rows[(kind, "risk" if "the risk" in f.detail else "row")] += asked - drawn
        if f.kind == "rows_too_close":
            close.append((ident, lay["label_pt"], lay["row_h"], f.where))
    links["asked"] += len(rec["links"])
    links["cases with links"] += bool(rec["links"])
    links["drawn whole"] += len(lay.get("links", ()))
    links["notes"] += len(lay.get("link_notes", ()))
    bands = {b["name"]: b["color"] for b in lay["lanes"]}
    for e in lay["legend"]:
        if e["kind"] == "lane" and e["label"] in bands:
            chips["chips"] += 1
            chips["chip colour == band colour"] += e["color"] == bands[e["label"]]
    chips["bands"] += len(bands)
    chips["distinct lanes[].index == range"] += [b["index"] for b in lay["lanes"]] == sorted(
        b["index"] for b in lay["lanes"])
print(f"cases: {dict(n)}  ({time.time() - t0:.1f}s)")
print("what the green rules had to judge:", dict(links), dict(chips))
own = set(decks.DECK_KINDS)
for (kind, key), c in sorted(faults.items(), key=lambda kv: (kv[0][1] not in own, kv[0][1], kv[0][0])):
    mark = "DECK " if key in own else "slide"
    print(f"  {mark} {kind:8s} {key:36s} faults {c:6d}  slides {len(slides[(kind, key)]):4d}")
print("row_missing by what is missing:", dict(missing_rows))
print("row_missing slides:", len(slides[("timeline", "row_missing")]), "+",
      len(slides[("compare", "row_missing")]))
print("rows_too_close:", len(close), "fault(s);",
      "label_pt >= 7:", sum(1 for c in close if c[1] >= 7.0 - 1e-9),
      "| ratio row_h/label min..max:",
      (min(c[2] / c[1] for c in close), max(c[2] / c[1] for c in close)) if close else None)
for c in close[:6]:
    print("   ", c)
```

### `build23/S0b/probes/band_model.py`

```python
"""S0b: is the deck oracle's model of a band's height true of REAL slides? On every pristine
one-slide layout: the bands as drawn fill the lanes zone (sum of heights + 2-pt gaps), a band
is rows x row_h + 5 or its name block, and at the least pitch (1.5 x label) the bands never
need MORE than the zone they are drawn in (room >= 0) wherever row_h >= 1.5 x label.

Usage: PYTHONPATH=<any tree>/src:<repo>/tests python band_model.py <dump.jsonl.gz>
"""
import collections
import gzip
import json
import sys

from reports import deck_oracle as decks

tally = collections.Counter()
worst = []
for line in gzip.open(sys.argv[1], "rt", encoding="utf-8"):
    rec = json.loads(line)
    lay = rec["layout"]
    label, row_h = lay["label_pt"], lay["row_h"]
    bands = decks._bands(1, lay)
    zone = lay["lanes_y1"] - lay["lanes_y0"]
    drawn = sum(b.y1 - b.y0 for b in bands) + (len(bands) - 1) * decks.LANE_GAP
    tally["slides"] += 1
    tally["bands fill the zone (0.01)"] += abs(drawn - zone) <= 0.01
    for b in bands:
        tall = b.y1 - b.y0
        by_rows = b.lane["rows"] * row_h + 2 * decks.LANE_PAD
        tally["bands"] += 1
        tally["band == rows x row_h + 5"] += abs(tall - by_rows) <= 0.01
        tally["band == its name block (taller than its rows)"] += (
            abs(tall - decks._name_block(b)) <= 0.01 and tall > by_rows + 0.01)
        tally["band neither"] += (abs(tall - by_rows) > 0.01
                                  and abs(tall - decks._name_block(b)) > 0.01)
        tally["band shorter than its name block"] += tall < decks._name_block(b) - 0.01
    if label >= 7.0 - 1e-9 and row_h >= 1.5 * label - 1e-6:
        least = 1.5 * label
        used = sum(decks._least(lay, b, least) for b in bands)
        room = zone - used - (len(bands) - 1) * decks.LANE_GAP
        tally["slides at the pair"] += 1
        tally["room >= 0 at the least pitch"] += room >= -0.01
        if room < -0.01:
            worst.append((round(room, 2), rec["ident"]))
for k, v in tally.items():
    print(f"  {k:48s} {v}")
print("room < 0:", sorted(worst)[:8])
```

### `build23/S0b/probes/mutants.py`

```python
"""S0b: do the deck oracle's own tests have TEETH? ONE mutation of an instrument at a time on a
scratch tree (the working tree's src + tests), tests/reports/test_onepager_deck.py run, and the
tests that go red listed BY NAME. A mutant that turns nothing red is a HOLE.

Usage: python mutants.py <scratch tree> <repo> [name-substring ...]
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

tree, repo = Path(sys.argv[1]), Path(sys.argv[2])
only = sys.argv[3:]
DECK = "tests/reports/deck_oracle.py"
PAGE = "tests/reports/page_space_oracle.py"
TEST = "tests/reports/test_onepager_deck.py"
FILES = (DECK, PAGE, TEST)

APPEND = "        self.out.append(DeckFault(slide, kind, where, detail))\n"
MUTANTS = []
DECK_SRC = (repo / DECK).read_text(encoding="utf-8")
PAGE_SRC = (repo / PAGE).read_text(encoding="utf-8")
kinds = re.search(r"DECK_KINDS: tuple\[str, \.\.\.\] = \((.*?)\n\)\n", DECK_SRC, re.S).group(1)
DECK_KINDS = re.findall(r'^    "(\w+)",', kinds, re.M)
DIRECT = ("count_not_minimal", "label_not_largest", "column_not_narrowest", "pin_not_kept",
          "floor_plan_faulty")
for kind in DECK_KINDS:
    if kind in DIRECT:
        MUTANTS.append((f"deck rule silenced: {kind}", DECK, f'DeckFault(0, "{kind}"',
                        'DeckFault(0, "silenced"', None))
    elif kind == "marking_missing":
        MUTANTS.append(("deck rule silenced: marking_missing (the pages' strips)", DECK,
                        "        for f in oracle.marking_faults(h, list(boxes), marking=marking, source=source):\n",
                        "        for f in ():\n", 1))
    else:
        MUTANTS.append((f"deck rule silenced: {kind}", DECK, APPEND,
                        f'        if kind != "{kind}":\n    {APPEND}', 1))
for kind in ("text_under_floor", "band_below_legend", "off_slide", "text_on_text",
             "header_short_of_edge", "page_not_asked"):
    MUTANTS.append((f"a slide's fault not passed on: {kind}", DECK, APPEND,
                    f'        if kind != "{kind}":\n    {APPEND}', 1))
opt = re.search(r"OPT_IN_KINDS: tuple\[str, \.\.\.\] = \((.*?)\n\)\n", PAGE_SRC, re.S).group(1)
for kind in re.findall(r'^    "(\w+)",', opt, re.M):
    MUTANTS.append((f"slide rule off: {kind}", PAGE, f'    if "{kind}" in asked:\n', "    if False:\n", 1))

MUTANTS += [
    # ── the deck oracle, weakened ──
    ("the 2.3 slide rules not asked for", DECK, "also=SLIDE_RULES)", "also=())", 1),
    ("the deck does not state the header's edge", DECK, "header_x1=edge)", "header_x1=None)", 1),
    ("the header's edge from the NARROWEST mark", DECK,
     "    edge = min(inks) - MARK_GAP if inks else None\n", "    edge = max(inks) - MARK_GAP if inks else None\n", 1),
    ("the header's edge with no gap asked", DECK, "MARK_GAP = 12.0\n", "MARK_GAP = 0.0\n", 1),
    ("the months and years not compared", DECK, "        for name in ticks:\n", "        for name in ():\n", 1),
    ("a risk counted as a row", DECK, 'drawn[_get(item, "kind") == "risk"]', "drawn[False]", 1),
    ("a part need only be numbered on", DECK,
     "            if not (part == pp + 1 and first and last and pm is True):\n",
     "            if not (part == pp + 1):\n", 1),
    ("a whole link need not have its ends on its slide", DECK,
     "            if p_on != whole or s_on != whole:\n", "            if False:\n", 1),
    ("a stub need not touch its item", DECK, "    if not touching:\n", "    if False:\n", 1),
    ("a key need not name the other end's slide", DECK,
     '    if there is None or _squash(f"{word} slide {there}:") not in squashed:\n', "    if False:\n", 1),
    ("a key may name other slides", DECK,
     "    if there is not None and any(int(n) != there for n in named):\n", "    if False:\n", 1),
    ("a key need not carry the names", DECK,
     "            if not part or _squash(part) not in squashed:\n", "            if False:\n", 1),
    ("a box line's figures not checked", DECK,
     "            if options and not any(all(fig in own for fig in figs) for figs in options):\n",
     "            if False:\n", 1),
    ("a change-log row's text not checked", DECK, "            elif (uid, item) in texts:\n", "            elif False:\n", 1),
    ("the pointer's slide not checked", DECK,
     "        if more and (not rows_on or (m, m_to) != (rows_on[0], rows_on[-1])):\n", "        if False:\n", 1),
    ("the pointers' sum not checked", DECK, "    if total != len(logged):\n", "    if False:\n", 1),
    ("the counts' words not checked", DECK, "                if lost:\n", "                if False:\n", 1),
    ("the counts need not be stated exactly once", DECK, "            if len(said) != 1:\n", "            if len(said) > 1:\n", 1),
    ("the notes need not be one per link not shown", DECK, "    if len(notes) != unshown:\n", "    if len(notes) < unshown:\n", 1),
    ("a slide's own note need not be the deck's", DECK,
     '            elif where == "slide" and note not in notes:\n', "            elif False:\n", 1),
    ("a note may say is on slide", DECK,
     '            if "is on slide" in " ".join(note.split()).casefold():\n', "            if False:\n", 1),
    ("an entry may stand under another group", DECK,
     "            if group_of.get(block) != key:\n", "            if False:\n", 1),
    ("a group row may end a block", DECK,
     '    for block, (_end, kind, where) in last.items():\n        if kind == "group":\n',
     '    for block, (_end, kind, where) in last.items():\n        if False:\n', 1),
    ("a row may leave the table's zone", DECK,
     "        if ink0 < top - EPS or ink1 > foot + EPS:\n", "        if False:\n", 1),
    ("rows may overlap", DECK, "        if block in last and ink0 < last[block][0] - EPS:\n", "        if False:\n", 1),
    ("the stated pitch not checked", DECK,
     "        if row_h is None or row_h < least - EPS:\n", "        if False:\n", 1),
    ("tight: no row of margin", DECK,
     "        if need + bring + least <= room + EPS:\n", "        if need + bring <= room + EPS:\n", 1),
    ("tight: two rows of margin", DECK,
     "        if need + bring + least <= room + EPS:\n", "        if need + bring + 2 * least <= room + EPS:\n", 1),
    ("tight: the legend a unit brings ignored", DECK,
     "        bring = _brings(slide, nxt, unit, items, new_band=not later)\n",
     "        bring = 0.0 if _brings(slide, nxt, unit, items, new_band=not later) is not None else None\n", 1),
    ("tight: the unit told by what a band says of itself", DECK,
     "        later = unit.key == bands[-1].key\n        first = len(after) == 1 and bool(beyond) and beyond[0].key == unit.key\n",
     "        later = (_int(unit.lane, \"part\") or 0) > 0\n        first = not later and _get(unit.lane, \"more\") is True\n", 1),
    ("tight: no band is a later part", DECK,
     "        later = unit.key == bands[-1].key\n", "        later = False\n", 1),
    ("tight: no band is a first part", DECK,
     "        first = len(after) == 1 and bool(beyond) and beyond[0].key == unit.key\n", "        first = False\n", 1),
    ("tight: a first part need not go on beyond its slide", DECK,
     "        first = len(after) == 1 and bool(beyond) and beyond[0].key == unit.key\n", "        first = len(after) == 1\n", 1),
    ("tight: a later part is a new band", DECK,
     "            need = rows * least if later else _least(nxt, unit, least, rows) + LANE_GAP\n",
     "            need = _least(nxt, unit, least, rows) + LANE_GAP\n", 1),
    ("tight: a new band's chip is not brought", DECK,
     "        bring = _brings(slide, nxt, unit, items, new_band=not later)\n",
     "        bring = _brings(slide, nxt, unit, items, new_band=False)\n", 1),
    ("tight: a link that would newly cross is judged anyway", DECK,
     "        elif (pred in moved) != (succ in moved):\n            return None\n",
     "        elif False:\n            return None\n", 1),
    ("minimal: a pinned deck is not judged", DECK,
     "            found = judge(pinned, expect)\n", "            found = []\n", 1),
    ("minimal: the pin need not be kept", DECK,
     "            if not lists or not kept:\n", "            if not lists:\n", 1),
    ("minimal: the deck's own pin need not draw the deck", DECK,
     "and _drawn(pinned) != _drawn(deck):\n", "and False:\n", 1),
    ("minimal: a faulty pinned deck is a plan", DECK, "            if not found:\n", "            if True:\n", 1),
    ("minimal: a plan one slide fewer is not counted", DECK,
     "for (s, c), count in plans.items() if count < n)\n", "for (s, c), count in plans.items() if count < n - 1)\n", 1),
    ("minimal: a larger label is not looked for", DECK,
     "if count <= n and s > size + EPS)\n", "if count <= n and s > size + 99)\n", 1),
    ("minimal: a narrower column is not looked for", DECK, "and c < column - EPS\n", "and c < column - 999\n", 1),
    ("minimal: a one-slide plan asked anyway and judged", DECK, "    if n <= 1:\n        return out\n", "    if n <= 0:\n        return out\n", 1),
    ("the sweep is always the sample", DECK, 'casefold() == "full" or', 'casefold() == "never" or', 1),
    ("the sweep is always everything", DECK, "SWEEP_SAMPLE = \"LODESTAR_DECK_SWEEP\", 4\n", "SWEEP_SAMPLE = \"LODESTAR_DECK_SWEEP\", 400\n", 1),
    ("marking: a page short is not seen", DECK, "    if len(pages) != slides:\n", "    if False:\n", 1),
    ("the ladder ends at 13.5", DECK, "for i in range(15))\n", "for i in range(14))\n", 1),
    ("the pitch is 1.4", DECK, "PITCH_F = 1.5\n", "PITCH_F = 1.4\n", 1),
    ("tight: a band's name block ignored", DECK,
     "    return max(rows * least + 2 * LANE_PAD, _name_block(band))\n", "    return rows * least + 2 * LANE_PAD\n", 1),
    ("log: an empty cell is allowed", DECK, '                if not "".join(lines).strip():\n', "                if False:\n", 1),
    ("log: the dash is not the missing id", DECK,
     '                uid = "" if cells[0] == NO_ID else cells[0]\n', "                uid = cells[0]\n", 1),
    ("group: its stated count not checked", DECK,
     "            ok = _int(row, \"more\") == len(logged) and _hyphened(want) in _hyphened(text)\n", "            ok = _hyphened(want) in _hyphened(text)\n", 1),
    ("group: its words not checked", DECK,
     "            ok = _int(row, \"more\") == len(logged) and _hyphened(want) in _hyphened(text)\n", "            ok = _int(row, \"more\") == len(logged)\n", 1),
    ("group: a hyphen is not a dash", DECK,
     "            ok = _int(row, \"more\") == len(logged) and _hyphened(want) in _hyphened(text)\n", "            ok = _int(row, \"more\") == len(logged) and _squash(want) in _squash(text)\n", 1),
    ("group: a first row may say (continued)", DECK,
     "            if _get(row, \"continued\") is not False or PART_MARK in text:\n", "            if _get(row, \"continued\") is not False:\n", 1),
    ("group: a first row may be flagged continued", DECK,
     "            if _get(row, \"continued\") is not False or PART_MARK in text:\n", "            if PART_MARK in text:\n", 1),
    ("group: its name need not be spelled", DECK,
     "            if _squash(name) not in _squash(text):\n                flaws.append(",
     "            if False:\n                flaws.append(", 1),
    ("group: a later row need not be marked continued", DECK,
     '            ok = _get(row, "continued") is True and _squash(want) in _squash(text)\n',
     "            ok = _squash(want) in _squash(text)\n", 1),
    ("group: a later row need not say (continued)", DECK,
     '            ok = _get(row, "continued") is True and _squash(want) in _squash(text)\n',
     '            ok = _get(row, "continued") is True\n', 1),
    ("marks: need not stand in the header zone", DECK,
     "            if box[2] > right + EPS or (floor is not None and box[3] > floor + EPS):\n", "            if False:\n", 1),
    ("pitch: the drawn rows not checked", DECK, "                if EPS < b - a < least - EPS:\n", "                if False:\n", 1),
    ("order: a deck may begin with a change-log slide", DECK, '    if kinds and kinds[0] != "list":\n', "    if False:\n", 1),
    ("links: a stub of a number no link has", DECK,
     "            if not 1 <= number <= len(asked) or asked[number - 1][:2] != ends:\n", "            if False:\n", 1),
    ("links: a stub's ends not held to its number's link", DECK,
     "            if not 1 <= number <= len(asked) or asked[number - 1][:2] != ends:\n",
     "            if not 1 <= number <= len(asked):\n", 1),
    ("links: a stub's number may count down from the last", DECK,
     "            if not 1 <= number <= len(asked) or asked[number - 1][:2] != ends:\n",
     "            if number > len(asked) or asked[number - 1][:2] != ends:\n", 1),
    ("links: a key line whose stub is elsewhere", DECK,
     "        if not any(\n            k == at for kind in", "        if False and not any(\n            k == at for kind in", 1),
    ("the 2.3 rules asked of a log slide's texts: floor off", DECK,
     "        if pt < oracle.FLOOR_PT - 1e-6:\n", "        if False:\n", 1),
    ("a log slide's texts may overlap", DECK, "            if oracle._hit(a, c):\n", "            if False:\n", 1),
    ("a log slide's texts may leave the page", DECK,
     "        if box[0] < -EPS or box[1] < -EPS or box[2] > w + EPS or box[3] > h + EPS:\n", "        if False:\n", 1),
    ("a log slide's title need not say Change log (continued)", DECK,
     "    if not title.startswith(LOG_TITLE):\n", "    if False:\n", 1),
    ("a log slide's content need not end 16 pt inside the page", DECK,
     "    if abs(x1 - (w - oracle.PAGE_RIGHT)) > EPS:\n", "    if False:\n", 1),
    # ── the page oracle's 2.3 rules, weakened ──
    ("floor at 6.5", PAGE, "FLOOR_PT = 7.0\n", "FLOOR_PT = 6.5\n", 1),
    ("year: k need not be the smallest", PAGE,
     "    if k > 1 and (k - 1) * width >= widest + YEAR_GAP_MOST - EPS:\n", "    if False:\n", 1),
    ("year: the step need not be regular", PAGE, "    if len(steps) > 1:\n", "    if False:\n", 1),
    ("year: none labelled is allowed", PAGE, "    if not shown:\n", "    if False and not shown:\n", 1),
    ("year: an edge band may go bare", PAGE,
     "        for i in bare:\n", "        for i in [j for j in bare if j not in (0, len(bands) - 1)]:\n", 1),
    ("change: a 2.2 pointer is allowed", PAGE, "            if _OLD_POINTER in line.casefold():\n", "            if False:\n", 1),
    ("change: fields need not be stated", PAGE, "        if gone:\n", "        if False:\n", 1),
    ("change: lines need not be accounted for", PAGE, "        if used != len(lines):\n", "        if False:\n", 1),
    ("change: an entry need not carry its name", PAGE,
     '            if _squash(name) not in _squash(" ".join(own)):\n', "            if False:\n", 1),
    ("change: an entry need not be a row of its band", PAGE, "            if not any(same):\n", "            if False:\n", 1),
    ("a key sized in LODESTAR's face alone", PAGE, "                faces=LABEL_FACES[1:],\n", "                faces=(),\n", 1),
    ("change: the pointer's text not checked", PAGE,
     "            if got != (more, m, m_to) or not 1 <= m <= m_to:\n", "            if False:\n", 1),
    ("change: a pointer with more 0 allowed", PAGE,
     "            if m or m_to or any(_POINTER.search(line) for line in flat):\n", "            if False:\n", 1),
    ("needless: the current column is the widest", PAGE,
     "        room = NAME_COLUMNS[-1] - LANE_CELL_INSET - cell_x0 - NAME_WRAP_INSET\n",
     "        room = NAME_COLUMNS[0] - LANE_CELL_INSET - cell_x0 - NAME_WRAP_INSET\n", 1),
    ("marking: the top strip not asked", PAGE, '            ("top", any(t.y1 <= MARKING_STRIP + EPS for t in strips)),\n',
     '            ("top", True),\n', 1),
    ("marking: the foot strip not asked", PAGE, '            ("foot", any(t.y0 >= h - MARKING_STRIP - EPS for t in strips)),\n',
     '            ("foot", True),\n', 1),
    ("marking: the source not asked", PAGE, "    if source:\n", "    if False:\n", 1),
    ("marking: any text is the marking", PAGE,
     "        strips = [t for t in furniture if want in _squash(t.text)]\n", "        strips = list(furniture)\n", 1),
    # ── what the page oracle reads of a deck slide by default ──
    ("risk_missing off", PAGE, "        if (_fold(lane), name) not in risks and name not in left:\n", "        if False:\n", 1),
    ("link_missing off", PAGE, "    if len(gone) > len(sc.link_notes):\n", "    if False:\n", 1),
    ("a band's mark not read", PAGE,
     '        sc.lane_marks[i] = str(_get(ln, "mark", "") or "")\n', '        sc.lane_marks[i] = ""\n', 1),
    ("the deck marks not read", PAGE, '    marks = list(_get(lay, "deck_marks") or ())\n', "    marks = []\n", 1),
    ("the key lines not read", PAGE, '    for i, key in enumerate(_get(lay, "link_key", ()) or ()):\n', "    for i, key in ():\n", 1),
    ("a key line does not count toward the legend's ink", PAGE,
     '    zone = [t.y1 for t in sc.texts if t.role in ("legend", "link-key")]\n',
     '    zone = [t.y1 for t in sc.texts if t.role == "legend"]\n', 1),
    ("a key line may stand above the rule", PAGE, 'LEGEND_ROLES = ("legend", "link-key")\n', 'LEGEND_ROLES = ("legend",)\n', 1),
    ("a wrapped legend entry's lines not read", PAGE,
     '        wrapped = [str(v) for v in _get(e, "lines", ()) or ()]\n', "        wrapped = []\n", 1),
    ("a wrapped legend entry need not spell its label", PAGE,
     "        if wrapped and not segmentation(label, wrapped)[0]:\n", "        if False:\n", 1),
    ("R6: the deck's edge ignored", PAGE, "        edge = min(edge, header_x1)\n", "        pass\n", 1),
    ("R6: a deck slide judged without its deck", PAGE, "        if header_x1 is None:\n", "        if False:\n", 1),
    ("a mark sized in LODESTAR's face alone", PAGE, "                faces=MARK_FACES[1:],\n", "                faces=(),\n", 1),
    ("R5 keeps 2.2's caption size", PAGE,
     "    strip, most = sc.legend_y0 - sc.lanes_y1, sc.caption_pt + CAPTION_AIR\n",
     "    strip, most = sc.legend_y0 - sc.lanes_y1, CAPTION_PT + CAPTION_AIR\n", 1),
    ("the layout's year_pt not read", PAGE, '    sc.year_pt = _num(lay, "year_pt", YEAR_PT)\n', "    sc.year_pt = YEAR_PT\n", 1),
]


# ── THE CENSUS: every place a fault is raised, silenced ONE AT A TIME (not a sample) ──────────
def _sites(src: str, head: str, lo: int = 0, hi: int = 10**9):
    """(k, line number, the line) for every occurrence of ``head`` on lines lo..hi."""
    out, at, k = [], 0, 0
    while True:
        at = src.find(head, at)
        if at < 0:
            return out
        line = src.count("\n", 0, at) + 1
        if lo <= line <= hi:
            text = src[src.rfind("\n", 0, at) + 1 : src.find("\n", at)].strip()
            out.append((k, line, text))
        k += 1
        at += len(head)


for k, line, text in _sites(DECK_SRC, "d.fault("):
    MUTANTS.append((f"site deck:{line} silenced: {text[:70]}", DECK, "d.fault(", "d.fault_off(", ("nth", k)))
for k, line, text in _sites(DECK_SRC, "out.append(DeckFault("):
    if text.startswith("self.out.append("):
        continue  # the one place every deck fault passes through: not a rule's own site
    MUTANTS.append((f"site deck:{line} silenced: {text[:70]}", DECK, "out.append(DeckFault(",
                    "(lambda _f: None)(DeckFault(", ("nth", k)))
_lo = PAGE_SRC[: PAGE_SRC.index("def _chip_faults(")].count("\n") + 1
_hi = PAGE_SRC[: PAGE_SRC.index('out.append(Fault("link_missing"')].count("\n") + 1
for k, line, text in _sites(PAGE_SRC, "out.append(Fault(", _lo, _hi):
    if '"page_not_asked"' in text:
        continue  # S0a's rule, proven by S0a's own file
    MUTANTS.append((f"site page:{line} silenced: {text[:70]}", PAGE, "out.append(Fault(",
                    "(lambda _f: None)(Fault(", ("nth", k)))
for head in ('out.append(Fault("legend_lane_cut", owner, f"the lines',
             'out.append(Fault("header_short_of_edge", "deck_marks"'):
    assert PAGE_SRC.count(head) == 1, head
    MUTANTS.append((f"site page silenced: {head[11:70]}", PAGE, head,
                    head.replace("out.append(", "(lambda _f: None)("), 1))
FAULT_OFF = "\n\n_Deck.fault_off = lambda self, *a, **k: None  # the census's silenced call\n"


#: The instruments as they were when this run STARTED: the repo may be edited while it runs.
SNAP = {name: (repo / name).read_bytes() for name in FILES}
import hashlib  # noqa: E402

print("instruments:", {name.rsplit("/", 1)[1]: hashlib.sha256(SNAP[name]).hexdigest()[:8] for name in FILES})


def restore():
    for name in FILES:
        (tree / name).write_bytes(SNAP[name])


def run() -> tuple[int, list[str]]:
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", TEST, "-q", "-p", "no:cacheprovider", "-x"],
        cwd=tree, capture_output=True, text=True,
        env={"PYTHONPATH": str(tree / "src"), "PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": "/root",
             "PYTHONDONTWRITEBYTECODE": "1"},
    )
    failed = re.findall(r"^(?:FAILED|ERROR) (\S+)", proc.stdout, re.M)
    return proc.returncode, failed


restore()
code, failed = run()
assert code == 0 and not failed, ("the unmutated tree must be green", code, failed)
print(f"baseline green; {len(MUTANTS)} mutants")
holes = []
for name, file, old, new, count in MUTANTS:
    if only and not any(o in name for o in only):
        continue
    restore()
    path = tree / file
    src = path.read_text(encoding="utf-8")
    n = src.count(old)
    if isinstance(count, tuple):
        at = -1
        for _ in range(count[1] + 1):
            at = src.find(old, at + 1)
        assert at >= 0, (name, count)
        mutated = src[:at] + new + src[at + len(old) :]
        if new == "d.fault_off(":
            mutated += FAULT_OFF
        path.write_text(mutated, encoding="utf-8")
    elif (count is not None and n != count) or n == 0:
        print(f"!! {name}: the anchor occurs {n} time(s) - the mutant did not land")
        holes.append(name + " (NOT APPLIED)")
        continue
    else:
        path.write_text(src.replace(old, new), encoding="utf-8")
    code, failed = run()
    short = [f.split("::", 1)[-1] for f in failed]
    if code == 0 or not failed:
        holes.append(name)
        print(f"HOLE  {name}  (exit {code})")
    else:
        print(f"red   {name}  ->  {short[0]}")
    sys.stdout.flush()
restore()
print(f"\n{len(holes)} hole(s): {holes}")
```

### `build23/S0b/probes/prove_check_instruments.sh`

```bash
#!/bin/bash
# S0b: check_instruments.py seen RED (and green) in a SCRATCH CLONE - the repository is never written.
# Usage: prove_check_instruments.sh <repo> <clone dir>
set -u
REPO=$1; C=$2
CHECK="python $REPO/docs/STATE/lodestar-2.3-build/check_instruments.py --repo $C"
rm -rf "$C"; git clone -q --no-hardlinks "$REPO" "$C" || exit 9
cd "$C" && git config user.email scratch@example.invalid && git config user.name scratch && git config core.hooksPath /dev/null
BASE=$(git rev-parse HEAD)
ORACLE=tests/reports/page_space_oracle.py; DECKT=tests/reports/test_onepager_deck.py; POP=tests/reports/page_space_population.py
pass=0; fail=0
expect() {  # expect <want exit> <label> [grep pattern the output must carry]
  out=$($CHECK 2>&1); got=$?
  if [ "$got" = "$1" ] && { [ -z "${3:-}" ] || echo "$out" | grep -q -- "$3"; }; then pass=$((pass+1)); verdict=ok; else fail=$((fail+1)); verdict=WRONG; fi
  echo "[$verdict] exit $got (want $1) - $2"; echo "$out" | sed 's/^/        /' | head -8
  git reset -q --hard "$BASE"; git checkout -q -B scratch "$BASE"
}
git checkout -q -B scratch "$BASE"
expect 0 "the clone as it is: every instrument commit since d70eb7d8 is an O stage's"

sed -i 's/^FLOOR_PT = 7.0$/FLOOR_PT = 6.0/' $ORACLE; git commit -q -am "LODESTAR 2.3 S2b: the planner (and a floor the builder liked better)"
expect 1 "a BUILDER edits a rule of the oracle" "adds      'FLOOR_PT = 6.0'"

sed -i '/pytest.skip("LODESTAR 2.3: deleted by S2b/d' $DECKT; git commit -q -am "LODESTAR 2.3 S2b: the planner; the skip line deleted"
expect 0 "a builder deletes ONE skip line and nothing else"

sed -i '/pytest.skip("LODESTAR 2.3: deleted by S2b/d; /assert decks.LADDER == product_layout.LABEL_LADDER/d' $DECKT; git commit -q -am "LODESTAR 2.3 S2b: the skip line deleted, and the assertion under it"
expect 1 "a builder deletes the skip line AND the assertion it guarded" "(no skip line)"

printf '\n\ndef test_extra() -> None:\n    pytest.skip("LODESTAR 2.3: not today")\n' >> $DECKT; git commit -q -am "LODESTAR 2.3 S3a: a test the painter would rather skip"
expect 1 "a builder ADDS a skip line" "adds      'pytest.skip("

echo "# S0c" >> $POP; git commit -q -am "LODESTAR 2.3 S0c: the population, appended cases"
expect 0 "an O stage (S0c) changes an instrument"

echo "# arbiter" >> $ORACLE; git commit -q -am "LODESTAR 2.3 S2d-arbiter: the dispute settled, red first"
expect 0 "an arbiter changes an instrument"

echo "# lead" >> $POP; git commit -q -am "LODESTAR 2.3 LEAD-checkpoint(S0c): the stage's in-flight edits"
expect 0 "the lead's checkpoint of an O stage"

echo "# lead" >> $ORACLE; git commit -q -am "LODESTAR 2.3 LEAD-checkpoint(S2b): the stage's in-flight edits"
expect 1 "the lead's checkpoint of a BUILDER's edit to an instrument" "LEAD-checkpoint(S2b)"

echo "# x" >> $ORACLE; git commit -q -am "LODESTAR 2.3 S2b: S0b: a subject that only mentions an O stage"
expect 1 "an O stage's name that is not the commit's own stage" "is not an O stage"

echo "# x" >> $ORACLE; git commit -q -am "LODESTAR 2.3 S0bx: a look-alike"
expect 1 "a look-alike stage name (S0bx)" "S0bx"

printf '++ a line that begins like a diff header\n' >> tests/reports/deck_oracle.py; git commit -q -am "LODESTAR 2.3 S2c: a line that begins ++"
expect 1 "an added line that begins '++' (not taken for a header)" "adds      '++ a line that begins like a diff header'"

git rm -q $DECKT; git commit -q -m "LODESTAR 2.3 S5a: the removal, and one file too many"
expect 1 "a builder deletes an instrument file" "the file is DELETED"

echo "x = 1" > src/schedule_forensics/reports/__scratch.py; git add -A; git commit -q -m "LODESTAR 2.3 S2b: a builder's own file"
expect 0 "a builder changes only files that are not instruments"

# merges: one side taken whole is not a change of the merge's own; an edit in the merge is
git checkout -q -b side "$BASE"; echo "# S0c" >> $POP; git commit -q -am "LODESTAR 2.3 S0c: on another branch"
git checkout -q scratch; echo "x = 1" > note.txt; git add note.txt; git commit -q -m "LODESTAR 2.3 S2b: unrelated"
git merge -q --no-edit side
expect 0 "a merge that takes an O stage's change whole"
git checkout -q -b side2 "$BASE"; echo "# S0c" >> $POP; git commit -q -am "LODESTAR 2.3 S0c: on another branch"
git checkout -q scratch; echo "x = 1" > note.txt; git add note.txt; git commit -q -m "LODESTAR 2.3 S2b: unrelated"
git merge -q --no-commit side2; echo "# and the merger's own line" >> $POP; git commit -q -am "Merge branch 'side2' (with an edit of its own)"
expect 1 "a merge with an edit of its own in an instrument" "Merge branch"

# two O stages edit the SAME instrument on two branches, no conflict: git's own merge of them
# differs from both parents - and the merger added nothing
git checkout -q -b side3 "$BASE"; sed -i '1s/^/# S0c at the top\n/' $POP; git commit -q -am "LODESTAR 2.3 S0c: at the top"
git checkout -q scratch; echo "# arbiter at the foot" >> $POP; git commit -q -am "LODESTAR 2.3 S2d-arbiter: at the foot"
git merge -q --no-edit side3
expect 0 "a clean merge of two O stages' edits to one instrument (the merger added nothing)"
# a builder's skip-line deletion merged with an O stage's edit of the same file
git checkout -q -b side4 "$BASE"; sed -i '/pytest.skip("LODESTAR 2.3: deleted by S2b/d' $DECKT; git commit -q -am "LODESTAR 2.3 S2b: the skip line deleted"
git checkout -q scratch; sed -i '1s/^/# S0-fix\n/' $DECKT; git commit -q -am "LODESTAR 2.3 S0-fix: a comment"
git merge -q --no-edit side4
expect 0 "a clean merge of a builder's skip-line deletion and an O stage's edit"

out=$(python $REPO/docs/STATE/lodestar-2.3-build/check_instruments.py --repo $C --from 0000000000000000000000000000000000000001 2>&1); got=$?
[ "$got" = 2 ] && pass=$((pass+1)) || fail=$((fail+1)); echo "[exit $got, want 2] a range that cannot be read: $out" | head -2
echo; echo "PROOF: $pass as expected, $fail wrong"
```
