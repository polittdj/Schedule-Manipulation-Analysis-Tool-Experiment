**Completeness critic: LODESTAR build 3 (items 8, 11, 12) at main 290c518**

I ran nothing that changes the tree. All paths are relative to the repo root, /home/user/Schedule-Manipulation-Analysis-Tool-Experiment. There is no fastapi and no Playwright in this container, so I could not run any browser check here. Plan mode was active during this run; I stayed read-only and wrote no plan file.

## 1. Spot-checks: 15 citations opened, all held, 3 need a narrower reading

| # | Mapper's claim | Result |
|---|---|---|
| 1 | `LANE_COLORS = 10` at `reports/onepager.py:1636` | HELD |
| 2 | `PAL = [3,1,2,5,4,6]` and `laneHue = PAL[i mod 6]` at `web/static/lodestar_slide.js:51,69-78` | HELD |
| 3 | `LANE_PALETTE` with ten hues at `reports/pptx.py:132-143`; the comment "browser paints the SAME index through `--lane-N`" at `:130-131` | HELD. The comment is wrong for LODESTAR, as col11 says |
| 4 | `tests/lodestar/test_lodestar_page_space_browser.py:352` calls the six-hue order "the exporters' LANE_PALETTE's" | HELD. The comment is misleading |
| 5 | `RESTORE_COLUMNS = 13` at `web/onepager_actions.py:135`; the cap drops cells at `reports/xlsx_read.py:328-329` | HELD |
| 6 | `FORMATS = (1,2,4,5)` at `reports/session_payload.py:96-99`; pinned at `tests/reports/test_session_payload_uid.py:154`, with 6 refused by name at `:184-196` | HELD |
| 7 | `VERSION = "2.7.0"` at `web/lodestar_shell.py:34`; `STATIC_ASSETS` at `lodestar/server.py:213-235` | HELD |
| 8 | Frame order at `lodestar_shell.py:321-328` | HELD |
| 9 | `CONTENT` holds 13 attributes and has no colour or hand-item slot (`web/lodestar_history.py:38-50`); `LodestarState` at `server.py:339-372` | HELD. col11's "37-50" is off by one |
| 10 | DESIGN-SYSTEM's frame text: a 56-px header, a 320-px side panel, and "every control is a plain form underneath" (`docs/DESIGN-SYSTEM.md:376-390`) | HELD |
| 11 | `_with_state` calls `int(it.uid)` (`web/lodestar_schedule.py:1409`) | HELD, NARROWED. It is reached only when a driving-slack target is set (`:1389-1391` returns early when the target is None). So a blank UID raises only on a Compare pair that has a target, not on the Timeline |
| 12 | `parse_payload` accepts unknown keys silently (doc8, probed) | HELD for unknown root keys and unknown keys inside a list. NARROWED: an unknown list slot (for example `lists["manual"]`) is refused, "the record's list slot … is not one" (`session_payload.py:665-667`). Nobody mapped this; it is a third option beside "format bump" and "optional key" |
| 13 | The `BASE_ONE_FILE` "state" digest includes the studio rail (`tests/lodestar/test_lodestar_several_schedules.py:971-1029, 1070-1083`) | HELD. Item 9's control is stripped by name through `_without_add_control` (`:1034-1040`), so any rail change in build 3 moves all 8 state digests |
| 14 | 61 members and `BINARY_MEMBERS = 12` (`tests/lodestar/test_lodestar_pyz.py:584, 600-615`); `BOXES` and `SCRIPT_ONLY` (`tests/lodestar/test_lodestar_page_hygiene.py:43-59`); `TOUR` has 7 steps (`tests/lodestar/test_lodestar_surface_uid.py:153`) | HELD |
| 15 | The installers' MPXJ pin `163d1942…` appears twice and is absent locally; `.git/shallow` is `d942832d`; `/` redirects to `/onepager` (`server.py:701-702`); the marking form holds one submit button (`tests/lodestar/test_lodestar_frame_browser.py:537-544`); the tour's "is-missing" fallback (`lodestar_studio.js:915-924`) | HELD |

## 2. What is missing for a build-3 plan

