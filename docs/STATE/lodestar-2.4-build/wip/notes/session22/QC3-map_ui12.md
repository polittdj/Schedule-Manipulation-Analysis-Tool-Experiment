# Item 12 page-shell map: LODESTAR 2.7.0 at main 290c518, read-only

**Path key.** All paths are from the repo root.

| Code | File |
|---|---|
| SH | `src/schedule_forensics/web/lodestar_shell.py` |
| ST | `src/schedule_forensics/web/lodestar_studio.py` |
| LA | `src/schedule_forensics/web/lodestar_launch.py` |
| SV | `src/schedule_forensics/lodestar/server.py` |
| JS | `src/schedule_forensics/web/static/lodestar_studio.js` |
| LJS | `.../static/lodestar_launch.js` |
| VJS | `.../static/lodestar_view.js` |
| CSS | `.../static/lodestar_studio.css` |
| TOK | `.../static/lodestar_tokens.css` |
| SEC | `src/schedule_forensics/web/security.py` |
| T/ | `tests/` |

**Evidence labels.** Unmarked means READ. INFERRED means my reasoning, not something I read. MEASURED means I rendered the pages in memory from the committed `lodestar/LODESTAR.pyz`. I first confirmed it matches src with `build_lodestar.py --check` ("is current"). `git status` was clean afterwards. No dependencies are installed here (no fastapi), so I did not import from src.

---

## 0. Item 12 as the operator wrote it
- Operator: "I don't want to have all of the options shown all at one time. Mirror the way Microsoft uses drop down menus and title bars … If it is not a required field then put it in a drop down menu in a title bar." Source: `docs/STATE/lodestar-2.4-build/wip/notes/session20/NEXT-BUILD-REQUEST.md:41-44`.
- Lead's restatement: "(DESIGN-SYSTEM.md applies; a UI stage of its own.)" Same file, `:73-74`.

---

## 1. Inventory of controls

### 1a. Frame: on both studio pages, built by `frame()` (SH:300-329)
Root `#lsRoot` children, in order (SH:321-328):
1. Top marking bar.
2. `<header>`.
3. Credit strip.
4. `.ls-work` (holds `<main id=lsMain>` and `<aside id=lsRail>`).
5. Status bar.
6. Bottom marking bar.
7. Overlays.

Then, outside the root, the print guard (SH:116-130) and the JSON blocks `lsConfig` / `lsState` (ST:3380).

Header controls (`header()`, SH:170-238):

| # | Control | id / hook | What it does | Posts to | Needs JS | Required? |
|---|---|---|---|---|---|---|
| H1 | Brand ✦ LODESTAR link | `.ls-brand` → `/launch?replay=1` | Shows the launch page again | GET | no | optional |
| H2 | Timeline / Compare page links | `a.aismat-tab[data-ls-tab]`, `aria-current=page` (SH:173-178, 189) | Switches page. JS turns this into a fetch of `/api/state` (JS:619-625, 175-185) | GET `/onepager`, `/onepager-compare` | no | navigation |
| H3 | "Run a command… ⌘K" | `.ls-cmd.ls-js-only[data-ls-palette]` (SH:191-193) | Opens the command palette | none | yes | optional |
| H4 | Undo | form → `/undo` (hidden `next`), button `#lsUndo` (SH:195-201) | Undo | POST `/undo` → 303 (SV:1062-1068) | no | optional |
| H5 | Redo | form → `/redo`, button `#lsRedo` (SH:202-209) | Redo | POST `/redo` | no | optional |
| H6 | Change history | `[data-ls-history][data-ls-jsonly]` (SH:210-212) | Shows or hides `#lsHistory` in main (ST:1193-1203; JS:607) | none | yes | optional |
| H7 | View select | `select[data-ls-view]` inside `.ls-view.ls-js-only` (SH:214-216) | Dark / Bright / High contrast / Console (SH:42-47; VJS) | none (localStorage) | yes | optional |
| H8 | Marking switch | form → `/marking`, hidden `marking=<flip>` (`data-ls-flip`) and `next`, button `#lsMarking` with title "Switch the marking of the page, PowerPoint, PDF and Excel" (SH:217-226) | CUI ↔ Unclassified | POST `/marking` (SV:1051-1061) | no | default CUI; a compliance control, so the lead should rule on it |
| H9 | Tour | `[data-ls-tour][data-ls-jsonly]` (SH:227) | Guided tour | none | yes | optional |
| H10 | Quit | form → `/quit`, `button.ls-quit` (SH:228-237) | Stops the server and shows the stopped page | POST `/quit` (SV:1042-1048) | no | optional |

