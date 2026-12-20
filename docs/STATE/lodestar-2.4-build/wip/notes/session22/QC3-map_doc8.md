# Item 8 map: the One-Pager document model, how swimlanes and layout are built, every export and restore path, and what a hand-added task touches (main @ 290c518, LODESTAR 2.7.0)

Nothing in the tree was changed. `build_lodestar.py --check` reports `lodestar/LODESTAR.pyz is current`, and `git status` is clean. fastapi is not installed here, so I ran my scratch probes with the committed `LODESTAR.pyz` first on `sys.path`. They are `/tmp/claude-0/s/723526838867/scratchpad/probe8.py` and `/tmp/claude-0/s/723526838867/scratchpad/probe8b.py`. Lines marked **PROBED** were executed. Lines marked **INFERRED** are my reading and were not executed. Everything else was read in the file at the cited line.

## 1. A document in memory

**`OnePagerDoc`** (`src/schedule_forensics/reports/onepager.py:625-687`, frozen dataclass):
- Core fields: `source`, `sheet`, `items: tuple[OnePagerItem,...]`, `problems`, `notes` (:654-658).
- Sheet-reading fields: `completion_notes`, `layout`, `status_column`, `layout_note` (:659-662).
- `rows` holds the rows as read, `(Excel row, cells)` (:667). The record is written from `rows`, not from `items` (see §4).
- `forced_layout`, `uid_column` (:668-669).
- Fields added for schedules: `derived` (`"schedule"`, or `""` for an Excel list), `extra_fields`, `left_out` (UID and reason), `mapping: FieldMapping`, `slack: SlackInfo` (:670-674).
- `schedule` is held but never compared, hashed or printed. `schedule_digest` and `status_date` follow (:675-678).
- `files` (:679) is set only on the merged document of a several-schedule Timeline.

**There are no swimlane objects and no per-lane data in a document.** A swimlane exists only as the `lane` string on each item.

**`OnePagerItem`** (`onepager.py:541-601`):
- Fields: `lane, name, start, finish, row, complete, key, uid, percent, shape ("task"|"milestone"|""), extras, slack_days, done_part, file`.
- Milestone rule (:596-598): an item is a milestone if `shape == "milestone"`, or if `shape` is empty and `start == finish`.
- **There is no field for "manually added" or anything like it.**

**Other structures:**
- `SlackInfo` (:604-622) is the Compare pair's driving-slack state.
- `FieldMapping(lane, include, extras)` is at `reports/schedule_read.py:411-427`. At most `MAX_EXTRAS` extras are allowed; the bound is enforced in `__post_init__`.

**Flags.** The include flag is a field of the `.mpp` that `select()` reads (`schedule_read.py:2907-2965`). The task is kept only when the stored value is true (:2939-2943). Flagged tasks that are dropped go to `left_out`, with one reason per task from `LEFT_OUT_REASONS` (`schedule_read.py:408`).

**Identity:**
- `item_keys` (`onepager.py:849-871`) keys an item by the SHA-256 of its UID when that UID is usable (`usable_uids`, :831-846).
- Otherwise `name_keys` (:888-914) keys it by swimlane plus name, adding the dates when that pair repeats.
- `keyed()` (:929-935) fills in empty keys.
- Build 2's `(file, ordinal)` identity:
  - `Part(ordinal, doc)` is at `web/lodestar_schedule.py:614-624`.
  - `part_key(ordinal, key)` returns the bare key for ordinal 1, else `s{ordinal}.{key}` (:627-631).
  - `merge()` sets `item.key = part_key(...)` and `item.file = shown name` (:684-689). The merged document holds no schedule, no rows and no digest (:693-717).
  - `assemble()` rebuilds the parts from a record (:720-746).

**Schedule to document.** `lodestar_schedule.document()` (:198-264) writes `rows` with row 1 as `HEADINGS`, then one row per task: `(lane, uid, name, ISO start, ISO finish, "")` (:219-225). It builds the items directly, not by reading those rows back (:226-241), and keys them through `keyed` (:247).

**Session state.** `LodestarState` (`lodestar/server.py:338-371`) holds `onepager`, `onepager_parts`, `onepager_prior`, `onepager_current`, titles, windows, links, `onepager_today`, `onepager_risks`, `unclassified`, `onepager_cache`, `history`.

