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
- 20:04–20:22 `tests/reports/deck_oracle.py` (first cut, 42 kinds) and `tests/reports/test_onepager_deck.py` (the
  hand-built deck: 3 swimlanes, 64 rows, two list slides + a change-log slide, a split swimlane, a crossing link as two
  numbered stubs + key lines, a whole link, a link not shown with its note; a registry of red twins by kind; a small
  next-fit planner written from the contract's arithmetic for the minimal-count twins).
  FIRST RUN: the clean deck GREEN at once; 101 passed, 17 failed, 1 skipped (the S2b skip line) - WIP, being worked.
- 20:19 WIP checkpoint 397735c8 (pushed). 20:19–20:31 the 17 failing twins closed, each by what the oracle SAID (no rule
  was loosened to pass a twin): 9 twins named more than one rule and now say so (`also=`), 4 were my own wrong
  arithmetic (the small planner sends a swimlane that fits an empty slide to the next slide whole, so 6.0 pt is three
  slides; a "one row free" plan that was two slides wasteful elsewhere - the oracle was right both times), 4 were
  twin construction (a second key line on a slide stands beside the first; a duplicate row belongs to its band's
  swimlane). ONE oracle change: `word_broken_needlessly` names a word broken twice ONCE.
  `python -m pytest tests/reports/test_onepager_deck.py -q` -> **119 passed, 1 skipped in 12.2 s** (the skip is the ONE
  line `pytest.skip("LODESTAR 2.3: deleted by S2b when the planner states its ladder (LABEL_LADDER)")`).
