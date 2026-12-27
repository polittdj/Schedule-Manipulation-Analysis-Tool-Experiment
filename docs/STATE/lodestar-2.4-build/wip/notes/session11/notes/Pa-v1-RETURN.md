# Pa-v1 RETURN (A177): FIX-NEEDED
Scratch `$B/scratch/Pa-v1/` (HEAD + build copies, imports proven; probes `probes/`). Worktree untouched.

## Defects
1. `tests/lodestar/test_lodestar_schedule_words.py`: build `4 failed, 106 passed`, HEAD `110 passed`. The reds: `…excel_session`, `…cites_a_sheet[…build_layout.draw]`, `[…build_compare_layout.draw]`, `…is_typed`. None of R-1's three. R-10 was not applied: `ast_r10.py` agrees with ATK-P (both draws first differ at [10]: `late = …` vs `pick = sc.pick`). The lead must rule.
2. Survivor V6: `DECK_LADDER` `range(11, 28)` → `22 passed`. Nothing pins the ladder's values.
3. Survivor V10: `deck_lanes` as a sum of page lanes → `21 passed`. Not equivalent: a tall-swimlane deck gives 2 (build: 1).

## Verified
- Layout file: HEAD `20 failed, 1 passed` (U1 is a premise) → `21 passed`. Deck file `3 failed, 45 passed`. Full census:
  - compare-264: `slide_pair` 1.
  - A26/A17: `off_slide` 1+1. A28 41 and A19 35 `text_on_text`. All K=1, page==old, same faults as the old slide.
  - `dates_not_once` 46, each "old label + extras run".
- My HEAD-code probe, ladder ending at (7.0, 5.0):
  - One page 531, all equal to my floor slide; 526 old-equal; the five AT_THE_FLOOR at 5.0.
  - K agrees in 647 of 648. timeline-176 (3 vs 2) is the one-gutter cost.
  - In the deck's gutter, 0 of 117 sizes disagree. With per-page gutters, 18 decks would be bigger (finding).
  - Drawn once; one size; chips kept; deck colours; "(continued)" only on name, lines and chip; the old seam byte-unmoved; LAW 1 clean.
- R-9, min of 5 runs: LP11 0.69 s, stress 4.37 s; load 2.3–2.6; twins red.
- Mutants V1–V4, V8, V9, V14–V16 red by name. V5 is equivalent.
- record_2_2 `22 passed`; POLARIS² 313; 51 files; py3.10 via a scratch pyz; gate clean. REBUILD NEEDED.

UNVERIFIED: V13; ladder pairs above the next one.
