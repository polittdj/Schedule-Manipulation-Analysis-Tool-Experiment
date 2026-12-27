# Brief — builder B, LODESTAR 2.8 build 3, stage 2 (item 12: the title bar and menus). Lead A190, 2026-12-20.

You are builder B. Work ONLY in the worktree `/home/user/wt/b3s2`, on the local branch `b3-stage2`. That branch starts at
the build branch's `028a859c`, which already holds stage 1 (items 11 and 8). **Never push.** Commit as you go, with this
footer:

```
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01DbUKyuQTY3ViJJPAoxBH7u
```

## Running the code
- Always run with `PYTHONPATH=/home/user/wt/b3s2/src` and from `/home/user/wt/b3s2`, because the editable install points
  at the main checkout.
- Browser tests run here, with Chromium under `/opt/pw-browsers`. A SKIP in a browser test is a failure.
- No tool call may block longer than about 4.5 minutes. Run long pytest chunks in the background, with logs under
  `/home/user/wt/b3s2-logs/`.
- Keep your running notes in `docs/STATE/lodestar-2.4-build/wip/notes/session22/B-B-NOTES.md` and commit them with your
  work, so a successor can resume.

## Read first
- `docs/STATE/lodestar-2.4-build/wip/notes/session22/PLAN-A190.md`: the QC-3 rows P8 and P9, and the decision
  "Item 12: the title bar and menus". These bind you.
- `QC3-map_ui12.md` in the same folder: the full control inventory, and every test that pins the frame and rail, with
  file:line. It is testimony; re-verify what you rely on.
- `B-A-NOTES.md`: what stage 1 added. That includes the rail sections `#lsColours` (in "2 · Shape the slide") and
  `#lsHand` / `#lsManual` / `#lsHandMark`, which you now re-home.
- `docs/DESIGN-SYSTEM.md` §7c (lines 189-390): the LODESTAR frame, the tokens rule ("a hex lives once, as a token"), and
  "every control is a plain form underneath (scripting off → the v1 routes → 303)".
- The skills `.claude/skills/ui-change/SKILL.md` and `.claude/skills/render-verify/SKILL.md`. LODESTAR's four views are
  bright, dark, contrast and console; they are not POLARIS's.
- CLAUDE.md's QC-1, QC-2 and QC-3 bind you.

## What to build (the operator: "Mirror the way Microsoft uses drop down menus and title bars … If it is not a required field then put it in a drop down menu in a title bar.")