**Undo.**
- `lodestar_history.CONTENT` (`web/lodestar_history.py:38-52`) lists the session attributes that undo and redo capture.
- `History.record` / `undo` / `redo` are at :108-139. `MAX_STEPS = 60` (:62).
- Actions replace attributes whole (:12). So hand-added rows kept inside `st.onepager` (or the parts) would undo for free (INFERRED).
- **A new attribute would have to be added in three places:**
  - `CONTENT`.
  - `OnePagerSnapshot`, which mirrors the session protocol (`web/onepager_common.py:207-238`); a test pins it to the protocol (comment at :217).
  - The layout cache keys (`web/onepager.py:248-256`, :309-317).

  If it is left out of the cache keys, the slide is served stale (INFERRED from `cached_layout`, `onepager_common.py:256-276`).

## 2. How swimlanes are derived and ordered

**Derived from a field.** `select()` takes `lane_text = display(schedule, task, lane.key)` (`schedule_read.py:2945`). A task with no value is left out with reason `lane` (:2951). For an Excel list, the swimlane is column A as parsed.

**Order.** Lanes appear in the order each lane is first seen in `doc.items`:
- Whole-deck view: `_timeline` builds `deck_of` and `deck_names` (`onepager.py:4159-4171`).
- Per-scene view: `lane_of` and `lane_names` (:4208-4248).

**Merging of names.** Lanes whose names differ only in whitespace or case merge into one band (`_lane_key` = strip whitespace + casefold, `onepager.py:1873-1874`), and a note says so (:4245-4247). Across files, the layout merges equal lane names into one band (`lodestar_schedule.py:674`).

**Order inside a lane.** Units sort by `(lane index, drawn dates, row)` (`onepager.py:4174-4177`). The packer sorts by `(drawn dates, row)` (:4319). So a hand-added item's `row` number breaks ties.

**Colour is positional, not stored.** It is `index % LANE_COLORS` (`onepager.py:1636`, :4294, :4481). The PowerPoint maps it through `LANE_PALETTE[lane.color % len]` (`reports/pptx.py:1695`).

## 3. Where layout, sizing and the date range are computed, and whether adding a row re-flows

**Entry points.**
- Single slide: `build_layout` → `_timeline` + `settle_capacity` (`onepager.py:4016-4098`).
- Deck: `build_deck` → `paginate(_timeline(...))` (:4650-4685).
- The date range is computed over the **whole list**: `lo`/`hi` of all items and risks, then `plot_window` (:4130-4135).
- Web wiring: `onepager_view` → `windowed_doc` (`web/onepager.py:147-153`; `onepager.py:4874-4887`), then `_deck_inputs` → `build_deck` (`web/onepager.py:320-353`), cached by `cached_layout` under a key that contains the whole `st.onepager` document (:309-317).

**Re-flow is automatic** once a new document replaces `st.onepager`. **PROBED:** I appended a milestone in a new lane `"Brand New Lane"` dated 2030-01-01 to a 15-item one-file Timeline:
- Lanes went from `[Cooling, Site, Power]` to `[…, 'Brand New Lane']`, with colours `[0,1,2,3]`.
- `t1` went from 2026-07-01 to 2030-02-01, and the deck rebuilt.
- The existing items' keys were unchanged.

**Things that would discard hand-added items:**
- `remap()` re-derives the document from the schedule (`lodestar_schedule.py:315-321`). **PROBED:** after remap the hand item was gone.
- `remap_parts` / `add_part` → `merge(parts)` rebuild the merged document from the parts' documents alone (:786-865, :667-717).
- `_with_state` (target and slack) uses `replace(doc, items=…)` over `doc.items` (:1387-1410), so it would keep them. But it looks up slack by `int(it.uid)` (:1409), so **a blank UID would raise ValueError** (INFERRED).
- A new schedule dropped on a slot replaces the document (`lodestar_actions.py:470-482`, `_schedule_loaded`).

INFERRED: hand-added items need to live apart from the derived document and be merged in after each derivation (and after `merge`). Otherwise every field change, part change or retarget would lose them.

## 4. Every export path, and how a record round-trips

**One record (`session_payload.build_payload`, `reports/session_payload.py:520-596`)** is embedded in all three files:
- **PPTX.** A custom XML part `customXml/item1.xml` (`reports/pptx.py:22-24`, :405, :971-975). The fallback is per-shape alt text: `LODESTAR item: {json}` with keys `lane,name,start,finish,complete,key,kind,prob,impact` + `uid/shape/percent` (`pptx.py:1694-1710`, :1054-1071). The Title alt text carries the settings (`onepager_actions._record`, `web/onepager_actions.py:1023-1069`).
- **PDF.** An EmbeddedFile (`reports/pdf.py:50-51`, :118), read back by `pdf_read.read_pdf_payload` (`reports/pdf_read.py:62`).
- **XLSX.** `payload_tables` (`session_payload.py:1110-1175`) writes these sheets:
  - `LODESTAR` (settings);
  - `List (restore)` / `List N (restore)` (rows);
  - `Schedule (restore)` (values, 12 columns, :118-127);
  - `Links (restore)`;
  - `Risks (restore)`.

  They are read back by `payload_from_sheets` (:1240-1319). **The xlsx door keeps only the first 13 columns of each sheet; cells past that are dropped silently**: `RESTORE_COLUMNS = 13` (`onepager_actions.py:135`), and `read_xlsx_numbered(max_columns)` drops cells past the cap (`reports/xlsx_read.py:314`, :329).

