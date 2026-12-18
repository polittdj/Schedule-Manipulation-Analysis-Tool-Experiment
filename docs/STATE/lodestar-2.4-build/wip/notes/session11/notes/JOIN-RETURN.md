# JOIN-RETURN (G2 carry-in join, A177) — status PARTLY (one STOP item for the lead)
Tree $B/wt/G2 (HEAD e3c2e81 + Pa/D2b/D2c). Files changed (tests only): deck_population.py, page_space_oracle.py (_expect_faults + its helper _names_row, `import ast`), test_deck_oracle_rules.py, test_lodestar_schedule_words.py. No src.

1. R-1. RED: test_every_schedule_… "AttributeError: 'ScheduleCase' object has no attribute 'files'" "1 failed in 1.18s". Built: DeckCase.schedule; d2b session via builders' _doc/_pair/_ssi + window on session; items from an independent std-lib MSPDI read (= product read on 33/33, whole identity). Population 761: population 648, d2b 33 (== schedule_cases()), deck23 49, schedule 31. AFTER: "1 of 64 decks fail: {'slide_pair': 20} — c3-ssi-compare-window". STOP: d.19 is window-blind — all 20 are moved rows with one side wholly outside the window (8/8 current-out, 12/12 prior-out), HEAD's deliberate drawing (onepager_compare.py:1729 "None when that side lies wholly outside it"). Oracle false positive, fix in deck_oracle._d19 (NOT granted). Proposal proven in scratch/JOIN/d19: c3 judge {}.
2. OD-1. Producers onepager.py:4379, onepager_compare.py:2170. RED "3 failed"; GREEN exact format + maximum matching. Own regression caught (structured left_off) and fixed: page_space "203 passed". Census: 361 cases / 3172 substring pairs; verdict change on old slides 0 of 58.
3. OD-2. Twin green; MA mutant "1 failed, 26 passed" by name.
4. R-8. Own probe d2b fits 31/33, no old-slide fault; RED "Right contains {'d2b': 31}"; GREEN "1 passed", yielded == LEDGER.
5. R-12. RED "1 failed, 110 passed"; GREEN "111 passed".
MUST-HOLD: deck "1 failed, 47 passed" (0 skipped; the d.19 item); deck_layout 23; rules 28; page_space 203; progress_oracle 34; exports 167; painters 100; record_2_2 "22 passed". Gate clean.
LAW 1 (stage E): d2b unselected = UNSELECTED, SENTINEL, LEFT_OUT — none shown. NUMBERS: the 31 fits pin. UNVERIFIED: s7's extras not judged by d.14 (no values).
