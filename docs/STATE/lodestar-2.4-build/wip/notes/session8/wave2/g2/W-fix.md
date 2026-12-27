# W-fix notes (started 08:15Z 2026-12-05)
Worktree $B/wt/W at 534b33c5 + builder's uncommitted W work. Defects: WV-1 (Compare V3 link reason, gap), WV-2 (mixed pair V1 words, gap).
## Done
## In progress
- reading verifier notes / probes
- import proven: PYTHONPATH=$M/v2/src -> .../W-fix/v2/src/schedule_forensics/__init__.py (M=$B/scratch/W-fix; v2/v8/v9 = cp of W-verify/mut/*, diff vs wt = the one mutant line each, test file identical)
- WV-1 REPRODUCED: cd $M/v2; census -> "108 passed in 35.35s"
- WV-2 REPRODUCED: p_v8.py on wt: '1 row(s) run past', '... 2 prior and 1 current row(s) matched'; v8: '... current task(s) matched'; v9: '1 task(s) run past'
- EDITS (tests/lodestar/test_lodestar_schedule_words.py only): _w_sessions(True) crowded pair: keep mapping answer, add compare link keys[0]->keys[-1]; speak_of_tasks[compare] asserts op.LEFT_OFF_TASKS_REASON on page+api and not op.LEFT_OFF_REASON; NEW test_a_mixed_pair_keeps_the_excel_words_of_the_reports_sentences[current|prior]
- wt: -k "mixed..reports or speak_of_tasks" -> "5 passed, 105 deselected in 4.75s"
- RED: v2 census -> "3 failed, 107 passed in 29.44s" (no_surface..rows, speak_of_tasks[compare], [workbook-notes]); v8 -> "1 failed, 109 passed in 29.65s" (mixed..reports[current]); v9 -> "3 failed, 107 passed in 30.26s" (every_function..typed, mixed..reports[current], [prior])
- GREEN wt: census "110 passed in 30.28s"; ruff "All checks passed!"; format "1702 files already formatted"; mypy "Success: no issues found in 195 source files"; bandit exit 0
- must-hold: surface_uid + web onepager_page + compare_page "54 passed in 8.50s"; record_2_2 + date_runs + deck_fallback "139 passed, 1 skipped in 121.03s"
- NOT re-run (src untouched by fix; census file imported by no other file): schedule_shapes, the twelve reports files, web surface_uid/change_log_complete; no rebuild (no archive member changed by the fix)
## DONE 08:23Z