Credit strip (SH:241-247):
- Author `mailto:` link (SH:146-150).
- Handling & export-control drawer, a `<details id=complianceDrawer>` (SH:141-143, from htmlkit `_DRAWER_HTML`).
- Keyboard hint, `.ls-js-only`.

Status bar (SH:250-258): air-gap chip (not a control) and a `mailto:` link.

Overlays (SH:261-290), each hidden until used:
- **Palette `#lsPalette`.** Text box `#lsPaletteQ` and list `#lsPaletteList`. The commands are built in JS (JS:837-864): load list / PRIOR / CURRENT, the two examples, go to Timeline / Compare, Export PowerPoint / Excel / PDF, load or replace risks, Restore, Print, Show all dates, use the file's status date (or the computer's date), Remove all links, Clear the risks, flip the marking, Tour, Undo, Redo, Quit, the four Views and five "Show me" entries.
- **Full screen `#lsFull`.**
- **Tour `#lsTour`.** End, Back and Next buttons.
- **Toasts `#lsToasts`.**

### 1b. Main column (`main_region`, ST:1907-1933)

**Slide state.**
- HUD (`_hud`, ST:1132-1138): read-only. Timeline cells are SWIMLANES, ACTIVITIES, MILESTONES, LOGIC LINKS, RISKS and WINDOW (ST:746-753). Compare cells are SLIPPED, PULLED IN, START MOVED, UNCHANGED, NEW and RISKS (ST:868-875).
- DATA DATE form `#lsScrub` → `{page}/today` (ST:1150-1190), carrying `data-tour=datadate`:
  - `input type=date name=today #lsToday required`
  - `input type=range #lsScrubRange` (`ls-js-only`)
  - Apply (`name=action value=apply`, `data-ls-nojs`)
  - When a date has been chosen: "File's status date" or "Computer's date" (`action=clear`)
  - Optional: if left alone the date defaults to the file's status date, otherwise the computer's date (SV:668-676; TOUR text ST:3168-3175).
- History panel `#lsHistory`, hidden (ST:1193-1203).
- Banner `#lsBanner`: a toast with Dismiss (`data-ls-dismiss data-ls-jsonly`) (ST:987-997, 1214-1218).
- Panel toolbar (ST:1339-1356):
  - help `[data-ls-explain]`, JS only
  - DATA `[data-ls-data]`, JS only
  - Excel download link `/export/xlsx/{stem}`
  - full screen `[data-ls-full]`, JS only
- Slide box `#lsSlideBox` / `#lsSlide`, plus a demo Stop button `[data-ls-demo-stop]` (ST:1358-1371).
- Pager ‹ › (`#lsPagePrev` / `#lsPageNext`): created by JS only when the deck has two or more slides (JS:307-337).
- No-script line `#lsNoScriptSlide`.
- DATA drawer `#lsData`, hidden (ST:1420-1483).
- Notices `#lsNotices`.
- Compare only:
  - `<details id=lsRules>` "How the … are matched"
  - per-swimlane summary table
  - "How to read this" text (ST:1837-1904)

**Empty state** (`_empty`, ST:1221-1269).
- Timeline: "Choose a file" `[data-ls-pick=list][data-ls-jsonly]`.
- Compare: "Choose the PRIOR list" and "Choose the CURRENT list" (`data-ls-pick`, JS only).
- "Download the template" link → `/export/xlsx/onepager-template`.
- Example form → `/onepager/example` or `/onepager-compare/example`.
- Two `<details>`: "What the Excel list holds" and "What a schedule gives".
- Demo box with Stop.

**Waiting state** (a schedule with no fields chosen): button-styled links to `#lsFields`, `#lsFieldsPrior` and `#lsFieldsCurrent`, plus one `<details>` (ST:1272-1287).

