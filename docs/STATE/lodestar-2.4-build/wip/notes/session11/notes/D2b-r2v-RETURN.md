# D2b-r2v RETURN — FIX-NEEDED (tests only; every rule holds; three test gaps)
Scratch `$S=$B/scratch/D2b-r2v` (head / build / merge = build + Pa, each `cmp`-equal; import paths printed). wt/D2b untouched.

DEFECTS
1. R-8's ledger is not exhaustive. `test_the_ledger_of_old_slide_faults_is_exactly_these_four` reads only LEDGER's 4 cases. M11 injects an old-slide fault on `timeline-A17-far-row-base`: rules `21 passed`; merged deck23 `advisories {... 'old_slide_fault': 79}`, `1 passed`. Fix: pin the census (every fits-one K=1 case's old-slide faults == LEDGER).
2. M7 (drop `_fold(lane) in _fold(e)` in `_expect_faults`) survives: `201 passed` page_space, rules green. The twin is insensitive by its order. `probes/m7.py` reversed order: build `'Test' of 'Mission'`, M7 `'Test' of 'Logistics'`.
3. M6 (`runs=[*tails, ""]`: a no-run bar may DROP its expected run) survives: `201 passed`, `132 passed`. `probes/r6.py` "old label only": build `dates_not_once`, M6 `[]`. Add that twin.

RAN
- Red/green: rules at HEAD's oracles `15 failed, 6 passed` (the 6: sound/K≥2 twins); build `21 passed`.
- LENS A:
  - r6.py: HEAD misses "extras before dates" and faults a correct label; build is clean, all four twins red.
  - r7.py: d.3, d.4, d.9, d.10, d.14, d.19 and item_missing. HEAD 8 BAD; build all OK.
  - compare-264: HEAD `slide_pair`, build `[]`. Uids 293/324 are distinct.
  - Census of 728 non-d2b decks: yielded == my own old-slide judgement == the 4 (1/1/41/35); judge fails `{}`; schedule-compare-30 at HEAD's oracle: `dates_not_once` 4 → 0.
  - r8.py: a new fault → `page_fault`; K=2 → 70 `page_fault`; a changed K=1 → `one_page_not_tried`.
  - Namesake cases: 14+25+1+2; whole-identity duplicates 0.
- Mutants: M1, M2, M3, M4, M5, M8, M9 red by name. Survivors: M6, M7, M10. M10 is count multiplicity; equivalence UNVERIFIED.
- Must-hold, in the worktree:
  - record_2_2 `22 passed`
  - deck `42 passed, 6 skipped`
  - date_runs `92+1 skip` (env)
  - page_space 201; progress_oracle 34; painters 100
  - eight more green
- Diffs of test files are additions only; no pin moved.
- Gate: ruff clean, format clean, mypy `no issues in 195`, bandit 0. All 7 files parse on 3.10.

UNVERIFIED: browser users; the d2b family (R-1); namesake runs swapped under a (lane,name) key.
