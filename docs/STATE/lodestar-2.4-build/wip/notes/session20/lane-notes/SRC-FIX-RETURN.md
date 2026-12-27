# SRC-FIX RETURN — lead ruling R-195, session 20 (lead A186), 2026-12-18 (07:26Z-…)

$B = /tmp/claude-0/s/633146967856/scratchpad/build. T = $B/wt/R34 (0b4dac7 + R34-final + this loop, uncommitted). Nothing
committed or pushed; /home/user/b738 untouched; T's archive NOT rebuilt (rebuilt in the copy $B/mut/SRC-FIX/P only).
Pristine T (before my first edit) kept byte for byte: $B/mut/SRC-FIX/T0. Mutants in the copy $B/mut/SRC-FIX/M (each edit
restored and compared with T after every run). Every in-process run printed its MODULE line (T's, T0's, M's or P's src).
Notes: $B/notes/SRC-FIX.md. Outputs: $B/runs/SRC-FIX/ (instr/ = my instruments).

READ FIRST: R34-V2-RETURN.md was REWRITTEN at 07:36:41Z, after this loop began (its §5): X2 is withdrawn as a TEXT finding
(NOTE N6: G34 pins "Prior <CURRENT's label>" over an empty PRIOR column), T5 = m32 alone, "4,700+" = 2,734. I re-read it whole
and built D to that (below).

## VERDICT
A, B, C, F, G (five texts) and E built; each witness RED on T first (B and E: on T's own code in the copy), GREEN on T, and
every mutant RED by name (27 of 27). D built as the DAY only (what R3 added); its label half is NOT built (G34). Three items
need the lead: D's label half, E-08-T3's displayed sentence, E-21-T1's rail words (each a behaviour / words choice, not a
text fix). Gate: 6,322 passed, only the 4 known reds (red on pristine too); archive 59 passed; patch == T.

## A — R34-V2 P1 (duration_day -> "" on ArithmeticError; ruled remedy (a))
- Changed: reports/schedule_read.py `duration_day` — `_trim` inside `try`; `except ArithmeticError: return ""`; docstring says so.
- QC-3 (T0, p01_repro_T0.txt): mapping door 28 digits 5999…9 -> 303 "Duration (d = 99999999999999999999999999.98 h)";
  6e27 -> 500; upload replacing a slot that shows Duration -> 500 "LODESTAR hit an unexpected error."; 4,300 digits the same.
- Witness (tests/lodestar/test_lodestar_compare_headings.py): `test_a_day_too_long_to_round_names_no_day_at_the_mapping_doors`
  (Timeline form door, Compare form door CURRENT, the JSON door /api/mapping) and `…_at_the_upload_doors` (Timeline slot showing
  Duration replaced; Compare CURRENT starting from PRIOR's Duration), each x [last-day-that-rounds, 6e27-minutes, 4300-digits]:
  heading exact, file loaded, 0 HTTP 500 over ten routes.
- RED on T: A_red_T.txt "4 failed, 2 passed" ([6e27-minutes] [4300-digits] at both doors: `assert 500 == 303`).
- GREEN: A_green_T.txt "19 passed" (module). Measured after: the values stay "0 d" (as 0b4dac7 shows them).
- Mutants: mA1 (`except ValueError`) RED 4 by name; mA2 (a day named anyway) RED 4 by name (mutants.txt).
- Archive (P, rebuilt): 3.10.20 and 3.13.18 `-I`: 480 -> 'd = 8 h', 28 digits -> 'd = 99…98 h', 6e27 -> '', 4,300 -> ''
  (p06_archive.txt).

## B — R34-V2 P2 (the scrubber's dates; NUMBERS)
- Every Date.UTC / new Date(y, …) with a computed year in LODESTAR's static JS (the archive's allowlist: lodestar_launch.js,
  lodestar_slide.js, lodestar_studio.js, lodestar_view.js, printguard.js — grep of `Date.UTC|new Date(|Date.parse|getFullYear`):
  1. lodestar_studio.js `addDays` `new Date(Date.UTC(+p[0], …))` — sees the slide's years, so a year below 100: YES. FIXED.
  2. lodestar_slide.js `days` `Date.UTC(+q[0], …) - Date.UTC(+p[0], …)` — YES (a span across 0099/0100). FIXED (`utcDay`).
  No other in those five files (`toISOString` reads a Date, `longDate` / `mdy` / `monthYear` split strings). Outside LODESTAR
  (POLARIS, not in the archive): timescale.js:176 `Date.UTC(d.getUTCFullYear(), 0, 1)`, :658-659 literal years; gantt.js,
  timescale.js, drift.js `new Date(<ms>)`; sra_jcl.js `new Date(msEpoch)` — not touched (out of brief).
