# Ccore notes (builder of stage C-CORE, LODESTAR 2.5.0) — started 2026-12-05 01:25Z

Worktree: /tmp/claude-0/s/422178489013/scratchpad/build/wt/Ccore (detached at 0ffe6a52, clean at start).
Import trap proven: `PYTHONPATH=$PWD/src python -c "import schedule_forensics as s; print(s.__file__)"` ->
  /tmp/claude-0/s/422178489013/scratchpad/build/wt/Ccore/src/schedule_forensics/__init__.py

## Status: DONE (see "FINAL" at the foot: files, left out, UNVERIFIED, findings). Nothing in progress; no next step.

## (before 01:34Z) — reading done (COMMON-S8, brief, CONTRACT parts, STAGE-RULES, plan 0/2.1/2.2/2.4-2.6, briefs C-COMMON C1a C2a C2b C5a C5b C6, C-M1 §0 2 5 7 8)
Design decisions of this cut (where the cut is narrower than a plan brief, the cut wins):
- Script NOT touched (C1b is OUT): the new forms navigate with scripting on. So the pin
  `test_mutation_a_studio_that_lets_forms_post_navigates` does NOT move (its anchor `var API = {…}` is unchanged).
  Every select has a VISIBLE submit button (no data-ls-nojs: the script would hide it and nothing auto-submits).
