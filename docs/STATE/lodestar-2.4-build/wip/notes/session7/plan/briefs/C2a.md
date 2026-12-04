# Brief C2a — the page's FACTS and the pair's GATE: one sentence per refusal kind, the card's and the section's facts as pure functions, the four table fields refused as extras, no comparison while a schedule waits for its fields

(C2 was cut in two in the plan's attack: C2a the facts, then C2b the actions — back to back in ONE worktree, `$B/wt/C2a`.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: CONTRACT D5, rulings 13 and 15, G13, G23, G30, G35, G39, G45 (c), G49,
G51; `$B/plan/STAGE-C-PLAN.md` §2.2, §2.5, §2.6 and §3 rows 45, 50; `$B/plan/REVISION-C.md` §4 and row SKC3-11; `$B/maps/C-M4.md` §1.2
("What the section must SAY"), §2.6, §2.7, §3, §4; `docs/STATE/lodestar-2.4-build/wip/notes/session6/B9.md` and `G51.md`; B11's notes
(`$B/notes/B11.md`, `B11fix.md`: it rewrote parts of your file — read `web/lodestar_schedule.py` as it IS). Group 1.
You build NO markup, NO route, NO script and NO action: C5a, C5b and C6 render what you compute; C2b follows you in this worktree.

## You OWN
`src/schedule_forensics/web/lodestar_schedule.py` (its docstring says "no markup and no I/O": keep it true),
`tests/lodestar/test_lodestar_schedule.py`; for part G: `src/schedule_forensics/web/onepager_compare.py` — `onepager_compare_doc` and ONE
predicate beside it, nothing else —, `src/schedule_forensics/web/onepager_actions.py` — `_no_compare_slide`'s words only —, and NEW
`tests/lodestar/test_lodestar_pair_waits.py`.

## Part F — the facts (`lodestar_schedule.py`: pure functions of a document; names are yours, the contracts are these)
- **F1 `refusal_sentence(kind, target, side)`** — the ONE function that turns a refusal KIND into a sentence (G23: "the one a restore
  calls too"): G13's eight kinds, the target's Unique ID and the side ("PRIOR" / "CURRENT") its only variables — a document holds no
  list of Unique IDs, so the sentence needs none. An unknown kind is a `ValueError`. No such function exists today (grep).
- **F2 the left-out tasks, listed**: one entry per TASK (today `left_out_named` gives one per task AND reason), in the document's order,
  each `(Unique ID, name or None, the reasons' words)`; the name is None where it is withheld — a task left out as the project summary
  task, under EVERY reason it has (G51: the page prints "Unique ID 0 — the project summary task", never "(no name)", never the Title) —
  and where the schedule is not held (after a restore: Unique IDs and reasons only). A cap (plan L11: 100 tasks) with the rest COUNTED
  by reason. The reasons' words exist once (`_REASON_WORDS`): expose them, do not copy them. One pass over the tasks for the names it
  needs — not a name for every task per call (62 ms at 200,000: C-M4 p06).
- **F3 the counts** — flagged, selected, left out (DISTINCT tasks: G45 c), swimlanes — from the document alone, so they survive a restore.
  The word is "selected" (plan L17): "drawn" means what the slide draws after it leaves rows OFF (204 selected, 134 placed on the SSI
  pair: `$B/scratch/skc-arch/p18_drawn_word.out`).
- **F4 the target's name for the PAGE** — from the HELD schedule, by Unique ID: None for no target, a schedule not held, a task the file
  lacks, and Unique ID 0 (its name is the Title); the stored name otherwise, `""` when the file stores none; never `task.name`.
  This is the read-back plan §2.1 (2) names: it puts ANY task's name but task 0's on the page — by design (G49), and said in the README.
- **F5** how many selected rows carry a slack value (the section's "None of the 23 selected tasks has a logic path to Unique ID N.").
- **F6 the offers**: the swimlane's (`text_fields`), the flag's (`flag_fields`) — ONE place each (plan L5 may widen the second); the
  extras' — `schedule.fields` less the four table fields, the swimlane, the flag and what is chosen. **And the value IN FORCE when it is
  outside its offer** (a hand-made request or a restored record may hold `lane=std:Name`, `include=std:Active`: executed by the law1
  skeptic): the offer then ends with that one key, its label marked "not offered here" — so C5a's select shows the truth and never
  posts its first option ("") for a field the analyst did not touch.
- **F7** the mapping an UNMAPPED, held schedule could take from the other slot's document (`reuse_mapping`), or None — the card's one
  button "Use the PRIOR schedule's fields" posts it.
- **F8** the labels of a held document's chosen fields, by key, read from ITS OWN file (an id may mean another thing in another project).
- **F9 (B9's item 3).** The four fields every table shows — `std:Unique ID`, `std:Name`, `std:Start`, `std:Finish` — are refused as
  extras, by name, where the mapping is checked (`_check`), so a hand-made request and a restore agree. (Executed: `extra1=std:Start` is
  accepted today and doubles a heading.)

## Part G — the pair's gate (plan §2.6, L9; the reviser's, measured — NOT attacked by a skeptic: attack it first)
B11's builder handed this over: fields chosen on ONE schedule of a pair, and the page is a slide. Run again (`$B/scratch/C-revise/
r2_half_mapped.py` — run it on your worktree first): PRIOR mapped, CURRENT with no field chosen → kind `slide`, "0 slipped … 4
removed", and the PowerPoint, the PDF and the Excel export all leave (200) saying so. Nothing was removed.
- **G1 the predicate** — a document WAITS FOR ITS FIELDS when it is a schedule's, draws nothing, and has no swimlane field or no include
  flag chosen. NOT waiting: a schedule rebuilt from a deck that lost its record (no field known, rows drawn); a schedule whose chosen
  flag marks no task (an all-removed comparison of it IS a comparison). It reads the document's own fields: `web/onepager_compare.py` is
  shared with POLARIS² and must import nothing of LODESTAR's (`tests/web/test_monolith_split_contract.py` and the archive's import
  census hold).
- **G2 the gate, in ONE place** (`onepager_compare_doc`: the page, the takeaway, the drawer, the change log and all three exports read
  it): while either slot's document waits, the pair is compared as two schedules with NO fields chosen are today — **no compared row,
  no count, no change-log entry; never `None`.** Measured in memory (`$B/scratch/C-revise/plug/`): a gate that answers `None` reddens
  two tests —
  `test_lodestar_schedule_actions.py::test_a_compare_pair_loaded_through_the_real_route_round_trips_field_equal_through_both_doors` and
  `test_session_payload_schedule.py::test_a_schedule_with_nothing_drawn_round_trips_without_the_sheet_parser[xlsx]` (B4 pins that an
  unmapped pair's WORKBOOK is written and round-trips) — do not build that. The gate that withholds the other side's
  items from the comparison: "445 passed" over eleven files; the half-mapped pair is then `unusable`, the PowerPoint and PDF answer a
  sentence, the workbook is written with no compared row (`r3_half_mapped_gate2.out`).
- **G3 the words** — with G2 alone the page says "Both lists are empty of usable rows" and the exports "load a PRIOR and a CURRENT …
  first": FALSE of this pair. `compare_waits` (yours) says which slot waits and what to do — "Choose the CURRENT schedule's swimlane
  field and include flag to compare it with PRIOR." — and `_no_compare_slide` says the same for an export. Each new sentence is typed
  in B11's census table.

## Red first — tests BY NAME
`tests/lodestar/test_lodestar_schedule.py`:
- `test_every_refusal_kind_has_one_sentence_and_a_restored_pair_says_the_same[<eight kinds>]`
- `test_the_left_out_tasks_are_one_entry_a_task_and_task_0_is_its_reason_never_a_name`
- `test_after_a_restore_the_left_out_tasks_keep_their_unique_ids_and_reasons_and_lose_their_names`
- `test_the_targets_name_is_read_from_the_held_schedule_and_never_for_task_0_nor_made_up`
- `test_the_counts_are_of_distinct_tasks_and_survive_a_restore`
- `test_the_extra_offer_leaves_out_what_every_table_shows_and_what_is_chosen`
- `test_an_offer_ends_with_the_value_in_force_when_it_is_outside_it[lane|include]`
- `test_an_unmapped_schedule_is_offered_the_other_slots_fields_only_where_it_carries_them`
- `test_the_four_fields_every_table_shows_are_refused_as_extras_where_the_mapping_is_checked[std:Unique ID|std:Name|std:Start|std:Finish]`
`tests/lodestar/test_lodestar_pair_waits.py` (a live in-process server, the real routes):
- `test_a_pair_with_fields_on_one_schedule_is_not_compared_and_the_page_says_which_slot_waits[prior-waits|current-waits]` — RED today:
  kind `slide`, "N removed".
- `test_no_export_carries_a_comparison_while_a_schedule_waits_for_its_fields[pptx|pdf|xlsx]` — the PowerPoint and the PDF answer the
  sentence that names the slot; the workbook is written, restores field for field, and holds no compared row and no "removed" / "new"
  count. RED today.
- `test_a_schedule_beside_an_excel_list_waits_for_its_fields_too`
- `test_a_deck_that_lost_its_record_and_a_flag_that_marks_no_task_are_still_compared`
- `test_two_excel_lists_are_compared_exactly_as_before` — and the comparison object for two Excel lists is what the tree before you
  builds, field for field.
Each RED on the worktree before your change (the command and its summary line in your notes).

## Pins
MOVE BY NAME (report each, old → new, why): none known — the reviser's two in-memory runs moved none in eleven files. NOT run by
anybody: `tests/lodestar/test_lodestar_schedule_words.py` (B11's 92 tests drive pairs through a live server) and the browser files — run
them FIRST with your gate in memory; a pin of a file you do not own that would move: STOP and tell the lead before you edit.
MUST HOLD: `tests/reports/test_schedule_task0.py` (all ten); `tests/lodestar/test_lodestar_schedule_actions.py` (all — C2b moves its
pins after you, not you); `tests/reports/test_session_payload_schedule.py`; `tests/lodestar/test_lodestar_server.py`
(`test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose`); `tests/lodestar/test_lodestar_bounds.py`;
POLARIS²'s Compare (`tests/web/test_onepager_compare_page.py`, `tests/web/test_onepager_change_log_complete.py`);
`tests/web/test_monolith_split_contract.py`; the tripwires.

## Mutants (yours, at most 3)
`refusal_sentence` answering `summary` with the `unknown` sentence; task 0 listed "(no name)"; the gate treating a deck's schedule
(rows drawn, no field known) as waiting.

## Gate
The common gate; then, one process at a time: `tests/lodestar/test_lodestar_schedule.py tests/lodestar/test_lodestar_pair_waits.py
tests/reports/test_schedule_task0.py`; `tests/lodestar/test_lodestar_schedule_actions.py tests/reports/test_record_2_2.py
tests/reports/test_session_payload_schedule.py tests/reports/test_deck_fallback_schedule.py`; `tests/lodestar/test_lodestar_bounds.py`;
`tests/lodestar/test_lodestar_server.py tests/lodestar/test_lodestar_studio_api.py`; `tests/lodestar/test_lodestar_schedule_words.py`;
`tests/web/test_onepager_compare_page.py tests/web/test_onepager_change_log_complete.py tests/web/test_monolith_split_contract.py`. Python 3.10: load the SSI pair, map one side, read the
takeaway; list the left-out tasks. REBUILD NEEDED.

## Return
C-COMMON's shape, plus: each fact function's name and signature AS BUILT (C2b, C5a, C5b and C6 code against them); the eight sentences;
the predicate and the gate in one sentence each; the two new sentences; what the words file said of your gate.
