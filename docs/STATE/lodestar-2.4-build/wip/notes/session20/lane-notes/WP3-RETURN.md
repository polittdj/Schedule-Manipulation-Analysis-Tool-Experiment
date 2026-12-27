# WP3 RETURN — the remaining TESTS-ONLY teeth and test-side texts (lead A186, session 20)

Tree: `/tmp/claude-0/s/633146967856/scratchpad/build/wt/WP3` = detached 419c1e0 + the patch
`/tmp/claude-0/s/633146967856/scratchpad/build/patches/WP3-on-419c1e0.patch` (26 files, +839 / -84, 87,492 B; 0 files under `src/`;
`git diff -- src` is empty). Nothing committed or pushed. Notes: `notes/WP3.md`. Instruments + logs: `runs/WP3/` (`mut.py` + `m*.py`
mutant lists, `mut-<name>.txt` per mutant, `four.txt`, `r_a … r_d.txt`, `pristine_digests.json`).

**VERDICT: 0 PRODUCT. No witness was red on the tree itself. No lead ruling is needed to proceed.** Two rows are DEFERRED (below) and
the lead's notes for pins/guards that moved are in section C.

## A. The table (row | status | test name | mutant line)

Mutants run in a COPY (`mut/WP3/V`; tests and src re-synced from the tree before each run; the module path of the copy printed —
IMPORT TRAP asserted). "red" = red BY NAME on that mutant, green on the tree.

