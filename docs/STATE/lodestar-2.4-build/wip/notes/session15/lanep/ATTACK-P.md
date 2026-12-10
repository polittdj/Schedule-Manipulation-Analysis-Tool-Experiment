# ATTACK-P — the plan attacker on DESIGN-P (lane P, A181's fix round)

Attacker: lane P plan-attack subagent. Tree `wt/OP` (`c664873d`) READ-ONLY, untouched. Everything I wrote is under
`lanep/probes/A/`: my OWN dialog driver (`dlg/cdpA.py`, `dlg/printA.py`, `dlg/xtestA.py`), my reader (`dlg/readA.py`,
`dlg/post.py`, `dlg/summ.py`), the batteries (`dlg/run_pol.py`, `dlg/run_ls.py`, `dlg/matrix.py`, `dlg/chain*.sh`,
`dlg/go.sh`), the prototype as a scratch COPY of the tree (`tree/`, made by `make_proto.py`; its archive rebuilt in the
copy), four isolation archives (`var/today|vh|guard|proto`), the translate probe (`xlate/`). Every number below was
printed by a command I ran; what I did not run is marked UNVERIFIED.

## 0. Method — independent of the designer's

- Full Chromium `/opt/pw-browsers/chromium-1243/chrome-linux64/chrome` (158.0.8127.88), headed under
  `xvfb-run -a -s "-screen 0 1500x1000x24"`, `--no-sandbox`, Playwright `executable_path`. The page calls `window.print()`
  (or the studio's own Print button `#lsPrint`, or a real X Ctrl+P with scripting off); the dialog is the CDP target
  `chrome://print/` (attached with `Target.attachToTarget`, flatten false).
- **The dialog is driven through its OWN controls, not its model** (the designer used `setSetting`): each `<select>` in
  the sidebar's shadow trees (`print-preview-media-size-settings > print-preview-settings-select > select`,
  `print-preview-margins-settings > select`, `print-preview-scaling-settings > select` + its number `input`) is given a
  value and a bubbling `change` / `input` event — what a choice in the list fires. Custom margins in points have no
  select: those two runs set `customMargins` through the model (named per run). What the dialog's MODEL holds at Save
  is read back (`getSettingValue`, `createPrintTicket`) and printed with every run, so a setting is never assumed.
  Save clicked; the GTK chooser accepted by an XTEST Return (my own ctypes); the PDF read with pdftotext (text per
  sheet), pdftotext -bbox (y of the edge words), pdftoppm (strip-colour runs per sheet; edge ink), and looked at as crops.
- **Not a pointer click.** `change`-event driving is the select's own handler; a mouse click on the option was not
  exercised (UNVERIFIED that it differs).
- **A harness flake, named:** "Print preview failed." in the dialog's preview area: 8 of 106 dialog runs — on TODAY's
  archive too (2: `dlg/iso-today.log` A5 None run 4, `dlg/r-t-tour.log` Letter Default run 3) and on the prototype (6:
  `proto-k3` run 1 and `proto-rep` run 3 before the driver detected it, then `iso-proto`, `p-th-console`, `p-st-tour`,
  `p-full`). Every prototype case that flaked was re-run and held (`dlg/r-p-console.log` 3 of 3, `dlg/r-p-tour.log` 3 of 3,
  `dlg/p-full-r.log` 2 of 2, `dlg/iso-proto.log` 4 of 5). Not a design effect; the driver now reads the preview area,
  cancels and records it (a verifier re-running witness 11 must do the same, or a missing PDF reads as a result).
  Two `Runtime.evaluate` timeouts of my CDP bridge (`p-cmp` run 2, `p-full-r` run 3) likewise.
- Breadth beyond the dialog's papers: `page.pdf` in the HEADLESS SHELL (`tests/web/browser_chrome.chrome_kwargs()`),
  explicit landscape sizes for Executive / B5 / Statement / A6 (Save as PDF offers none of them), `scale` 1.00-2.00,
  `beforeprint` dispatched under print media (`dlg/matrix.py`). Its teeth: on TODAY's archive the same matrix is BAD on
  20 of 24 cases (`dlg/out-mx-today1`, printed below).

