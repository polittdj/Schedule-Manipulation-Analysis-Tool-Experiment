# F1-fix-v notes (A177 G2, fixer of F1-v's defects in page_space_oracle._names_row)
- read whole: _COMMON-R2 (A177 block), LEAD-RULINGS-A176, -A177 (R-1..R-16), F1-v-RETURN + notes, F1-fix RETURN + notes, onlyB.py.
- tree state: wt/G2 already carries F1-fix's _names_row (read from the RIGHT) + its 6 F1 tests; :572 test's :581 asserts F1's bug.
- PRODUCERS (re-read in wt/G2): onepager.py draw() `gone=[f"{i.lane} · {i.name} ({item_when(i)}, {spoken.at(i.row, i.uid)})", f"risk: {r.lane} · {r.name} ({mdy(r.date)}, row {r.row})"]`;
  onepager_compare.py `f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})"` (draw + the omitted list :1112) + same risk line.
  Words.at = f"Unique ID {uid}" if schedule else f"row {row}"; uid = str(task.uid), schedule_read._int = int(raw) -> may be NEGATIVE.
  STATUSES = 7 words (doc.rows only; RISK is a layout-only row, listed by the risk line). _row_when = "prior …[, current …]" | "current …".
- RE-RUN of F1-v defects (scratch/F1-fix-v/joined = cp -a of wt/G2, import path printed under it):
  D3 neguid.py: entry 'Lane A · Neg task (3/3/26 to 3/3/26, Unique ID -5)' -> _names_row False, item_missing  => REAL.
  D2 ma_twin.py: e1 names r1 True r2 True; e2 r1 only => an entry CAN name 2 rows after F1 => REAL (no twin).
  D1 :581 asserts F1's bug => REAL; D4 M10 survives => REAL (no Unique ID test).
- RED FIRST (scratch, 4 new twins): -k "unique_id or every_status_the_product or maximum_matching" -> "1 failed, 4 passed, 39 deselected"
  FAILED test_a_negative_unique_id_the_reader_accepts_still_names_its_row.
- FIX: regex `(?:row|Unique ID) \d+` -> `(?:row [0-9]+|Unique ID -?[0-9]+)` + docstring. GREEN scratch: "5 passed, 39 deselected".
- MUTANTS (scratch/F1-fix-v/mut/*, fast rules subset, 7 slow R-8 deselected; :572 red in all = its :581 premise):
  MA old prefix tail 9 failed (F1 tests + 3 new); MB first " (" 9 failed; MC no status strip 10 failed (incl. new statuses twin);
  MD no Unique ID 3 failed (2 new UID twins); ME no augmenting loop 2 failed (new maximum_matching twin + :572).
- :581 (defect 1) NOT edited (OWNS: new twins ONLY) — proposed diff scratch/F1-fix-v/proposed_581.diff; fast subset under it "37 passed".
- APPLIED to wt/G2: page_space_oracle.py (_names_row docstring + its regex line only), rules file (additions only, 0 lines removed).
- CENSUS (scratch/F1-fix-v/census.py, joined copy = wt/G2 with my fix; versions PRE = pre-F1 prefix tail, START = wt/G2 at my start, MINE):
  page pop {timeline 324, compare 324, d2b 33}: read 2344, parsed to exactly one row 2341, risk 3, unparsed 0, many 0; verdict changes 0 (77 s).
  deck pop (761: population 648, d2b 33, deck23 49, schedule 31; OLD layouts + every deck page): 0:380 read 366 / one 363 / risk 3;
  380:761 read 3385 / one 3385 / "Unique ID" entries 1819; unparsed 0, many 0; deck-page entries 0; _names_row calls in deck judging 0;
  verdict changes 0 (100 s + 309 s). TOTAL 6095 read, 6089 one row, 6 risk, 0 unparsed. No negative UID in the population (reach: neguid.py only).
- MUST-HOLD wt/G2 (import path printed under wt/G2): rules "1 failed, 43 passed in 141.86s" (the 1 = :572, its :581 premise, NOT OWNED);
  same file + proposed_581.diff in scratch/F1-fix-v/proposed: "44 passed in 147.72s". page_space "203 passed in 74.97s";
  progress_oracle "34 passed in 1.20s"; record_2_2 "22 passed in 2.23s"; deck "48 passed in 391.13s" (0 skipped); ruff "All checks passed!";
  format "1854 files already formatted". grep _names_row in tests/: page_space_oracle.py, test_deck_oracle_rules.py only.
- FINDING (not probed: UNVERIFIED): session_payload._UID r"0|[1-9][0-9]*" refuses a record row whose uid is "-5", which the live reader accepts.
- DONE. Return written. uptime 20:40, load 2.8.
