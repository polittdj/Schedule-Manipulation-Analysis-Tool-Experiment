# STAGE B — the plan (LODESTAR 2.5.0, the native-.mpp unit, #738)

Planner, session 5, 2026-12-04. Tree: `/home/user/Schedule-Manipulation-Analysis-Tool-Experiment`, branch
`claude/nice-fermi-vwsjau`. Written against HEAD `ddecafcb` (`e2a21b07` + two notes-only commits); the tree MOVED
while it was written — `0c431923` (the lead: S23's R10 fix applied, the archive rebuilt, "LODESTAR 2.4" renamed 2.5
in the bridge's comments and in the member-count test's NAME) and `60ef7fab` (the lead's checkpoint of the amended
contract, this plan as first written and briefs B0-B7). The anchors of B8-B11 were re-read at `60ef7fab`; the
checkpoint's copies under `docs/STATE/lodestar-2.4-build/wip/notes/session5/` are OLDER than this file and than
briefs B7-B11 (section 3, rows 23-27, says what changed after it).
Authority: `docs/STATE/lodestar-2.4-build/CONTRACT.md` AS AMENDED on 2026-12-04 (rulings 1-11 verbatim; G1-G50 —
G49 and G50 and every "attack SK" amendment from the reviser's ruling on attacks SK1 and SK2: `REVISION.md`).
Everything below is testimony until a sub-stage re-verifies it; line numbers are the pristine tree's and MOVE.

## 0. How stage B runs

- Twelve sub-stages, **one after another, in the MAIN tree**: B0 → B1 → … → B11. One agent, one context each.
- **S23's R10 fix is IN** (`0c431923`: applied by the lead, the archive rebuilt). A second agent, S23b (brief
  `/tmp/claude-0/s/681654402863/scratchpad/plan/briefs/S23b.md`: the bridge's leftovers F5, F1, F2), was given
  `lodestar/mpp_bridge.py` and its test file in the main tree when this plan closed: no sub-stage touches those two
  files until it has returned and the lead has rebuilt — B7 is the first that does. B0 changes no source.
- **A file is owned by one sub-stage at a time.** The tables below say who inherits it. A sub-stage that finds it
  must touch a file it does not own STOPS and says so in its return.
- **Archive bookkeeping.** A NEW archive module is registered by the sub-stage that creates it, in all three
  censuses: `tools/lodestar/build_lodestar.py::MODULES`, `tests/lodestar/test_lodestar_pyz.py::MEMBERS` (with the
  `== N` count and the count test's NAME), and — a `web/lodestar_*.py` module — `LAYER_ORDER` in
  `tests/web/test_monolith_split_contract.py` (`VIEW_MODULES` and `pyproject.toml`'s E501 list only if it carries
  markup; neither new module does). A NEW static file also joins `lodestar/server.py::STATIC_ASSETS` (stage B adds
  none). **The LEAD rebuilds** (`python tools/lodestar/build_lodestar.py`, then `--check`): no sub-stage runs the
  builder; every sub-stage that edited an archive member says "REBUILD NEEDED" in its return and names the
  lockstep tests it left red (`tests/lodestar/test_lodestar_pyz.py::test_committed_pyz_is_byte_identical_to_a_fresh_build`
  and its neighbours) — expected, not fixed. The lead rebuilds after EVERY such sub-stage, before the next starts.
- **Every sub-stage**: reproduces on the pristine tree first; writes each test RED before the change (command +
  summary line kept); mutates in a scratch copy or in memory, never in the tree; runs named test files only, ONE
  pytest process at a time; runs an archive member it touched under Python 3.10 with a std-lib probe; ends with the
  gate for its files; keeps notes at `/tmp/claude-0/s/681654402863/scratchpad/build/<id>.md`; commits nothing.
- **Owed by the LEAD before B0** (the reviser does not own the file): STAGE-RULES.md's line 1 says "LODESTAR 2.4"
  (attack SK2-12), and its Law-2 line must name G35's exception — a duration extra shown by stage A's `display()`
  where the product shows another rounding (attack SK1-07). **G49 and G50 are the operator's**: stage B builds their
  SAFE defaults (an undrawn target's name never leaves; left-off tasks as today, "Unique ID N") and says so.
- **B0's pins are the tripwire of the whole stage**: `tests/reports/test_record_2_2.py` is in EVERY later
  sub-stage's gate and never moves. If it goes red, an Excel list's world has moved: stop.

## 1. The sub-stages

| id | goal (one line) | rulings / flags | depends on |
|---|---|---|---|
| B0 | pin an Excel list's record (four carriers, the released 2.2.2) and exports (six, the released 2.4.0); assumption 5 as a failing-first experiment | G25, G37; assumption 5 | — |
| B1 | the MODEL: D3's fields, G28's `milestone` rule, `select()`'s structured `left_out` with two new kinds, the six-field cap; the slack notes as (kind, count) pairs; the digest unprinted | D3, G23, G28, G29, G35, G36, G45c | B0 |
| B2 | the DERIVATION: `web/lodestar_schedule.py` — a document from `select()`, G29's rows, the pair's slack state, the digest; registered; the target's name only while drawn; the file's nine properties kept out | G23, G29, G35, G36, G40, G49, ruling 6 | B1 |
| B3 | the LAYOUT's reading of a schedule item: a file-marked milestone at its finish, the check from the percent, no start delta | ruling 7; G28, G41, G42, G43, G8 | B1 |
| B4 | the RECORD, format 4: JSON, the Excel carrier, the settings (the Title marker, by `_record`); the positional reader; round trips; a whole format number at both doors | rulings 8, 9, 11; G24, G26, G27, G29, G38-G40, G44, G45, G49 | B2 |
| B5 | the DECK that lost its record (the facts handed to the painters by the export actions); the carrier census; the witnesses: LibreOffice, the released 2.2.1 / 2.2.2 / 2.4.0 on real exports | ruling 10; G27, G35, G36, G49, assumption 8 | B3, B4 |
| B6 | the TABLES: slack columns, the extras' pairs, row columns, complete columns, signed forms | rulings 2, 8, 11; G34, G38, G39 | B2, B3 |
| B7 | the BRIDGE's lock and output watch (on the calling thread); QUIT and `main()` that name what they left; tests isolated from a `/quit` | G31 (bridge half), G33, G47 | S23 in (`0c431923`); S23b returned |
| B8 | INTAKE: the sniff (OLE2 by its CompObj ProgID), per-route caps, one schedule upload at a time (the gate before the body only past today's cap), slot generations, a schedule into a slot | G31, G46, G11 | B2, B7 |
| B9 | the ACTIONS: mapping, target, switches — undoable, logged; the pair's state through load, swap, clear, restore; a mixed pair clears, never sets | G23, G39, D5's actions | B4, B8 |
| B10 | BOUNDS: four schedules across the history, the cache key, task and element caps; every measurement owed | G36, G31's caps, G47 | B8, B9 |
| B11 | the WORDS: no false sentence about a schedule (a slide that leaves rows off included); LODESTAR invites `.mpp` / `.xml`; POLARIS² stays Excel-only | G30, G32, G48, G50 | B6, B10 |

B3 and B7 depend on nothing after B1 / S23b and may be moved EARLIER (never run beside another: one tree). The
two largest are B4 and B8; each has a marked seam where the lead may cut it in two (B4: the JSON door | the Excel
door; B8: `intake.py` alone | the server's gate and generations).

### Files owned (→ who inherits)

| file | B0 | B1 | B2 | B3 | B4 | B5 | B6 | B7 | B8 | B9 | B10 | B11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `tests/reports/test_record_2_2.py` (NEW) | own | | | | | | | | | | | |
| `src/schedule_forensics/reports/onepager.py` | | own (the two dataclasses) | | own (layout) | | | own (`onepager_tableset`) | | | | | own (sentences) |
| `src/schedule_forensics/reports/schedule_read.py` | | own | | | | | | | | | own (caps) | |
| `tests/reports/test_schedule_read.py` | | own | | | | | | | | | own | |
| `tests/reports/test_onepager_schedule_model.py` (NEW) | | own | | | | | | | | | | |
| `src/schedule_forensics/web/lodestar_schedule.py` (NEW) | | | own | | | | | | own (slot loading) | own | own (interning, the bound's walk) | own (sentences) |
| `tests/lodestar/test_lodestar_schedule.py` (NEW) | | | own | | | | | | | own | | |
| `tools/lodestar/build_lodestar.py`, `tests/web/test_monolith_split_contract.py` | | | own | | | | | | own (build only) | | | |
| `tests/lodestar/test_lodestar_pyz.py` | | | own (census) | | | | | own (its Quit test) | own (census) | | | |
| `src/schedule_forensics/reports/onepager_compare.py` | | | | own | | | own (`compare_tableset`) | | | | | own (sentences) |
| `src/schedule_forensics/reports/pptx.py` | | | | own (the check's alt text) | | own (`_ids`; the painters' new facts keyword and the items' alt text: SK1-01) | | | | | | own (sentences, if any) |
| `tests/reports/test_onepager_schedule_shapes.py` (NEW) | | | | own | | | | | | | | |
| `src/schedule_forensics/reports/session_payload.py` | | | | | own | own | | | | | | |
| `src/schedule_forensics/web/onepager_actions.py` | | | | | own (`_record`'s Title marker included: SK1-03) | own (`_payload_from_deck`, `_from_shapes`; `onepager_pptx` / `compare_pptx` only to pass the facts: SK1-01) | own (the workbook builders) | | | own (only if swap / clear must change) | | own (sentences) |
| `tests/reports/test_session_payload_uid.py`, `tests/lodestar/test_lodestar_surface_uid.py` | | | | | own | | | | | | | own (surface_uid's words) |
| `tests/lodestar/test_lodestar_restore_api.py` | | | | | own | | | | own | | | |
| `tests/reports/test_session_payload_schedule.py` (NEW) | | | | | own | own | | | | | | |
| `tests/reports/test_pptx_libreoffice_interop.py`, `tests/reports/test_deck_fallback_schedule.py` (NEW) | | | | | | own | | | own (ONE line of `_NOT_THE_SLIDE`, only if the generation is kept on the session) | | | |
| `src/schedule_forensics/reports/schedule_slack.py` | | own (`note_kinds` and its one sentence function, additions: SK1-02) | | | | | own (a signed form) | | | | | |
| `src/schedule_forensics/web/lodestar_studio.py` | | | | | | | own (drawers) | | | | | own |
| `tests/reports/test_onepager_schedule_tables.py` (NEW) | | | | | | | own | | | | | |
| `src/schedule_forensics/lodestar/mpp_bridge.py`, `lodestar/__main__.py`, `tests/lodestar/test_lodestar_mpp_bridge.py`, `tests/lodestar/conftest.py` (NEW) | | | | | | | | own | | | | |
| `src/schedule_forensics/web/lodestar_shell.py` | | | | | | | | own (`stopped_page`) | | | | |
| `src/schedule_forensics/lodestar/server.py`, `tests/lodestar/test_lodestar_server.py` | | | | | | | | own (`/quit`) | own | own (ids for B8's generation test) | own (only if a cap needs the server) | |
| `src/schedule_forensics/lodestar/intake.py` (NEW), `tests/lodestar/test_lodestar_intake.py` (NEW) | | | | | | | | | own | | | |
| `src/schedule_forensics/web/lodestar_actions.py`, `tests/lodestar/test_lodestar_studio_api.py` | | | | | | | | | own (`perform`'s upload branch; the one upload test) | own | | own (sentences in `lodestar_actions.py`) |
| `tests/lodestar/test_lodestar_schedule_actions.py` (NEW) | | | | | | | | | | own | | |
| `src/schedule_forensics/web/lodestar_history.py`, `web/onepager_common.py` (ONLY `cached_layout`), `tests/reports/test_onepager_fill_and_fit.py`, `tests/lodestar/test_lodestar_bounds.py` (NEW) | | | | | | | | | | | own | |
| `src/schedule_forensics/web/onepager.py`, `web/onepager_compare.py`, `web/lodestar_launch.py`, `web/static/lodestar_studio.js`, `tests/lodestar/test_lodestar_schedule_words.py` (NEW), `tests/web/test_onepager_surface_uid.py` | | | | | | | | | | | | own |

### B0 — pins before change, and assumption 5

- **Leaves** `tests/reports/test_record_2_2.py`: `RECORD_2_2` — the four carriers of a Unique-ID Timeline and of a
  Compare, a link each, byte for byte what the RELEASED 2.2.2 archive writes (`git show 92d64277:lodestar/LODESTAR.pyz`,
  Python 3.10 with `-I`); `RESTORED_2_2`; and the SIX whole exports, byte for byte the RELEASED 2.4.0 archive's
  (`git show bb33bd23:lodestar/LODESTAR.pyz`). The oracle is the released program, never this tree.
- **Tests (named):** `test_a_carrier_is_byte_for_byte_what_lodestar_2_2_2_wrote[<slide>-<carrier>]` (8 ids);
  `test_the_session_2_2_2_restores_from_its_own_record_is_restored_here`;
  `test_mutation_each_carrier_goes_red_under_its_own_one_key_mutant[<carrier>]` (4);
  `test_mutation_the_one_key_the_contract_named_reddens_the_json_alone`;
  `test_an_export_of_an_excel_list_session_is_lodestar_2_4_0s_bytes[<slide>-<kind>]` (6);
  `test_mutation_a_changed_attachment_description_or_part_constant_moves_an_export_pin`.
- **Red first:** each pin is green on the pristine tree (that is the finding) and RED under its mutant, by name.
- **Experiment (assumption 5), in a sandbox copy, never the tree:** red on the pristine `src/` (no `schedule`
  field), green with D3's fields; the three naive designs fail. GO / NO-GO for B1 in the return.
- **Pins moved:** none. **Measurements:** the experiment's figures (retained bytes, equality cost).
- **Leaves to F:** the six export pins do not carry the version (read, not executed): F confirms at the bump.

### B1 — the model

- D3's fields exactly, at defaults that draw nothing: `OnePagerItem` + `percent: float | None = None`,
  `shape: str = ""`, `extras: tuple[tuple[str, str], ...] = ()`, `slack_days: Decimal | None = None`;
  `OnePagerDoc` + `derived: str = ""`, `extra_fields`, `left_out: tuple[tuple[int, str], ...] = ()`, `mapping`,
  `slack: SlackInfo | None = None`, `schedule` (`compare=False, hash=False, repr=False`), `schedule_digest: str = ""`
  with `repr=False` (G36 as amended: attack SK2-06).
  `SlackInfo` (frozen): `target`, `show_slack`, `show_change`, `target_name`, `per_day`, `refusal`, `notes` — the
  `(kind, count)` pairs, `tuple[tuple[str, int], ...]` (G23 as amended: attack SK1-02).
  `OnePagerItem.milestone` = `shape == "milestone" or (not shape and start == finish)`.
- `reports/schedule_slack.py`, ADDITIONS only (B6 inherits the file): `SlackTable.note_kinds`, the `(kind, count)`
  pairs — kinds `calendar` and `summary`, from the two counts today's `notes` are built from (:416-439) — and ONE
  function that renders a pair as today's sentence; `SlackTable.notes` is then built through it, so stage A's text
  pins in `tests/reports/test_schedule_slack.py` HOLD unchanged (attack SK1-02).
- `schedule_read`: `Selection.left_out` → `tuple[tuple[int, str, str], ...]` (Unique ID, name, reason), one entry
  per (task, reason); reasons `lane`, `undated`, `inactive`, `nameless`, `reversed`; a seventh extra refused by name.
- **Tests (named), `tests/reports/test_onepager_schedule_model.py`:**
  `test_an_excel_lists_document_and_items_are_what_they_were`,
  `test_the_schedule_a_document_carries_is_not_compared_hashed_or_printed`,
  `test_two_documents_of_different_digests_differ`,
  `test_a_marked_milestone_is_one_whatever_its_dates_and_a_one_day_task_is_not`,
  `test_the_digest_a_document_carries_is_not_printed` (red: a default `repr`),
  `test_the_slack_notes_are_kind_and_count_pairs_whose_sentences_are_todays` (red: no `note_kinds`; mutant: a pair
  rendered by a second function that drifts from today's sentence);
  in `tests/reports/test_schedule_read.py`:
  `test_select_leaves_out_a_nameless_task_and_one_that_finishes_before_it_starts`,
  `test_a_task_left_out_for_two_reasons_is_named_under_both`,
  `test_a_seventh_extra_field_is_refused_by_name`.
- **Pins moved (old → new):** `tests/reports/test_schedule_read.py::test_a_task_or_status_date_this_reader_does_not_read_is_said_never_passed_over`,
  `::test_select_takes_the_flagged_tasks_and_names_every_one_it_leaves_out`,
  `::test_an_inactive_flagged_task_is_left_out_for_that_alone` — `left_out` as sentences → as (Unique ID, name,
  reason) tuples; `::test_nothing_is_selected_until_the_mapping_names_two_fields_of_this_file` must HOLD unchanged.
- **Leaves:** the sentences a page makes of `left_out` → B2 (the text) and C (the card).

### B2 — the derivation (REGISTERS a new archive module: 57 → 58 members)

- NEW `web/lodestar_schedule.py`, std-lib + `reports/*` only, no markup. Pure functions the later sub-stages and
  stage C call (names are this plan's contract): `digest(data)`, `document(schedule, mapping, *, source, digest,
  pair=None)`, `remap(doc, mapping)`, `retarget(prior, current, target)`, `switch(prior, current, *, show=None,
  change=None)`, `adopt(doc, other)`, `left_out_named(doc)`, `find_schedule(docs, digest)`.
- A schedule document: `derived="schedule"`, `sheet="Schedule"`, `source` the upload's file name, `uid_column="B"`,
  `status_column=""`, `rows` = the six headings then one row per task `select()` keeps (G29), items with `percent`
  (0 when the file stores none), `shape`, `extras` by KEY, `slack_days` (G40: never −0.00); `problems` / `notes`
  carry counts and Unique IDs only (G35), built by ONE function of what the record carries — B4's restore calls the
  same one; the reader's own `Schedule.notes` are the page's, never a document's (G23 as amended: attack SK1-02);
  nothing selected → no items and its own true sentence. `slack.target_name` is the target's name only while the
  target is a DRAWN row of that document, else `""` (G49: attack SK2-01). An extra's value is stage A's `display()`
  — G35's NAMED Law-2 exception, the product showing 1.9 where it shows 1.88 (attack SK1-07).
- **Tests (named), `tests/lodestar/test_lodestar_schedule.py`:**
  `test_every_fixture_derives_and_its_rows_are_exactly_the_tasks_select_keeps` (29 files, 2,150 items),
  `test_a_schedule_with_nothing_mapped_is_a_document_of_no_items_that_says_so`,
  `test_a_one_day_task_keeps_its_shape_and_a_marked_milestone_its_own`,
  `test_a_date_before_2000_is_written_in_iso`,
  `test_a_mapping_change_derives_the_slack_again`, `test_a_target_with_no_name_is_shown_by_its_unique_id`,
  `test_a_targets_name_is_carried_only_while_it_is_drawn` (G49; red: G23 as first written takes the name whatever the
  target; mutant: the name taken for a left-out target),
  `test_a_duration_extra_is_shown_by_display_g35s_named_exception` (900 minutes on an 8-hour day → `1.88 d`),
  `test_a_documents_problems_and_notes_are_one_function_of_what_the_record_carries`,
  `test_the_day_is_the_project_calendars_never_the_declared_one`,
  `test_a_slack_that_rounds_to_zero_is_zero_never_minus_zero`,
  `test_the_pairs_state_is_the_same_copy_in_both_documents_and_a_new_schedule_adopts_it`,
  `test_a_refusal_is_kept_as_its_kind_never_as_a_sentence`,
  `test_no_left_out_name_and_no_property_of_the_file_enters_the_document` (Title, Subject, Author, Company, Manager,
  Category, Keywords, Comments and the project-level Name set to SENTINELS in an MSPDI the test builds in memory —
  no new fixture file; red under a mutant that puts the Author into a sentence: G35 as amended, attack SK2-05),
  `test_the_same_bytes_give_the_same_digest_and_the_held_schedule_object`.
- **Pins moved (old → new):** `tests/lodestar/test_lodestar_pyz.py::test_the_archive_holds_exactly_57_members_adr_0539_0541_0543_0544_0545_and_lodestar_2_5_name`
  (its name since `0c431923`; it ended `…lodestar_2_4_name` when this plan was first written)
  → `::test_the_archive_holds_exactly_58_members_adr_0539_0541_0543_0544_0545_and_lodestar_2_5` (`== 57` → `== 58`;
  `MEMBERS` + 1); `tools/lodestar/build_lodestar.py::MODULES` 35 → 36 (counted at `60ef7fab`: 35, and
  `len(MEMBERS) == 57`); `LAYER_ORDER` + 1 (that census lists `web/` modules only).
- **Leaves:** loading a slot → B8; the session walk for interning and the four-schedule bound → B10; the card → C.

### B3 — the layout's reading of a schedule item (adds NO layout field: G43)

- A file-marked milestone IS its finish for the layout: x, the one date in its label, the window, the sort, the
  packing, the status colour's date — both layouts. Map M1, hazard 3 lists the sites (Timeline `reports/onepager.py`
  :3264, :3310, `slide_label` :1536, the sort key :3251, `overlaps` :2903; Compare `shape()` :1455, :1596-1597,
  `_label_for` :1302, `_row_when` :1326, `start_delta` :717, `_status` :726, the flags :784-786, `row_changes` :963).
- The check: `percent >= 100` draws it, through ONE helper, for the three readers of `complete` (layout :3273,
  legend :3222-3223, the alt text `reports/pptx.py` :1427).
- `Placed.start` / `Placed.finish` stay the item's STORED dates (`Placed(...)` takes `it.start.isoformat()`,
  `it.finish.isoformat()`, `reports/onepager.py:3393`): B3 moves where a file-marked milestone is DRAWN, windowed and
  sorted, never what `Placed` says its dates are — the alt text writes those two, and B5's fallback restores the
  stored start from them (attack SK1-01's corollary, read by the reviser).
- **Tests (named), `tests/reports/test_onepager_schedule_shapes.py`:**
  `test_a_marked_milestone_that_started_earlier_stands_at_its_finish_with_one_date`,
  `test_it_is_in_the_window_and_in_the_order_its_finish_gives_it`,
  `test_a_one_day_task_is_a_bar_that_carries_both_dates`,
  `test_a_summary_the_file_marks_milestone_is_drawn_as_a_milestone`,
  `test_a_row_with_a_marked_milestone_on_either_side_has_no_start_delta`,
  `test_the_check_the_legend_and_the_alt_text_answer_from_the_percent`,
  `test_both_exports_put_the_diamond_where_the_layout_did`,
  `test_a_marked_milestone_keeps_its_stored_start_in_placed_and_in_the_alt_text`.
- **Pins moved:** none expected. MUST HOLD: `tests/reports/test_onepager_date_runs.py` (the `ADDED_2_4` census and
  `::test_switch_off_is_the_pinned_2_2_population`), `tests/reports/test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides`,
  `tests/reports/test_onepager_painters.py::test_with_the_dates_in_the_label_both_exports_are_mains_bytes`.
- **Leaves to D2:** progress shading, the extras' and slack's runs, `ADDED_2_5`, the oracle's rules for them.

### B4 — the record, format 4 (seam: the JSON door | the Excel door)

- `FORMAT` stays 2; `FORMATS = (1, 2, 4)`; `SCHEDULE_FORMAT = 4`; the sentence lists three ("1, 2 and 4"); 3 is
  refused by that sentence. Format-4 keys only when `derived` is non-empty. The positional reader (G29, G44); the
  sheets "Schedule (restore)" / "Prior schedule (restore)" / "Current schedule (restore)" (eleven columns);
  numbered settings labels; the pair's state (G38, G39) with `slack.notes` and G49's `name`; 8 MB refused AT EXPORT;
  G45 (a), (b) AS AMENDED, (d). `_record` (`web/onepager_actions.py`) writes the Title marker,
  `settings["derived"] = {slot: "schedule"}`, for each schedule-derived slot only — the painter writes what it is
  handed (attack SK1-03). G45(b): `payload_from_sheets` reads the format cell with `float()` — non-finite → today's
  "names no record format"; whole → int; any other finite → passed on — and `check_format` refuses it by today's
  sentence; `payload_from_sheets` itself raises for none of these, since `_is_export_workbook` recognises an export
  by it (attack SK2-04; the reviser's own: "inf" is a 500 today). The restore rebuilds a document's `problems` /
  `notes` with B2's ONE function.
- **Tests (named), `tests/reports/test_session_payload_schedule.py`:**
  `test_export_then_restore_gives_the_live_documents_and_the_same_record_again[<door>-<slide>]`,
  `test_six_extras_survive_the_excel_door`, `test_a_values_row_given_another_unique_id_is_refused_by_name`,
  `test_a_format_4_list_never_passes_through_the_sheet_parser[<twin>]` (date-like on most rows, five-digit codes,
  placeholders on every row, edge white space, a pre-2000 date),
  `test_a_row_is_padded_to_its_width_and_a_longer_one_refused`,
  `test_the_slack_data_leaves_with_the_switch_off` , `test_with_no_target_the_record_carries_the_switches_and_no_value`,
  `test_two_copies_of_the_pairs_state_that_differ_are_refused_by_name`,
  `test_derived_under_format_2_and_format_4_without_it_are_refused_by_name`,
  `test_a_record_over_the_cap_is_refused_at_export`, `test_an_operators_text_is_never_a_key_and_tasks_is_never_written`,
  `test_a_format_4_workbook_on_a_list_slot_is_an_export_and_its_sheet_is_not_offered_as_a_list`,
  `test_the_round_trip_carries_a_slack_note_and_a_left_out_target` (a pair whose path crosses a summary task; a
  target `select()` left out: G23, G49),
  `test_the_record_settings_carry_the_marker_only_for_a_schedule_slot` (an Excel list's four carriers: B0's pins),
  `test_a_format_number_that_is_not_whole_is_refused_by_name_at_both_doors` (red: today "2.9" restores as format 2),
  `test_a_format_cell_of_inf_is_refused_by_name_never_a_500` (red: OverflowError today),
  `test_a_list_slot_still_recognises_an_export_whose_format_is_not_whole` (mutant: `payload_from_sheets` raising).
- **Pins moved (old → new):** `tests/reports/test_session_payload_uid.py::test_a_record_is_format_2_only_when_one_of_its_lists_carries_the_column`
  (`FORMATS == (1, 2)` → `(1, 2, 4)`); `::test_this_program_reads_formats_1_and_2` → `::test_this_program_reads_formats_1_2_and_4`;
  `::test_any_other_format_is_refused_by_name` and `::test_an_excel_export_in_a_later_format_is_refused_by_name_and_the_slide_is_kept`
  ("reads formats 1 and 2" → "reads formats 1, 2 and 4"; a number they use that is 4 becomes another);
  `tests/lodestar/test_lodestar_restore_api.py::test_mutation_a_record_with_the_wrong_format_is_refused` (the same
  sentence); `tests/lodestar/test_lodestar_surface_uid.py::test_the_readmes_claim_about_a_record_without_the_column_is_what_is_written`
  (`FORMATS == (1, 2)` → `(1, 2, 4)`).
- **Leaves:** the deck's alt text → B5, and the marker's test THROUGH the deck → B5 (the marker itself is written
  here); the README's sentences → F.

### B5 — the deck that lost its record, and the witnesses

- G27 AS AMENDED: an item's alt text gains `shape` and `percent` for a schedule-fed item only. No layout object
  carries them (`Placed` 35 fields, `PlacedCompare` 53) and G43 forbids a field, so the two export actions,
  `onepager_pptx` and `compare_pptx` (the PowerPoint painters' only callers), build a per-item facts mapping from the
  DOCUMENTS — by Unique ID, and side on Compare — and hand it to `render_onepager_pptx` /
  `render_onepager_compare_pptx` as a NEW keyword whose default None leaves every byte as today (attack SK1-01;
  rejected: the painter parsing its own payload, and `ADDED_2_5` in stage B). The Title marker arrives in the settings
  B4's `_record` writes (attack SK1-03): B5 tests it through the deck. The fallback rebuilds a marked slot as
  format 4 through the positional reader, restores the stored start (B3 keeps it in `Placed`) and NAMES what the deck
  lost; nothing of slack, target, mapping, switch or an extra's value in any alt text.
- **Tests (named), `tests/reports/test_deck_fallback_schedule.py`:**
  `test_a_deck_that_lost_its_record_keeps_shape_and_percent_and_says_what_it_lost`,
  `test_an_excel_lists_deck_gains_no_key` (with B0's pins), `test_no_alt_text_carries_slack_target_mapping_or_an_extras_value`,
  `test_no_carrier_holds_a_left_out_name_an_undrawn_targets_name_a_files_property_or_a_digest` (PPTX members, PDF and
  its attachment, XLSX sheets; B2's sentinel MSPDI, a left-out target with a sentinel name, both documents' digests;
  red under three mutants — the left-out names into `doc.problems`, the target's name taken whatever, a digest
  written into the record: G35, G36, G49 as amended, attacks SK2-01, SK2-05, SK2-06),
  `test_the_facts_come_from_the_documents_and_without_them_the_bytes_are_todays`,
  `test_the_title_marker_is_in_a_schedule_decks_title_and_not_in_an_excel_lists`;
  in `tests/reports/test_pptx_libreoffice_interop.py`:
  `test_a_schedule_fed_compare_with_a_target_and_both_switches_survives_libreoffice`.
- **Runs (scratch; assumption 8):** the released 2.2.1, 2.2.2 and 2.4.0 on real 2.5 exports of each kind — a table
  in its notes, each sentence verbatim, for the README. Two rows the attack's synthetic deck already showed (SK1-05,
  re-run by the reviser on 2.2.1 and 2.4.0) are re-measured on REAL exports: the released readers' GENERIC sentence
  for a deck whose record is gone ("Rebuilt from the deck's shapes — its record was gone — …"), and the shape turned
  both ways (a one-day task → a diamond; a file-marked Milestone that starts earlier → a bar).
- **Pins moved:** `tests/reports/test_pptx_libreoffice_interop.py::_slide_of` gains what a schedule document holds
  (blanking `schedule` and `schedule_digest`); `::test_the_sessions_exported_here_exercise_every_attribute_a_restore_writes` must HOLD.
  MUST HOLD and in B5's gate (attack SK1-01: a layout field reddens them, and B5's gate ran none):
  `tests/reports/test_onepager_date_runs.py::test_added_2_4_is_exactly_what_both_placed_items_gained_after_their_last_field`,
  `::test_the_layout_json_carries_the_new_keys_on_every_item`,
  `tests/reports/test_onepager_window.py::test_without_a_window_the_slides_are_the_pristine_slides`.

### B6 — the tables

- Compare, a target set (switch on OR off: G38): "Prior driving slack (working days)", "Current driving slack
  (working days)", "Driving slack change (working days)" after the existing columns; none with no target (G39);
  plain floats in Excel, an empty cell when missing; in the drawer an em dash, the change signed (`+`, U+2212,
  `+0.00`); a REMOVED row: prior only; an ADDED row: no "was"; across day lengths: no change, a note naming both
  days. Extras: a "Prior <label>" / "Current <label>" pair per selected field of CURRENT. A schedule document's
  tables drop the row columns and answer complete columns from the percent (the shared Timeline tableset has none).
- **Tests (named), `tests/reports/test_onepager_schedule_tables.py`:**
  `test_the_three_slack_columns_follow_the_existing_ones_and_name_their_unit`,
  `test_they_are_filled_with_the_switch_off_and_absent_with_no_target`,
  `test_excel_holds_floats_and_an_empty_cell_and_the_drawer_a_sign_and_a_dash`,
  `test_a_removed_row_shows_its_prior_slack_and_an_added_row_no_was`,
  `test_across_two_day_lengths_the_change_is_missing_and_the_note_names_both`,
  `test_each_selected_field_is_a_prior_and_current_pair_matched_by_key`,
  `test_a_schedules_tables_carry_no_row_column_and_an_excel_lists_keep_theirs`,
  `test_a_complete_column_answers_from_the_percent`.
- **Pins moved:** none for an Excel list — MUST HOLD: `tests/reports/test_onepager_compare_uid.py::test_the_compared_items_table_gains_three_columns_at_its_end_and_a_change_log_follows`,
  the header pins of `tests/lodestar/test_lodestar_surface_uid.py`, `tests/lodestar/test_lodestar_studio_browser.py`
  and `tests/web/test_onepager_surface_uid.py`; and B5's carrier census, `tests/reports/test_deck_fallback_schedule.py`
  (G35's grep — in the gates of B6, B9 and B11, every later sub-stage that writes into a carrier: attack SK1-04).
- **Leaves to D2:** the slack run and legend on the slide. **To C:** the drawer's place in the studio is unchanged.

### B7 — the bridge's lock, the output watch, Quit

- `convert()` takes the bridge's own lock BEFORE `capability()` and `_private_dir()`, re-checks `_STOPPED` under it,
  refuses a second conversion by name; the output is watched while the converter writes and the converter stopped
  past `MAX_SCHEDULE_BYTES`; `stop()` returns the folders still on disk, and the bridge remembers one a finished
  conversion could not remove (G47); the server calls `stop()` BEFORE the stopped page, which names each folder
  (escaped, requesting nothing); the docstring is reworded to what is then MEASURED; `tests/lodestar/conftest.py`.
  AS AMENDED (G47; attacks SK2-03, SK2-13): `main()` PRINTS, in `_discard`'s sentence, each folder its own `stop()`
  returns — on the Ctrl+C path too, where today it discards the return and prints "LODESTAR stopped." over a copy
  still on disk — and the docstring's "…is gone" becomes "…is gone — unless a folder is named on the way out"; the
  output watch polls on the CALLING thread (`communicate()` with a short timeout, in a loop) and adds no thread.
- **Tests (named):** in `tests/lodestar/test_lodestar_mpp_bridge.py`:
  `test_a_second_conversion_is_refused_by_name_while_one_runs`,
  `test_a_converter_still_writing_past_the_cap_is_stopped_and_refused_by_size`,
  `test_stop_returns_every_folder_it_could_not_remove`,
  `test_a_folder_a_finished_conversion_left_is_remembered_until_it_is_gone`,
  `test_a_conversion_that_quit_stopped_says_lodestar_is_stopping`,
  `test_main_names_each_folder_stop_left_on_the_way_out_after_a_ctrl_c` (`rmtree` a no-op; red today: "LODESTAR
  stopped." alone), `test_a_converter_stopped_by_the_watch_leaves_its_folder_gone_or_named`;
  in `tests/lodestar/test_lodestar_server.py`:
  `test_the_stopped_page_names_a_folder_still_on_disk_and_says_gone_only_when_none_is`,
  `test_a_stopped_page_that_names_folders_escapes_them_and_requests_nothing`,
  `test_a_quit_in_this_process_does_not_stop_a_later_tests_conversion`.
- **Pins moved (by measurement, old → new stated in its return):**
  `tests/lodestar/test_lodestar_mpp_bridge.py::test_a_ctrl_c_during_a_clean_up_that_quit_began_cannot_cut_it_short`
  (today's Quit), `::test_an_output_over_the_cap_is_refused_by_size_and_one_at_the_cap_is_read`,
  `::test_stop_removes_a_folder_its_conversion_came_back_without_removing`; MUST HOLD:
  `tests/lodestar/test_lodestar_server.py::test_quit_answers_then_stops_serve_forever`,
  `::test_mutation_a_stopped_page_that_links_a_stylesheet_is_caught`, `tests/ai/test_txlog_law1.py`.

### B8 — intake (REGISTERS a new archive module: 58 → 59 members; seam: `intake.py` | the server)

- NEW `lodestar/intake.py`: the kind by the first bytes (G31, G46); the OLE2 directory read with `struct`; an OLE2
  file goes to the bridge ONLY when its root `CompObj` stream — read through the mini-stream and mini-FAT, where it
  lives — names one of the eleven ProgIDs MPXJ's `MPPReader` reads, else it is refused by name with nothing written
  (G46 e AS AMENDED; attack SK2-08: today a .doc is written to disk as `input.mpp` and a JVM started).
  `lodestar/server.py`: caps fixed per route before a byte is read (list 64 MB + framing; risks, restore 20 MB +
  framing); an unknown upload route refused unread; a refusal names its route's kind and cap; ONE schedule upload at
  a time — a body over today's `UPLOAD_BODY_CAP` takes the gate BEFORE it is read (map M2, H4: G31's "before its
  multipart parse" left any number of 64 MiB bodies outside it), any other takes it, never waiting, only once the
  sniff says schedule, and an .xlsx never holds it past its read (G46 g AS AMENDED; attack SK2-09: a gate before EVERY
  body refused an .xlsx dropped on one slot while the other's .mpp converted); the server's docstring ("a client that
  stalls or trickles its body holds up only itself") is reworded for the larger bodies; the work
  outside the session lock, on the request thread; a generation per slot, counted in ONE LODESTAR-only place (on the
  server beside the gate, or on the session — then `_NOT_THE_SLIDE` names it: the smaller change wins).
  `perform`'s upload lands a schedule as an UNMAPPED schedule document — a NEW object every time (`perform` decides
  a load by identity). One REAL `.mpp` goes through the real route (`00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp`).
- **Tests (named), `tests/lodestar/test_lodestar_intake.py`:**
  `test_the_kind_is_told_by_the_bytes_never_the_name[<kind>]`,
  `test_utf_16_with_no_mark_is_refused_by_name_never_read`,
  `test_an_old_excel_file_and_a_password_protected_one_are_named`,
  `test_a_pdf_on_a_list_slot_still_points_at_restore`,
  `test_an_ole2_file_goes_to_the_bridge_only_when_its_compobj_names_a_progid_mpxj_reads` (a .doc, an altered ProgID:
  refused, nothing written, no JVM),
  `test_the_progid_is_read_through_the_mini_stream_on_every_tracked_mpp` (29 of 29; its red-first twin, a raw byte
  search, finds 25);
  in `tests/lodestar/test_lodestar_server.py`:
  `test_each_route_refuses_past_its_own_cap_before_a_byte_is_read`,
  `test_an_upload_to_no_route_is_refused_before_its_body_is_read`,
  `test_a_second_schedule_upload_is_refused_by_name_while_one_is_read`,
  `test_an_xlsx_dropped_on_one_slot_loads_while_the_other_converts` (red under the gate as first planned),
  `test_at_most_one_body_over_todays_cap_is_held_at_a_time`,
  `test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[<action>]` (7),
  `test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose`,
  `test_a_mpp_whose_xml_passes_the_cap_is_refused_by_name`.
- **Pins moved (old → new):** `tests/lodestar/test_lodestar_server.py::_UPLOAD_BODY_CAP` (one cap → a cap per
  route); `::test_an_oversized_declared_body_is_refused_before_a_byte_is_read` (five rows → each route's own cap);
  `::test_a_list_just_over_the_cap_is_refused_by_name_on_its_page[timeline]`, `[compare]` (zero bytes are no kind:
  the fixture becomes a zip, or the sentence the new one); `::test_an_upload_past_the_body_cap_answers_its_page_in_the_frame`,
  `::test_an_upload_past_the_body_cap_answers_the_studios_script_in_json`,
  `::test_mutation_an_upload_cap_deaf_to_accept_answers_the_script_a_page`,
  `::test_mutation_a_read_first_body_makes_the_server_wait` (the cap they cite);
  `::test_an_upload_reaches_the_route_byte_exact[nasty]`, `::test_mutation_a_naive_multipart_split_is_caught` (their
  bytes are no kind: refused before `load_list`);
  `tests/lodestar/test_lodestar_studio_api.py::test_uploads_with_accept_json_answer_the_state_and_are_logged`
  ("Could not read that file…" → the sentence naming .xlsx, .mpp and .xml); MUST HOLD:
  `tests/lodestar/test_lodestar_restore_api.py::test_an_export_dropped_on_a_list_slot_is_refused_and_points_at_restore`,
  `tests/lodestar/test_lodestar_review_findings.py::test_ls04_a_plain_browser_upload_still_parses_through_the_rebuilt_header`;
  the member count `58` → `59` (`MEMBERS`, the test's name, `MODULES` 36 → 37; no `LAYER_ORDER` entry: `lodestar/`).
- **Measurement owed (G31):** peak RSS through the REAL route at the 64 MB cap, one schedule upload at a time
  (map M2: the multipart parse alone +616 to +642 MB) — the number the lead rules on (slice the body, or not).

### B9 — the actions

- `lodestar_actions.ACTIONS` gains `mapping`, `target`, `slack` (each `/api/<name>` through `server._api`, which
  dispatches any name in `ACTIONS` — READ, not executed: its first check; a body's values are strings); each is
  undoable in ONE step and named in the session log by a label free of names and aliases; a change that needs the
  schedule after a restore is refused by name ("needs the file again") while the switches still work; a schedule
  loaded beside another takes the pair's state AND starts from the other slot's mapping where its field keys exist
  (D5). NOT ruled, so NOT built: a schedule dropped on a slot that already held one does not inherit that slot's
  mapping — an open question for the operator. B8's generation test gains the three actions (7 → 10 ids).
- **Tests (named), `tests/lodestar/test_lodestar_schedule_actions.py`:**
  `test_swap_on_a_restored_pair_keeps_the_target_and_both_switches`,
  `test_a_mapping_change_redraws_from_the_schedule_and_is_undone_whole`,
  `test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_kind`,
  `test_a_schedule_loaded_beside_one_that_holds_a_target_takes_the_pairs_state`,
  `test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist`,
  `test_with_an_excel_list_on_either_slot_a_target_is_refused_with_the_reason_and_a_clear_is_accepted` (G39 AS
  AMENDED, attack SK2-07: a clear is accepted wherever a document holds the state; only a SET is refused),
  `test_after_a_restore_a_mapping_or_target_change_asks_for_the_file_again`,
  `test_every_new_action_is_in_the_session_log_and_answers_its_api_route`.
- **Pins moved:** any test that enumerates `ACTIONS` (none found by grep; it reports what it finds). MUST HOLD:
  `tests/lodestar/test_lodestar_studio_api.py`'s `STATE_KEYS` and `OWNED` censuses (the pair's state lives in the
  documents: no session attribute, no `/api/state` key — the keys are C's); B5's carrier census,
  `tests/reports/test_deck_fallback_schedule.py` (attack SK1-04).
- **Leaves to C:** every control, the form routes (`_FORM_ROUTES`), the script, the disabled states' markup, the
  target picker — and the OPEN Law-1 question on the GET routes, which the lead rules before C builds the picker.

### B10 — bounds, and every measurement owed

- G36: at most four distinct schedules over the session's slots, `History`'s past and future and both cache keys;
  a capture past that keeps its documents and drops their schedule (never a slot's own; the steps are rebuilt, a
  cache entry that alone holds a fifth is dropped); `cached_layout` stores the key on a hit; re-uploads intern by
  digest AT COMMIT — the `Schedule`, never the document (skipping the conversion for a known digest needs B8's
  path: measured, not built). G31: a task cap and an element cap in `schedule_read._parse_document`, their VALUES
  from measurement, each a named refusal (no fixture may reach either: the differential suites must hold).
- **Tests (named), `tests/lodestar/test_lodestar_bounds.py`:**
  `test_sixty_alternating_re_uploads_keep_two_schedules_alive`,
  `test_a_fifth_schedule_drops_the_oldest_captures_schedule_and_keeps_its_documents`,
  `test_a_cache_hit_lets_go_of_the_first_keys_document`;
  in `tests/reports/test_schedule_read.py`: `test_a_file_past_the_task_cap_is_refused_by_name`,
  `test_a_project_of_tiny_elements_past_the_element_cap_is_refused_by_name`,
  `test_no_tracked_schedule_comes_near_either_cap`.
- **Pins moved:** MUST HOLD: `tests/reports/test_onepager_fill_and_fit.py::test_the_layout_is_laid_out_once_per_state_and_again_when_the_state_changes`,
  `::test_mutation_a_cache_that_ignores_its_key_serves_a_stale_slide`, `::test_the_snapshot_carries_every_attribute_of_the_session_protocol`;
  the sixty-step log tests of `tests/lodestar/test_lodestar_studio_api.py`; stage A's differential suites
  (`tests/reports/test_schedule_read.py`, `tests/reports/test_schedule_slack.py`: no test of theirs may move).
- **Measurements owed (G31, G36):** 60 alternating re-uploads of the largest MSPDI (23,757,515 bytes) in both slots
  through the real route — RSS before, peak, after; a crafted file at the cap; `select`, the layout, `driving_slack`
  at the task cap, and Quit's wait behind the session lock then (G47); the caps' two numbers PROPOSED with the
  table behind them — the lead rules them. AND (attack SK2-14, pre-existing in 2.4.0): RSS with FOUR distinct schedules
  alive at the caps (G36's bound at its limit), and with N bodies within today's 20 MiB cap held at once on the
  restore route and as .xlsx lists (unbounded in number: the gate does not hold them, G46 g) — the lead rules
  whether to bound the second. The largest tracked MSPDI is
  `tests/fixtures/golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz` (23,757,515 bytes un-gzipped,
  2,126 tasks: counted at `60ef7fab`).

### B11 — the words

- ONE helper switches the words on `derived == "schedule"`; a census renders every sentence function with a
  schedule document, live and restored, and finds no "column X", "status column", "carries no calendar", "row N",
  "load a one-pager list first" or "No usable rows"; LODESTAR's empty state, help and `accept` attributes invite
  `.mpp` / `.xml` (base-plus-addition: POLARIS²'s sentences keep their bytes); LODESTAR gets its own Compare
  explainer. The census includes a schedule slide that LEAVES ROWS OFF (by capacity and by the window): its left-off
  lines say "Unique ID N", never "row N" (G48), and keep today's lane, name and dates — G50's default while the
  operator has not ruled (attack SK2-02). MUST HOLD: B5's carrier census, `tests/reports/test_deck_fallback_schedule.py`
  (attack SK1-04).
- **Tests (named), `tests/lodestar/test_lodestar_schedule_words.py`:**
  `test_no_sentence_about_a_schedule_cites_a_sheet[<function>]` (the census, live and restored),
  `test_mutation_a_function_that_bypasses_the_helper_is_named`,
  `test_lodestars_empty_state_and_help_invite_a_schedule_and_polaris_stays_excel_only`,
  `test_a_list_slot_accepts_mpp_and_xml_and_the_other_slots_do_not`,
  `test_a_schedule_with_nothing_mapped_is_never_told_to_load_a_list`.
- **Pins:** MUST HOLD — POLARIS²'s words and objects: `tests/web/test_onepager_page.py`'s substring pins;
  `tests/web/test_onepager_surface_uid.py::test_the_column_help_names_the_columns_the_reader_reads`,
  `::test_mutation_the_five_column_help_is_named_by_its_column`, and
  `::test_the_rules_no_longer_say_the_sheet_has_no_id_to_follow`, whose line
  `_EXPLAINERS["One-Pager Compare"] is COMPARE_EXPLAINER` is the ONLY identity pin (POLARIS²'s chrome keeps the
  object; LODESTAR's own explainer is a new one) — this plan first listed it as a pin that MOVES: wrong, row 23.
  LODESTAR's own word pins hold for an Excel list and move by name only where an invitation changes:
  `tests/lodestar/test_lodestar_surface_uid.py::test_the_tours_first_step_names_the_six_columns_of_the_template`,
  `::test_the_empty_studio_explains_the_six_columns_and_offers_layouts_without_letters`,
  `::test_the_studio_says_how_the_lists_were_matched_in_each_mode`.
- **Seam:** the census, the helper and the sentences | G32's invitations. It owns, for their sentences only, the
  shared `web/onepager_actions.py` too ("load a one-pager list first", "No usable rows" are made there).
- **Leaves to F:** the README and USER-GUIDE.

## 2. What stage B leaves to C / D2 / E / F

- **C** (D5): every control — the schedule card (fields, chips, counts, left-out tasks by name), the driving-slack
  section and its disabled states, the form routes, the script, the four views; the target picker after the lead
  rules the GET-routes question.
- **D2** (D6): progress shading, the extras' and slack's runs, the legend entries, `ADDED_2_5`, tokens, oracle rules.
- **E**: the whole-unit attack — parity, Law 1, the rendered studio, the exports through LibreOffice / poppler / the
  released archives.
- **F**: `VERSION` → 2.5.0 and its pins, the README (ADR-0554's sentence; what 2.2.x and 2.4.0 do; G38-G50, G49's and G50's defaults while unruled; a console closed outright; the UTF-16
  report), the
  USER-GUIDE and DESIGN-SYSTEM, the ADR, the state documents, the archive, the wheel and nine installers LAST.

## 3. QC-3 — this plan's load-bearing assumptions, each attacked on the pristine tree

Probes and outputs: `/tmp/claude-0/s/681654402863/scratchpad/plan/p/probes/`, `/tmp/claude-0/s/681654402863/scratchpad/plan/p/out/`;
the released archives: `/tmp/claude-0/s/681654402863/scratchpad/plan/p/arch221/`, `arch222/`, `arch240/`; the sandbox copy of
`src/` with D3's fields: `/tmp/claude-0/s/681654402863/scratchpad/plan/p/sbx/src`. Python 3.10:
`/root/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`.

| # | assumption | the check that could refute it | RESULT |
|---|---|---|---|
| 1 | the released archives are obtainable and run under Python 3.10 with `-I` | `git show <commit>:lodestar/LODESTAR.pyz`, then `--version` | HELD — 2.2.1 `78685917` sha256 `d40bd050…`; 2.2.2 `92d64277` `3e0a0898…`; 2.4.0 `bb33bd23` `5dd622eb…f95f`; each reports its version |
| 2 | the tree and the three released programs write the same four carriers today | `q1_carriers.py` (tree) against `q1_release.py` (each archive) | HELD — eight digests equal (sha256[:12]): timeline `9fa021752006` (881 bytes) / `b750587ba7c7` / `380676fc720b` / `3a951f816a69`; compare `991ab94f3560` (1,252) / `cc1c9d9524cd` (through `_with_record`; sheet ORDER differs by door) / `8be617290f28` / `b89b2adfcf2d` |
| 3 | G25's one-key mutant (`"derived": ""` in `_list_record`) reddens all four carriers | the mutant in memory, each carrier compared | **FAILED** — it reddens the JSON alone. Four mutants: A `_list_record` → JSON; B a settings row in `payload_tables` → the sheets; C `_record`'s settings → settings AND Title; D `_settings_descr` without `sort_keys` → Title alone. Contract G25 amended; B0 uses the four |
| 4 | whole-export bytes are a stable pin across Python 3.10 / 3.13 and archive / tree | `q3_exports.py` on the 2.4.0 archive (3.10), the tree (3.13), the sandbox | HELD — pptx `55783e1b00b00d7b` (11,167), pdf `156bf3011e9c15a3` (4,343), xlsx `405c6a7dd03aef3f` (6,107); compare pptx `e5f1ee32bdd4e981` (12,329), pdf `8597ea494253bbf0` (5,696), xlsx `ab40b3374937ffe9` (9,758) |
| 5 | an export does not carry the program's version (the six pins survive stage F's bump) | grep of `VERSION`'s users | HELD by READING only (chrome and `--version`); UNVERIFIED by execution until the bump |
| 6 | D3's fields at their defaults change nothing for an Excel list | sandbox: the carriers, the six exports, 7 test files (245 tests) with `PYTHONPATH=<sbx>/src` | HELD for those; UNVERIFIED beyond them (the whole suite is not a planner's to run) — B1 re-runs in the tree, B0's pins guard it |
| 7 | contract assumption 5: a document that carries its schedule keeps swap / undo / cache working | `q2_assumption5.py` on the Large Test File pair | HELD (C1-C12); the three naive designs FAIL as predicted (N1 AttributeError in POLARIS²'s `snapshot()`; N2 13.8 ms an equality, 12.6 ms a hash, against 0.05 / 0.04 ms; N3 60 schedules alive against 2). C13 is the EXPECTED red (a restore loses `derived`, `percent`, `shape`: B4's work), mislabelled "UNPREDICTED" by the probe's own print |
| 8 | G28's rule on `OnePagerItem.milestone` is all the layout needs | M1's `p7_g28_layout.py`, re-run | **FAILED** — a Milestone with an earlier start is drawn at its START (x 254.5; its finish is at 672.8), both dates in its label, windowed by its stored span. B3 moves the sites (G42) |
| 9 | stage B needs no new layout field | `Placed` already has `milestone` and `done` (read); p7 | HELD for Timeline by reading; UNVERIFIED for `PlacedCompare` — B3 stops and reports if it needs one (G43) |
| 10 | G29's population and G28's counts | M1's `p3_schedule.py`, re-run, diffed against M1's output | HELD, identical — 29 files, 10,140 tasks, 2,150 items, fewest in a file 1; 1,213 / 7 / 54; `guess_mapping` selects nothing on 43 of 43 |
| 11 | a document of no items is a state the code already meets | `q4_empty_doc.py` | HELD for the exports (the PowerPoint and PDF actions answer a sentence; both workbooks are written); its WORDS are false for a schedule ("load a one-pager list first — there is no slide to export", "No usable rows in … the sheet has no task or milestone rows") → B2, B11 |
| 12 | G31 v2: a UTF-16 file with no mark is refused by the reader | M2's `probe_s19.py`, re-run | **FAILED** — READ, by the reader and the product alike; "Café" comes back garbled. G46 (a): refused at the sniff; the product's side reported |
| 13 | G33 v2: Quit's `stop()` runs on the request thread today; the `/quit`-then-conversion pair is red today | map M2, S3 / S4 (NOT re-run by the planner) | **FAILED per M2** — today the server never calls `stop()`; the pair is green. B7 re-measures before it builds |
| 14 | S23's patch applies to the main tree | `git apply --check` (a read) | HELD — exit 0, six files; it changes no signature of `convert`, `stop` or `_private_dir`. Since APPLIED by the lead (`0c431923`), which also renamed the unit's comments and the count test's name to 2.5 |
| 15 | every pin this plan names exists under that name | a grep of 50 names in their files; re-run at `60ef7fab` over the plan and all twelve briefs | HELD — 0 missing. At `60ef7fab`: 180 test names; 49 are test functions and 25 test files that exist; the other 106 are the tests and files stage B writes (each read: none is an existing pin gone missing) |
| 16 | a new name in `ACTIONS` answers `/api/<name>` with no server change | `server._api` READ | UNVERIFIED by execution — B9's first step |
| 17 | no test enumerates `lodestar_actions.ACTIONS` | grep | HELD by grep; indirect pins UNVERIFIED — B9 reports |
| 18 | the released readers refuse a real format-4 export by name (contract assumption 8) | needs a format-4 export | UNVERIFIED — B5 |
| 19 | the count test's name is used nowhere a rename breaks | grep of the tree | HELD — wip notes only; and shown by the event: `0c431923` renamed it (`…lodestar_2_4_name` → `…lodestar_2_5_name`) with nothing else to move |
| 20 | 2.4.0's switch-off pins do not move in stage B | B3's named files | UNVERIFIED until B3 (predicted: no move) |
| 21 | each sub-stage fits one context (about 150k tokens) | none executable; the files' lines counted | UNVERIFIED — an estimate. Heaviest reads: B3 (`reports/onepager.py` 3,725 + `onepager_compare.py` 2,407 lines, by site, never whole), B7 (`test_lodestar_mpp_bridge.py` 3,397 + S23's), B8 (`test_lodestar_server.py` 1,657). B4 and B8 carry a seam |
| 22 | ADR-0554's sentence is where the contract says | the quote compared with the file, white space normalised | HELD — `docs/adr/0554-…md`, "Consequences", lines 155-158; its FIGURES are that ADR's, not re-run |
| 23 | (this plan, B11) a test pins LODESTAR's shared sentences to POLARIS²'s by identity, and it moves | the tests read: every `is` between the two products' sentences | **FAILED** — the one identity pin is `tests/web/test_onepager_surface_uid.py::test_the_rules_no_longer_say_the_sheet_has_no_id_to_follow` (`_EXPLAINERS["One-Pager Compare"] is COMPARE_EXPLAINER`), POLARIS²'s own, and it must HOLD. B11's block and brief corrected |
| 24 | the tree stands still while the plan is written | `git log` before the last briefs | **FAILED** — `ddecafcb` → `0c431923` → `60ef7fab` (the lead). Re-read at `60ef7fab`: every anchor B8-B11 cite in `lodestar/server.py`, `web/lodestar_actions.py`, `web/lodestar_history.py`, `web/onepager_common.py`, `reports/schedule_read.py`, `web/lodestar_studio.py`, the launch page and the script holds; `MODULES` 35, `len(MEMBERS) == 57`; the bridge's lines moved (B7 finds by NAME) |
| 25 | B7's prerequisite check can tell "S23 applied" from "not applied" | the check run on both commits | HELD — at `ddecafcb`: `LODESTAR 2.4` 1 line in the bridge, the R10 test absent; at `60ef7fab`: 0 lines, present |
| 26 | (brief B7 as first written) S23 added six tests | `git diff ddecafcb 0c431923`, the `+def test_` lines | **FAILED** — seven. B7 no longer counts them: it holds every test of the bridge file it does not name as moving |
| 27 | the files B8-B11 name exist where they say | `ls`, `git ls-files`, a gunzip in memory | HELD — `00_REFERENCE_INTAKE/mpp/Large_Test_File.mpp` 9,713,664 bytes; `tests/fixtures/golden/ssi_uid152_leveled/Large_Test_File_Leveled.mspdi.xml.gz` 23,757,515 bytes un-gzipped, 2,126 tasks; the SSI pair's two folders; `needs_java` / `needs_mpp` in the bridge's tests; both sentences B11 names are made in `web/onepager_actions.py` (:278, :400, :838, :872, :971) |
| 28 | (B5, SK1-01) a schedule item's `shape` and `percent` reach its alt text from the layout, as `_ids` reads `Placed` | SK1's sandbox (two fields added to `Placed` and `PlacedCompare`), the census tests run there and on the tree; `dataclasses.fields` counted | **FAILED** (re-run by RV) — "3 failed in 1.42s" on the sandbox, "3 passed in 0.59s" on the tree; `Placed` 35 fields, `PlacedCompare` 53, neither carries them. The export actions hand the painters the facts from the documents (B5); the three tests join B5's gate |
| 29 | (G23, SK1-02) the slack notes are the page's only, and a round trip is still equal | r1 over 730 tables of 29 files; blind spot 6; r7, the reader's notes | **FAILED** — r1 finds no note, but blind spot 6 (a path across a summary task) has one the record lost; r7: 3 of 29 files carry reader notes. Notes become (kind, count) pairs, carried (B1, B2, B4); the reader's notes stay the page's |
| 30 | (B5, SK1-03) the painter can write the Title marker | `_record` (`web/onepager_actions.py:720-735`) and `_settings_descr` (`reports/pptx.py:858-861`) read | **FAILED** — the settings are `_record`'s; the painter serialises what it is handed. The marker moves to B4; B5 tests it through the deck |
| 31 | (SK1-04) G35's carrier grep guards every later writer | the briefs' gates read | **FAILED** — B6, B9 and B11 write into carriers and ran no grep. Added to their gates |
| 32 | (G27, SK1-05) the released readers restore a record-less 2.5 deck "without a word" | r8 re-run under Python 3.10 with `-I` on 2.2.1 and 2.4.0 (archives' checksums verified) | **FAILED** — a generic sentence; a one-day task → a diamond, an earlier-starting milestone → a bar; names kept unless most read as dates. G27 corrected; B5's table gains two rows, on real exports |
| 33 | (G28, SK1-06) the main Gantt and two path views are the product's account of a milestone | `app.js`, `sra_grid.js`, `path.js`, `driving_path.js` read | **INCOMPLETE** — five views: three at the START (main Gantt, trace timeline, SRA grid), two at the FINISH. G28 corrected; on screen UNVERIFIED |
| 34 | (G35, SK1-07) duration extras at 2 dp beside the product's 1 dp need no Law-2 word | both roundings computed | **FAILED** — 1.88 / 1.9, 1.04 / 1.0, 6.25 / 6.2 (the product half-to-even on a float). A NAMED exception; STAGE-RULES' Law-2 line is the lead's edit |
| 35 | (G38, SK2-01) the target's name may always leave | SK2-01's probe re-run: a left-out task as the target, its sentinel name | **FAILED** against ruling 11 (exit 0: the name would leave). G49 (OPERATOR); default: the name only while the target is drawn |
| 36 | (G35, SK2-02) "left off … named in exports today, rightly" agrees with ruling 8 | ruling 8's paragraph and the left-off builders read | **FAILED** — ruling 8 asks after flagged tasks "left off" under G35's left-OUT rule: the terms crossed. G50 (OPERATOR); default: today's, with "Unique ID N" (G48) |
| 37 | (G47, SK2-03) every way out names a folder left on disk | `p_ctrl_c_leftover.py` re-run, `rmtree` a no-op | **FAILED** — the copy stays and "LODESTAR stopped." is all it says. B7: `main()` prints each folder `stop()` returns |
| 38 | (G45 b, SK2-04) the format number is "pinned as found" | the tests grepped; the sheet door probed with "4.9", "2.9", "inf", "1e400", "nan" (`rv/probes/rv_format_cell.py`, `rv_format_route.py`) | **FAILED** — no test pins it; "2.9" RESTORES as format 2 today; and the reviser's own: "inf" and "1e400" raise OverflowError past both doors into the generic 500, as in 2.2.1, 2.2.2 and 2.4.0. B4: whole numbers only, refused in `check_format` |
| 39 | (G35, SK2-05) the Title and four named properties are all a schedule's metadata that could leak | the 29 fixtures' properties counted, lengths only | **FAILED** — Author 5, Company 6, Manager 5, Category 5, the project Name 29, Title 29. Nine named; a sentinel MSPDI built in the test |
| 40 | (G36, SK2-06) "the digest is never exported" is tested | the plan's tests read; a document's default `repr` | **FAILED** — no test, and a default `repr` prints it. B1 `repr=False`; B5's census greps both digests |
| 41 | (B9, SK2-07) a mixed pair may refuse every target change | B9's task 3 read against G39 | **FAILED** — the clear was refused too, leaving a state no control could empty. A clear accepted, a set refused |
| 42 | (G46 e, SK2-08) any other OLE2 file may go to the bridge | SK2-08's probe re-run; the reviser's CompObj reader over the 29 tracked .mpp; two altered ProgIDs through MPXJ | **FAILED** — a .doc is written as `input.mpp` (9,216 bytes) and a JVM started. The allow-list HELD: 29 of 29 name `MSProject.MPP14` read through the mini-stream (a raw search: 25); MPXJ refuses `MPP15` and Word's, reads the original |
| 43 | (G46 g, SK2-09) a gate before every list-route body costs nothing | the gate as planned, against an .xlsx on one slot while the other converts | **FAILED** — the .xlsx is refused for up to 180 s: a regression on 2.4.0. Before the body only past today's cap; else after the sniff, never waiting |
| 44 | (G46 a, SK2-10) the product's UTF-16 defect has an owner | `probe_s19.py` re-run; the contract's lists read | **FAILED** — "Café" garbled, confirmed; no owner. Stage F's list, item 3a; the lead may send it now |
| 45 | (SK2-11) every reading G38-G48 is the operator's to rule | the flags' own words read | **FAILED** — G43, G44 and G47 said "the lead's". The header now marks each OPERATOR or LEAD |
| 46 | (SK2-12) STAGE-RULES names this unit | its line 1 read | **FAILED** — "LODESTAR 2.4". The lead's edit (not the reviser's file) |
| 47 | (B7, SK2-13) the output watch's thread model is settled | B7's task 2 and G31 read | **UNSTATED** — now: `communicate()` with a short timeout on the calling thread, no thread added; Windows UNVERIFIED |
| 48 | (B10, SK2-14) the memory measurements owed are complete | B10's Part 3 against G36 and G46 g | **INCOMPLETE** — nothing with four schedules at the caps, nothing for N bodies within today's cap held at once (pre-existing in 2.4.0). Added; the lead rules |

What fell, in one line each: G25's single mutant (3); "the property is enough" for G28 (8); "the reader refuses"
UTF-16 without a mark (12); G33's account of today's Quit and its red-first (13) — the contract carries each as an
amendment; and three of this plan's OWN: an identity pin it said moves and that must hold (23), a tree it took to
stand still (24), a count of S23's tests (26) — each corrected here and in the brief it reached. Nothing in this
plan builds on a row marked UNVERIFIED without saying so in the sub-stage that owns it.

What fell in the plan's attack (SK1, SK2, 2026-12-04; ruled by the reviser, RV, 21 of 21 accepted, each re-run or
re-read first — `<scratchpad>/plan/REVISION.md`): the layout as the alt text's source (28); "notes, page only" (29);
the painter as the marker's writer (30); the grep's reach (31); "without a word" (32); the product's milestone (33);
Law 2 for extras (34); the target's name always leaving (35); "left off … rightly" (36); a Ctrl+C's leftover (37);
"pinned as found", and an OverflowError the reviser found beside it (38); the metadata list (39); the digest's test
(40); a mixed pair's clear (41); any OLE2 to disk and a JVM (42); the gate's cost (43); the defect's owner (44); who
rules (45); the title (46); the thread model (47); the memory owed (48). Two operator questions are new — G49 and
G50 — and stage B builds their safe defaults meanwhile.

NOT re-verified after the tree moved: rows 2-7 and 10-11 were run at `ddecafcb`; `0c431923` changed the bridge, its
tests, comments in four other files, the count test's name and the rebuilt archive — no file those rows read — so
they are expected to stand; B0 re-runs 2-4 and 7 as its work.
