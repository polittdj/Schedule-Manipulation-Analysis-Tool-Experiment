# F1-fix-v RETURN — PARTLY (one STOP: defect 1's line is outside my OWNS). uptime 20:40, load 2.8
F1-v's four defects re-run in scratch/F1-fix-v/joined (cp -a of wt/G2): all REAL.
FIX (wt/G2, `_names_row` only): the Unique ID group's pattern `(?:row|Unique ID) \d+` becomes `(?:row [0-9]+|Unique ID -?[0-9]+)`. The docstring now says the reader's `int(raw)` can give a negative UID.
NEW TWINS (additions only, 0 lines removed): schedule-entry Unique ID group (D4), negative UID -5 (D3), every product `STATUSES` word, maximum-matching twin from ma_twin (D2).
RED: -k new twins -> "1 failed, 4 passed" (FAILED test_a_negative_unique_id_the_reader_accepts_still_names_its_row). GREEN: "5 passed".
MUTANTS (fast subset, each red by name): MA old prefix tail 9 failed; MB first " (" 9; MC no status strip 10; MD no Unique ID 3 (both UID twins); ME no augmenting loop 2 (matching twin).
CENSUS (census.py; PRE/START/MINE): page pop 681 + deck pop 761 (population 648, d2b 33, deck23 49, schedule 31): 6095 entries read, 6089 -> exactly one row, 6 risk, 0 unparsed, 0 many, 1819 "Unique ID"; verdicts PRE = START = MINE (0 changes).
MUST-HOLD wt/G2: rules "1 failed, 43 passed" = test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names (:581 asserts F1's bug). STOP: needs scratch/F1-fix-v/proposed_581.diff (flip to `assert not`, fix the comment and docstring); with it "44 passed in 147.72s". page_space 203 passed; progress_oracle 34; record_2_2 "22 passed"; deck "48 passed" 0 skipped; ruff/format clean.
UNVERIFIED: whether a real MS Project file can hold a negative UID. Also untested: session_payload._UID refusing a record with uid "-5" — not probed, so a save/restore failure is not established. A "risk: …" swimlane is ambiguous.
