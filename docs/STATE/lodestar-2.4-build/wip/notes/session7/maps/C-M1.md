# C-M1 — the studio AS BUILT (map for LODESTAR 2.5 stage C). READ-ONLY reconnaissance.

Mapper: C-M1 (session 7, A173). Tree read: $B/wt/Cmaps, detached at 0fa9be0a (B=/tmp/claude-0/s/145695053445/scratchpad/build).
Probes and screenshots: $B/scratch/C-M1/. Every claim: file:line (in the Cmaps worktree) or a command run.

STATUS (updated as I go — a successor resumes from here)
- [started 2026-12-04T18:27Z] read COMMON-S7.md, briefs/C-maps.md (preamble + C-M1), CONTRACT-with-S7-amendments.md (all 1,042 lines).
- NEXT: STAGE-RULES.md, NEXT-SESSION.md "Session 6", the session6/session5 notes; then the code.

- [18:28Z] READ IN FULL (0fa9be0a): CONTRACT (1,042 lines), STAGE-RULES, NEXT-SESSION "Session 6", B9.md, B9-verify.md, B9fix.md;
  web/lodestar_studio.py (1,880 lines), web/lodestar_actions.py (757), web/lodestar_schedule.py (529), lodestar/server.py (1,008),
  static/lodestar_studio.js (794). NEXT: lodestar_shell.py, lodestar_history.py, lodestar_view.js, the css/tokens, the tests, then RENDER.

## 0. First facts (raw, to be organised below) — each from the file:line read
- The studio page has NO schedule control today. `web/lodestar_studio.py` renders: `_list_section` :1240-1288 (Timeline),
  `_two_lists_section` :1309-1366 (Compare), `_risks_section` :1561-1611, `_shape_section` :1369-1426, `_links_section` :1429-1504,
  `_export_section` :1507-1546, `_restore_section` :1638-1659, `_showme_section` :1662-1668, `_log` :1220-1231; MAIN: `_hud` :661,
  `_scrubber` :679-718, `_history_panel` :721, `_banner` :734, `_empty` :741-781, `_panel` :793-844, `_data_drawer` :877-932,
  `_notices` :1120, `_compare_extras` :1128-1187. No function renders a control for mapping / lane / include / target / slack: a grep of the
  module for `"lane"`, `"include"`, `"target"`, `"extra`, `mapping`, `show_slack`, `left_out`, `text_fields`, `flag_fields`, `.slack` finds one line, the guided tour's own `"target"` key (:1743).
- `lodestar_actions.ACTIONS` (:53-69) = upload, example, title, window, today, clear, links, swap, marking, risks, mapping, target, slack.
- `server._FORM_ROUTES` (:212-228) = 15 routes; NONE for mapping / target / slack. `/marking`, `/undo`, `/redo`, `/quit` are handled
  by name in `_post` (:864-888), outside `_FORM_ROUTES`.
- `server._form()` (:496-498): `{k: v[0] for k, v in parse_qs(body, keep_blank_values=True).items()}` -> FIRST value of a repeated field.
- `lodestar_studio.js` :287 `var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1, example: 1, risks: 1 };` — the
  script intercepts ONLY those eight form routes (by the LAST path segment); :292-295 builds the JSON body from `new FormData(form)`
  with `fd.forEach(function (v, k) { ... fields[k] = v; })` -> the LAST value of a repeated field. So script and no-script DISAGREE on
  a repeated field (first vs last) — the checkbox trap has two halves (to execute).

