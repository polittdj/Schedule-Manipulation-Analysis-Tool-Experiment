# Builder B notes — LODESTAR 2.8 build 3, stage 2 (item 12: the title bar and menus), points 1-4

Worktree `/home/user/wt/b3s2`, branch `b3-stage2` (local, never pushed). Base `f9ae4498` (= 028a859c + the brief).
Run with `PYTHONPATH=/home/user/wt/b3s2/src` from the worktree. Logs in `/home/user/wt/b3s2-logs/`.
Scratch (probes, mutants): `/tmp/claude-0/s/723526838867/scratchpad/b3s2/`.
This builder does the brief's points 1-4 (bar region, six menus, panes, ids, palette entries, the
required-fields side panel). Points 5-7 (tour, "1 item", docs), the tier-2 render-verify browser
tests, the brief's mutants and the full suite are the NEXT builder's (see "Left for the next builder").

## Design (decided before the first edit)
- **Frame:** `#lsRoot` children: top bar, header, **`<div class=ls-bar id=lsBar>` (the swapped region
  `bar`)**, credit, work, status, bottom bar, overlays. A plain page (`lodestar_page`) carries an
  EMPTY `#lsBar` (CSS `:empty` hides it) so the frame order is one shape everywhere.
- **Region `bar`** = `<nav class=ls-menubar aria-label=Menus>` (six `<details class=ls-menu>`:
  File · Edit · View · Format · Data · Help) + the panes. `studio_state(...)["regions"]["bar"]`;
  the script swaps it like `main` and `rail`.
- **Header keeps:** brand, page tabs, palette, Undo/Redo, the view select, the MARKING switch, Quit.
  The change-history button (JS-only) moves to View; the Tour button (JS-only) moves to Help.
- **Panes:** `<div class=ls-pane id=lsPane… role=region>` holding the old section markup unchanged
  (so `#lsHand`, `#lsSlack`, the session-log section, `data-tour=…` stay as they were), with a close
  link `href="#"`. CSS: hidden; shown by `:target` or `:has(:target)` (no script), and by
  `.is-open` (script: a dialog, Esc closes, focus back to the menu entry). A pane in the swapped
  region stays open across a swap (the script re-opens `view.pane`).
