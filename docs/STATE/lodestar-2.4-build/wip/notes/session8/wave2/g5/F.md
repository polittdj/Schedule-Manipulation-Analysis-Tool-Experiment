# F notes (builder, sub-stage F) — started 11:49Z
- wt: $B/wt/F at 254ea1f9; import proven: PYTHONPATH=$PWD/src -> .../wt/F/src/schedule_forensics/__init__.py
- Order: F7, F1, F5, F8, F2, F3, F4, F6
## Status
(in progress) reading
## F7 DONE (11:55Z)
- schedule_page.py: TEXT_DEFS / FLAG_DEFS lifted out of schedule() (bytes proven identical: scratch/F/same_bytes.py -> "True 7").
- test file: `_typed(form)` split out of `_chosen` (same behaviour); NEW `::test_what_every_press_says_names_no_field_and_no_task[31 states]`
  presses every button with the reader's body AND the chosen body; checks new log labels, all _MESSAGE_ATTRS strings, every reply header.
  Forbidden: FIELD_WORDS (ext key, raw name, alias of each def) + TASK_NAMES + NEVER + `Crowd n` + any `(ext|std):\w+` key shape.
  No allow-list needed (tried an allow-list-free run: green on tree).
- GREEN tree: "31 passed, 505 deselected"
- RED (scratch/F/m copy): M7a lead's `a field added: {key}` -> "22 failed, 9 passed" (first real add option is std:WBS -> needed key-shape regex);
  M7b alias of chosen lane appended to mapping toast -> "19 failed, 12 passed" ('... left out. Swimlane');
  M7c target_name(pair[1]) appended to target toast -> "10 failed, 21 passed" ('Unique ID 3. Test').
- The tree says no target name in a toast (green).
## F1 DONE (11:59Z)
- src lodestar_studio._slack_section: `elif can_show and not same_day:` (was `... and not change`); OFF words byte-identical; ON:
  "The change is not computed: PRIOR counts an 8-hour day and CURRENT a 10-hour day. Hide it, or load schedules that count the same day."
- test: PAIR_TABLE two-days-change-on/change-on ("N","0x") -> ("L","0x"); NEW LINE_WORDS typed dict + assert in the census (OFF + ON words).
- RED (unchanged src): `-k "test_every_option_is and two-days and change-on"` -> "1 failed, 1 passed" [c-two-days-after-change-change-on] AssertionError (1, [])
- GREEN: `-k "test_every_option_is and two-days"` -> "22 passed"
- other pins of the OFF words (card file TWO_DAYS) unchanged: OFF sentence is the same bytes.
## F5 DONE (11:56Z)
- src: "Driving slack needs a .mpp in both slots — {holds}." -> "Driving slack needs a schedule in both slots — {holds}."
- RED after src change, before pin moves: card::test_every_state_the_core_left_untested[one-empty-slot] "1 failed";
  controls::test_a_mixed_pair_hides_what_it_cannot_do_and_still_offers_the_way_out "1 failed"
- pins moved: test_lodestar_schedule_card.py:534 `line` and test_lodestar_studio_schedule_controls.py:96 MIXED_LINE (.mpp -> schedule) -> "2 passed"
- other ".mpp" lines of the page, NOT changed (not FALSE of an XML schedule — they invite a .mpp, never say it is needed):
  SCHEDULE_HELP "With a .mpp in both slots of Compare, set a target…" (sufficient, true); _EXCEL_PAGE_LINE / its compare twin
  "Load a .mpp to choose…" and "…with a .mpp in both slots, to see driving slack."; the Excel slot line "Load a .mpp here…";
  _SLACK_ON_COMPARE "…load last month's and this month's .mpp there." (Excel world lines: must not move anyway).
## F8 DONE (12:00Z approx)
- PAIR_TABLE held-none / notheld-none show-on, change-on: ("L","x") -> ("L","+"); ANSWERED_OTHERWISE + its use DELETED; comment reworded to the ruling.
- GREEN: `-k test_every_option_is` -> "341 passed, 195 deselected"
- MUTANT M8 (scratch/F/m; _slack refuses ON with no target in either doc) -> "12 failed, 329 passed" (c-unmapped/half-mapped/mapped/rebuilt/let-go/six-extras × show-on/change-on).
  "two steps" is caught structurally: _outcome's "+" needs exactly one step (else "!"). Not separately mutated.
## F2 DONE (12:06Z)
- src reports/onepager.py: size_notes gains a nested `counted(n, word)` (agrees only when said.schedule); schedule left-off sentence
  "{n} is/are drawn, in {counted rows} across {counted swimlanes}"; Extremely dense / Dense use counted() (Excel/mixed bytes unchanged).
  subtitle_for: `one = words(doc.derived).schedule` -> "1 item / 1 swimlane / 1 milestone / 1 activity" for a schedule only. No new argument.
- tests (schedule_page test file): `::test_a_crowded_schedule_says_one_swimlane_and_an_excel_list_keeps_its_words` (t-crowded size sentence +
  deck & page subtitle; Excel crowded one-lane list pinned EXCEL_CROWDED_SIZE / EXCEL_CROWDED_SUBTITLE) and
  `::test_every_size_sentence_of_a_schedule_agrees_with_its_count` (unit, all three sentences at count 1; Excel+mixed pinned as 2.4.0).
- RED pristine onepager.py (scratch m): "2 failed" ('… in 115 rows across 1 swimlanes.' / '… 1 are drawn, in 1 rows across 1 swimlanes.');
  subtitle-only mutant (one=False): "1 failed" ('deck', '… 400 items · 1 swimlanes · …').