1. **A menu bar under the frame's header:** File · Edit · View · Format · Data · Help. It is a NEW swapped region `bar`.
   `studio_state(...)["regions"]` gains `bar`, the script swaps it like `main` and `rail`, and the server renders it into
   the page. Each menu is a `<details>` (the compliance drawer's no-JS dropdown pattern, `lodestar_studio.css:147-155`)
   holding real controls.
   - No nested forms.
   - Keyboard: Enter or Space opens a menu, Esc closes it, and arrow keys move within it where the script runs.
   - Only one menu is open at a time (script).
   - A click outside closes it.
   - Focus is visible.
   - Hidden in print.
   - The menus' contents follow the plan's table:
     - **File:** Open list or schedule; Add another schedule; Load example; Restore a slide; Clear; Export PowerPoint /
       Excel / PDF; Print; Quit.
     - **Edit:** Undo; Redo; Add task or milestone; Remove items added by hand; Logic links…; Remove all links.
     - **View:** the four views; Full screen; DATA table; Change history.
     - **Format:** Title…; Date window…; Swimlane colours…; Show "added by hand" mark.
     - **Data:** Excel columns; Risks; and on Compare: Swap, Driving slack….
     - **Help:** Tour; Show me; Keyboard shortcuts; Handling & export control.
   - An entry that does not apply to the page or state (e.g. hand items on Compare, Swap on Timeline) is not shown.
2. **Panes for controls that need input.** Title, Date window, Swimlane colours, Add task or milestone (with its remove
   list and mark switch), Logic links, Excel columns, Risks, Restore a slide and Driving slack each become a pane: a
   section under the menu bar, hidden unless it is the `:target` (P8 measured that this works with scripting off). The
   script shows it as a dialog, with Esc to close and focus returned to the menu entry.
   - The 303 landing fragments (`server.py` `_LANDING` / `_FIELDS_LANDING`: `#lsLinks`, `#lsSlack`, `#lsFields*`,
     `#lsColours`, `#lsManual`, …) must land on a pane or menu that then shows.
   - **Every existing id survives** (`lsFile`, `lsPptx`, `lsXlsx`, `lsPdf`, `lsTitle`, `lsWinFrom`, `lsFrom`, `lsTo`,
     `lsFileRisks`, `lsFileRestore`, …), because the command palette clicks them by id
     (`lodestar_studio.js:837-864`).
   - Add palette entries for the hand items and the colours.
3. **What stays on the page, always:**
   - the header (page links, the marking switch, Undo and Redo, Quit, and the view and palette as today);
   - the **Data date** control;
   - the slide, its pager and its panel toolbar.
4. **What stays on the page only while it is needed (the "required fields"):**
   - With no list: the file chooser (or PRIOR and CURRENT on Compare) and the example.
   - For a schedule whose fields are not chosen: its Swimlane and Flag card (`#lsFields*`).
   - Once those are satisfied, the side panel is gone and the slide takes the full width.
   - Everything else moves into menus and panes. The session log and the "Show me" demos go to Help / View.
5. **The tour** (7 steps, `test_lodestar_surface_uid.py:153`) is re-pointed at the menus and panes; no step may land on the
   centred "is-missing" fallback in a normal session. You may change the step count if the operator-facing text needs it:
   say so in your notes.
6. **The "1 items" grammar slip** (`web/onepager_common.py:126,130`, also in 2.7): one item reads "1 item". Fix it, red
   first.
7. **Docs**, in the same branch:
   - `docs/DESIGN-SYSTEM.md` §7c's frame description (lines 376-390) is amended for the menu bar and panes. Keep the
     compliance-chrome sentences.
   - `docs/USER-GUIDE.md` and `lodestar/README.md`: rewrite the passages that describe the rail's sections. Do NOT write
     the README's "What changed in 2.8.0", and do not touch VERSION; the lead does both at close-out.

## Hard rules
- Tokens only: no colour literal in CSS or markup (`test_lodestar_page_hygiene.py:64-70,314-325`). No new static file and
  no new module, so the pyz stays at 61 members; extend `lodestar_studio.js` / `.css` and the existing web modules. Do not
  touch `engine/`, `model/` or `reports/`; this is a page change. LAW 1: the marking switch stays visible in the header on
  every page and state, and the compliance drawer stays reachable.
- With scripting off, every control must still work as a plain POST + 303
  (`test_lodestar_studio_api.py:1007-1129` and `test_lodestar_page_hygiene_browser.py:142-170`). Keep those tests; adapt
  only their locators, each with a comment saying what it was.
- Pins that will move (by design, class "PAGE RE-HOMED"): the frame order (`test_lodestar_server.py:332-404`), `BOXES` /
  `SCRIPT_ONLY` (exactly-once rules), `H_CENSUS`, the studio-state digests (`H_DIGESTS`, `BASE_ONE_FILE` "state"), the
  tour tests, and the rail locators.
  - **Do NOT weaken any assertion.** Re-point it, re-measure the value, and leave a comment with the old value.
  - **EXPORT bytes must NOT move** (pptx / pdf / xlsx / record): this is a page change. If an export digest moves, STOP.
- The `ls-js-only` / `data-ls-jsonly` hiding rules stay. A JS-only accelerator never replaces a form.

## Proof (QC-1)
- New behaviour gets tests that are seen RED on the stage-1 tree (`028a859c`) first. Record the red run in your notes.
  The tests to add:
  - the menu bar exists, with its six menus, on both pages;
  - each pane opens from its menu entry and with the script off by fragment;
  - Esc closes;
  - the side panel shows only required fields and is gone when they are satisfied;
  - no control is reachable twice by the same id;
  - "1 item".
- **render-verify, tier 2.** Chromium in all four views plus print plus no-script: measure (`getBoundingClientRect`) that
  the slide is wider once the side panel goes, that an open menu does not hide the marking bar, and that a pane is inside
  the viewport. Pin these as browser tests, and save screenshots (deviceScaleFactor 1) under `/home/user/wt/b3s2-logs/`.
- **Mutants**, each red BY NAME:
  - a menu entry dropped;
  - a pane that does not open by fragment;
  - the marking switch moved into a menu;
  - a pane's form nested in another form;
  - the required-field rule inverted.
- After any `src/` change: rebuild the pyz with `python tools/lodestar/build_lodestar.py`; `--check` must say current.
  Statics before each commit: ruff, ruff format, mypy, bandit, `node --check` on EACH changed js, and
  `tests/web/test_monolith_split_contract.py`.
- Finish by running the chunked suite in the background, at most 2 chunks in parallel: `tests/lodestar`, `tests/reports`
  and `tests/web/test_onepager*`. Known environment reds: `pdfdetach` ×2, `test_onepager_caption_browser[3, 40]`, and
  `test_mutation_schedule_forms_left_to_navigate_are_counted` (re-run it alone). Everything else must pass.

## STOP, not RECORD
If a requirement proves wrong or impossible (e.g. a pin that can only be kept by weakening it, or an export byte that
moves), stop that point and return it in `lead_ruling_needed`.

## Your return (structured)
- `branch_head`
- `summary` (per numbered point above)
- `red_first`
- `mutants`
- `repins` (old → new and class)
- `polaris_changes`
- `suite` (per chunk counts and each failure named)
- `screenshots` (paths)
- `unverified`
- `lead_ruling_needed`: EXACTLY `""` unless you need the lead. Any other text, "none" included, stops the build.