- predicate `waits_for_fields(doc)` goes in reports/onepager.py beside `nothing_drawn` (one definition; web/onepager_compare.py
  gates on it; lodestar_schedule's words read it) — C2a put it in web/onepager_compare.py, but lodestar_schedule must not import a web page module.
- OUT of this cut and NOT built: A1 (replacing schedule keeps fields), A3 (18-digit uid: stays 10), A5 (toast says why), A9 ("selected" in the
  toast), A10 (log names the kind), F7/"Use the PRIOR schedule's fields", the picker select of selected rows, SCHEDULE_HELP rewording,
  C1a's cross-origin GET rule / repeated JSON key / Windows bind, the print pins in a browser, C0's sweep.

## 01:34Z — RED on the pristine worktree (src untouched, only the new test file present)
cmd: cd $WT && PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_studio_schedule_controls.py -q -p no:cacheprovider
summary: `48 failed, 1 passed in 4.23s`  (49 collected; the 1 passed = test_an_empty_page_says_nothing_new, a hold-pin true before and after)
NEW TEST FILE: tests/lodestar/test_lodestar_studio_schedule_controls.py (27 test functions, 49 ids; own XML fixture, own form reader
  that refuses a checkbox / a form in a form / a named button / a repeated id; sentinels ZQXPICKERQZX ZQXLEFTOUTQZX ZQXTITLEQZX ZQXUNFLAGGEDQZX).

## Build order (tick as done)
- [x] A reports/onepager.py: waits_for_fields(doc)
- [x] A web/onepager_compare.py: the gate in onepager_compare_doc
- [x] A web/lodestar_schedule.py: refusal_sentence, left_out_listed, counts, target_name, slack_valued, offers, chosen labels, _check F9, compare_waits words
- [x] A web/onepager_actions.py: _no_compare_slide words (+ the workbook's link note)
- [x] B web/lodestar_actions.py: mapping keeps / add / remove / no-field; target action=clear; slack OFF always
- [x] C lodestar/server.py: 4 form routes + fixed landings
- [x] D web/lodestar_studio.py + static/lodestar_studio.css: card, section, plain lines, waiting main column
- [x] green; pins moved; gate; 3.10; render; mutants (3)

## GREEN of the new file (after A-D built; time below)
cmd: cd $WT && PYTHONPATH=$PWD/src python -u -m pytest tests/lodestar/test_lodestar_studio_schedule_controls.py -q -p no:cacheprovider
summary: `49 passed in 6.70s` (the two browser print tests ran: playwright present)
Gate calibrated by scratch/Ccore/probe_half.py (PRIOR mapped, CURRENT not):
  pristine main tree: kind slide, "0 slipped, 0 pulled in, 0 unchanged, 0 new, 4 removed — March.xml → April.xml", pptx/pdf/xlsx 200, xlsx carries REMOVED
  worktree: kind unusable, "Choose the CURRENT schedule's swimlane field and include flag to compare it with PRIOR.", pptx 422, pdf 422
            ("the CURRENT schedule waits for its swimlane field and include flag — nothing is compared yet, so there is no slide"), xlsx 200 without REMOVED
SRC CHANGED so far: reports/onepager.py (waits_for_fields), web/onepager_compare.py (gate + _itemless), web/onepager_actions.py (_no_compare_slide,
  _WAITS_FOR_FIELDS), web/lodestar_schedule.py (facts, _check F9, compare_waits), web/lodestar_actions.py (_mapping keep/add/remove, _target
  action=clear, _slack OFF always), lodestar/server.py (4 routes, _landing), web/lodestar_studio.py (card, section, lines, _waiting, PageModel.cards),
  web/static/lodestar_studio.css. Script NOT touched.
NEXT: run the existing files (schedule_actions first: pins that clear with target="" must move by name), words census, then the brief's gate list.

## PINS MOVED BY NAME (tests/lodestar/test_lodestar_schedule_actions.py) — reason: only `action=clear` clears a target now (IN item 2; C2b A7)
red first (after the action changed, before the pins moved): `3 failed, 16 passed in 24.22s`
  ::test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind            target="" -> target="", action="clear" (2 calls)
  ::test_with_an_excel_list_on_either_slot_a_target_is_refused_with_the_reason_and_a_clear_is_accepted   same (2 calls)
  ::test_every_new_action_is_in_the_session_log_and_answers_its_api_route               {"target": ""} -> {"target": "", "action": "clear"}
  (+ two docstring sentences of that file reworded to say so)
green after: `19 passed in 21.77s`

## GATE runs (worktree, after build) — one pytest at a time
- tests/lodestar/test_lodestar_schedule_words.py: `92 passed in 21.76s` (no function I added carries a sheet stem: TABLE not edited)
- test_lodestar_studio_api.py + test_lodestar_server.py + test_lodestar_surface_uid.py: `226 passed in 39.16s`
- tests/reports/test_record_2_2.py + test_deck_fallback_schedule.py + test_onepager_date_runs.py + tests/web/test_onepager_page.py + test_onepager_surface_uid.py:
  `178 passed, 1 skipped in 131.48s` (TRIPWIRE test_record_2_2 green: an Excel list's world did not move)
- neighbours: tests/web/test_onepager_matching_notice.py + test_monolith_split_contract.py + test_onepager_compare_page.py + test_onepager_change_log_complete.py
  + tests/reports/test_session_payload_schedule.py + tests/lodestar/test_lodestar_bounds.py + tests/reports/test_schedule_task0.py: `252 passed in 14.27s`
- tests/lodestar/test_lodestar_schedule.py + test_lodestar_pyz.py BEFORE a rebuild: `2 failed, 62 passed in 23.60s` — the two lockstep tests
  (test_committed_pyz_is_byte_identical_to_a_fresh_build, test_members_are_exactly_the_allowlist_and_each_is_its_source_verbatim): REBUILD NEEDED.

## RENDERED (scratch/Ccore/render.py; shots in scratch/Ccore/shots/) — the SSI pair of tests/fixtures/golden, lane Text10 "Critical Path (SSI Tools)",
## flag Flag18 "UCP-9", extras Text2 + % Complete on CURRENT, target 152 (not drawn), show on
saved: S1-unmapped-dark; S2-mapped-{dark,bright,contrast,console} (the script asserts data-theme == the view asked); S2-mapped-dark-current,
  S2-mapped-dark-slack, S2-mapped-bright-slack; S2-mapped-NOSCRIPT-dark, S2-mapped-NOSCRIPT-after-add.
LOOKED AT 5: S1-unmapped-dark (waiting page: two link buttons to the cards, no Excel invitation; PRIOR card with both selects, Apply, Add a field);
  S2-mapped-dark-current (card: counts "16 flagged: 14 selected in 1 swimlane, 2 left out", selects, two chips with Remove, add, the 2 left-out by name);
  S2-mapped-bright-slack + S2-mapped-dark-slack (target named, Clear, typed box, Set target, the two switches, the fine line);
  S2-mapped-NOSCRIPT-dark (scripting off: the card whole; the slide is not painted without script — as before this stage).
measured: nothing of `.ls-sched *` / `#lsSlack *` overflows the rail (`overflowing the rail: []`); a real no-script browser pressed "Add field"
  -> landed at /onepager-compare#lsFieldsCurrent; pressed the switch -> landed at /onepager-compare#lsSlack and the state flipped.
fixed after looking: the switch line wrapped in three lines beside its button -> `.ls-slack-switch{flex-wrap:wrap}` + nowrap words (re-rendered, looked).
FOUND while reading the script (not touched): `upload(zone, file)` does `new FormData(zone)` — a card carrying `data-ls-drop` would THROW on a drop.
  So the card carries NO data-ls-drop in this cut (pinned in the first test); a file is dropped on the slot above it, as today. (SKC3-13 stays for C1b.)

## REAL .mpp END TO END (scratch/Ccore/probe_mpp.py, plain form posts on a live server, Java 21 + the worktree's tools/mpxj)
- 00_REFERENCE_INTAKE/mpp/Hard_File.mpp + Hard_File_updated.mpp: both upload 303; each card shows 1 Text field and NO Flag field -> the card's one
  line "This schedule has no Flag1 to Flag20 field, so nothing marks the tasks to draw. Set a flag in MS Project and load the file again."
  (C-M1: 20 of the 27 real .mpp define no Flag field — the operator's own file must carry Flag1-Flag20 to draw anything. FINDING for the lead.)
- "Large Test File.mpp" + "Large Test File2.mpp": upload 303 x2 (11 s for both), 27 lane offers / 16 flag offers per card; fields chosen by form ->
  kind slide; target typed -> "/onepager-compare#lsSlack", "Target: Unique ID 5770 — <name>"; show on; exports pptx 200 / pdf 200 / xlsx 200.

## STATIC GATE (01:48Z): `python -m ruff check .` All checks passed! | `ruff format --check .` 1665 files already formatted |
##   `mypy src/` Success: no issues found in 195 source files | `bandit -q -r src` exit 0. Script untouched: no node --check needed.
## ARCHIVE rebuilt IN THE WORKTREE: `wrote lodestar/LODESTAR.pyz (1,688,064 bytes, 59 members)` (was 1,649,073; member count unchanged) — REBUILD NEEDED on the main tree.
## PYTHON 3.10 (real, cpython-3.10.20): scratch/Ccore/probe_310.py with PYTHONPATH=<wt>/lodestar/LODESTAR.pyz — imports server, onepager,
##   lodestar_actions/_schedule/_studio, onepager_actions/_compare from the ARCHIVE; live server; forms: mapping (prior, current, add, remove),
##   target set / refused-empty / clear, slack on/off; facts called. Ends `OK 3.10`.
##   (bare `PYTHONPATH=<wt>/src python3.10` cannot import the package: web/__init__ imports app -> uvicorn; the archive carries its own.)
NEXT: test_lodestar_pyz + py310 test; test_lodestar_studio_browser.py; 3 mutants in a scratch copy; final rerun of the new file; return.
- after the rebuild: tests/lodestar/test_lodestar_pyz.py + test_lodestar_py310.py (LODESTAR_PYTHON310 set): `46 passed in 24.73s`
- (browser) tests/lodestar/test_lodestar_studio_browser.py: `55 passed in 48.49s` — incl. the AA sweep over the Excel pages that now carry the plain line,
  and `test_mutation_a_studio_that_lets_forms_post_navigates` UNMOVED (the script is untouched)
- (browser) tests/lodestar/test_lodestar_frame_browser.py: `49 passed in 10.32s`

## MUTANTS (3 of 3; scratch/Ccore/mut = a COPY of src + tests/lodestar; scratch/Ccore/mutate.py applies one, runs the new file, restores byte for byte)
control on the copy: `49 passed in 6.68s`
- M1 target_name() no longer withholds Unique ID 0 (the Title would be named on the page): `1 failed, 48 passed`
     RED BY NAME ::test_a_typed_target_is_named_on_the_page_and_a_name_that_is_not_drawn_never_leaves
- M2 waits_for_fields() true of every schedule that draws nothing, whatever its fields: `1 failed, 48 passed`
     RED BY NAME ::test_a_schedule_whose_flag_marks_no_task_is_still_compared
- M3 the slack action refuses OFF in a pair that is not two schedules (the state before): `1 failed, 48 passed`
     RED BY NAME ::test_a_mixed_pair_hides_what_it_cannot_do_and_still_offers_the_way_out
after: copy == worktree src (diff -r: nothing), `49 passed in 6.84s`
NOT mutated (budget of 3): the print tests (their teeth are inside the test: the same probe sees the sentinel VISIBLE on screen and none in print),
  the landing table, the four-table-fields refusal, the keep rule (each seen RED on the pristine tree only).
NEXT: final rerun of the page-affected files after the last src edit (01:46Z: data-ls-drop off the card, CSS wrap), reports group with -rs, return.

## FINAL (time on the line below) — STATUS: DONE for the cut; nothing in progress
final reruns AFTER the last src edit and the rebuild:
- new file + test_lodestar_schedule_actions + _schedule_words + _studio_api + _server + _surface_uid + tests/web/test_onepager_matching_notice
  + test_lodestar_pyz + test_lodestar_schedule: `468 passed in 117.61s`
- test_record_2_2 + test_deck_fallback_schedule + test_onepager_date_runs + tests/web/test_onepager_page + test_onepager_surface_uid:
  `178 passed, 1 skipped in 132.33s` (the skip: test_onepager_date_runs.py:1795 "LODESTAR_PRISTINE_SRC is not set" — environment)
FILES CHANGED (worktree, uncommitted; `git status --short`):
  M lodestar/LODESTAR.pyz (rebuilt in the worktree only: 1,649,073 -> 1,688,064 bytes, 59 members)   -> REBUILD NEEDED on the main tree
  M src/schedule_forensics/lodestar/server.py            4 form routes; _LANDING + _FIELDS_LANDING + _landing()
  M src/schedule_forensics/reports/onepager.py           waits_for_fields(doc)
  M src/schedule_forensics/web/onepager_compare.py       the gate in onepager_compare_doc; _itemless()
  M src/schedule_forensics/web/onepager_actions.py       _no_compare_slide (which slot waits); _WAITS_FOR_FIELDS (workbook's link note)
  M src/schedule_forensics/web/lodestar_schedule.py      TABLE_FIELDS, LEFT_OUT_CAP, _REFUSALS, refusal_sentence, Counts/counts, left_out_listed,
                                                         target_name, slack_valued, lane_offer, include_offer, extra_offer, chosen_labels; _check F9; compare_waits
  M src/schedule_forensics/web/lodestar_actions.py       _mapping (keeps / add / remove / no field), _target (only action=clear clears), _slack (OFF always)
  M src/schedule_forensics/web/lodestar_studio.py        PageModel.cards, _waiting, _schedule_card, _slack_section, _plain_line, _press, _field_select,
                                                         _left_out_block, _counts_line, _switch_form, _day_hours; _list_section / _two_lists_section / rail_region
  M src/schedule_forensics/web/static/lodestar_studio.css  .ls-sched*, .ls-field-chip, .ls-plain, .ls-slack-*, .ls-centered, .ls-help-p (no `visibility`)
  M tests/lodestar/test_lodestar_schedule_actions.py     3 pins moved by name (action=clear) + 2 docstring sentences
  ?? tests/lodestar/test_lodestar_studio_schedule_controls.py   NEW: 27 functions, 49 ids
SENTENCES AS WRITTEN: see the typed constants at the top of the new test file (EXCEL_PAGE_LINE, EXCEL_SLOT_LINE, SIX_SHOWN, NEEDS_FILE, PICK_A_TARGET,
  MIXED_LINE, WAITS_*, REFUSALS, TABLE_FIELD, TYPE_A_UID, NO_FIELD_NAMED) + in lodestar_studio.py _NO_TEXT_FIELD, _NO_FLAG_FIELD, _SLACK_ON_COMPARE, _SLACK_WHERE.
BUTTON NAMES: "Apply fields", "Add field", "Remove <label>", "Set target", "Clear the target", "Show driving slack", "Hide driving slack",
  "Show the change from PRIOR", "Hide the change from PRIOR". IDS: lsFields / lsFieldsPrior / lsFieldsCurrent (cards), lsSlack (section),
  lsLane*/lsInclude*/lsApply*/lsAdd*/lsAddGo*/lsRm*-<hex of the key>/lsLeftOut*, lsTarget, lsTargetSet, lsTargetClear, lsShowSwitch, lsChangeSwitch.

LEFT OUT (the brief's OUT list, plus what this cut did not need):
- C1b: the script. The new forms NAVIGATE with scripting on (a full page load per press); no auto-submit select; a typed, unsent target and a closed card
  are lost when another call swaps the rail; a file dropped ON a card is not taken (drop on the slot above it).
- C1a beyond the routes: the cross-origin GET rule, a repeated JSON key, the Windows bind.
- C2b A1 (a schedule that REPLACES a mapped one starts unmapped again — every monthly update on the Timeline), A3 (Unique ID stays 10 digits),
  A5 (the toast does not say why nothing shows; the section does), A9 (the toast still says "N tasks drawn" where the card says "selected"),
  A10 (every field change is logged "… schedule fields changed").
- C2a F7 / C5b "Use the PRIOR schedule's fields"; the picker of selected rows (C6); SCHEDULE_HELP's rewording (it still says "the Yes / No field");
  the "what the tables do with an extra the other slot lacks" lines; C0's instruments and sweep; C1c hygiene; ruling 16 (C3 C4 C7 C8 C9); C10; any painter.
UNVERIFIED:
- Built, with NO test of its own: the two-day-lengths line and the hidden "Show the change" (no fixture with two day lengths); the section of a pair
  that is not held (restored); one empty slot beside a schedule; the card of a schedule "rebuilt" or "let go" (only "restored" is tested);
  the left-out list past its cap of 100; the "None of the N selected tasks … has a logic path" line and the slack notes' lines.
- AA contrast and focus rings of the card and the section: NOT measured (only the Excel pages' plain line is, by the existing sweep, in four views).
  High contrast and Console were saved and not looked at; 1152 x 720 not rendered.
- Microsoft Edge / Windows: nothing here runs them. A page from another origin: C1a's rule is not built.
- The lead's whole LODESTAR regression set: not run by me (targeted files only).
FINDINGS FOR THE LEAD:
1. A real .mpp with no Flag1-Flag20 field draws NOTHING and cannot (Hard_File.mpp and its updates: 1 Text field, 0 Flag fields; C-M1 counts 20 of the
   27 real files so). The card says it in one line. The operator's own file must carry a Flag field — or plan L5 (offer the Yes / No standard fields) is wanted.
2. `lodestar_studio.js::upload(zone, file)` builds `new FormData(zone)`: ANY non-form element given `data-ls-drop` throws on a drop. C1b must change
   `upload` before a card becomes a drop zone.
3. The predicate lives in reports/onepager.py (`waits_for_fields`), not web/onepager_compare.py as C2a's brief had it: web/lodestar_schedule.py needs
   it for `compare_waits` and must not import a page module.
4. The two switches change nothing a person can SEE on the slide until stage D2; the section says so ("the slide itself does not draw driving slack yet").
5. Both-unmapped pairs keep B11's words ("Nothing to compare yet: the PRIOR schedule draws no task and …"); only a pair where ONE side draws says
   "Choose the <SLOT> schedule's swimlane field and include flag to compare it with <OTHER>."
