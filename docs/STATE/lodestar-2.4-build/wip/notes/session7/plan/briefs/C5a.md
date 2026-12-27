# Brief C5a — the SCHEDULE CARD, part 1: its frame per slot, the swimlane and flag selects, the counts, the one plain line, the main column of a schedule that waits

(C5 was cut in two in the plan's attack — SKC3-12: eleven things to build and 144 pictures did not fit one agent. C5b follows you.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: CONTRACT — the operator's ask (its sentence on the text field and the
Flag field), rulings 3, 13, 15; D5 (bullets 1, 2 and the last two); G35; `$B/plan/STAGE-C-PLAN.md` §2.1 (2), (7), §2.2, §2.4, §2.6 and §3
rows 13, 17, 37, 38, 43, 46, 48, 49; `$B/plan/REVISION-C.md` rows SKC1-06, SKC1-07, SKC3-03, SKC3-06, SKC3-08, SKC3-10, SKC3-13, SKC3-16
(b), (d); `$B/maps/C-M1.md` §1 (what a schedule upload shows today), §5, §7.1; `$B/maps/C-M4.md` §1.1 (THE CENSUS, per slot — its rows
are your states and its lines your proposals), §2; the notes of C0, C1a, C1b, C1c, C2a and C2b (`$B/notes/…`: the states and the form
reader, the landings, the script's rules and its drop table, the two stylesheet rules, the FACT functions and the bodies the actions
take, AS BUILT); `docs/DESIGN-SYSTEM.md` §7 and §7c. Group 2, beside C4.
Not yours: "add a field", the chips, the left-out NAMES, a schedule that is not held (C5b); the driving-slack section (C6); the basis's
picker (C9).

## You OWN
`src/schedule_forensics/web/lodestar_studio.py`, `src/schedule_forensics/web/static/lodestar_studio.css` (from C1c) and (from C0)
`tests/lodestar/schedule_page.py`, `tests/lodestar/test_lodestar_schedule_page.py`,
`tests/lodestar/test_lodestar_schedule_page_browser.py`. NOT yours: `web/lodestar_schedule.py` (a fact you lack → STOP and say which),
the script, the server, the actions.

## Build (anchors by name: `_list_section`, `_two_lists_section`, `_slot_info`, `rail_region`, the waiting states of `timeline_model` /
## `compare_model` as B11 and C2a left them)
1. **The frame.** A card per slot that holds a SCHEDULE document, rendered AFTER the slot's upload form as its SIBLING (a Compare slot IS
   a `<form>`), whatever the page's `kind`: `<details open data-ls-keep class=ls-sched id=…>` with the id C1a lands on — `lsFields`
   (Timeline), `lsFieldsPrior`, `lsFieldsCurrent` — and `data-ls-drop` naming its slot as C1b's table reads it (a file dropped on the
   card lands in its slot: SKC3-13). Its `<summary>` is the slot's name and the counts line (3): a card the analyst closes is one line
   tall, and C1b keeps it closed across a swap. The rail's viewport is 741 px over 2,345 px of content today (561 px on the operator's
   laptop at 125 %): say in your return what stands above the fold.
