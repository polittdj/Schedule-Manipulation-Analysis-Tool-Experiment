# Brief C2b — the ACTIONS: a replacing schedule keeps its fields; `mapping` keeps what a body does not name; only `action=clear` clears a target; OFF is always accepted; the backstops; "selected"; the log names the kind of change

(C2 was cut in two in the plan's attack: C2a the facts, then C2b the actions. You work in C2a's worktree, `$B/wt/C2a`, AFTER it is
verified there: read `$B/notes/C2a.md` for the fact functions AS BUILT.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: CONTRACT D5, rulings 13 and 15, G13, G23, G39; `$B/plan/STAGE-C-PLAN.md`
§2.2, §2.4, §2.5 and §3 rows 24, 39, 41, 45, 47; `$B/plan/REVISION-C.md` rows SKC1-02, SKC3-04, SKC3-05, SKC3-11, SKC3-14, SKC3-16 (c),
SKC3-17; `$B/maps/C-M4.md` §3 (B9's five items, each executed); `docs/STATE/lodestar-2.4-build/wip/notes/session6/B9.md`. Group 1.
You build NO markup, NO route, NO script.

## You OWN
`src/schedule_forensics/web/lodestar_actions.py`, `tests/lodestar/test_lodestar_schedule_actions.py`. B11 has just rewritten parts of
the first: read it as it IS. (Anchors by name: `perform`, `_schedule_loaded`, `_started`, `_mapping`, `_differs`, `_pair_refusal`,
`_commit_pair`, `_target`, `_slack`, `_switches`, `_UNIQUE_ID`, `_SWITCH_WORDS`.)
Each refusal changes nothing and logs nothing; each change is ONE undoable, logged step.

## Build
- **A1 (B9 item 1; plan L4).** `_schedule_loaded`: a schedule that REPLACES a schedule document starts from THAT document's mapping where
  this file carries its fields (`reuse_mapping(read, replaced.mapping)`), else from the other slot's (today's rule); on the Timeline from
  the replaced document's alone. The pair's state: from the other slot's document when it holds one, else from the document replaced.
  A replaced document that is not held (restored) still offers its KEYS. The load's sentence says which it started from — counts only,
  never a field's label. Executed (C-M4 p03 D): on the Timeline every monthly update loses its fields; beside an Excel list the target
  is lost with them.
- **A3 (item 4).** A Unique ID of 1 to 18 ASCII digits is a target (`_UNIQUE_ID`; ten today). Still bounded; still no sign, space inside
  or other script's digits.
- **A4 (plan L8; SKC1-02).** `slack`: (i) "show the change" turned ON is refused by name while both documents hold a target and count a
  day differently (`reports.onepager_compare.same_slack_day` — imported, not edited): today it answers "Change from PRIOR shown." over
  cells that are all "—". (ii) **A switch turned OFF is ALWAYS accepted wherever a document holds the state** — across two day lengths,
  with no target, AND in a pair that is not two schedules (today `_pair_refusal` refuses OFF there as it refuses ON: a schedule beside
  an Excel list then says "show: on" in every export until the pair is two schedules again — a state no control could empty, the trap
  G39's amendment names; `lodestar_schedule.switch` already sets the state only where a document holds it — `$B/scratch/C-revise/
  r4_switch_mixed.out` — so this is your action's change alone). Turned ON in such a pair it is refused by name, as today: ruling
  15's backstop. A body that turns one switch
  on and the other off in such a pair: refused whole, by name.
- **A5 (plan L8).** `target`: a Unique ID no file holds, a summary, an undated or an inactive task is still SET (G13: a kind, not an
  error) — and the toast now says why nothing shows, each refusing side by C2a's `refusal_sentence`; its status is `warn` when both
  sides refuse. The log LABEL does not change.
- **A6 (item 5).** The comment beside `_SWITCH_WORDS` ("a form's checkbox sends `on`") is false of the page stage C builds: reword it.
- **A7 (SKC3-04) — only `action=clear` clears.** Executed (`$B/scratch/C-plan/q6_absent_target.out`, `$B/scratch/skc-arch/
  p04_required_noop.out`): today a `target` call with NO target field, and one with an empty one, both answer "Driving-slack target
  cleared." — so a "set" form posted with its box empty IS the clear, and only the browser's `required` parts them. Now `target` reads
  `action` as the window, data-date and risks actions do (`(get("action") or "apply")`): `action=clear` clears wherever a document
  holds the state (G39), whatever else the body says; without it, a `target` that is absent or empty is REFUSED by name ("Type the
  task's Unique ID — a whole number such as 152. Nothing changed.") and changes nothing.
- **A8 (SKC3-14 option b; plan L13) — `mapping` keeps what a body does not name.** Today "the body is the whole mapping": a form that
  sends one field empties the rest (`$B/scratch/C-plan/q3_forms.out`), a hidden twin beside a control wins over it, and a form drawn
  before another change undoes it in silence (`$B/scratch/skc-arch/p20_stale_form.out`: tab A removes Phase and Area goes too). Give
  `mapping` the switches' rule: `lane`, `include` — and any other key `FieldMapping` holds, the day C4 adds `basis` — each ABSENT is
  KEPT, PRESENT sets, present and EMPTY clears. The extras: a body that carries any `extraN` replaces them (today's rule, kept for a
  whole-mapping body); `add=<key>` appends ONE (a seventh, a key already chosen, a key that is no field of the file, one of the four
  table fields: each refused by name); `remove=<key>` removes ONE (a key that is not chosen: refused by name); `extraN` together with
  `add` or `remove`: refused by name. A body that names NO field: refused by name ("Say which field to change."). Reword the
  docstring. MEASURED by the reviser with "absent is kept" in memory (`$B/scratch/C-revise/plug/rev_patch_plugin.py`): 427 of 427
  existing tests in ten files green — run it on THIS worktree first, with B11's words file and the two browser files added: no skeptic
  has attacked this rule; you do.
- **A9 (SKC3-11; plan L17).** The action's sentence says "selected", as the card will: "Fields chosen for the CURRENT schedule: 204
  tasks selected, 1,922 flagged tasks left out." (Today "204 tasks drawn" over a slide that places 134.)
- **A10 (SKC3-16 c; plan L16) — the log names the KIND of a single change.** Six controls would all log "CURRENT schedule fields
  changed", up to sixty times. A body that changes exactly ONE of the mapping's parts is logged by its kind — "CURRENT: swimlane field
  chosen" / "… include flag chosen" / "… a field added" / "… a field removed" / (C4) "… Finish measured from a date" — on the Timeline
  without the slot. NEVER a field's label, alias or key (Law 1). A body that changes several parts keeps today's label, so every pin
  that sends a whole mapping holds (`tests/lodestar/test_lodestar_bounds.py` is not yours).
- A2 (the four table fields refused as extras) is C2a's F9, in `_check`: one test of yours asks it through `/api/mapping`.

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_schedule_actions.py`; through `perform` and through `/api/<name>` on a live server)
- `test_a_schedule_that_replaces_one_starts_from_its_fields_and_keeps_the_pairs_state[timeline|beside-nothing|beside-an-excel-list|beside-a-schedule]`
- `test_a_replacing_schedule_that_lacks_the_fields_starts_unmapped_and_says_so`
- `test_a_unique_id_of_eighteen_digits_is_a_target_and_one_of_nineteen_is_not`
- `test_the_change_is_refused_on_where_the_two_files_count_a_day_differently_and_off_always_works`
- `test_a_switch_is_turned_off_wherever_a_document_holds_it_on_and_never_on_in_a_pair_that_cannot[mixed|one-slot|no-target|restored]` —
  RED today on `mixed`: refused.
- `test_a_target_no_file_holds_is_set_and_the_toast_says_why_nothing_shows`
- `test_only_action_clear_clears_the_target[absent|empty|a-value-and-clear]` — RED today: absent and empty both clear.
- `test_a_mapping_call_keeps_every_field_it_does_not_name[lane-alone|include-alone|an-extra-added|an-extra-removed]` — RED today: the
  rest is emptied.
- `test_a_stale_form_changes_only_its_own_field` — the arch skeptic's two tabs: Remove Phase leaves Area.
- `test_add_and_remove_are_refused_by_name_where_they_cannot[a-seventh|already-chosen|not-a-field|a-table-field|not-chosen|with-an-extraN]`
- `test_a_mapping_call_that_names_no_field_is_refused_by_name`
- `test_the_four_table_fields_are_refused_as_extras_by_the_action[std:Unique ID|std:Name|std:Start|std:Finish]`
- `test_the_log_names_the_kind_of_a_single_field_change_and_never_a_label[lane|include|add|remove]` — and the label census of this file
  (no alias in a label or a toast) covers every new label.
Each RED on the worktree before your change (the command and its summary line in your notes).

## Pins
MOVE BY NAME (report each, old → new, why):
- `::test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist` (SKC3-17, executed: "1 failed" under A1) — its
  first half (a FIRST drop beside a mapped PRIOR) holds unchanged; its second half drops May.xml on a CURRENT that HOLDS April.xml with
  its fields — the very drop A1 changes. Make that half a FIRST drop on a fresh session (PRIOR mapped on the Area field, then May.xml),
  so D5's "else unmapped, and the page says why" stays pinned; A1's own test pins the replacing drop.
- `::test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind` — its refused list holds `"12345678901"` (now a Unique ID,
  of no file) and its toast for a target a side refuses.
- every test that clears a target with `target=""` and no `action` (grep `"target": ""`, `target=""`; name each) — it sends
  `action=clear`.
- the two tests that pin "… tasks drawn" in the action's sentence (grep) — "selected".
- `::test_with_an_excel_list_on_either_slot_a_target_is_refused_with_the_reason_and_a_clear_is_accepted` and any test that pins a switch
  refused OFF in a mixed pair (grep) — as A4 (ii) rules; any test that drops a schedule on a slot holding a MAPPED schedule and expects
  "Nothing is drawn yet" (grep).
MUST HOLD: `test_swap_on_a_restored_pair_keeps_the_target_and_both_switches`, `test_a_mapping_of_the_same_fields_is_not_a_step` (a press
that changes nothing is silent: plan L15), `test_a_compare_pair_loaded_through_the_real_route_round_trips_field_equal_through_both_doors`,
`test_every_new_action_is_in_the_session_log_and_answers_its_api_route`; `tests/reports/test_schedule_task0.py`;
`tests/lodestar/test_lodestar_server.py` (the generation test's ten ids); `tests/lodestar/test_lodestar_bounds.py` (B10 drops the same
files sixty times and sends whole mappings); `tests/reports/test_session_payload_schedule.py`; C2a's two test files; the tripwires.

## Mutants (yours, at most 3)
A replacing load that drops the target; `mapping` clearing an absent `include`; `target` clearing on an empty value without `action`.

## Gate
The common gate; then, one process at a time: `tests/lodestar/test_lodestar_schedule_actions.py tests/lodestar/test_lodestar_schedule.py
tests/lodestar/test_lodestar_pair_waits.py tests/reports/test_schedule_task0.py tests/reports/test_record_2_2.py
tests/reports/test_session_payload_schedule.py tests/reports/test_deck_fallback_schedule.py`; `tests/lodestar/test_lodestar_bounds.py`;
`tests/lodestar/test_lodestar_server.py tests/lodestar/test_lodestar_studio_api.py`; `tests/lodestar/test_lodestar_schedule_words.py`.
Python 3.10: load the SSI pair, replace CURRENT with itself, change ONE field, set a target no file holds, clear it. REBUILD NEEDED.

## Return
C-COMMON's shape, plus: the body each action now takes, in one line each (C5a, C5b, C6 and C9 build their forms from it); the sentence
a replacing load says; the labels as written; every pin that moved; what attacking A8 found.
