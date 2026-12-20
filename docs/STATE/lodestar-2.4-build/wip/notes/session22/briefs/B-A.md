# Brief — builder A, LODESTAR 2.8 build 3, stage 1 (items 11 and 8). Lead A190, 2026-12-20.

You are builder A. You work ONLY in the worktree `/home/user/wt/b3s1`, on the local branch `b3-stage1`. **Never push.**
Commit there as you go, small commits, with this footer:

```
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DbUKyuQTY3ViJJPAoxBH7u
```

## Running the code
- The editable install points at the MAIN checkout, not your worktree. Always run with `PYTHONPATH=/home/user/wt/b3s1/src`
  and from `/home/user/wt/b3s1`. Check that `python -c "import schedule_forensics;print(schedule_forensics.__file__)"`
  names the worktree.
- fastapi, pytest and the Python Playwright are installed. Browser tests run here; the browser is under `/opt/pw-browsers`.
  A SKIP in a browser test is a failure.
- No tool call may block longer than about 4.5 minutes. Run long pytest chunks in the background, with output to a file
  under `/home/user/wt/b3s1-logs/`, and check them.
- Keep your running notes in `docs/STATE/lodestar-2.4-build/wip/notes/session22/B-A-NOTES.md` in the worktree, and commit
  them with your work, so a successor can resume if you are cut off.

## Read first
- `docs/STATE/lodestar-2.4-build/wip/notes/session22/PLAN-A190.md`: the approved plan. Sections "QC-3" and "Decisions"
  for items 8 and 11 bind you.
- `QC3-map_doc8.md` and `QC3-map_col11.md`, in the same folder: maps with file:line citations. They are testimony
  (QC-2). Re-verify what you rely on.
- CLAUDE.md's QC-1, QC-2 and QC-3 rules bind you.

## Scope: stage 1 = items 11 and 8, model, record, exports and routes, with PLAIN FORMS in today's rail
Do NOT build item 12 (menus or title bar); builder B does that on top of your work. Put the new controls in the existing
rail, as plain no-script forms (the pattern of `lsTitleForm` / the window form), so they work and test now and can be
moved later. Do not touch `engine/` or `model/`.

### Step 0, P11, BEFORE any edit
On the pristine worktree, run the byte and digest pins:
- `tests/reports/test_record_2_2.py`
- `tests/reports/test_onepager_deck_exports.py`
- `tests/reports/test_onepager_painters.py`
- `tests/lodestar/test_lodestar_several_schedules.py`
- `tests/lodestar/test_lodestar_deck_studio.py`

Record which pass. Then, in a scratch copy only (not the worktree), add a default-valued field to `Lane` and a
default-valued key to the session, and confirm which of those tests go red by name. Write the result in your notes. This
is the witness that "no hand items and no colour choice" keeps today's bytes. Design so that default state writes NO new
key and NO new field into any export, record or layout JSON (the `ADDED_2_x` precedent in `reports/onepager.py:1690-1720`
shows how a layout field can be stripped). If that proves impossible for a field, STOP and say why.

### Item 11: swimlane colours (do this first; it is smaller)
1. **Screen = export.** The LODESTAR painter (`web/static/lodestar_slide.js:51,69-78`, `PAL = [3,1,2,5,4,6]` over 6
   `--viz-N` tokens) must paint lane colour index `c` (0-9) with the SAME colour family as `reports/pptx.py`'s
   `LANE_PALETTE[c]`.
   - Add 10 lane tokens per view in `web/static/lodestar_tokens.css`: `--lane-1` … `--lane-10`, with `-contrast` (inside
     ink) and `-done` (finished part).
   - Bright and the `@media print` block use the EXACT `LANE_PALETTE` hex, and `-done` = the existing `LANE_TONE` rule
     `(13*hue + 7*pole + 10)//20`.
   - Dark, contrast and console: a lighter shade of the same hue (your choice of method; state it). It must reach at
     least 3:1 against that view's slide ground, and at least 4.5:1 for its `-contrast` ink. Its `-done` follows the same
     rule as the existing `--viz-N-done` tokens.
   - The lead measured that the exact export hues fall under 3:1 on dark (2E5C9A 2.87, 7B3F9E 2.81, A0334F 2.84).
   - Extend `tests/web/test_onepager_bar_ink.py` (or a new LODESTAR test) to recompute every lane token per view and fail
     by name.
   - The legend chips, the Compare summary boxes, ghosts and the progress-legend glyph follow the lane token.
   - Fix the two wrong comments the maps found: `pptx.py:130-131` and `tests/lodestar/test_lodestar_page_space_browser.py:352-353`.
   - The `--viz-N` tokens stay; other things may use them.
