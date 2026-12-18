# F1-fix notes (A177 G2, fixer for F1: page_space_oracle._names_row prefix tail)
- read: _COMMON-R2 (A177 block), LEAD-RULINGS-A176, -A177 (R-1..R-16). G2 HEAD e3c2e81 + uncommitted join.
- scratch: $B/scratch/F1-fix/joined = cp -a of wt/G2 src tests tools pyproject.toml lodestar (pristine joined copy).
- PRODUCERS (read in wt/G2): reports/onepager.py draw(): `f"{i.lane} · {i.name} ({item_when(i)}, {spoken.at(i.row, i.uid)})"`
  and `f"risk: {r.lane} · {r.name} ({mdy(r.date)}, row {r.row})"`; reports/onepager_compare.py draw():
  `f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})"` + the same risk line. item_when = mdy or "mdy to mdy";
  mdy = f"{m}/{d}/{yy:02d}"; Words.at = "row {int}" | "Unique ID {uid}" (schedule only; uid = str(Task.unique_id: int)
  in lodestar_schedule.document, or a record's uid checked by session_payload._UID r"0|[1-9][0-9]*"). _row_when =
  "prior X[, current Y]" | "current Y" (X/Y = mdy or "mdy to mdy"). status in STATUSES (7 words; _summary keys counts by
  STATUSES). => the trailing group holds NO parenthesis; a Compare group starts "prior "/"current "; a Timeline group ends
  "row N" / "Unique ID N".
- RED FIRST (scratch joined copy + 6 new tests): `pytest tests/reports/test_deck_oracle_rules.py -k <6 new>` ->
  "6 failed, 34 deselected in 1.03s"; F1's own: "item_missing [expect] 'Pour (phase 2)' ... != ... 'Pour'".
- FIX (scratch joined copy): _names_row reads the entry from the RIGHT (last " (" group, no parens inside; Timeline group
  ends "row N"/"Unique ID N"; else Compare group ""/"prior "/"current " + strip " — <status>" of 7 words); remainder must
  EQUAL "<lane> · <name>" (lane by _fold). Structured-entry branch unchanged. Patterns inline (owns: _names_row only).
- GREEN (scratch): rules file "1 failed, 39 passed in 154.16s": the ONE red is NOT OWNED —
  test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names :581 `assert pso._names_row(entries[0], L, "Pour")`
  (its premise asserts F1's bug: phase 2's entry names 'Pour'). STOP item for the lead: needs `assert not ...` (+ the
  POUR comment/docstring "names BOTH rows" made true) — I may not edit an existing test.
- MUTANTS (scratch copies m2/ m3/, each in its own tree): M1 old prefix tail = G2 as is (AST-equal copy old_names_row.py):
  all 6 new red ("6 failed, 34 deselected"). M2 first " (" + no paren check: "6 failed, 17 passed" (5 new + :581 premise).
  M3 no status strip: "9 failed, 14 passed" (6 new + 2 old OD-1 nested tests + :581).
- census running: scratch/F1-fix/census.py -> census.out (background).
- CENSUS (scratch joined copy with the fix, census.py -> census.out, 498 s): page population timeline 324 / compare 324 /
  d2b 33: entries read 2344, parsed to exactly one row 2341, risk 3, unparsed 0, names-many 0; verdicts before/after: 0 changes.
  Deck population population 648 / d2b 33 / deck23 49 / schedule 31 (OLD layouts' left_off + every deck page): ALL read 6095,
  parsed 6089, risk 6 (name no row), unparsed 0, names-many 0; deck pages' left_off entries 0; _names_row calls during deck
  judging 0 (old and new); deck verdict changes 0. OLD _names_row named >1 row on 0 product entries (F1 has no reach today).
- APPLIED to wt/G2: page_space_oracle.py _names_row only (diff: lines before it and from _expect_faults on identical);
  test_deck_oracle_rules.py additions only (0 lines removed). B023 fixed (s=status), ruff format applied to that file.
  ruff check . "All checks passed!"; format "1854 files already formatted".
- G2 rules file: "1 failed, 39 passed in 144.40s" — the one = :581 premise (NOT OWNED). Proposed edit `assert not ...`
  proven in scratch/F1-fix/proposed: "1 passed in 0.91s".
- running: page_space, progress_oracle, record_2_2, deck (background).
- MUST-HOLD in wt/G2: page_space "203 passed in 73.51s"; progress_oracle "34 passed in 1.39s"; record_2_2 "22 passed in
  2.34s"; deck "48 passed in 354.91s" (0 skipped); rules "1 failed, 39 passed" (the :581 premise, lead's grant needed).
- DONE. Return written.
