# W notes (sub-stage W, group G2) — started 07:22Z 2026-12-05
- worktree $B/wt/W at 534b33c5, clean. Import proven: PYTHONPATH=$W/src -> .../wt/W/src/schedule_forensics/__init__.py
## Done
## In progress
- reading B11-verify V1/V3, B11fix, the PAUSED patch
- 07:2xZ (date -u read 07:22 before, 07:29 after) applied PAUSED patch hunk (TWINS_*, APART_*) to tests/lodestar/test_lodestar_schedule_words.py (git apply clean).
- anchors found by name at 534b33c5: onepager.py words/Words:640-720, size_notes:1900, left_off_note:1959, legend_chips_note:1970,
  left_off_subtitle:1982, LEFT_OFF_REASON:3326, build_layout.draw uses all four (3623-3749, has `derived`);
  onepager_compare.py repeated-name note :723 (said_p/said_c/both in scope), scene :1721 (doc.said available), draw :1926-2097;
  web/onepager.py left_off_notice:499 (exact-equality filter), LEFT_OFF_LEAD:518; onepager_actions._left_off_notes:1194 (2 callers
  1219 timeline, 1251 compare); lodestar_studio._left_off_notices:350 calls left_off_notice(lay) (P1's file: NOT mine).
- pins checked: test_lodestar_surface_uid.py:403 "rows left off" = EXCEL list (long.xlsx) HOLDS; test_onepager_window.py:552
  "run past the date window" substring survives "task(s) run past…" HOLDS; schedule_shapes:282 is the TIMELINE "item(s)" sentence (untouched).
- FOUND, not mine: reports/onepager_links.py:435 default reason "is no longer in the list" (a link's end gone) — LIST for later.
- QC-3 (executed on 534b33c5, probes in $B/scratch/W/probes/): v1.py reproduces V1(i) on page/state/xlsx ("2 prior and 1 current row(s)
  matched by Unique ID") and V1(ii) "1 row(s) run past the date window's edge" on page/state (NOT in the xlsx: the workbook carries no
  layout notes — brief's "xlsx" for run-past FELL; test asserts it on page/state only). crowd.py: a crowded schedule (C-core plan()+60)
  leaves 23 off on Timeline AND Compare; subtitle "23 rows left off", note "(the list does not fit one page; …", legend "1 more row",
  AND SUMMARY_COUNTS_ALL "the rows left off the slide included" said of a schedule PAIR (not in the brief's list: mine, onepager_compare).
  No "assumed" filing today (exact-equality filter matches the Excel wording). Excel control: _crowded_rows() gives NO legend note
  (xl.py/xl2.py) — FELL; the schedule's own tasks written as an Excel list with Unique IDs (xl3.py) give one -> control uses _as_rows().
- TESTS written (census file, end): _w_sessions/_w_census, LIST_WORDS (2nd oracle) + LIST_WORDS_LATER (pdf _ANNEX_HEAD), 5 tests.
- RED on 534b33c5 source: pytest tests/lodestar/test_lodestar_schedule_words.py -k "schedule_pair_never or calls_it_a_list or speak_of_tasks or either_wording or excel_session_keeps" -> "6 failed, 1 passed, 103 deselected" (control green); oracle red phrases:
  more row would be left off, row(s) matched by Unique ID, row(s) run past, rows left off, the list does not fit one page (reports' only).
## Next: source edits (onepager.py left_off_note/legend_chips_note/left_off_subtitle/LEFT_OFF_REASON tasks; onepager_compare.py :723,
## :1721, draw; web/onepager.py left_off_notice(lay, said) both wordings + tasks lead; onepager_actions._left_off_notes(lay, said)).
- 07:33Z SOURCE EDITS DONE (onepager.py: left_off_note(…, said), legend_chips_note(…, said), left_off_subtitle(…, said),
  LEFT_OFF_TASKS_REASON + draw passes `spoken`; onepager_compare.py: :723 both.row, scene doc.said.row, draw passes doc.said,
  SUMMARY_COUNTS_ALL_TASKS, LEFT_OFF_TASKS_REASON; web/onepager.py left_off_notice(lay, said=EXCEL_WORDS) recognises both wordings,
  LEFT_OFF_LEAD_TASKS fallback; onepager_actions._left_off_notes(lay, said) from both callers). TABLE: legend_chips_note SLIDE_ROWS->HELPER;
  left_off_subtitle + build_compare_layout.scene REMOVED (carry no stem now); SUMMARY_COUNTS_ALL, LEFT_OFF_LEAD retyped "excel:".
- GREEN: `PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_schedule_words.py -q -p no:cacheprovider` -> "108 passed in 33.20s"
  (110 ids before minus the 2 FUNCTIONS params removed with their TABLE entries). ruff/format/mypy(4 files) clean.
## Next: mutants M1-M3 + reviser's in scratch copies; then 89e70076 red of the oracle; then gate.
- MUTANTS (scratch copies $B/scratch/W/m1 m2 m3 mr, census file each, import proven in each copy):
  m1 left_off_note always the list's words -> "5 failed, 103 passed" (oracle, speak_of_tasks[timeline|compare|workbook-notes], either_wording)
  m2 V1(i) "row(s) matched" put back -> "2 failed, 106 passed" (schedule_pair_never…, oracle)
  m3 subtitle count always the schedule's words (Excel routed through them) -> "1 failed, 107 passed" (test_an_excel_session_keeps…)
  mr reviser's (left_off_notice exact equality, list wording only) -> "3 failed, 105 passed" (speak_of_tasks[timeline|compare], either_wording)
- 89e70076 scratch copy ($B/scratch/W/at89, import proven, my test file dropped in): the 5 new tests -> "6 failed, 1 passed, 101
  deselected" (control green); the oracle finds ALL 11 LIST_WORDS phrases there (Both lists cleared, List cleared, Parsed rows, Rows left
  off the slide, more row would be left off, row(s) matched by Unique ID, row(s) run past, rows left off, the list does not fit one page,
  the prior list, ▦ DATA and the Excel list). On 534b33c5: the reports' 5 only (above).
## Next: gate files.
- gate: tests/reports 4 files -> '147 passed, 1 skipped in 136.35s' (skip = date_runs:1795 LODESTAR_PRISTINE_SRC not set, env); twelve tests/reports files -> '488 passed in 214.49s'
- gate: 11 tests/web/test_onepager_*.py (non-browser) + tests/lodestar/test_lodestar_surface_uid.py -> '244 passed in 52.32s'; extra batch (lodestar change_log_complete, studio_api, schedule_controls, page_hygiene; reports compare, review_2_2, summary_fit, pdf_export, schedule_read, session_payload_uid; web gantt_consistency) -> '2 failed, 650 passed' = the 2 pdfdetach env reds only
- gate: ruff . 'All checks passed!'; format '1702 files already formatted'; mypy src 'Success: no issues found in 195 source files'; bandit exit 0; build_lodestar 'wrote lodestar/LODESTAR.pyz (1,705,396 bytes, 59 members)'; test_lodestar_pyz '36 passed'; py310 (LODESTAR_PYTHON310 set) '11 passed'; 3.10 probe ($B/scratch/W/probes/py310.py, PYTHONPATH=pyz, 3.10.20): 22 left off, subtitle '22 tasks left off (does not fit one slide)', page+xlsx 'task(s) matched' True, page 'task(s) run past' True, tasks left-off note True, row words [] (xlsx carries no run-past note: by design)
- RENDER (1, budget 1): $B/scratch/W/shots/dark_crowded_pair_compare.png — Dark, scripting on, crowded schedule pair: the slide's subtitle stands on ONE line inside the slide, ends '23 tasks left off (does not fit one slide)', nothing clipped or overlapping; (seen also: P2's '1 · THE TWO LISTS' heading)
- 07:50Z tidy: the scene's split literal joined (same bytes); rebuilt pyz (1,705,373 bytes); pyz+census+window "159 passed"; py310 "11 passed";
  3.10 probe same result; ruff ./format ./mypy src clean. Diff for carry-in: $B/notes/W.diff (src + tests only; NOT the .pyz).
## STATUS: DONE. Left for later / not mine (LISTED in return): studio's left_off_notice(lay) call (P1's file) names no words -> fallback
## lead stays LEFT_OFF_LEAD for a schedule IF the density sentence is ever absent (never seen) — P2 to pass said=; pptx left_off_text
## ("N rows are left off this slide … Every row …") and pdf _ANNEX_HEAD "Rows left off the slide" (D2; exempted by exact phrase on pdf);
## reports/onepager_links.py:435 default "is no longer in the list"; Compare drawer "Compared rows —" and "1 · The two lists" (P2);
## size_notes and the subtitle count a left-off RISK as a task on a schedule slide with a register (pre-existing in size_notes; UNVERIFIED by run).