## 1. THE DIALOG MEASUREMENT, RE-RUN — do I get the designer's table?

### 1a. POLARIS `/help` (main's ADR-0565 margin boxes), `dlg/pol.log`, `dlg/out-pol/`

`timeout 900 xvfb-run … python dlg/run_pol.py dlg/out-pol '[["Letter",100,0],["Letter",100,1],["Letter",100,2],["A5",100,1],["Letter",130,1],["Letter",100,3,4],["Letter",100,3,9]]' wt/OP`

| Run (UI-driven; model at Save) | sheets | marking text per sheet (pdftotext) | edge words (bbox y, pt) | designer |
| --- | --- | --- | --- | --- |
| Letter 100 Default | **32** | 3,2,2,…,2,3 | top 11.8, bottom 764.8 on 32 of 32 | 32, all marked — SAME |
| Letter 100 **None** | **23** | 0,1,0,1,1,…,1,2 (the 1 is the cut top text) | top at **y = -3.2** on all 23; a bottom word on only 4 sheets (page content, not the marking) | 23, 2..22 no visible marking — SAME |
| Letter 100 Minimum | **24** | 3,2,…,2,3 | top -1.0, bottom 777.5 on all | 24, all (tops cut) — SAME |
| A5 100 **None** | **40** | 0,1,…,1,2 | top -3.2 on all; bottom marking on none | 40, 2..40 none — SAME |
| Letter 130 **None** | **38** | 2,1,…,1,2 | top -3.2; bottom on none | 38, 2..37 none — SAME |
| Custom 4 pt (model) **at 130 %** (sticky scale — my confound) | 39 | 2,1,…,1,2 | top -3.2; bottom on 1 sheet | designer: Custom 4 pt at 100 % fails the same way |
| Custom 9 pt (model) **at 130 %** | 40 | 3,2,…,2,3 | top -3.2, bottom 779.8 on all | designer: 9 pt at 100 % holds |

Visual check (crops of sheets 2 and 10, `dlg/out-pol/strip-compare.png`): Default shows the marking at the top and the
bottom of sheet 2; **None shows "Metric dictionary" / table text at the top and nothing at the bottom of sheets 2 and
10**; Custom 9 pt shows both. **The designer's POLARIS table reproduces by an independent driver: the margin boxes are not
visible at Margins None (LAW 1 on `main`).**

### 1b. LODESTAR today (the shipped archive, Python 3.10), K = 3 (`timeline-107`), `dlg/today-k3.log`, `dlg/iso-today.log`

| Paper, scale, margins | sheets | strips / sheet | marking text / sheet |
| --- | --- | --- | --- |
| Letter 100 Default, Letter 100 None | 3 | [2,2,2] | [2,2,2] |
| A5 100 Default, A5 100 None, A5 130 Default | **7** | [1,0,1,0,1,0,1] | [1,0,1,0,1,0,1] |
| Letter 130 None, A4 110 Default | **7** | the same | the same |

SAME as the designer's section 2 (sheets 2, 4, 6 bare). One difference: my source-line count on A5 Default is
`[0,0,0,0,0,0,1]` (designer `[0,0,1,0,1,0,1]`) — the line wraps differently at Default; immaterial to today's defect.

## 2. THE PREMISES (premise / command / printed line / verdict)

### P1 — `100vh` in Chromium print = the page area after the dialog's margins and scale (one sheet = one slide) — **SURVIVED**
- Command: `dlg/chain4.sh` (`go.sh p-k3 …`, `p-k2`, `p-k1`, `p-cmp`, `p-flip`, `p-th-*`, `p-st-*`) on MY prototype COPY's
  archive (`tree/lodestar/LODESTAR.pyz`, rebuilt from `tree/src` by `tools/lodestar/build_lodestar.py`).
