# D2b-r2v-r1 RETURN — FIX-NEEDED (one untested line of R-7's page-oracle fix; every rule holds)
Scratch `$S=$B/scratch/D2b-r2v-r1` (head / build / merge=build+Pa's 8 files, each `cmp`-equal; imports printed). wt/D2b untouched.

DEFECTS
1. My m6 (drop `del left[named]` in `page_space_oracle._expect_faults`) survives: rules `22 passed`, page_space `203 passed`. `probes/surv.py`: two namesakes, none drawn, ONE left_off entry — build `item_missing … 'Test' of 'Logistics'`, m6 `[]`. Fix: add that twin.

RAN
- Red/green: rules at HEAD's oracles `17 failed, 6 passed` (the 6 are sound/K>=2 twins). Build `23 passed`; census line `761 cases, 33 d2b … {'population': 526, 'deck23': 22, 'schedule': 13}`.
- R-6 unamended branch, S8 tests: `14 failed, 2 passed`.
- LENS A, `hand.py` (hand-built scenes and decks):
  - R-6 HEAD faults the correct label and misses T1/T2/T5. Build is clean; T1–T6 are each `dates_not_once [item:0]`.
  - R-7 HEAD: false `slide_pair` (compare-264 shape, moved namesakes) and d.14. It misses d.3, d.4, d.9 and d.10. Build: all correct; ghost p1 / current p2 → `slide_pair` ×3.
  - R-8: K=1 equal → yielded. A new fault → `page_fault`. K=2, 4.6 pt and no old slide → `page_fault`.
- `census.py` on merge, 728 non-d2b decks:
  - `FAILING {}`.
  - My own old∩page recomputation == yielded == LEDGER (1/1/41/35). `equal True`.
  - K>=2 yields `[]`; K=1 not byte-equal `[]`.
- Mutants:
  - Red by name: m1, m2, m3, m8, m11, p1, p2, p3, p4.
  - Survivors:
    - m6 (defect 1).
    - m13 (`new`→matched): rules green, but merge `test_every_compare_pair…` `252 of 324 decks fail` — caught at carry-in.
    - m4 (`_page_extras` accepts no run): d.1 `[]`, but d.14 still names the deck.
    - m12 (empty value not skipped): equivalent on every caller (callers filter empties). The rule is untested.
- Worktree:
  - record_2_2 `22 passed`; progress_oracle 34; page_space 203.
  - date_rules 52; date_runs `92+1 skip` (LODESTAR_PRISTINE_SRC, env).
  - label_drop 25; ghost 32; layout_rules 36; legend 31; log 13; painters 100; progress_layout 99.
  - deck `42 passed, 6 skipped`.
- Test diffs are additions only. The oracle deletions are the ruled amendments.
- Gate: ruff clean, format clean, mypy `no issues in 195`, bandit 0. All 7 files parse on py3.10.

UNVERIFIED: browser users; the d2b family (R-1); namesake runs swapped under a (lane,name) key.