- Fix: `d = new Date(0); d.setUTCFullYear(y, m, d)` (exact for every year). node: addDays(+1) over 3,651,000 days from
  0002-01-01 == ms arithmetic (0 differ); old/new printed for 0050, 0002, 0099/0100, 0004-02-28 (leap), 0150, 2026, 9998.
- Witness: NEW tests/lodestar/test_lodestar_scrub_years_browser.py (chromium; the browser census picks it up by its launch
  call): `test_one_arrow_left_commits_the_day_before_in_the_slides_own_year[year-0050|year-0002|years-0099-0100|year-0150|
  year-2026]` (oracle: Python's calendar from the slider's data-first + value), `test_the_slides_day_count_is_the_calendars`
  [3 spans], and two in-memory mutation twins.
- RED on T: mB0 (both scripts as on T) "4 failed, 4 passed": [year-0050] [year-0002] [years-0099-0100] and
  days[0099-12-01-0100-02-01]; controls 0150 / 2026 green (as on T).
- GREEN: B_green_T.txt "11 passed". node --check rc 0 on every static JS.
- Mutants: mB1 (addDays Date.UTC) RED 3 by name; mB2 (slide days Date.UTC) RED by name; twins pass on T (red on their patch).

## C — R34-V2 X1 (a skipped row keeps no "how it is drawn" note)
- Changed: reports/onepager.py `_read_sheet`: `notes.append(row_note)` moved below the bound (`row_note = None` on the old
  layout's branch). A drawn row's notes keep their order (the note still precedes "dates swapped").
- Witness (drawn_dates): `test_a_list_row_skipped_for_its_date_keeps_no_note_of_how_it_is_drawn[month-token|range-read-as]`
  (+ control: the same cells in 9998 are drawn WITH their note).
- RED on T: C_red_T.txt "2 failed" — "…“12/9999” names a month, not a day — drawn across the whole month" and "…the range in C
  ends on D's finish — read as 12/1/9998 - 1/5/9999". GREEN: "2 passed". Mutant mC1 (T's placement back) RED 2 by name.

