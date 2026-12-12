# C-REVIEW — independent carry-in reviewer of C' (lead A182). Notes as I go.
Started: (see date below)
T = $B/wt/JOIN2 (detached at #738 head f258dcdc + C' staged)
## status
- read: _COMMON-S16, STAGE-RULES, LEAD-RULINGS-A181 (whole), LEAD-RULINGS-A182 (whole), lanes/SPL.md
- next: (1) anti-weakening of 4 existing test files
Fri Dec 11 12:37:45 UTC 2026

## (1) ANTI-WEAKENING (12:45Z) — every changed line of the 4 EXISTING test files (git diff --cached)
Import trap proved: schedule_forensics.__file__ = T/src/schedule_forensics/__init__.py.
### tests/reports/test_onepager_progress_layout.py (R-95 item 1-3; R-95's "7")
- SSI_WITNESSES prior 6997: 0.736842 -> None (comment keeps old value + done point 2025-02-07 vs table stop 2024-11-01). R-95. MOVED-AS-RULED.
- SSI_WITNESSES prior 4136: 0.27477 -> None (done pt 2024-05-31 vs stop 2023-12-01). MOVED-AS-RULED.
- SSI_WITNESSES current 6997: 0.710145 -> None. MOVED-AS-RULED. current 4136: 0.276181 -> None. MOVED-AS-RULED.
- COMMITTED LTF2 6997: 0.091163 -> None; LTF2 4136: 0.164627 -> None. MOVED-AS-RULED.
- ADDED (R-95 item 2): prior 3951 0.837209, prior 4074 0.913478, current 3951 0.831933, current 4074 0.889789, LTF2 1468 0.693548,
  LTF2 3981 0.683805 — re-computed by awk here (k and part and done-point dates all equal the literals). STRENGTHENED.
- test_the_committed_file_s_witnesses + test_the_committed_24h_file_and_large_test_file_2_witnesses: NEW assert
  `_table_stop(rel, uid, _done_point(...)) == TABLE_STOPS.get(...)` (stop read off S0's table at the test's own done point). STRENGTHENED.
- census test_only_non_summary_tasks_with_a_done_day_carry_a_done_part: `got == want` -> `got == want - stopped` (stopped derived
  from the TABLE via _table_stop and the test's own _whole_days, never unshaded_why/_done_part: R-95 item 3); `all(... ==1.0 for
  want_complete)` -> `for want_complete - stopped`; NEW `len(stopped)==23`, `all(done_part is None for stopped)`. MOVED-AS-RULED + STRENGTHENED.
- NEW test test_each_committed_document_is_the_conversion_of_its_table_entry (reader == table per fixture). STRENGTHENED.
- docstrings: text updated to C'. EQUIVALENT.
- COUNT (R-95 item 2), AST count of numeric (float) done parts in the lists, HEAD vs staged:
  SSI_WITNESSES 4 -> 4; COMMITTED 5 -> 5 (non-1.0: 2 -> 2). Did NOT go down.
### tests/reports/test_onepager_progress_exports.py (R-95's "10")
- SSI_SPANS {6673,3849,3858,7195,7199} -> {6673,7195,7199}; EXPECTED SSI-T/SSI-C derive spans and marks from it: 2 cases x
  (test_each_exporter_paints_one_done_span_per_shaded_item, ..._one_done_mark_...) x FMTS + the pdf-restroke count = the 10.
  R-95 item 3; the lane module adds test_the_ssi_slides_paint_no_done_part_and_no_done_mark_on_3849_and_3858 (PPTX+PDF). MOVED-AS-RULED.
  The span/mark tests assert set EQUALITY on the layout, so the smaller set still refutes an extra span.
- comments: EQUIVALENT.
### tests/reports/test_onepager_deck_exports.py (R-90 item 5, the F3 split)
- test_a_fitting_deck_exports_the_old_bytes: digest of the MOVED case (large-test-file-Honeycutt) now over the export with 3948's
  done part PUT BACK (0.857527 = 319/372, re-computed) — must still equal the OLD F3_DIGESTS; NEW: put-back bytes != new bytes;
  new bytes pinned in F3_MOVED_NOW; NEW: per case, the unshaded item set == F3_MOVED (only 3948, only that case). The old per-case
  `data == _old_export(...)` assert is kept. MOVED-AS-RULED + STRENGTHENED.
### tests/reports/test_schedule_read.py
- module docstring "Nothing here needs Java or a browser." -> names the one Java test (skips by name). EQUIVALENT (true now).
- every other line is an ADDITION (imports, hash pin of _refuse_unread_assignments, new tests). No existing assert touched.
VERDICT (1): 0 LOOSENED.

## (3) INTERACTION READ with #738's lanes S and X (12:55Z) — by reading, each against the code it calls
- Lanes S/X since the lane base e0a0c215 touched lodestar_studio.py only in the tour sentence (X): disjoint from C''s
  `_unshaded_notices` + its ONE call site in `page_model` (`model.notices += ...`, appended after the page's own notices, before
  `_consume`'s banner). PageModel.notices is a per-call list (field default_factory / local lists at :445, :544): no shared state.
- RESTORE (S's session_payload): `schedule_from_record` never holds a schedule (doc.schedule None), reads the 12th cell; C' writes
  eleven cells on a treated row (format unchanged) -> a restored C' deck draws those bars unshaded; `unshaded_named` returns () with
  no schedule -> NO notice after a restore (R-90 item 4, README owed at stage F). Held by the lane test
  test_the_timeline_page_names_the_drawn_bars_and_nothing_leaves_it (restore through the real route under S's restore path) — run in the gate.
- `_done_part`'s only caller is `document()` (grep: line 234); restore never calls it.
- NOTE (not new behaviour): a record written BEFORE C' (2.4.0 / the 2.5 dev archive, 12 cells on a now-stopped task, e.g. 6997)
  restores SHADED across the stop, and the page says nothing (no schedule). C' does not change that path; SPL-V1 listed it UNVERIFIED.
  For stage F's README / ADR sentence beside R-90 item 4.
- MARKING (S, X): the notice is page-only — `caveat()` escapes title/text/items with `_e`; it also enters the state API JSON
  (`as_json`, live page state, loopback) like every other notice; print CSS shows only `.ls-print-zone` (notices do not print);
  no export/record/workbook Notes/doc.notes carries it (lane test asserts on pptx/pdf/xlsx members). X's `render_xlsx(marking=)`
  untouched by C'.
- Compare: the notice reads `st.onepager_current` and the deck's drawn keys; lane test test_compare_names_the_current_schedule_s_bars_only.
- reader: no NEW ScheduleError (every added raise is the internal `_NotAllowed`, caught at `_CalendarFile.read` (+OverflowError),
  `_calendar_file`, `_judged_on`) -> no new refusal, no schedule content in a message.

## (2) GATE in progress (12:49Z) — runner scratch/C-REVIEW/run_gate.sh, files.txt (65 files), summary.txt
- RED: tests/lodestar/test_lodestar_page_space_browser.py::test_the_schedule_population_paints_spans_marks_and_runs
  "AssertionError: (35, 20, 23, 0) / assert 0 >= 4" — the population's shaded bars whose swimlane PLACE and COLOUR name different
  hues fell from 4 (its docstring: SSI window slides, items 23 and 26, both SSI slides) to 0. Suspected cause: C' unshades 3849/3858
  (R-95). Queued: the same test + a probe naming the 'apart' items on T's HEAD src (scratch/C-REVIEW/headsrc) vs T (run_last.sh).
  This file was in NO predecessor's gate list (SPL-FIX2 / RV2 ran 8-11 files).

## (2) GATE RESULT (13:30Z) — 65 files, one per run (summary: scratch/C-REVIEW/summary.txt; logs/)
- 64 of 65 GREEN (e.g. schedule_read 420, schedule_splits 243 no skip, stopped_tasks 22, progress_layout 109, progress_exports 167,
  deck_exports 30, deck 48, deck_layout 23, page_space 203, schedule_page 539, schedule_page_browser 162, studio_browser 80,
  server 197, mpp_bridge 263, pptx_libreoffice_interop 21, session_payload_done_part 62, workbook_marking 12, state_docs 5,
  standing_rules 7). Statics: ruff check "All checks passed!"; ruff format "2394 files already formatted"; mypy "Success: no
  issues found in 195 source files"; bandit rc 0 (two pre-existing nosec warnings on web/system.py).
- pyz on T: "2 failed, 34 passed" = the two lockstep tests (EXPECTED: REBUILD NEEDED). In the scratch COPY after
  `build_lodestar.py` ("59 members", --check current): test_lodestar_pyz.py "36 passed"; test_lodestar_py310.py with
  LODESTAR_PYTHON310=cpython-3.10 "11 passed" (no skip).
- RED (C'-caused, NOT expected): tests/lodestar/test_lodestar_page_space_browser.py::test_the_schedule_population_paints_spans_marks_and_runs
  `AssertionError: (35, 20, 23, 0)` `assert 0 >= 4`. RED/GREEN by tree: T's HEAD src (scratch headsrc: the three src files from
  HEAD) "1 passed"; T "1 failed". Probe (apart_probe.py) on HEAD src: the 4 'apart' witnesses are exactly 3849 (place 22, colour 2)
  and 3858 (place 25, colour 5) on t3-ssi-timeline-window and c3-ssi-compare-window; on T: none — C' unshades both (R-95's SSI_SPANS move).
  CONSEQUENCE measured: the painted real-file tone check (test_every_schedule_case_as_painted_keeps_the_page) lost its teeth on
  D2p-v2-r1's mutant R2 (span tone by PLACE, lodestar_slide.js finishedPart call): on HEAD src the two SSI cases go red BY NAME
  ("item 23 ... span 'var(--viz-4-done)' ... want 'var(--viz-2-done)'"); on T's copy "2 passed". R2 is still killed on T by the
  SYNTHETIC test_lodestar_progress_browser.py::test_a_finished_span_takes_its_swimlanes_colour_never_its_place[11-lanes|deck-page-2]
  ("2 failed") — so no mutant survives the suite; what is lost is the REAL-FILE witness the population assert exists to keep.
  The file is in no lane-owned list (SPL.md), and in none of the predecessors' gate lists. Remedy is the lead's (pin move BY NAME
  with its reason, or a new real-file witness — none exists in the current population: probe found 0 shaded place!=colour bars).
- Proxy refusals to www.google.com:443 seen during my runs: a FULL Chromium (pid 29967, user-data under /tmp/hv2home-*, another
  chain's) was running; my runs use headless chrome_kwargs. Not traced to my processes or to LODESTAR.
## UNVERIFIED
- C' on the operator's file (R-126) — not run by me (the lead's step).
- R2 mutant over the WHOLE page_space_browser file on T (a two-file run timed out; only its SSI cases were run under R2).
## RETURN written: notes/C-REVIEW-RETURN.md