2. **Held — the fields form.** ONE form posting `mapping`: a hidden `slot`, a `<select name=lane data-ls-auto>` and a
   `<select name=include data-ls-auto>` — NOTHING else hidden (the action keeps what a body does not name: C2b) — and a submit button
   for scripting off (`data-ls-nojs`, as the upload forms' is). Each select: an `id`, a `<label for>`, a first option "Choose the swimlane
   field…" / "Choose the include flag…" with value "", then C2a's offer — the label alias-first, each option's `title` its full label —
   and, where the mapping holds a key OUTSIDE the offer (a hand-made request, a restored record), C2a's last entry for the value in
   force ("<label> — not offered here"), selected: a select with no matching option would post its FIRST one and empty a field the
   analyst never touched. **The closed select cuts the part that says WHICH field** (looked at: "Schedule Integrity Check Notes (SSI
   Tools) (" in a 285-px control — `$B/scratch/C-revise/rerun/arch/p23_labels.png`): the chosen field's full label is the SELECT's own
   `title` and a line of text under it. Where an offer is EMPTY there is no select and ONE line (`ls-plain`) stands in its place: "This
   schedule has no Text1–Text30 field to use as the swimlane." / "This schedule has no Flag1–Flag20 field, so nothing marks the tasks
   to draw. Set a flag in MS Project and load the file again." (20 of the 27 real .mpp are that second case: it is not an edge.)
3. **The counts line** (C2a's F3): "25 flagged: 23 selected in 5 swimlanes, 2 left out" — "selected", never "drawn". With nothing
   selected, the document's own note (B11's words).
4. **Ruling 15's lines, ONE where one will do (SKC3-08: three notices cost an Excel-only analyst 186-216 px on every page view).**
   · A page that holds NO schedule and at least one Excel list: ONE line under the lists — "Load a .mpp to choose its fields, measure
     each Finish from a date you pick and see driving slack." — and nothing per slot. (Written WHOLE now: 2.5.0 ships it whole, and C6
     and C9 then move no pin of yours.)
   · A page that holds a schedule: an Excel list's slot has no card and ONE line — "This is an Excel list: it has no fields to choose.
     Load a .mpp here to choose a swimlane field, an include flag, extra fields and a date to measure each Finish from." (No "column":
     C-COMMON rule 9.)
   · An empty slot, an empty page: nothing new — the drop zone's own invitation stands.
   Every line: class `ls-plain`, `data-ls-stands-for` naming the options it stands for (C-COMMON rule 5), never `role=alert`.