## D — R34-V2 X2 (now NOTE N6): an empty PRIOR column borrows no DAY from the CURRENT
- Changed: reports/onepager_compare.py `extras_headers`: for a key the PRIOR does not choose, `Prior <the CURRENT's label without
  the " (d = N h)" LODESTAR added>` (`_DAY_SUFFIX`, a local twin of web.lodestar_schedule._DAY_SUFFIX — the reports layer may
  not import web); `import re`; docstring rewritten to what is built ("A custom field's label there is still the CURRENT
  file's own (its alias)").
- Witness (compare_headings): `test_a_prior_column_the_prior_does_not_choose_names_no_day_of_the_current_file[10h|7.5h]` —
  drawer and workbook, held and restored: ["Prior Duration", "Current Duration (d = 10 h)"].
- RED on T: D_red_T.txt `'Prior Duration (d = 10 h)' != 'Prior Duration'`. GREEN. Mutants mD1 (no strip) RED 2, mD2 (whole
  hours only) RED [7.5h]. G34's pin (test_lodestar_schedule_card.py::…lacks…) still green (2 passed).
- NOT BUILT (lead): the brief's "or the CURRENT file's label". G34 (pre-lane, pinned) heads that column with the CURRENT's
  label ("Prior Phase (Text2)"); naming a custom field without the CURRENT's alias needs its raw name (FieldDef.raw), which only a
  HELD schedule carries — a record keeps labels only. V2 §5 asks the lead to re-rule X2 knowing this.

## F — E-10-F1 (NUMBERS): shade_shows decides "whole days, half up" exactly
- Changed: reports/onepager.py `shade_shows`: `(Decimal(repr(part)) * days).to_integral_value(ROUND_HALF_UP) > cut`.
  WHY Decimal(repr(part)), not Fraction: a part is what `repr` writes — six places, the record's text, and a restore refuses
  any part whose `repr(round(part, 6))` is not its text — so the decimal it denotes is exact; `Fraction(0.58)` (= `Decimal(0.58)`)
  is the BINARY value 0.57999999999999996…, a tie still a day low (mutant mF2 shows it). Docstring sentences fixed: the
  exactness, the 0.58 example, and "Over about 1,000,000 days … UNVERIFIED" replaced by what is measured (below 1,000,000 days
  exact by the 5e-7-per-day bound; past it a grid part can land a day off: 1/1,500,001 -> 0.000001 -> day 2, measured).
- Siblings (grep `+ 0.5`, `half up`, `part *`): progress_x (continuous x, no rounding; on every newly-shown tie the done point is
  k + 0.5 days past a cut <= k, so its span has a width — asserted in the witness: progress_x > x0); onepager_compare.current_shade
  (calls shade_shows); web/lodestar_schedule._shading line 948 (k, exact integer half up already); reports/onepager_risks.py:244
  (a risk figure, another quantity); web/volatility.py:73 (POLARIS). None repeats the float half-up: no other edit.
- PROOF (p04_arith.txt, p04_real_T0.txt, p04_real_T.txt): every bar 1..2,000 days, every k 0..days, part = round(k/days, 6), every
  cut 1..days: **2,670,668,000 decisions compared (2,003,000 (days, k) pairs), differ = 0**. The REAL shade_shows of T0 and of T
  over days 1..250, every k, every cut 0..days+1: 5,334,250 decisions, digest c2749a29bd5031e0… on BOTH. Ties: 5,200 exact x.5
  two-decimal ties over 1..2,000 days: NEW == hand half-up (integers) on all; OLD a day low on 100 (0.58 x 25, 0.7 x 45, …).
- Witness (progress_layout): `test_an_off_grid_part_at_an_exact_tie_is_decided_half_up[tie-14.5|tie-13.5|off-grid-14.25|tie-15.5]`
  (shade_shows, the legend entry, the span). RED on T: F_red_T.txt [tie-14.5] `False is True`. GREEN "4 passed".
- Mutants: mF1 (float product back), mF2 (Decimal(part)), mF3 (HALF_EVEN) RED [tie-14.5] by name.

## G — false src texts (EF-SCOPE A-R row)
| id | where (T) | re-checked on T | done |
| --- | --- | --- | --- |
| E-07-F3 | lodestar/server.py | src no longer says "an old browser, a program" (grep: 0 in src) — lane S rewrote it; its two-limit sentence is LS-V1-X1's measurement | MOOT (src). The TEST half still says it: tests/lodestar/test_lodestar_server.py:1103 (not src: not touched) |
| E-08-T3 | lodestar/mpp_bridge.py:1280 comment | REPRODUCED (p03_dp1_T0.txt): PATH `<base>/link/../bin` -> first candidate `<base>/bin/java` (lexical), absent; `_examine` -> "…can be changed by another user of this computer, so it was not run" | COMMENT corrected (lexical normalisation, the corner measured). The DISPLAYED sentence: STOP (lead) |
| E-09-F1 | web/lodestar_schedule.py `_shading`; reports/onepager.py `OnePagerItem` | REPRODUCED: `_parse_datetime("…00.0000009")` -> 00:00:00 | docstrings: "to its sixth digit — a seventh and later digit is dropped" |
| E-12-F4 | reports/onepager.py `slides_note` (+ `_Engine.windowed`, both engines) | REPRODUCED (p02_texts_T0.txt): windowed 5-slide list "every row of the list is drawn once" beside "1 item(s) wholly outside it left off" | DISPLAYED — words below |
| E-13-X1 | reports/onepager.py `_window_notes` (+ `onepager_tableset`) | REPRODUCED: Timeline Notes "… left off the slide and this workbook" while Notes and "List (restore)" name the row, pptx customXml and pdf carry it. Compare (its program door always hands `full`) already names its tables: TRUE, untouched | DISPLAYED — words below |
| E-14-F6 | session_payload.restore_payload, onepager_actions.restore_export | TRUE now: lane S moved every refusal before the first write ("from here on nothing raises"); R34-V2 0 refused-but-touched in 1,008 restores | MOOT, no edit |
| E-21-T1 src half | web/lodestar_studio.py rail: "1 · The list" (:1833), "Clear list" (:1796), "1 · The two lists" (:1947), "which list is PRIOR" (:1943 and 3 more lines), nav "Compare two lists" (:170) | still said of a schedule; L-d (REST-OF-C-PLAN :234) ruled they STAY; no test pins the exact phrases (grep: 0 files) | STOP (lead): choosing UI words |
| re-wrap | reports/onepager.py `subtitle_for` | the line break after "data date" | re-wrapped; docstring words identical (p05_docwords.txt lists no change for it) |

DISPLAYED sentences, old -> new (default words, the operator's to change):
1. (E-12-F4, under a date window only; no window: byte-identical) "This list needs K slides so that its labels stay readable
   (at least 5.0 pt): every row of the list is drawn once." -> "… every row of the list not wholly outside the date window is
   drawn once." — likewise "every flagged task …" (schedule) and "every compared row / task …" (comparison).
2. (E-13-X1, the Timeline workbook's Notes, POLARIS-shared) "date window A to B: N item(s) wholly outside it left off the slide
   and this workbook" -> "date window A to B: N item(s) wholly outside it left off the slide and off this workbook's One-Pager
   items table — each is named below". (The Compare workbook's own sentence is unchanged; `_window_notes`'s default — a caller
   handing no `full`, no program door — keeps 2.4.0's words, said so in its docstring.)
   A choice made (words only, said here for the lead): sentence 1 changes whenever a window is SET (the engines know the window,
   not how many rows it leaves off), so a windowed deck that leaves none off changes words too (the old words were true there;
   the new are as well); sentence 2 reads "0 item(s) … — each is named below" when none is left off.
Witnesses (tests/reports/test_onepager_deck_exports.py): `test_under_a_window_the_k_slides_sentence_says_only_the_rows_it_keeps_are_drawn`
(Timeline + Compare, deck and workbook) and `test_the_windowed_workbook_says_which_table_leaves_a_row_off_and_names_each` (its
oracle counts the table: 86 rows, none of the 44 outside; 44 named lines). RED on T: G_red_T.txt (old words). GREEN "2 passed".
Mutants mG1 (Timeline engine not windowed), mG2 (Compare engine not windowed), mG3 (slides_note ignores it), mG4 (old Notes
words) RED by name.
RE-PINNED BY NAME (anti-weakening; old line kept as a comment; LEAD NOTES):
- tests/reports/test_onepager_deck_exports.py::test_the_workbooks_notes_take_no_page_note_but_the_k_slides_sentence (both sentences)
- tests/reports/test_onepager_deck_exports.py::test_a_one_slide_deck_s_workbook_takes_no_page_note (the window sentence)
- tests/lodestar/test_lodestar_deck_studio.py SENTENCE["ssi-window"] (…::test_a_k_slide_list_shows_every_page_and_leaves_nothing_off[ssi-window])
AST (p05_ast.txt, docstrings removed, comments not in the AST): mpp_bridge NONE, lodestar_schedule NONE differ; the only nodes
that differ anywhere are A/C/D/F/G's behaviour (schedule_read.duration_day; compare: import re, _DAY_SUFFIX, _compare,
extras_headers; onepager: decimal import, _Engine, _Pager, _read_sheet, _timeline, _window_notes, onepager_tableset,
shade_shows, slides_note). OnePagerItem and subtitle_for: docstring only.

## E — R34-V2 T1-T6 (tests only), each RED BY NAME on its mutant in M, GREEN on T (E_green_T.txt: the two modules 85 passed)
| row | witness | mutant -> red by name |
| --- | --- | --- |
| T1 | drawn_dates::test_a_date_status_lists_row_reaching_a_date_no_slide_can_draw_is_skipped_by_name (layout forced at upload) | m01 RED |
| T2 | drawn_dates::test_whichever_task_holds_the_date_the_schedule_is_refused_at_the_door[first-task-the-summary / a-summary-not-first / a-milestone] | m10a RED x2, m10b RED, m10c RED |
| T3 | drawn_dates::test_a_records_first_row_reaching_a_date_no_slide_can_draw_is_refused (row 2, "Design") | m12a RED |
| T4 | compare_headings::test_every_duration_kind_names_its_day_to_two_decimals (500-min day: "d = 8.33 h" on Duration, Total Slack, Work, Effort (Duration1)) | m26, m30a, m30b, m30c RED |
| T5 | compare_headings::test_the_notice_compares_every_common_extra_not_only_the_first (Text2 third) | m32 RED |
| T6 | drawn_dates::…whichever_task…[an-inactive-task]; drawn_dates::test_the_examples_preview_does_not_take_a_date_no_slide_can_draw | m10d RED; m13 RED |
(m26 / m30x re-anchored on duration_day's new body — same edits as V2's.)

## GATE (in T unless said; every run printed T's MODULE)
- ruff 0.16.9: `ruff check .` "All checks passed!"; `ruff format --check .` "2596 files already formatted" (statics_ruff.txt).
- mypy 2.3.1 and 2.5.0 (its venv): "Success: no issues found in 195 source files" (statics_mypy231/250.txt); bandit -q -r src
  rc 0 (statics_bandit.txt); node --check every web/static/*.js rc 0 (statics_node.txt). No src file changed after them.
- Every test file naming a module I changed (mpp_bridge, onepager, onepager_compare, schedule_read, lodestar_schedule,
  lodestar_studio.js, lodestar_slide.js) + the four R34 witness modules + the new browser module: 120 files (gate_list.txt),
  ONE pytest per file, sequential (gate/_summary.txt): 111 files rc 0, 7 helper modules collect nothing (rc 5), 2 rc 1 —
  **6,322 passed, 4 failed, 4 skipped**. The 4 failures are the KNOWN ones, red on pristine T0 too (known_reds_T0.txt):
  test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes, ::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants,
  test_onepager_caption_browser.py::…clears_the_last_band_on_both_pages[3] and [40]. No .mpp flake occurred.
  The four R34 witness modules: compare_headings 23 passed, drawn_dates 62 passed, lane_s_dates 43 passed, test_lodestar_schedule 28 passed.
- Archive: rebuilt in the COPY $B/mut/SRC-FIX/P (src == T): "wrote lodestar/LODESTAR.pyz (2,002,708 bytes, 60 members)",
  `--check` current; tests/lodestar/test_lodestar_pyz.py + test_lodestar_py310.py, one pytest, LODESTAR_PYTHON310 set:
  **59 passed** (pyz_py310_P.log). T's own LODESTAR.pyz is untouched (0b4dac7's; the cut rebuilds it).
- FREEZE patch: $B/patches/FREEZE-on-0b4dac7.patch (137,805 bytes, sha256 118c62a180fdd249…ec4203; 21 files, +2,203 / -68)
  made with a private GIT_INDEX_FILE (read-tree HEAD; add -A; diff --cached --binary HEAD); T's own index untouched.
  PROOF: `git archive 0b4dac7` + `git apply --binary` the patch, then every one of T's 3,826 files (ls-files -co, unquoted)
  compared byte for byte: same list, **0 differences** (freeze_identity.txt).

## FOR THE LEAD (lead_ruling_needed)
1. D's label half (X2 -> N6): G34 pins "Prior <CURRENT's label>" over an empty PRIOR column (V2 §5). Built: the DAY taken off
   only (R3's addition). Not built: naming a custom field without the CURRENT's alias ("Prior Phase (Text2)" stays) — it needs
   the field's raw name, which a record does not carry. Rule: keep as built (G34 stands), or a new design (and a re-pin of G34).
2. E-08-T3's DISPLAYED sentence (D-P1): with PATH `<base>/link/../bin`, the bridge judges the LEXICAL `<base>/bin/java` and
   tells the operator "Java was found at <base>/bin/java, but <base>/bin/java can be changed by another user of this computer,
   so it was not run" — about a file that does not exist (measured on T). Only the comment was corrected. Making the sentence
   true changes WHICH file is judged/run (B7b-verify's options: yield what PATH answered and let realpath resolve it; or a
   not-a-file sentence) — a behaviour change beyond a text fix: STOP. (Pre-existing since 1b59ed73; no working-folder angle.)
3. E-21-T1's src half: the rail's words said of ANY slot ("1 · The list", "Clear list", "1 · The two lists", "which list is
   PRIOR", nav "Compare two lists") — L-d (REST-OF-C-PLAN :234) ruled they STAY; R-194 ruled "E-21-T1's src half" IN. Correcting
   them is choosing UI words (static neutral words, or words that follow the loaded document) — STOP. No test pins the exact
   phrases (grep: 0 files), so either choice is cheap in tests; the rail's width / browser layout batteries would need a run.
LEAD NOTES (anti-weakening re-pins, each old line kept as a comment): deck_exports x2 (the two windowed sentences), deck_studio
SENTENCE["ssi-window"].

## UNVERIFIED
- The browser witness in Firefox / Safari (ECMAScript's Date.UTC rule is the same; chromium 158 only).
- Windows / macOS; Python 3.11 / 3.12 (P1's Decimal context is the same; the archive was driven on 3.10.20 and 3.13.18).
- E-13-X1's new sentence on POLARIS's own page / workbook (shared function; driven through LODESTAR's doors only).
- The full suite beyond the files named (CI is the judge).
