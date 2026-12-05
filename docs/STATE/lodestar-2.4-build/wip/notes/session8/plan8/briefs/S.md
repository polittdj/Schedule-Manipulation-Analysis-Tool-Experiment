# Brief S — the script: three verbs, auto selects, no choice ever dropped, a swap that keeps what is open and where the keyboard stands, a drop on a card, the tour only over a slide (group G2)

Your id: `S`. Group G2 beside W (it shares none of your files); after G1 (D, A, P1) is carried in. P2 (G3) inherits your two page files.
CONTRACT parts: D5 (last bullet: "every control is a working form without scripting" — the script is an ENHANCEMENT), R-L1 (2), (7).
Stage C's core left the script untouched: with scripting on, its new forms NAVIGATE (a full page load per press); a choice made while a
call is in flight is dropped; a swap forgets a closed card, typed text and focus; a file dropped on a card is refused.

## You OWN
`src/schedule_forensics/web/static/lodestar_studio.js`; `tests/lodestar/test_lodestar_studio_browser.py`;
`src/schedule_forensics/web/lodestar_studio.py` and `src/schedule_forensics/web/static/lodestar_studio.css` — for the HOOKS below only
(attributes and ids; no sentence, no new control); `tests/lodestar/test_lodestar_studio_schedule_controls.py` (pins by name; you may add
no-browser tests there).

