# Brief A — the actions: a replacing schedule keeps its fields, 18 digits, the change refused across two day lengths, the toast says why, "selected", the log names the kind, "Schedule cleared" (group G1)

Your id: `A`. Group G1 beside D and P1 (they share none of your files). You build NO markup, NO route, NO script.
CONTRACT parts: D5, G13 (a target's kinds), G23, G35, G39, G49; rulings 13 and 15. Stage C's core built, and you KEEP: `mapping` keeps
what a body does not name, `add=` / `remove=`, a body that names no field refused (A8); only `action=clear` clears (A7); OFF always
accepted (A4 ii); the four table fields refused as extras (A2/F9); the facts `lodestar_schedule.refusal_sentence`, `counts`,
`target_name`. Each refusal changes nothing and logs nothing; each change is ONE undoable, logged step.

## You OWN
`src/schedule_forensics/web/lodestar_actions.py`; `src/schedule_forensics/web/lodestar_schedule.py` (only if a fact must change: say
why); `tests/lodestar/test_lodestar_schedule_actions.py`; `tests/lodestar/test_lodestar_bounds.py` and
`tests/lodestar/test_lodestar_studio_schedule_controls.py` (stage C's core's file) — in those two, pins move BY NAME and you may add tests.

## IN (anchors by name: `perform` and its `clear` branch, `_schedule_loaded`, `_started`, `_mapping`, `_target`, `_slack`, `_pair_refusal`,
## `_UNIQUE_ID`; `lodestar_schedule.reuse_mapping`, `adopt`, `refusal_sentence`; `reports.onepager_compare.same_slack_day` — import, never edit)
1. **A1 — a schedule that REPLACES a schedule document keeps its fields (B9 item 1; plan L4).** Reproduce first (planner's probe p1:
   Timeline mapped, a second file dropped → "mapping = ('', '') items 0": every monthly update starts unmapped). Build in
   `_schedule_loaded`: a schedule dropped on a slot that holds a SCHEDULE document starts from THAT document's mapping where this file
   carries its fields (`reuse_mapping(read, replaced.mapping)`), else from the other slot's (today's Compare rule); on the Timeline from
   the replaced document's alone. The pair's driving-slack state: from the other slot's document when it holds one (today's `adopt`),
   else from the replaced document's. A replaced document that is not held (restored: `schedule is None`) still passes on its field KEYS.
   The load's sentence says which it started from — counts only, never a field's label (LAW 1 — the lead's model checks this), e.g.
   "It keeps the replaced schedule's swimlane field and include flag and its 2 extra fields." Reword the docstring's "passes on neither
   (not ruled: an open question)".
2. **A3 — a Unique ID of 1 to 18 ASCII digits is a target** (`_UNIQUE_ID`; ten today: p1 "12345678901" → warn). No sign, no space inside,
   no other script's digits. The text box's `pattern` (`lodestar_studio.py`) is NOT yours: P2 widens it in G3. Law 2: an 18-digit target
   round-trips — the record's settings cell is `str(target)` (`reports/session_payload.py:874`) and its reader's `_INT` takes 18 digits
   (`:457`): prove it through every export and its restore.
3. **A4 (i) — "show the change" turned ON is refused by name while both documents hold a target and count a day differently**
   (`same_slack_day` False). Reproduce first (p1: per_day 480 / 600, `change=on` → "'Change from PRIOR shown.' pass"). A body that turns
   `show` and `change` on together there: refused whole. OFF stays always accepted.
4. **A5 — a target no file holds, a summary, an undated or an inactive task is still SET (G13) and the toast says why**: each refusing
   side's `refusal_sentence(kind, target, side)` after "Driving-slack target set: Unique ID N."; status `warn` when both sides refuse.
   The log label does not change. LAW 1 — the lead's model checks this (the toast names no task).
5. **A9 — "selected".** `_mapping`'s toast: "Fields chosen for the CURRENT schedule: 4 tasks selected, 1 flagged task left out." (the card
   says "selected"; the slide may still leave tasks off).