- Excel CONTROL green on pristine AND fixed: scratch/F/ctl_f2.py -> "EXCEL CONTROL: True True True" both.
- GREEN: "2 passed".
- NOT fixed (not mine): FF-01 the list card's line `a schedule · 400 items · 1 swimlanes` (web/lodestar_schedule.py:420, slot_line?);
  the takeaway headline "1 swimlanes, 0 milestones and 400 activities on one slide" (ZF-09, OUT).
## F6 DONE (12:09Z)
- `::test_an_answer_for_the_largest_pair_stays_within_its_bound` from Z-fix draft; constants WEIGHT_BYTES=2_000_000, WEIGHT_SWAP_S=5.0, LEFT_OUT_CAP=100 typed;
  _GOLDEN anchored on __file__ (draft used a cwd-relative path).
- GREEN "1 passed, 538 deselected in 9.79s". REDs (scratch m): bytes 1e6 -> "AssertionError: 1,363,558 B > 1,000,000 B" "1 failed";
  swap 0.001 -> "one swap took 0.050 s > 0.001 s" "1 failed"; product lodestar_schedule.LEFT_OUT_CAP=100000 -> "the cap holds" "1 failed".
## F3 (source + walk DONE 12:07Z; browser parts pending after 12:15Z)
- src _empty: data-ls-jsonly on the three data-ls-pick buttons (+ comment). walk: ZF-05 let-through + comment removed.
- RED (src unchanged, let-through removed): walk[t-empty] dead=[('button','','aismat-btn aismat-btn--primary aismat-btn--md')], walk[c-empty] two buttons.
- GREEN: `-k "test_every_control_of_every_state and empty"` -> "4 passed".
## F4 (source written 12:07Z, tests pending)
- src: NO_SCRIPT_SLIDE constant; <p class=ls-noscript-slide id=lsNoScriptSlide data-ls-nojs> right after #lsSlideBox; CSS .ls-noscript-slide color var(--text); print display:none.
- words provisional: "… The downloads under “4 · Take it with you” are complete without it." (brief's "below" to be checked by render)
## Gate so far (12:13Z), all PYTHONPATH=wt/src, one process each
- schedule_page "539 passed in 45.44s"; card "24 passed"; controls "51 passed"; words census "110 passed"; hygiene (non-browser) "12 passed";
  record_2_2 "22 passed"; onepager_schedule_tables "15 passed"; schedule_actions "44 passed"; 11 web onepager non-browser "218 passed".
- browser tests written (hygiene_browser: empty in _DEAD sweep; NEW upload test [timeline|compare]; NEW F4 line test [schedule|example]) — NOT yet run (wait 12:15Z).
## F3 + F4 DONE (12:16Z)
- F3 established in a browser, scripting off: the rail's upload form (#lsDrop / #lsSlotPrior / #lsSlotCurrent) shows a "Choose a file"/"Choose" label for a
  real <input type=file> and an "Upload" submit (data-ls-nojs) — the plain way exists, so the three data-ls-pick buttons got data-ls-jsonly.
- hygiene_browser: `_DEAD` sweep gains state "empty"; NEW `::test_with_scripting_off_an_empty_page_takes_its_file_by_the_rail_upload_form[timeline|compare]`
  (picks hidden; label + Upload visible; set_input_files Excel list + Upload -> #lsSlideBox visible, docs loaded);
  NEW `::test_with_scripting_off_one_line_says_why_the_slide_frame_is_empty[schedule|example]` (line visible, words typed, >=4.5:1 in dark/bright/contrast/console
  via data-theme set by evaluate, PPTX/XLSX/PDF downloads pressed with scripting off arrive (PK / PK+slide1.xml / %PDF), print -> hidden, scripting on -> hidden).
- RED (scratch m, pristine studio.py + css): "6 failed, 3 passed" (dead[timeline]: 'BUTTON data-ls-pick "Choose a file"'; dead[compare]: PRIOR/CURRENT; upload x2: picks visible; F4 x2: count 0)
- GREEN wt: "9 passed in 13.05s"
- WORDS: brief's "The downloads below…" is FALSE at 1440 wide (downloads are in the rail's "4 · Take it with you", not below the frame) ->
  "The slide is drawn by this page's script, and scripting is off. The downloads under “4 · Take it with you” are complete without it."
- renders (scratch/F/shots): f1_slack (ON line + Hide shown), f2_crowded_slide (subtitle "1 swimlane"; headline still "1 swimlanes" = ZF-09 OUT),
  f3_empty_timeline_nojs (main column: no Choose button; rail Choose a file + Upload), f4_nojs_dark (line under frame, off first screen), f4_line_bright (readable).
## Gate 2 (12:20Z)
- schedule_page_browser "162 passed in 194.09s"; studio_browser "79 passed"; schedule_card_browser "13 passed".
- ruff check . "All checks passed!"; format "1717 files already formatted"; mypy src "no issues found in 195 source files"; bandit exit 0;
  node --check all static js ok; py3.10 ast/compile of changed src ok.
- FINAL run started 12:20Z in background -> scratch/F/final.log (tests/reports tests/lodestar monolith -k "not pdfdetach").
- STATUS: F7 F1 F5 F8 F2 F3 F4 F6 all DONE. Waiting on the final run only. REBUILD NEEDED (studio.py, onepager.py, css are archive members?).