- Printed (`python dlg/summ.py dlg/p-k3.log`): 12 of 12 real-dialog runs, K = 3:
  `Letter 100 Default/None/Minimum, A5 100 None, A5 150 None, A4 103 Default, A4 110 None, Letter 120 Default,
  Legal 100 None, Letter Custom 4 pt, A5 130 Custom 4 pt, A5 100 None via the studio's Print button` -> each
  `sheets 3 | mk [2,2,2] | strips [2,2,2] | src [1,1,1]`. K = 2 (`timeline-233`): A5 100 None, Letter 130 None, A4 150
  Default -> `sheets 2 | [2,2] | [2,2] | [1,1]`. K = 1 (`timeline-001`, the fixed zone): A5 150 None, Letter 100 None,
  A5 100 Default by the button -> `sheets 1 | [2] | [2] | [1]`. Compare (`compare-143`, K = 2): A5 100 None, A4 110
  None -> `sheets 2 | [2,2] | [2,2] | [1,1]`.
- Breadth, `page.pdf` (`dlg/mx-proto2.log`, `dlg/out-mx-proto1`): 7 papers (Letter, Legal, A4, A5, Executive, B5,
  Statement) x 100/103/110/120/150 % for K = 3 -> **35 of 35** `sheets 3 OK, names 168/168`; Letter/A4/A5/Executive/B5/
  Statement x 100/120/150 for K = 2, K = 1, Compare, the switched marking, three views, a 224-char file name -> **144 of
  144 OK** (every sheet: 2 marking texts, 2 strip runs, 1 source line, the other marking absent; every row name found).
- Red before green: the same matrix on TODAY's archive (`dlg/out-mx-today1`): `Letter 110: 6 sheets BAD`, `A4 103:
  6 BAD`, `A5/Executive/B5/Statement 100-120: 7 BAD`; today also LOSES row names on Statement (`166/168`) — the prototype
  never did.
- **Its bound (not in the design):** `overflow:hidden` on a `100vh` sheet clips whatever does not fit. Pushed past every
  named paper and scale — A6 (148 x 105 mm) at **200 %** with a Compare whose two file names are 230 chars each
  (`dlg/mx-proto3.log`): `BAD A6 200 sheets 2 [1, 2] names 1/146 mk [1,1]` — the slide is squeezed to nothing and the
  BOTTOM strip is cut in half (crop `dlg/out-mx-proto3/a6-1.png`: top strip whole, source line whole, "CONTROLLED
  UNCLASSIFIED" of the bottom strip only). A6 100/150 % and Statement/A5 at 200 % held with the same names. So design 4.7's
  "a long source line … never pushes the foot" is TRUE on every paper and scale in the brief and FALSE in general; the
  first sheet that breaks is far outside the brief (A6 is not offered by Save as PDF; a physical printer's 4 x 6 in card
  at 200 % would reach it: UNVERIFIED on a printer).

### P2 — margin boxes do not mark at Margins None in the real dialog — **SURVIVED** (section 1a; independent driver, same counts, crops)

### P3 — every LODESTAR print is bounded (in-flow strips reach every sheet) — **SURVIVED for every state I printed; schedule decks UNVERIFIED**
- Printed through the real dialog on the prototype: launch (`dlg/c-launch.log`: Letter None, A5 150 Default -> 1 sheet,
  2 markings, the "Nothing on this page prints" sentence), empty Timeline (`c-empty`), empty Compare (`c-ecmp`) -> 1
  sheet each, marked twice; K = 1, 2, 3, Compare (P1); the DATA drawer open (`p-st-data`), the history open
  (`p-st-history`), the tour running (`p-st-tour` flaked once, then `r-p-tour.log` 3 of 3), the four views (`p-th-*`,
  `r-p-console.log`), the switched marking (`p-flip`) -> sheets == K, 2 strips + 1 source line each. The full-screen
  slide open (`dlg/p-full-r.log`: A5 130 None 2 of 2 held, `sheets 3 | [2,2,2] | [2,2,2] | [1,1,1]`; the first try and
  one re-run were the harness flake / timeout), K = 1 with full screen open (`p-full1`: 1 sheet, 2 + 2 + 1), and the
  dialog's OTHER scalings the designer did not drive (`dlg/p-fit.log`, the scaling select set to 1 "Fit to printable
  area", 2 "Fit to paper", 3 "Actual size"): A5 fit-area None, A5 fit-paper None, Letter actual Default, A4 fit-area
  Default -> 4 of 4 `sheets 3 | mk [2,2,2] | strips [2,2,2] | src [1,1,1]`.
- Body children in every state (`STATE … body_children`): `svg` (the sprite), `#lsRoot`, `.ls-print-guard`, the JSON
  blocks, the scripts — nothing in the flow before `#lsPrintPages` (a `100vh` sheet has no slack: one in-flow pixel
  before it would push every sheet by a page).
