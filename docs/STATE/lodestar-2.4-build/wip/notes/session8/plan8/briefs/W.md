# Brief W — the reports' V1 / V3 sentences, and B11's census held over every V1 / V3 sentence (group G2)

Your id: `W`. Group G2 beside S (it shares none of your files); after G1 (D, A, P1) is carried in — A changed "List cleared" for a
schedule and P1 the studio's five sentences (its items 7-11); you extend the census over theirs and fix the reports'. Sentences and tests only: no
layout field (G43), no record, no route, no number. P2 (G3) inherits the census file.
CONTRACT parts: G30, G34, G35, G43, G48, G50. Session 7's record of these defects: `docs/STATE/lodestar-2.4-build/wip/notes/session7/`
`B11-verify.md` (V1-V4: read V1, V2's list of phrases, V3), `B11fix.md` (its classification of 157 phrases; its P3 / P4), the brief
`briefs/B11fix.md`, and the PAUSED one-file patch `B11fix-worktree-PAUSED.patch` (fixtures only: `TWINS_PRIOR`, `TWINS_CURRENT`,
`APART_PRIOR`, `APART_CURRENT` for the census file — apply its hunk FIRST, then build on it). The lead's ruling on V3: a schedule is not
"a list" and holds no "rows"; fix it where the function can know the document.

## You OWN
`src/schedule_forensics/reports/onepager_compare.py`, `src/schedule_forensics/reports/onepager.py`,
`src/schedule_forensics/web/onepager_actions.py` (each for these SENTENCES only — `reports/onepager.py` and `reports/onepager_compare.py`
are shared with POLARIS²'s One-Pager: an Excel list's bytes never move); `src/schedule_forensics/web/onepager.py` — POLARIS²'s page
module — for `left_off_notice` and `LEFT_OFF_LEAD` ONLY (attack SK8A-01; an archive member, so REBUILD NEEDED either way); `tests/lodestar/test_lodestar_schedule_words.py`;
`tests/reports/test_onepager_schedule_shapes.py` (pins by name).

## IN (anchors by name: `reports.onepager.words` — the helper —, `left_off_note`, `LEFT_OFF_REASON`, `legend_chips_note`, `subtitle_for`;
## `reports.onepager_compare.compare_onepager_docs` (the repeated-name note), `build_compare_layout` (`scene`); `web.onepager_actions`'s
## call of `left_off_note`)
1. **V1 (i)** "“Review” (Lane D) appears 2 time(s) … : 2 prior and 1 current row(s) matched by Unique ID, 1 new" (`reports/onepager_
   compare.py`, at 89e70076 line 723) → "task(s)" for a pair of schedules, through the helper. Reproduce it FIRST on the real server
   with the patch's TWINS pair (page, `/api/state`, the workbook's Notes).
2. **V1 (ii)** "N row(s) run past the date window's edge — …" (`build_compare_layout.scene`, line 1721, typed "plain") → "task(s)" for
   a pair of schedules; re-type its `TABLE` entry honestly.