### A1. LAW 1 / print rows (done first)
| row | status | test (new unless said) | mutant |
|---|---|---|---|
| PRT-V T1 (a deck of TWO unheld prints slide 1 alone) | WITNESSED | `test_a_deck_of_two_slides_before_its_slides_arrive_prints_the_not_loaded_sheet` | J1d `unloaded() && S.continued.length >= 3 && bars.length === 2` red; J1a `S.continued.length >= 3 && !S.pages` red |
| PRT-V T2 / T3 (no-Chromium browser, deck unheld: notice AND the not-loaded sentence) | WITNESSED | `test_a_browser_that_cannot_mark_every_sheet_and_a_deck_not_yet_held_print_the_notice_alone[cui|unclassified]` (guard module) | J4 (`ls-guard-empty` dropped from the sentence's class) 2 red; C6 (`html.sf-print-marks` dropped from the rules) 2 red |
| PRT-V T4 (guard `position:static`) | WITNESSED | `test_a_page_rule_that_moves_or_hides_cannot_unmark_the_not_loaded_sheet[body-descendants-moved|body-children-moved]` | C2c: red on both ids |
| PRT-V T5 (children's `position:static`) | WITNESSED | same, `[body-descendants-moved]` | C5d: red |
| PRT-V T6 (children's `visibility` `!important`) | WITNESSED | same, `[body-descendants-invisible]` | C3b: red |
| PRT-V T7 (`!r.ok`) + its two "smaller" ones (retry spacing) | WITNESSED | `test_a_refused_answer_is_asked_again_with_a_growing_wait_and_then_no_more` (HTTP 503 + the server's JSON error body; 4 asks; gaps >= 0.8 / 1.8 / 2.8 s; then none; the button asks once more) | J14 (`!r.ok` dropped) red (1 ask); J18 (no wait) red (gaps 0.08/0.01/0.01); J18b (constant 1 s) red |
| PRT-V T8 (`askPages` without `!unloaded()`) | WITNESSED | `test_a_held_deck_asks_once_and_its_print_makes_no_request`, `test_a_one_slide_page_never_asks_for_its_slides` | J20b: both red |
| PRT-V's smaller note (W15 (b) heals its route before the last timed ask: "wide, not unlimited") | NOTE (kept) | unchanged: the new T7 test reads only LOWER bounds on the gaps | — |
| P-1 (W13's link check has no twin; P-RV4 TEETH-1) | CLOSED (by WP-2) | `test_mutation_an_app_that_takes_no_pointer_is_named_on_screen[...]` | re-run here: `if not got["link"]` -> `if False` : 6 of 6 ids red (the same mutant survived "24 passed" before) |
| P-2 ("both" test name; P-RV4 TEXT-1) | TEXT-FIXED | renamed `test_the_print_job_runs_the_four_print_modules_and_only_them` (docstring: `ciNoLodestar` = P-FIX4's `dropBothLodestar`); ci.yml comment "ONLY these two modules" -> four | — |
| P-3 (a `::`-narrowed node id passes the wiring) | WITNESSED | the same test, `assert "::" not in calls[0]` | ci.yml pytest line `…print_guard_browser.py::test_the_guard_follows_… -p no:cacheprovider`: red; RED FIRST: the old test passes "11 passed" on it |
| P-4 ("printguard FIRST" unpinned) | WITNESSED | `test_the_print_guard_is_the_first_script_of_every_head[/launch|/onepager|/onepager-compare]` (tests/lodestar/test_lodestar_launch.py) | swap the two `<script>` lines of `lodestar_launch.py` (red `/launch`) / of `lodestar_shell._HEAD` (red the two studios) |
| P-5 (redundant guard declarations) | PARTLY RECORDED, PARTLY DEFERRED | a recorded paragraph in the guard module's docstring | g5, g6a, g6b, g8b MEASURED equivalent: removed one at a time, the guard module whole (188): only "the mutation's anchor moved" + anchor-count pins red, no printed sheet. s1, s2, s5, g4a-d NOT re-run (P-V2's alone) -> DEFERRED, marked UNVERIFIED in the text |
| P-6 / WP2's note (`emulate_media(media=None)` left in the POLARIS print harnesses: `test_cui_marking_every_sheet_browser.py:724`, `test_print_guard_non_chromium_browser.py:663, :839`) | WITNESSED | `test_the_bar_check_hands_the_page_back_on_screen_media`, `test_the_hostile_rule_helpers_hand_the_page_back_on_screen_media[hostile|force-show]`; the three calls are `emulate_media(media="null")` | each helper back to `media=None`: red by name (3 mutants) |
| WL-1 (a failed route handler shows as a 30 s `goto` timeout) | WITNESSED | `test_a_rewrite_that_fails_is_named_and_does_not_hang_the_page` (`_rewriter` keeps the failure, aborts the request, `_open` raises the CAUSE) | the old handler (no `try`): red as `TimeoutError: Page.goto … 30000 ms` (33 s) |
| WL-2 (the empty-window One-Pager no longer in the hostile-rule classes) | WITNESSED (by extension) | `HOSTILE_PAGES` gains `/onepager?empty-window`: +16 ids, all green on the tree | both force copies of `base.css` removed: 32 hostile-class ids red, 8 of them on the empty-window page |
| JOIN-1, E-01-F1/F2, E-10-F*, E-11-F4, E-12-F*, E-13-T1, E-15-T1, E-07-T2, E-08-K1 | WP-2's (not mine) | — | — |

**The print-marking floor.** The four modules' PASSED total rose 456 -> **485** (98 + 152 + 45 + 190; `--co` 485; full run in the
job's order and arguments: "485 passed in 679.84s", 0 skipped). `ci.yml` (the `-lt` number, its error text and the comment) and
`tests/guards/test_print_marking_ci_wiring.py::MIN_PASSED` both say 485 (old value kept in a comment). The wiring guard is green
(11 passed); in a copy, ci.yml at 484 and at the old 456, and MIN_PASSED at 486, are each red by name
(`test_the_print_job_fails_unless_enough_tests_passed`). The ci.yml error TEXT ("fewer than its 485") is pinned by no test (a copy
with 484 there stays green): cosmetic, NOTE.

### A2. Later returns' teeth and texts
| row | status | test | mutant |
|---|---|---|---|
| R12-RV3 TEETH-1 = R-1 (REST chunk size) | WITNESSED | `test_w15m_the_rest_of_a_string_is_taken_in_chunks_of_the_bound` (counts REST matches on one 4,096-escape string: <= 16) | A14 `{1,1}`: red (3,840 matches) |
| R12-RV3 TEETH-2 = R-2 (reader's cell budget edge) | WITNESSED | `test_r2_the_padded_cell_budget_is_20_000_000_and_a_sheet_over_it_by_one_cell_is_refused[plain|numbered]` (typed 20,000,000; a budget of 6 for the edge) | `_MAX_PADDED_CELLS = MAX_PADDED_CELLS + 1`, `padded > _MAX… + 1` at EACH reader, `>=`, `MAX_PADDED_CELLS = 20_000_001`: all 5 red by name |
| R12-RV3 TEXT-1 = R-3 (`probes/door_mem.py`) | TEXT-FIXED | W15m docstring: the door figures (2,069 -> 121 MB) named as R12-RV3's, probe not kept | — |
| R-5 (A15: a scan that never ends is a hang) | WITNESSED | `test_w15m_a_scan_that_never_ends_is_a_named_failure_not_a_hang` (child process, 30 s, same module path asserted) | A15 `finditer(text)`: red BY NAME as "the scan did not end within 30 s" |
| R-6 (witnesses only in `test_lodestar_py310.py`) | WITNESSED | new `tests/lodestar/test_lodestar_deep_doors.py` (7 tests: W10, W11 x2, W12, W14 x2, W15a; the py310 module's helpers imported, in-process server) | `json_too_deep` call off at the studio call / PDF / PPTX alt text / record: each red on its own test; v1's quadratic token (unbounded repeat, required quote): red as a 20 s request timeout |
| RS-1 (docstring claims the scripted route's read) | TEXT-FIXED + the read ADDED (`GET /api/state?page=` after every setting) | `test_a_setting_made_after_a_restore_keeps_the_sentence` | no separate mutant: the page and the state are built by ONE function (`studio_state`), so a mutant of the scripted read alone does not exist (equivalent by construction) |
| RS-2 (title case: no witness the title was taken) | WITNESSED | same test, `[timeline-title|compare-title]` | `set_title` / `set_compare_title` -> no-op: red, one each |
| E-03-F1 (re-fit observer removable) | WITNESSED | `test_a_translated_slide_keeps_its_texts_inside_it_on_screen` + `_WIDER_THAN_CELL`: every label no wider than ITS cell (`label_w` from the slide's own layout) | the MutationObserver off in `onepager.js` (red, timeline-005) and in `onepager_compare.js` (red, compare-039) |
| E-04-T1 / E-21-T1 (test half): words test name + TABLE reason false | TEXT-FIXED | `test_no_surface_of_a_schedule_session_says_a_phrase_of_the_list_words` (renamed; the rail's "1 · The list" and the pair line's "N rows" named); TABLE's `compare_source` reason | — (the Compare pair's line "3 rows" for a schedule pair is typed in test_lodestar_progress_page.py:329) |
| E-04-T2 (no Compare K = 1 id) | WITNESSED | `test_the_slides_and_the_sheets_carry_the_marks_as_text[compare-one-slide]` (new id, 4 of 4 green) | the id is a new case; the docstring "at K >= 2 and at K = 1, on both pages" is now true |
| E-06-F2 ("only the action is handed all five marks") | TEXT-FIXED (3 docstrings) | — | MEASURED: a hand-written multipart post with a raw `"` is kept whole (303); a browser's `%22` stays `%22` |
| E-17-F1 / E-18-F1 (pristine comparison cannot run) | WITNESSED | `test_switch_off_is_the_pristine_checkout` now RUNS against `git archive 78685917 src` | RED FIRST (ImportError `schedule_read`, 73 s); worker now stands in three empty modules; 648 of 648 equal and the list digest == the pin e20e78d6… ("1 passed", 119 s); mutant `BAR_F, MS_F = 0.69, 0.62` red in BOTH the pinned and the pristine test. It still SKIPS without `LODESTAR_PRISTINE_SRC` (CI) |
| E-18-F2 (no painted SHAPE read on slide 2+ of a Compare deck) | WITNESSED | `test_a_compare_deck_paints_its_ghosts_bars_and_arrows_on_every_slide` (ghost bars / diamonds, current bars / diamonds, arrow heads per slide vs the slide's own layout; non-vacuous on slides 2 and 3) | pager strips `ghost_x0`, `arrow_x0`, or the bars' `x0` on slides 2+: 3 mutants red |
| E-18-F3 ("no text under 5.0 pt") | TEXT-FIXED | — | MEASURED (68 Compare decks of K >= 2, 148 pages): `label_pt` min 5.0; summary strip min 3.2 pt (143 pages under 5.0); subtitle min 4.2 pt |
| E-19-T1 (guard allows the stage-Pa skip line) | WITNESSED | `test_the_skip_lines_are_the_only_switches` (+ `assert skips == []`) | the stage-Pa skip line put back on the census test: red; RED FIRST: the old guard gave "1 passed, 1 skipped" |
| E-19-X1 (docstrings "behind ONE skip line each") | TEXT-FIXED | — | — |
| E-20-F2 (the swap bound times only the redirect) | **DEFERRED** | — | MEASURED: the swap's POST 0.06-0.07 s; the page it lands on 5.1-5.9 s here (3 runs, shared box); a bound there needs the lead's ruling on NUM-038 (the standing 5.0 s would be breached by a measured value) |
| E-20-F3 (WEIGHT_BYTES comment) | TEXT-FIXED | — | MEASURED: 1,073,247 B before / 804,643 B after a swap (the comment said 1,363,357) |
| E-09-F2 (the `done_part` tie sentence) | TEXT-FIXED (the ledger + one row of `docs/STATE/AUDIT-2026-08-27-REPORT.md`) | — | MEASURED: `round(3/640, 6) = 0.004687`; half-even on the decimal gives 0.004688; every decimal tie has 128 \| days |
| STAGEF-030 (LAYER_ORDER comment "undo log … imports no web module") | TEXT-FIXED | — | `lodestar_history.py:32` imports `lodestar_schedule` (confirmed) |
| WL-3 (three TEXT docstrings) | CLOSED | already corrected on the tree: `test_onepager_deck_render.py:17, :563` (Polaris² builds its one sheet through the same `sheets()`), `reports/test_onepager_deck_render.py:365` ("the last slide's PDF page"), the A1 docstrings say canonical JSON | grep: none of the three false phrases remains |
| SRC-RV / RVT-RV X-a, X-b, X-c | TEXT-FIXED | `test_onepager_progress_layout.py` (X-a: 1,762 of 2,761, re-counted in `Fraction`; X-b: "partly-done, non-summary", UID 7376; X-c in three modules) | X-c verified by running the sentences' mutants: `_DAY_SUFFIX` one-decimal red ONLY in `reports/onepager_compare.py` (the `web/lodestar_schedule.py` twin survives — the docstring now says so); `row_note` after the swap note red |
| DD-RV1 TEXT (header says a printed reason) | TEXT-FIXED | `test_lodestar_status_date.py` DD-FIX1 header | V1 left as "equivalent by DD-RV1's reading, UNVERIFIED by a run" |
| E-07-F3 (test-side docstring, `test_lodestar_server.py` :1103) | TEXT-FIXED | — | matches `server.py:52-70`'s own words; names `test_lodestar_lane_s_doors.py` as the holder of the WebSocket refusal |
| ICON teeth/texts (ICON-1, ICON-2) | CLOSED | `tests/desktop/test_desktop_icon.py:149` ("fails here by its pixels"); `lodestar/README.md:179` ("should hold … (this has …") | not re-run (no icon change) |

## B. Gate (all on the WP3 tree; Python 3.13; nothing run on 3.10 or 3.11 — CI judges)
- `ruff check .` clean; `ruff format --check .` 2,634 files already formatted.
- The four print-marking modules, the job's command: **485 passed, 0 skipped** (679.84 s).
- Every other test file touched, whole: 517 passed + 9 xfailed (guards ledger / wiring / ci.yml readers / audit wp8 / monolith / bounds /
  xlsx numbered / deep doors / launch / restored shading / status date / drawn dates / compare headings); 847 passed (server,
  schedule words, schedule page); 274 passed + 1 skipped (date runs [the pristine test, env unset], deck, deck render, progress layout);
  109 passed (deck browser, page-space browser). `tests/guards` + `test_state_docs.py` + `test_standing_rules.py`: rc 0.
- Wiring + ci.yml readers re-run AFTER the floor edit: 34 passed, 9 xfailed.
- The known reds were not met (pdfdetach / caption browser [3] [40] / .mpp flake): none of those files was touched or needed.

## C. Lead notes (anti-weakening: an assert/name/pin that moved, and why)
1. RENAMED `test_the_print_job_runs_both_print_modules_and_only_them` -> `…_runs_the_four_print_modules_and_only_them`; one assert ADDED (`"::" not in calls[0]`); no assert removed. Only session notes name the old id.
2. RENAMED `test_no_surface_of_a_schedule_session_calls_it_a_list_or_its_tasks_rows` -> `…_says_a_phrase_of_the_list_words` (the test only ever held LIST_WORDS' closed set); body unchanged; TABLE's `compare_source` value text changed (still `plain:`).
3. `MIN_PASSED` 456 -> 485 and ci.yml's floor 456 -> 485 (measured, both places, old value kept in a comment).
4. `test_the_skip_lines_are_the_only_switches`: TIGHTENED (`assert skips == []`); its older asserts kept (now vacuous).
5. `_rewriter` (shared with `test_onepager_deck_browser.py`) changed: a failed rewrite is kept, the request aborted, `_open` raises the cause; the success path is the same bytes. `_open`'s navigation moved into `_navigate` unchanged.
6. `open_unheld` gained `init=` and an `"refused"` answer + `ctl["times"]` (existing callers unchanged).
7. `assert len(_deck(page, p)) == k, ident` became `deck_now = _deck(page, p); assert len(deck_now) == k, ident` (same assert).
8. Three `emulate_media(media=None)` -> `"null"` (P-6): the pages are handed back on screen media; the full four-module run is green with it.
9. `HOSTILE_PAGES` +1 path (+16 ids); `test_the_slides_and_the_sheets_carry_the_marks_as_text` +1 id; the E-03-F1 assertions are added inside the existing translated-slide test.
10. `docs/STATE/AUDIT-2026-08-27-REPORT.md`: ONE table row's words (E-09-F2). `test_audit_report_wp8.py` (in the guards run) green.

## D. UNVERIFIED / not done
- P-5: s1 / s2 / s5 / g4a-d (P-V2's measurement, not re-run); the palette label has no pin. DEFERRED.
- E-20-F2: needs the lead's bound (NUM-038). DEFERRED. (Not a `lead_ruling_needed`: nothing downstream waits on it.)
- DD-RV1's V1 equivalence (a reading); SRC-RV's "partly-done summary bars run 4,335 days" (not re-measured).
- Python 3.10 / 3.11 runs of the new tests; CI's Chrome 160; the runner's JDK step.
- The E-17 pristine comparison needs a `git archive 78685917 src` on the machine; CI still skips it.
- X-1 (the .mpp "LODESTAR is stopping" flake) is not in this brief's rows and was not touched.
- PRT-V's "T1-T8 against the WHOLE suite": my mutants ran against the new tests (and J20b / J1a also against the module sets PRT-V names); not the whole suite.
