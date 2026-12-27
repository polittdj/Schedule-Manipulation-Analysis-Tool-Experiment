# F1-v RETURN — FIX-NEEDED (uptime 20:13, load 2.0)
F1 itself is fixed: red on the pre-F1 copy ("6 failed, 1 passed, 33 deselected"; the 6 new tests red by name), green on wt/G2.
My parser (from the producers' f-strings, probes/myparse.py) vs _names_row, page + deck populations: 6095 entries, 3,404,371 entry x row pairs, DISAGREEMENTS 0.
DEFECTS
1. MUST-HOLD red: `pytest tests/reports/test_deck_oracle_rules.py` -> "1 failed, 39 passed in 142.46s":
   test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names (:581 asserts F1's bug as its premise).
2. After the proposed `assert not` at :581, OD-2's matching has no test. Mutant MaugP (augmenting loop removed + :581 flipped): rules
   "38 passed", page_space "203 passed". A twin that keeps it red (probes/ma_twin.py): rows ('A · B','C'), ('A','B · C'); entries
   'A · B · C (…)' (names both rows) and 'a · b · C (…)' (names r1 only). Maug -> "item_missing 'B · C'".
3. Regression on a negative Unique ID: `\d+` does not match it. Through the real web seam (probes/neguid.py), schedule_read accepts
   UID -5 and the entry is 'Lane A · Neg task (3/3/26 to 3/3/26, Unique ID -5)'. _names_row returns False, so the oracle prints
   "item_missing 'Neg task'". The pre-F1 matcher returns True.
4. The "Unique ID" branch has no test. Mutant M10 (drops it) survives the rules file and page_space ("203 passed").
MUTANTS (11): M1, M3, M4, M5, M6, M8 and M11 go red by name. M2, M7 and M9 survive; each is equivalent on the product's entries (the trailing group is
the product's own). M10 survives and is
NOT equivalent (defect 4).
MUST-HOLD (wt/G2): page_space 203 passed; deck "48 passed in 364.25s" (0 skipped); progress_oracle 34 passed; record_2_2 "22 passed";
ruff clean, "1854 files already formatted".
UNVERIFIED: whether a real MS Project file can carry a negative UID. STATUSES is hard-coded in the oracle (it matches today).
