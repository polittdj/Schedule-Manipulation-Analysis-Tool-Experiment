# Attack on the stage-C plan — lens `arch` (architecture and UX), skeptic SKC3

Skeptic "arch", session 7 (A173), 2026-12-04, started 20:26Z (`date -u`). I did not write the plan.
Read: COMMON-S7, briefs/C-plan.md, STAGE-C-PLAN.md (all), plan/briefs C-COMMON + C0 … C10 (all), the CONTRACT (all 1,042
lines), NEXT-SESSION "Stage C (D5) owes", STAGE-RULES; the code the plan builds on in `$B/wt/Cmaps` (detached `0fa9be0a`).
Probes: `$B/scratch/skc-arch/` — each run as `cd $B/wt/Cmaps && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$B/wt/Cmaps/src python -u <probe>`,
each asserts the import path, none edits the worktree (in-memory patches only). `git -C $B/wt/Cmaps status --short` is checked at the end.

STATUS: DONE 21:09Z (`date -u`). 17 findings: 0 block; 11 change a sub-stage (SKC3-01 … -07, -09, -12, -13, -17); 6 notes
(-08, -10, -11, -14, -15, -16, the last a bundle of ten). 15 are executed; SKC3-12 is arithmetic and SKC3-15 by reading — each
says so; within executed findings a clause by reading is marked "read" or "not executed". What was attacked and HELD, what is
UNVERIFIED in this attack, and the list of probes close the file.

HOW THE PLAN'S PAGE WAS EXECUTED BEFORE IT EXISTS. `scratch/skc-arch/plan_ui.py` puts the plan's own design into the running
program IN MEMORY — C1's four routes, the script's three new verbs and its one-line `select[data-ls-auto]` handler, C5's fields
form and chips, C6's section — each worded as its brief words it, and no element given what a brief does not give it. A
finding "on the plan's page simulated" is a finding about THAT markup driven by the REAL server, actions and script; where the
real builder would choose differently, the finding is the instruction to.

The three that matter most: **SKC3-02** (an auto-submitting select: an undo step per arrow key, and a choice made while a call is
in flight dropped in silence), **SKC3-07** with **SKC3-04** (C6's and C0's briefs build what C10's proofs must find red: two
switch states with no way out, and a "set" form whose bytes are the clear's), **SKC3-06** (the proof of "every control" walks
forms; four visible controls are none, and one stylesheet rule makes the tables readable with scripting off).

## Findings

### SKC3-01 — a page with scripting OFF has ONE view, not four — changes a sub-stage (C-COMMON "Rendering", C0, C5, C6, C9, C10)
- **The plan's claim.** §0: "renders its states in the four views (Dark, Bright, High contrast, Console) at 1440 × 900 and at
  1440 × 2000, with scripting on AND off". C-COMMON "Rendering" repeats it; C0 build 5: "opens an ALREADY BUILT state … in a given
  view (seed `localStorage["lodestar-view"]` before load)".
- **Executed refutation** (`p01_views_noscript.py` / `.out`): each view seeded in localStorage by a scripted page, the storage handed
  to a context with `java_script_enabled=False`, the Compare page loaded. Scripting ON: 4 distinct renderings
  (`data-theme` dark / bright / contrast / console). Scripting OFF: **1** — `data-theme=dark class=no-js`, body
  `rgb(10, 15, 23)` for all four seeds. The cause, read: the server always writes `<html class=no-js data-theme=dark>`
  (`web/lodestar_shell.py`), and only `static/lodestar_view.js` reads the saved view.
- **What it costs the plan.** (a) Three of every four "scripting off" pictures are the same picture: C5 is asked for 9 states ×
  4 views × 2 sizes × 2 = 144 images, 54 of them duplicates (C6: 48 of 128; C9: 36 of 96) — see SKC3-12 for what that does to a
  context. (b) Any `[view]`-parametrised check run with scripting off is green three times for having judged Dark three times —
  a test that cannot fail. (c) "all four views" and "every control a working form without scripting" cannot both be said of the
  no-script page: the view switch is itself a control with no form (pre-existing since 2.2; not D5's to build, but the plan's
  proof should not claim it).
- **Correction.** Scripting off is rendered and swept in Dark ONLY (say so in C-COMMON); the four views are a scripting-on matter.
  C0's sweep helper asserts `document.documentElement.dataset.theme == view` after load, so a seed that did not take is red, not
  green. List the view switch among the controls stage C does NOT make a form (SKC3-06).

### SKC3-02 — `select[data-ls-auto]`: every arrow key is a call and an undo step; a choice made while a call is in flight is dropped in silence — changes a sub-stage (C1; C5 / C9 use it)
- **The plan's claim.** §2.4: "With scripting a `select[data-ls-auto]` submits its form on change; the answer swaps the rail";
  C1 build 3: "submits its form when it changes (`requestSubmit`, as the title does)". C5 puts it on the swimlane and flag
  selects, C9 on the basis (33 options on the largest file), 27 Text fields on the SSI pair.