2. **Choosing a colour.**
   - Ten named colours, in `LANE_PALETTE` order: Blue, Orange, Green, Purple, Gold, Teal, Rose, Olive, Steel, Brown. If a
     name fits a hue badly, say so in your notes and keep it.
   - Session state: `onepager_lane_colours: dict[str, int]` (or a frozen mapping), keyed by `_lane_key(name)`
     (`reports/onepager.py:1873`). It is ONE setting shared by both pages; a lane matches by name on either page.
   - A chosen colour overrides `Lane.color` and the legend chip's colour. A lane with no choice keeps
     `index % LANE_COLORS`. With no choices, the layout is byte-identical to today's.
   - Every carrier (PPTX, PDF, page) reads the colour from the layout, so no painter needs to know about choices.
   - Action `colours` (add it to `ACTIONS`, `_FORM_ROUTES` and the landing table), with a no-script form in the rail's
     "2 · Shape the slide" section: one `<select>` per lane drawn, plus a "Default colours" button that clears every
     choice. Refuse an unknown colour or lane by name, with "Nothing changed."
   - Undo and redo cover it: `lodestar_history.CONTENT`, `OnePagerSnapshot` (`web/onepager_common.py:207-238`) and the
     layout cache key (`web/onepager.py:248-256,309-317`; Compare's too).
3. **Record.**
   - **Format 6** (`reports/session_payload.py`, `FORMATS`). It is written ONLY when a choice or a hand item exists;
     otherwise the record is byte-identical to today's (1, 2, 4 or 5).
   - Carry the choices in all three carriers: the PPTX custom XML, the PDF embedded file, and the XLSX settings sheet
     (`payload_tables` / `payload_from_sheets`; the xlsx door keeps only 13 columns, `RESTORE_COLUMNS`).
   - The Title alt-text fallback either carries them or the restore sentence says by name that they were lost.
   - 2.7.0 must refuse format 6 by name. Pin it the way `tests/lodestar/test_lodestar_several_schedules.py:695-739` pins
     2.6.0 refusing format 5 (FORMATS monkeypatched to (1, 2, 4, 5), and the message as 2.7.0 prints it).
   - Update `sp.FORMATS` pins (`tests/reports/test_session_payload_uid.py:154,170-196`;
     `tests/lodestar/test_lodestar_surface_uid.py:766`). Each changed assert gets a comment saying what it was.

### Item 8: hand-added tasks and milestones (TIMELINE ONLY)
1. **Storage.** `st.onepager_manual: tuple[OnePagerItem, ...]`, held apart from the derived document and merged into the
   drawn document after EVERY derivation. That covers each writer of `st.onepager` / `onepager_parts`; list them with
   `grep -nE "\.onepager(_parts)?\s*=" src/schedule_forensics/web/*.py src/schedule_forensics/lodestar/*.py`.
   - Prove survival with a test that runs every `ACTIONS` entry plus undo and redo on a session holding one hand item,
     red-first on a version that stores it inside `st.onepager`.
   - Mark the item `manual` with a new `OnePagerItem` field, default False. It must not change any existing digest when
     False; that is P11's job.
2. **Identity.** Key `m{n}` (a namespace that `item_keys`, `name_keys` and the `s{ordinal}.` part keys can never
   produce; prove it). UID empty. File / Schedule column = "Added by hand". A hand item is never paired with a schedule
   task; Compare does not show hand items at all (Timeline only).
3. **Action `manual`** (add / remove / clear), as a no-script form in the rail, on the Timeline page only:
   - Name (≤120 characters, stripped, not empty);
   - Kind: task or milestone;
   - Start and Finish, parsed with the same `parse_date` the data date uses (a milestone takes one date; a task needs
     Finish ≥ Start);
   - Swimlane: a `<select>` of the drawn lanes plus a "New swimlane" text box (≤120 characters). A new lane lands LAST
     (first-seen order), and its name is shown whole (DESIGN-SYSTEM §7c rule 1);
   - at most 50 hand items. The 51st is refused by name; every refusal ends "Nothing changed.";
   - remove one, by key; clear all.
   - Hand items are cleared by the page's Clear, and by loading a new list into the Timeline's list slot. A new file
     replacing the list counts as a new list; re-mapping fields, or adding or removing a schedule part, does not.
4. **The mark.**
   - A hand item's shape gets a dashed outline, plus ONE legend entry: "Added by hand (dashed outline)". Use a new
     `LegendEntry.kind`, `"manual"`.
   - It is painted in all four painters: `lodestar_slide.js`, `reports/pptx.py` (`prstDash`), `reports/pdf.py` (a dash
     array) and print.
   - Session setting `onepager_manual_mark: bool`, default True, with a form toggle. Off draws hand items with no dash and
     no legend entry.
   - The setting is recorded, and in the Title alt-text settings.
   - The record ALWAYS carries the `manual` flag per hand item, whatever the setting.
   - The DATA drawer and the Excel item table always say "Added by hand" in the Schedule column.
5. **Record.**
   - Hand items go in a format-6 slot of their own (e.g. `lists["manual"]`), NOT in a schedule's positional rows (the 2.7
     positional reader refuses a blank UID and column F).
   - Restore puts them back into `st.onepager_manual` with their flag. A record with hand items and no list (all hand
     items) must work too: a Timeline that is only hand items is allowed.
   - The deck-alt-text fallback (`onepager_actions._payload_from_deck`) must carry the flag, or the restore sentence names
     the loss.