## IN (anchors by name in the script: `var API`, `act`, `commitToday` / `flushPendingToday` — your model for 3 —, `upload`, `swap`,
## `apply`, the `submit` and `change` listeners, `zoneOf` and the `drop` listener, `maybeAutoTour`, `scrubByKey` — your model for 2)
1. **The verbs.** `API` gains `mapping`, `target`, `slack`: their forms post as live calls (the path's last segment is the action, the
   fields the body). Stage C's one-button forms do not ride on `ev.submitter` (their fields are hidden inputs). **The body keeps the
   FIRST value of a repeated field name, as the form door does** (attack SK8L-04: the `submit` listener's
   `fd.forEach(function (v, k) { … fields[k] = v; })` keeps the LAST, `server._form` keeps `v[0]` — one form could mean two things with
   scripting on and off; the page's rules forbid a repeat, so this is latent: fix it in the listener, `if (!(k in fields))`).
2. **Auto selects (attack SKC3-02).** Hooks: `data-ls-auto` on each card's swimlane, include-flag and "Add a field" selects; their
   buttons ("Apply fields", "Add field") gain `data-ls-nojs` (the page's convention, `.js [data-ls-nojs]{display:none!important}`, as the
   title form's Apply — lead question L-a; with scripting off they submit as today). A POINTER choice commits at once; a KEYBOARD change
   commits on blur or Enter, ONCE, if it differs from the value the server rendered (three ArrowDown are not three undo steps). NOT on
   P2's coming target picker (no auto-submit there).
3. **The queue (attack SKC3-02).** `act()` drops any call made while busy (`if (view.busy && action !== "preview") return …`). Keep the
   LATEST submission per form and send it when the answer lands, in the order the forms were first submitted (as `pendingToday` does).
   Key: the form's `id`. Hooks: every schedule form gets a stable id — today none has one (planner's probe p3: "8 | with an id: 0") —
   `lsFieldsForm<Sfx>`, `lsAddForm<Sfx>`, `lsRmForm<Sfx>-<hex of key>`, `lsTargetForm`, `lsTargetClearForm`, `lsShowForm`,
   `lsChangeForm` (`<Sfx>` = "", "Prior", "Current"). A schedule form with NO id is never queued under `undefined`: it is sent as
   today and the no-browser test below names it (P2 adds `lsTakeForm<Sfx>` and `lsTargetPickForm` in G3: attack SK8A-05). Upload, undo,
   redo and quit keep today's behaviour. **An upload and the queue (Crest-law1, read, not run; the reviser read `upload()`: it sets the
   form's `is-busy` class and never `view.busy`):** a choice queued for a slot must not land on a file that replaced it — when an upload
   to that slot (or a clear, or an undo / redo) is sent, drop that slot's queued choices with one toast saying so (LAW 1 — the lead's model checks this: the toast names the action and
   the slot, never a field's label or a task). Test it. A queued choice that can no
   longer be sent (the page was left) is said in a toast — never lost without a word.
4. **The swap keeps what the analyst left (attack SKC3-03).** By element id: the open / closed state of every `details[data-ls-keep]`
   (the server renders a card open: one the analyst closed stays closed); the typed value of every `input[data-ls-keep]` whose server
   value did not change; FOCUS — on the same id, else on the id the focused control named in `data-ls-focus-next` (read BEFORE the
   swap), else unchanged. Hooks: `data-ls-focus-next` on each chip's "Remove …" (the next chip's button, else the card's add select,
   else its swimlane select) and on "Clear the target" (`lsTarget` when the box stands, else the section's first control). Undo's "never
   while typing" stays.
5. **A drop on a card (attack SKC3-13; stage C's core finding 2).** The card stays NO drop zone (`upload(form, file)` builds
   `new FormData(form)` and would throw on a non-form). A drop inside `.ls-sched[data-ls-slot]` (the card carries `data-ls-slot`: p3)
   uploads through its slot's form, found by a FIXED table `{list: "lsDrop", prior: "lsSlotPrior", current: "lsSlotCurrent"}` — never
   by a selector built from the attribute's text; `upload` still takes a FORM.
6. **The tour starts by itself over the session's first SLIDE (attack SKC3-09).** Today it opens over an unmapped .mpp: the upload's
   answer carries `label = 'Schedule loaded: March.xml'`, `kind = unusable` (planner's probe p5), and `maybeAutoTour` fires on
   `st.label`. Make it wait for `kind === "slide"` on the Timeline — after an upload, the example, or a live `mapping` call (lead
   question L-b). No new step, no new demo, no palette command (`len(TOUR) == 7`).

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_studio_browser.py`; a slow answer is a server HELD BY AN EVENT, never a sleep)
- `test_a_schedule_form_is_a_live_call_with_scripting_on[mapping|target|slack]` — no navigation, a `POST /api/<verb>`, the state changed.
  RED today (it navigates).
- `test_a_one_button_form_with_a_hidden_field_posts_it_without_a_submitter` (`SubmitEvent.prototype.submitter` made undefined).
- `test_a_pointer_choice_on_an_auto_select_is_one_call_at_once`
- `test_arrow_keys_on_an_auto_select_are_one_step_on_blur_or_enter` — three ArrowDown: no call; blur: ONE call, ONE log step.
- `test_an_auto_selects_button_is_hidden_with_scripting_on_and_submits_with_it_off`
- `test_a_choice_made_while_a_call_is_in_flight_is_not_lost` — RED today.
- `test_the_latest_of_two_submissions_of_one_form_wins_while_busy`
- `test_an_open_panel_a_closed_card_and_unsent_text_survive_a_swap` — RED today.
- `test_focus_stays_in_the_card_after_a_control_that_is_gone[a-chip|the-clear]`, `test_focus_stays_on_a_switch_after_it_flips` — keyboard
  only; RED today (BODY).
- `test_a_file_dropped_on_a_slots_card_lands_in_that_slot[list|prior|current]` — a real `drop` event with a File. RED today.
- `test_the_tour_opens_over_the_first_slide_and_never_over_a_schedule_with_no_fields_chosen` — RED today.
- `test_a_choice_queued_before_an_upload_to_its_slot_is_dropped_with_a_word` — RED today? Execute first (today nothing is queued, so
  the choice is LOST silently: red on the toast).
- `test_a_repeated_field_name_posts_its_first_value_as_the_form_does` (a form with a repeated hidden field, built in the test page) —
  RED today (the script sends the last).
`tests/lodestar/test_lodestar_studio_schedule_controls.py` (no browser: it blocks a merge):
- `test_every_schedule_form_has_a_stable_id_and_every_control_that_vanishes_names_where_focus_goes` — RED today.

## Pins
MOVE BY NAME: `test_lodestar_studio_browser.py::test_mutation_a_studio_that_lets_forms_post_navigates` — its anchor is the literal
`var API = { title: 1, window: 1, today: 1, clear: 1, links: 1, swap: 1, example: 1, risks: 1 };`: retype it; the claim is unchanged.
MUST HOLD: the rest of that file (`test_ctrl_z_undoes_and_ctrl_shift_z_redoes_but_never_while_typing`, `test_a_whole_session_of_edits_is_one_page_load`,
the "STEP 2 OF 7" pins — an Excel list draws a slide at once, so the tour still starts there); `test_lodestar_frame_browser.py`;
`test_lodestar_surface_uid.py` (`len(studio.TOUR) == 7`); every test of the C-core file (its reader posts the forms as a no-script browser
does); `tests/lodestar/test_lodestar_page_hygiene*.py` (P1's: the no-script page must keep every control alive).

## Mutants (at most 3)
`API` without `slack`; the queue keeping the FIRST of two submissions of one form; the swap restoring focus by id alone.

## Gate (after the common gate), one process at a time
`node --check src/schedule_forensics/web/static/lodestar_studio.js`; `tests/lodestar/test_lodestar_studio_schedule_controls.py
tests/lodestar/test_lodestar_studio_api.py tests/lodestar/test_lodestar_surface_uid.py tests/lodestar/test_lodestar_page_hygiene.py`;
(browser) `tests/lodestar/test_lodestar_studio_browser.py`; (browser) `tests/lodestar/test_lodestar_frame_browser.py`; (browser)
`tests/lodestar/test_lodestar_page_hygiene_browser.py`; `tests/lodestar/test_lodestar_schedule_words.py` (hold; not yours — attack SK8A-06: B11's census READS THE SCRIPT, `:1797-1803` at
89e70076: it pins `"The file was not loaded."` and `"Drop the file onto the PRIOR or the CURRENT slot — the page never guesses which is
which."`, and `hits(canon(script)) == []` — so every sentence you add to the script (the queue's toast, the drop's) carries none of
"row", "column", "sheet", "skipped", "usable", "workbook", "The list was not loaded"; W owns that file in G2: if your sentence needs a
`TABLE` entry, STOP and report). 3.10: the
archive's server serves the new script and a page whose forms carry the ids. REBUILD NEEDED (the script is an archive member).
UNVERIFIED, say so: a closed select on an arrow key in Chrome / Edge on Windows and macOS (headless Chromium on Linux here).

## Renders (SAVE four, LOOK at four)
Dark, scripting on: Timeline unmapped schedule; Timeline mapped with three chips; Compare mapped pair with a target. And the first of
them in Bright. Is anything left where the hidden buttons stood (a gap, a misaligned select)?

## Return adds
One sentence each: the select's commit rule; the queue's rule; the swap's keep rule (state, text, focus); the drop table; the tour's trigger.

## Common to every brief of the rest of stage C (part of THIS brief: read it)
B = `/tmp/claude-0/s/422178489013/scratchpad/build`. Read FIRST `$B/COMMON-S8.md`, then `docs/STATE/lodestar-2.4-build/STAGE-RULES.md`,
then the CONTRACT parts named above (`docs/STATE/lodestar-2.4-build/CONTRACT.md`). The plan you belong to, with what stage C's core
already built (its table (a)): `$B/plan8/REST-OF-C-PLAN.md`. Everything there and here is TESTIMONY: the tree is the truth.
- CHECKOUT: `$B/wt/<your id>`, a worktree the LEAD makes, detached at the head the lead names when it launches you (your group's
  predecessors carried in). Absent, or not at that head: STOP and say so. Edit ONLY there, ONLY the files you OWN. A file you find you
  must touch and do not own (a pin included): STOP, say so in your return. Never `git add/commit/push/stash/checkout/reset`.
- IMPORT TRAP: every python / pytest / mypy is `cd $B/wt/<id> || exit 1; PYTHONPATH=$B/wt/<id>/src python …`; prove it once in notes.
- NOTES `$B/notes/<id>.md`, AS YOU GO (done / each red-green pair with command and summary line / in progress / exact next step /
  UNVERIFIED). Scratch `$B/scratch/<id>/`. If your notes already exist a predecessor was stopped: read them, verify by running, continue.
- QC-3 FIRST, before any edit: find every anchor below BY NAME in your worktree; write down the assumptions your part rests on; attack
  each with an executed check on the unchanged worktree; record what fell. A premise that falls changes your build: say so.
- THE PAGE'S RULES (stage C's, kept): no checkbox; a one-button control is a form with HIDDEN field(s) and ONE submit button that carries
  NO name and whose accessible name says what it acts on; no form carries two successful controls of one name; no control uses `form=`;
  a card is a sibling of its slot's upload form; what turns an option ON or SETS it is hidden where it cannot work (ONE plain line,
  `ls-plain` with `data-ls-stands-for`), what turns it OFF or CLEARS it stays wherever a document holds the state; only `action=clear`
  clears a target; `mapping` keeps what a body does not name; every attribute that carries a key, a label or a name is QUOTED and
  escaped (`html.escape(…, quote=True)`; a key holds spaces and `%`); every control you add has a stable `id` and its `data-ls-option`;
  colours only from tokens; no new class declares `visibility` (the print rule hides the rail by it); no new key of `/api/state`, no
  growth of its `loaded` object, no new session attribute; the tour stays 7 steps; archive members stay std-lib only and Python 3.10.
