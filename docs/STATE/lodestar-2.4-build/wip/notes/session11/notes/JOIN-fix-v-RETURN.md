# JOIN-fix-v RETURN (A177, G2 join fixer) — PARTLY (1 fixed, 1 STOPPED: outside R-15)
File changed (only): `tests/reports/test_deck_oracle_rules.py` (wt/G2). No src. Status md5 f0b81c62 unchanged.

DEFECT 2 (OD-1 M2 survivor) — REAL, FIXED. Re-run (JOIN-v's m2twin.py): join "ok" x4; M2 (augmenting loop removed) "RED … item_missing 'Pour (phase 2)'".
- NEW `test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names` (+ POUR, POUR_TIMELINE, POUR_COMPARE): both formats, every row/entry order; premise asserted (`_names_row(phase 2's entry, 'Pour')` True). By hand: 2 asked − 0 drawn, a matching of size 2 exists → 0 missing; first-come → 1 false item_missing.
- RED (M2 copy): "1 failed, 28 deselected"; whole file under M2 "1 failed, 28 passed" by name. GREEN (wt): "29 passed".

DEFECT 1 (c3-ssi-compare-window slide_pair ×20) — REAL, STOPPED. Re-run: "slide_pair faults 20"; "missing CURRENT wholly outside 8; missing PRIOR wholly outside 12; touching the window 0". HEAD onepager_compare.py:1729 "``None`` when that side lies wholly outside it". The oracle is window-blind: `deck_oracle._d19_slide_pair` :895 checks only that both finishes exist. A false positive. The fix belongs in deck_oracle.py, which R-15 grants for OD-2 only. LEAD TO RULE. JOIN's scratch/JOIN/d19 proposal was not applied.

FINDING (not numbered, not fixed): when only 'Pour (phase 2)''s entry is present, the count is right (1 missing), but the NAME depends on row order. Rows [Pour, Pour (phase 2)] print "item_missing 'Pour (phase 2)'", which is the wrong row (probe scratch/JOIN-fix-v/onlyB.py). Only the detail text is wrong. The fix would tighten the `_names_row` tail, a helper outside "_expect_faults only".

MUST-HOLD (wt):
- deck "1 failed, 47 passed" (0 skipped; the 1 = defect 1)
- deck_layout 23, rules 29, page_space 203, progress_oracle 34, exports 167, painters 100
- words "111 passed", record_2_2 "22 passed"
- ruff/format clean

REBUILD NEEDED (Pa/D2c src).
