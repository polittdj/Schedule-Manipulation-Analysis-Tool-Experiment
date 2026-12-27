# F1-v-r1 RETURN — FIX-NEEDED (uptime 21:13, load 1.9)
F1 itself is FIXED in wt/G2. The 9 F1 tests fail on the pre-F1 copy: "9 failed, 2 passed". On joined they pass. The pre-F1 matcher matches JOIN-fix-v's 17:07 copy.

DEFECTS
1. MUST-HOLD red. Command: `pytest tests/reports/test_deck_oracle_rules.py` in wt/G2. Result: "1 failed, 43 passed in 156.08s". The failing test is test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names. Line :581 asserts F1's bug as its premise: `assert False = _names_row('Logistics · Pour (phase 2) (3/2/26 to 3/10/26, row 3)', 'Logistics', 'Pour')`. When I flip it to `assert not` in scratch/flip, the test gives "1 passed". Its docstring and the POUR comment ("names BOTH rows") are stale.
2. Minor blind spot: the docstring claim is false for Compare. In a Compare slide, a risk's entry `risk: Logistics · Gate (3/2/26, row 3)` names a row ('risk: Logistics', 'Gate') (probes/riskcmp.py: oracle "named", mine False). A Compare row's entry always carries " — status" and a prior/current group, so the product's text does tell the two apart. This gap only lets real faults go unreported; it never reports a fault that isn't there. It has no reach in the population: no swimlane is named "risk: …".

RAN
- My parser (probes/myparse.py) is built from the producers' f-strings, mdy, Words.at, _row_when and STATUSES. I compared it with _names_row on every (entry, row) pair:
  - page population (681): 2344 entries, 0 unparsed, 0 disagreements
  - deck old slides (761): 3751 entries, 0 disagreements
  - deck pages: 1052 pages, 0 entries
  - product-made adversarial names (probes/adversary.py): 5883 entries, 0 disagreements. Only "A · B · C" names 2 rows, and the product's text is identical for both.
  - Harness teeth: the same run gives 18 disagreements on pre-F1, 21 on K1 and 2241 on K7.
- MUTANTS (11):
  - Red by name: K1–K7 and K9, plus K11 (no augmenting step), which goes red on the maximum-matching test.
  - K8 (no prior/current gate) and K10 (no paren check) survive. Both are equivalent on product text: no producer's group holds "(" or ")", and every group is Timeline-, risk- or Compare-shaped. Each gave 0 disagreements on the page census and the adversary run.
- MUST-HOLD: page_space "203 passed"; deck "48 passed in 393.85s" (0 skipped); progress_oracle "34 passed"; record_2_2 "22 passed"; ruff "All checks passed!"; format "1854 files already formatted".

UNVERIFIED: whether a real file can hold a negative Unique ID. The "ambiguous" status was not reached in my adversary run; the hand twins cover it.