- UNVERIFIED: a SCHEDULE's deck (an MSPDI/.mpp loaded, not a list) — not printed by me.

### P4 — a class-keyed margin box goes stale on the in-page switch — **SURVIVED (by reading; not re-printed)**
- `lodestar_studio.js:238-244` `render()` sets `bar.textContent`, `bar.style.background`, `bar.style.color` on every
  `[data-ls-mark]` and never `className`; the server's `mark_bar()` (`lodestar_shell.py:94-101`) is the only writer of the
  `cui` / `unclassified` class. Moot for the recommended design (no margin boxes), which my prototype follows.

### P5 — printguard.js's brand rule is right for LODESTAR — **SURVIVED**
- Command: `node pg_brands.js pg_served.js` (`pg_served.js` = the member `schedule_forensics/web/static/printguard.js`
  read OUT OF my prototype's archive; `pyz==src True src==main-tree True`, sha256 `0fa7544992b7d24d…`).
- Printed: 12 brand lists (Chrome 158, Chromium-for-Testing 158 as measured, Edge 131, Chromium 130, a Chrome entry
  without Chromium, no userAgentData, empty brands, brands not an array, non-numeric version, "131.0.1", lowercase
  "chromium", a throwing getter) -> `mismatches 0`; mutant `>= 0` -> `mismatches 1` (Chromium 130 lifts). In the real
  headed Chromium: `lifted: true` on every prototype page with scripting on; `lifted: false` under the simulation.
- What P5 does not cover: the rule is POLARIS's ("131 = margin boxes"); LODESTAR's prototype needs no margin boxes, so
  for LODESTAR the threshold is merely conservative. Chromium-based browsers other than Chromium 158 (Chrome/Edge
  stable, Android) printing `100vh`: UNVERIFIED (P12).

### P6 — a non-Chromium print is ONE marked sheet with the notice, following the in-page switch — **SURVIVED (simulation); real Firefox/Safari UNVERIFIED**
- `delete Navigator.prototype.userAgentData` (init script), prototype, the real dialog: the deck K = 3 A5 None and
  Letter Default (`dlg/n-k3.log`), Compare (`n-cmp`), K = 1 (`n-k1`), the empty studio (`n-empty`), launch (`n-launch`)
  -> **1 sheet each: marking 2, strips 2, notice 1, source line 0, task words 0**. Whole text of the deck's sheet:
  `CONTROLLED UNCLASSIFIED INFORMATION • CUI / This browser cannot mark every printed sheet. Print this page from
  Microsoft Edge or Google Chrome. / CONTROLLED UNCLASSIFIED INFORMATION • CUI` — nothing else.
- After the in-page switch (`n-flip`): `mk [0] umk [2] strips C/U [0] [2] notice [1]` — the guard's bars follow
  `render()` through `data-ls-mark`.

### P7 — scripting off: Ctrl+P prints the guard sheet — **SURVIVED**
- Chromium, `java_script_enabled=False`, the dialog opened by a REAL Ctrl+P (XTEST) — `dlg/s-launch.log`,
  `dlg/s-deck.log` (a K = 3 deck loaded first in a scripted context; the server keeps it, the no-script page renders its
  slide), `s-deck-U` (the session switched to Unclassified first), `s-cmp` (Compare) -> 1 sheet each, the session's
  marking twice, the notice once, no task word; `s-deck-U`: `umk [2]`, no CUI text.

### P8 — the Google meta stops Chrome's offer; `translate="no"` alone does not — **SURVIVED, now including LODESTAR's own English page**
- Why the designer's negative control could not fail: `chrome://translate-internals` in a profile with
  `intl.accept_languages = "es"` lists **"Languages not translated: en (English)"** (`xlate/internals-es.txt`) — the
  browser's own language is on the never-translate list, so no English page is ever offered (my first run reproduced
  exactly that: no offer on any variant, `xlate/grid.png`).
