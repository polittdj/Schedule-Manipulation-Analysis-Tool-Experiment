# Brief C5b — the SCHEDULE CARD, part 2: "add a field" and its chips, the left-out tasks by name, a schedule that is not held, "Use the PRIOR schedule's fields", the help's words

(C5 was cut in two in the plan's attack. C5a built the card's frame, its two selects, the counts and the lines; you fill it.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: CONTRACT — the operator's ask (its sentence on "other fields … a dropdown
menu"), rulings 3, 13, 15; D5 (bullet 2); G7, G10, G31 (the 64 MB sentence), G34 (what the tables show of an extra), G35, G51;
`$B/plan/STAGE-C-PLAN.md` §2.1 (2), §2.2, §2.4 and §3 rows 38, 45; `$B/plan/REVISION-C.md` rows SKC1-06, SKC1-07, SKC3-03, SKC3-14,
SKC3-16 (j); `$B/maps/C-M4.md` §1.1, §2 (the card from the reader's API), §4; the notes of C5a (the card's ids and classes, the lines
as written), C2a (the FACTS as built) and C2b (`add=` / `remove=` and what each refuses); `docs/DESIGN-SYSTEM.md` §7. Group 3, beside C7
and C8 (which share none of your files).

## You OWN (inherited from C5a)
`src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css`,
`tests/lodestar/schedule_page.py`, `tests/lodestar/test_lodestar_schedule_page.py`, `tests/lodestar/test_lodestar_schedule_page_browser.py`.

## Build — inside C5a's card (`ls-sched`), each control with its `id`, its `data-ls-option` and a measured focus ring
- **The chips.** Each chosen extra is its label and a form of its own: hidden `slot` and `remove=<its key>`, ONE nameless button whose
  accessible name is "Remove <label>" (`ls-field-chip`; its `id` by slot and field key; `data-ls-focus-next` naming the next chip's
  button, else the "add a field" select — after its own press it is gone: SKC3-03, focus fell to BODY). A stale chip removes only
  itself (C2b's rule): nothing else is in its form.
- **Add a field.** A form with hidden `slot` and ONE `<select name=add data-ls-auto>` — first option "Add a field…", value "" — of C2a's
  offer (standard fields the file carries, then baseline, then custom: `optgroup`s; never the four table fields, the swimlane, the flag
  or what is chosen), and a button for scripting off. A field key holds spaces and `%` (`std:% Complete`, `std:Actual Finish`): QUOTED.
  With six chosen: no form, one line ("Six fields are shown — remove one to add another.").
- **One button for a schedule that waits beside one whose fields are chosen** (plan L9): "Use the PRIOR schedule's fields" (or
  CURRENT's) — the ONE form of the card that sends a whole mapping on purpose: C2a's F7 as hidden `lane`, `include`, `extra1…N` (and
  any other key the mapping holds: walk `dataclasses.fields(FieldMapping)`, so C4's `basis` rides the day it lands) — naming THIS
  file's labels for those keys beside it. `data-ls-option="take-fields"`.
- **The left-out tasks, by name** (page only: G35): a `<details data-ls-keep>` with an id, from C2a's F2 — "Unique ID 150 — <name> — no
  swimlane value"; a task with two reasons ONCE; a nameless task "Unique ID 9 — no name" (not "(no name) — no name"); task 0 "Unique ID
  0 — the project summary task" — never "(no name)", never the Title (G51); past the cap (100), the rest counted by reason. These names
  are what plan §2.1 (2) says stage C newly puts within a local program's reach: nothing here widens it further — no name of a task
  that is not flagged, ever.
- **On Compare**, what the tables do with an extra (G34; plan L6): on PRIOR's card "Shown in the tables only for fields CURRENT also
  shows." when PRIOR holds one CURRENT lacks; on CURRENT's "PRIOR does not show N of these fields: the tables leave them blank for
  PRIOR." (No "column", no "row": C-COMMON rule 9.)
- **Not held** (restored, rebuilt from a deck, or let go by the four-schedule bound — `not_held` tells which): no select, no add, no
  remove, no "use … fields"; as TEXT what the document still knows — the file's name, the counts, the chosen fields' labels, the left-out
  tasks by Unique ID and reason — and ONE line: "To change these fields or see the left-out names, drop the schedule's file here again."
  (`data-ls-stands-for="lane include add remove basis"`.)
- **The help says what the card offers (SKC3-16 j).** `SCHEDULE_HELP` ("What a schedule gives") promises "the Yes / No field that marks
  the tasks to draw" where the card offers Flag1–Flag20 (plan L5's default) and says nothing of extra fields; no page text states the
  64 MB the CONTRACT's G31 says "the page and the README say". Reword it to the card as built — the swimlane's Text field, the Flag
  field, the fields you may add — and add the size sentence ("A .mpp is refused when the schedule inside it is larger than 64 MB.").
  C6 and C9 each add their own clause after you. B11's census judges every word; its pins of this text move BY NAME.
- **The print pin** (C5a's) now covers the left-out names: extend its sentinels.

## Red first — tests BY NAME (each control BY FORM — C0's reader's body posted to the real server — and BY SCRIPT, in a browser)
- `test_add_a_field_offers_what_the_file_carries_but_the_four_table_fields_and_is_gone_at_six`
- `test_a_field_whose_key_holds_a_space_or_a_percent_is_added_and_removed_by_form[std:Actual Finish|std:% Complete]`
- `test_a_chip_removes_its_field_and_leaves_the_others_in_their_order` — by form, and one undo; the log names the kind (C2b's A10).
- `test_a_chip_drawn_before_another_change_removes_only_itself` (the arch skeptic's two tabs, on the real page)
- (browser, keyboard only) `test_after_a_chip_is_removed_focus_is_on_the_next_chip_or_the_add_select`
- `test_no_two_buttons_of_a_card_read_alike[<state>]` — accessible names, every state.
- `test_the_left_out_tasks_are_named_on_the_page_and_task_0_by_its_reason` — the Title's sentinel, and each of the eight other
  properties', is in NO page and no `/api/state`; an UNFLAGGED task's name is in none.
- `test_the_left_out_list_stops_at_its_cap_and_counts_the_rest_by_reason`
- `test_a_schedule_that_waits_beside_a_mapped_one_takes_its_fields_in_one_click[prior|current]` — and the comparison then draws.
- `test_what_the_tables_do_with_an_extra_the_other_slot_lacks_is_said_on_each_card`
- `test_a_schedule_that_is_not_held_shows_what_it_knows_as_text_and_one_line[restored|rebuilt|let-go]`
- `test_the_help_says_what_the_card_offers_and_the_size_a_schedule_may_be`
- (browser) `test_the_left_out_names_are_not_printed[scripting-on|scripting-off]`
- (browser) `test_the_open_left_out_list_survives_another_change` (C1b's keep, on the real list)
- C0's rules and sweep over your states; rule (v) over them with scripting off.

## Pins
MOVE BY NAME: the pins of `SCHEDULE_HELP`'s text (grep `tests/lodestar/test_lodestar_schedule_words.py` and
`tests/lodestar/test_lodestar_surface_uid.py`; name each: old → new). MUST HOLD: C5a's tests; the fifteen one-per-slot tests;
`tests/lodestar/test_lodestar_studio_api.py`; the sentence corpora of `test_lodestar_surface_uid.py` and
`tests/lodestar/test_lodestar_frame_browser.py`; the whole `test_lodestar_studio_browser.py`; `tests/reports/test_schedule_task0.py`;
`tests/reports/test_deck_fallback_schedule.py` (no left-out name in any carrier); `tests/reports/test_record_2_2.py`.

## Mutants (yours, at most 3)
Task 0 printed by its name; the left-out list built from every task `select()` did not keep (an unflagged sentinel must name it); a
chip's form carrying the other extras as hidden fields (the stale-chip test must go red).

## Gate
The common gate; your two page test files (the browser one alone); then `tests/lodestar/test_lodestar_studio_api.py
tests/lodestar/test_lodestar_surface_uid.py tests/web/test_onepager_matching_notice.py tests/reports/test_schedule_task0.py
tests/reports/test_deck_fallback_schedule.py`; then (browser) `tests/lodestar/test_lodestar_studio_browser.py`; then (browser)
`tests/lodestar/test_lodestar_frame_browser.py`; the tripwires. Python 3.10: render both pages for a held and a restored schedule with
six extras. REBUILD NEEDED.

## Rendered (the budget: six states — SAVE as C-COMMON says, LOOK at no more than 16)
Timeline: three extras and two tasks left out; restored. Compare: six chips on CURRENT and an extra PRIOR lacks; a schedule that waits
beside a mapped one (the button); the SSI pair under a flag that leaves 186 out — your DENSEST (its longest label; the list past its
cap); PRIOR restored. Does a chip's label fit the 320-px rail; what does the open left-out list push below the fold.

## Return
C-COMMON's shape, plus: every line as written; the help's text as written and the pins it moved; the cap as built; how many pictures you
looked at.