- **Executed refutation**, on the plan's page SIMULATED IN MEMORY word for word (`plan_ui.py`: the four routes, `API` + three
  verbs, the one-line change handler, C5's fields form), Chromium, scripting on:
  1. `p02_auto_select.py` (small pair and the 2,126-task SSI pair): three ArrowDown on the focused swimlane select →
     `POST /api/mapping` ×3, **log steps +3**. `p02c_dropped.py` D: six ArrowDown 30 ms apart → 6 calls, **6 steps** of the
     sixty the log keeps ("CURRENT schedule fields changed" six times). A keyboard user reaching the 20th of 27 Text fields
     writes 19 steps and 19 derivations; Ctrl+Z then walks back through fields nobody chose.
  2. `p02c_dropped.py` C (the SSI pair drawing 204 rows; the swimlane change takes 0.56-3.5 s — `p02b_timing.out`): the analyst
     changes the swimlane and 300 ms later picks another flag → **`POST /api/mapping` ×1 for two choices**; the flag select showed
     `ext:188743754` when they let go and shows `std:Active` again after the swap; the server holds `std:Active`, 1,783 rows; **no
     toast**. The cause, read: `act()` begins `if (view.busy && action !== "preview") return Promise.resolve(null);` — only the
     data date has a queue (`pendingToday`: "never dropped"). The window is 10-50 ms under this file's own flags (≤ 22 rows) and
     seconds exactly where the plan warns ("a wrong flag selects thousands": §6, ~10 s at ~4,000 rows) — i.e. when the analyst is
     trying to correct it.
- **Severity.** Changes C1 (and what C5 / C9 may put `data-ls-auto` on). It is also WCAG 3.2.2 (a change of context on input).
- **Correction.** (i) The script already solved this once: the scrubber tracks `scrubByKey` and commits a keyboard change on
  blur / after a pause. Do the same for `select[data-ls-auto]` — a pointer choice commits at once, a keyboard change commits on
  blur or Enter — or drop auto-submit and show the Apply button with scripting on too. (ii) A form submitted while busy is QUEUED
  (the latest per form, as `pendingToday`) or the rail is `inert` / `aria-busy` until the answer; never dropped without a word.
  (iii) C1's red-first tests gain `test_arrow_keys_on_an_auto_select_are_one_step` and
  `test_a_choice_made_while_a_call_is_in_flight_is_not_lost` (a server held by an event, not by a sleep).

### SKC3-03 — after a chip's remove, a switch or "Clear the target" the keyboard's focus is lost; the two switches' buttons carry the same name — changes a sub-stage (C-COMMON rule 5; C5, C6, C9; C10 proof 6)
- **The plan's claim.** C-COMMON rule 5 asks a `<label for=…>` for a select or a text box and nothing for a button; C5: a chip is
  "a form of its own … whose one button removes it (`aria-label="Remove <label>"`)"; C6: each switch "a form with ONE button
  carrying ONE field — 'Driving slack on the slide: shown' · [Hide]"; C10 proof 6 checks only "Ctrl+Z never while typing".