6. **Links** to and from hand items work like any other item's.

## Tests and proof (QC-1)
- Every new test must be seen RED on the pristine `src/` first. Record the red run in your notes.
- For each load-bearing guard, deliberately break the code (a mutant) and see the test go red BY NAME:
  - format 6 written when nothing is used;
  - hand item dropped by remap;
  - mark painted when off;
  - colour keyed by index instead of name;
  - 2.7 accepting format 6.
- Re-pin a byte or digest pin ONLY when your change moves it by design, and say in your notes which class of change moved
  it. The integrator re-proves every pin by a classified diff later, so a re-pin you cannot classify is a STOP.
- After any `src/` change, rebuild the pyz with `python tools/lodestar/build_lodestar.py`; `--check` must say current. A
  new module or static file is NOT allowed; it would move the 61-member pin. Extend existing files.
- Statics before each commit: `ruff check .`, `ruff format --check .`, `python -m mypy src/`, `bandit -q -r src`, and
  `node --check` on EACH changed js file. Also run `tests/web/test_monolith_split_contract.py` after any `src/.../web`
  edit.
- Before you finish, run in the background, in chunks of at most 2 in parallel: `tests/lodestar`, `tests/reports` and
  `tests/web/test_onepager*`. Known environment reds you may leave: `pdfdetach` ×2,
  `test_onepager_caption_browser[3, 40]`, and `test_mutation_schedule_forms_left_to_navigate_are_counted` (a timeout
  under load; re-run it alone). Everything else must pass.
- POLARIS² shares `reports/` and `web/onepager*.py`. Its behaviour must not change except where your change is shared by
  design. List every POLARIS² change in your notes.

## STOP, not RECORD
If a change would move behaviour beyond these decisions, or a decision proves wrong or impossible, do not decide it
yourself. Stop work on that point, write it down, and return it in `lead_ruling_needed`.

## Your return (structured)
- `branch_head`: the sha of your last commit on b3-stage1.
- `summary`: what you built, by item.
- `red_first`: each new test and how it was seen red.
- `mutants`: each mutant and the tests that went red by name.
- `repins`: each pin you changed, old → new, with its class.
- `polaris_changes`.
- `suite`: per chunk, passed / failed / skipped counts, and each failure named.
- `unverified`: anything you could not check.
- `lead_ruling_needed`: EXACTLY the empty string `""` when nothing needs the lead. ANY other text, including "none" or
  "None needed", stops the build for a ruling. So write "" unless you truly need a ruling.
