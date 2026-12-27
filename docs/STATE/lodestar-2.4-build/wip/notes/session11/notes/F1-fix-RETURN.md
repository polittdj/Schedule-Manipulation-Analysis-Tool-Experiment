# F1-fix RETURN — status PARTLY (one STOP item: a line I do not own). uptime 19:48, load 2.1
FIX (wt/G2, `tests/reports/page_space_oracle.py::_names_row` + docstring only): read from the RIGHT — last " (" group (no parens: dates, "row N", "Unique ID <int>"); a group
ending row/Unique ID = Timeline; ""/"prior "/"current " = Compare, then " — <status>" (7 STATUSES words) stripped; remainder
must EQUAL "<lane> · <name>" (lane by _fold). 
RED (unfixed G2 copy): 6 new tests "6 failed"; F1: "item_missing 'Pour (phase 2)' != 'Pour'".
GREEN (wt/G2): rules "1 failed, 39 passed in 144.40s"; page_space 203 passed; deck "48 passed" (0 skipped); progress_oracle
34 passed; record_2_2 "22 passed"; ruff check / format clean.
STOP: the 1 red is NOT MINE — test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names :581
`assert pso._names_row(entries[0], L, "Pour")  # the premise: phase 2's entry names 'Pour'` asserts F1's bug. Needs
`assert not …` (scratch/F1-fix/proposed: "1 passed"), plus its docstring and POUR comment ("names BOTH rows").
TWINS (6 new): F1 case; prefix + inside ('Pour'/'Pour (phase 2)', '464'/'R1464'); names holding " (" " · " " — " (7
statuses); Compare entry whose name reads like Timeline text; status never part of the name; two namesakes + 'Test (2)'.
MUTANTS (own copies): M1 old prefix tail (AST-equal to G2's) 6/6 new red; M2 first " (" 5 new red; M3 no status strip 6 new +
2 old OD-1 red. CENSUS (census.py/.out): page pop 2344 entries -> 2341 one row, 3 risk, 0 unparsed; deck pop (648/33/49/31) total 6095 ->
6089 one row, 6 risk, 0 unparsed, 0 many; deck pages 0 entries, 0 _names_row calls in deck judging; verdict changes 0/0. Old
rule named >1 row on 0 product entries: F1 has no product reach today.
UNVERIFIED: a "risk: …"-named swimlane is ambiguous in the product's own text.