### 1c. Rail (`rail_region`, ST:3129-3143)
Section order:
1. Session log
2. "1 · The list" or "1 · The two lists"
3. Driving slack (Compare, only when a schedule is loaded)
4. Risks (optional)
5. "2 · Shape the slide" (slide or window state only)
6. "3 · Logic links" (slide state only)
7. "4 · Take it with you" (slide state only)
8. Restore a slide
9. Show me (JS only)

| Section | Control (id) | Route | REQUIRED? |
|---|---|---|---|
| Session log (ST:1947-1958) | none (an `<ol id=lsLog>`) | none | none |
| 1 · The list (ST:1971-2046) | Drop form `#lsDrop` (multipart) with: `input file #lsFile` (accept `.xlsx,.mpp,.xml`); `label[for=lsFile]` "Choose a file"; Upload (`data-ls-nojs`); `select name=layout #lsLayout` "Excel layout", one of auto / start-finish / date-status (ST:1961-1968; `web/onepager.py:113-117`); template link | POST `/onepager/upload` | **REQUIRED** (a file; the example is the alternative) |
| | Layout select | rides along with the upload | optional (defaults to `auto`) |
| | "Clear list" | POST `/onepager/clear` | optional |
| | "Load the example list" `[data-ls-example]` | POST `/onepager/example` | an alternative to a file |
| | Several schedules: one Remove per part (hidden `action=remove`, `part=N`) (ST:2084-2111) | POST `/onepager/parts` | optional |
| | "Add another schedule": `#lsDropAdd`, hidden `add=1`, `#lsFileAdd` (`.mpp,.xml`) (ST:2057-2081) | POST `/onepager/upload` | optional |
| Schedule card `<details open data-ls-keep id=lsFields>` (ST:2782-2921) | Form `#lsFieldsForm`: `select lane #lsLane` + `select include #lsInclude` (`data-ls-auto`), Apply fields `#lsApply` (`data-ls-nojs`) | POST `/onepager/mapping` (SV:261) | **REQUIRED for a schedule.** Without both choices the page draws nothing (ST:672-696) |
| | Extra-field chips: one form each, hidden `remove=<key>`, Remove `#lsRm-<hex>` | `/onepager/mapping` | optional |
| | "Add an Excel column": `select name=add #lsAdd` (`data-ls-auto`) + `#lsAddGo` | `/onepager/mapping` | optional |
| | Left-out list `<details id=lsLeftOut…>` (ST:2624-2650) | none | read-only |
| 1 · The two lists (ST:2156-2226) | Per slot: form `#lsSlotPrior` / `#lsSlotCurrent` with hidden `slot`, `#lsFilePrior` / `#lsFileCurrent`, a Choose label, Upload, `#lsLayoutPrior` / `#lsLayoutCurrent` | POST `/onepager-compare/upload` | **REQUIRED, both slots** (ST:797-817) |
| | Schedule card per slot (`#lsFieldsPrior` / `#lsFieldsCurrent`): lane and flag as above | POST `/onepager-compare/mapping` | **REQUIRED per schedule slot** |
| | "Use the PRIOR/CURRENT schedule's fields" `#lsTakeForm*` (posts the whole mapping as hidden fields) (ST:2680-2730) | `/onepager-compare/mapping` | an optional shortcut |
| | Swap prior and current | POST `/onepager-compare/swap` | optional |
| | Clear both | POST `/onepager-compare/clear` | optional |
| | Load the example pair | POST `/onepager-compare/example` | an alternative |
| Driving slack `#lsSlack` (ST:2990-3126) | Clear the target `#lsTargetClear` (`action=clear`); `#lsTargetForm` with text box `#lsTarget` and Set target; picker `#lsTargetPick` with "Use this task"; switches `#lsShowSwitch` and `#lsChangeSwitch` (hidden `show` / `change` = on or off) (ST:2944-2954) | `/onepager-compare/target`, `/onepager-compare/slack` | optional |
| Risks (optional) (ST:2426-2476) | `#lsDropRisks` with `#lsFileRisks` (`.xlsx`), Choose, Upload; risk-template link; Clear risks (`action=clear`); `<details>` help | POST `{page}/risks/upload`, `{page}/risks` | optional |
| 2 · Shape the slide (ST:2229-2286) | Title form `#lsTitleForm` with `#lsTitle` (text, maxlength 120) and Apply (`data-ls-nojs`) | POST `{page}/title` | optional (defaults to the file name, ST:3165) |
| | Window form `#lsWindowForm` with `#lsWinFrom` / `#lsWinTo` (date), Apply dates (`action=apply`), Show all dates (`action=clear`) | POST `{page}/window` | optional |
| 3 · Logic links (ST:2289-2367) | `#lsLinkForm` (hidden `action=add`): `select pred #lsFrom`, `select succ #lsTo`, radio `kind` FS/SS/FF/SF in `#lsKind`, Add logic link `#lsAddLink`; per-link remove forms in `#lsLinks`; Remove all links (`action=clear`) | POST `{page}/links` | optional |
| 4 · Take it with you (ST:2370-2411) | PowerPoint `#lsPptx`, Excel `#lsXlsx`, PDF `#lsPdf` (download links); Print `#lsPrint` (`data-ls-jsonly`) | GET `/export/{pptx,xlsx,pdf}/{stem}` (SV:989-1033) | These are the output. Getting a deliverable needs at least one (my judgment) |
| Restore a slide (ST:2503-2524) | `#lsDropRestore` with `#lsFileRestore` (`.pptx,.pdf,.xlsx`), Choose, Restore (`data-ls-nojs`) | POST `{page}/restore/upload` | optional |
| Show me (ST:2527-2533) | Five buttons `[data-ls-demo]` (ST:184-190); the whole section is `data-ls-jsonly` | `/api/preview` only | optional |