- Second run (`xlate/xl2.py`): the same profile with `translate_blocked_languages = ["es"]` (internals:
  "Languages not translated: es (Spanish)"), the SERVED `/onepager` HTML of the shipped archive in four variants
  (`xlate/site/*.html`: as served = `translate="no"` + the meta; meta only; attribute only; neither), headed Chromium
  158, the omnibox and the page read off the X display (`xlate/grid2.png`):

  | LODESTAR `/onepager` (English) under a Spanish browser | translate icon in the omnibox | "English / Spanish" bubble |
  | --- | --- | --- |
  | neither opt-out (negative control) | **YES** | **YES** |
  | as served (attribute + meta) | no | no |
  | meta only | no | no |
  | `translate="no"` only | **YES** | **YES** |
  | positive control: a Spanish page under an English browser | YES | YES |

  The control now FAILS where it must, so the served page's "no offer" is evidence: Chromium 158 honours the Google meta
  and ignores `translate="no"` for its offer. Edge, Chrome stable, the launch page and the stopped page through this
  probe: UNVERIFIED (both pages carry the same meta: `lodestar_launch.py:157-158`, `lodestar_shell.py:359-360`).
- Seen in passing: Chrome's "Reading mode" chip on every LODESTAR page (another browser feature over the page's text;
  where its processing runs is UNVERIFIED — a note for the lead, outside answer 4).

### P9 — the census pins move only by the guard's elements — **FELL (as a statement of WHICH pins move)**
- Non-browser LODESTAR tests on the prototype copy vs. the same 48 on `wt/OP` (`t-rerun-proto.log`: `9 failed, 39
  passed`; `t-rerun-today.log`: `48 passed`; the other 39 first-run failures were my copy lacking `00_REFERENCE_INTAKE`,
  re-run with it linked). The 9 that move under the prototype:
  1. `tests/lodestar/test_lodestar_launch.py::test_the_compliance_chrome_and_the_drawer_are_the_frames_own` (:141, :154)
     — `assert page.count(CUI_MARKING) == 2` -> **4** (the guard's own two bars carry the marking text in the HTML).
     **NOT in DESIGN-P 5.2.**
  2. `tests/lodestar/test_lodestar_page_hygiene.py::test_the_studios_stylesheet_holds_no_colour_literal_but_the_three_named`
     (:312, `COLOUR_LITERALS` :64) — the design's guard CSS "the notice black on its own white" is `#000` / `#fff`
     literals (4 new entries). **NOT in 5.2** (5.2 names only `BOXES`); DESIGN-SYSTEM §7 forbids them — use the print
     tokens (`lodestar_tokens.css` switches every view to Bright under print) or the lead rules the census.
  3. `test_lodestar_launch.py::test_every_asset_the_page_loads_is_served_from_the_package_and_nothing_remote`
     (`_LAUNCH_ASSETS` :66) — named in 5.2 (":68").
  4-7. `test_lodestar_server.py::test_every_asset_the_pages_load_is_served_and_there_is_no_ai[4 params]`
     (`_STUDIO_SCRIPTS` :477) — named.
  8. `test_lodestar_pyz.py::test_the_archive_holds_exactly_59_members…` (:590, `MEMBERS` :514) — named.
  9. `test_lodestar_pyz.py::test_ls08_a_crlf_checkout_builds_the_identical_archive` (:638) — moves with the same
     `MEMBERS` tuple (`48 == 59 - 12`); not named by name.
- Browser tests on the prototype copy (`t-b1-proto.log`, `t-b3-proto.log`): `test_lodestar_deck_browser.py`,
  `test_lodestar_launch_browser.py`, `test_lodestar_page_hygiene_browser.py` (its `BOXES` census holds — the guard is
  `display:none` on screen), `test_lodestar_frame_browser.py`, and the two R-32 source-line tests of
  `test_lodestar_progress_page.py` -> **2 failed, 103 passed**. The 2: `test_one_slide_has_no_pager_and_the_old_dom
  [/onepager]` **594 -> 599** and `[/onepager-compare]` **878 -> 883** (ids and their sha unchanged); both pass on
  `wt/OP` (`2 passed`). The design predicted +4; with its own 4.5 sentence (`.ls-guard-empty`) the guard is 5 elements.
- The R-32 source-line tests (`test_a_source_line_longer_than_one_line_of_type_is_whole_on_every_sheet[4]`,
  `test_mutation_a_source_line_cut_on_its_sheet_is_named[16]`, incl. `under-the-foot`) PASS on the prototype: the
  `under-the-foot` mutant is still named on a page-high sheet; only the docstring's "7.3 in" sentence goes false.

### P10 — `:has()` honoured in print (the empty sheet's selector) — **SURVIVED**
- `dlg/c-launch.log`, `c-empty`, `c-ecmp` (Chromium, guard lifted): 1 sheet, the marking twice, `empty [1]`, `notice
  [0]`; TODAY's launch (`dlg/t-launch.log`): `sheets 1 | mk [0] | strips [0]` — the unmarked sheet the design names.

### P11 — a real printer's Minimum behaves like a small custom margin — **UNDECIDED** (no printer). Measured instead: the
prototype holds at Custom 4 pt (Letter 100, A5 130) and at Minimum; POLARIS's margin boxes need roughly 9 pt (section 1a).

### P12 — Chrome / Edge stable behave as Chrome for Testing 158 — **UNDECIDED** (no such binary here).

### Method premise — the model's `setSetting` equals the dialog's selects — **SURVIVED for select `change` events**
- My UI-event driver reproduces the designer's counts exactly (32 / 23 / 24 / 40 / 38 sheets on POLARIS; 3 / 7 on
  LODESTAR today), and the model read back at Save shows the select's value (`marginsType`, `media`, `scaleFactor`).
  A pointer click: UNVERIFIED. The dialog's own headers/footers: the model held `headerFooter: false` in my runs
  (`at_save.hf`); the designer reported it ON — not toggled by me (UNVERIFIED which is the profile default).

