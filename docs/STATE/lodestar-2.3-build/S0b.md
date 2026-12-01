# LODESTAR 2.3 — stage S0b (oracle-deck) — working notes

Role: O (instruments' author). Branch `claude/lodestar-app-updates-q4xos3`.
Started: Tue Dec  1 19:31:05 UTC 2026. HEAD at start: 3c6894a1 (S0a's last commit).
No earlier S0b attempt: `git log --oneline --grep "LODESTAR 2.3 S0b"` -> empty; no build23/S0b.md before this file.

## Log (appended as each result lands)

- 19:31 UTC start. `git status --short` empty; branch correct.
- 19:31–19:50 READ (QC-2): the WHOLE contract draft (1,051 lines: RULINGS, AMENDMENTS, the table "The layout's new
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
- 19:50–19:58 THE FIELD CONTRACT, FIRST (appended to `docs/STATE/LODESTAR-2.3-CONTRACT-DRAFT.md` as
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