3. **V3, the reports' left-off sentences** — `left_off_note(left_off)` ("… left off the slide (the list does not fit one page; still in
   the data and the …)"), `LEFT_OFF_REASON` ("is left off the slide (the list does not fit one page)"), the subtitle's "N rows left off
   (does not fit one slide)", `legend_chips_note`'s "with them N more row would be left off it" — said of a SCHEDULE's slide in the
   schedule's words. `left_off_note` takes no document today: add the words as a parameter and pass them from every caller
   (`reports/onepager.py:3648`, `reports/onepager_compare.py:1955`, `web/onepager_actions._left_off_notes` — the WORKBOOK's Notes table,
   not a deck fallback: attack SK8A-08). Where a function truly cannot know (the Layout carries no `derived`, and G43 forbids a new
   layout field), leave it and LIST it.
   **(attack SK8A-01) The fourth caller.** POLARIS²'s `web/onepager.left_off_notice` (used by LODESTAR's
   `lodestar_studio._left_off_notices` and by `onepager_actions._left_off_notes`) drops from `lay.notes` the strings EQUAL to
   `left_off_note(gone)` called with no document — so a schedule's reworded note is no longer recognised and is filed as an ASSUMPTION.
   Executed (the reviser's mutant: `left_off_note(gone, True)` at the two report sites, `$B/scratch/Crest-revise/mutW`):
   `tests/lodestar/test_lodestar_surface_uid.py -k left_off` → "2 failed, 1 passed, 23 deselected", "AssertionError: ['left off the
   slide (the selected tasks do not fit one page; …". Change `left_off_notice` so it recognises the left-off note of EITHER wording
   (e.g. by the note's fixed opening "left off the slide (" — test that no other note of the layout starts so), keeping an Excel list's
   notice, lead and "Read with an assumption" bytes identical. And **`LEFT_OFF_LEAD`** ("The slide cannot hold every row at the smallest
   size: the rows below are left off it. Every row is still in the data and in the Excel export.") is V3 too: for a schedule's slide
   say it in tasks — `left_off_notice(lay)` cannot see the document, so add a keyword its two callers pass (LODESTAR's caller is
   P1's file, already carried in — it is NOT yours in G2: if the studio's call must change, STOP and report; prefer a keyword whose
   default keeps today's words and pass it from `onepager_actions` only, then LIST the studio's call for P2).
4. **The census holds every V1 / V3 sentence** (B11-verify's proposed tests): `test_a_schedule_pair_never_counts_its_tasks_as_rows` (the
   TWINS pair under a window; page, state, xlsx: "task(s) matched by Unique ID", "task(s) run past", "in the PRIOR schedule");
   `test_no_surface_of_a_schedule_session_calls_it_a_list_or_its_tasks_rows` — a second typed oracle over the schedule-only sessions
   for: "row(s) matched by Unique ID", "row(s) run past", "the prior list", "Parsed rows", "Rows left off the slide", "the list does not
   fit one page", "rows left off", "▦ DATA and the Excel list", "List cleared" / "Both lists cleared" said of a schedule — each RED on
   `89e70076` (run it in a scratch COPY: `git -C <main> archive 89e70076 src tests tools pyproject.toml lodestar | tar -x -C <scratch>`)
   and GREEN on your worktree; its EXCEL control finds each in an Excel session. What stays for later (stage D2's painters:
   `reports/pptx.py::left_off_text`, `reports/pdf.py::_ANNEX_HEAD`; the slot headings "1 · The two lists", "Clear list", "Choose the
   PRIOR list", "Compare two lists" — said of any slot) is exempted by its EXACT phrase, so the exemption cannot outlive it.
NOT yours: B11's V2 (the 15 surviving census mutants: stage E); any studio or action sentence (P1's and A's, already in).

## Red first — tests BY NAME (`tests/lodestar/test_lodestar_schedule_words.py`)
- `test_a_schedule_pair_never_counts_its_tasks_as_rows` — RED on the unchanged worktree (V1 (i), (ii) still said).
- `test_no_surface_of_a_schedule_session_calls_it_a_list_or_its_tasks_rows` — RED on 89e70076 (the scratch copy) for every phrase;
  on your unchanged worktree for the reports' phrases only.
- `test_the_left_off_sentences_of_a_schedule_slide_speak_of_tasks[timeline|compare|workbook-notes]` — a schedule slide that leaves tasks
  off (a crowded fixture); RED on the unchanged worktree. Each asserts too that the left-off sentence is in the notice of its OWN and
  NOT among "Read with an assumption" (SK8A-01's failure).
- `test_the_left_off_notice_recognises_its_note_in_either_wording` — RED under the reviser's mutant above (left_off_note reworded,
  `left_off_notice` unchanged).
- `test_an_excel_session_keeps_every_one_of_these_sentences` — the CONTROL: green before and after; RED under a mutant that routes an
  Excel list through the schedule's words.

## Pins
MOVE BY NAME: a pin of these sentences said of a SCHEDULE (grep `"run past the date window"`, `"in the prior list"`, `"rows left off"`,
`"the list does not fit one page"` under `tests/`; `tests/reports/test_onepager_schedule_shapes.py` is yours — its `"run past the date
window"` at `:282` is the TIMELINE's "item(s)" sentence: check before you move anything). A pin of an EXCEL list's sentence HOLDS. A pin
of a schedule sentence in a file you do not own: STOP and report it (the files: `tests/reports/test_onepager_window.py`,
`test_onepager_links.py`, `test_onepager_compare_repeats.py`, `test_onepager_compare_uid.py`, `test_onepager_matching_2_2.py`,
`test_onepager_log_counts.py`, `test_onepager_layout_rules.py`, `test_onepager_legend_caption.py`, `test_onepager_label_drop.py`,
`test_onepager.py`, `test_onepager_painters.py`, `test_onepager_painters_render.py`; `tests/web/test_onepager_surface_uid.py`,
`test_onepager_change_log_complete.py`; `tests/lodestar/test_lodestar_surface_uid.py`).
MUST HOLD: `tests/lodestar/test_lodestar_surface_uid.py::test_rows_left_off_a_full_slide_are_a_warning_of_their_own`
(SK8A-01); the census's pins of the SCRIPT's sentences (`:1797-1803` at 89e70076 — S edits the script in G2 beside you: leave those
lines as they are; attack SK8A-06); the tripwire `tests/reports/test_record_2_2.py`; `tests/reports/test_onepager_date_runs.py`; `tests/reports/test_deck_fallback_schedule.py`;
POLARIS²'s `tests/web/test_onepager_page.py`, `test_onepager_compare_page.py`.

## Mutants (at most 3)
`left_off_note` saying the list's words for a schedule; V1 (i)'s branch put back; the Excel control routed through the schedule's words.
(`left_off_notice` back to its exact-equality filter is the reviser's mutant, already seen red: re-run it, it does not count toward 3.)

## Gate (after the common gate), one process at a time
`tests/lodestar/test_lodestar_schedule_words.py`; `tests/reports/test_record_2_2.py tests/reports/test_onepager_date_runs.py
tests/reports/test_deck_fallback_schedule.py tests/reports/test_onepager_schedule_shapes.py`; the twelve `tests/reports` files above in
one process; `tests/web/test_onepager_surface_uid.py tests/web/test_onepager_change_log_complete.py tests/web/test_onepager_page.py
tests/web/test_onepager_compare_page.py tests/lodestar/test_lodestar_surface_uid.py`. 3.10 archive probe: a schedule pair under a
window that leaves tasks off — its page and its xlsx say "task(s)". REBUILD NEEDED.

## Renders
None required (sentences): say so. If a changed sentence is longer, render the slide it sits on once in Dark and look.

## Return adds
Every sentence as written (old → new); what you LEFT and why (each with its exact phrase); the census's new patterns.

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