- [18:36Z] RAN probes p01 (fields), p02 (pick), p03 (RENDER: 5 states, 4 views, no-script), p04 (forms + the checkbox trap).
  Logs: scratch/C-M1/out/*.txt ; screenshots: scratch/C-M1/shots/*.png ; probes: scratch/C-M1/probes/*.py. Worktree `git status --short`: clean after each run.
  NEXT: the control table with tests by name; views; browser infra; a scratch-copy run that shows which pins go red; what C must ADD.

## 1. What a schedule upload shows TODAY (RENDERED — probe p03_render.py, log out/p03_stdout.txt)
Server: in-process `LodestarServer` from the Cmaps src; browser: Chromium via `chrome_kwargs()`; files: the SSI pair unpacked from
`tests/fixtures/golden/ssi_uid152{,_leveled}/*.mspdi.xml.gz` (22,970,660 and 23,757,515 bytes; 2,126 tasks, 131 fields = 48 standard + 83 custom,
27 Text + 16 Flag definitions: out/p02_pick.txt). Uploaded through the page's OWN file inputs (`#lsFile`, `#lsFilePrior`, `#lsFileCurrent`);
mapping / target / slack through the page's script door (`LSStudio.act` -> `POST /api/<name>`), because NO control exists for them.
Mapping used: lane `ext:188743749` "IPT/ SUB (Text9)", include `ext:188743973` "Prog Summ (Flag12)" (25 flagged), extras `bl:0:Finish`, `std:% Complete`.
Timing here: the 23 MB XML dropped on the Timeline answered in 1.85 s; CURRENT dropped beside a mapped PRIOR answered AND laid out in 1.87 s (23 drawn rows).

### S0 the empty studio (shots/S0-timeline-empty.png, S0-compare-empty.png)
- Timeline takeaway: "No list loaded — drop an Excel list to build the one-pager." — invites an Excel list ONLY (G32's ".mpp / .xml" invitation is NOT in
  this tree: B11's, in flight). Rail drop zone: "Drop the Excel list here, or [Choose a file]"; the file inputs say `accept=".xlsx"`
  (`lodestar_studio.py:1264` Timeline, `:1319` both Compare slots) — so a file dialog opened from "Choose a file" offers .xlsx only and hides a .mpp or .xml (the `accept`
  attribute's standard effect; no native dialog was opened here — drag-and-drop and `set_input_files` pass any file, and the route sniffs the bytes). C must change `accept` (e.g. `.xlsx,.mpp,.xml`) or drop it.
- 9 forms on the empty Timeline, 12 on the empty Compare (out/S0-*.forms.json).

### S1 Timeline, an UNMAPPED schedule — the state EVERY real upload starts in (shots/S1-timeline-unmapped.png, -NOSCRIPT.png)
- MAIN is the EMPTY studio, word for word: teaching animation, "No list loaded — drop an Excel list to build the one-pager.", "Choose a file",
  "Download the template", "Load the example list", "What the Excel list holds". `kind == "unusable"`, `notices == []`, no HUD, no panel.
  Cause: `timeline_model` returns `TIMELINE_EMPTY` whenever `lay is None` (`lodestar_studio.py:291-299`) and puts only `doc.problems` in the notices —
  the document's own note ("Nothing is drawn yet: choose the field that names each task's swimlane and the flag that marks the tasks to draw.",
  `doc.notes`, from `lodestar_schedule.schedule_sentences` :226) is shown NOWHERE.
- The only words that say a schedule was read: the one-shot banner / toast "Read Large_Test_File.xml: 2,126 tasks. Nothing is drawn yet: choose the
  swimlane field and the include field." (gone on the next page view: `_consume` :157-180) and the session log "Schedule loaded: Large_Test_File.xml".
- RAIL file card: "Large_Test_File.xml / 0 items · 0 swimlanes · Unique ID column B (no id in it)" — `uid_card(doc)`'s Excel sentence, FALSE of a schedule.
  Then "Replace the list — drop a workbook here, or", a "Layout" select (Detect the layout / Start · finish · complete (the template) / Older: one date
  or a range · status) that means nothing for a schedule, "Download the template", "Clear list", "Load the example list".
- The page tells the analyst to "choose the swimlane field and the include field" and offers NO control to do it.
- Exports asked anyway: `GET /export/pptx/onepager` and `/export/pdf/onepager` -> 422 `{"error": "load a one-pager list first — there is no slide to
  export"}` (false: one is loaded); `GET /export/xlsx/onepager` -> 200, a 5,662-byte workbook. (The rail shows no export section in this state:
  `rail_region` :1676-1680.)
- Scripting OFF: same page, `<html class=no-js data-theme=dark>`, plus the "Upload" / "Restore" submit buttons (`data-ls-nojs`), no Show-me section.

### S2 Timeline, the same schedule MAPPED (shots/S2-timeline-mapped.png, S2-timeline-mapped-DATA.png)
- `POST /api/mapping {lane, include, extra1, extra2}` -> label "Schedule fields changed", toast "Fields chosen for the schedule: 23 tasks drawn, 2 flagged
  tasks left out."
- MAIN: HUD SWIMLANES 5 · ACTIVITIES 7 · MILESTONES 16 · LOGIC LINKS 0 · WINDOW all; the scrubber; the panel "5 swimlanes, 16 milestones and 7
  activities on one slide — 2023 to 2026."; the slide: five lanes named by the Text9 VALUES (O131TU, VT8N93, 9X5UJF, HPBFYO, PHH1DX), bars with the start
  date left and the finish right, diamonds `Name (m/d/yy)`, one completion check (a 100 % task). NO progress shading, NO extras beside a name
  (slide text classes: lss-date / lss-label / lss-lane-name / lss-legend-text / … — stage D2's).
- One notice, in the FAIL (red) tone, titled "ROWS SKIPPED": "2 flagged tasks left out: Unique ID 150 (no swimlane value) and Unique ID 157 (no swimlane
  value)." — `doc.problems` under the Excel title (`:271-272`); no NAMES of the left-out tasks anywhere on the page.
- RAIL card: "Large_Test_File.xml / 23 items · 5 swimlanes · Unique IDs in column B" (false: "column B"); the Layout select still there.
- DATA drawer: Swimlane · Unique ID · Item · Type · Start · Finish · Complete · Baseline Finish · % Complete (no Row column; first row
  `O131TU, 152, …, Milestone, 2026-10-02, 2026-10-02, no, 1/29/26, 0%`).
- Backstop on the Timeline: `POST /api/target` and `/api/slack` -> label null, warn "Driving slack is the Compare page's: its target and switches need a
  PRIOR and a CURRENT schedule."

### S3 Compare, TWO schedules (shots/S3a-…, S3b-…, S3c-…-{dark,bright,contrast,console}.png, S3c-…-900px.png, S3c-…-DATA.png)
- S3a PRIOR alone, unmapped: MAIN is the empty Compare ("One list loaded — drop the other slot to compare." + the Excel paragraph); slot line "Loaded
  Large_Test_File.xml · 0 item(s) · Unique ID column B (no id in it) · no status column."
- CURRENT dropped beside a MAPPED PRIOR reuses its fields: toast "Read Large_Test_File_Leveled.xml as the CURRENT schedule: 2,126 tasks. It starts from the
  PRIOR schedule's swimlane field and include flag and its 2 extra fields." Slide: 13 slipped · 5 pulled in · 1 start moved · 4 unchanged · 0 new.
- Sentences FALSE of a schedule that the page shows (B11's census; all still in this tree): takeaway "… 1 marked complete in the status column."; sub
  "Every move is in calendar days — a One-Pager list carries no calendar."; notice "ROWS SKIPPED" (PRIOR: … / CURRENT: …); matching notice "… paired by
  the Unique ID in column B …"; slot lines "… · Unique IDs in column B · no status column · 1 row(s) skipped."; the "How to read this" card.
- `POST /api/target {target: "152"}` -> "Driving-slack target: Unique ID 152"; `POST /api/slack {show: on, change: on}` -> "Driving slack shown; change
  from PRIOR shown". After both: NOTHING on the page shows the target or the switches except the session log and the DATA drawer's three slack
  columns ("Prior driving slack (working days)", "Current driving slack (working days)", "Driving slack change (working days)": 0.00 / 0.00 / +0.00 on
  the target's row; 8 of the 23 drawn rows carry a value on each side, an em dash elsewhere: out/p08_card_facts.txt) and the extras' pairs ("Prior Baseline Finish", "Current
  Baseline Finish", "Prior % Complete", "Current % Complete"). No "DS …" run on the slide, no legend entry (D2's). `SlackInfo` in both documents:
  `target=152, show_slack=True, show_change=True, target_name='QJ29ZvAvtEjBcpqHDer1', per_day=480, refusal='', notes=()`.
- The rail at 1440 x 900 (S3c-…-900px.png): the session log and the two slots' cards fill the visible rail (320 px wide: `lodestar_studio.css:141`);
  "2 · Shape the slide" starts below the fold already. A schedule card per slot (three selects + chips + counts + left-out names) goes on top of that.

### S4 Compare, a MIXED pair — an Excel list over PRIOR, the schedule kept on CURRENT (shots/S4-…png, S4-compare-mixed-DATA.png)
- Slide: 0 slipped … 23 new, 3 removed (matched by swimlane and name: "only the CURRENT list carries Unique IDs"); takeaway "1 marked complete in
  column E."
- The schedule document KEEPS the pair's state (`target=152`, both switches on: G39) and the DATA drawer KEEPS the three slack columns (prior side
  missing) — with no control anywhere to see or clear the target. Backstops (all `label: null`, status warn):
  target set -> "A driving-slack target needs a schedule in both slots: the PRIOR slot holds an Excel list.";
  slack -> "The driving-slack switches need a schedule in both slots: the PRIOR slot holds an Excel list.";
  mapping on the Excel slot -> "An Excel list's swimlanes and tasks are its columns: it has no fields to map.";
  target CLEAR -> accepted: label "Driving-slack target cleared".
### S5 the two-schedule slide RESTORED from its own PowerPoint (shots/S5-compare-restored-pair.png)
- Same slide, same false sentences; the documents hold no schedule (`schedule is None`), `slack` restored whole. Backstops: mapping -> "The CURRENT
  schedule is not held: the slide was restored from its record. Drop its file on the CURRENT slot again to change its fields."; target set -> "The PRIOR
  and CURRENT schedules are not held: … Drop each one's file on its slot again to set a driving-slack target."; a switch WORKS ("Change from PRIOR hidden").
- Nothing on the page says "needs the file again" until an action is refused: the restored state is not shown as a state.

## 2. "Every control is a working form without scripting" — how today's controls meet it, and the checkbox trap (EXECUTED: probe p04_forms.py, out/p04_forms.txt)
How it works today:
- Server side: every form posts urlencoded to a v1 route; `_post` (`server.py:861-896`) looks the path up in `_FORM_ROUTES` (:212-228), calls
  `lodestar_actions.perform(st, st.history, action, {**form, "page": page})` and answers 303 to the page (`_LANDING` adds `#lsLinks` for links only).
  `/marking`, `/undo`, `/redo` (303 to the form's `next`, only `/onepager` or `/onepager-compare`) and `/quit` are matched by name before the table.
  Uploads are multipart to a route ending `/upload` (`_UPLOAD_KINDS` :143-150) and answer 303 (or the state as JSON when `Accept: application/json`).
- Script side: `lodestar_studio.js:287-314` — ONE delegated `submit` listener. It takes the LAST path segment of the form's action; `upload` -> fetch with
  FormData; `/marking`, `/undo`, `/redo` -> `act()`; otherwise only a segment in `var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1,
  example: 1, risks: 1 }` is intercepted and posted as JSON to `/api/<seg>`; anything else is left to post as a form (a navigation).
- Visibility: `.js [data-ls-nojs]{display:none}` hides the no-script submit buttons ("Upload", "Apply", "Restore") once the script runs;
  `.no-js .ls-js-only, .no-js [data-ls-jsonly]{display:none}` hides script-only controls (palette, view select, history button, Tour, Show me, the
  scrubber's range) without it (`lodestar_studio.css:109-110`). The server always sends `<html class=no-js data-theme=dark>` (`lodestar_shell.py:279`);
  `lodestar_view.js:31-32` flips it to `js` before the first paint.
- No STUDIO control is a checkbox (grep). The one checkbox LODESTAR has is the launch page's opt-out (`lodestar_launch.py:195`: script-only, `ls-js-only`,
  styled `aismat-check`, posts nothing). The only radios are the link type (`name=kind`, M:1444); every on/off choice is a submit button carrying
  `name=action value=apply|clear` (`:694`, `:714`, `:1391`, `:1421`) or a hidden field (`marking`, `action=add|remove|clear`).

What a form for B9's three actions meets TODAY (pristine):
- `POST /onepager-compare/mapping | /target | /slack` and `/onepager/mapping` -> **404 "not found"**, nothing changed (no `_FORM_ROUTES` entry).
- With scripting ON such a form is NOT intercepted (its segment is not in `API`): it posts as a form — seen: `POST /onepager-compare/slack
  application/x-www-form-urlencoded 'show=on&show=off'`.
With the four routes added to `_FORM_ROUTES` in the probe's memory (what C would build) the plain forms WORK through the real server (303 to the page,
one log step each): target=26 -> "Driving-slack target: Unique ID 26"; `show=on` -> "Driving slack shown"; `show=on&change=on` -> both; the whole
mapping -> "CURRENT schedule fields changed". So the ACTIONS need no change for a form; the server needs the routes, the script needs the `API` keys.

THE CHECKBOX TRAP — two halves, both executed:
1. `server._form()` (:496-498) keeps the FIRST value of a repeated field (`parse_qs(...)[k][0]`). So with scripting OFF:
   checkbox CHECKED + hidden `off` AFTER it (`show=on&show=off`) -> ON (right); UNCHECKED (`show=off`) -> OFF (right);
   hidden `off` BEFORE a checked box (`show=off&show=on`) -> stays OFF (WRONG: can never be turned on);
   a BARE unchecked checkbox (no field) -> refused "Say which driving-slack switch to set — show or change — and on or off. Nothing changed." (can never be
   turned OFF: `slack` reads an absent switch as "keep").
2. The SCRIPT keeps the LAST value: `fd.forEach(function (v, k) { … fields[k] = v; })` (`lodestar_studio.js:295`). The same checked box with its hidden
   `off` after it, once `slack` is in `API`: the script sent `POST /api/slack {"page":"compare","show":"off"}` and the switch went OFF
   (`FormData.getAll('show')` = ['on','off'], `fields.show` = 'off'). So B9's advice ("a checkbox needs its hidden off AFTER it") is right for the form
   and INVERTS the control under the script. A checkbox needs BOTH the hidden-after order AND a script that takes the first value (or special-cases it).
   The trap-free shapes — ONE field, so first and last agree: a submit BUTTON carrying `name=show value=on|off` (the script adds the submitter:
   `fd.set(ev.submitter.name, ev.submitter.value)` :293) and a `<select>` with on / off. EXECUTED through all three doors (probe p11_buttons.py,
   out/p11_buttons.txt): script on with `API` as served (`POST /onepager-compare/slack 'show=on'`), script on with `slack` in `API`
   (`POST /api/slack {"page":"compare","show":"on"}`), and scripting off — the same switch state after each of button On, button Off and
   select change=on. That is how every on/off control of the page is built today (a radio pair would post one field too: by reading, not run).
3. THE TESTS' NO-SCRIPT ORACLE CANNOT SEE A CHECKBOX: `tests/lodestar/test_lodestar_studio_api.py::_Forms` (:1005-1051) records every named
   `<input>` that is not a file or an unchecked radio — an UNCHECKED checkbox included — and keeps the LAST of equal names. Fed to it (executed):
   checked + hidden-after -> it would post `show=off` (a browser posts `show=on&show=off` = on); a bare unchecked box -> it would post `show=on`
   (a browser posts nothing); two submit buttons -> `_submit` presses only the first. A no-script test of a checkbox written with it proves nothing
   until `_Forms` models `checked`, repeated names in order, and the button to press. A real browser with `java_script_enabled=False` is the
   independent oracle (probe p03 used one).
THE MAPPING FORM'S OWN TRAPS (executed, routes added in memory):
- The body is the WHOLE mapping (`_mapping` :495-505: absent lane / include = ""). An "add a field" form that carried only `extra3=std:Duration`
  left `FieldMapping(lane='', include='', extras=('std:Duration',))` and 0 items — the slide was emptied (one undo brought it back). So EVERY form
  that posts to `mapping` — the three selects, "add a field", each chip's remove button — must carry `slot`, `lane`, `include` and every kept extra
  as `extra1…extraN` (hidden inputs).
- A repeated name is useless: `extra=a&extra=b` matched no key (`_EXTRA` = `extra([1-9][0-9]{0,2})` :77) and DROPPED the two extras the document had,
  silently; `extra1=a&extra1=b` kept only the first. Extras travel as distinctly numbered fields; gaps are fine (sorted by number, blanks skipped).
- Compare without `slot` remaps CURRENT (`:473`): a PRIOR card's form without its hidden `slot=prior` would change the other schedule.
- A form post lands at the top of the page (303 to `/onepager-compare`, no fragment): with scripting off, a card below the fold scrolls away after every
  change unless `_LANDING` gains an anchor for the new actions (as `links` -> `#lsLinks`).

- [18:46Z] RAN p05 (the PIN experiment: 9 mutants on a scratch COPY of src, mut/run_pins.py, logs mut/logs/), p06 (no-script inert controls),
  p07 (what a region swap resets), p08 (the card's numbers from the functions that exist). Worktree clean after each (`git status --short`: nothing).
  NEXT: write sections 3-9; final read-through; return.

## 3. Every control the page has TODAY: control -> form route -> action -> undo label -> script enhancement -> test
(M = `web/lodestar_studio.py`, A = `web/lodestar_actions.py`, S = `lodestar/server.py`, J = `static/lodestar_studio.js`; tests: API =
`tests/lodestar/test_lodestar_studio_api.py`, BR = `tests/lodestar/test_lodestar_studio_browser.py`, SRV = `tests/lodestar/test_lodestar_server.py`.)

| # | control (where rendered) | the form: action · fields · submit | route -> action | label in the session log (= what Undo names) | script enhancement | pinned by (by name) |
|---|---|---|---|---|---|---|
| 1 | Timeline list drop zone `#lsDrop` (M:1260-1273) | `/onepager/upload` multipart · `file` (`accept=".xlsx"`), `layout` select (auto / start-finish / date-status) · "Upload" (`data-ls-nojs`) | S `_UPLOAD_KINDS` list -> `perform("upload")`; a schedule via `intake.sniff` -> `_schedule_loaded` | "List loaded: <file>" (A:235) / "Schedule loaded: <file>" (A:400) | file `change` -> `upload(form)` (J:323, :70-85); a drop anywhere on the Timeline (J:342-357); `[data-ls-pick]`, the tour auto-start | API `test_uploads_with_accept_json_answer_the_state_and_are_logged`, `test_with_scripting_off_the_pages_own_forms_do_the_whole_job`; BR `test_a_whole_session_of_edits_is_one_page_load`, `test_a_list_dropped_anywhere_on_the_timeline_loads`; SRV `test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose` |
| 2 | Compare PRIOR / CURRENT slots `#lsSlotPrior`, `#lsSlotCurrent` (M:1313-1328) | `/onepager-compare/upload` multipart · hidden `slot`, `file` (`accept=".xlsx"`), `layout` · "Upload" (nojs) | as 1 (`slot` read by `perform` / `_slot_of`) | "PRIOR|CURRENT list loaded" (A:229) / "PRIOR|CURRENT schedule loaded" (A:390) | as 1; a drop beside the slots is refused with `#lsDropHint` | API `test_uploads_with_accept_json…`; BR `test_compare_never_guesses_which_list_a_drop_is`; SRV `test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[…]` |
| 3 | Clear list / Clear both (M:1253-1259, :1340-1344) | `/onepager/clear`, `/onepager-compare/clear` · no field · submit | `_FORM_ROUTES` -> `clear` | "List cleared" (A:295) / "Both lists cleared" (A:293) | `API.clear` | API `test_every_action_changes_the_state_and_logs_its_label` |
| 4 | Load the example list / pair (M:762-766, :1274-1285, :1345-1356) | `/onepager/example`, `/onepager-compare/example` · no field | -> `example` | "List loaded: example-list.xlsx" / "Both lists loaded" (A:257) | `API.example`, then `maybeAutoTour` | API `test_every_action…`, `tests/lodestar/test_lodestar_unique_id.py::test_the_example_list_is_the_template_and_carries_its_ids` |
| 5 | Swap prior and current (M:1329-1339) | `/onepager-compare/swap` | -> `swap` | "Prior and current swapped" (A:306) | `API.swap` | API `test_every_action…`; `tests/lodestar/test_lodestar_schedule_actions.py` (the swap pin) |
| 6 | Slide title `#lsTitleForm` (M:1373-1384) | `/onepager/title`, `/onepager-compare/title` · `title` (maxlength 120) · "Apply" (nojs) | -> `title` | "Slide title changed" (A:265) | commits on change / Enter (J:318, :326) | API `test_every_action…`, `test_a_change_to_the_same_value_is_not_a_step`; BR `test_a_whole_session…` |
| 7 | Date window `#lsWindowForm` (M:1396-1425) | `/…/window` · `start`, `end` (date) · buttons `action=apply` "Apply dates", `action=clear` "Show all dates" (only with a window set) | -> `window` | "Date window A → B" (A:275) / "Date window cleared" (A:272) | `API.window`; palette "Show all dates" | API `test_every_action…`, `test_refusals_change_nothing_log_nothing_and_say_why` |
| 8 | Data date `#lsScrub` (M:679-718), main column | `/…/today` · `today` (date) · `action=apply` "Apply" (nojs), `action=clear` "Computer's date" (only when chosen); a range input (`ls-js-only`, unnamed) | -> `today` | "Data date YYYY-MM-DD" (A:289) / "Data date cleared" (A:281) | change -> submit; the scrubber previews on `/api/preview` and commits once (J:400-449) | `tests/lodestar/test_lodestar_data_date.py`; BR `test_the_scrubber_moves_the_red_line_and_commits_once_on_release`, `test_keyboard_nudges_of_the_scrubber_commit_once` |
| 9 | Add logic link `#lsLinkForm` (M:1451-1476) | `/…/links` · hidden `action=add`, selects `pred`, `succ`, radios `kind` (FS) · "Add logic link" | -> `links` (lands `#lsLinks`: S:230) | "Add link A → B (FS)" (A:724) | pick by click, drag one item onto another, `addLink` (J:234-239, :308-312) | API `test_every_action…`, `test_with_scripting_off…`; BR `test_click_pick_two_items_then_add_draws_the_link`, `test_dragging_one_item_onto_another_adds_the_link` |
| 10 | Remove a link / Remove all links (M:1487-1501) | `/…/links` · hidden `action=remove` + `pred`, `succ`, `kind`; or hidden `action=clear` | -> `links` | "Remove link A → B (FS)" (A:729) / "Remove all links" (A:732) | `API.links` | API `test_every_action…` |
| 11 | Risk register drop zone `#lsDropRisks`, Clear risks (M:1584-1604) | `/…/risks/upload` multipart `file` · "Upload" (nojs); `/…/risks` hidden `action=clear` | upload kind `risks`; `_FORM_ROUTES` -> `risks` | "Risks loaded: <file>" (A:197) / "Risks cleared" (A:303) | upload; `API.risks` | `tests/lodestar/test_lodestar_restore_api.py::test_a_register_dropped_on_the_risks_slot_draws_on_both_slides_and_undoes` |
| 12 | Restore a slide `#lsDropRestore` (M:1642-1651) | `/…/restore/upload` multipart `file` (`accept=".pptx,.pdf,.xlsx"`) · "Restore" (nojs) | upload kind `restore` | "Restored from <file>" (A:214) | upload; lands on the export's own page (J:80-82) | `test_lodestar_restore_api.py::test_a_timeline_export_restores_the_slide_its_links_and_its_risks`, `::test_a_schedules_export_restores_through_lodestars_one_door` |
| 13 | Marking switch, header (`lodestar_shell.py:181-190`) | `/marking` · hidden `marking` (the flip), `next` | S:873-881 by name -> `marking` | "Marking switched to CUI|Unclassified" (A:323) | J:303; palette | API `test_undo_and_redo_restore_exactly_what_they_took_the_marking_included`; SRV `test_marking_switch_changes_the_page_banners_and_the_deck` |
| 14 | Undo / Redo, header (`lodestar_shell.py:159-173`) | `/undo`, `/redo` · hidden `next` | S:882-888 -> `history.undo/redo` | not a step; toast "Undid: <label>" / "Redid: <label>" (S:734-743) | J:304; Ctrl/⌘+Z, ⇧Z, Y (J:468-469) — never while typing in an input or select | API `test_the_form_routes_undo_and_redo_too`; BR `test_ctrl_z_undoes_and_ctrl_shift_z_redoes_but_never_while_typing` |
| 15 | Quit, header | `/quit` | S:864-870 | — | left to navigate (J:290) | SRV `test_quit_answers_then_stops_serve_forever` |
| 16 | Exports (M:1507-1546; the panel's ⤓, M:808-810) | links: `/export/pptx|pdf|xlsx/<stem>` (`download`) | S `_get` :819-855 | — | palette commands click the links | SRV `test_every_export_a_loaded_page_offers_is_served` |
| 17 | View select, palette, history button, Tour, Show me, the scrubber's range | script-only (`ls-js-only` / `data-ls-jsonly`): hidden without scripting | — | — | `lodestar_view.js`; J:510-568, :570-629, :631-776 | BR `test_the_command_palette_…`, `test_the_tour_…`, `test_a_show_me_demo_…` |
| 18 | DATA drawer toggle, Full screen, "How to read this", Print (M:799-816, :1535-1541) | NONE: `<button type=button>` with no form and no `ls-js-only` | — | — | J:369-381, :494-498 | BR `test_the_data_drawer_opens_shows_the_rows_and_survives_a_change`, `test_full_screen_opens_and_closes`, `test_print_is_the_slide_alone_marked_on_white_on_one_sheet` |
| — | **B9's `mapping`, `target`, `slack`** | **NO control, NO form route** (`POST /api/<name>` only) | A:307-312 | "Schedule fields changed" / "PRIOR|CURRENT schedule fields changed" (A:534); "Driving-slack target: Unique ID N" (A:617) / "Driving-slack target cleared" (A:605); "Driving slack shown|hidden", "Change from PRIOR shown|hidden", both joined "; " (A:652-660) | not in `API` (J:287); no palette command | `tests/lodestar/test_lodestar_schedule_actions.py` (19 tests collected), SRV `test_a_result_whose_slot_changed_meanwhile_is_refused_never_committed[mapping|target|slack]` |

Rows 17-18 are how the rule is NOT met today (executed, probe p06, out/p06_noscript.txt): with scripting off, four visible buttons do nothing on each
page (explain, DATA, full screen, Print); the DATA drawer is in the HTML but hidden and cannot be opened; and THE SLIDE IS NOT PAINTED at all
(`#lsSlide svg` count 0: `lodestar_slide.js` paints it from the layout JSON). So whatever the analyst must READ to use a new control — the counts, the
left-out names, the target and why slack cannot be shown — has to be server-rendered in the rail or the main column, never only in the drawer or
on the slide.
Undo: `lodestar_history.CONTENT` (:37-50) is the twelve session attributes an undo restores; the three slots' documents are among them, so
anything stage C keeps IN A DOCUMENT (mapping, the pair's slack state, a delta basis) is undone, swapped, snapshotted and restored with no new
place — and a new SESSION attribute would have to join `CONTENT`, the tests' typed `OWNED` (API :80-93) and POLARIS²'s session protocol (G23's lesson).
An action is a step only when `changed()` (identity, then equality) — `_differs` keeps an equal re-derivation out of the slot (A:452-455).

## 4. The four views — how one is chosen and rendered
- Names: `lodestar_shell.VIEWS` (:42-47) = dark "Dark", bright "Bright", contrast "High contrast", console "Console"; the SAME four in
  `lodestar_view.js:18-19` and in the tests' `VIEWS` (BR :60).
- Chosen in the BROWSER only: `lodestar_view.js` (loaded synchronously in `<head>`: `_HEAD`, shell :54-59) reads `localStorage["lodestar-view"]`
  (a v1 `sf-theme` maps once), sets `<html data-theme>`, and swaps `no-js` for `js`; the header's `<select data-ls-view>` (shell :178-180,
  `ls-js-only`) and the palette's "View: …" commands call `LSView.set`. The server never knows the view: every page is sent
  `class=no-js data-theme=dark` (shell :279), and with scripting off the page is Dark, always.
- Rendered by tokens alone: `lodestar_tokens.css` — `:root` ramps, then `[data-theme="dark"]` :181, `"bright"` :190, `"contrast"` :269,
  `"console"` :338; `@media print` (:610-612) forces the Bright values whatever the view ("Console is never carried into a print"). An export never
  carries a view. `lodestar_studio.css` holds no hex colour today (grep: 0; three `rgba(` shadows) — a new rule takes its colours from the tokens.
- To render a view in a test: seed `localStorage` before load (`_studio(browser, view=…)`, BR :115-118) or call `LSView.set(v)` (probe p03: the four
  S3c screenshots; `data-theme` and the stored value followed each call).

## 5. The tests that pin the page — which pins a new control MOVES (EXECUTED: mut/run_pins.py on a scratch COPY of src; logs mut/logs/, out/p05_*.txt)
Control (no change): 103 passed (eight page-test files) + 4 browser tests passed. Each mutant is ONE replacement, restored byte for byte after.
| what stage C might naively do | goes RED, by name | 
|---|---|
| mA the script's `API` table gains `mapping`, `target`, `slack` (needed, or the new forms navigate) | `tests/lodestar/test_lodestar_studio_browser.py::test_mutation_a_studio_that_lets_forms_post_navigates` — its mutation's ANCHOR is the literal `var API = { title: 1, … risks: 1 };` (BR :250-251, "the mutation's anchor moved"). MOVES BY NAME: the anchor is retyped. |
| mB a second `div.ls-slot-info` in each Compare slot (the "one plain line" in the slot's own class) | 10 red: `tests/lodestar/test_lodestar_surface_uid.py::test_the_studio_says_how_the_lists_were_matched_in_each_mode`; `tests/web/test_onepager_matching_notice.py::test_the_notice_and_both_file_cards_state_the_same_fact_about_each_lists_column[…]` (8 ids) and `::test_mutation_a_card_keyed_on_the_header_alone_claims_ids_no_row_carries` — each reads `re.findall(r"<div class=ls-slot-info[^>]*>(.*?)</div>", rail)` and expects ONE per slot. AVOIDABLE: give the new line a class of its own. |
| mC a `div.ls-file-sub` line under the Timeline list card | 5 red: `tests/web/test_onepager_matching_notice.py::test_the_timeline_file_card_says_the_same_three_things[…]` (4 ids) and `::test_mutation_a_card_keyed_on_the_header_alone…` — `(sub,) = re.findall(r"<div class=ls-file-sub>…")`. AVOIDABLE likewise. |
| mD `/api/state`'s `loaded` gains a key | `tests/lodestar/test_lodestar_studio_api.py::test_every_action_changes_the_state_and_logs_its_label` (exact dict, :366). A NEW top-level key (mG) reddens nothing: `STATE_KEYS` is checked for MISSING keys only. |
| mE the Timeline input's `accept` gains `.mpp,.xml` | nothing (103 + 4 green): no test pins `accept`. |
| mF four form routes join `_FORM_ROUTES` | nothing: 274 passed with the fast set + all of `test_lodestar_server.py`, save two reds that are the SCRATCH COPY's own (`test_a_mpp_whose_xml_passes_the_cap_is_refused_by_name`, `test_a_real_mpp_through_the_real_route_is_an_unmapped_schedule_of_2126_tasks`: "The .mpp converter was not found" — red on the pristine copy too, green on the worktree: a bare copy of `src` has no `mpxj` folder where the bridge looks). No test enumerates `_FORM_ROUTES`. |
| mH a NEW rail section with a form, a select and a submit | nothing (103 + 4). |
| mI a second `div.ls-file` card under the list card | nothing. |
Pins that move only if C changes what they hold (by reading, not run):
- the load sentences — `Read <file>: N tasks. Nothing is drawn yet: choose the swimlane field and the include field.` — typed in SRV
  `test_a_schedule_dropped_on_a_list_slot_is_held_unmapped_and_says_what_to_choose` (`_TAKES`) and in `test_lodestar_schedule_actions.py` (`CHOOSE`);
  the action labels and toasts of section 3 are typed in `test_lodestar_schedule_actions.py`. Three wordings name the same control today: "the
  include field" (A:351), "the flag that marks the tasks to draw" (`lodestar_schedule.py:92`), "include flag" (A:421) — the card's labels pick one.
- `_region()` (API :243-247) cuts the rail at the first `</aside>` and the main column at the first `</main>`: no nested `<aside>` / `<main>` in a card.
- `test_lodestar_surface_uid.py:438` collects every rail `<option>` whose VALUE is 16 hex digits as a link-picker label: field keys (`ext:188743749`,
  `std:Name`, `bl:0:Finish`) and Unique IDs do not match — a 16-hex option value would.
- the sentence corpora of `test_lodestar_surface_uid.py` (:457, the PowerPoint / LibreOffice wording) and `test_lodestar_frame_browser.py` (:564, the
  marking wording) read every sentence of both pages: a new sentence joins them.
- the archive: every edit to `lodestar_studio.py/.js/.css`, `server.py`, `lodestar_actions.py` reddens the two lockstep tests of
  `tests/lodestar/test_lodestar_pyz.py` until the lead rebuilds; a NEW static file must also join `server.STATIC_ASSETS` (:182-203), which the builder
  parses (`tools/lodestar/build_lodestar.py:92`) and `test_lodestar_pyz.py:686-697` checks. An icon not in `lodestar_icons.py`'s sprite (32 names:
  no flag, target, calendar or plus) raises `KeyError` — a 500 page.
- `tests/web/test_onepager_*` are POLARIS²'s pages (FastAPI `TestClient`): a LODESTAR-only control moves none of them unless a SHARED module changes
  (`web/onepager*.py`, `reports/onepager*.py`) — only `test_onepager_matching_notice.py` reads LODESTAR's rail (above).
WHAT THE EXISTING PINS CANNOT SEE (the population is part of the claim):
- the contrast sweep `test_every_text_reaches_wcag_aa_in_every_view[dark|bright|contrast|console]` (BR :1057-1103) visits the launch page, the empty
  studio and the EXAMPLE list and pair — Excel lists. It never loads a schedule, so it would judge ruling 15's one plain line and NOTHING of the schedule
  card or the driving-slack section; and `_TEXT_SWEEP` skips anything under `[disabled]` / `.is-disabled` (:1002). A schedule state must be added to
  it (the hand-built XML of `test_lodestar_schedule_actions.py` needs no converter).
- the no-script oracle (`_Forms`, section 2.3) cannot model a checkbox, a repeated name or a second submit button.
- `test_the_form_routes_and_the_api_make_the_same_session` (API :691-750) compares the two doors for eight Excel edits: no schedule action is in it.

## 6. The browser test infrastructure
- One Chromium per MODULE: `browser` fixture (BR :78-87) — `pytest.importorskip("playwright")`, `pw.chromium.launch(**chrome_kwargs())`
  (`tests/web/browser_chrome.py:51-61`: the vendored `/opt/pw-browsers` binary here, playwright's own on a runner; a bare `launch()` fails here).
- One server and one page per TEST: `_studio(browser, view=, height=, reduced=, tour_seen=, patch=)` (BR :91-129) — a fresh `LodestarState`, a
  `LodestarServer(0, state, TODAY)` on a free port in a daemon thread, a 1440-wide context, the view and "tour seen" seeded by an init script,
  `pageerror` collected and asserted empty, the server shut down after. `patch={asset: (old, new)}` rewrites a served static file IN MEMORY
  (`srv.assets`) — how every `test_mutation_*` breaks the product without touching disk; a Python-side mutation uses `monkeypatch` on the module.
- Reading the page: `LSStudio.state()` (the last state the script applied), `LSStudio.act(verb, fields)` (BR :159-164), `page.set_input_files`, a real
  `DataTransfer` drop (BR :622-638), `_watch_loads` / `_loads` to count navigations (BR :212-223).
- Measuring: `_TEXT_SWEEP` / `_SVG_SWEEP` (BR :978-1047) compute WCAG contrast of every visible text against its composited ground; the slide's
  geometry is judged by `tests/reports/page_space_oracle.py` through `test_lodestar_page_space_browser.py`; fonts by `test_lodestar_glyph_table_browser.py`.
- Without a browser: `studio.studio_state(st, History(), page, TODAY, TODAY)["regions"]` gives the rail and main HTML to a plain test
  (`test_lodestar_surface_uid.py:113`); a live server over HTTP with `lodestar_probe.request / form / multipart / upload` (API, SRV).
- CI: any `tests/**/test_*.py` containing `.chromium.launch(` is a browser module (`tools/browser_modules.py:28`, pinned by
  `tests/guards/test_browser_resolver.py`); the `browser` job runs them all on Python 3.11 and FAILS on any skip — but it is NOT in `check`'s `needs`
  (`.github/workflows/ci.yml:117-118, :446`), so a red browser proof does not block a merge by itself (by ci.yml's own comment at :80 the `test` matrix collects and SKIPS the playwright modules).
- Costs measured here: the four named browser tests 4-5 s; eight page-test files 10 s; `test_lodestar_server.py` (173 tests) under 40 s; the render
  probe (5 states, 4 views, two 23 MB uploads) 17 s.
- A scratch copy of `src` alone runs everything above except the two real-conversion server tests (no `mpxj` beside the copy).

- [18:49Z] RAN p09 (answer sizes), p10 (what a restored document still knows). Sections 7-9 written. STATUS: DONE (return sent after this).
- [18:52Z] RAN p11 (buttons and a select through the form door, the script door and with scripting off). Final corrections applied. STATUS: DONE.

## 7. What stage C must ADD (CONTRACT D5 :884-908; rulings 15 :104-107 and 16 :108-111) — what exists, what does not
NOTHING of D5's page is built: no schedule card, no driving-slack section, no picker, no hidden state, no form route. What exists is the data
and the actions. `text_fields`, `flag_fields`, `guess_mapping` (`reports/schedule_read.py:1543-1548, :1734`) and `left_out_named`
(`web/lodestar_schedule.py:293`) have NO caller in `src` (grep) — stage C is their first.

### 7.1 The schedule card (one per slot that holds a schedule document: the Timeline's, Compare's PRIOR and CURRENT)
Where: `_list_section` (M:1240-1288) and `_two_lists_section` (M:1309-1366); today both print an Excel sentence (`uid_card`, `_slot_info` M:1291-1306).
What the document gives the card (every name exists): `doc.derived == "schedule"`; `doc.schedule` (None: restored from a record, or let go by the
four-schedule bound); `doc.mapping` (`FieldMapping(lane, include, extras)` — field KEYS); `doc.extra_fields` (`(key, label)` in selection order);
`doc.items`; `doc.left_out` (`(Unique ID, reason)`); `doc.source`; `doc.problems` / `doc.notes`.
- **Swimlane field** — `text_fields(schedule)`: the file's DEFINED Text1-Text30, in number order; `FieldDef.label` is already "alias first":
  `"IPT/ SUB (Text9)"`, plain `"Text1"` with no alias (`_custom_field`, schedule_read.py:858-863). On the SSI pair 27 of 30 are defined; 19 of the
  29 fixtures define NONE (out/p01_fields.txt) — an empty list needs its own plain line. The longest label there, "Schedule Integrity Check Notes
  (SSI Tools) (Text2)", is 295 px in the rail's 13-px face against 241 px of room in a closed rail select (287 px wide): the "(Text2)" tail — the part
  that says WHICH field — is what gets cut (probe p07). The link picker's answer to the same problem is a `title` per option (M:1441, :1459).
- **Include flag** — `flag_fields(schedule)`: the defined Flag1-Flag20 (16 on the SSI pair; 25 of the 29 fixtures define none). The ACTION is wider
  than the offer: `lane` may be ANY field key and `include` any `flag` OR `bool` field (`_check`, lodestar_schedule.py:427-434 — `std:WBS` /
  `std:Active` worked in probe p04). D5 / G35 want the narrow offer; the backstop stays general.
- **Add a field** — `schedule.fields`: the standard fields the file carries (48 on the SSI file), then the custom ones (83), each
  `FieldDef(key, label, kind, group)`; NOT Unique ID, Name, Start, Finish (G34 — all four are carried and the action ACCEPTS them today: B9's open
  item 3), not a field already chosen (the action refuses a duplicate: "An extra field was chosen twice; each is shown once."), and none once six are
  chosen ("At most 6 extra fields can be shown at once; 7 were chosen."). 127 options a slot on the SSI file: 7.4 KB of markup.
- **Chips** — `doc.extra_fields`; each chip's remove is a form carrying the WHOLE mapping without it (section 2). `.ls-chip` exists (css :278, the
  link type's chip).
- **The counts line** — drawn = `len(doc.items)`; left out = the DISTINCT Unique IDs of `doc.left_out` (one entry per (task, reason): G45 c); flagged
  = their sum. The SSI pair under the rendered mapping: 25 flagged · 23 drawn · 2 left out (probe p08). "Drawn" is not "on the slide": the layout
  may still leave rows OFF — a different term, a different notice (`_left_off_notices`, M:252-259).
- **Left-out tasks by name (page only)** — `left_out_named(doc)` -> `(Unique ID, name, reason)`: here `(150, '7cu6…', 'lane'), (157, 'DYCf…', 'lane')`.
  NO renderer exists: the words "Unique ID 0 — the project summary task" and "(no name)" are in no `src` file (grep; G51.md:309). Task 0 comes
  back with `""` for its name under EVERY reason it has (`(0, "", "lane"), …, (0, "", "project")` — `tests/reports/test_schedule_task0.py`), so a
  renderer that prints "(no name)" for an empty name prints a FALSE line for task 0 unless it groups by Unique ID and looks for the `project` reason
  first. After a restore the function answers `()`: the card has Unique IDs and reasons only (probe p10). B11's brief also claims these words
  ("OWED TO B11", item 1) — one owner must be named before C writes them.
- **Unmapped** — the state every upload starts in. The card is the only place the fields can be chosen; today MAIN says "No list loaded — drop an
  Excel list…" (S1) and the document's own note is shown nowhere.
- **Restored / schedule not held** — the document still holds its mapping KEYS (`ext:188743749`: no label to show), the extras' LABELS, the left-out
  pairs and the whole slack state (probe p10); every select needs the file again, and the page says so only when an action is refused.
- **A second Compare slot** — built: `reuse_mapping` + `adopt` (A:362-374); the card only has to show the mapping the document already holds.
- **An Excel list** — no card: hidden, one plain line (ruling 15). The slot's "Layout" select (M:1234-1237) is read on the WORKBOOK path only
  (A:190, :225, :232; `_schedule_loaded` ignores it) and is one form with the file input.

### 7.2 The driving-slack section (Compare; shown whole only with a schedule document in BOTH slots)
- State to show: `doc.slack` = `SlackInfo(target, show_slack, show_change, target_name, per_day, refusal, notes)` in EACH document (identical copies
  of the first three; the rest per side). Today the page shows none of it (S3c).
- **Target** — field `target`: 1-10 ASCII digits sets, empty clears (`_UNIQUE_ID`, A:75; `"152 — Design review"`, an eleven-digit number and
  non-ASCII digits are refused: "The driving-slack target must be a task's Unique ID — a whole number such as 152. Nothing changed."). So a list to
  pick from must put the BARE Unique ID in the option's value and the name in its label.
  The list of the CURRENT schedule's tasks waits on the lead's Law-1 ruling (R-L1). Two facts for it:
  (1) THE RAIL IS THE UNIT OF REPAINT. Every studio call answers the whole state with `regions.main` and `regions.rail` (S `_studio` :715-725) and
  the script swaps both (J:111). One answer for the rendered pair is 98,404 bytes (main 31,182 · rail 23,311 · layout 37,579). The CURRENT
  schedule's 2,126 tasks as an option list are 125,006 bytes (59 B a task with these 20-character names; 11.8 MB at the 200,000-task cap): rendered
  into the rail they more than double EVERY answer — each title edit, each scrubber commit, each tab switch (probe p09).
  (2) "In the page's HTML" is also "in `/api/state`": the rail's HTML is served by `GET /onepager-compare` AND by `GET /api/state?page=compare`
  (`regions.rail`) AND by every `POST /api/*` answer.
  Task 0 in such a list would carry the Title as its name (G51.md:313) — "Unique ID 0" there, or left out (a summary target is refused anyway).
- **The target's name** — `slack.target_name` is `""` for a target that is not a drawn row (G49: target 150, a left-out task, sets with refusal `""`
  and name `""`: probe p08); the page alone may name it, reading the held schedule itself — never the reader's made-up "Task N".
- **Why slack cannot be shown** — `slack.refusal` is a KIND (unknown, summary, inactive, undated, lag, cycle, unsolved, date), per side. NO function
  turns a kind into a sentence: the live sentences are built with their Unique IDs inside `driving_slack` (`reports/schedule_slack.py:303-430`) and
  `_with_state` keeps `refusal.kind` alone (lodestar_schedule.py:509-511). G23 asks for ONE function, the one a restore calls too — to write.
  The notes have theirs: `schedule_slack.note_sentence(kind, count)` (:89); the two-day-lengths note: `onepager_compare.slack_day_note` (:380).
- **The two switches** — `show`, `change`: `on` / `off`, absent keeps (A:622-661). The checkbox trap of section 2 lives here. (An A1 checkbox
  style exists — `.aismat-check`, css :57-61, used once, on the launch page — but no studio form uses one.)
- **Mixed pair** (S4): the schedule document keeps the state and the drawer keeps its three columns; SET and both switches are refused, CLEAR is
  accepted (G39). So when the section's controls are hidden (ruling 15), a target a document still holds needs its "clear" offered.
- **Restored pair** (S5): SET refused (needs both files), the switches and the clear work.
- **Timeline**: `target` / `slack` are refused there ("Driving slack is the Compare page's…").
- The rail shows "2 · Shape the slide" / links / exports only for `kind == "slide"` (M:1676-1680). Two UNMAPPED schedules on Compare are
  `kind == "unusable"` — MAIN says "Both lists are empty of usable rows — nothing to compare.", no notice, no Shape / Links / Export section — and a
  target can be SET there ("Driving-slack target set: Unique ID 26.": executed), so neither the card nor the section can hang on `kind`.

### 7.3 The delta-basis picker (ruling 16) — nothing built (grep `basis`, `Finish Variance`: no code); the numbers are C-M3's
Page side only: a choice of ONE date field of the same schedule (33 date-kind fields on the SSI file), per schedule document; hidden for an Excel
list, with its line. If the choice rides in `FieldMapping`, every `mapping` form must carry it (the whole-mapping rule); wherever it lives it must
be IN THE DOCUMENT to be undone, swapped, snapshotted and restored (section 3, Undo).

### 7.4 The plumbing any of it needs
- `server._FORM_ROUTES` (:212-228): `/onepager/mapping`, `/onepager-compare/mapping`, `/onepager-compare/target`, `/onepager-compare/slack`
  (worked as plain forms in probe p04); `_LANDING` anchors if a no-script change should land on its card.
- `lodestar_studio.js`: the three keys in `API` (:287) — and the anchor of `test_mutation_a_studio_that_lets_forms_post_navigates` with them;
  a `change` rule for the selects (the title's is `t.form.requestSubmit()`, :318); `restoreRail` (:150-164) for whatever must survive a swap —
  a region swap CLOSES an open `<details>` and DROPS typed, un-submitted text (probe p07: details open True -> False, a typed date -> ""; focus is
  kept by element id). A typed target not yet submitted is lost to the next answer of any other call.
- `accept=".xlsx"` on the two list inputs (M:1264, :1319) and the words that invite an Excel list only (the drop zones, "Choose the PRIOR list",
  the tour's first step, the palette's "Load a list") — G32's invitation is B11's in flight: settle who edits which line.
- Tests: a schedule state in the contrast sweep; `_Forms` taught checkboxes / repeats / buttons, or a real no-script browser test; the two doors
  compared for the schedule actions; the pins of section 5.
- Registrations for a NEW `web/lodestar_*.py` module: `LAYER_ORDER` and the view-layer list in `tests/web/test_monolith_split_contract.py`
  (:128-146, :200-212; `test_every_lodestar_web_module_is_layered_below_the_session`), `tools/lodestar/build_lodestar.py::MODULES` (:41-), the
  E501 exemption in `pyproject.toml` (:190-195), the archive's member count (58 -> 59 at B8); the lead rebuilds the archive.

## 8. Surprises (what the planner must not get wrong)
1. A real upload lands on a page that says "No list loaded — drop an Excel list…" and offers no way to choose the fields its own toast asks for (S1).
2. The checkbox trap has TWO halves: the server keeps the FIRST of a repeated field, the script the LAST — a checkbox with its hidden "off" after it
   works with scripting off and turns the switch OFF with scripting on (executed). Every on/off control of today's page is a button or a radio.
3. The no-script test oracle (`_Forms`) cannot see a checkbox, a repeated name or a second button — it would "prove" a broken form.
4. The mapping body is the WHOLE mapping: a form that sends one field empties the rest (executed: the slide went to 0 items).
5. With scripting off the slide is not painted and the DATA drawer cannot be opened: what a control needs the analyst to read must be in the rail / main HTML.
6. The rail is re-rendered and re-sent on every call: a task list in it doubles every answer at 2,126 tasks, and is in `/api/state` too.
7. The contrast sweep never loads a schedule: the new card would ship unmeasured in all four views unless a schedule state is added.
8. Only one existing pin MUST move (the `API` anchor); the other reds (10 + 5 + 1) come from re-using `ls-slot-info` / `ls-file-sub` or growing
   `loaded` — avoidable by naming.
9. No kind -> sentence function exists for a slack refusal, and no renderer for the left-out names: both sentences are stage C's to write (or
   B11's — B11's brief claims the left-out words).
10. B11 (the words) is in flight on the same functions (`_slot_info`, the file card, the notices' titles, the empty states): at 18:45Z its
    worktree held one new test file and no `src` change. This map is of `0fa9be0a`; re-read those functions after B11 lands.
11. The file dialog filters to `.xlsx` (`accept`): an analyst who clicks "Choose a file" cannot see their .mpp.
12. A target and both switches set by a hand-made request are INVISIBLE on the page (log and drawer aside), and stay in a mixed pair's schedule
    document with no control to clear them.

## 9. UNVERIFIED / not read
- NOT READ: `static/lodestar_slide.js` (the painter, 443 lines), `lodestar_launch.py/.js/.css`, `lodestar_icons.py` beyond its names,
  `lodestar/intake.py`, `mpp_bridge.py`, `__main__.py`, `lodestar_tokens.css`'s values, `lodestar_studio.css` beyond the rules cited; the notes
  B8.md, B6.md, B4.md, G51.md, B10.md, session5 B2.md, B3.md were GREPPED for the page, not read whole (B9.md, B9-verify.md, B9fix.md read whole).
- A native `.mpp` through the page (the bridge + Java): not run by me — MS Project XML only (the same route after the conversion).
- The three other views were SHOT (S3c bright / contrast / console) and the `data-theme` switch confirmed; I LOOKED at Dark, Bright and the
  900-px shot only (High contrast and Console: shot, not looked at). No contrast was measured on any schedule state (there is nothing new to measure yet).
- Real browsers other than this Chromium; a real no-script user agent (`java_script_enabled=False` is Chromium's own switch).
- Whether any guard scans `lodestar_studio.css` for colour literals: none found by grep of the nine test files that name the sheet.
- The pin experiment ran eight page-test files, four browser tests and (for the routes) `test_lodestar_server.py` — not the whole suite, and not the
  other 51 tests of the studio browser module: a pin outside those files is not excluded.
- B11's final words: not known (in flight).