5. **A schedule that waits points at its card (plan §2.6).** The main column of a Timeline schedule with no fields chosen, of two such
   schedules, and of a pair where ONE waits (C2a's gate and words) carries a link to the card (`href="#lsFields…"`: "Choose this
   schedule's fields") and NONE of the Excel invitations — no "Download the template", no "Load the example list", no "What the Excel
   list holds". In the waiting state's MARKUP, your file — not in B11's or C2a's sentence functions.
6. **The print door, pinned (SKC1-07).** The card carries the first page-only texts (the fields' labels; C5b adds the left-out names):
   under print media, scripting on and off, none of them is visible. True today by ONE rule (`body.ls-app *{visibility:hidden}`, the
   print zone excepted) that no test names — and broken by any new class that declares `visibility`.
7. **C0's rule (v), landed.** C1c fixed the four dead controls; land C0's checker as a test over EVERY state: with scripting off every
   visible interactive element is a control of a form the server answers, or a link with an `href`.
8. Every control: an `id`, its `data-ls-option`, a focus ring you MEASURED in the four views (C0's `focus_ring`).
The lines' WORDS are C-M4's proposals, unreviewed: keep each to one short sentence a tired analyst reads once; B11's census judges them.

## Red first — tests BY NAME (each control BY FORM — C0's reader's body posted to the real server — and BY SCRIPT, in a browser)
- `test_an_unmapped_schedule_shows_its_card_and_the_card_draws_the_slide_by_form[timeline|prior|current]` — and one undo takes it back,
  and the log names it.
- `test_the_card_draws_the_slide_with_scripting_on_in_one_page_load` — a pointer choice on each select: two calls, no navigation.
- `test_the_fields_form_sends_its_two_selects_the_slot_and_nothing_else[<state>]`
- `test_a_value_in_force_outside_the_offer_is_shown_and_survives_a_change_of_the_other_select` — a mapping whose swimlane is `std:Actual
  Finish` (a key with a SPACE: an unquoted `value=` would post `std:Actual`): change the flag by form; the swimlane is what it was.
- `test_the_offers_are_text1_30_and_flag1_20_alias_first_and_escaped_with_their_quotes` — C0's alias (`Area & "Team" <b>'s`) in an
  option's text, in its `title="…"` and in the select's: no element and no attribute made by the data.
- `test_a_closed_select_says_in_full_which_field_is_chosen`
- `test_a_schedule_with_no_text_or_no_flag_field_says_so_in_one_line_and_offers_no_select`
- `test_the_counts_line_says_selected_and_names_the_swimlanes`
- `test_a_page_of_excel_lists_says_once_what_a_mpp_would_add[timeline|compare]` — ONE `ls-plain` on the page, none per slot.
- `test_an_excel_slot_beside_a_schedule_has_no_card_and_one_plain_line_of_its_own_class`
- `test_a_schedule_that_waits_points_at_its_card_and_offers_no_excel_invitation[timeline|both-unmapped|half-mapped]`
- (browser) `test_a_file_dropped_on_the_real_card_lands_in_its_slot[prior|current]`
- (browser) `test_the_page_only_labels_are_not_printed[scripting-on|scripting-off]` — RED under a stylesheet mutant that gives
  `.ls-sched` `visibility: visible`.
- (browser, scripting off) `test_every_visible_control_is_a_form_control_or_a_link[<state>]`; `test_a_form_post_lands_on_its_card`.
- (browser) `test_every_control_of_the_card_has_an_id_a_label_and_a_focus_ring[dark|bright|contrast|console]`
- (browser) `test_a_card_the_analyst_closed_stays_closed_after_another_change` (C1b's keep, on the real card).
- C0's rules and sweep over your states: no nested form, no repeated name, AA in the four views;
  `test_mutation_a_faint_plain_line_is_caught_by_name`.

## Pins
MOVE: none expected — report any. MUST HOLD: the fifteen one-per-slot tests
(`tests/lodestar/test_lodestar_surface_uid.py::test_the_studio_says_how_the_lists_were_matched_in_each_mode`;
`tests/web/test_onepager_matching_notice.py::test_the_notice_and_both_file_cards_state_the_same_fact_about_each_lists_column`,
`::test_the_timeline_file_card_says_the_same_three_things`, `::test_mutation_a_card_keyed_on_the_header_alone_claims_ids_no_row_carries`);
`tests/lodestar/test_lodestar_studio_api.py` (`test_every_action_changes_the_state_and_logs_its_label`: `loaded` is an exact dict;
`STATE_KEYS`; `test_with_scripting_off_the_pages_own_forms_do_the_whole_job`); the sentence corpora of `test_lodestar_surface_uid.py`
and `tests/lodestar/test_lodestar_frame_browser.py` (your one line joins every Excel page they read); the whole
`test_lodestar_studio_browser.py`; C1c's two hygiene files; `tests/lodestar/test_lodestar_pair_waits.py`;
`tests/lodestar/test_lodestar_schedule_words.py`; `tests/reports/test_record_2_2.py`.

## Mutants (yours, at most 3)
The card moved inside the slot's form; the value in force left out of the select; the per-slot line shown on a page of Excel lists too.

## Gate
The common gate; your two page test files (the browser one alone); then `tests/lodestar/test_lodestar_studio_api.py
tests/lodestar/test_lodestar_surface_uid.py tests/web/test_onepager_matching_notice.py tests/lodestar/test_lodestar_page_hygiene.py
tests/lodestar/test_lodestar_pair_waits.py`; then (browser) `tests/lodestar/test_lodestar_studio_browser.py`; then (browser)
`tests/lodestar/test_lodestar_frame_browser.py`; the tripwires. Python 3.10: render both pages for a held and an unmapped schedule.
REBUILD NEEDED.

## Rendered (the budget: eight states — SAVE as C-COMMON says, LOOK at no more than 20)
Timeline: a schedule with no field chosen; fields chosen. Compare: two schedules with no field chosen; fields on ONE; fields on both —
the SSI pair (`tests/fixtures/golden/ssi_uid152*`: its longest label, its 27 Text fields), your DENSEST; a schedule beside an Excel
list; a file with no Flag field; two Excel lists (the one line). Say what stands above the fold of the 320-px rail at 900 px and at
1152 × 720, and what an analyst must scroll for.

## Return
C-COMMON's shape, plus: the card's ids, classes and `data-ls-drop` values; every line as written; the focus rings as measured; how many
pictures you looked at.
