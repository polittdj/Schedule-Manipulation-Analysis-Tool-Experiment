# D2b-fix-r2v RETURN — FIXED (all three r2v defects real; tests only; no src, no REBUILD)

Re-run first (copies `scratch/D2b-fix-r2v/{base,M6,M7,M11}`, base = archive e3c2e81 + wt/D2b's 7 files; import printed):
M11/M7/M6 rules `21 passed`; m7.py M7 reversed order "'Test' of 'Logistics'" (base 'Mission'); r6.py "old label only" base
`dates_not_once [item:0]`, M6 `[]`.

Built (additions only, two files):
1. `test_deck_oracle_rules.py::test_the_old_slide_faults_of_every_case_that_fits_one_slide_are_exactly_the_ledger` — EVERY fits-one
   deck case judged as its K=1 deck by d.1: yielded == LEDGER, nothing else; fits pinned `{'population': 526, 'deck23': 22,
   'schedule': 13}`; d2b excluded only while `sched is None` (33, R-1), counted. Green `761 cases, 33 d2b not yet wired`; RED M11
   by name (`{'timeline-A17-far-row-base': {('off_slide', 'legend:0'): 1}}`). Cost ~150 s (layouts dominate).
2. `…::test_a_namesakes_left_off_entry_does_not_excuse_the_row_listed_first` (Mission row first; expected "'Test' of 'Mission'" by
   hand). RED M7 `1 failed, 21 passed` by name.
3. `S8_TWINS["the-old-label-without-its-extras-run"]` = `Activity 1 (3/2/26 – 3/4/26)`. RED M6 `2 failed` (timeline, compare ids).

Gate (wt/D2b): page_space `203 passed in 83.17s`; rules `23 passed in 151.05s`; progress_oracle 34; tripwire record_2_2 `22 passed`;
onepager_deck `42 passed, 6 skipped`; ruff clean; format clean; mypy `no issues in 195`; bandit 0; 3.10 parses. No pin moved.

For the lead: after R-1's join wires d2b (a `sched`), the census includes it automatically; its fits count must then be added
to the pinned dict (the test asserts the non-d2b counts only). LAW 1/NUMBERS: none new.
UNVERIFIED: d2b family in the census; browser users; r2v's M10 (not a numbered defect).
Notes `$B/notes/D2b-fix-r2v.md`.
