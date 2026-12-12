# ORC-A RETURN — R-7 + R-8 in wt/D2b. STATUS: BUILT
ATK-O: ALL-SURVIVED, so both rulings are applied. No src touched. REBUILD not needed.
**R-7** `deck_oracle`: a drawn item is now its whole row: (folded swimlane, name, start, finish, role). New names: `case_identity`, `_Deck.identity/whole/want/row`. d.3, d.4, d.9, d.10 (risk by name+date), d.14 and d.19 key on it. d.14: a whole-row key matches exactly; a (swimlane, name) key uses maximum matching. `page_space_oracle._expect_faults` counts each row and checks the swimlane in left_off. d.1 and d.15 were already sound (twins show it).
**R-8** d.1 → `_page_expect` + `_fits_one` (shared with d.12). `old_slide_fault` is in YIELD_KINDS, outside KINDS (Pa's pin). `advisories()` returns it; `judge` never does.
**Fell:** whole-row identity in d.9 alone turned P0's `test_an_item_out_of_its_part_is_a_split_order` red. Fix: `_Deck.row` falls back to the case's ONE row with that (swimlane, name).
**Red→green:** `test_deck_oracle_rules.py` "13 failed, 6 passed" → "19 passed". Ledger re-derived: A26 off_slide legend:4 1; A17 legend:8 1; A28 text_on_text 41; A19 35.
**Mutants:** m1 d.19 by (swimlane, name) → 2 failed; m2 no detail → 1 failed; m3 no K=1 → 1 failed. Each by name.
**Merge** (`$S/m`, cmp printed): compare-264 slide_pair → {}. Four deck23: page_fault → {} (advisories 1/1/41/35). Pa's deck tests (no d2b): "47 passed, 1 deselected". Census: 14 failing → 8, all dates_not_once (R-6).
**Must-hold:** record_2_2 "22 passed"; progress_oracle 34; page_space 187; onepager_deck 42+6 skips; 12 other importers green. Gate: ruff/format clean, mypy "no issues in 195", bandit exit 0.
**For lead/ORC-B:** ORDER hazard confirmed. Until R-6 lands, schedule-compare-30-tasks dates_not_once 4 is yielded too (5 cases, ledger 4). R-6's extras belong in `_page_expect`, keyed by `d.row`.
**UNVERIFIED:** the d2b family (R-1); runs swapped between namesakes under a (swimlane, name) key go unseen (docstring); the left_off swimlane check is a substring test.