Interactions that are not form controls (JS):
- Click an item on the slide, then another, to pick predecessor and successor; or drag one onto the other (JS:396-459).
- Dropping a file anywhere on the Timeline loads it (JS:577-592).
- Keyboard: Ctrl/⌘+K, ⌘Z, ⇧⌘Z or ⌘Y, ← and → to change slide, Esc (JS:692-720).

**MEASURED control counts per page.**

| State, page | `<form>` | `<button>` | `<select>` | `<details>` | file inputs | Marked JS-only |
|---|---|---|---|---|---|---|
| Empty, Timeline | 9 | 22 | 2 | 4 | 3 | 4 |
| Empty, Compare | 12 | 26 | 3 | 5 | 4 | 5 |
| Example list, Timeline | 13 | 30 | 4 | 2 | 3 | 9 |
| Example pair, Compare | 15 | 32 | 5 | 3 | 4 | 9 |

The example-list Timeline also has 3 date inputs, 1 range, 4 radios, 2 text boxes and 11 links.

### 1d. Launch page (`lodestar_launch_html`, LA:122-239)
- **Not on the One-Pager path.** `/` redirects to `/onepager` (SV:701-702). The launch page is reached through `/launch` or the brand link.
- No `<form>` at all.

| Control | id | What it does | Notes |
|---|---|---|---|
| Hero dots | `button[data-ls-hero]` inside `.ls-js-only` (LA:155-159, 205) | Picks a hero story | JS only |
| Take a star fix | `#lsStarFix` (`ls-js-only`) (LA:215) | Runs the 6-stage transit, then opens `#lsWelcome` (LJS:59-77) | JS only |
| Skip to the studio | `#lsSkip` → `/onepager` (LA:216) | Goes to the studio | plain link |
| "Go straight to the studio next time" | checkbox `#lsNever` (`ls-js-only`) (LA:218) | Saves localStorage `sf-boot-skip` (LJS:12, 19-22, 78-82) | JS only |
| Quick links | `.ls-quick` → `/onepager`, `/onepager-compare` (LA:83-98, 114-119) | Opens either page | inside the welcome panel |
| Open the studio | `#lsEnter` (LA:212) | Opens the studio | inside the welcome panel |
| Compliance drawer | `<details>` (LA:191) | Handling and export-control text | |
| Credit | `mailto:` link, twice (LA:192, 234) | | |
| Escape key | (LJS:83-85) | Goes to the studio | |

The page also shows read-only tiles: lists aboard, data date, sequence (LA:219-223).