**Everything else carries no record.**
- The DATA drawer (`web/lodestar_studio.py:1420-1483`) shows the items, the change log and the risks only.
- The Excel item tables are `onepager_tableset` (`onepager.py:4893-4979`) and `compare_tableset`. The change log is `change_log` (`onepager_compare.py:1214-1249`), whose rows are produced by `row_changes` (:1177-1211).

**Restore.** `restore_export` (`onepager_actions.py:805-883`) → `parse_payload` / `check_format` → `restore_payload` (`session_payload.py:1453-1622`). Every refusal is checked before the session is touched (:1511-1544).
- Excel-list slots are re-parsed by `list_from_record` (:718-725).
- Schedule slots are rebuilt by position by `schedule_from_record` (:741-811):
  - `_positional` (:814-859) refuses a row with no UID (:845), a value in column F (:856-857), or a row wider than 6 cells.
  - `_values_of` (:967-1064) requires exactly one values row per drawn row, refuses a row wider than 12 cells (:996-997), and requires the row to name a row of the list (:1003-1005).

**Format versions** (`session_payload.py:82-105`):
- 1 is LODESTAR 2.1.
- 2 adds the Unique-ID column (same keys as 1).
- 3 is never read, and nothing reserves the number.
- 4 is a schedule document.
- 5 is a Timeline of several schedules: slots `list`, `list 2`…`list 6`, each with an `ordinal` (`_check_parts`, :361-381). It is written only for two or more parts (:576). A one-part Timeline stays format 4 byte for byte.
- `FORMATS = (1,2,4,5)`. Any other value is refused by name: `"the record is format N; this program reads formats 1, 2, 4 and 5"` (:313-331).

**PROBED against the 2.7 reader:**

| Change to a format-4 record | Result |
|---|---|
| Unknown list key `"manual"` | **silently accepted** |
| Unknown root key `"lanes"` | **silently accepted** |
| Extra row with a blank UID | refused: "carries no Unique ID" |
| `"manual"` written in column F | refused: "carries a value in column F" |
| A 13th cell in a values row | refused: "wider than twelve cells" |
| Hand item added to `items` but not to `doc.rows` | `build_payload` writes 16 rows but 16 values; restore refused: "names no row of its list" |

