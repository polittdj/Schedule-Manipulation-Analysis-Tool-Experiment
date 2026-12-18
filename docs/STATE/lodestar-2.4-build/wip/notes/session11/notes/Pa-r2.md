# Pa-r2 notes (G2 round 2, lead A177) — written as I go
- 11:46Z start. worktree $B/wt/Pa rev-parse e3c2e81acdb3383ee8969e3be67e1aa71640152a (matches). import proven:
  PYTHONPATH=$W/src:$W/tests python -c "import schedule_forensics as s; print(s.__file__)" -> $B/wt/Pa/src/schedule_forensics/__init__.py
- read: _COMMON-R2.txt, LEAD-RULINGS-A176/A177, G2/Pa.md whole, Pa-builder(-RETURN), ATK-P-RETURN FIRST.
- backup of the round-1 build: $B/scratch/Pa-r2/pre-r2.diff + pre-r2-layout.py
## ATK-P verdicts (what I apply)
- R-9 SURVIVED -> apply.
- R-10 REFUTED -> change NOTHING; quote: "## R-10: REFUTED" / "(b) The draws are NOT verbatim. Both DIFFER at `body[10]` (HEAD `late = …`, Pa `pick = sc.pick`)." / "a TABLE-only edit (scratch copy) still gives `1 failed, 110 passed`. The control's literal set at :1262 is outside TABLE, so the grant cannot turn it green."
- R-11 -> state in RETURN.
## R-9 QC-3 / re-measure (ATK-P's timing.py copied to $S/probes, run in my worktree; import path printed = wt/Pa)
- lp11: keys lane ext:188744015 include ext:188743760 extras WBS/Outline Number/Total Slack/% Complete; items 186; K=4
  uptime before load 0.80 / after 0.82; cold min 0.673 median 0.741 max 0.868; warm min 0.647
- big (300/8/6): uptime before 0.83 / after 1.04; cold min 4.706 median 4.969 max 6.697; warm min 1.709
- premise "no plan binds 3 s to a synthetic list": ATK-P SURVIVED (read, not re-run by me: testimony).
## PLAN R-9: rebind test_the_deck_time_on_a_big_schedule to LP11 (reader path as ATK-P's probe, _em cleared = cold, fresh SessionState,
   input pinned: 186 items, 4 selected fields), bound 3 s; NEW test_the_deck_time_on_a_stress_list (300/8/6, _em cleared), bound 10 s.
   Both print time + load average. Red first: both written at 0.001 s, run red by name, then 3 s / 10 s green.
## R-9 RED (both tests written with 0.001-s bounds, worktree; uptime 11:48:29 load 0.69 -> 11:48:37 load 0.79)
`pytest tests/reports/test_onepager_deck_layout.py -k deck_time -s` -> `2 failed, 19 deselected in 7.71s`:
  test_the_deck_time_on_a_big_schedule `assert 0.705966671999704 <= 0.001` (printed `LP11 L2 Handoff, 186 tasks, 4 fields: 4 slides in 0.71 s`)
  test_the_deck_time_on_a_stress_list `assert 4.42972435899901 <= 0.001` (printed `stress 300 tasks, 8 swimlanes, 6 fields: 8 slides in 4.43 s`)
## R-9 GREEN (3 s / 10 s; uptime 11:48:44 load 1.04 -> 11:48:52 load 1.12): `2 passed, 19 deselected in 7.84s`; LP11 4 slides 0.77 s; stress 8 slides 4.49 s
## R-10 (REFUTED by ATK-P -> NOTHING changed). My own independent check ($S/probes/verbatim.py, HEAD archive $S/head vs worktree):
  build_layout.draw vs _timeline.draw: 35 vs 36 stmts, DIFFER first at body[10] (HEAD `late = all_items[len(sc.shown):]`, Pa `pick = sc.pick`)
  build_compare_layout.draw vs _compare.draw: 45 vs 46, DIFFER at body[10]; build_compare_layout vs _compare: 23 vs 34, DIFFER at body[0]
  -> "moved verbatim" premise false; the TABLE is untouched.
- record_2_2 `22 passed in 2.15s`; test_onepager_deck_layout.py whole `21 passed in 225.99s`; schedule_words `4 failed, 106 passed in 27.61s` (= ATK-P's 4, R-10 refuted: unchanged)
- test_onepager_deck.py whole: `3 failed, 45 passed in 304.42s`; FAILED = compare-population, deck23, schedule families ONLY.
  Full census ($S/probes/reds.py -> $S/reds.out, 147.9 s): deck23 = timeline-A26-limits-widest off_slide 1, compare-A17-limits-widest off_slide 1,
  timeline-A28-years-44 text_on_text 41, compare-A19-years-38 text_on_text 35, all K=1 (78); schedule = dates_not_once ONLY (46 over 9 decks);
  compare population = compare-264 slide_pair 1 only. EXACTLY the three expected reds (R-1/R-6/R-7/R-8); no other fault.
- gate: ruff check `All checks passed!`; format `1851 files already formatted`; mypy `no issues found in 195 source files`; bandit exit 0.
- must-hold ($S/musthold.out): POLARIS² twelve all green, sum 313; Pa brief grep list all green except pdf_export `2 failed, 40 passed`
  (both pdfdetach: env) and test_lodestar_pyz `2 failed, 34 passed` (lockstep byte_identical + members verbatim: REBUILD NEEDED);
  date_runs `92 passed, 1 skipped`; page_space `111 passed`; window 15; painters 100; progress_layout 99.
## DONE. RETURN written to $B/notes/Pa-r2-RETURN.md. Nothing in progress.
