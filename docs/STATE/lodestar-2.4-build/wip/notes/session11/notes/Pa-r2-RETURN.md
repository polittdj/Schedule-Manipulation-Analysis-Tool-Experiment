# Pa-r2 RETURN — BUILT — $B/wt/Pa @ e3c2e81; notes $B/notes/Pa-r2.md
R-9 (ATK-P "SURVIVED"): `tests/reports/test_onepager_deck_layout.py` — `test_the_deck_time_on_a_big_schedule` rebound to LP11. Large_Test_File2 MSPDI, swimlane Event, include Handoff, 4 fields (WBS, Outline Number, Total Slack, % Complete), date 2025-06-01. Input pinned (186 tasks, 4 keys); cold (`_em` cleared, fresh session); bound 3 s. NEW `test_the_deck_time_on_a_stress_list` (300/8/6, cold, bound 10 s). Time and load printed.
RED (0.001 s): `2 failed, 19 deselected` (0.706 s; 4.43 s). GREEN: `2 passed` (LP11 K4 0.77 s; stress K8 4.49 s).
Probe, min of 5 (load 0.80→0.82 / 0.83→1.04): LP11 cold min 0.673, max 0.868. Stress cold min 4.706, max 6.697.
R-10 NOT APPLIED. ATK-P: "## R-10: REFUTED … (b) The draws are NOT verbatim. Both DIFFER at `body[10]` (HEAD `late = …`, Pa `pick = sc.pick`)" and "a TABLE-only edit … still gives `1 failed, 110 passed`. The control's literal set at :1262 is outside TABLE". My AST check agrees: draw 35/36 statements, DIFFER at [10]. Compare draw 45/46 DIFFER at [10]; `_compare` 23/34 DIFFER at [0]. words census: `4 failed, 106 passed` (unchanged). Lead still to rule: the :1262 literal; a re-argued class; slides_note's "every compared row" on schedule pairs.
R-11: 22 mutants (2 over the cap) accepted. m14 is equivalent; m14b goes red. 1a stays UNVERIFIED (no non-monotone list in 162 decks).
EXPECTED reds, verified exact (`3 failed, 45 passed in 304.42s`; reds.py full census): compare-264 `slide_pair` 1 only; deck23 four K=1: A26/A17 off_slide 1+1, A28 text_on_text 41, A19 text_on_text 35; schedule dates_not_once 46 only. No other fault.
MUST-HOLD: record_2_2 `22 passed`; layout `21 passed`; POLARIS² twelve 313; brief list green. Env reds: pdf_export 2 pdfdetach. Lockstep reds: pyz 2 → REBUILD NEEDED.
GATE: ruff clean; format 1851; mypy "no issues in 195"; bandit 0.
NUMBERS: the 3 s / 10 s bounds. No src change, mutants or renders.
