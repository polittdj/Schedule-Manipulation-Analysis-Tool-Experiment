# W-verify notes (independent verifier of W) — started 07:52Z 2026-12-05
- ownership: git -C $B/wt/W status --short -> pyz, reports/onepager.py, reports/onepager_compare.py, web/onepager.py, web/onepager_actions.py, tests/lodestar/test_lodestar_schedule_words.py: all owned. OK.
- copies: $S/built (cp of wt), $S/pristine (534b33c5 + W's census file), $S/at89 (89e70076 + W's census file). Imports proven.
- built census file: "108 passed in 33.03s" (builder's claim holds)
- pristine (534b33c5 + W's census): 5 tests -> "6 failed, 1 passed, 101 deselected"; oracle red phrases on pristine: more row would be left off, row(s) matched by Unique ID, row(s) run past, rows left off, the list does not ...; control green
- at89 oracle: Both lists cleared, List cleared, Parsed rows, Rows left off the slide, more row..., row(s)... (all); control "1 passed"
- NOTE: either_wording on pristine is red at its FIRST assert (the note's wording), not via left_off_notice: the reviser's mutant is the real teeth (to re-run)
## next: mutants in $S/mut/<name>
- MUTANTS (copies $S/mut/vN, made by probes/mut.py; census file whole):
  v1 timeline reason=LEFT_OFF_REASON -> "1 failed, 107 passed" (oracle, via the census's 'timeline capacity')
  v2 compare reason=LEFT_OFF_REASON -> "108 passed" SURVIVES; probe p_v2c.py (TP5 pair + compare link to a left-off task): built page/state 'is left off the slide (the selected tasks do not fit one page)', v2 '(the list does not fit one page)' -> GAP
  v3 SUMMARY_COUNTS_ALL for schedule pair -> "2 failed" (oracle, speak_of_tasks[compare])
  v4 compare legend_chips_note no said -> "2 failed"; v5 compare subtitle no said -> "2 failed"; v6 compare workbook EXCEL words -> "2 failed" (workbook-notes)
  v7 left_off_notice recognises only the schedule wording -> "1 failed" (either_wording)
  v8 repeated-name note said_c.row (mixed pair) -> "108 passed" SURVIVES (probe next)
  v9 run-past note 'task' when ANY side schedule -> "1 failed" only test_every_function_that_carries_a_sheet_word_is_typed (source census, not behaviour)
- gate tripwire batch (record_2_2, date_runs, deck_fallback, schedule_shapes) on built: '147 passed, 1 skipped in 139.44s' (skip: LODESTAR_PRISTINE_SRC not set)
- twelve reports files on built: '487 passed, 1 skipped in 218.37s' (skip links.py:1519 'LibreOffice or the PowerPoint-authored control deck is absent' — my copy has no 00_REFERENCE_INTAKE; builder's wt '488 passed')
- web 11 non-browser + lodestar surface_uid, page_hygiene, studio_api, change_log_complete, studio_schedule_controls on built: '339 passed in 58.23s' (MUST-HOLD surface_uid::test_rows_left_off_a_full_slide_are_a_warning_of_their_own inside)
- extra: compare, schedule_read, session_payload_uid, gantt_consistency, schedule_actions, restore_api on built: '1 failed, 431 passed' — the 1 = schedule_read::test_no_tracked_schedule_comes_near_either_cap 'assert 0 >= 14', red in my pristine copy too (a copy has no git-tracked schedules): ENV OF MY COPY
- statics: ruff check . (run in wt; only the gitignored .ruff_cache touched, git status unchanged) 'All checks passed!'; format '1702 files already formatted'; mypy src (built) 'Success: no issues found in 195 source files'; bandit exit 0
- v8 probe p_v8.py (Excel prior a.xlsx + schedule TWINS_CURRENT, window 03-01..03-17): built page/state '2 prior and 1 current row(s) matched by Unique ID', '1 row(s) run past'; v8 -> 'current task(s) matched'; v9 -> '1 task(s) run past' (census kills v9 only by the source census). No test pins a MIXED pair's two V1 sentences -> GAP
- reviser's mutant mr (named = set(left_off_note(gone))): census "3 failed" (speak_of_tasks[timeline|compare], either_wording) — holds. (surface_uid reds in that run = my mut copy lacks lodestar/ dir; not counted)
- pyz rebuilt in $S/built: 'wrote lodestar/LODESTAR.pyz (1,705,373 bytes, 59 members)' = wt's bytes (cmp same); test_lodestar_pyz '36 passed' (after copying .githooks into my copy); py310 '11 passed'; 3.10 probe (builder's script, MY pyz): '22 tasks left off', page+xlsx task(s) matched True, row words []
- PROPOSED FIX for v2, proven: fixtest.py adds a compare link first->last key on the crowded schedule pair in _w_sessions(True): fix_v2 '2 failed, 106 passed' (oracle, workbook-notes), fix_built '108 passed'
- not reached: renders (brief: none required); LAW 1 (no item marked); date_runs pristine-compare skip; wt-only intake (links.py:1519 skip)
## DONE — verdict PASS-WITH-ISSUES (WV-1 gap v2, WV-2 gap v8/v9)