6. **A10 — the log names the KIND of a single change.** A body that changes exactly ONE part of the mapping (old against new) is logged
   "<SLOT>: swimlane field chosen" / "<SLOT>: include flag chosen" / "<SLOT>: a field added" / "<SLOT>: a field removed" (on the Timeline
   without "<SLOT>: ", capitalised). A body that changes several parts keeps "<SLOT> schedule fields changed" / "Schedule fields changed".
   NEVER a field's label, alias or key. LAW 1 — the lead's model checks this.
7. **V3 (B11's verifier; the lead's ruling) — clearing a schedule is not clearing "a list".** `perform`'s `clear`: one slot holding a
   schedule document → "Schedule cleared"; an Excel list keeps "List cleared"; Compare: "Both lists cleared" only when both slots hold
   Excel lists, "Both schedules cleared" when both hold schedules, else "Both slots cleared". Labels and their toasts; an Excel list's
   bytes unchanged.

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_schedule_actions.py`; through `perform` AND a live server's `/api/<name>`)
- `test_a_schedule_that_replaces_one_starts_from_its_fields_and_keeps_the_pairs_state[timeline|beside-nothing|beside-an-excel-list|beside-a-schedule]`
- `test_a_replacing_schedule_that_lacks_the_fields_starts_unmapped_and_says_so`
- `test_a_replaced_schedule_that_is_not_held_still_passes_on_its_fields` (a restored document replaced by its file)
- `test_a_unique_id_of_eighteen_digits_is_a_target_and_one_of_nineteen_is_not`
- `test_an_eighteen_digit_target_survives_every_export_and_its_restore` (pptx, pdf, xlsx → restore: the target equal)
- `test_the_change_is_refused_on_where_the_two_files_count_a_day_differently_and_off_always_works`
- `test_a_target_no_file_holds_is_set_and_the_toast_says_why_nothing_shows[unknown|summary|undated|inactive]`
- `test_the_fields_sentence_says_selected`
- `test_the_log_names_the_kind_of_a_single_field_change_and_never_a_label[lane|include|add|remove]` and
  `test_a_body_that_changes_several_parts_keeps_the_fields_changed_label`
- `test_clearing_a_schedule_says_schedule_and_an_excel_list_keeps_its_words[timeline|one-slot|both-schedules|mixed|both-lists]`
Each RED on the unchanged worktree (the command and its summary line in your notes) — the last's `both-lists` case is a HOLD (green before).

## Pins that move BY NAME (report each: old → new, why)
- `test_lodestar_schedule_actions.py`: `::test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist` — its second
  half drops on a CURRENT that HOLDS a mapped schedule: make it a FIRST drop on a fresh session (attack SKC3-17); the two toasts that pin
  "… tasks drawn" (`:441`, `:796`) → "selected"; `"Both lists cleared"` / `"List cleared"` said after clearing SCHEDULES (`:932`, `:937` at 89e70076).
- `test_lodestar_studio_schedule_controls.py`: `:656` `["Schedule fields changed"] * 4` (after three adds and a remove) → the kinds;
  `:1141-1143` the third label (an add) → "CURRENT: a field added".
- `test_lodestar_bounds.py`: none expected (it sends WHOLE mappings and drops the same files; A1 may change what a re-drop keeps) —
  attack this FIRST (QC-3): run the file under your change; a pin that moves, moves by name with the reason.
MUST HOLD: `test_swap_on_a_restored_pair_keeps_the_target_and_both_switches`, `test_a_mapping_of_the_same_fields_is_not_a_step`,
`test_a_compare_pair_loaded_through_the_real_route_round_trips_field_equal_through_both_doors`,
`test_every_new_action_is_in_the_session_log_and_answers_its_api_route`; `tests/lodestar/test_lodestar_studio_api.py` (its "List
cleared" / "Both lists cleared" pins are of EXCEL lists: they hold); `tests/web/test_onepager_page.py`, `test_onepager_links_page.py`,
`test_onepager_compare_page.py` (POLARIS²'s: hold); `tests/reports/test_schedule_task0.py`; the census file (not yours: if it goes red,
STOP); the tripwire.

## Mutants (at most 3)
A replacing load that drops the target; an A10 label carrying the field's alias; the A4 (i) refusal only when BOTH switches are asked on.

## Gate (after the common gate), one process at a time
`tests/lodestar/test_lodestar_schedule_actions.py`; `tests/lodestar/test_lodestar_studio_schedule_controls.py`;
`tests/lodestar/test_lodestar_bounds.py`; `tests/lodestar/test_lodestar_schedule.py tests/reports/test_schedule_task0.py
tests/reports/test_session_payload_schedule.py tests/reports/test_deck_fallback_schedule.py tests/reports/test_record_2_2.py`;
`tests/lodestar/test_lodestar_server.py tests/lodestar/test_lodestar_studio_api.py`; `tests/lodestar/test_lodestar_schedule_words.py`;
`tests/web/test_onepager_page.py tests/web/test_onepager_links_page.py tests/web/test_onepager_compare_page.py`. 3.10 archive probe:
load a pair, replace CURRENT with itself (fields kept), change ONE field (its kind in the log), set an 18-digit target no file holds
(the toast says why), clear it, clear the slots. REBUILD NEEDED.

## Renders
None (no markup): say so.

## Return adds
The sentence a replacing load says (as written); the labels as written; every pin that moved; what attacking `test_lodestar_bounds.py` found.

## Common to every brief of the rest of stage C (part of THIS brief: read it)
B = `/tmp/claude-0/s/422178489013/scratchpad/build`. Read FIRST `$B/COMMON-S8.md`, then `docs/STATE/lodestar-2.4-build/STAGE-RULES.md`,
then the CONTRACT parts named above (`docs/STATE/lodestar-2.4-build/CONTRACT.md`). The plan you belong to, with what stage C's core
already built (its table (a)): `$B/plan8/REST-OF-C-PLAN.md`. Everything there and here is TESTIMONY: the tree is the truth.
- CHECKOUT: `$B/wt/<your id>`, a worktree the LEAD makes, detached at the head the lead names when it launches you (your group's
  predecessors carried in). Absent, or not at that head: STOP and say so. Edit ONLY there, ONLY the files you OWN. A file you find you
  must touch and do not own (a pin included): STOP, say so in your return. Never `git add/commit/push/stash/checkout/reset`.
- IMPORT TRAP: every python / pytest / mypy is `cd $B/wt/<id> || exit 1; PYTHONPATH=$B/wt/<id>/src python …`; prove it once in notes.
- NOTES `$B/notes/<id>.md`, AS YOU GO (done / each red-green pair with command and summary line / in progress / exact next step /
  UNVERIFIED). Scratch `$B/scratch/<id>/`. If your notes already exist a predecessor was stopped: read them, verify by running, continue.
- QC-3 FIRST, before any edit: find every anchor below BY NAME in your worktree; write down the assumptions your part rests on; attack
  each with an executed check on the unchanged worktree; record what fell. A premise that falls changes your build: say so.
- THE PAGE'S RULES (stage C's, kept): no checkbox; a one-button control is a form with HIDDEN field(s) and ONE submit button that carries
  NO name and whose accessible name says what it acts on; no form carries two successful controls of one name; no control uses `form=`;
  a card is a sibling of its slot's upload form; what turns an option ON or SETS it is hidden where it cannot work (ONE plain line,
  `ls-plain` with `data-ls-stands-for`), what turns it OFF or CLEARS it stays wherever a document holds the state; only `action=clear`
  clears a target; `mapping` keeps what a body does not name; every attribute that carries a key, a label or a name is QUOTED and
  escaped (`html.escape(…, quote=True)`; a key holds spaces and `%`); every control you add has a stable `id` and its `data-ls-option`;
  colours only from tokens; no new class declares `visibility` (the print rule hides the rail by it); no new key of `/api/state`, no
  growth of its `loaded` object, no new session attribute; the tour stays 7 steps; archive members stay std-lib only and Python 3.10.
- LAW 1 (marked "LAW 1 — the lead's model checks this" where an item touches it): a log label, a toast and a sentence that leaves carry
  the action, the slot and at most a Unique ID — never a field's alias, a task's name or a value. PAGE-ONLY (never an export, the record,
  a log label or a print): a left-out task's name (G35), the name of a target that is not drawn (G49), a field's label in a picker.
  NEVER anywhere: a standing list of the schedule's tasks; the Title, Subject, Author, Company, Manager, Category, Keywords, Comments,
  the project Name; a task's Notes. LAW 2: a missing value is an em dash on the page and an EMPTY cell in Excel, never 0.
- B11's CENSUS (`tests/lodestar/test_lodestar_schedule_words.py`) reads the SOURCE: a function of a sentence module whose literal holds
  "row", "column", "sheet", "skipped" or "usable" must be typed in its `TABLE`, and a typed function that no longer carries one is red
  too. Write without those words ("tasks", "fields", "the tables", "blank"). A schedule is not "a list" and holds no "rows" (the lead's
  ruling on B11's V3). Only the sub-stage that OWNS the census file may change its `TABLE`.
- AN EXCEL LIST'S WORLD DOES NOT MOVE: `tests/reports/test_record_2_2.py` is the tripwire (red = STOP).
- RED BEFORE GREEN: every test you add or re-pin is SEEN failing in the state where its claim is false (command + summary line in your
  notes). At most 3 mutants of your own, each in a scratch COPY, each red BY NAME. Never skip, delete or loosen a test. A pin moves by
  name, for a stated reason.
- THE GATE (your brief adds its files): ONE pytest process at a time, `python -u -m pytest <files> -q -p no:cacheprovider`, the summary
  line read; whole-tree `python -m ruff check .` and `python -m ruff format --check .`; `python -m mypy src/`; `bandit -q -r src` (only a
  non-zero exit fails); `node --check <file>` for each `.js` you touched. If you touched an archive member: `python tools/lodestar/
  build_lodestar.py` INSIDE YOUR WORKTREE, then `tests/lodestar/test_lodestar_pyz.py` and, with `LODESTAR_PYTHON310=/root/.local/share/uv/
  python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `tests/lodestar/test_lodestar_py310.py`; and a std-lib probe under that 3.10
  with `PYTHONPATH=<wt>/lodestar/LODESTAR.pyz` that exercises what you changed. Say "REBUILD NEEDED" all the same (the lead rebuilds).
  The rebuilt `lodestar/LODESTAR.pyz` in your worktree is YOUR TEST ARTIFACT ONLY (attack SK8A-07: every source sub-stage of a group
  rewrites that one tracked file): the lead carries in your `src/` and `tests/` changes, NEVER your `.pyz`, and rebuilds once per group.
  Environment-only reds (red on the pristine tree too): the two `pdfdetach` tests of `tests/reports/test_pdf_export.py`;
  `tests/web/test_onepager_caption_browser.py::…[3]` / `[40]`.
