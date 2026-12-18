# Brief C1b — the SCRIPT: three verbs, a select that does not fire on every arrow key, no choice ever dropped, a swap that keeps what is open and where the keyboard stands, a drop on a card, the tour only over a slide

(C1 was cut in three in the plan's attack: C1a the server, C1b the script, C1c the page's hygiene. They share no file.)
Read `$B/COMMON-S7.md`, then `$B/plan/briefs/C-COMMON.md`. Then: `$B/plan/STAGE-C-PLAN.md` §2.4 and §3 rows 42, 44, 46;
`$B/plan/REVISION-C.md` rows SKC3-02, SKC3-03, SKC3-09, SKC3-13, SKC3-16 (h); `$B/maps/C-M1.md` §2, §3 (the control table), §7.4.
The arch skeptic drove the plan's page SIMULATED in memory (`$B/scratch/skc-arch/plan_ui.py`, `harness.py`): read both — they are how
you put a form into the rail before C5a exists. Group 1. You build NO markup under `src/` and no route.

## You OWN
`src/schedule_forensics/web/static/lodestar_studio.js`, `tests/lodestar/test_lodestar_studio_browser.py`.

## Build (anchors by name in the script: `var API`, `act`, `commitToday` / `flushPendingToday` — your model for 3 —, `swap`, `apply`,
## `restoreRail`, the `submit` and `change` listeners, `zoneOf` and the `drop` listener, `maybeAutoTour`, `scrubByKey` — your model for 2)
1. **The verbs.** `API` gains `mapping`, `target`, `slack` (the forms then post as live calls: the form's last path segment is the
   action, its fields the body). The pressed button's own pair is still added when it has a name; stage C's one-button forms do NOT
   rely on it (their fields are hidden inputs: C-COMMON rule 1).
2. **A `select[data-ls-auto]` commits a POINTER choice at once and a KEYBOARD change on blur or Enter (SKC3-02).** Executed
   (`p02_auto_select.py`, `p02c_dropped.py` D — run them first): with a plain `requestSubmit` on `change`, three ArrowDown on the focused
   select are three `POST /api/mapping` and three undo steps; six keys, six of the sixty the log keeps. The scrubber already solved it
   (`scrubByKey`: a keyboard change commits after a pause or on blur). Do the same: track whether the select's value was last moved by
   key; commit on `blur` or Enter, once, if it differs from the value the server rendered. With scripting off the form's own button
   submits (C1c / C5a mark it `data-ls-nojs`).
