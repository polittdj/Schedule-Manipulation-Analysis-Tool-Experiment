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


---

# Builder B2 — points 5-7, the browser re-points, render-verify, the five mutants, the suite

Took over at `4c8944d6` (B1's head). Same worktree, branch, rules. Scratch:
`/tmp/claude-0/s/723526838867/scratchpad/b3s2/` (probes, mutants: `mut5/run.py`, `mutate.sh`).

## Point 5 — the tour (red first)
- New `test_lodestar_menus_browser.py::test_the_tour_lands_every_step_on_its_control_and_puts_back_what_it_opened`
  (Timeline and Compare, example loaded, Help ▸ Tour): each of the 7 steps' spotlight holds its own
  visible control and is not "is-missing"; each step holds open exactly the ONE pane or menu that
  holds its control (typed: drop → lsPaneOpen, title → lsPaneTitle, datadate → none, window →
  lsPaneWindow, links → lsPaneLinks, export → lsMenuFile, marking → none); Finish leaves nothing open.
- RED on 4c8944d6: drop/title/window/links "missing" (`b3s2-logs/red_tour_b1head.txt`); and the
  export step, measured, PASSED the first cut only because `getClientRects()` of a control in a
  CLOSED `<details>` is non-empty in Chromium (its content is content-visibility hidden, the boxes
  stay) — the strengthened test (which host is open) caught it. The tour and the test now judge
  visibility with `checkVisibility()`.
- Built: `tourReveal` (open the closest pane — `markPane` only, not a dialog with focus — or the
  menu) and `tourShut` (put it back) in `lodestar_studio.js`; Esc ends the tour FIRST (it may hold a
  menu open); a click inside `#lsTour` does not close menus; the entry's delayed close spares the
  tour's menu. Step count unchanged (7); TOUR text unchanged.

## Point 6 — "1 items" → "1 item": STOPPED (lead ruling needed)
- The line is `onepager_common.timeline_source` — the SOURCE LINE every exported slide and PDF page
  carries, shared with Polaris².
- Probe (scratch copy of src with the plural bent to the count; `b3s2-logs/item6_probe.log`): **8
  red** — 6 in `tests/web/test_onepager_source.py` (the R-42 "frozen words" holds: "1 items" /
  "1 rows" typed BY NAME as the words "the exports have always written … not ours to make
  grammatical. A site that says '1 item' is red"; incl. the strings handed to
  `render_onepager_deck_pptx` / `_pdf` on Polaris² and LODESTAR) and 2 in
  `test_lodestar_progress_page.py` (ONE item).
- So the fix moves EXPORT bytes (one-item lists) and overturns ruling R-42's pins — the brief's
  own STOP condition. Not built; returned in `lead_ruling_needed`. Also seen, not in the brief:
  Compare's "1 rows" (same function, same R-42 pin) and `reports/onepager.size_notes`' "1 items in
  1 rows" (reports/ is out of bounds).

## Point 7 — docs
- `docs/DESIGN-SYSTEM.md` §7c: the frame paragraph now describes the menu bar, the panes, the
  stacking, print, the required-only side panel and where the keyboard goes; the compliance-chrome
  sentences kept verbatim.
- `docs/USER-GUIDE.md`: the LODESTAR studio passage (was "a side panel with the list, the shape, the
  links and the exports").
- `lodestar/README.md`: "Working in the studio" gains the menu bar and the side panel; the session
  log, Tour, exports, Print, Restore, Risks, Date window, Logic links and Driving slack passages name
  their menu; the no-script paragraph says how menus and panes work without the script. NOT the
  "What changed in 2.8.0", NOT VERSION.

## Product defects found by the re-points (each red first, then fixed — item 12's own)
1. **The keyboard fell to the BODY** when a choice satisfied a REQUIRED card (it moved from the
   side panel into the shut Data ▸ Excel columns pane). Measured (probe_kbd.py): BODY. Fix
   `landFocus` (apply): the side panel's next required control, else the head of the menu whose
   entry opens the card's pane. Test `test_the_keyboard_follows_a_card_that_leaves_the_side_panel`
   (red on 4c8944d6: BODY ×2).
2. **A pane re-opened only AFTER the swap had tried to put the keyboard back into it**, so a
   control in an open pane lost the keyboard on every swap of its own form (B1's dialog test had
   re-focused by hand). Fix: `swap()` re-opens the pane (keepPane) before restoring focus. Witness:
   `test_the_keyboard_alone_runs_the_card_and_the_section` (the add select in the columns pane);
   mutant (keepPane removed) red by name in it and in the dialog test.
3. **A menu opened while a pane was open dropped its entries UNDER the pane** (a click timed out:
   "intercepts pointer events"). Fix: `.ls-menu-list{z-index:2}` over `.ls-panes{z-index:1}`. Test
   `test_a_menu_opened_over_an_open_pane_draws_its_entries_on_top` (red under the old stacking).
   Consequence with scripting off: a menu left open after choosing a pane entry lies over the pane
   until its name is clicked again (no script closes it) — recorded, not changed.

## The browser re-points (B1's 132 reds, 47 tests)
- Helper `tests/lodestar/lodestar_menus_kit.py` (a test helper, not a product module): `reveal`
  opens the menu / pane holding a selector BY CLICKS (summary, then entry; scripting on or off),
  after the studio's answers have landed (`settle`; `settle=False` while a test HOLDS a call in
  flight — the wait would outlast the hold: measured, two mapping calls instead of one); `pane`;
  `close_panes` (one Esc per open thing, never a spare: a spare Esc clears a half-picked link).
- Every re-point carries a `PAGE RE-HOMED (item 12)` comment naming what it was. None weakened:
  - `test_mutation_a_frame_left_in_the_print_flow_prints_two_sheets` lost its teeth (the shorter
    page now fits one sheet under the mutant: measured 1/1 at 900 and 700 px). Re-measured in a long
    page (DATA open): the as-built held to ONE sheet Letter AND A4 first (a NEW control), then the
    mutant ≥ 2 (measured 2).
  - The contrast sweep GAINS an open File menu and the panes lsPaneLog / lsPaneLinks / lsPaneColours
    in every view; the pre-fix-ink mutant opens the Session log pane (its `.ls-count`).
  - `H_CENSUS` re-measured (both trees by the same census: stage 1 reads the old pins exactly): no
    id gone, none doubled; +18 / +17 ids = lsBar, six menus, the panes. 720→784, 975→1027 elements.
  - `NO_SCRIPT_LINE` → "… The downloads in the File menu are complete without it."
  - The form reader (scripting off) now shows each button's pane by its fragment / its menu
    opened before the press: EVERY one of the 31 states judges MORE presses than stage 1 (e.g.
    t-empty 11→16, c-six-extras 29→32), 0 disagreements (`b3s2-logs/judged_stage1.json`,
    `judged_b.json`).
  - The print page-only walk runs with no pane and with EACH pane shown, screen and print.
  - The keyboard-only schedule test now takes the keyboard's real way to a pane (Tab to the Data
    menu's head, Enter, Home/ArrowDown to the entry, Enter); its "inside the card" asserts re-pointed
    where the card moves (next required card; the open columns pane).

## Render-verify, tier 2 (pinned, `test_lodestar_menus_browser.py`, all four views)
- `test_render_the_slide_takes_the_width_the_side_panel_left` (control: the empty page's panel is
  there, main ends ≥ 300 px before the work area; then main == work area, slide box > vw − 320).
- `test_render_an_open_menu_or_pane_never_hides_a_marking_bar_and_a_pane_is_in_view` (each menu,
  each pane: both marking bars on top at 5 points; every pane inside 1440×900).
- `test_render_print_hides_the_bar_and_keeps_both_marking_bars` (menu + pane open, print: bar no box).
- `test_render_with_scripting_off_a_landed_pane_is_in_view_under_both_marking_bars`.
- Screenshots (deviceScaleFactor 1): `/home/user/wt/b3s2-logs/shots/` (19 files; script
  `scratchpad/b3s2/shots.py`). Seen by eye: the File menu (bright), the Logic links pane (dark), the
  no-script Date window pane by fragment, print with a pane and a menu open (no bar, two strips).

## The brief's five mutants (red BY NAME)
Each on a scratch COPY of src (`scratchpad/b3s2/mut5/run.py`; the worktree never mutated), run
against ONE population: `test_lodestar_menus.py`, `test_lodestar_menus_browser.py`,
`test_lodestar_studio_api.py`, `test_lodestar_page_hygiene.py`, `test_lodestar_page_hygiene_browser.py`,
`test_lodestar_server.py`, `test_lodestar_schedule_page.py` (886 tests). CONTROL (no mutation, same
copy mechanism): 2 red — `test_lodestar_server.py::test_a_mpp_whose_xml_passes_the_cap_is_refused_by_name`
and `::test_a_real_mpp_through_the_real_route_is_an_unmapped_schedule_of_2126_tasks` (an artefact of
src living outside the repo: the converter beside it is not found) — so those two are discounted
below. Logs `b3s2-logs/mut5_<name>.log`.
| Mutant | Made as | Red by name (beyond the control's 2) |
|---|---|---|
| a menu entry dropped | Edit ▸ "Logic links…" removed | 15: `test_each_menu_holds_its_entries_and_none_that_does_not_apply` (2), `test_each_pane_entry_names_a_pane_under_the_bar_that_holds_its_controls` (2), `test_with_scripting_on_the_keyboard_opens_a_menu_and_walks_it[compare]`, the render menu/pane test (8), the render print test (2) |
| a pane that does not open by fragment | CSS `:target` / `:has(:target)` dropped | 13: `test_an_empty_side_panel_is_hidden_and_the_bar_is_not_printed`, `test_with_scripting_off_each_pane_shows_by_its_fragment_and_only_then` (2), `test_with_scripting_off_a_menu_opens_by_a_click_and_its_entry_opens_the_pane` (2), `test_render_with_scripting_off_a_landed_pane_is_in_view_under_both_marking_bars` (8) |
| the marking switch moved into a menu | header form `hidden` + a /marking form in File | 6: `test_each_menu_holds_its_entries…` (4), the tour (2). **B1's `test_the_marking_switch_stays_in_the_header_out_of_every_menu` SURVIVED** → strengthened (one /marking form, in the header, nothing of it hidden): now red ×6 on the same mutant. (B1's literal move — the form INTO a menu — was already red.) |
| a pane's form nested in another form | the Title pane's form inside a `<form action=/quit>` | 20 failed + 374 errors: `test_the_marking_switch_stays_in_the_header_out_of_every_menu` (4, its nested-forms line), the dialog test (2), the tour (2), `test_lodestar_page_hygiene` (3), `test_lodestar_schedule_page` (9 failed; its state fixtures ERROR ×374 — the form reader refuses the page) |
| the required-field rule inverted | the side panel empty while required, the example once satisfied | 82: `test_the_side_panel_holds_only_required_fields` (12), `test_every_id_of_the_old_header_and_rail_survives_once` (5), `test_every_landing_fragment…` (2), `test_render_the_slide_takes_the_width_the_side_panel_left` (8), `test_the_keyboard_follows_a_card_that_leaves_the_side_panel` (2), hygiene (7 browser, 2 not), `test_lodestar_schedule_page` (39), `test_lodestar_server` (4), `test_lodestar_studio_api::test_with_scripting_off_the_pages_own_forms_do_the_whole_job` |
Also proven: keepPane-before-focus, landFocus and tourReveal removed → red by name (above); the
menu-over-pane stacking removed → red by name.

### Teeth of the render-verify tests (geometry mutants, same scratch mechanism, menus tests only)
- print rule `.ls-bar{display:none}` removed → red: `test_render_print_hides_the_bar_and_keeps_both_marking_bars` ×2,
  `test_lodestar_menus.py::test_an_empty_side_panel_is_hidden_and_the_bar_is_not_printed`.
- a pane put off the right edge (`left:1100px`) → red: the scripting-on render test ×8 and the tour ×2;
  the NO-SCRIPT render test first SURVIVED (the landing scrolled `#lsRoot` 100 px to show the pane —
  measured) → strengthened (no box holding the pane may be scrolled) → red ×8, green as built.
- the marking bars' lift removed AND a pane raised over the top marking bar (`top:-100px`) → red by
  name in `test_render_an_open_menu_or_pane_never_hides_a_marking_bar…` (11 panes: the top bar's left
  points under the pane); the SAME raised pane WITH the lift → green (the lift is what holds LAW 1
  there). The lift alone removed, panes where they are, is an EQUIVALENT mutant at every viewport:
  a pane's `max-height: calc(100vh - 200px)` keeps it ≥ 70 px above the bottom bar and its top is
  under the menu bar.

## The full chunked suite (B2), src as of `67bc6580` (no src change after it)
Run at `c9338307` (≤ 2 chunks in parallel; logs `b3s2-logs/suite_*.log`):
- `tests/lodestar` non-browser (51 files): **2555 passed**, 0 failed, 0 skipped (17:44).
- `tests/lodestar` browser (19 files): **820 passed**, 0 failed, 0 skipped (18:43) — the known env
  red `test_mutation_schedule_forms_left_to_navigate_are_counted` passed here.
- `tests/reports`: **3697 passed, 2 failed, 1 skipped** — the 2 are the known env reds
  `test_pdf_export.py::test_pdfdetach_lists_the_attachment_and_saves_the_same_bytes` and
  `::test_the_reader_agrees_with_pdfdetach_on_the_hand_built_variants`; the skip is
  `test_onepager_date_runs.py::test_switch_off_is_the_pristine_checkout` (not a browser test).
  Export bytes did NOT move (the deck / record / painter pins are in this chunk and green).
- `tests/web/test_onepager*`: **571 passed, 15 failed** — 2 known env reds
  (`test_onepager_caption_browser[3]`, `[40]`) and 13 in `test_onepager_matching_notice.py`, which
  read LODESTAR's file cards from `regions["rail"]` — PAGE RE-HOMED (rail + bar), fixed at
  `d852d770` after the run: that file alone **18 passed**.
- After the run, the tests changed (menus files, matching notice) were re-run on the head: menus
  **99 passed**, matching notice **18 passed**. Also run: `tests/web/test_monolith_split_contract.py`
  88 passed; `test_axis_titles`, `test_bar_drill`, `test_presentation_fixes`,
  `tests/guards/test_intake_manifest.py`, `tests/test_standing_rules.py` 65 passed (3 pre-existing
  skips in test_axis_titles); `test_lodestar_pyz` + `test_lodestar_surface_uid` +
  `test_audit_20260923_doc` + `test_launch_sequence` 71 passed (16 xfail, pre-existing).
- Statics on the head: ruff (src, tests) clean — `ruff check .` still fails ONLY on the lead's
  `test-build/smoke{1,2}.py` (not this builder's); ruff format clean; mypy 196 files clean; bandit
  exit 0; `node --check lodestar_studio.js`; pyz `--check` current, 61 members.

## Polaris² changes
None. src changes are `static/lodestar_studio.js` and `.css` only (LODESTAR's). One Polaris²-dir
TEST changed: `tests/web/test_onepager_matching_notice.py` (it also reads LODESTAR's studio).

## UNVERIFIED / for the lead
- Point 6 is NOT built (lead ruling: it moves export bytes and overturns R-42's frozen words).
- Keyboard landing (when a satisfied card leaves the side panel): the next required field in the
  side panel, else the Data menu's head — a choice inside item 12, measured in Chromium only.
- Scripting off: a menu left open after choosing a pane entry lies over that pane until its name is
  clicked again (menus draw over panes; nothing but a click closes a `<details>`).
- Chromium only (headless, Linux): Firefox / Safari / Edge not tried. A closed `<details>`'s content
  keeps boxes in Chromium (content-visibility) — the script and tests use `checkVisibility()`.
- The tour on a page with a waiting schedule (no slide) still lands "missing" on the steps whose
  control is not drawn (title, window, links, export, drop) — as before item 12; the auto-tour
  never starts there.
