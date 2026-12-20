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