- RENDERS: a browser through `tests/web/browser_chrome.chrome_kwargs()`, ONE at a time; four views (Dark, Bright, High contrast,
  Console) with scripting on, Dark only with scripting off (a no-script page has one view); save under `$B/scratch/<id>/shots/`; LOOK
  (Read tool) only at your brief's budget and write what you saw. No port 8797-8813, not 47931.
- FIXTURES: hand-built MS Project XML in the test (the C-core file's `plan()` is the model: `tests/lodestar/test_lodestar_studio_schedule_
  controls.py`; a test module may import another by bare name — `test_lodestar_py310.py` does). NEVER a new file under `tests/fixtures/`
  (a new `<Project>` there moves the corpus pin `(29, 2141)`). Two day lengths: CURRENT's `<ToTime>17:00:00</ToTime>` → `19:00:00`
  gives per_day 480 / 600 (the planner's probe `$B/scratch/Crest-plan/probes/p1_notbuilt.py`).
- RETURN (under 300 words): status; what was built (names); each red / green pair (command + summary line); pins moved (file::test, old
  → new, why); the tripwire's line; mutants; renders looked at (how many, what you saw); files changed; "REBUILD NEEDED"; the gate's
  lines; what fell in your QC-3; UNVERIFIED; findings for the lead. Your brief may add to it.

## The lead's rulings (2026-12-05 05:39Z)
Read `$B/plan8/LEAD-RULINGS-8.md` before you build: every default of the plan's L-a … L-k stands as written there; the C-core test file now holds 50 ids (a lead test was added: `::test_a_task_left_out_for_two_reasons_is_counted_once`).