## 3. THE ATTACKS THE DESIGN DID NOT LIST

(a) **Prototype printed** (section 2, P1/P3/P6/P7): Executive, B5, Statement (page.pdf), A5, Letter, A4, Legal (both);
100/103/110/120/150 % (+130, +200, Fit-to-area/paper, Actual); K = 1, 2, 3; CUI and UNCLASSIFIED (switched in the page);
the four views; Compare; the drawer, history, tour, full screen; the launch page and both empty studios. **No physical
sheet without the marking; no slide without its two strips and its source line; nothing printed twice (sheets == K and
one source line per sheet everywhere)** — inside the brief's papers and scales. Outside it, one bound found (P1): A6 at
200 % with a 2 x 230-char Compare source clips the bottom strip and the slide.

(b) **The counts E-12 held:** in Chromium, sheets == K in every run above; the pager and the headline are untouched
(no script change; `test_lodestar_deck_browser.py` pager/print tests pass). **What falls, by design:** in a guarded
browser (non-Chromium, an older Chromium, scripting off) the print is ONE sheet whatever K — E-12's "printed sheets == K"
holds only where the guard is lifted. The design implies it (witness 7) but does not NAME it as the scope of E-12's pin.
Also false in a guarded browser and not named by the design (it names only README :105-106): the studio's own sentence
`lodestar_studio.py:1949-1950` "Print makes a page for each slide" and the palette label `lodestar_studio.js:798`
"Print every slide as PDF".

(c) **Non-Chromium (simulated) and scripting off under the prototype:** ONE sheet, the session's marking first and last,
the notice once, no task word, no source line, the switched marking followed (P6, P7). Real Firefox / Safari:
UNVERIFIED.