1. **Shared code with Polaris² was not mapped.** `web/onepager.py`, `web/onepager_actions.py` and `web/onepager_common.py` import `session_payload`, `build_layout`, `build_deck` and `LANE_PALETTE` (grep). Changing `OnePagerItem`, `Lane`, `LegendEntry` or the record format also changes Polaris²'s One-Pager. ADR-0578 already sets the precedent of a "POLARIS² behaviour changes" section (`docs/adr/0578-…md:204`). Nobody listed the Polaris² tests that would move (`tests/web/test_onepager_*`).
2. **Routing tables a new action must join.** These are `ACTIONS` and `UPLOAD_KINDS` (`web/lodestar_actions.py:54-73`), `_FORM_ROUTES` (`server.py:244-268`) and `_LANDING` / `_FIELDS_LANDING` (`:271-279`). A new "add item", "lane colour" or "show the hand mark" action also needs a no-script v1 route, a fixed landing fragment, and a command-palette entry (`lodestar_studio.js:837-864`).
3. **No mapper said which `OnePagerItem` fields a hand item must fill.** The fields are `complete`, `percent`, `done_part`, `shape`, `slack_days`, `extras`, `file` and `key` (`onepager.py:541-601`). Also unmapped:
   - What `file` a hand item carries on a several-schedule Timeline. Keys there are namespaced `s{n}.` (`lodestar_schedule.py:627-631`).
   - What the Excel tables show in a hand item's UID cell: `it.uid or None` (`onepager.py:4929`). This bears on item 13.
4. **Links to hand items.** A link stores a 4-part `pred_ident` (`test_session_payload_uid.py:163`). Without a UID, a hand item is keyed by lane and name (`onepager.py:888-914`). INFERRED: renaming a hand item or moving it to another lane would break its links. Not mapped.
5. **Empty swimlanes are not possible today.** Lanes come only from items and risks (`onepager.py:4155-4172`), and a new lane always lands last (first-seen order). Nobody asked whether "create an entirely new swimlane" means an empty lane, or whether the operator wants to choose where it sits.
6. **No bound on hand items.** There is no item cap in `reports/onepager.py` (the grep for MAX_ found none). The only bounds are the record's 8 MiB (`session_payload.py:180`) and `MAX_PARTS = 6` (`:104`). How many hand items, and how long a name, is unspecified.
7. **Where the "show the hand mark" setting lives, and how it is drawn.**
   - Storage: in the Title alt-text settings (`onepager_actions.py:1023-1069`) and the `LODESTAR` settings sheet.
   - Drawing: `LegendEntry.kind` is one of `activity|milestone|today|lane` (`onepager.py:2893`). A "manually added" legend or glyph is a new kind in four painters (JS, PPTX, PDF, print).
8. **Print and accessibility of the menus.**
   - Nobody checked the `@media print` rules (`lodestar_tokens.css:641-713`, `lodestar_studio.css`) or the print guard against header menus.
   - Nobody covered keyboard, focus and Esc behaviour of the menus, nor how menus fit with the existing ⌘K palette.
   - The text in `docs/DESIGN-SYSTEM.md:376-390` describes the header's contents and the 320-px panel. It must be amended in the same PR.
9. **Docs that describe the rail.** `docs/USER-GUIDE.md` and `lodestar/README.md` mention the rail's sections (they matched a grep for the section names). Neither was inventoried for item 12's rewrite.
10. **No browser in this container.** Every `*_browser.py` test and render-verify Tier 2 can run only in CI's browser job. Every UI claim's witness therefore costs a CI round, and the plan must budget for that.
11. **Two scope conflicts for the lead.**
    - Finish variance is still listed for build 3 in `docs/STATE/HANDOFF.md:4` and `:65`. In the coordinator background the operator chose "own build after 12-24".
    - "Fable is at 100%" is ambiguous. HANDOFF.md:6 reads 100 % as spent ("its verifier waits for the reset"). Which reading holds decides the verifier's model under ADR-0564.

## 3. The riskiest assumptions, each with a check that can refute it on the pristine tree

**A1. "A hand-items attribute merged after each derivation survives every path."**
- Check: list every writer with `grep -nE "\.onepager(_parts|_prior|_current)?\s*=" src/schedule_forensics/web/*.py src/schedule_forensics/lodestar/*.py`.
- Then run a pyz-on-`sys.path` probe that runs each of the 14 `ACTIONS` (plus undo and redo) on a session holding one appended item, and asserts the item is still present.
- It must fail first on the pristine tree for `mapping` and `remap` (doc8 saw the item dropped).