- LAW 1 (marked "LAW 1 — the lead's model checks this" where an item touches it): a log label, a toast and a sentence that leaves carry
  the action, the slot and at most a Unique ID — never a field's alias, a task's name or a value. PAGE-ONLY (never an export, the record,
  a log label or a print): a left-out task's name (G35), the name of a target that is not drawn (G49), a field's label in a picker.
  NEVER anywhere: a standing list of the schedule's tasks; the Title, Subject, Author, Company, Manager, Category, Keywords, Comments,
  the project Name; a task's Notes. LAW 2: a missing value is an em dash on the page and an EMPTY cell in Excel, never 0.
- B11's CENSUS (`tests/lodestar/test_lodestar_schedule_words.py`) reads the SOURCE: a function of a sentence module whose literal holds
  "row", "column", "sheet", "skipped" or "usable" must be typed in its `TABLE`, and a typed function that no longer carries one is red
  too. Write without those words ("tasks", "fields", "the tables", "blank"). A schedule is not "a list" and holds no "rows" (the lead's
  ruling on B11's V3). Only the sub-stage that OWNS the census file may change its `TABLE`.
- AN EXCEL LIST'S WORLD DOES NOT MOVE: `tests/reports/test_record_2_2.py` is the tripwire (red = STOP).
- RED BEFORE GREEN: every test you add or re-pin is SEEN failing in the state where its claim is false (command + summary line in your
  notes). At most 3 mutants of your own, each in a scratch COPY, each red BY NAME. Never skip, delete or loosen a test. A pin moves by
  name, for a stated reason.
- THE GATE (your brief adds its files): ONE pytest process at a time, `python -u -m pytest <files> -q -p no:cacheprovider`, the summary
  line read; whole-tree `python -m ruff check .` and `python -m ruff format --check .`; `python -m mypy src/`; `bandit -q -r src` (only a
  non-zero exit fails); `node --check <file>` for each `.js` you touched. If you touched an archive member: `python tools/lodestar/
  build_lodestar.py` INSIDE YOUR WORKTREE, then `tests/lodestar/test_lodestar_pyz.py` and, with `LODESTAR_PYTHON310=/root/.local/share/uv/
  python/cpython-3.10-linux-x86_64-gnu/bin/python3.10`, `tests/lodestar/test_lodestar_py310.py`; and a std-lib probe under that 3.10
  with `PYTHONPATH=<wt>/lodestar/LODESTAR.pyz` that exercises what you changed. Say "REBUILD NEEDED" all the same (the lead rebuilds).
  The rebuilt `lodestar/LODESTAR.pyz` in your worktree is YOUR TEST ARTIFACT ONLY (attack SK8A-07: every source sub-stage of a group
  rewrites that one tracked file): the lead carries in your `src/` and `tests/` changes, NEVER your `.pyz`, and rebuilds once per group.
  Environment-only reds (red on the pristine tree too): the two `pdfdetach` tests of `tests/reports/test_pdf_export.py`;
  `tests/web/test_onepager_caption_browser.py::…[3]` / `[40]`.
- RENDERS: a browser through `tests/web/browser_chrome.chrome_kwargs()`, ONE at a time; four views (Dark, Bright, High contrast,
  Console) with scripting on, Dark only with scripting off (a no-script page has one view); save under `$B/scratch/<id>/shots/`; LOOK
  (Read tool) only at your brief's budget and write what you saw. No port 8797-8813, not 47931.
- FIXTURES: hand-built MS Project XML in the test (the C-core file's `plan()` is the model: `tests/lodestar/test_lodestar_studio_schedule_
  controls.py`; a test module may import another by bare name — `test_lodestar_py310.py` does). NEVER a new file under `tests/fixtures/`
  (a new `<Project>` there moves the corpus pin `(29, 2141)`). Two day lengths: CURRENT's `<ToTime>17:00:00</ToTime>` → `19:00:00`
  gives per_day 480 / 600 (the planner's probe `$B/scratch/Crest-plan/probes/p1_notbuilt.py`).
- RETURN (under 300 words): status; what was built (names); each red / green pair (command + summary line); pins moved (file::test, old
  → new, why); the tripwire's line; mutants; renders looked at (how many, what you saw); files changed; "REBUILD NEEDED"; the gate's
  lines; what fell in your QC-3; UNVERIFIED; findings for the lead. Your brief may add to it.

## The lead's rulings (2026-12-05 05:39Z)
Read `$B/plan8/LEAD-RULINGS-8.md` before you build: every default of the plan's L-a … L-k stands as written there; the C-core test file now holds 50 ids (a lead test was added: `::test_a_task_left_out_for_two_reasons_is_counted_once`).

---
## GROUP 1 AS THE LEAD CARRIED IT IN (your worktree's head holds it — read this before your QC-3)

Your worktree is detached at the head the lead names in your prompt: group 1 (D, A, P1) is IN it. Where this block and the brief above
disagree about what the tree holds, THE TREE WINS — find every anchor by name, and say in your return what moved.

- **D (`lodestar/server.py`)**: a GET or HEAD whose `Sec-Fetch-Site` is `cross-site` or `same-site` is answered ONLY as a navigation
  (`Sec-Fetch-Mode: navigate`, `Sec-Fetch-Dest: document`) to a path of `PAGE_PATHS` (`/`, `/launch`, `/onepager`, `/onepager-compare`);
  anything else is 403 "cross-site request refused". A studio call whose JSON names a field twice is 400 "a request field is repeated".
  `_bind_options(os_name)`; `LodestarServer.allow_reuse_address = False`. The page's OWN requests (same-origin) are untouched.
- **A (`web/lodestar_actions.py`)**: a schedule dropped on a slot that holds a schedule document KEEPS that document's fields where the
  new file carries them (A1) — the sentence: "Read <file>: N tasks. It keeps the replaced schedule's swimlane field and include flag and
  its 2 extra fields."; so a `mapping` call after such a drop that names the same fields changes nothing and logs NO step. The log label
  of a mapping change that changes ONE part is its kind: "Swimlane field chosen" / "Include flag chosen" / "A field added" / "A field
  removed" (Compare: "CURRENT: a field added" …); several parts, a field cleared or the extras re-ordered: "Schedule fields changed" /
  "CURRENT schedule fields changed". The mapping toast says "N tasks selected" (not "drawn"). A target takes 1-18 digits; its toast adds
  each refusing side's sentence. "Show the change" ON is refused while the pair counts a working day differently (`_DAY_LENGTHS`).
  `clear`: "Schedule cleared"; Compare: "Both schedules cleared" (two schedules), "Both slots cleared" (a schedule beside an Excel list
  or an empty slot); with no schedule on the page an Excel list keeps "List cleared" / "Both lists cleared" (a list beside an empty slot too).
- **P1 (`web/lodestar_shell.py`, `lodestar_launch.py`, `lodestar_studio.py`, `static/lodestar_studio.css`)**: `translate="no"` and
  `NO_TRANSLATE` on every page; `spellcheck=false writingsuggestions=false` on `lsPaletteQ` and `lsTitle`; `data-ls-jsonly` on the five
  script-only controls (Dismiss, explain, data, full, `#lsPrint`) — hidden by `.no-js [data-ls-jsonly]`; `.no-js #lsData[hidden]
  {display:block!important}`; the upload forms' layout select is labelled "Excel layout"; `_SCHEDULE_LEAVES_OFF`, `window_head(…, said=)`,
  `_panel(model, said)`, `_left_off_titled(found, said)` ("Tasks left off the slide — N" for schedules), the Timeline drawer's caption
  "Selected tasks — …" for a schedule; `main_region` hands `_panel` the page's words. NEW test files: `tests/lodestar/
  test_lodestar_page_hygiene.py`, `tests/lodestar/test_lodestar_page_hygiene_browser.py` (they assert the five `data-ls-jsonly` controls
  and that no control is dead with scripting off — a control you add or change must keep them green).
- **The census file (`tests/lodestar/test_lodestar_schedule_words.py`)**: `TABLE` types `web.lodestar_studio._panel` as HELPER; the
  sentence test gained the case `window-empty`; NEW `test_each_pages_toolbar_speaks_of_its_own_document[schedule|excel]` and
  `test_a_mixed_pair_keeps_the_excel_words_of_the_studios_own_sentences[…]`; `_let_go_session` now undoes UNTIL the first schedule is back
  (not a counted eight) because of A1.
- **Still said of a pair of schedules, and NOT yours unless your brief names it** (P2 owns them in G3): the Compare drawer's caption
  opens "Compared rows —" (and is cut off by `nowrap`); the slot heading "1 · The two lists".
- The group head's archive is `lodestar/LODESTAR.pyz` as committed; the regression set is green on it.