3. **A submission made while another call is in flight is QUEUED, never dropped (SKC3-02).** `act()` begins `if (view.busy && action !==
   "preview") return Promise.resolve(null);` — executed (`p02c_dropped.py` C): the analyst changes the swimlane and 300 ms later the
   flag; ONE call leaves, the flag select snaps back, no toast. The window is 10-50 ms on a small file and seconds on a large one. Keep
   the LATEST submission per form (by the form's `id`; a form without one, by its action) and send it when the answer lands — in the
   order the forms were first submitted — exactly as `pendingToday` does for the data date. Upload, undo, redo and quit keep today's
   behaviour. Nothing a person chose is lost without a word: if a queued submission can no longer be sent (the page was left), say so.
4. **The swap keeps what the analyst left (SKC3-03).** A region swap (`host.innerHTML = html`) closes an open `<details>`, drops unsent
   text and loses focus from any control without an `id`. Keep, by element id: the open / closed STATE of every `details[data-ls-keep]`
   as the analyst left it (the server always renders a card open: a card they closed stays closed); the typed value of every
   `input[data-ls-keep]` whose server value did not change; and FOCUS — on the same `id` when it is still there, else on the id the
   focused control named in `data-ls-focus-next` (read BEFORE the swap), else unchanged. Undo's "never while typing" rule stays.
5. **A file dropped on a card lands in its slot (SKC3-13).** `zoneOf()` is `target.closest("[data-ls-drop]")` and today only the slot's
   `<form>` carries the attribute: a file dropped on the card under it is refused ("Drop the file onto the PRIOR or the CURRENT slot…";
   `p24_drop_on_card.py`). A zone that is NOT a form uploads through its slot's form, found by a FIXED table of ids (`prior`, `current`,
   the Timeline's) — never by a selector built from the attribute's text.
6. **The tour starts by itself over the first SLIDE of a session, not the first load (SKC3-09).** Executed and looked at (`p17_tour.py`,
   `$B/scratch/C-revise/rerun/arch/p17_tour.png`): the first .mpp an analyst drops is held with no field chosen, and the tour opens over
   it — "STEP 2 OF 7 · Name the slide", pointing at a title box that is not on the page, the toast that says what to choose behind the
   scrim. `maybeAutoTour` fires on `st.label`; make it wait for `st.kind === "slide"` (`kind` IS a key of the state answer). No new step,
   no new demo, no palette command (plan L18).

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_studio_browser.py`; a form is put into the rail by a monkeypatched section
## function, as `plan_ui.py` does; a slow answer is a server HELD BY AN EVENT, never a sleep)
- `test_a_schedule_form_is_a_live_call_with_scripting_on[mapping|target|slack]` — submitted: no navigation, a `POST /api/<verb>` with a
  JSON body, the state changed. RED today: it navigates.
- `test_a_one_button_form_with_a_hidden_field_posts_it_without_a_submitter` — `SubmitEvent.prototype.submitter` made undefined in the
  page: the switch's hidden `show=on` still arrives (`p25_submitter.py`).
- `test_a_pointer_choice_on_an_auto_select_is_one_call_at_once`
- `test_arrow_keys_on_an_auto_select_are_one_step_on_blur_or_enter` — three ArrowDown: NO call; blur: ONE call, ONE log step, the value
  the analyst stopped on. RED under the one-line `change` handler.
- `test_a_choice_made_while_a_call_is_in_flight_is_not_lost` — the server held: a second form submitted; released: BOTH choices are in
  the session, two steps, in order. RED today (`act()` returns null).
- `test_the_latest_of_two_submissions_of_one_form_wins_while_busy`
- `test_an_open_panel_a_closed_card_and_unsent_text_survive_a_swap` — a `details[data-ls-keep]` opened, another CLOSED, an
  `input[data-ls-keep]` typed in, then a title change: all three as they were. RED today (open → closed, the text → "").
- `test_focus_stays_in_the_card_after_a_control_that_is_gone[a-chip|the-clear]` and `…_after_a_switch` — keyboard only: after Enter
  on a button, `document.activeElement` is the same id, or the id `data-ls-focus-next` named. RED today: BODY (`p03_focus.py`).
- `test_a_file_dropped_on_a_slots_card_lands_in_that_slot[prior|current|timeline]` — a real `drop` event carrying a File. RED today.
- `test_the_tour_does_not_open_over_a_schedule_with_no_fields_chosen` — and it DOES open after the fields are chosen and the slide
  drawn. RED today.

## Pins
MOVES BY NAME: `::test_mutation_a_studio_that_lets_forms_post_navigates` — its mutation's anchor is the literal
`var API = { title: 1, … risks: 1 };`: retype it to the new literal; the test's claim is unchanged.
MUST HOLD, unchanged: the rest of the browser file (`test_ctrl_z_undoes_and_ctrl_shift_z_redoes_but_never_while_typing`,
`test_a_whole_session_of_edits_is_one_page_load`, the "STEP 2 OF 7" pins — an Excel list draws at once, so the tour still starts there);
`tests/lodestar/test_lodestar_frame_browser.py`; `tests/lodestar/test_lodestar_surface_uid.py` (`len(studio.TOUR) == 7`).

## Mutants (yours, at most 3)
`API` without `slack`; the queue keeping the FIRST of two submissions of one form; the swap restoring focus by id alone.

## Gate
The common gate; `node --check src/schedule_forensics/web/static/lodestar_studio.js`; (browser)
`tests/lodestar/test_lodestar_studio_browser.py`; then (browser) `tests/lodestar/test_lodestar_frame_browser.py`; then
`tests/lodestar/test_lodestar_studio_api.py tests/lodestar/test_lodestar_surface_uid.py`. REBUILD NEEDED (the script is an archive
member). Not yours to settle, say UNVERIFIED: a closed select on an arrow key in Chrome on Windows and on macOS (headless Chromium on
Linux here); a real browser without `SubmitEvent.submitter`.

## Rendered
Nothing new stands on the page: say so.

## Return
C-COMMON's shape, plus, each in one sentence: the select's commit rule; the queue's rule; the swap's keep rule (state, text, focus); the
drop table; the tour's trigger.