(d) **CSP:** every prototype battery logged `securitypolicyviolation` events and console errors/warnings for the page's
life (`CSP [] CONSOLE []` in every `dlg/*.log` with scripting on): **zero**. The prototype needs only an external
`'self'` script (`/static/printguard.js`, first in the head) and inline `style=` on the guard's bars (`style-src
'unsafe-inline'`, as the frame's bars already use); no inline script, no new origin. (Chromium's own background calls
to www.google.com were refused by this machine's proxy — the browser's, not the page's.)

(e) **Pins that move** (P9): 9 non-browser + 2 browser tests, listed with path:line above; the design's 5.2 misses
`test_lodestar_launch.py:141/:154` (marking count 2 -> 4), the colour-literal census
`test_lodestar_page_hygiene.py:312` (`#000`/`#fff` — DESIGN-SYSTEM §7), and `test_lodestar_pyz.py:638` by name, and
predicts H +4 where its own markup makes +5.

(f) **POLARIS²:** the prototype changes 4 source files, all LODESTAR's (`diff -rq`: `lodestar/server.py`,
`web/lodestar_launch.py`, `web/lodestar_shell.py`, `web/static/lodestar_studio.css`; + the archive); no POLARIS module
imports them (grep: comments only in `onepager_common.py`, `reports/onepager*.py`). POLARIS's print tests run IN the copy
(`t-b2-proto.log`: `test_cui_marking_every_sheet_browser.py`, `test_print_guard_non_chromium_browser.py`,
`test_print_noprint.py`, `test_onepager_deck_browser.py`) -> **207 passed**.

(g) **Translate:** P8 above — measured, with a control that fails.

## 4. WHAT IS STILL UNVERIFIED
A physical printer (Minimum = hardware margins; 4 x 6 in cards); Executive / B5 / Statement / A6 through the DIALOG
(page.pdf only); a pointer click on the dialog's options; Chrome / Edge stable, Firefox, Safari; a SCHEDULE's deck
(MSPDI / .mpp) printed; the stopped page (unguarded by design); the translate offer in Edge and on the launch / stopped
pages; today's archive under the non-Chromium simulation (by construction it has no guard; not printed by me).

## 5. PREMISES THE DESIGN DID NOT LIST, FOUND FALSE
1. "5.2 lists every pin that moves" — FALSE: `test_lodestar_launch.py:141/:154` (marking count 2 -> 4, the guard's bars
   are in the HTML), `test_lodestar_page_hygiene.py:312` (colour-literal census), `test_lodestar_pyz.py:638` (crlf, same
   `MEMBERS`), and H moves +5 (599 / 883), not +4.
2. "The guard's notice is black on its own white" (4.3) can be written in `lodestar_studio.css` — FALSE under
   DESIGN-SYSTEM §7 and its census: literals `#000` / `#fff` fail `test_the_studios_stylesheet_holds_no_colour_literal_
   but_the_three_named`. Tokens print Bright in every view (`lodestar_tokens.css` print block) — the builder's way out,
   or a lead note on the census.
3. "A long source line never pushes the foot" (4.7) — FALSE in general (A6 200 %, two 230-char names: bottom strip cut,
   slide gone, `overflow:hidden` on a `100vh` sheet); TRUE on every paper / scale in the brief.
4. "README :105-106 is the only text that goes false" — FALSE: `lodestar_studio.py:1949-1950` ("Print makes a page for
   each slide") and `lodestar_studio.js:798` ("Print every slide as PDF") are false in a guarded browser.
5. "E-12's sheets == K" is unconditional — FALSE by the design's own guard (1 sheet where the guard holds); the pin's
   scope (guard lifted) is not named.

## 6. FOR THE LEAD
- LAW 1 on `main` (POLARIS margin boxes invisible at Margins None, A5 None, 130 % None, Custom 4 pt) is CONFIRMED by an
  independent UI-event driver (section 1a) — the designer's ruling item 1 stands on two drivers now.
- Recommended design (100vh in-flow sheets, no margin boxes, guard served from POLARIS's printguard.js) SURVIVES every
  print I made inside the brief; the five false premises above are corrections to its file / pin / text lists, plus one
  bound (A6 200 %) to rule in or out of scope.