- **Menu entries:** a pane entry is `<a href="#lsPane…" data-ls-pane=…>`; a direct action is a
  real form (`<form>` inside the menu, never nested); exports are the `<a download id=lsPptx…>`
  links themselves (ids kept, exactly once); Print is `#lsPrint` (moved, exactly once). View's
  Full screen / DATA table use `data-ls-cmd=full|data` (click the toolbar's own control) so the
  SCRIPT_ONLY exactly-once pins keep their counts.
- **Side panel = required fields only.** Timeline: nothing drawn → "1 · The list" (drop + example);
  a schedule whose swimlane/flag are not chosen → its card `#lsFields`; else EMPTY → hidden by
  `.ls-rail:empty`, the slide takes the width. Compare: a slot empty → "1 · The two lists" (slot
  forms + example) with any unchosen schedule card; both loaded → only unchosen cards; else empty.
  What leaves the rail goes to a pane (Open, Excel columns) — each id lives in ONE place per state.

## QC-3 — load-bearing assumptions attacked before the first edit
| # | Assumption | Check | Result |
|---|---|---|---|
| B1 | With scripting off, a fragment that targets an element INSIDE a hidden pane shows the pane (`:has(:target)`) | probe `probe_p.py` (Chromium, `java_script_enabled=False`): `#inner` → pane B visible, A not; `#t` (input in A) → A visible; no fragment → both hidden | SURVIVED |
| B2 | A fragment naming a `<details>` ITSELF opens it (for Help ▸ Handling & export control → `#complianceDrawer`) | same probe: `#drawer` → `open` stays None | FELL → the Help entry is a link that the SCRIPT opens; with scripting off it scrolls to the drawer's summary, which is in the credit strip (disclosed) |
| B3 | The palette can still `click()` ids that now sit in a closed menu or a hidden pane | probe: an `<a download>` inside a closed `<details>` → `click()` downloads; a file input inside a `display:none` pane → `click()` opens the chooser | SURVIVED |

## Red first (QC-1)
- `tests/lodestar/test_lodestar_menus.py` written before any `src/` edit and run on the stage-1 src
  (this worktree at f9ae4498 = 028a859c's src): **29 failed, 28 passed** (`b3s2-logs/red_menus_stage1.txt`).
  Every test of a NEW claim is red (the bar, the six menus, the entries, the panes, the side panel,
  the CSS rules, the palette entries). The 28 green are PRESERVATION guards, green on the old tree
  by nature: every old id survives once (12), every landing fragment is in a pane or the side
  panel (10 — on stage 1 they are all in the rail), the marking switch is in the header and no
  form is nested (6). Their teeth are mutants (below), not this run.
- `OLD_IDS` (the header's and the rail's ids per session and page) was MEASURED on the stage-1 tree
  by `scratch/measure_old_ids.py` → `b3s2-logs/old_ids_stage1.txt`, and pasted as the oracle.
- `tests/lodestar/test_lodestar_menus_browser.py` (10, Chromium; scripting off: panes by fragment,
  a menu by click; scripting on: one menu open, click outside / Esc closes, Enter + arrows, a pane
  as a dialog with Esc and the keyboard back on its entry, a pane surviving its own form's swap):
  stage-1 src (`git archive 028a859c src` in scratch `pristine/`) → **10 failed**
  (`b3s2-logs/red_menus_browser_stage1.txt`); this tree → 10 passed. One of them caught a real
  defect on the first green attempt: the `toggle` listener alone left TWO menus open after a
  second summary click (measured) — fixed by closing the others on the summary's click.

## As built (points 1-4)
1. **Menu bar = region `bar`.** `lodestar_studio.bar_region(st, model, history)`;
   `studio_state(...)["regions"]["bar"]`; `studio_page` → `frame(..., bar=…)`; the shell writes
   `<div class=ls-bar id=lsBar>` right under `<header>` (EMPTY on `lodestar_page`). JS `apply()`
   swaps `lsBar` first, then `keepPane()` re-opens the pane that was open. Header lost the
   change-history button and the Tour button (both JS-only; now View ▸ Change history and Help ▸
   Tour, same attributes, exactly once).
2. **Six menus** (`<details class=ls-menu id=lsMenuFile…>`; entries `.ls-menu-item`):
   - File: Open a list or a schedule… / Open the PRIOR and CURRENT… (→ `#lsPaneOpen`, or the side
     panel's `#lsDrop` / `#lsSlotPrior` while those are required); Add another schedule… (Timeline,
     while `_add_schedule` offers its form); Load the example list/pair (form); Restore a slide…;
     Clear / Clear both (while loaded); Export PowerPoint/Excel/PDF (`#lsPptx/#lsXlsx/#lsPdf`
     download links, slide only); Print every slide (`#lsPrint`, JS-only); Quit (form).
   - Edit: Undo, Redo (forms posting `/undo` `/redo` with `next`; disabled when nothing);
     Add a task or milestone… (Timeline); Remove the items added by hand (Timeline, while any);
     Logic links… (slide); Remove all links (slide, while any).
   - View: Dark/Bright/High contrast/Console (`data-ls-setview`, JS-only); Full screen / DATA table
     (`data-ls-cmd=full|data` click the toolbar's own controls, so SCRIPT_ONLY's exactly-once
     counts hold); Change history (`data-ls-history`); Session log… (pane).
   - Format: Title… / Date window… (slide or window); Swimlane colours… (while lanes are drawn);
     Hide/Show the "added by hand" mark (Timeline, a form).
   - Data: Excel columns… (while its pane has something); Risks…; Swap PRIOR and CURRENT
     (Compare, while loaded); Driving slack… (Compare, while the section has something).
   - Help: Tour; Show me ×5 (`data-ls-demo`); Keyboard shortcuts…; Handling & export control
     (`#complianceDrawer`, `data-ls-drawer`: the script opens it — B2).
   - Script: one menu open at a time, click outside / Esc closes (focus back on the summary),
     ↑ ↓ Home End move in a menu, ← → to the next menu; choosing an entry closes the menu.
3. **Panes** (`<div class=ls-pane id=lsPane… role=region>` + close link `href="#"`, holding the old
   section markup unchanged): lsPaneOpen, lsPaneRestore (+ the export fine print that stood under
   "4 · Take it with you"), lsPaneTitle, lsPaneWindow, lsPaneColours, lsPaneHand (Timeline; holds
   `#lsHand`), lsPaneLinks, lsPaneColumns (satisfied schedule cards; the Excel plain lines),
   lsPaneRisks, lsPaneSlack (Compare; holds `#lsSlack`), lsPaneLog (the session log section),
   lsPaneKeys (new). CSS: `.ls-pane{display:none…}` and `:target`, `:has(:target)`, `.is-open` show.
   The bar's stacking (z 30) is under the two marking bars (`.ls-root>.ls-mark-bar` z 35) and every
   overlay; panes are capped at `calc(100vh - 200px)`. Print hides `.ls-bar`.
   Palette: + "Add a task or milestone by hand", "Remove the items added by hand", "Swimlane
   colours…", "Default swimlane colours". Every palette id click still works (B3).
4. **Side panel = required only** (`rail_region`): Timeline — nothing drawn → "1 · The list" (drop +
   example); a schedule whose fields wait → "1 · The list" holding its card `#lsFields` WHOLE (its
   lane/flag form AND its own "Add an Excel column" form — the card is one element, the brief names
   it); else "" → `.ls-rail:empty{display:none}`. Compare — a slot empty → "1 · The two lists" (both
   slot forms, each waiting card after its slot, example, drop hint, template); both loaded → the
   waiting cards alone; else "". `NO_SCRIPT_SLIDE` now names "the File menu" (the rail section it
   named is gone).

## Decisions inside the brief (for the lead)
- The waiting schedule card stays WHOLE in the side panel (its "Add an Excel column" form too).
- The Help ▸ Handling entry cannot open the drawer with scripting off (B2): it scrolls to it.
- After "Remove all links" with scripting off the 303 lands on `#lsLinks`, which no longer exists
  (no link left), so no pane opens — as before item 12 (it landed on nothing then too).
- Section kickers: "3 · Logic links" → "Logic links"; "2 · Shape the slide" split into "Title",
  "Date window", "Swimlane colours"; "4 · Take it with you" is gone (File menu). "1 · The list" /
  "1 · The two lists" kept for the side panel (a pinned word).
- `_as_h`, `_as_2_6` and their constants in `test_lodestar_deck_studio.py` are no longer called
  (the H chain's rail cannot be compared); kept as the record of that chain.

## Re-pins (each class PAGE RE-HOMED; no assertion weakened — each re-pointed with the old value in a comment)
| Pin | Old → new |
|---|---|
| `test_lodestar_server.py::_frame_order_problems` (+ `_kid_name`) | want `[top bar, header, credit, work, status, bottom bar]` → `[top bar, header, bar, credit, …]` |
| `test_lodestar_schedule_page.py::_marks_everywhere` | `set(regions) == {main, rail}` → `{main, rail, bar}` |
| `test_lodestar_studio_api.py` | `lsLinkForm in regions["rail"]` → `in regions["bar"]`; the regions-are-the-page's test GAINED `regions["bar"] == _bar(served)` |
| `test_lodestar_deck_studio.py::test_a_fitting_list_is_the_old_studio_plus_three_keys` | `_digest(_as_h(state))` vs `H_DIGESTS`/`H_DIGESTS_NO_LAYOUT`/`NOTED_H_DIGEST` → `item12_split`: `ITEM12_REST` (every key + MAIN, item 12's one main word taken back by name) MEASURED on stage-1 `028a859c` and EQUAL here for all 107 (`b3s2-logs/item12_deck_stage1.txt` vs `item12_deck_b.txt`), and `ITEM12_CONTROLS` (rail + bar) measured here; the H tables stay as the population check |
| `test_lodestar_deck_studio.py::test_links_are_drawn_and_counted_over_the_deck` | `regions["rail"]` → `regions["bar"]` |
| `test_lodestar_several_schedules.py::BASE_ONE_FILE` | `state` (base tree, rail strips by name) → `state` = REST measured on stage 1 and equal here for all 8 (old values in comments) + NEW `controls`; pptx/pdf/xlsx/record UNCHANGED and green; `_without_add_control` → `item12_split` |
| `test_lodestar_several_schedules.py` (sixth schedule, add needs fields) | `regions["rail"]` → `_controls()` = rail + bar |
| `test_lodestar_hand_items.py` (3), `test_lodestar_lane_colours.py` (1) | `rail_region(` → `bar_region(` |
| `test_lodestar_progress_page.py` (3) | slack section `regions["rail"]` → `["bar"]`; `#lsRail` textContent → `#lsBar` |
| `test_lodestar_schedule_words.py` | slot info `rail` → `bar`; the accept= census reads rail + bar; `TABLE` + `_columns_timeline`, `_columns_compare`, `bar_region` ("Excel columns", the plan's Data menu word) |
| `test_lodestar_surface_uid.py` (5) | the layout options read rail + bar; slot info / file card / link picker → bar; the LibreOffice/PowerPoint corpus reads main + rail + bar |
| `test_lodestar_studio_schedule_controls.py::test_the_page_only_names_are_not_printed` | goto `/onepager-compare` + wait `#lsSlack` → goto `#lsPaneColumns` + wait it (the left-out names are in the columns pane) |

## Mutants (quick, in memory, of THIS builder's guards — the brief's named mutants are the next builder's)
`b3s2-logs/mut_quick.py` → `mut_quick.log`: entry dropped, marking switch moved into a menu, a form
nested, the required-field rule inverted, a landing on no element, an old id lost, an id used
twice — **7 of 7 red by name**. The landing mutant first died by `StopIteration`, not by name: the
test now asserts the fragment's element exists first (strengthened).

## Polaris² changes
None. `web/lodestar_studio.py`, `web/lodestar_shell.py`, `static/lodestar_studio.{js,css}` are
LODESTAR's only (Polaris² serves neither; QC3-map_ui12 §1d). No `engine/`, `model/`, `reports/`.

## Suite on this head (src as of 1e663b18; later commits are tests/notes only)
- `tests/lodestar` NON-browser (51 files, 2 chunks): **1009 passed** (`nb2_aa.log`) + **1546 passed**
  (`nb2_ab.log`), 0 failed, 0 skipped. (The first run, before the re-pins, had 43 red: `nb1_*.log`.)
- Export bytes: `tests/reports/test_record_2_2.py`, `test_onepager_deck_exports.py`,
  `test_onepager_painters.py` → **158 passed** (`export_pins.log`); BASE_ONE_FILE pptx/pdf/xlsx/record
  green. Export bytes did NOT move.
- `tests/lodestar/*_browser.py` (informational, for the next builder): **132 failed, 656 passed**
  (`browser1.log`; per-test counts `browser1_failed_summary.txt`). Sampled: every sampled red is a
  LOCATOR of a control now in a closed menu or a hidden pane (`[data-ls-tour]`, `#lsTitle`,
  `[data-ls-print]`, `#lsTargetPick`…; `page.focus("#lsTitle")` on a hidden pane leaves the focus on
  the body, so an arrow pages the deck), or a pinned no-script sentence (NO_SCRIPT_SLIDE). None
  sampled was a product defect, but they were NOT all read: UNVERIFIED until the next builder
  re-points each.
- Statics on the head: ruff (src, tests), ruff format, mypy (196 files), bandit exit 0,
  `node --check lodestar_studio.js`, `test_monolith_split_contract.py` + `test_lodestar_pyz.py` green,
  pyz `--check` current, 61 members.
- NOTE for the lead: `ruff check .` on the WHOLE tree fails on the lead's own
  `docs/STATE/lodestar-2.4-build/wip/notes/session22/test-build/smoke{1,2}.py` (committed at
  028a859c, not this builder's) — CI runs `ruff check .`.

## Left for the next builder (exactly)
1. Point 5: the TOUR — its targets `drop`, `title`, `window`, `links`, `export` now sit in the side
   panel (only while required), in panes or in the closed File menu (`data-tour=export` is on
   `#lsPptx`); re-point each step at a menu or pane (the script can open a pane: `openPane(id)`) so
   none lands on the centred "is-missing" card; Help ▸ Tour is `[data-ls-tour]` in the Help menu.
2. Point 6: "1 items" → "1 item" (`web/onepager_common.py:126,130`), red first.
3. Point 7: DESIGN-SYSTEM §7c frame text, USER-GUIDE, `lodestar/README.md` rail passages.
4. The 132 browser reds above: re-point each locator (open the menu / the pane first), each with a
   comment of what it was; `H_CENSUS` (deck_browser one-slide DOM census) re-measured; the
   hygiene browser test's "4 · Take it with you" downloads → File menu; NO_SCRIPT_SLIDE pin.
5. Tier-2 render-verify (four views + print + no-script, screenshots at deviceScaleFactor 1):
   the slide wider once the side panel goes, an open menu not hiding the marking bar, a pane
   inside the viewport — pinned as browser tests. NOT done here (no screenshots taken).
6. The brief's mutants (entry dropped, pane not opening by fragment — e.g. the `:has(:target)`
   rule removed —, marking switch in a menu, nested form, required rule inverted) red BY NAME
   against the full suites; the full chunked suite (`tests/lodestar`, `tests/reports`,
   `tests/web/test_onepager*`).
