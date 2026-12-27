# Pa-fix-v1 RETURN (A177): PARTLY. Worktree $B/wt/Pa @ e3c2e81. Notes $B/notes/Pa-fix-v1.md.
## Defects of Pa-v1-RETURN, each re-run first
1. Words census — REAL. Re-run: `-x` stops at control :1257 on `'reports.onepager.build_layout.draw'`. AST check (ast_r10.py): no moved body is verbatim. `_timeline.draw` and `_compare.draw` first differ at [10]; `_compare` at [0].
   - So each is typed as a NEW function, by the census's own classes (R-10):
     - `_timeline.draw`: HELPER.
     - `_compare.draw`: HELPER.
     - `_compare`: "plain: an internal error's message".
     - `slides_note`: "never: handed a count and the words…". HELPER would be red "never reached": no census session draws a deck.
   - PRODUCT FIX (red first): a schedule pair was told "every compared row". `slides_note(k, said: Words, compare=False)` now answers through `words()` (`_Engine.what` → `said`, `compare`). `test_the_k_slides_sentence`: pre `1 failed` ("compared row") → green.
   - Census: `4 failed, 106 passed` → `1 failed, 110 passed in 29.29s`.
   - The one left is the control's literal set (:1265), which is outside TABLE. OWNS-CHANGE REQUESTED: tests/lodestar/test_lodestar_schedule_words.py control set, because of `Extra items in the right set: 'reports.onepager.build_layout.draw'` (should read `_timeline.draw`).
2. V6 — FIXED. NEW `test_the_deck_ladder_and_floor_are_the_planned_sizes` pins the 19 pairs typed by hand (L/0.6 beside each). Mutant range(11,28) → `1 failed` by name.
3. V10 — FIXED. NEW `test_a_continued_swimlane_is_counted_once`: hand case pages [1, 1] → 1; with Short → 2. Mutant sum-of-page-lanes → `1 failed` by name.
## Gate
- Layout file `23 passed in 241.30s`. record_2_2 `22 passed`.
- Deck file `3 failed, 45 passed`. These are exactly R-1's three; reds.py matches Pa-v1 (1/1+1/41/35/46).
- ruff clean; format 1851; mypy "no issues in 195"; bandit 0.
- py3.10 probe ok.
- pyz 2 red → REBUILD NEEDED.
## Not run: POLARIS² twelve (only the deck path changed).
## NUMBERS / LAW 1 for stage E
- The K-slides sentence's schedule-pair words ("every compared task"; counts only).
- The ladder pin.
- deck_lanes.
