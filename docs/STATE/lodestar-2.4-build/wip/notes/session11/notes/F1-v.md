# F1-v notes (independent verifier of F1's fix in wt/G2) — A177 G2
- read: _COMMON-R2 (A177 block), LEAD-RULINGS-A176, -A177 R-1..R-16; F1-fix notes/RETURN as testimony.
- scratch: $B/scratch/F1-v/joined (cp -a of wt/G2), pre (joined + JOIN-fix-v/join's page_space_oracle.py = pre-F1;
  cmp-identical to F1-fix's G2-before copy; diff vs G2 = _names_row only, 57 diff lines).
- producers read in wt/G2: onepager.py :4378 gone=[f"{i.lane} · {i.name} ({item_when(i)}, {spoken.at(i.row, i.uid)})", risk line];
  onepager_compare.py :2169 f"{r.lane} · {r.name} — {r.status} ({_row_when(r)})"; mdy :1755; item_when :3262; Words.at :710;
  _row_when :1542; STATUSES :217 (7); _status :464; uid = str(SchedTask.uid: int), schedule_read._read_task :1152 `int(raw)`:
  NO refusal of a negative UID found (grep uid < 0 only for resources/calendars).
- RED/GREEN: pre copy -k (6 new + :572) "6 failed, 1 passed, 33 deselected in 1.09s" (6 new red by name);
  joined: "1 failed, 6 passed" — the 1 = test_an_entry_naming_two_rows_is_given_to_the_row_only_it_names (:581 premise).
- ruff check . "All checks passed!"; ruff format --check . "1854 files already formatted" (wt/G2).
- running: probes/census.py --decks (own parser probes/myparse.py).
- CENSUS (probes/census.py --decks, own parser probes/myparse.py, 398 s): page pop 324/324/33 + deck pop 648/33/49/31 (old
  layouts; deck pages 0 entries): 6095 entries (3518 timeline, 2571 compare, 6 risk), 3,404,371 entry x row pairs, mine vs
  _names_row DISAGREEMENTS 0; each non-risk entry names exactly 1 row (6089), risk 0 (6). No negative UID in the population.
- DEFECT neg UID (probes/neguid.py, real web seam): 'Lane A · Neg task (3/3/26 to 3/3/26, Unique ID -5)' -> _names_row False,
  item_missing; pre-F1 copy: True, clean. schedule_read `int(raw)` accepts -5, no refusal.
- DEFECT matching teeth: probes/ma_twin.py — Maug (no augmenting loop) red 1 order; MaugP (Maug + proposed :581 `assert not`)
  rules fast "38 passed", page_space "203 passed": with :581 flipped nothing holds R-13 OD-2's matching.
- MUTANTS (mut/M1..M11, rules -k fast + page_space structured test): killed M1 rfind->find, M3 no status strip, M4 `in` for
  endswith, M5 exact lane, M6 no 'ambiguous', M8 regex w/o dates, M11 \d (page_space 3 failed). Survivors: M2 paren check,
  M7 compare-group check, M9 endswith(')') — equivalent on product entries (group = product's own trailing group, no parens,
  always ends ')', is timeline-regex or prior/current); M10 drop 'Unique ID' — NOT equivalent: rules + page_space 203 passed.
- MUST-HOLD wt/G2: rules "1 failed, 39 passed in 142.46s" (:572); page_space 203 passed; progress_oracle 34; record_2_2 "22 passed";
  deck "48 passed in 364.25s" 0 skipped. uptime 20:13 load 2.0.
