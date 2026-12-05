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