- **Executed refutation** (`p03_focus.py` / `.out`, the plan's page simulated, keyboard only): first chip removed with Enter →
  chips 2 → 1, **focus: BODY**; the next Tab lands on the session log at the top of the rail. [Show] pressed → the switch reads
  "Hide", **focus: BODY**. The swimlane select (it has an id) keeps focus. The cause, read: `swap()` restores focus only to an
  element that HAS an id (`active.id ? active.id : ""`) and then replaces the rail's `innerHTML`. The section's buttons by
  accessible name: `['Set target', 'Clear the target', 'Hide', 'Show']` — with both switches off, "Show" and "Show".
- **Correction.** C-COMMON rule 5 gains: EVERY control stage C adds has a stable `id` (a chip's by slot and field key, never by
  position); where the pressed control is gone after the answer (a removed chip, "Clear the target") focus goes to a NAMED
  neighbour in the same card (the next chip, else "add a field"; the typed box) — C1 owns the two lines in `swap()`. Each switch's
  button says what it acts on ("Hide driving slack", "Show the change from PRIOR": visible text or `aria-label` that CONTAINS the
  visible word). C10 proof 6 gains a keyboard-only walk: after each control `document.activeElement` is inside the card it acted in.

### SKC3-04 — "set" and "clear" post the SAME bytes; only the browser's `required` parts them, and the plan's own instruments do not model it — changes a sub-stage (C2 A7, C6, C0's reader, C10 proof 2)
- **The plan's claim.** §2.4 / row 24: "a PRESENT, empty [target] still clears … on the page the typed box is `required` … a form
  that sets can never clear by accident". C0's reader posts "every successful control … hidden / text / date inputs". C6's test
  `test_no_form_but_the_clear_can_clear_the_target` = "every form of the section, every button, posted as it stands on the page".
  C10 proof 2 posts "each urlencoded form, each of its buttons … as C0's reader builds it".
- **Executed refutation** (`p04_required_noop.py` / `.out`, the plan's section simulated, a pair holding target 4):
  1. Chromium, scripting off, "Set target" pressed with the box as it stands: **NOTHING is posted** (`validity.valueMissing`);
     "Clear the target" posts `target=`.
  2. The reader's body for the SET form as it stands is `target=` too (an empty text input is a successful control) →
     303, **target 4 → None, log steps +1, "Driving-slack target cleared."**
  So C6's test is red by construction (or passes only if the reader silently skips the form), and C10's walk would file "Set
  target clears the target" against a page that cannot do it — or the reader is taught `required` and `pattern`, which C0's brief
  does not ask and its browser twin (`test_the_form_reader_posts_what_a_browser…`: "for each urlencoded form and each of its
  visible buttons the reader's body equals the browser's") would then have to WAIT for a POST that never comes.
- **The design under it.** The action cannot tell a set form whose box is empty from the clear: the only fence is client-side
  validation (not run by `form.submit()`, a `novalidate`, a hand-made request). This tree already has a convention for "this
  button clears": the window, the data date and the risks forms post `name=action value=clear|apply`
  (`lodestar_actions.perform`: `verb = (get("action") or "apply")`).
- **Correction.** C2 A7 becomes: `target` clears ONLY on `action=clear` (the clear form's button carries it; the script's
  `ev.submitter` rule already sends it); a `target` that is absent OR empty without it is refused by name ("Type the task's Unique
  ID."). B9's pins that clear with `target=""` move by name (C2 already moves that file's pins). Then `required` is a courtesy, the
  reader needs no validation model for this form, and C6's and C10's tests say what they mean. C0's reader still states its rule
  for a `required` control left empty: "this press posts nothing" — held to the browser by a 300 ms no-request wait.
  (Order: C1's `test_a_form_and_its_api_twin_make_the_same_session_for_a_schedule` clears a target in the SAME wave C2 changes
  how a clear is said — the lead carries C2 in first, or C1's test sends `action=clear` from the start.)

### SKC3-05 — C10's proof 2 has two outcomes; the page has three — changes a sub-stage (C10; a lead choice for C2)
- **The plan's claim.** C10 proof 2: each form, each button → "a 303 to its own anchor; then EITHER the session changed, ONE log
  step names it … OR nothing changed and the page carries the refusal's sentence."
- **Executed refutation** (`p04_required_noop.out` 3 and 4): the fields form posted AS IT STANDS (its selects at their current
  values — which is what "each form, each button" means) → 303, log steps +0, mapping unchanged, **the page says nothing**
  (`_mapping`: `if not _differs(doc, now): return Outcome(None)`); [Show] pressed on a page one step old → 303, +0, nothing
  (`_commit_pair`). Every "apply what is already so" form is such a no-op, and with scripting off the analyst gets a reload and
  no word.
- **Correction.** C10's proof 2 names the third outcome — a no-op: nothing changed, nothing logged — and what the page must then
  show. The lead picks: (a) silence, as the title and window forms behave today (then proof 2 asserts the session is IDENTICAL and
  no banner is an error), or (b) C2 makes a schedule action's no-op say "Nothing changed — these are the fields already chosen."
  on the banner (scripting off has no other feedback). Default: (a), stated.

### SKC3-06 — "every control a working form without scripting" is proved over FORMS; four visible controls are no form, and the tables ruling 16 shows its figure in cannot be opened — changes a sub-stage (C0's rules, C5's stylesheet, C10 proof 2)
- **The plan's claim.** §2.4: "Without scripting the slide is not painted and the DATA drawer cannot open (C-M1 §3): whatever a
  control needs read … is server-rendered in the rail." §4: "D5: every control a working form without scripting | C1 (routes),
  C5 / C6 / C9 (forms), C0 + C10 (the proof)" — and the proof walks "each urlencoded form, each of its buttons" (C0 rule 3, C10 2).
- **Executed refutation** (`p05_controls.py` / `.out`; today's Compare page, a mapped pair with a target, Chromium, scripting off):
  1. **4 VISIBLE controls no form owns**, each dead when pressed: "How to read this", "Data grid" (`data-ls-data`), "Full-screen
     slide", "Print". A census of forms cannot see a control that is not one — so a builder's `<button type=button>` wired in the
     script (a chip's ×, say) would leave C0's three rules and C10's walk green.
  2. The DATA drawer IS in the no-script document — `#lsData`, 7 rows, 17 headings, the three "… driving slack (working days)"
     columns among them with their values (`p05b_drawer_heads.out`: 1.00 / 1.00 / +0.00) — under a `hidden` attribute; the
     button does nothing. So with scripting off ruling 16's figure and ruling 2's slack values stand NOWHERE on the page (C9's
     picker is then a working form whose result can only be read in an Excel export).
  3. ONE rule appended to the served stylesheet in memory, `.no-js #lsData[hidden]{display:block!important}`: the drawer is shown
     with scripting off (7 rows), and stays closed until asked with scripting on.
- **Correction.** C0 gains a fourth structural rule, over every state, scripting off: every VISIBLE interactive element is a
  control of a form the server answers, a link with an `href`, or carries `data-ls-jsonly` (and is then not visible) — red today on
  those four. C5, who owns the markup and the stylesheet, marks the four script-only and lands the drawer's rule with
  `test_the_tables_are_readable_with_scripting_off[timeline|compare]` (the rule is C0's to land red, the fix C5's: C0's brief
  already works that way for the title box). §2.4's sentence becomes "the slide is not painted; the tables are shown". C10 proof
  2's population is "every visible control", not "every form".

### SKC3-07 — two states the briefs BUILD have no control to leave them, and C10's proof 7 forbids exactly that — changes a sub-stage (C6; C10's table)
- **The plan's claim.** C6: "Where the two files count a day differently the change's control is HIDDEN and one line says why"
  (`test_the_change_is_hidden_with_its_line_where_the_days_differ`); "The switches — only once a target is set (before: ONE line)"
  (`test_with_no_target_the_switches_are_hidden_behind_one_line`). C2 A4: turned OFF "is ALWAYS accepted (a state no control could
  empty is the trap G39's amendment names)". C10 proof 7: "`test_no_state_is_without_a_way_out[<state>]`: … a switch turned off …
  from the page, scripting off" — and C10 "fix[es] NOTHING under `src/`".
- **Executed refutation** (`p06_stuck.py` / `.out`, today's tree, the real routes): (1) change switched ON in an 8-hour pair, then
  CURRENT replaced by a 10-hour file → `target=4 show=True change=True | per_day 480 / 600 | same day: False`: the state C6 hides
  the control in, the switch ON in both documents and in every record written. (2) show and change ON, "Clear the target" →
  `target=None show=True change=True`: C6 hides BOTH switches; a target set later draws at once. In each the ACTION turns the
  switch off today ("Change from PRIOR hidden.", "Driving slack hidden.") — only the page cannot.
- **Consequence.** C6's own named tests pin what C10's named test must find red: a rework loop discovered in wave 5, by an agent
  that may not fix it.
- **Correction.** Ruling 15 hides what a file CANNOT do; turning a switch off can always be done. C6: a switch that is ON always
  shows its [Hide] button, in every state (pair mixed, no target, days differing), beside the line that says why nothing shows;
  only the [Show] direction is hidden. C6's two tests are renamed to say so (`…the_change_cannot_be_turned_on_where_the_days_
  differ_and_can_always_be_turned_off`), and C10's census has TWO rows per switch (turn on / turn off).

### SKC3-08 — ruling 15's "one short line" is three notices and 186-216 px on the pages of an analyst who loads only Excel lists — note (C5 / C6 / C9 words; C10's census needs a binding)
- **The plan's claim.** C5: per Excel slot ONE line, 27 words; C9 adds a clause to it ("still ONE line per slot"); C6: one more
  for the pair. C10: "the control, or exactly ONE line of class `ls-plain` in its place".
- **Executed measurement** (`p09_excel_lines.py` / `.out`; Chromium, 1440 × 900, the example pair, the lines put where the briefs
  put them, set as today's fine print): the rail's viewport is 741 px and its content 2,345 px today; with C5 + C6 → **+186 px**,
  three notices of 46 + 46 + 15 px (the "one line" wraps to three); with C9's clause → **+216 px**, 62 + 62 + 15 (four lines each);
  the Risks section's top goes from 622 to 838 px — below the fold. On the Timeline +56 / +72 px. Every 2.4 user pays it on every
  page view, for a feature they are not using (the ask: "the user can still use the functionality that currently exists").
- **Not executed:** how C10 ties a line to "its place". No brief gives a line or a control a machine-readable option
  (C10 is told to write its table "never read off the page you judge", so it needs hooks that exist BEFORE it starts).
- **Correction.** (i) A page that holds NO schedule says it ONCE, under the lists: "Load a .mpp to choose fields, measure Finish
  from a baseline date and see driving slack." (two wrapped lines); the per-slot and per-pair lines are for a page that holds at
  least one schedule, where they explain a difference between the slots. (ii) C-COMMON fixes the hook now: every control stage C
  adds carries `data-ls-option="<lane|include|add|remove|basis|target-set|target-clear|show|change>"`, every plain line
  `data-ls-stands-for="<the options it replaces>"`; C10's census reads those, and "ONE line" is counted per option it stands for.

### SKC3-09 — the first .mpp an analyst drops opens the guided tour over a page that has no slide — changes a sub-stage (C1: one condition; C5: the tour's target)
- **The plan's claim.** None: the plan and its eleven briefs never name `TOUR`, `maybeAutoTour`, `data-tour`, the Show-me demos
  or the command palette (grep: 0 lines; C-M1 :366 asked "settle who edits which line"). B11 (in flight) rewords steps 1 and 2.
- **Executed** (`p17_tour.py` / `.out` / `.png`, the tree as it stands, a fresh browser context, a schedule chosen in the
  Timeline's slot): the document is held unmapped, 0 drawn — and the tour OPENS, dimming the page: "STEP 2 OF 7 · Name the slide ·
  The title is the workbook's name until you type your own. Every change redraws the slide at once", `is-missing` (its target is
  not on the page: only `marking`, `drop`, `risks`, `restore` are), the toast that says what to choose behind the scrim. Five of
  its seven steps point at sections an unmapped schedule does not have. `maybeAutoTour` (read, and unchanged in `wt/B11`): "starts
  by itself after the FIRST list load of a session, from step 2". The picture was looked at.
- **Why it is stage C's.** C5 makes the card "the ONLY place the fields can be chosen, and every upload starts unmapped": the
  one thing the page must point at after a first .mpp is the card; today it points at a title box that is not there.
- **Correction.** C1 (`lodestar_studio.js`): the tour starts by itself on the first SLIDE of a session (`st.kind === "slide"`),
  not the first load — red first: `test_the_tour_does_not_open_over_a_schedule_with_no_fields_chosen`; the pin
  `test_lodestar_studio_browser.py` "STEP 2 OF 7" holds (an Excel list draws at once). C5: the card carries `data-tour=fields`
  only if the lead wants an eighth step (then `len(studio.TOUR) == 7` in `test_lodestar_surface_uid.py` and five "OF 7" pins
  move by name — a lead choice; default: no new step). List the demos and the palette as "not touched, on purpose" in §6.

### SKC3-10 — `ls-card` is not "a class of its own": the tree has it — note (C-COMMON rule 5)
- **The plan's claim.** C-COMMON rule 5: "A new line or card: a CLASS OF ITS OWN (`ls-plain`, `ls-card`, …)"; row 17: re-using a
  class is what reddened 15 tests.
- **Executed** (grep of `wt/Cmaps` and `wt/B11`): `ls-card` is two elements of every Compare slide's MAIN column (the per-swimlane
  summary and "How to read this": `web/lodestar_studio.py::_compare_extras`) and four stylesheet rules (`.ls-card`,
  `.ls-card-pad`, `.ls-card-pad p`, `.ls-card-head`). `ls-plain`, `lsFields*`, `lsSlack`, `data-ls-auto`, `data-ls-keep`: 0 hits —
  free. A census "one `.ls-card` per schedule slot" would count the main column's two.
- **Correction.** Name it `ls-fields` (or `ls-sched`); C0's `test_the_fixture_schedules_hold_what_the_states_need` (or a rule of
  its own) asserts every class / id / data-attribute stage C introduces is ABSENT from the tree before it — the red-first of
  "a class of its own".

### SKC3-11 — the card says "selected", the action's own sentence beside it says "drawn" for the same number — note (C2 owns the sentence; two B9 pins)
- **The plan's claim.** C2 B3 / C5: "The word is 'selected': 'drawn' means what the slide draws after it leaves rows OFF" —
  D5's "one line of counts (tasks flagged, drawn, left out by name)" is so amended, and no other sentence moves.
- **Executed** (`p18_drawn_word.py` / `.out`, the 2,126-task file, the action as it stands): the toast — which is also the banner
  a no-script page shows — says "Fields chosen for the schedule: **204 tasks drawn**, 1,922 flagged tasks left out." while the
  layout places **134** and a notice says "Rows left off the slide — 70". After C5 the card says "204 selected" under a banner
  that says "204 tasks drawn". The sentence is `lodestar_actions._mapping`'s (C2's file); it is pinned twice
  (`test_lodestar_schedule_actions.py` :433, :785).
- **Correction.** C2 moves the toast's word with the card's ("… 204 tasks selected, 1,922 flagged tasks left out."), the two pins
  by name; or the lead rules the card says "drawn" too. One word for one number. (D5's amended word is a LEAD question the plan's
  section 5 does not list: add it.)

### SKC3-12 — "each sub-stage fits one context" is not untestable: the pictures alone are of the order of a session's wall — changes a sub-stage (C-COMMON "Rendering"; C0, C5, C6, C9, C10) — NOT EXECUTED (arithmetic)
- **The plan's claim.** Row 22: "each sub-stage fits one context | none executable | UNVERIFIED — an estimate". C-COMMON: every
  listed state × four views × two sizes × scripting on and off, and "LOOK at every image (the Read tool)".
- **The arithmetic.** C5 lists 9 states → 144 images; C6 8 → 128; C9 6 → 96; C0 and C10 every state × view (C0 names about
  twenty states → eighty at the least; C10 more). An image costs about width × height / 750 tokens after it is scaled to the model's limit: ~1,600 tokens
  at the long-standing 1,568-px limit, about three times that where the limit is higher (not measured here). 144 images are then
  230,000 to 690,000 tokens. FROM THE REPOSITORY'S MEMORY NOTE (testimony, "session-context-wall-measured"): a session here
  compacted at ~357,000 tokens with ~170,000 fixed, i.e. ~150,000 of working room, and the wall is a per-session setting
  (400,000, or 1,000,000 after `/autocompact 1m`). On the small setting C5's looking does not fit beside its reading and building
  at all; on the large one it is most of the room.
- **Correction.** A stated budget per brief: with SKC3-01 scripting-off is Dark only (C5: 144 → 90); 1440 × 2000 is taken once per
  state in ONE view (it shows the whole rail; the view adds nothing to it) → 9 × (4 + 1) + 9 = 54; the eyes LOOK at each state once
  (Dark, 900) and at the other three views on the two densest states (≈ 15-20 images), the rest are saved and judged by C0's
  sweep and by the VERIFIER, who starts with an empty context. Each brief says its number. And C5 — eleven things to build,
  sixteen named tests by form AND by script, three browser files in its gate — carries no seam where C2, C8 and C10 do: cut it
  "the fields form, the counts, the lines | the chips, add a field, the left-out list, the not-held text".

### SKC3-13 — a file dropped on a schedule's card is refused: the card is under its slot but outside its drop zone — changes a sub-stage (C1's script, C5's markup)
- **The plan's claim.** §2.4 / C-COMMON rule 3: "A card is a SIBLING of its slot's upload form, never inside it." Nothing is said
  of dropping: the plan's own monthly use is "a schedule dropped on a slot that held a schedule document" (§2.5 item 1).
- **Executed** (`p24_drop_on_card.py` / `.out`; the plan's page simulated, Chromium, scripting on, a real `drop` event carrying a
  File): dropped on the CURRENT schedule's CARD → **POSTs: NONE, the slot's document not replaced**, and the page says "Drop the
  workbook onto the PRIOR or the CURRENT slot — the page never guesses which list is which."; the same file dropped on the slot's
  own form loads ("Read May.xml as the CURRENT schedule: 7 tasks. …"). The cause, read: `zoneOf()` is
  `target.closest("[data-ls-drop]")` and the attribute stands on the slot's `<form>`; a sibling is not inside it. With its selects,
  six chips, the counts and the left-out list the card is the larger part of what an analyst sees as "the CURRENT slot".
- **Correction.** C5: the card carries `data-ls-drop=<slot>`. C1: a drop zone that is not a form uploads through its slot's form
  (`#lsSlot<Slot>`, by a fixed table of two ids — never a selector built from the attribute's text); red first:
  `test_a_file_dropped_on_a_slots_card_lands_in_that_slot[prior|current]` (and on the Timeline, where a drop anywhere lands
  already). (The refusal's words are B11's already: in `wt/B11` it reads "Drop the file onto the PRIOR or the CURRENT slot — the
  page never guesses which is which." The refusal itself is unchanged there.)

### SKC3-14 — the whole mapping in every form makes every form a snapshot: a form drawn before another change undoes it in silence — note, with a lead choice (C2)
- **The plan's claim.** §2.4: "Every mapping form carries the WHOLE mapping" as hidden inputs, held by ONE helper and a structural
  test; C4 pins on purpose that "a mapping form that omits the basis clears it".
- **Executed** (`p20_stale_form.py` / `.out`, the form routes in memory): tab A draws the card with one extra (Phase); tab B adds
  Area; tab A presses its chip "Remove Phase" — the body it was drawn with is `slot=current&lane=…&include=…` → 303, **extras
  `()`**: Area is gone too, ONE step "CURRENT schedule fields changed", and the page says "Fields chosen for the CURRENT schedule:
  5 tasks drawn, 2 flagged tasks left out." — nothing tells the analyst a field they did not touch was removed. (One undo brings
  both back.) The server already numbers each slot's replacements (`server.generations`: `{'onepager': 0, 'prior': 2, 'current':
  5}`) and refuses a stale UPLOAD by name with it; no form carries it.
- **What it says about the design.** Three hazards the plan fences one at a time — a form that sends one field empties the rest
  (row 11), a hidden twin beside a control (C5's helper), a form that omits the basis clears it (C4) — and this fourth are all
  one: `mapping` REPLACES. `slack` does not ("each set alone (absent keeps it)").
- **Correction (the lead picks; default (a)).** (a) Keep the whole-mapping body and NAME the stale form in the plan: C10 proof 2
  gains "a form of a page one step old" and the README's sentence, or the mapping forms carry the slot's generation and a stale
  one is refused by name (the number must then reach the page: today it lives on the server object, not the session). (b) C2
  gives `mapping` the switches' rule — a field that is ABSENT is kept, PRESENT sets, present and empty clears; an extra is added
  or removed by key (`add=` / `remove=`) — then a form sends only what its control changes: no helper, no hidden twin, no
  `test_a_mapping_form_that_omits_the_basis_clears_it`, and a stale chip removes only its own field. B9's pins that send a whole
  mapping still hold (every key present); those that rely on absence-clears move by name.

### SKC3-15 — the operator's answers are read before C9; three sub-stages build on the defaults before that — note (sequencing; §5) — NOT EXECUTED (by reading)
- **The plan's claim.** C9: "section 5's O2-O5 (if the lead has the operator's answers, they WIN over the defaults below — ask the
  lead before you start)". Nothing gates wave 2 or 3 on them.
- **The contradiction.** O5 (b) "show 0" would reverse a test each of C4, C7, C8 and C9 lands red-first
  (`test_a_task_without_the_basis_date_has_no_figure_never_zero`, `test_a_missing_figure_is_an_empty_excel_cell_and_zero_is_a_
  number`, the record's `""`, the drawer's dash); O3 (b) adds a column to C7's `CompareRow` and the two-unit rule to C7 and C9; O4
  (b) changes L3's own arithmetic (the "one of the six extras" carrier is then drawn by D6's extras run for nothing, where "a
  number of its own" needs a third kind of run in D2). Each is built, verified and carried in before C9 asks.
- **Also by reading.** (i) O4's recommendation quotes ruling 16 as "tables and every export" in favour of NOT drawing; the ruling's
  verb is "shows … in the tables and every export", and under (a) two of the operator's three deliverables (PowerPoint, PDF) show
  nothing of the figure. Say it in the option: "(a) … you will NOT see the number on the PowerPoint or the PDF; it is stored
  inside them". (ii) §2.1 (2) narrows D5's "a list of the CURRENT schedule's tasks to pick from" to the selected rows — a change
  to what the page offers — and no operator question says so: O1 asks only who uses the computer. One sentence in O1: "To pick a
  target that is not on the slide you will type its Unique ID as MS Project shows it; LODESTAR will not list the schedule's
  tasks." (iii) Ruling 17's "edge cases … checked by test and listed for the operator" has no owner in this plan nor in
  NEXT-SESSION's stage lists; §6 should hand it to E or F by name. (iv) D5's "one line of counts (… drawn …)" is amended to
  "selected" (SKC3-11) and section 5 lists no lead question for it.
- **Correction.** The lead puts O3, O4 and O5 to the operator BEFORE wave 2 starts (C3 needs none of them; O2 flips one function
  whenever it comes) and rules L3 after O4. Add the three sentences above.

### SKC3-16 — smaller things, each executed or read — notes
- **(a) The typed box refuses what the action takes** (`p21_box.out`): " 3", "3 " and "3⇥" (a paste from a cell) are invalid in
  the box — "Please match the requested format." — and the action, sent the same text, sets target 3 (it strips). C6's test is
  named `test_the_target_box_takes_what_the_action_takes`. → `pattern="\s*[0-9]{1,18}\s*"` and a `title` that says "digits only,
  such as 152" (the browser appends it to its own sentence).
- **(b) "alias first" hides which field is chosen** (`p23_labels.out` / `.png`, the SSI pair's longest alias, looked at): the
  CLOSED select shows "Schedule Integrity Check Notes (SSI Tools) (" — the tail C5 calls "the part that says WHICH field" is cut
  (text 300 px in a 285-px control); an option's `title` does nothing for the closed control. → the chosen field's full label as
  the SELECT's own `title` and as text under it.
- **(c) Five controls, one log label.** Swimlane, flag, add, remove, basis and "Use the PRIOR schedule's fields" all log
  "CURRENT schedule fields changed" (`_mapping`; C4: "the label stays"). D5: "every action is … named in the session log"; the
  log (and Undo's tooltip) then reads the same line up to sixty times (`MAX_STEPS = 60`). Law 1 forbids a field's label there,
  not the KIND of change: "CURRENT: swimlane field chosen" / "a field added (3 shown)" / "a field removed" / "Finish measured
  from a date" carry no content. A lead choice; B9's label pins would move by name.
- **(d) The rail's order and the operator's screen** (`p19_scale.out`): the rail's own viewport is 741 px at the plan's 1440 × 900,
  561 px at 125 % and 455 px on a 1366 × 768 laptop at 125 %, over 2,345 px of content today. No brief says WHERE `#lsSlack`
  stands (C6 is asked to report it afterwards); appended last it starts 2,640 px down. DESIGN-SYSTEM §7's Definition of Done
  asks "90-125 % scale" and a visible focus ring; the plan renders 1440 × 900 and 1440 × 2000 and sweeps text contrast only.
  → the plan fixes the order (the section directly under "1 · The two lists"; each card a `<details open data-ls-keep>` whose
  summary is the counts line), C-COMMON adds ONE size (1152 × 720) for the "what must be scrolled for" sentence, and C0's sweep
  measures the focus ring of each new control in the four views.
- **(e) C0's reader walks the tree**: a control tied to a form by the `form=` attribute is outside it. Today's pages hold none
  (`p22_forms_today.out`); C0's rules should say "no control uses `form=`" so that the reader's blind spot is a red test. And
  C0's walk run on today's pages as the brief words it (`p27_c0_instrument.out`: both pages, the examples and a mapped pair):
  every visible button of every urlencoded form posts — but ONE cannot be pressed at all, the header's Redo, `disabled` when
  there is nothing to redo (the click times out). The reader's rule "a `disabled` control never" must reach a disabled BUTTON
  ("no press"), or the browser twin hangs on it in every state.
- **(f) Not in the plan, a use the monthly flow meets:** the same file on the Timeline and in a Compare slot is mapped twice
  (`_schedule_loaded`: the Timeline starts from `FieldMapping()`; Compare from the other SLOT only). C2 A1 could offer the other
  PAGE's document's keys last in its chain. Lead's choice; not built is fine if said in §6.
- **(g) C5's `test_the_studios_stylesheet_holds_no_colour_literal` is red today for three rules that are not C5's** (counted in
  `wt/Cmaps`' `lodestar_studio.css`, comments removed: 0 hex literals; `rgba(0,0,0,.45)` once and `rgba(0,0,0,.5)` twice — the
  palette's and the full-screen box's shadows and a scrim; `transparent`). As named it goes green only if C5 re-tokens three
  shadows of components stage C is not about, in four views. → the test types those three as its allowlist, by selector, and a
  FOURTH literal is red by name (the claim is "stage C adds none").
- **(h) A switch as "ONE submit button carrying ONE field" rides on `SubmitEvent.submitter` once scripting is on** (the script
  adds the pressed button only `if (ev.submitter && ev.submitter.name)`). SIMULATED, not a real old browser
  (`p25_submitter.py` / `.out`: Chromium with the property made undefined, as Safari before 15.4 has it): [Show] posts
  `{"page":"compare"}` and the page answers "Say which driving-slack switch to set — show or change — and on or off. Nothing
  changed."; the same switch built as ONE hidden field and a nameless button posts `{"page":"compare","show":"on"}` → "Driving
  slack shown." Each switch form has one button, so the hidden field costs nothing, needs no `submitter`, and is one successful
  control of its name (C0's rule holds). Today's window form (two buttons, `action=apply|clear`) has the same dependency:
  pre-existing, and "every browser but headless Chromium" is the plan's own UNVERIFIED.
- **(i) "Everything lives in a document" has a price row 21 did not measure** (`p26_relayout.out`, the SSI pair drawing 204
  rows): a cached page view answers in 0.08-0.12 s; a switch flipped — which paints nothing in stage C — takes **0.50-0.57 s**, as
  long as setting the target, because the layout cache is keyed by the whole documents (`cached_layout`: "EVERYTHING the layout
  is computed from") and a switch, an extra and (after C4) the basis are compared fields. At ~4,000 rows that is the plan's own
  "~10 s under the session lock" for a basis that, under O4 (a), the layout NEVER reads — and the window in which SKC3-02 drops
  the next choice. The key is built in `web/onepager.py` / `web/onepager_compare.py`, files stage C gives to nobody. → §6 "To E"
  names it with these numbers; C4's return says what a basis change costs on the 2,126-task file.
- **(j) Words nobody owns after B11.** `SCHEDULE_HELP` ("What a schedule gives", read in `wt/B11`) says "the Yes / No field that
  marks the tasks to draw" where C5 offers Flag1-Flag20 only (L5's narrow default: the help then promises more than the card
  offers) and says nothing of driving slack or the date Finish is measured from — the very things ruling 15's lines tell an
  Excel user a .mpp would add. No brief touches it. And §4's "64 MB … C10 re-checks on the page": no page text states the size
  (grep of both trees: the 64 MB stands in refusals and comments only; G31: "the page and the README say …") — say what C10
  re-checks, or give C5 the sentence.

### SKC3-17 — a test C2 "MUST HOLD" goes red under C2's own A1 — changes a sub-stage (C2's pin lists)
- **The plan's claim.** C2 "Pins — MUST HOLD: `test_a_second_schedule_starts_from_the_other_slots_mapping_where_its_fields_exist`
  …"; and A1: "a schedule that REPLACES a schedule document starts from THAT document's mapping where this file carries its fields".
- **Executed refutation.** A1's two rules put into the action IN MEMORY by a pytest plugin (`plug/skc_a1_plugin.py`: the starting
  mapping and the adopted state only; no sentence changed), nine test files run: **"1 failed, 395 passed in 63.53s"** — the one
  red is that test (green without the plugin: "1 passed in 1.10s"; red with it alone: "1 failed in 0.28s"). Its second half drops
  May.xml on a CURRENT slot that HOLDS April.xml with its fields chosen and asserts `current.mapping == sr.FieldMapping() and
  current.items == ()`: it is the very drop A1 changes (the replaced document's swimlane, flag and Phase are fields May.xml
  carries, so under A1 it starts mapped). The brief's own "any test that drops a schedule on a slot holding a MAPPED schedule …
  (grep before you edit; name each)" names it without knowing it.
- **Correction.** Move it from MUST HOLD to MOVES BY NAME, with how: its first half (a FIRST drop beside a mapped PRIOR) holds
  unchanged; its second half either clears CURRENT first — so D5's "starts from the other slot's mapping … else unmapped, and the
  page says why" stays pinned for a first drop — or is re-pinned to A1's outcome. Say which in the brief; a builder told "MUST
  HOLD" and "starts from THAT document's mapping" at once will pick one in silence.

## Attacked and HELD (recorded so the reviser does not re-run them)
- **C2's other pin lists, and C1's.** A2, A3, A4 and A7 put into the actions in memory (`plug/skc_a2347_plugin.py`), thirteen test
  files: "1 failed, 464 passed in 80.98s" — the one red is `test_a_target_is_set_on_both_documents_and_a_refusal_is_kept_as_its_
  kind`, the pin the brief says moves (A3). Under A1 (above) NO test of a file C2 does not own goes red (server, bounds, restore
  API, the record, the deck fallback, the tripwire, task 0). C1's four routes, three verbs and the auto-select line in memory
  (`plug/skc_c1_plugin.py`), five files: "7 failed, 316 passed in 105.30s" — the pin the brief names
  (`test_mutation_a_studio_that_lets_forms_post_navigates`) and six that are MY probe's artefact ("/static/lodestar_studio.js:
  not the file on disk": the script was patched as served, not on disk). File ownership in wave 1 holds for C1 and C2.
- **Every test the plan cites as existing exists** under that name in `wt/Cmaps` (and B11's one new file in `wt/B11`): 245 names
  cited in the plan and the eleven briefs, 0 stale (`p34_names.py` / `.out`). Row 14 holds at eight times its own sample.
- **C5 / C6 / C9 "Pins — MOVE: none expected"**: with the plan's three lines and the section's line injected into the rail by a
  pytest plugin (`plug/skc_lines_plugin.py`; proven active by `plug/test_plugin_is_on.py`), `tests/lodestar/test_lodestar_studio_
  api.py test_lodestar_surface_uid.py test_lodestar_server.py tests/web/test_onepager_matching_notice.py`: "245 passed in 38.57s"
  (244 of the tree's and the plugin's own check); `tests/lodestar/test_lodestar_frame_browser.py test_lodestar_studio_browser.py`:
  "104 passed in 56.13s". Only the LINES were tried — no card, no control: those are SKC3-02 … -07 and -13.
- **C0's "green today"**: no nested form, no form with two successful controls of one name, no unrouted action, in six states of
  both pages (`p22_forms_today.out`).
- **Row 8 beyond its own check**: a document whose items HOLD a Decimal figure (sandbox `sbx/src`: the one field added) breaks no
  door of today's program — both pages, both states, the six exports, swap, undo, mapping: 200 × 13 (`p11_decimal.out`).
- **C3's registration** is two files, as the plan says (`reports/` modules are outside `LAYER_ORDER`); **C8's ownership** reaches
  the restore (`session_payload.schedule_from_record` builds the mapping and lays the values over); **a landing in the rail** does
  not scroll the banner away (`.ls-main` and `.ls-rail` scroll apart: read) — by reading, not run.
- **`check`'s needs** are `[test, floor, cui-guard, lodestar-py310]`, as §0 says (read in `wt/Cmaps`).

- **Every SOURCE anchor the briefs name resolves** (`p28_anchors.py` / `.out`): 85 identifiers looked up as a definition in
  `wt/Cmaps` / `wt/B11`; the 14 not found are XML elements, environment and browser names, none an anchor.

## What I did not do, and what is UNVERIFIED in this attack
- **Nothing was built**: every finding "on the plan's page simulated" is of MY rendering of the briefs' words (`plan_ui.py`), not
  of a builder's page. The script, the server and the actions under it are the tree's own.
- **The tree moved while I attacked** (the plan's row 16 again): at 21:08Z the MAIN tree shows 13 modified files — B11's, by the
  list — and its `lodestar_studio.js` is now byte-equal to `wt/B11`'s. I ran against `wt/Cmaps` (`0fa9be0a`; `git status
  --short` empty before and after: 0 lines). B11's script differs from Cmaps' in four SENTENCES only (diffed): `act()`, `swap()`,
  `maybeAutoTour`, the submit and change listeners — what SKC3-02, -03, -09, -13 and -16 (h) rest on — are the same text. The
  page module's line numbers quoted here are Cmaps'.
- **Browsers**: headless Chromium only, as the plan. SKC3-16 (h) is a SIMULATION of a browser without `SubmitEvent.submitter`.
  That Chrome on Windows changes a closed select on an arrow key as Chromium does on Linux: not run (it does on Linux here; on
  macOS an arrow key opens the list instead).
- **SKC3-12's token figures** are the published formula, not a measurement; the wall's numbers are the repository's memory note
  ("session-context-wall-measured": testimony, three readings — 357,000 measured, 400,000 and 1,000,000 as settings).
- **Timings** (`p02b`, `p26`) are one run each on a 4-core box other agents were using; read them as orders of magnitude.
- **Not attacked** (other lenses', or out of reach): the Windows bind, R-L1 and the passive surface (law1); ruling 16's count,
  rounding, the record's round trip and the released readers (law2); real PowerPoint, Acrobat, Edge, Firefox, Safari; MS Project.
- **From memory, and how it was used**: only the context-wall note above, for SKC3-12. Nothing in the notes read asked for an
  action.

## Probes (all under `$B/scratch/skc-arch/`; each `.py` has its `.out`)
`harness.py` (the live server, the routes in memory, the browser) · `plan_ui.py` (the plan's page, in memory) ·
p01 views with scripting off · p02 / p02b / p02c the auto-submitting select, the calls' times, the dropped choice · p03 focus ·
p04 `required`, the no-op · p05 / p05b controls no form owns, the drawer · p06 the two states with no way out · p09 the lines on
an Excel-only page · p11 a held Decimal (sandbox `sbx/`) · p17 the tour (`.png`) · p18 "drawn" · p19 scale · p20 a stale form ·
p21 the box · p22 today's forms · p23 a long alias (`.png`) · p24 a drop on a card · p25 no `submitter` · p26 the layout's price ·
p27 C0's walk on today's pages · p28 / p34 the anchors and the test names · `plug/` three pytest plugins (the lines; A1; A2, A3,
A4, A7; C1) and the check that a plugin is on.