### 1e. What is REQUIRED to make a One-Pager
- **Timeline:** one file (an Excel list, or a `.mpp` / `.xml`; the example also works). For a schedule, also the swimlane field and the include flag (plus the Apply button when scripting is off).
- **Compare:** a PRIOR file and a CURRENT file, and for each schedule its lane and flag.
- **To take it away:** an export or Print.
- **Everything else is optional**, because it has a default:
  - layout = `auto`
  - title = the file's name
  - data date = the status date, otherwise the computer's date
  - window = all dates
  - marking = CUI (SV:370)
- INFERRED: whether the marking switch may leave the header is a compliance ruling for the lead. It is listed by name in the frame's required contents at `docs/DESIGN-SYSTEM.md:376-381`, and the tour steps to it (ST:3194-3200).

Polaris² One-Pager pages, which are out of LODESTAR:
- The form bodies `_onepager_body` (`web/onepager.py:817`) and `_onepager_compare_body` (`web/onepager_compare.py:906`) are served only by Polaris²'s `app.py:4329` and `:4416`.
- LODESTAR imports only constants and helpers from them (ST:123-175).
- `static/onepager*.js` is not in LODESTAR's static allowlist (SV:213-235). Polaris² loads those files at `web/onepager.py:741-742` and `onepager_compare.py:607-608`.

---

## 2. How pages are rendered and how forms submit
- **Server side, Python f-strings.** Std-lib only (SH:300-329; ST:3352-3383; LA:175-239).
- **Two regions are re-rendered.** The studio state carries `regions: {main, rail}` as HTML (ST:3340-3344). The script swaps them in with `innerHTML` (JS:193-227).
  - The header is **not** a region. JS patches only the tabs, undo/redo, the marking label and history in it (`frame()`, JS:238-265).
  - INFERRED: a header menu that holds session-dependent controls would need a third region, or JS that refreshes it.
- **Without scripting:** every control is a full POST form. The server answers 303 back to the page, landing on a fragment from a fixed table: `#lsLinks`, `#lsSlack`, `#lsFields*` (SV:244-278, 1069-1076).
- **With scripting:** a delegated submit handler sends the fields as JSON to `/api/<seg>` (JS:461-496; SV:874-896). Uploads go as multipart `fetch` with `Accept: application/json` (JS:152-174; SV:804-807).
- **When a change commits.** Never on each keystroke. The only per-keystroke behaviour is the palette filter, which stays in the browser (JS:656-658).

| Control | When it commits |
|---|---|
| Title | On `change`, i.e. blur or Enter (JS:541-553) |
| `data-ls-auto` selects | Pointer choice at once; keyboard choice once, on blur or Enter (JS:497-519) |
| Data date, calendar pick | At once |
| Data date, typed | On Enter, or on blur when it differs (JS:520-539) |
| Scrubber | Previews `/api/preview` while dragging (90 ms debounce); commits on release, or 700 ms after the last key (JS:644-689) |
| Any form submitted while a call is in flight | Queued per form id; a slot being replaced drops its queued choices with a toast (JS:69-151) |

- **Hiding rules.** CSS hides `[data-ls-nojs]` when scripting is on, and hides `.ls-js-only` / `[data-ls-jsonly]` when it is off (CSS:108-110). The `html.no-js` → `js` switch happens in VJS (lines 33-35).
- **Existing menu and disclosure patterns:**
  - Compliance drawer: a `<details>` whose body is an absolutely positioned dropdown panel, with no JS (CSS:147-155). This is the one existing no-JS dropdown.
  - `<details>` in the empty state (ST:1258-1261), the matching rules (ST:1847), the schedule cards `open data-ls-keep` (ST:2918), the left-out lists (ST:2648) and the risk help (ST:2471).
  - The script keeps each `details[data-ls-keep][id]` open or closed across swaps (JS:205-209).
  - The command palette, a JS-only dialog (SH:265-274).
  - "A form in a form is dropped by the browser", so cards are siblings of their forms (ST:2178-2179). INFERRED: menus must not nest forms.

## 3. CSP, i18n and theme
- **CSP** (SEC:26-30): `default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; connect-src 'self'; img-src 'self' data:; form-action 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'`.
  - Sent on every response, refusals included (SV:489-494, 1090). Also nosniff, no-referrer and frame DENY (SEC:33-37), plus `no-store`.
  - No inline script: data travels in `application/json` blocks with `<` escaped (SH:293-297).
