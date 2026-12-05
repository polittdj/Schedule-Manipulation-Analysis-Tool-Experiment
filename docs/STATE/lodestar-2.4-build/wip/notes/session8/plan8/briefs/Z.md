# Brief Z — the WHOLE PAGE, tests and findings (stage C's C10 and C0's rest): every option in every state, every visible control with scripting off, the two doors, the passive and the POST surface, print, the keyboard, the four views, the ways out, the weight (group G4)

Your id: `Z`. Group G4, alone, on the tree with D, A, P1, S, W and P2 in. You did not build the page: try to REFUTE it. You change NO
file under `src/`: a defect goes to the lead with its reproducer; a proof of yours that is red on the tree as built is a FINDING — keep
it out of the files and hand over the reproducer.
CONTRACT parts: the operator's ask; rulings 2, 3, 8, 11, 12, 13, 15, 17; D5 EVERY sentence; D7; G7, G35, G38, G39, G49, G50, G51;
R-L1 (1)-(7). The plan `$B/plan8/REST-OF-C-PLAN.md` — its table (a) is your checklist (each row PROVEN by a test of yours, REFUTED with
a reproducer, or UNVERIFIED with why). Session 7's plan `docs/STATE/lodestar-2.4-build/wip/notes/session7/plan/STAGE-C-PLAN.md` §3 rows
26-55 (the defects its attack found before anything was built): say of each whether it is GONE from the page as built.
SEAM (the lead may cut you in two): Z-a = items 1-4 and 7 (no browser; the helper first) | Z-b = items 5, 6 and 8 (browser; imports Z-a's helper).

## You OWN (all NEW)
`tests/lodestar/schedule_page.py` (a helper imported by bare name, as `lodestar_probe` is: the fixture schedules, the states registry,
the reader), `tests/lodestar/test_lodestar_schedule_page.py` (NO browser), `tests/lodestar/test_lodestar_schedule_page_browser.py`
(browser: it holds `.chromium.launch(` so `tools/browser_modules.py` puts it in CI's browser job; `tests/guards/test_browser_resolver.py`
must stay green). You may IMPORT from the C-core file (`test_lodestar_studio_schedule_controls`: `_Reader`, `Form`, `Page`, `Live`,
`plan`), `test_lodestar_studio_browser.py` (`_TEXT_SWEEP`, `VIEWS`) and `test_lodestar_schedule_actions.py`; you edit none of them.

## Build
1. **The fixtures and the states.** Extend the C-core `plan()` in YOUR helper (never under `tests/fixtures/`): the eight other properties
   G35 names (Subject, Author, Company, Manager, Category, Keywords, Comments, the project Name) and a task's Notes, each its own
   SENTINEL; an inactive, an undated, a reversed and a nameless task, one with two reasons; an elapsed-duration task; a 10-hour variant
   (two day lengths); a file with NO Text and NO Flag field; the five marks `Area & "Team" <b>'s` on a drawn name, a left-out name and a
   not-drawn target's name. A registry `STATES`, each state brought about through the REAL routes of a live in-process server — Timeline:
   empty, an Excel list, a schedule unmapped, mapped, restored, one with no Flag field; Compare: empty, two Excel lists, a schedule beside
   an empty slot (each side; it holds NO target and NO switch — that state is unreachable through the routes, attack SK8L-05: the
   reviser's `p_empty.py`, "X1 CURRENT only: target -> 303 … slack: [None, (None, False)]"; the registry asserts the refusal instead),
   beside an Excel list (each side), the mixed pair HOLDING a target and both switches ON (reached from a schedule pair holding them,
   one slot then replaced by an Excel list), two unmapped, half-mapped,
   mapped, mapped with a target and both switches, both ON and the target then cleared, restored, PRIOR restored and CURRENT dropped
   again, two day lengths, two day lengths reached AFTER "show the change" was on, rebuilt from a deck that lost its record, a schedule
   the four-schedule bound let go, after a swap, six extras.
2. **The reader held to a browser.** Your helper's `form.body(press)` = the exact pairs a browser with scripting OFF posts when that
   button is pressed (successful controls in tree order; a select's selected option else its first; the pressed button only if named;
   a `disabled` control never) and two outcomes more: "no press" for a disabled button, "posts nothing" for a form with a `required`
   control empty or a value its `pattern` refuses. `test_the_form_reader_posts_what_a_browser_with_scripting_off_posts[<state>]` (browser,
   every POST intercepted by `page.route`, fulfilled 204) — RED first on a hand-built page under the reader with ONE rule broken.
3. **THE CENSUS (ruling 15)** — `test_every_option_is_a_control_or_one_plain_line_in_every_state[<state>-<option>]`, options by their
   `data-ls-option` hooks (`lane include add remove take-fields target-set target-clear show-on show-off change-on change-off`; ON and OFF
   two rows a switch). A TABLE typed in the test — from C-M4 §1 (`docs/STATE/lodestar-2.4-build/wip/notes/session7/maps/C-M4.md`), D5 and
   the rule "what turns ON is hidden where it cannot work; what turns OFF or clears is shown wherever a document holds the state" —
   says per pair: the control, or exactly ONE `ls-plain` line whose `data-ls-stands-for` names the option, or neither; and what the
   action answers when asked anyway by a hand-made POST (done, or refused BY NAME with nothing changed and nothing logged). Never read
   the expected table off the page you judge.
4. **Every control does its job (scripting off)** — `test_every_control_of_every_state_does_its_job_or_says_why[<state>]`: every visible
   interactive element is a form's control or a link (rule (v)); each form, each button, pressed as the reader says → (i) a 303 to its
   own anchor, ONE log step, one undo gives back exactly the session before and a redo the session after; (ii) a 303, nothing changed,
   the refusal's sentence on the page; (iii) a no-op (nothing changed, nothing logged, no banner); (iv) "posts nothing"; (v) "no press".
   Never a 404 / 500, never a silent CHANGE, never two steps. And the STALE form: each form of a page one step old, posted after another
   change, changes only its own field or is refused by name. Run it with nothing else reading the page (a GET takes the one-shot sentence).
5. **The two doors** — `test_a_whole_schedule_session_is_the_same_by_form_and_by_api`: load a pair, choose fields, take the other's fields,
   add and remove an extra, set a target (typed and picked), flip both switches, swap, clear, undo to the start, redo to the end — once
   by the form routes, once by `/api/*`: equal sessions at every step; a body that names a field twice: the form door keeps the first,
   the JSON door refuses it by name.
6. **The surface (R-L1 (2), (7)). LAW 1 — the lead's model checks this.** (a) PASSIVE — `test_a_get_shows_what_the_rule_allows_and_nothing_more[<state>]`
   over both pages, `/api/state` for both and the six exports: ALLOWED on a page — the selected tasks' names, a left-out flagged task's
   name, the not-drawn target's name, the fields' labels; NEVER on a page — an unflagged task's name, a value of a field nobody selected,
   the nine properties, a task's Notes; NEVER in an export — a left-out name, an undrawn target's name, a label of a field nobody
   selected. Every answer `Cache-Control: no-store`. (b) BY POST — `test_what_a_client_with_no_browser_header_can_put_on_a_page`: what
   ONE `mapping` call and ONE `target` call each can bring onto the PAGE (and never into an export), and what NO call ever can (the nine
   properties, Notes). (c) PRINT (browser) — no page-only sentinel visible under print media, scripting on and off. (d) ESCAPING — every
   sink stage C added fed the five marks from the file AND, for an extra's label and a drawn target's name, from a record edited to carry
   them: no element and no attribute is made. (e) A GET from another origin (D's rule) — the one-shot sentence survives.
7. **The ways out and the weight** — `test_no_state_is_without_a_way_out[<state>]` (scripting off, from the page): a held target can be
   cleared; a switch that is ON can be turned off — in a mixed pair, with no target, across two day lengths, restored; a sixth extra
   removed; a schedule not held told to drop its file; a schedule that waits told which fields to choose and no export of its pair
   carrying a comparison. `test_an_answer_for_the_largest_pair_stays_within_its_bound`: the SSI pair, mapped, a target, the picker, the
   left-out list past its cap — bytes and one swap's time against the bound the LEAD states from P2's measurement (ask, do not invent).
8. **The four views and the keyboard (browser)** — C0's sweep over EVERY state, four views with scripting on (asserting
   `dataset.theme`), Dark with scripting off; `test_the_keyboard_alone_runs_the_card_and_the_section` (Tab and Enter only; after each
   control `document.activeElement` is inside the card it acted in; arrow keys on an auto select are no step until blur; a choice made
   while a held call is in flight is in the session when it lands); `test_a_schedule_session_with_scripting_on_is_one_page_load`.
   LOOK at no more than 24 pictures, chosen from states × views the builders did NOT look at (their notes say which).

## Red first
Each proof is SEEN red once before it is trusted, each under a mutant in a scratch COPY of `src`: the census under a plain line removed
and under a [Hide] hidden with no target; the walk under an action patched to log twice; the doors under a form route patched to
another action; the surface under a picker built from every task; print under `.ls-sched{visibility:visible}`; the ways out under the
clear hidden in a mixed pair. (These are your proofs' red runs; at most 3 more mutants of your own choice.)

## Pins
MOVE: none. MUST HOLD: every test of the tree you run.

## Gate
The common gate on your three files; `tests/lodestar/test_lodestar_schedule_page.py`; (browser) `tests/lodestar/test_lodestar_schedule_page_browser.py`;
`tests/guards/test_browser_resolver.py`; then the stage's regression ONCE: `tests/lodestar tests/reports tests/web/test_monolith_split_contract.py
tests/web/test_onepager_matching_notice.py tests/web/test_onepager_compare_page.py -k "not pdfdetach"` with `LODESTAR_PYTHON310` set,
read to its summary line. No archive change: say so.

## Return (under 350 words)
status; the plan's table (a) as a checklist (PROVEN by test / REFUTED with reproducer / UNVERIFIED and why); session 7's rows 26-55 (GONE
or still there, with reproducer); the defects (id, blocks | gap | note, evidence, a proposed fix and its test by name); what you saw in
the views and how many pictures; the sizes; what stage F's README must say (the exposure by GET, by POST and by print; the browser's own
features); UNVERIFIED.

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

---
## GROUP 2 AS THE LEAD CARRIED IT IN (your worktree's head holds groups 1 AND 2 — read this before your QC-3)

Where this block and the brief above disagree about what the tree holds, THE TREE WINS — find every anchor by name, and say in your
return what moved.

- **S (`web/static/lodestar_studio.js`; hooks in `web/lodestar_studio.py`)**: `API` holds `mapping`, `target`, `slack` — a schedule's
  forms are live calls. `_press(…, more=)` carries a button's hooks. Form ids: `lsFieldsForm<Sfx>`, `lsAddForm<Sfx>`, `lsRmForm<Sfx>-<hex
  of key>`, `lsTargetForm`, `lsTargetClearForm`, `lsShowForm`, `lsChangeForm`. `data-ls-auto` on the swimlane, include and "Add a field"
  selects (a pointer choice commits at once; a keyboard change once, on blur or Enter); their buttons `lsApply<Sfx>` / `lsAddGo<Sfx>`
  carry `data-ls-nojs` (hidden with scripting on). `data-ls-focus-next` (a SPACE-SEPARATED list of ids, tried in order) on each chip's
  Remove and on "Clear the target". The queue is keyed by a FORM's `id` (a form with no id is never queued); a choice whose slot's
  schedule is being replaced (undo, redo, clear, swap, example, upload) is NOT sent — `slotsOf(seg, fields)` decides the slot from the
  action and the body's `slot`, so your two new forms must post `slot` as the card's other forms do (take-fields) or be a `target` form
  (the picker). A swap keeps `details[data-ls-keep]` open/closed, the unsent text of `input[data-ls-keep]`, and focus by id. A drop on a
  `.ls-sched[data-ls-slot]` card uploads through its slot's form. The tour opens on the first `kind === "slide"` on the Timeline.
  MUST HOLD with your forms in: `tests/lodestar/test_lodestar_studio_schedule_controls.py::
  test_every_schedule_form_has_a_stable_id_and_every_control_that_vanishes_names_where_focus_goes`, the whole of
  `tests/lodestar/test_lodestar_studio_browser.py` (79), `tests/lodestar/test_lodestar_page_hygiene.py` and `…_browser.py`.
- **W (`reports/onepager.py`, `reports/onepager_compare.py`, `web/onepager.py`, `web/onepager_actions.py`)**: of a schedule, or a pair of
  them: "task(s) matched by Unique ID", "N task(s) run past the date window's edge", "(the selected tasks do not fit one page; …",
  `LEFT_OFF_TASKS_REASON`, "N tasks left off", "N more task", `SUMMARY_COUNTS_ALL_TASKS`, `left_off_notice(lay, said=EXCEL_WORDS)`
  (recognises the note in either wording), `LEFT_OFF_LEAD_TASKS`. The census file gained `_w_sessions` / `_w_census`, `LIST_WORDS`,
  `LIST_WORDS_LATER` and the tests that hold them; its `TABLE`: `legend_chips_note` HELPER; `left_off_subtitle` and
  `build_compare_layout.scene` are gone from it; `SUMMARY_COUNTS_ALL` and `LEFT_OFF_LEAD` are typed "excel:".
- **HANDED TO YOU (in ADDITION to the IN list above; each with its red-first test):**
  10. **The Compare drawer's caption (P1's verifier, P1V-4).** For a PAIR OF SCHEDULES it still opens "Compared rows —": say "Compared
      tasks —" (an Excel pair and a mixed pair keep "Compared rows —" byte for byte); and the caption is cut off by `nowrap` — its last
      words ("… in the PRIOR schedule") can only be read by scrolling the box sideways, for Excel pairs too: let it WRAP (CSS only; no
      word of an Excel caption moves). Test: the census's `LIST_WORDS` gains the phrase (W left "Compared rows —" to you — find how its
      census exempts or lists it, by name, and move it); a browser test that the caption's box is not wider than the drawer at 1440 and
      at 1152 wide. The slot heading "1 · The two lists" STAYS (said of any slot; W's census exempts it by its exact phrase).
  11. **Item 7a is owed**: W left the studio's call of `left_off_notice` on the Excel default (`lodestar_studio._left_off_notices`): pass
      the page's words. W's verifier read (not ran) that the fallback lead `LEFT_OFF_LEAD_TASKS` is unreachable because `size_notes`
      always writes the density lead: EXECUTE that — if it is unreachable, say so with the printed line and add no test that cannot fail.
- The lead's own probe of the rebuilt archive in a real browser, the real `Large Test File` pair: 27 Text fields and 16 Flag fields
  offered; with Text1 and one flag "78 flagged: 22 selected in 2 swimlanes, 56 left out" — a real pair whose picker would hold 22
  options and whose left-out list holds 56 (your cap tests use fixtures; say what the real pair shows if you run it).

---
## GROUP 3 AS THE LEAD CARRIED IT IN (your worktree's head holds groups 1, 2 AND 3 — read this before your QC-3)

Where this block and the brief above disagree about what the tree holds, THE TREE WINS — find every anchor by name, and say in your
return what moved.

- **P2 (`web/lodestar_studio.py`, `static/lodestar_studio.css`)**: `_take_fields` — "Use the PRIOR schedule's fields" / "Use the CURRENT
  schedule's fields" (`data-ls-option="take-fields"`, form `lsTakeForm<Sfx>`, button `lsTake<Sfx>`), offered on a Compare card whose
  schedule waits beside a HELD schedule whose fields are chosen and which this file carries; beside it this file's own labels and, where
  it lacks some, "This file carries K of its M extra fields: the rest are left out." `_extras_unpaired` — PRIOR: "CURRENT does not show
  N of these fields: the tables show a PRIOR field only where CURRENT shows it too."; CURRENT: "PRIOR does not show N of these fields:
  the tables leave it/them blank for PRIOR." `_target_picker` — `<select name=target id=lsTargetPick>` in form `lsTargetPickForm`, button
  "Use this task" (`lsTargetUse`, `data-ls-option=target-set`), options = the CURRENT document's `items` only, at most `PICK_CAP` = 300,
  then "Any other task: type its Unique ID above."; and "The target, Unique ID N, is not one of these tasks." where the target in force
  is no option (the lead's ruling on P2V-4: the line, by Unique ID alone; no empty option). The typed box's pattern is
  `\s*[0-9]{1,18}\s*`. `_day_hours` returns its article ("an 8-hour", "a 7.5-hour"). `SCHEDULE_HELP` names Text1 to Text30, Flag1 to
  Flag20, "up to 6 more fields", "at most 64 MB" and driving slack. The Compare drawer's caption opens "Compared tasks —" for a pair of
  schedules and wraps (`.ls-data{container-type:inline-size}`, caption `max-width:100cqw`). A not-held pair with no target says "To
  choose a target, drop … again." NEW test files: `tests/lodestar/test_lodestar_schedule_card.py`, `…_card_browser.py`.
- **KNOWN BEFORE YOU START — confirm each in passing, do not spend your budget re-finding it:**
  * (P2V-5) the driving-slack target box sits far down a rail that scrolls (measured 1,921 px at 1440 x 900 and at 1152 x 720): judge
    it under your item 8 (the keyboard reaches it; is it reachable without a mouse wheel? what does Tab order say?) and report.
  * (P2V-6) a CROWDED schedule slide's density sentence (`reports/onepager.py::size_notes`) says "in 115 rows across 1 swimlanes" — a
    "rows" word said of a schedule, and a plural for one swimlane; no census session holds a crowded schedule. Put a crowded schedule
    state in YOUR registry; your proof of it is a FINDING (red on the tree as built): hand over the reproducer, keep it out of the files.
  * the page's line says "Driving slack needs a .mpp in both slots" and the action's refusal "needs a schedule in both slots" — an MS
    Project XML pair DOES take a target (the stage-B tests set one): the two wordings disagree. Report it under your item 3; do not
    rule on it.
  * the footer reads "LODESTAR 2.4.0" (the version moves at close-out).
