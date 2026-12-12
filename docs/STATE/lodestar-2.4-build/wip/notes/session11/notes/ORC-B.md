# ORC-B notes (R-6 in wt/D2b, after ORC-A) — 2026-12-06
- read: _COMMON-R2 (A177 block), LEAD-RULINGS-A176, LEAD-RULINGS-A177 (R-1..R-11, R-6 whole), ATK-O-RETURN (R-6 SURVIVED:
  deck 46/46 explained, HEAD old 31/31; hazard: per-item extras NOT keyed by (lane, name)), ORC-A-RETURN + ORC-A.md.
- wt/D2b rev-parse e3c2e81; ORC-A's edits present (deck_oracle, page_space_* , 2 new tests). Import proof:
  PYTHONPATH=wt/src:wt/tests -> .../wt/D2b/src/schedule_forensics/__init__.py
- QC-3 anchors by name (all found): page_space_oracle._date_faults no-runs branch (`elif not d.runs and d.start and d.finish`),
  Expect (no extras field), judge() -> _date_faults(sc, out, notes) (no expect passed); deck_oracle._page_expect, _d01_page_fault;
  product reports/onepager.py extras_text (" · {label} {value}", empty skipped), :3682 label += more; onepager_compare :1928
  (no extras on a risk or a row with no current side).
- probe p1 (wt, unamended): no D2b schedule case has a no-run bar with extras (s7-extras: all bars carry runs) -> a new case needed.
- probe p2: 2-day bars 3/2-3/4 and 3/9-3/11 beside a bar to 2028 (APART defs, Stage+Phase selected) -> both short bars no runs,
  label = old label + " · Stage (Text3) S1 · Phase (Text2) P1"; unamended oracle: dates_not_once on both (Timeline and Compare).
- existing pins to keep (test_onepager_date_run_rules.py, NOT mine): detail prefix "a bar with no date runs, and 'Short hop' does
  not end" and "'(1/2/27 – 1/3/27)'" quoted in it.
- RED FIRST (wt, unamended oracle; population gains `ScheduleCase.values`, `_s8`, `S8_VALUES`, cases
  s8-extras-no-date-runs-timeline / -compare, no Expect wiring yet):
  `pytest tests/reports/test_onepager_page_space.py -k s8` -> "2 failed, 2 passed, 187 deselected in 1.16s"; the two
  test_every_schedule_case_is_clean[s8-...] red with dates_not_once item:0 / item:2 "... does not end '(3/2/26 – 3/4/26)'".
- BUILT (wt/D2b): page_space_oracle — `Run`, `extras_run(run)` (" · <label> <value>", empty skipped: the ORACLE's own),
  `Expect.extras` ((item index, runs) — keyed by the item's INDEX on the slide, never (lane, name)), `_date_faults(sc, expect, ...)`
  no-runs branch: label == name + " " + old ending + ONE expected run (squeezed), nothing else; module docstring amended (incl. the
  two-runs note: an extras value is "a date of its own" only if it literally holds the date text). judge passes expect.
  page_space_population — `ScheduleCase.values`, `_s8`, `S8_VALUES`, two cases s8-extras-no-date-runs-timeline/-compare;
  build_schedule maps values by Unique ID -> item index (none on a risk / no-current-side row).
  deck_oracle — `_page_extras(d, k)` (whole-key run by `_Deck.row`; pair key when the case has ONE row of it; namesakes under a
  pair key: any of the key's runs or none — d.14 matches), `_page_expect` passes it (d.1; R-8's old-slide judgement too).
- GREEN: page_space -k s8 "4 passed"; twins -k "no_date_runs or no_run_label" "10 passed" (8 twins red by name dates_not_once item:0).
- RED FIRST deck d.1 ($S/red = archive + 7 D2b files, _page_expect without extras): rules -k d1_ "2 failed" (both new tests); wt "2 passed".
- MUTANTS (archive + 7 D2b files, import printed under each copy):
  m1 equality -> endswith: "2 failed, 14 passed" (the-dates-twice [timeline], [compare]);
  m2 oracle ignores Expect.extras: "14 failed, 2 passed" (s8 clean x2, no_date_runs x2, twins x8, both d1_);
  m3 _page_extras folds whole keys to (lane, name): "1 failed, 15 passed" (test_d1_extras_of_two_namesakes_keyed_by_the_whole_row_cannot_collide).
- ruff check "All checks passed!"; format "1852 files already formatted"; mypy "no issues found in 195 source files"; bandit exit 0.
- MUST-HOLD (wt, one at a time): progress_oracle 34; page_space 201 (187 + 14 new); deck_oracle_rules 21; record_2_2 "22 passed";
  onepager_deck "42 passed, 6 skipped"; date_run_rules 52; date_runs "92 passed, 1 skipped" (LODESTAR_PRISTINE_SRC not set: env);
  label_drop 25; label_ghost 32; layout_rules 36; legend_caption 31; log_counts 13; painters 100; progress_layout 99;
  painters_render 46; web page_space_browser 42; lodestar page_space_browser 41; lodestar glyph_table_browser 19 — all passed.
- MERGES: $S/mb = archive e3c2e81 + Pa's 7 files + ORC-A/m's 7 D2b files (BEFORE); $S/m = same + my 7 D2b files (AFTER); every
  copy cmp-equal printed; ORC-A/m vs wt differs only by my R-6 lines (removed lines listed). Imports printed under each copy.
- BEFORE ($S/before_schedule.txt, schedule family 31 decks, 88 s): dates_not_once judged 42, yielded 4 (schedule-compare-30-tasks);
  FAILING 8 (120-1-6 1, 300-1-2 2, 300-1-6 2, 300-3-2 1, 300-8-2 2, 300-8-6 4, compare-120 10, compare-300 20).
- AFTER ($S/after_census.txt, all 728 non-d2b decks, 271 s): schedule family dates_not_once judged 0, yielded 0; FAILING 0;
  old_slide_fault cases 4 = R-8's ledger exactly (A26 legend:4 1, A17 legend:8 1, A28 frame 41, A19 frame 35): ORDER hazard closed.
- AFTER merge: test_onepager_deck.py "1 failed, 47 passed" — the one red is R-1's by name
  (test_every_schedule_of_the_deck_population_draws_a_correct_deck: AttributeError 'ScheduleCase' has no 'files'; the G2-JOIN's);
  test_onepager_deck_layout 21 passed; deck_oracle_rules 21; record_2_2 22.
- DONE. Return written.