- **i18n:** LODESTAR has none.
  - It serves no `translate.js` (allowlist SV:213-235).
  - Pages opt out of browser translation with `translate="no"` and `<meta name=google content=notranslate>` (SH:56-61, 316; LA:175-176).
  - The `data-no-i18n` attributes that remain (e.g. SH:102, 127; ST in 14 places) are INFERRED to do nothing in LODESTAR.
  - The "Edge honours it" claim is marked UNVERIFIED in the source (SH:59-60).
- **Theme:**
  - Server writes `<html data-theme=bright>` (SH:316; LA:175).
  - `lodestar_view.js` runs before first paint. It reads localStorage `lodestar-view`, maps a v1 `sf-theme` value once, defaults to bright, and saves only when a view is chosen (VJS:17-57).
  - Token blocks: `[data-theme="dark"]` TOK:194, `bright` :203, `contrast` :288, `console` :363. Reduced motion is at TOK:629.
  - The marking-bar hex colours are the one exception, kept in the frame's inline style (SH:77-80, 100-104).
  - The stopped page uses system colours (SH:340-359).

## 4. Tests that pin this markup or text

**Frame structure** (`T/lodestar/test_lodestar_server.py`):
- Root children must be exactly top bar, header, credit, work, status, bottom bar, then **only** the overlays `lsPalette`, `lsFull`, `lsTour`, `lsToasts` (:332-404).
- Credit top and foot, a single `mailto`, `id=complianceDrawer` (:407-430).
- The bar mutation (:433-446).
- Each page's script and link list, pinned exactly: `_STUDIO_SCRIPTS` = printguard, view, slide, studio; links = ico, tokens, studio.css (:449-492).
- Air gap (:546-580). CSP mutation (:674-680).
- `#lsFrom` select (:1822-1844).
- Redirect `/onepager#lsLinks` (`test_lodestar_pyz.py:1173`).

**Hygiene** (`T/lodestar/test_lodestar_page_hygiene.py`):
- `BOXES`: the exact set of text boxes per state, `{lsPaletteQ, lsTitle, lsTarget}` (:43-50, 214-229).
- `SCRIPT_ONLY`: Dismiss, explain, Data grid, Full-screen and Print must each appear **exactly once** and be `data-ls-jsonly` (:53-59, 235-251).
- The hide and show CSS rules, verbatim (:61-62, 262-276).
- Layout pickers `lsLayout` / `lsLayoutPrior` / `lsLayoutCurrent` labelled "Excel layout" (:279-290).
- No colour literals except three shadows (:64-70, 314-325).
- Translation opt-out on every page, launch and stopped page included (:199-211).

**No-script behaviour:**
- `test_lodestar_studio_api.py:1007-1129`: forms must be visible without script (an `ls-js-only` / `data-ls-jsonly` ancestor counts as hidden), and title, window, links and undo must work through plain POSTs.
- `test_lodestar_studio_api.py:253-263`: region HTML must equal the page's own `#lsMain` / `#lsRail`.
- `test_lodestar_studio_api.py:762-764`: a regex anchors on `<section class=ls-sec><div class=ls-sec-head><div class=ls-kicker>Session log`.
- `test_lodestar_page_hygiene_browser.py:142-170`: no dead visible control without script, in the empty, example and schedule states.
- `test_lodestar_page_hygiene_browser.py:235-236, 274, 302-324`: `#lsDrop` / `#lsFile`, the "4 · Take it with you" text, and `#lsPptx` / `#lsXlsx` / `#lsPdf`.

**Frame in the browser** (`T/lodestar/test_lodestar_frame_browser.py`):
- WCAG contrast of `header nav.aismat-tabs a.aismat-tab` in all four views.
- `aria-current`, never ARIA tabs (:368-414).
- `select[data-ls-view]` and the view's storage key (:420-515).
- The marking switch: its form holds exactly one submit button, with the exact title (:537-562).
- Quit via `button.ls-quit` (:353-378).