**A2. "A new swimlane can be created without items."**
- Check: probe `build_layout` with a document whose items name no lane "X", and assert "X" is among `[l.name for l in lay.lanes]`.
- Expected on the pristine tree: absent. That refutes "empty lane" unless the plan adds a lane list.

**A3. "A custom colour can be keyed by lane position."**
- Check: build the layout of one document, and again with the items' order rotated. Compare each lane name's `Lane.color`.
- If the colour moves with order, a colour keyed by index jumps after a remap. Colours must then be keyed by `_lane_key(name)` (`onepager.py:1873`).

**A4. "One colour per lane already exists, so a colour picker just overrides it."**
- Check: parse the bright `--viz-N` values (`lodestar_tokens.css:254-259`) and assert `viz[PAL[c%6]] == LANE_PALETTE[c]` for c in 0..9.
- It fails for every c (col11's table), so the picker's premise must first settle what the screen and export colours are.

**A5. "A new record format refuses safely, and additive keys are lost."**
- Check: with the pyz first on `sys.path`, call `sp.parse_payload` on three variants of a format-4 record:
  - format set to 6 → expect `PayloadError` "reads formats 1, 2, 4 and 5";
  - a root key `lanes` added → expect it accepted silently;
  - a list slot `manual` added → expect "is not one".
- This settles the carrier choice before the plan picks one.

**A6. "The default state (no hand items, no colours) reproduces today's bytes."**
- Check: run `pytest tests/reports/test_record_2_2.py tests/reports/test_onepager_deck_exports.py tests/reports/test_onepager_painters.py tests/lodestar/test_lodestar_several_schedules.py -k "digest or byte or BASE or MAIN" -q` on the pristine tree.
- Then add a default-valued field to `Lane` in a scratch copy and confirm the tests go red by name. Only then trust them as the no-change witness.
- Note: the `BASE_ONE_FILE` state digest moves with any rail change regardless.

**A7. "Header menus stay correct after the script swaps regions."**
- Check: `studio_state(st, History(), "timeline", d, d)["regions"].keys() == {"main", "rail"}` (`lodestar_studio.py:3340-3344`). The header is not a region; `lodestar_studio.js:238-265` patches only the tabs, undo/redo, the marking label and history.
- A menu holding controls that depend on the session would be stale. Refute by rendering the header before and after an `/api` action and diffing it.

**A8. "`<details>` menus work without script, including a 303 fragment landing inside a closed menu."**
- UNVERIFIED here (no browser).
- Check in CI's browser job: load `<details><form id=x>` at `/#x` and assert `details.open`. Also re-run `tests/lodestar/test_lodestar_studio_api.py:1007-1129`'s rule that an `ls-js-only` ancestor counts as hidden.

**A9. "Hand items cannot corrupt Compare."**
- Check (doc8's probe made into a test): remove PRIOR's UID 14 from CURRENT, then hand-add an item with the same lane and name, 30 days later. Today `compare_onepager_docs` reports `slipped`, which is wrong. The plan needs a separate UID namespace, or a rule that hand items are never paired by name.

**A10. "Build 3 is LODESTAR-only."**
- Check: `grep -ln "session_payload\|build_layout\|LANE_PALETTE" src/schedule_forensics/web/*.py`. It returns the Polaris² `onepager.py`, `onepager_actions.py` and `onepager_common.py`.
- Run `tests/web/test_onepager_*` after any shared-model change.

## Memory

I used no memory notes and have nothing new to save.

{"lead_ruling_needed": "1) Finish variance: HANDOFF.md:4 and :65 still put it in build 3; the coordinator background records the operator's choice 'own build after 12-24'. Correct the docs or confirm. 2) 'Fable is at 100%': HANDOFF.md:6 reads 100% as spent. Confirm which reading holds before assigning the verifier's model (ADR-0564). 3) Shared reports/ changes (record format, Lane, LegendEntry) also change Polaris²'s One-Pager: the plan needs a Polaris² behaviour section (ADR-0578 §7 precedent). 4) Does 'create a new swimlane' mean an empty lane, and may the user choose where it sits? (Lanes exist only through their items and always land last.) 5) Carrier for hand items and colours: format 6, an optional root key, or a new list slot (2.7 refuses an unknown slot as 'is not one', not by a format sentence)."}