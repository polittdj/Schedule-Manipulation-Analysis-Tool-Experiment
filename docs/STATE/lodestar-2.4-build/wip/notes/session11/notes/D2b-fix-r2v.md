# D2b-fix-r2v notes (fixer of D2b-r2v's three defects), lead A177
- wt/D2b HEAD e3c2e81acdb3383ee8969e3be67e1aa71640152a (checked). Its 7 files cmp-equal to scratch/D2b-r2v/build (r2v verified this state).
- No predecessor notes. Scratch $B/scratch/D2b-fix-r2v.
## In progress
- reading the defects' code: test_deck_oracle_rules.py ledger test; page_space_oracle._expect_faults; _date_faults runs.
## QC-3 (premises, attacked on the unchanged tree = $SC/base: archive e3c2e81 + wt/D2b's 7 files; import printed under base)
- P1 (defect 1) the census of K=1 fits-one cases' yielded old-slide faults == LEDGER exactly, in the worktree's state (no Pa).
  probes/census.py on base: `761 cases {'population': 648, 'd2b': 33, 'deck23': 49, 'schedule': 31} in 150.3s; fits-one
  {'population': 526, 'deck23': 22, 'schedule': 13}`; YIELDED == the 4 ledger entries exactly; `OTHER d.1 faults: {}`.
  SURVIVED. d2b family: `33 x AttributeError: 'ScheduleCase' object has no attribute 'files'` (R-1's hazard) -> the census
  must exclude d2b while it is not wired (dc.sched is None), by name, counted.
- P1b cost: profile on 91 cases: session 2.0 s, old_layout 15.4 s, expect 0.1, d1 0.9 -> layouts dominate; census ~150 s.
- mutants M6, M7, M11 = r2v's three, re-made in $SC/M6, M7, M11 (cp -r base, one sed each; diffs printed).
## Defects re-run FIRST (all three REAL)
- D1: M11 rules file `21 passed in 1.97s` (the ledger test reads LEDGER's 4 only).
- D2: M7 rules `21 passed`; page_space -k selection `13 passed, 188 deselected`; m7.py base: both orders 'Test' of 'Mission';
  M7: test's order 'Mission', REVERSED order "'Test' of 'Logistics'" -> the twin is order-blind.
- D3: M6 rules `21 passed`; page_space selection `13 passed`; r6.py "old label only": base `dates_not_once [item:0] ... does
  not end '(3/2/26 – 3/4/26) · Stage S1 · Phase P1'` (Timeline, Compare); M6 `[]` both.
## Built (tests only; wt/D2b)
- D1: test_deck_oracle_rules.py::test_the_old_slide_faults_of_every_case_that_fits_one_slide_are_exactly_the_ledger (census:
  every fits-one deck case as its K=1 deck; yielded == LEDGER; nothing else; fits counts pinned 526/22/13; d2b excluded only
  while dc.sched is None, counted, == len(pop.schedule_cases()) or 0).
  green wt: `761 cases, 33 d2b not yet wired; fit one slide {'population': 526, 'deck23': 22, 'schedule': 13}`, yielded == the 4,
  `2 passed, 21 deselected in 166.20s`. RED M11: `FAILED ...::test_the_old_slide_faults_of_every_case_that_fits_one_slide_are_exactly_the_ledger`
  (`{'timeline-A17-far-row-base': {('off_slide', 'legend:0'): 1}}`), `1 failed, 22 passed in 151.61s`.
- D2: test_deck_oracle_rules.py::test_a_namesakes_left_off_entry_does_not_excuse_the_row_listed_first (expect ((Mission,Test),(L,Test)),
  left_off ["Logistics · Test (row 3)"] -> exactly "'Test' of 'Mission'" missing, by hand). RED M7: `1 failed, 21 passed` by that name.
- D3: S8_TWINS["the-old-label-without-its-extras-run"] = "Activity 1 (3/2/26 – 3/4/26)" (old label, run dropped).
  RED M6: both `[s8-extras-no-date-runs-timeline|compare-the-old-label-without-its-extras-run]` `2 failed, 8 passed`.
## Next: gate in wt (page_space full, rules full, progress_oracle, tripwire, deck), ruff/format/mypy/bandit.
## Gate (wt/D2b)
- page_space `203 passed in 83.17s` (201 + 2 new twin ids); rules `23 passed in 151.05s` (21 + 2); progress_oracle `34 passed`;
  tripwire record_2_2 `22 passed`; onepager_deck `42 passed, 6 skipped`.
- ruff `All checks passed!`; format `1852 files already formatted`; mypy `no issues found in 195`; bandit exit 0; both files parse on 3.10.
- Diff vs r2v's verified build: additions only (one docstring line reworded in the S8 twin test). Oracles/population untouched.
## DONE. UNVERIFIED: d2b family in the census (R-1 join); browser users not run; M10 (r2v, count multiplicity) not a numbered defect.