**Studio in the browser** (`T/lodestar/test_lodestar_studio_browser.py`):
- Palette: Ctrl+K, `#lsPaletteQ`, `.ls-palette-item`, "Load the example list" (:400-422).
- Tour: "STEP n OF 7", the step titles, `[data-ls-tour]`, `#lsRail [data-ls-example]` (:437-465).
- Also scrubber, print, rail width (:1850-1875), auto-selects and swap focus (:2009-2442).
- Tour copy: `test_lodestar_surface_uid.py:152-157` (exactly 7 steps; step 0 is `drop`).

**Words** (`T/lodestar/test_lodestar_schedule_words.py`):
- A `LIST_WORDS` census runs over every surface in a schedule session (:2620-2636). New menu labels must not use list words there.
- "1 · The list" is a pinned exemption.
- `accept=` values of `lsFileRisks` / `lsFileRestore` (:1941-1948).
- `TOUR` and `HEROES` text (:1167-1168, 1878-1911).

**Launch:** `test_lodestar_launch.py` (:81-232) and `test_lodestar_launch_browser.py` (`#lsStarFix`, `#lsNever`, `#lsSkip`, `#lsEnter`, `#lsWelcome`).

**Census and lockstep tests** (if a module or asset is added):
- `T/web/test_monolith_split_contract.py`: `LAYER_ORDER` (:118-178), `VIEW_MODULES` (:186-230), and every `lodestar_*.py` must be layered (:352-360).
- `T/web/test_presentation_fixes.py:77-80` lists the LODESTAR modules by name.
- `T/web/test_axis_titles.py:66-72, 110` lists the static JS files.
- `T/lodestar/test_lodestar_pyz.py`: the pyz must match src byte for byte; rebuild with `python tools/lodestar/build_lodestar.py`.
- A new JS file must also go into `STATIC_ASSETS` (SV:213) and `MODULES` (`tools/lodestar/build_lodestar.py:41-86`).

## 5. Does DESIGN-SYSTEM.md govern LODESTAR?
**Yes, in part.**
- §7c (`docs/DESIGN-SYSTEM.md:189` onward) covers the LODESTAR frame.
  - LODESTAR "has a design system of its own" (:335-362), with its own token file.
  - §0's rule holds "in spirit": a hex value lives once, as a token.
  - The header's contents are spelled out item by item (:376-381).
  - "Every control is a plain form underneath (scripting off → the v1 routes → 303)" (:388-390). This binds the item 12 menus.
- §6 compliance chrome (:136-139) applies.
- The launch page is covered at :364-374.
- INFERRED: the §7 checklist (:141-154) is written against Polaris²'s `sf-themes.css`, densities and chapter spine, so it applies to LODESTAR only through §7c.
- `lodestar_tokens.css` names no DESIGN-SYSTEM section. It says it is the A1 handoff set and that Polaris² does not load it (TOK:1-7). `lodestar_studio.css` cites DESIGN-SYSTEM §0 (CSS:1-5).
- Changing the header means amending §7c's description (INFERRED).

## 6. INFERRED constraints for the item 12 plan
- A Microsoft-style menu that must keep working without scripting can follow the `<details>` pattern of the compliance drawer, with real forms inside and no nested forms.
- A JS-only menu would fail the no-script tests above.
- Controls moved into the header would not be refreshed by the region swap.
- Re-using `#lsPrint` / `[data-ls-full]` etc. in a menu as well as the toolbar breaks the exactly-once pin.
- A new overlay id breaks the frame-order pin.
- A new text box breaks `BOXES`.
- Tour targets (`data-tour` drop, title, datadate, window, links, export, marking) inside closed menus fall back to the centred "is-missing" card (JS:919-924).
- UNVERIFIED: whether a 303 fragment such as `#lsLinks` opens a closed `<details>` that contains it.
- The palette's commands click elements by id (`lsFile`, `lsPptx`, `lsFileRisks`, …), so those ids must survive the move.
- Items 8 and 11 (add task / swimlane, lane colours) will need homes in the same menus. Lane colours today come from `--viz-N` tokens (`lodestar_slide.js:74-78`); that item is outside this scope.

## 7. Could not determine
- Pixel or visual layout: no browser was run here.
- Edge's handling of the translation opt-out.
- Whether the operator counts the marking switch or the exports as "required fields". This is a lead or operator ruling.
- Whether Chromium opens a closed `<details>` when a fragment points inside it.

Memory: none of this report came from memory, and I have no new memory items to propose.