**What this means for carrying a per-row `manual` flag and per-lane data (INFERRED):**
1. A **new format number (6)** is needed. If the data is carried only in new keys, 2.7 would silently drop the hand-added rows and the lane colours. A new number makes 2.7 refuse by name, the same way 2.6 refuses format 5 (pinned at `tests/lodestar/test_lodestar_several_schedules.py:695-728`).
2. Hand rows must go into `rows` and `values`, or into a slot of their own, in step with each other. The positional reader requires a UID and a blank column F, so hand rows need their own representation: either a separate `manual` list, or a sentinel UID namespace plus a marker. A blank UID cannot pass the 2.7 positional reader.
3. Per-lane data (item 11's colours) has no home today. It would need a root-level `lanes` key, a settings-sheet series (the `_labelled_series` pattern, :1394-1409), and a new alt-text key on the Title shape.
4. A deck that lost its record: `_payload_from_deck` (`onepager_actions.py:906-1020`) rebuilds from shape alt text. The manual flag would need an alt-text key, and colours would need a Title-settings key; otherwise the restore sentence (`_from_shapes`, :716-789) must name them as lost.
5. The xlsx 13-column cap limits any new column in the restore sheets.

## 5. Existing notion of user-edited rows

**None.** I searched every LODESTAR module and the studio JS for manual/hand-entry/add-row/new-swimlane/textarea. Nothing matched except "Add an Excel column" (`web/lodestar_studio.py:2864`, :2906-2908), which is the item-10 extra-field picker (`mapping` with `add=`). It adds fields, not rows.

`ACTIONS` (`web/lodestar_actions.py:54-71`) has no add-item action.

The closest thing to hand entry is the Excel template the user types into and drops back: `TEMPLATE_HEADER` / `TEMPLATE_ROWS` / `onepager_template` (`web/onepager.py:85-105`). There is no in-app Timeline text-entry mode.

The only user-authored per-item data today is logic links (`edit_links`, `onepager_actions.py:1075-1124`).

## 6. Does Compare make sense with hand-added tasks?

**How matching works.** First by UID (`compare_onepager_docs`, `onepager_compare.py:623-700`), then by swimlane plus name. Rows that each carry their own UID never pair by name (`two_tasks`, :684-686). A blank-UID row is not protected by that rule.
- **PROBED:** a hand row added only to CURRENT reads `new`, with `uid ''`, and the change log says `["new"]`.
- **PROBED, a hazard:** I removed PRIOR task UID 14 from CURRENT and hand-added an item with the same lane and name +30 days. Compare **paired them by name** and reported `slipped`, uid `''`, "start +30 / finish +30". It should read removed + new.

**"Pushed by"** (`push_cells`, `onepager_compare.py:2866-2885`):
- Only rows with a UID are traced (:2875). A blank-UID hand row gets no entry.
- `pushes()` skips any UID that is not a task of the current schedule (`reports/schedule_push.py:365-368`).
- INFERRED: a hand row given a made-up UID that collides with a real task would make Compare pair it with that task and trace that task's predecessors. So hand UIDs must not share the schedule's UID space.

**Status of Compare with hand rows.** The Timeline and Compare documents are separate slots, so Timeline hand rows do not reach Compare (INFERRED from `onepager_compare_doc` reading only prior and current, `web/onepager_compare.py:117-132`). Whether item 8 applies to Compare at all is **UNDETERMINED from the source docs**: the request says "to the chart".

## 7. Tests that pin record bytes or format

- `tests/reports/test_session_payload_uid.py:154` pins `sp.FORMATS == (1, 2, 4, 5)`. Lines :171-196 pin the formats that are read and that 6 is refused, with the exact sentence. Line :318 pins that a later-format Excel export is refused. Line :431 pins the 2.1 bytes.
- `tests/lodestar/test_lodestar_several_schedules.py`:
  - :645 format 5 round-trips on every carrier;
  - :678 one file writes format 4 byte for byte;
  - :695-728 2.6.0's refusal sentence, derived from the released archive;
  - :742 malformed format-5 records are refused;
  - :1102 / :1112 one-file exports are byte-identical to the base tree (`BASE_ONE_FILE` digests).
- `tests/reports/test_record_2_2.py` pins the 2.2.2 and 2.4.0 records and the six exports by sha256 (:17-28, :230, :340, :491, :576).
- `tests/reports/test_session_payload_schedule.py`: :462 same bytes again; :621 row width; :799 derived vs format; :972 non-whole format number; :1307 an Excel list's record is unchanged by format 4.
- `tests/reports/test_session_payload_done_part.py:267` pins that a 13-cell values row is refused.
- `tests/reports/test_session_payload.py:165` pins deterministic bytes. `test_session_payload_bounds.py` pins the size and depth bounds.
- `tests/reports/test_onepager_deck_exports.py:270-538` (F3 digests), `tests/reports/test_onepager_painters.py:1573-1622` (deck and PDF digests), and `tests/reports/test_pptx_libreoffice_interop.py:321`, :744, :852 (the record survives LibreOffice).
- `tests/lodestar/test_lodestar_pyz.py` keeps the archive byte-identical to `src` (from CLAUDE.md; not opened here).

## Could not determine

- Whether hand rows are wanted on Compare.
- How the JS painters (`lodestar_slide.js`, `lodestar_view.js`) use `lane.color`. I did not open them.
- Whether the Excel-list (non-schedule) Timeline must also accept hand rows. If so, they would have to enter `doc.rows` and be re-parsed by `list_from_record`, and that format has no column for a marker.

## Memory

No memory notes were used. The only thing worth noting from this run: fastapi is absent in this container, so read-only LODESTAR probes run by putting `lodestar/LODESTAR.pyz` first on `sys.path`.

```json
{"lead_ruling_needed": "1) Does item 8 apply to Compare (PRIOR/CURRENT) or only to the Timeline? 2) Hand-added items need a record format 6: 2.7 silently drops unknown keys, so new keys alone would lose hand rows without any refusal. Approve the format bump. 3) Hand-added items need a UID namespace apart from the schedule's: a blank UID pairs by name in Compare (probed: it read as a false 'slipped +30') and a reused UID would collide with a real task."}
```